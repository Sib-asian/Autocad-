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
