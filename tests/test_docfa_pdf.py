"""D001: il PDF DOCFA aveva i poligoni spostati di 2 m dal disegno e il controllo formale non lo vede."""
import numpy as np
import cv2

from rilievo.docfa_pdf import FOGLIO_H, Poligono, poligoni, scostamento, stringa_pdf


def _file_poligono(pts, tipo="A", area="000000000007204"):
    gruppi = ["%06d%06d" % p for p in pts]
    righe, prima = [], True
    while gruppi or prima:
        pezzo, gruppi = gruppi[:5], gruppi[5:]
        corpo = " ".join(pezzo + ["000000000000"] * (5 - len(pezzo))) + " "
        testa = "2100000120%03d" % len(pts) if prima else "00"
        righe.append((testa + corpo).ljust(78)[:78] + ("1" if gruppi else "0"))
        prima = False
    righe.append(f"14000001AR{tipo} {area}00000000002000007204150".ljust(78) + "0")
    return "\r".join(righe)


def test_lettura_poligono_e_area():
    pts = [(1000, 1000), (1500, 1000), (1500, 1400), (1000, 1400), (1000, 1000), (1000, 1000)][:5]
    p = poligoni(_file_poligono(pts))[0]
    assert p.punti == pts and p.chiuso() and p.n_dichiarati == 5
    assert abs(p.area_m2() - 10.0 * 8.0) < 1e-9          # 500x400 unita' a 1:200 = 10 x 8 m
    assert p.area_dichiarata_m2() == 72.04


def test_scostamento_trovato_come_nel_caso_reale():
    img = np.full((2340, 1654), 255, np.uint8)
    k = 1654 / 2100
    vero = [(800, 1200), (1300, 1200), (1300, 1700), (800, 1700), (800, 1200)]
    q = np.array([[x * k, (FOGLIO_H - y) * k] for x, y in vero], np.int32)
    cv2.polylines(img, [q], True, 0, 1)
    spostato = Poligono("000001", "A", [(x + 100, y + 102) for x, y in vero], 5)
    (dx, dy), d0, d1 = scostamento(img, [spostato])
    assert abs(dx + 100) <= 2 and abs(dy + 102) <= 2
    assert d0 > 20 and d1 < 1.5


def test_stringa_pdf_come_docfa():
    assert stringa_pdf("A(1)\\\r\xff") == "(A\\(1\\)\\\\\\r\\377)"


def _ann_unita(f_nmv, pert1, pert2, sup_cat, f_poly_pts):
    """Annotazioni minime di un'unita' (sub 2) con cortile: dati metrici, quadro U, quadro C, scheda."""
    from rilievo.docfa_pdf import coerenza_superfici  # noqa: F401
    nmv = "0001000C002000002R1A0007201500000" + ("F%05d00000000" % f_nmv if f_nmv else "") + " 0000000000000"
    u = list("0001000U00200000H   00060004800000002".ljust(200))
    u[157:159] = "%02d" % pert1; u[183:185] = "%02d" % pert2
    c = "0001000C002000003       C   0006000480000000200000000000" + " " * 80 + "A0401    3,5%05d0000006688    00     " % sup_cat
    a = [(1000, 1000), (1600, 1000), (1600, 1600), (1000, 1600), (1000, 1000)]   # 12 x 12 m = 144 m2
    scheda = _file_poligono(a, "A", "000000000014400")
    if f_poly_pts:
        scheda += "\r" + _file_poligono(f_poly_pts, "F", "000000000000600")
    return {"NMV001.DAT": (0, "\n" + nmv.replace("A00072", "A00144")), "NCV001.DAT": (0, "\n" + "".join(u) + "\r\n" + c),
            "N9000001.001": (1, scheda)}


def test_cortile_coerente_tra_poligono_dati_metrici_quadro_U_e_superficie():
    from rilievo.docfa_pdf import coerenza_superfici, superficie_catastale
    f = [(1600, 1000), (1700, 1000), (1700, 1150), (1600, 1150), (1600, 1000)]   # 2 x 3 m = 6 m2
    assert superficie_catastale(144, 6) == 145 and superficie_catastale(57, 23) == 59
    esito = coerenza_superfici(_ann_unita(6, 6, 6, 145, f))
    assert esito and not [e for e in esito if e.startswith("ERRORE")], esito


def test_errori_del_caso_reale_d001_trovati():
    """Rev. 1: cortile solo nel primo campo del quadro U (W1022), F non riportato, superficie non ricalcolata."""
    from rilievo.docfa_pdf import coerenza_superfici
    f = [(1600, 1000), (1900, 1000), (1900, 1250), (1600, 1250), (1600, 1000)]   # 6 x 5 m = 30 m2
    err = [e for e in coerenza_superfici(_ann_unita(30, 30, 0, 144, f)) if e.startswith("ERRORE")]
    assert any("quadro U" in e for e in err) and any("superficie catastale" in e for e in err)
    err = [e for e in coerenza_superfici(_ann_unita(0, 0, 0, 144, f)) if e.startswith("ERRORE")]
    assert any("poligono F" in e for e in err)       # cortile disegnato ma assente nei dati metrici


