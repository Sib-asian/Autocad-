"""Modifica di documenti Word (.doc/.docx) mantenendo il formato, con LibreOffice via UNO (lezione T001).

Operazioni (lista di dict, applicate in ordine):
- {"cerca": "testo", "sostituisci": "nuovo", "volte": 1}  sostituzione esatta (apostrofo ' o ’ indifferente);
  "volte" e' il numero di occorrenze atteso (errore se diverso; None = qualsiasi).
- {"paragrafo": "chiave", "testo": "nuovo", "tieni": "Che "}  riscrive il paragrafo che contiene "chiave",
  lasciando intatto l'inizio "tieni" (es. la parola in grassetto); il resto prende il formato del primo carattere
  sostituito.
- {"paragrafo": "chiave", "elimina": True}  toglie il paragrafo (la numerazione automatica si aggiorna).
- {"paragrafo": "chiave", "pagina_nuova": True}  il paragrafo comincia su una pagina nuova.
  Con "occorrenza": n si sceglie l'n-esimo di piu' paragrafi che contengono la chiave.
- {"dopo": "chiave", "nuovo": "testo"}  inserisce un paragrafo nuovo, con lo stesso stile, dopo quello con "chiave".
Usa /usr/bin/python3 (quello con il modulo uno) e soffice in modalita' headless.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time

APO = "’"


def _avvia(porta: int):
    import uno
    p = subprocess.Popen(["soffice", "--headless", "--norestore", "--nologo",
                          f"--accept=socket,host=localhost,port={porta};urp;"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ctx = uno.getComponentContext()
    res = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
    for _ in range(90):
        try:
            rctx = res.resolve(f"uno:socket,host=localhost,port={porta};urp;StarOffice.ComponentContext")
            return p, rctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", rctx)
        except Exception:
            time.sleep(1)
    raise RuntimeError("LibreOffice non risponde")


def _pv(n, v):
    from com.sun.star.beans import PropertyValue
    x = PropertyValue()
    x.Name, x.Value = n, v
    return x


def _norm(s: str) -> str:
    return s.replace(APO, "'")


def paragrafi(doc):
    e = doc.Text.createEnumeration()
    while e.hasMoreElements():
        p = e.nextElement()
        if p.supportsService("com.sun.star.text.Paragraph"):
            yield p


PROPRIETA = ("CharWeight", "CharPosture", "CharUnderline", "CharHeight", "CharFontName", "CharColor")


def _formato_prevalente(p, salta: int = 0) -> dict:
    """Formato dei caratteri piu' diffuso nel paragrafo (esclusi i primi `salta` caratteri)."""
    conta, pos = {}, 0
    e = p.createEnumeration()
    while e.hasMoreElements():
        r = e.nextElement()
        t = r.getString()
        n = max(0, len(t) - max(0, salta - pos))
        pos += len(t)
        if n and t.strip():
            val = {q: r.getPropertyValue(q) for q in PROPRIETA}
            k = repr(sorted((q, str(v)) for q, v in val.items()))  # alcuni valori UNO non sono "hashable"
            conta.setdefault(k, [0, val])[0] += n
    return max(conta.values(), key=lambda x: x[0])[1] if conta else {}


def _trova(doc, chiave, occorrenza=None):
    tr = [p for p in paragrafi(doc) if _norm(chiave) in _norm(p.getString())]
    if occorrenza:  # piu' paragrafi uguali: si sceglie quale (1 = il primo)
        return tr[occorrenza - 1]
    if len(tr) != 1:
        raise ValueError(f"paragrafo {chiave[:50]!r}: trovati {len(tr)}")
    return tr[0]


def applica(doc, operazioni) -> list[str]:
    log = []
    for op in operazioni:
        if "cerca" in op:
            a, b = op["cerca"], op["sostituisci"]
            n = 0
            for apo in (("'", APO) if "'" in a else ("'",)):
                d = doc.createReplaceDescriptor()
                d.SearchString = a.replace("'", apo)
                d.ReplaceString = b.replace("'", APO)
                d.SearchCaseSensitive = True
                n += doc.replaceAll(d)
            atteso = op.get("volte", 1)
            if atteso is not None and n != atteso:
                raise ValueError(f"cerca {a[:50]!r}: {n} occorrenze invece di {atteso}")
            log.append(f"{n} x {a[:60]}")
        elif "paragrafo" in op:
            p = _trova(doc, op["paragrafo"], op.get("occorrenza"))
            if op.get("pagina_nuova"):  # il paragrafo comincia su una pagina nuova (es. verbale di giuramento)
                import uno
                p.setPropertyValue("BreakType", uno.Enum("com.sun.star.style.BreakType", "PAGE_BEFORE"))
                log.append(f"pagina nuova: {op['paragrafo'][:60]}")
                continue
            if op.get("elimina"):
                p.dispose()
                log.append(f"eliminato: {op['paragrafo'][:60]}")
                continue
            tieni = op.get("tieni", "")
            testo = p.getString()
            if tieni and not _norm(testo).startswith(_norm(tieni)):
                raise ValueError(f"paragrafo {op['paragrafo'][:40]!r} non inizia con {tieni!r}")
            fmt = _formato_prevalente(p, len(tieni))
            c = doc.Text.createTextCursorByRange(p.getStart())
            c.goRight(len(tieni), False)
            c.gotoEndOfParagraph(True)
            c.setString(op["testo"].replace("'", APO))
            for k, v in fmt.items():  # il testo nuovo prende il formato prevalente del vecchio, non quello del 1o carattere
                try:
                    c.setPropertyValue(k, v)
                except Exception:
                    pass
            log.append(f"riscritto: {op['paragrafo'][:60]}")
        elif "dopo" in op:
            p = _trova(doc, op["dopo"])
            c = doc.Text.createTextCursorByRange(p.getEnd())
            doc.Text.insertControlCharacter(c, 0, False)  # PARAGRAPH_BREAK
            c.setString(op["nuovo"].replace("'", APO))
            log.append(f"inserito dopo: {op['dopo'][:60]}")
    return log


