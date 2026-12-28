"""Computo metrico estimativo (rilievo/stima.py): calcoli, controlli, quadro economico, PDF/Excel."""
from rilievo.stima import (Analisi, Capitolo, Componente, Misura, RigaQE, Stima, Voce, controlla,
                           html_stima, it, pulisci_testo, verifica_prezzi)


def _stima():
    np01 = Analisi([Componente("PR24_05M0050", "Sigillante", "kg", 0.12, 11.77),
                    Componente("RU24_M3", "Operaio qualificato", "h", 0.20, 27.78),
                    Componente("RU24_M4", "Operaio comune", "h", 0.10, 24.91)])
    a = Capitolo("A", "BARRIERA CHIMICA", [
        Voce("21.2.15", "Risanamento con resine all\x92interno dei fori", "m x cm", 5.63,
             [Misura("muri perimetrali", 1, 60, 50, ipotesi=True), Misura("muri interni", 1, 20, 40, ipotesi=True)]),
    ])
    c = Capitolo("C", "SIGILLATURA", [
        Voce("NP.01", "Sigillatura infissi esistenti", "m", 11.97, [Misura("porte", 6, 9.0)], analisi=np01),
        Voce("26.1.10", "Trabattello", "m3", 19.03, [Misura("trabattello", 1, 1.8, 0.8, 3.0)], sicurezza=True),
    ])
    quadro = [RigaQE("a1", "Incantieramento 2%", 2, "L"),
              RigaQE("A", "Totale lavori", base="L+a1", totale=True),
              RigaQE("b1", "IVA 10%", 10, "A"),
              RigaQE("b2", "Compenso 10%", 10, "A"),
              RigaQE("b3", "Cassa 4%", 4, "b2"),
              RigaQE("b4", "IVA 22% su b2+b3", 22, "b2+b3"),
              RigaQE("b5", "Oneri", importo_fisso=233.0),
              RigaQE("B", "Somme a disposizione", base="b1+b2+b3+b4+b5", totale=True),
              RigaQE("T", "Totale", base="A+B", totale=True)]
    return Stima("COMPUTO", [("Comune", "Prova")], [a, c], quadro, [("Nota", "testo")])


def test_quantita_importi_e_analisi_np():
    s = _stima()
    v = s.voci()[0]
    assert v.quantita() == 3800.0 and v.importo() == 21394.0
    assert s.voci()[1].analisi.prezzo() == 11.97          # 9,46 + SG 15% + utile 10%
    assert s.voci()[2].quantita() == 4.32
    assert s.sicurezza() == 82.21


def test_quadro_economico_con_cassa_e_iva():
    val = _stima().valori_quadro()
    L = 21394.0 + 646.38 + 82.21     # 54 m x 11,97 = 646,38
    assert val["L"] == round(L, 2)
    assert val["a1"] == round(L * 0.02, 2)
    assert val["b3"] == round(val["b2"] * 0.04, 2)
    assert val["b4"] == round((val["b2"] + val["b3"]) * 0.22, 2)
    assert val["T"] == round(val["A"] + val["B"], 2)


def test_controlla_e_prezzi_contro_prezzario():
    s = _stima()
    assert controlla(s) == []
    prezzario = {"21.2.15": ("m x cm", 5.63), "26.1.10": ("m³", 19.03), "PR24_05M0050": ("kg", 11.77),
                 "RU24_M3": ("h", 27.78), "RU24_M4": ("h", 24.91)}
    assert verifica_prezzi(s, prezzario) == []
    prezzario["21.2.15"] = ("m x cm", 6.00)
    assert any("21.2.15" in e for e in verifica_prezzi(s, prezzario))
    s.voci()[1].prezzo = 15.0                               # NP diverso dalla sua analisi
    assert any("NP.01" in e for e in controlla(s))


def test_testo_prezzario_pulito_e_html():
    assert pulisci_testo("all\x92intervento \x93x\x94 \x96 a") == "all'intervento \"x\" - a"
    h = html_stima(_stima())
    assert h.startswith("<!doctype html>")                # senza doctype le tabelle perdono il corpo
    assert "\x92" not in h and "21.394,00" in h and "Sommano" in h and it(11.97) in h


def test_legenda_ipotesi_solo_se_ci_sono():
    s = _stima()
    assert "evidenziate" in html_stima(s)
    for v in s.voci():
        for m in v.misure:
            m.ipotesi = False
    assert "evidenziate" not in html_stima(s)


def test_misure_con_tre_decimali_non_arrotondate_a_video():
    from rilievo.stima import _num
    assert _num(0.025) == "0,025" and _num(1.5) == "1,50" and _num(None) == ""


def test_nota_della_voce_stampata_in_pdf_ed_excel(tmp_path):
    from openpyxl import load_workbook
    from rilievo.stima import scrivi_excel
    s = _stima()
    s.voci()[0].nota = "Scelta: barriera chimica al posto del taglio meccanico."
    assert "Scelta: barriera chimica" in html_stima(s)
    p = tmp_path / "c.xlsx"
    scrivi_excel(s, p)
    testi = [c.value for r in load_workbook(p)["Computo"].iter_rows() for c in r if isinstance(c.value, str)]
    assert any("Scelta: barriera chimica" in t for t in testi)


def test_computo_da_presentare_senza_ipotesi_ne_dubbi():
    from rilievo.stima import controlla_definitivo
    s = _stima()
    assert any("ipotesi" in e for e in controlla_definitivo(s))  # la stima d'esempio ha misure in giallo
    for v in s.voci():
        for m in v.misure:
            m.ipotesi = False
    assert controlla_definitivo(s) == []
    s.voci()[0].misure[0].ipotesi = True
    s.voci()[0].nota = "Spessore da confermare con la relazione."
    err = controlla_definitivo(s)
    assert any("ipotesi" in e for e in err) and any("da confermare" in e for e in err)


def test_subtotali_per_parte_e_stesso_codice_in_capitoli_diversi(tmp_path):
    from openpyxl import load_workbook
    from rilievo.stima import scrivi_excel
    s = _stima()
    s.quadro = [RigaQE("P1", "Opere eseguite", base="cap.A", totale=True),
                RigaQE("P2", "Opere di completamento", base="cap.C", totale=True)]
    val = s.valori_quadro()
    assert val["P1"] == s.capitoli[0].importo() and val["P2"] == s.capitoli[1].importo()
    # lo stesso codice in due capitoli e' lecito (parti diverse del computo), nello stesso capitolo no
    s.capitoli[1].voci.append(s.capitoli[0].voci[0])
    assert not any("ripetuto" in e for e in controlla(s))
    s.capitoli[0].voci.append(s.capitoli[0].voci[0])
    assert any("ripetuto" in e for e in controlla(s))
    s.capitoli[0].voci.pop(); s.capitoli[1].voci.pop()
    p = tmp_path / "c.xlsx"
    scrivi_excel(s, p)
    f = [c.value for r in load_workbook(p)["Quadro economico"].iter_rows() for c in r if c.value]
    assert any(isinstance(x, str) and x.startswith("=ROUND(C2") for x in f)