def _pdf_quadro_b(sopp, cost, tm=""):
    import pymupdf
    d = pymupdf.open(); p = d.new_page(width=595, height=842)
    p.insert_text((32, 140), "Tipo Mappale n." + (f" {tm}" if tm else ""), fontsize=7)
    p.insert_text((414, 140), "Unita' in soppressione n.", fontsize=7)
    if sopp:
        p.insert_text((549, 140), str(sopp), fontsize=7)
    p.insert_text((414, 154), "in variazione n.", fontsize=7)
    p.insert_text((414, 168), "in costituzione n.", fontsize=7)
    if cost:
        p.insert_text((549, 168), str(cost), fontsize=7)
    p.insert_text((32, 182), "Causali: ampliamento, ristrutturazione", fontsize=7)
    return d


def test_soppressione_dichiarata_senza_riga_nel_quadro_u():
    # caso reale D002: Quadro B "soppressione 1", ma nel Quadro U c'e' solo la riga C del nuovo sub
    from rilievo.docfa_pdf import coerenza_quadri
    riga_c = "0008000C001000003       C   00090010600000007VIA SAURI"
    ann = {"NCV008.DAT": (0, "\r".join([riga_c]))}
    es = coerenza_quadri(_pdf_quadro_b(1, 1, "24751"), ann)
    assert any(e.startswith("ERRORE") and "soppressione 1" in e and "righe 'S' nel Quadro U 0" in e for e in es)
    assert any(e.startswith("VERIFICA Tipo Mappale n. 24751") for e in es)
    riga_s = "0008000C001000003       S   00090010600000006"
    es = coerenza_quadri(_pdf_quadro_b(1, 1, "24751"), {"NCV008.DAT": (0, "\r".join([riga_s, riga_c]))})
    assert not any(e.startswith("ERRORE") for e in es)
    es = coerenza_quadri(_pdf_quadro_b(0, 1), {"NCV008.DAT": (0, riga_c)})
    assert any("ampliamento' senza Tipo Mappale" in e for e in es)


def test_superficie_catastale_gruppo_t_d003():
    """D003: C/2 con tettoia aperta: vani al 100%, tettoia (poligono D) al 10%."""
    from rilievo.docfa_pdf import superficie_catastale_t
    assert superficie_catastale_t({"A": 78, "D": 15}) == 80
    assert superficie_catastale_t({"A": 60, "B": 10, "C": 8, "F": 30}) == 70


def test_dati_unita_c2_non_letto_come_abitazione():
    """D003: il quadro U di un C/2 ha spazi dove l'abitazione ha le pertinenze: non deve fermare il controllo."""
    from rilievo.docfa_pdf import dati_unita
    h = list(("0157000U00200000H" + " " * 333))
    h[246:249] = "C02"
    nmv = "0157000C002000002T2A0007801500000D0001500000000" + " 0000000000000" * 19
    u = dati_unita({"NCV157.DAT": (0, "".join(h)), "NMV157.DAT": (0, nmv)})
    assert u["002"]["A"] == 78 and u["002"]["D"] == 15 and u["002"]["gruppo"] == "T"
    assert "pert_U" not in u["002"]


def test_scala_sbagliata_nel_record_area_d003():
    """D003: il record AR portava '002' invece di '200': DOCFA non ha caricato la scheda."""
    rec_ok = "14000001ARA " + "%015d" % 7830 + "0" * 10 + "200" + "%07d" % 7830 + "150"
    p = Poligono("000001", "A", [(0, 0), (10, 0), (10, 10), (0, 0)], 4, rec_ok)
    assert p.record_area[37:40] == "200"
    p_bad = Poligono("000001", "A", p.punti, 4, rec_ok[:37] + "002" + rec_ok[40:])
    assert p_bad.record_area[37:40] != "200"


def test_scheda_legata_all_unita_d003():
    """D003: senza il numero della planimetria nel record C (col. 221-227) DOCFA non carica la scheda."""
    from rilievo.docfa_pdf import legame_schede
    c = list(("0157000C002000003       C   00090010600000008" + " " * 305))
    c[200:228] = "    000000000000000000000000"
    ann = {"N9000157.001": (1, ""), "NCV157.DAT": (0, "".join(c))}
    assert any(e.startswith("ERRORE sub 8: nessun numero") for e in legame_schede(ann))
    c[220:227] = "9000157"
    ann["NCV157.DAT"] = (0, "".join(c))
    assert legame_schede(ann) == ["sub 8: planimetria n. 9000157"]