def modifica(src: str, dst: str, operazioni, filtro: str = "MS Word 97", porta: int = 2084) -> list[str]:
    import uno
    proc, desk = _avvia(porta)
    try:
        doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), "_blank", 0, (_pv("Hidden", True),))
        try:
            log = applica(doc, operazioni)
            etichette = [(p.getPropertyValue("ListLabelString") or "") + " " + p.getString()[:90]
                         for p in paragrafi(doc) if p.getString().strip()]
            doc.storeToURL(uno.systemPathToFileUrl(dst), (_pv("FilterName", filtro),))
        finally:
            doc.close(True)
    finally:
        try:
            desk.terminate()
        except Exception:
            pass
        proc.wait(timeout=60)
    return log + ["--- paragrafi risultanti ---"] + etichette


def struttura(src: str, porta: int = 2085) -> list[str]:
    """Elenco dei paragrafi con etichetta di numerazione e parti in grassetto (per preparare le operazioni)."""
    import uno
    proc, desk = _avvia(porta)
    out = []
    try:
        doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), "_blank", 0, (_pv("Hidden", True),))
        for i, p in enumerate(paragrafi(doc)):
            s = p.getString()
            if not s.strip():
                continue
            gr = []
            e = p.createEnumeration()
            while e.hasMoreElements():
                r = e.nextElement()
                if r.getPropertyValue("CharWeight") > 100 and r.getString().strip():
                    gr.append(r.getString().strip()[:25])
            out.append(f"{i:3d} [{p.getPropertyValue('ListLabelString')}] {s[:100]!r}  GRASSETTO={gr}")
        doc.close(True)
    finally:
        try:
            desk.terminate()
        except Exception:
            pass
        proc.wait(timeout=60)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "struttura":
        print("\n".join(struttura(sys.argv[2])))
    else:  # modifica src dst operazioni.json
        ops = json.load(open(sys.argv[4], encoding="utf-8"))
        print("\n".join(modifica(sys.argv[2], sys.argv[3], ops)))


def testo_documento(percorso: str) -> str:
    """Testo di un .doc/.docx (LibreOffice da riga di comando, senza uno)."""
    import shutil
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / Path(percorso).name
        shutil.copy(percorso, src)
        subprocess.run(["soffice", "--headless", "--convert-to", "txt:Text (encoded):UTF8", "--outdir", t, str(src)],
                       capture_output=True, timeout=300)
        return (Path(t) / (src.stem + ".txt")).read_text(encoding="utf-8", errors="replace")


def controlla(percorso: str, vietate=(), campi_ammessi: int = 0, esempio: str | None = None) -> list[str]:
    """Problemi di un documento da consegnare (lezione T001): campi vuoti "____" oltre a quelli del modulo
    (firma, data del cancelliere), parole rimaste dall'esempio (`vietate`: nomi, particelle, numeri di pratica),
    doppi spazi e virgole sole lasciati da frasi riscritte."""
    import re
    t = testo_documento(percorso)
    out = []
    vuoti = re.findall(r"_{4,}", t)
    if len(vuoti) > campi_ammessi:
        righe = [r.strip()[:90] for r in t.splitlines() if "____" in r]
        out.append(f"{len(vuoti)} campi vuoti (ammessi {campi_ammessi}): " + " | ".join(righe[:6]))
    for v in vietate:
        if v and re.search(re.escape(v), t, re.IGNORECASE):
            out.append(f"resta dall'esempio: {v!r}")
    if esempio:  # doppi spazi nuovi (quelli del modello d'origine sono impaginazione, non errori)
        conta = lambda x: len(re.findall(r"\S {2}(?! )\S", x))  # noqa: E731
        nuovi = conta(t) - conta(testo_documento(esempio))
        if nuovi > 0:
            out.append(f"{nuovi} doppi spazi in piu' rispetto all'esempio (frasi riscritte da ricontrollare)")
    if re.search(r"\w ,|,,", t):
        out.append("virgola sola o doppia")
    return out
