"""Computo metrico in Excel e lettura delle schede TerMus (caso M001, dati anonimi)."""
import shutil
import subprocess

import pymupdf
import pytest
from openpyxl import load_workbook

from rilievo.computo import Capitolo, Computo, Infisso, Riga, Voce, quantita, scrivi_computo
from rilievo.termus import controlla_lambda, schede_vano, strati, totali


def _computo():
    v1 = Voce("C.01", "Cappotto", "descr", "m²", [
        Riga("prospetti nord e sud", 2, 25.0, None, 2.96),
        Riga("a dedurre finestre", -4, 1.5, None, 2.4)])
    v2 = Voce("B.06", "Pluviali", "descr", "m", [Riga("6 pluviali", 6, 7.5)], proposta=True)
    return Computo("PROVA", [("Comune", "Paese")], [Capitolo("B", "COPERTURA", [v2]), Capitolo("C", "FACCIATE", [v1])],
                   [Infisso("F1", "Primo", "N", "Letto", "Porta-finestra", 1.5, 2.4, 4, note="! diversa dalla L.10")],
                   [("!Attenzione", "nota evidenziata")])


def test_formule_e_quantita(tmp_path):
    c = _computo()
    out = tmp_path / "c.xlsx"
    tot = scrivi_computo(c, out)
    ws = load_workbook(out)["Computo"]
    cella = ws[tot["C.01"]]
    assert cella.value.startswith("=SUM(H")
    # ogni riga di misura ha la sua formula, la deduzione e' negativa
    formule = [r[7].value for r in ws.iter_rows() if isinstance(r[7].value, str) and "PRODUCT" in r[7].value]
    assert len(formule) == 3
    assert quantita(c.capitoli[1].voci[0]) == pytest.approx(2 * 25 * 2.96 - 4 * 1.5 * 2.4)
    rie = load_workbook(out)["Riepilogo"]
    assert any(r[3].value == f"=Computo!{tot['B.06']}" for r in rie.iter_rows())


def test_codici_ripetuti_e_voci_vuote():
    c = _computo()
    c.capitoli[0].voci.append(Voce("C.01", "doppia", "", "m", [Riga("x", 1, 1)]))
    with pytest.raises(ValueError, match="ripetuti"):
        scrivi_computo(c, "/dev/null")
    c = _computo()
    c.capitoli[0].voci[0].righe = []
    with pytest.raises(ValueError, match="righe"):
        scrivi_computo(c, "/dev/null")


@pytest.mark.skipif(not shutil.which("soffice"), reason="serve LibreOffice")
def test_ricalcolo_libreoffice(tmp_path):
    out = tmp_path / "c.xlsx"
    tot = scrivi_computo(_computo(), out)
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir",
                    str(tmp_path / "r"), str(out)], check=True, capture_output=True, timeout=120)
    ws = load_workbook(tmp_path / "r" / "c.xlsx", data_only=True)["Computo"]
    assert ws[tot["C.01"]].value == pytest.approx(133.6)
    assert ws[tot["B.06"]].value == pytest.approx(45.0)


def _pdf_termus(path):
    """Due pagine nello stesso formato del testo delle schede TerMus (vano e componente opaco)."""
    doc = pymupdf.open()
    vano = ["Scheda: CT1-EC1-ZN1-VN1", "Vano:", "Letto 1", "Superficie netta calpestabile", "17.15", "m²",
            "Volume netto", "46.31", "m³", "QhUTRp", "QhTRp",
            "Muro", "3ew", "MR1", "9.45", "Ovest", "0.28",
            "Finestra", "WN.02.008", "FN3", "3.60", "Nord", "1.64",
            "Muro", "1", "MR2", "9.45", "w.c.1", "2.05",
            "Porta", "DO.02.001", "PR1", "1.89", "Soggiorno 1", "1.96",
            "Solaio superiore", "SL.01.001r", "SL1", "17.15", "Sottotetto", "0.60"]
    opaco = ["Scheda: MR1", "Descrizione Struttura:", "Muratura con cappotto in lastre di polistirene espanso",
             "N.", "DESCRIZIONE STRATO", "1", "Adduttanza Interna", "0", "7.700", "0", "0.130",
             "2", "Intonaco di calce e gesso.", "20", "0.700",
             "3", "Pannelli coibenti (termocopertura)", "30", "0.022",
             "4", "Argilla espansa LECA", "50", "0.030",
             "5", "Materassino Acustico CALPESTOP LECA 3mm", "3", "0.037"]
    for righe in (vano, opaco):
        p = doc.new_page(width=595, height=1800)
        y = 20
        for t in righe:
            p.insert_text((40, y), t, fontsize=8)
            y += 11
    doc.save(path)


def test_termus_vani_e_lambda(tmp_path):
    f = tmp_path / "schede.pdf"
    _pdf_termus(f)
    v = schede_vano(str(f))
    assert len(v) == 1 and v[0]["nome"] == "Letto 1" and v[0]["superficie"] == 17.15
    t = totali(v)
    assert t["area"]["MR1"] == 9.45 and t["area"]["SL1"] == 17.15
    assert t["pezzi"][("FN3", 3.6)] == 1
    tipi = {e["scheda"]: e["tipo"] for e in v[0]["elementi"]}
    assert tipi["SL1"] == "Solaio superiore" and tipi["FN3"] == "Finestra"
    s = strati(str(f))
    assert [x["strato"] for x in s] == [2, 3, 4, 5]          # niente adduttanze
    avvisi = controlla_lambda(s)
    # il pannello generico eredita "polistirene" dalla struttura; il CALPESTOP non e' argilla espansa
    assert any("strato 3" in a for a in avvisi)
    assert any("strato 4" in a for a in avvisi)
    assert not any("strato 5" in a for a in avvisi)


def test_word_computo(tmp_path):
    from docx import Document
    from rilievo.computo import Capitolo, Computo, Riga, Voce, scrivi_word
    c = Computo("COMPUTO", [("Oggetto", "prova")], [Capitolo("A", "OPERE", [
        Voce("A.01", "Ponteggio", "descr", "m²", [Riga("nord", 2, 10, None, 5)]),
        Voce("A.02", "Pluviali", "descr", "m", [Riga("6 x 7,50", 6, 7.5)], proposta=True)])],
        [], [("Fonti", "prova"), ("!Attenzione", "da verificare")])
    p = tmp_path / "c.docx"
    scrivi_word(c, p)
    d = Document(p)
    testo = "\n".join(cl.text for t in d.tables for r in t.rows for cl in r.cells)
    assert "100,00" in testo and "45,00" in testo and "Sommano" in testo
    assert "Riepilogo" in "\n".join(x.text for x in d.paragraphs)
