"""Modifica dei documenti Word mantenendo il formato (rilievo/documenti.py, pratica T001)."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

docx = pytest.importorskip("docx")
pytestmark = pytest.mark.skipif(not (shutil.which("soffice") and Path("/usr/bin/python3").exists()),
                                reason="serve LibreOffice con il modulo uno")
MODULO = Path(__file__).parents[1] / "rilievo" / "documenti.py"


def _esempio(p: Path):
    d = docx.Document()
    for testo in ("Che l'istanza n. 961 del vecchio cliente è valida;", "Che il punto da togliere;",
                  "Che le somme di cui al punto 19) risultano congrue;"):
        par = d.add_paragraph()
        par.add_run("Che").bold = True
        par.add_run(testo[3:])
    d.save(p)


def test_riscrive_elimina_sostituisce_e_tiene_il_grassetto(tmp_path):
    src, dst, ops = tmp_path / "es.docx", tmp_path / "out.docx", tmp_path / "ops.json"
    _esempio(src)
    ops.write_text(json.dumps([
        {"paragrafo": "istanza n. 961", "tieni": "Che ", "testo": "l'istanza n. 978 del nuovo cliente è valida;"},
        {"paragrafo": "punto da togliere", "elimina": True},
        {"cerca": "punto 19)", "sostituisci": "punto 17)"},
    ]), encoding="utf-8")
    r = subprocess.run(["/usr/bin/python3", str(MODULO), "modifica", str(src), str(dst), str(ops)],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr
    # salvato in .doc (filtro di default): si rilegge passando dal .docx
    subprocess.run(["soffice", "--headless", "--convert-to", "docx", "--outdir", str(tmp_path / "x"), str(dst)],
                   capture_output=True, timeout=300)
    d = docx.Document(next((tmp_path / "x").glob("*.docx")))
    pars = [p for p in d.paragraphs if p.text.strip()]
    assert [p.text for p in pars] == ["Che l’istanza n. 978 del nuovo cliente è valida;",
                                      "Che le somme di cui al punto 17) risultano congrue;"]
    runs = pars[0].runs
    assert runs[0].text.startswith("Che") and runs[0].bold
    assert not any(r.bold for r in runs if "978" in r.text)  # il testo nuovo non diventa grassetto


def test_errore_se_il_testo_non_si_trova(tmp_path):
    src, dst, ops = tmp_path / "es.docx", tmp_path / "out.doc", tmp_path / "ops.json"
    _esempio(src)
    ops.write_text(json.dumps([{"cerca": "testo che non c'è", "sostituisci": "x"}]), encoding="utf-8")
    r = subprocess.run(["/usr/bin/python3", str(MODULO), "modifica", str(src), str(dst), str(ops)],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode != 0 and "occorrenze" in r.stderr


def test_controlla_trova_campi_vuoti_e_residui(tmp_path):
    from rilievo.documenti import controlla
    p = tmp_path / "d.docx"
    d = docx.Document()
    d.add_paragraph("Il sottoscritto Mario nato a ______ per la pratica 961 del vecchio cliente.")
    d.save(p)
    probl = controlla(str(p), vietate=["961"], campi_ammessi=0)
    assert any("campi vuoti" in x for x in probl) and any("961" in x for x in probl)
    assert controlla(str(p), vietate=["Spina"], campi_ammessi=1) == []
