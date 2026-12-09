"""Computo metrico in Excel: voci con righe di misura, riepilogo, abaco degli infissi, note.

Ogni riga di misura ha la sua formula (Par.ug. x Lung. x Larg. x H/peso) e ogni voce somma
le sue righe, cosi' il tecnico puo' correggere una misura in Excel e tutto si ricalcola.
Le deduzioni si scrivono con Par.ug. negativo. Le voci "proposta" (scelte non scritte nel
progetto) escono evidenziate in giallo, come i dati in ipotesi nelle tavole.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

FONT = "Arial"
GIALLO = PatternFill("solid", fgColor="FFF2A8")
GRIGIO = PatternFill("solid", fgColor="E7E6E6")
SOTTILE = Side(style="thin", color="999999")
BORDO = Border(top=SOTTILE, bottom=SOTTILE, left=SOTTILE, right=SOTTILE)
NUM = "#,##0.00;-#,##0.00;"
NUM_MISURA = "#,##0.00##;-#,##0.00##;"


@dataclass
class Riga:
    descr: str
    par: float | None = None
    lung: float | None = None
    larg: float | None = None
    h: float | None = None


@dataclass
class Voce:
    codice: str
    titolo: str
    descrizione: str
    um: str
    righe: list[Riga]
    proposta: bool = False


@dataclass
class Capitolo:
    codice: str
    titolo: str
    voci: list[Voce]


@dataclass
class Infisso:
    sigla: str
    piano: str
    prospetto: str
    locale: str
    tipo: str
    larghezza: float
    altezza: float
    numero: int
    requisito: str = ""
    rif: str = ""
    note: str = ""


@dataclass
class Computo:
    titolo: str
    intestazione: list[tuple[str, str]]
    capitoli: list[Capitolo]
    infissi: list[Infisso] = field(default_factory=list)
    note: list[tuple[str, str]] = field(default_factory=list)


def _f(cell, bold=False, italic=False, size=9, color=None):
    cell.font = Font(name=FONT, bold=bold, italic=italic, size=size, color=color)


def _altezza(testo: str, larghezza_car: int = 95, riga_pt: float = 12.5) -> float:
    righe = sum(max(1, -(-len(p) // larghezza_car)) for p in testo.split("\n"))
    return max(14.0, righe * riga_pt)


def _foglio_computo(wb: Workbook, c: Computo) -> dict[str, str]:
    ws = wb.active
    ws.title = "Computo"
    larg = {"A": 6, "B": 9, "C": 70, "D": 8, "E": 9, "F": 9, "G": 9, "H": 12, "I": 7}
    for k, v in larg.items():
        ws.column_dimensions[k].width = v
    ws["A1"] = c.titolo
    _f(ws["A1"], bold=True, size=13)
    r = 2
    for k, v in c.intestazione:
        ws.cell(r, 1, k)
        ws.cell(r, 3, v)
        _f(ws.cell(r, 1), bold=True)
        _f(ws.cell(r, 3))
        ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = _altezza(v)
        r += 1
    r += 1
    testa = ["N.", "Codice", "Designazione dei lavori", "Par.ug.", "Lung.", "Larg.", "H/peso", "Quantità", "U.M."]
    for i, t in enumerate(testa, 1):
        x = ws.cell(r, i, t)
        _f(x, bold=True)
        x.fill = GRIGIO
        x.border = BORDO
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    riga_testa = r
    ws.freeze_panes = ws.cell(r + 1, 1)
    r += 1
    totali: dict[str, str] = {}
    n = 0
    for cap in c.capitoli:
        x = ws.cell(r, 1, f"{cap.codice} - {cap.titolo}")
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
        _f(x, bold=True, size=10)
        x.fill = GRIGIO
        r += 1
        for v in cap.voci:
            n += 1
            ws.cell(r, 1, n)
            ws.cell(r, 2, v.codice)
            tit = v.titolo + ("   [PROPOSTA - da confermare]" if v.proposta else "")
            ws.cell(r, 3, tit)
            for col in (1, 2, 3):
                _f(ws.cell(r, col), bold=True)
                ws.cell(r, col).alignment = Alignment(vertical="top", wrap_text=True)
                if v.proposta:
                    ws.cell(r, col).fill = GIALLO
            r += 1
            ws.cell(r, 3, v.descrizione)
            _f(ws.cell(r, 3), italic=True, size=8)
            ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = _altezza(v.descrizione, 105, 11)
            r += 1
            prima = r
            for rg in v.righe:
                ws.cell(r, 3, rg.descr)
                _f(ws.cell(r, 3))
                ws.cell(r, 3).alignment = Alignment(indent=1, wrap_text=True)
                for col, val in zip((4, 5, 6, 7), (rg.par, rg.lung, rg.larg, rg.h)):
                    if val is not None:
                        ws.cell(r, col, val)
                    ws.cell(r, col).number_format = "0" if col == 4 and val is not None and float(val).is_integer() else NUM_MISURA
                    _f(ws.cell(r, col))
                ws.cell(r, 8, f'=IF(COUNT(D{r}:G{r})=0,"",PRODUCT(D{r}:G{r}))')
                ws.cell(r, 8).number_format = NUM
                _f(ws.cell(r, 8))
                r += 1
            ultima = r - 1
            ws.cell(r, 3, f"Sommano {v.um}")
            ws.cell(r, 8, f"=SUM(H{prima}:H{ultima})")
            ws.cell(r, 9, v.um)
            for col in (3, 8, 9):
                _f(ws.cell(r, col), bold=True)
                ws.cell(r, col).border = Border(top=SOTTILE)
            ws.cell(r, 3).alignment = Alignment(horizontal="right")
            ws.cell(r, 8).number_format = NUM
            totali[v.codice] = f"H{r}"
            r += 2
    ws.print_title_rows = f"{riga_testa}:{riga_testa}"
    _pagina(ws)
    return totali


def _pagina(ws) -> None:
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.5
    ws.oddFooter.center.text = "Pagina &P di &N"


def _foglio_riepilogo(wb: Workbook, c: Computo, totali: dict[str, str]) -> None:
    ws = wb.create_sheet("Riepilogo")
    for k, v in {"A": 9, "B": 75, "C": 8, "D": 13}.items():
        ws.column_dimensions[k].width = v
    ws["A1"] = "Riepilogo delle quantità"
    _f(ws["A1"], bold=True, size=12)
    r = 3
    for i, t in enumerate(["Codice", "Voce", "U.M.", "Quantità"], 1):
        x = ws.cell(r, i, t)
        _f(x, bold=True)
        x.fill = GRIGIO
        x.border = BORDO
    r += 1
    for cap in c.capitoli:
        x = ws.cell(r, 1, f"{cap.codice} - {cap.titolo}")
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        _f(x, bold=True)
        r += 1
        for v in cap.voci:
            ws.cell(r, 1, v.codice)
            ws.cell(r, 2, v.titolo + (" [proposta]" if v.proposta else ""))
            ws.cell(r, 3, v.um)
            ws.cell(r, 4, f"=Computo!{totali[v.codice]}")
            ws.cell(r, 4).number_format = NUM
            for col in range(1, 5):
                _f(ws.cell(r, col))
                ws.cell(r, col).border = BORDO
                if v.proposta:
                    ws.cell(r, col).fill = GIALLO
            ws.cell(r, 2).alignment = Alignment(wrap_text=True)
            r += 1
    _pagina(ws)


def _foglio_infissi(wb: Workbook, c: Computo) -> None:
    if not c.infissi:
        return
    ws = wb.create_sheet("Abaco infissi")
    testa = ["Sigla", "Piano", "Prospetto", "Locale", "Tipo", "L (m)", "H (m)", "N.", "Sup. tot. (m²)",
             "Requisito", "Rif. relazione L.10", "Note"]
    for i, w in enumerate([7, 11, 9, 20, 30, 7, 7, 5, 10, 22, 16, 40], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws["A1"] = "Abaco degli infissi (misure del progetto: verificare sui vani murari prima dell'ordine)"
    _f(ws["A1"], bold=True, size=12)
    r = 3
    for i, t in enumerate(testa, 1):
        x = ws.cell(r, i, t)
        _f(x, bold=True)
        x.fill = GRIGIO
        x.border = BORDO
        x.alignment = Alignment(wrap_text=True, horizontal="center")
    r += 1
    prima = r
    for f in c.infissi:
        evid = f.note.startswith("!")
        vals = [f.sigla, f.piano, f.prospetto, f.locale, f.tipo, f.larghezza, f.altezza, f.numero,
                f"=F{r}*G{r}*H{r}", f.requisito, f.rif, f.note.lstrip("! ")]
        for i, val in enumerate(vals, 1):
            x = ws.cell(r, i, val)
            _f(x)
            x.border = BORDO
            x.alignment = Alignment(wrap_text=True, vertical="top")
            if i in (6, 7, 9):
                x.number_format = NUM
        if evid:
            for i in range(1, 13):
                ws.cell(r, i).fill = GIALLO
        r += 1
    ws.cell(r, 7, "Totale")
    ws.cell(r, 8, f"=SUM(H{prima}:H{r - 1})")
    ws.cell(r, 9, f"=SUM(I{prima}:I{r - 1})")
    ws.cell(r, 9).number_format = NUM
    for col in (7, 8, 9):
        _f(ws.cell(r, col), bold=True)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _foglio_note(wb: Workbook, c: Computo) -> None:
    if not c.note:
        return
    ws = wb.create_sheet("Note e fonti")
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 100
    ws["A1"] = "Note, fonti delle misure e punti da verificare"
    _f(ws["A1"], bold=True, size=12)
    r = 3
    for k, v in c.note:
        ws.cell(r, 1, k)
        ws.cell(r, 2, v)
        _f(ws.cell(r, 1), bold=True)
        _f(ws.cell(r, 2))
        ws.cell(r, 1).alignment = Alignment(vertical="top", wrap_text=True)
        ws.cell(r, 2).alignment = Alignment(vertical="top", wrap_text=True)
        ws.row_dimensions[r].height = _altezza(v, 110, 12.5)
        if k.startswith("!"):
            ws.cell(r, 1).value = k[1:]
            ws.cell(r, 1).fill = GIALLO
            ws.cell(r, 2).fill = GIALLO
        r += 1
    _pagina(ws)


def scrivi_computo(c: Computo, percorso: str | Path) -> dict[str, str]:
    """Scrive il computo; restituisce {codice voce: cella del totale nel foglio Computo}."""
    codici = [v.codice for cap in c.capitoli for v in cap.voci]
    doppi = {k for k in codici if codici.count(k) > 1}
    if doppi:
        raise ValueError(f"codici di voce ripetuti: {sorted(doppi)}")
    for cap in c.capitoli:
        for v in cap.voci:
            if not v.righe:
                raise ValueError(f"la voce {v.codice} non ha righe di misura")
    wb = Workbook()
    totali = _foglio_computo(wb, c)
    _foglio_riepilogo(wb, c, totali)
    _foglio_infissi(wb, c)
    _foglio_note(wb, c)
    Path(percorso).parent.mkdir(parents=True, exist_ok=True)
    wb.save(percorso)
    return totali


def quantita(v: Voce) -> float:
    """Quantita' della voce calcolata in Python (per i controlli e i test)."""
    tot = 0.0
    for rg in v.righe:
        vals = [x for x in (rg.par, rg.lung, rg.larg, rg.h) if x is not None]
        if vals:
            p = 1.0
            for x in vals:
                p *= x
            tot += p
    return tot
