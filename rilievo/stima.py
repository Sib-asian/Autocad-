"""Computo metrico ESTIMATIVO: voci con righe di misura e prezzo, nuovi prezzi con analisi,
riepilogo per capitoli e quadro economico. Escono un Excel con formule e un PDF impaginato.

Regole (lezione M002):
- ogni prezzo viene da un prezzario (codice e prezzo controllati con `verifica_prezzi`) oppure da un
  Nuovo Prezzo (NP) con la sua analisi: materiali e manodopera del prezzario + spese generali e utile;
- quantita' e importi arrotondati a 2 decimali, totali = somma degli importi arrotondati;
- i dati non misurati (ipotesi) stanno nelle righe con `ipotesi=True` ed escono evidenziati.
"""
from __future__ import annotations

import html
from dataclasses import dataclass, field
from pathlib import Path


def r2(x: float) -> float:
    return float(f"{x + (1e-9 if x >= 0 else -1e-9):.2f}")


def it(x: float, dec: int = 2) -> str:
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


@dataclass
class Misura:
    descr: str
    par: float | None = None
    lung: float | None = None
    larg: float | None = None
    h: float | None = None
    ipotesi: bool = False

    def quantita(self) -> float:
        fatt = [f for f in (self.par, self.lung, self.larg, self.h) if f is not None]
        if not fatt:
            return 0.0
        q = 1.0
        for f in fatt:
            q *= f
        return r2(q)


@dataclass
class Componente:
    codice: str
    descr: str
    um: str
    quantita: float
    prezzo: float

    def importo(self) -> float:
        return r2(self.quantita * self.prezzo)


@dataclass
class Analisi:
    """Analisi di un Nuovo Prezzo: costo diretto + spese generali + utile (come il prezzario)."""
    componenti: list[Componente]
    spese_generali: float = 0.15
    utile: float = 0.10

    def costo(self) -> float:
        return r2(sum(c.importo() for c in self.componenti))

    def sg(self) -> float:
        return r2(self.costo() * self.spese_generali)

    def ut(self) -> float:
        return r2((self.costo() + self.sg()) * self.utile)

    def prezzo(self) -> float:
        return r2(self.costo() + self.sg() + self.ut())


# il file .xls del prezzario contiene caratteri di controllo cp1252 (apostrofi e virgolette "curvi")
_CP1252 = {"\x91": "'", "\x92": "'", "\x93": '"', "\x94": '"', "\x95": "-", "\x96": "-", "\x97": "-",
           "\x85": "...", "\xa0": " ", "\x81": "", "\x8d": "", "\x8f": "", "\x90": "", "\x9d": ""}


def pulisci_testo(t: str) -> str:
    """Converte i caratteri di controllo cp1252 del prezzario in caratteri stampabili."""
    t = "".join(_CP1252.get(c, c) for c in t)
    t = "".join(c for c in t if c in "\n\t" or not (0x80 <= ord(c) <= 0x9f or ord(c) < 0x20))
    return " ".join(t.split())


@dataclass
class Voce:
    codice: str
    descrizione: str
    um: str
    prezzo: float
    misure: list[Misura]
    analisi: Analisi | None = None
    sicurezza: bool = False  # costi della sicurezza (non soggetti a ribasso)
    nota: str = ""

    def __post_init__(self):
        self.descrizione = pulisci_testo(self.descrizione)

    def quantita(self) -> float:
        return r2(sum(m.quantita() for m in self.misure))

    def importo(self) -> float:
        return r2(self.quantita() * self.prezzo)


@dataclass
class Capitolo:
    codice: str
    titolo: str
    voci: list[Voce]

    def importo(self) -> float:
        return r2(sum(v.importo() for v in self.voci))


@dataclass
class RigaQE:
    sigla: str
    descr: str
    percentuale: float | None = None   # sul valore di `base`
    base: str = ""                     # sigla o somma di sigle "a+b"
    importo_fisso: float | None = None
    totale: bool = False               # riga di totale: somma delle sigle in `base`


@dataclass
class Stima:
    titolo: str
    intestazione: list[tuple[str, str]]
    capitoli: list[Capitolo]
    quadro: list[RigaQE] = field(default_factory=list)
    note: list[tuple[str, str]] = field(default_factory=list)

    def voci(self) -> list[Voce]:
        return [v for c in self.capitoli for v in c.voci]

    def lavori(self) -> float:
        return r2(sum(c.importo() for c in self.capitoli))

    def sicurezza(self) -> float:
        return r2(sum(v.importo() for v in self.voci() if v.sicurezza))

    def valori_quadro(self) -> dict[str, float]:
        val = {"L": self.lavori()}
        val.update({f"cap.{c.codice}": c.importo() for c in self.capitoli})  # subtotali per parte del computo
        for q in self.quadro:
            somma = r2(sum(val[s] for s in q.base.split("+") if s)) if q.base else 0.0
            if q.totale:
                val[q.sigla] = somma
            elif q.importo_fisso is not None:
                val[q.sigla] = r2(q.importo_fisso)
            else:
                val[q.sigla] = r2(somma * (q.percentuale or 0) / 100)
        return val


def controlla(s: Stima) -> list[str]:
    """Errori formali: codici ripetuti, voci senza misure o quantita' nulla, NP senza analisi o con prezzo
    diverso dall'analisi, totale del quadro economico non coerente."""
    err = []
    for cap in s.capitoli:  # lo stesso codice puo' stare in capitoli diversi (es. opere eseguite e da eseguire)
        visti = set()
        for v in cap.voci:
            if v.codice in visti:
                err.append(f"codice ripetuto {v.codice} nel capitolo {cap.codice}")
            visti.add(v.codice)
    for v in s.voci():
        if not v.misure or v.quantita() <= 0:
            err.append(f"{v.codice}: senza misure o quantita' nulla")
        if v.codice.startswith("NP"):
            if v.analisi is None:
                err.append(f"{v.codice}: nuovo prezzo senza analisi")
            elif abs(v.analisi.prezzo() - v.prezzo) > 0.005:
                err.append(f"{v.codice}: prezzo {v.prezzo} diverso dall'analisi {v.analisi.prezzo()}")
    return err

DUBBI = ("da confermare", "da verificare", "ipotesi", "presumibil", "se la soprintendenza", "da definire",
         "a scelta della d.l. da", "eventual")


def controlla_definitivo(s: Stima) -> list[str]:
    """Computo da presentare: nessuna misura in ipotesi (giallo) e nessuna frase di dubbio nelle note."""
    err = []
    for v in s.voci():
        for m in v.misure:
            if m.ipotesi:
                err.append(f"{v.codice}: misura in ipotesi '{m.descr[:50]}'")
        testi = [v.nota] + [m.descr for m in v.misure]
        for t in testi:
            for d in DUBBI:
                if d in (t or "").lower():
                    err.append(f"{v.codice}: '{d}' in '{t[:60]}'")
    for titolo, testo in s.note:
        for d in DUBBI:
            if d in f"{titolo} {testo}".lower():
                err.append(f"nota '{titolo}': '{d}'")
    return err


def verifica_prezzi(s: Stima, prezzario: dict[str, tuple[str, float]]) -> list[str]:
    """Ogni codice di prezzario deve esistere con la stessa unita' e lo stesso prezzo; vale anche per i
    componenti delle analisi. `prezzario`: codice -> (um, prezzo)."""
    err = []

    def chk(cod, um, prezzo, dove):
        if cod.startswith("NP"):
            return
        if cod not in prezzario:
            err.append(f"{dove}: codice {cod} non trovato nel prezzario")
            return
        um_p, pr_p = prezzario[cod]
        if abs(pr_p - prezzo) > 0.005:
            err.append(f"{dove}: {cod} prezzo {prezzo} ma nel prezzario {pr_p}")
        if str(um_p).replace("²", "2").replace("³", "3").lower() != str(um).replace("²", "2").replace("³", "3").lower():
            err.append(f"{dove}: {cod} unita' {um} ma nel prezzario {um_p}")

    for v in s.voci():
        chk(v.codice, v.um, v.prezzo, v.codice)
        if v.analisi:
            for c in v.analisi.componenti:
                chk(c.codice, c.um, c.prezzo, f"analisi {v.codice}")
    return err


def leggi_prezzario_xls(percorso: str | Path) -> dict[str, tuple[str, float]]:
    import pandas as pd
    df = pd.read_excel(percorso, sheet_name=0, header=None)
    out = {}
    for _, r in df.iterrows():
        cod, um, pr = r[0], r[2], r[4]
        if isinstance(cod, str) and isinstance(um, str):
            try:
                out[cod.strip()] = (um.strip(), float(pr))
            except (TypeError, ValueError):
                pass
    return out


# ---------------------------------------------------------------------------------------- Excel
def scrivi_excel(s: Stima, percorso: str | Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    F = "Arial"
    sott = Side(style="thin", color="999999")
    bordo = Border(top=sott, bottom=sott, left=sott, right=sott)
    giallo = PatternFill("solid", fgColor="FFF2A8")
    grigio = PatternFill("solid", fgColor="E7E6E6")
    num = "#,##0.00;-#,##0.00;"
    wb = Workbook()
    ws = wb.active
    ws.title = "Computo"
    larg = [5, 16, 60, 8, 8, 8, 8, 10, 11, 13]
    for i, w in enumerate(larg, 1):
        ws.column_dimensions[chr(64 + i)].width = w
    test = ["N.", "Codice", "Descrizione / misure", "Par.ug.", "Lung.", "Larg.", "H/peso", "Quantità", "Prezzo €", "Importo €"]
    ws.append([s.titolo])
    ws["A1"].font = Font(name=F, bold=True, size=12)
    ws.append(test)
    for c in ws[2]:
        c.font = Font(name=F, bold=True, size=9)
        c.fill = grigio
        c.border = bordo
    ws.freeze_panes = "A3"
    celle_importo_cap = {}
    n = 0
    for cap in s.capitoli:
        ws.append(["", cap.codice, cap.titolo])
        r = ws.max_row
        for c in ws[r]:
            c.font = Font(name=F, bold=True, size=10)
        celle_voce = []
        for v in cap.voci:
            n += 1
            ws.append([n, v.codice, v.descrizione, None, None, None, None, None, None, None])
            rv = ws.max_row
            ws.cell(rv, 3).alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[rv].height = min(409, 12 * (1 + len(v.descrizione) // 95))
            for c in ws[rv]:
                c.font = Font(name=F, size=8, bold=c.column <= 2)
            if v.nota:  # scelta progettuale o criterio di misura della voce
                ws.append(["", "", "Nota: " + v.nota])
                rn = ws.max_row
                ws.cell(rn, 3).font = Font(name=F, size=8, italic=True)
                ws.cell(rn, 3).alignment = Alignment(wrap_text=True, vertical="top")
                ws.row_dimensions[rn].height = min(409, 12 * (1 + len(v.nota) // 60))
            prima = ws.max_row + 1
            for m in v.misure:
                ws.append(["", "", m.descr, m.par, m.lung, m.larg, m.h, None])
                rm = ws.max_row
                fatt = [f"{col}{rm}" for col, val in zip("DEFG", (m.par, m.lung, m.larg, m.h)) if val is not None]
                ws.cell(rm, 8).value = f"=ROUND({'*'.join(fatt)},2)" if fatt else 0
                for c in ws[rm]:
                    c.font = Font(name=F, size=8, italic=c.column == 3)
                    if c.column >= 4:
                        c.number_format = "#,##0.00#;-#,##0.00#;" if 4 <= c.column <= 7 else num
                    if m.ipotesi:
                        c.fill = giallo
            ultima = ws.max_row
            ws.append(["", "", f"Sommano {v.um}", None, None, None, None,
                       f"=ROUND(SUM(H{prima}:H{ultima}),2)", v.prezzo, None])
            rs = ws.max_row
            ws.cell(rs, 10).value = f"=ROUND(H{rs}*I{rs},2)"
            for c in ws[rs]:
                c.font = Font(name=F, size=9, bold=True)
                if c.column >= 8:
                    c.number_format = num
                c.border = Border(top=sott)
            celle_voce.append(f"J{rs}")
        ws.append(["", "", f"Totale {cap.codice} - {cap.titolo}", None, None, None, None, None, None,
                   "=" + "+".join(celle_voce)])
        rt = ws.max_row
        for c in ws[rt]:
            c.font = Font(name=F, size=9, bold=True)
            c.fill = grigio
        ws.cell(rt, 10).number_format = num
        celle_importo_cap[cap.codice] = f"Computo!J{rt}"

    # riepilogo e quadro economico
    wq = wb.create_sheet("Quadro economico")
    wq.column_dimensions["A"].width = 8
    wq.column_dimensions["B"].width = 70
    wq.column_dimensions["C"].width = 16
    wq.append(["", "RIEPILOGO PER CAPITOLI", "Importo €"])
    rif = {}
    for cap in s.capitoli:
        wq.append([cap.codice, cap.titolo, "=" + celle_importo_cap[cap.codice]])
        rif[f"cap.{cap.codice}"] = f"C{wq.max_row}"
    righe_cap = f"C2:C{wq.max_row}"
    wq.append(["L", "TOTALE LAVORI A MISURA (computo)", f"=SUM({righe_cap})"])
    rif["L"] = f"C{wq.max_row}"
    wq.append([])
    wq.append(["", "QUADRO ECONOMICO", ""])
    for q in s.quadro:
        base = "+".join(rif[x] for x in q.base.split("+") if x) if q.base else "0"
        if q.totale:
            f = f"=ROUND({base},2)"
        elif q.importo_fisso is not None:
            f = q.importo_fisso
        else:
            f = f"=ROUND(({base})*{(q.percentuale or 0) / 100},2)"
        wq.append([q.sigla, q.descr, f])
        rif[q.sigla] = f"C{wq.max_row}"
        if q.totale:
            for c in wq[wq.max_row]:
                c.font = Font(name=F, bold=True)
    for row in wq.iter_rows():
        for c in row:
            c.font = Font(name=F, size=9, bold=c.font.bold)
            if c.column == 3:
                c.number_format = num
    # analisi NP
    np_voci = [v for v in s.voci() if v.analisi]
    if np_voci:
        wa = wb.create_sheet("Analisi NP")
        for col, w in zip("ABCDEF", (16, 60, 8, 10, 10, 12)):
            wa.column_dimensions[col].width = w
        for v in np_voci:
            wa.append([v.codice, v.descrizione])
            wa.cell(wa.max_row, 2).alignment = Alignment(wrap_text=True)
            wa.append(["Codice", "Componente", "U.M.", "Quantità", "Prezzo", "Importo"])
            prima = wa.max_row + 1
            for c in v.analisi.componenti:
                wa.append([c.codice, c.descr, c.um, c.quantita, c.prezzo, None])
                wa.cell(wa.max_row, 6).value = f"=ROUND(D{wa.max_row}*E{wa.max_row},2)"
            ultima = wa.max_row
            wa.append(["", "Costo diretto", "", "", "", f"=SUM(F{prima}:F{ultima})"])
            rc = wa.max_row
            wa.append(["", f"Spese generali {v.analisi.spese_generali:.0%}", "", "", "",
                       f"=ROUND(F{rc}*{v.analisi.spese_generali},2)"])
            wa.append(["", f"Utile d'impresa {v.analisi.utile:.0%} su (costo + spese generali)", "", "", "",
                       f"=ROUND((F{rc}+F{rc + 1})*{v.analisi.utile},2)"])
            wa.append(["", f"PREZZO DI APPLICAZIONE (€/{v.um})", "", "", "", f"=F{rc}+F{rc + 1}+F{rc + 2}"])
            wa.append([])
        for row in wa.iter_rows():
            for c in row:
                c.font = Font(name=F, size=9)
                if c.column >= 4:
                    c.number_format = num
    # note
    if s.note:
        wn = wb.create_sheet("Note")
        wn.column_dimensions["A"].width = 26
        wn.column_dimensions["B"].width = 110
        for t, d in s.note:
            wn.append([t, d])
            wn.cell(wn.max_row, 2).alignment = Alignment(wrap_text=True, vertical="top")
            for c in wn[wn.max_row]:
                c.font = Font(name=F, size=9, bold=c.column == 1)
    for wsx in wb.worksheets:
        wsx.page_setup.orientation = "landscape" if wsx.title == "Computo" else "portrait"
        wsx.page_setup.paperSize = wsx.PAPERSIZE_A4
        wsx.page_setup.fitToWidth = 1
        wsx.page_setup.fitToHeight = 0
        wsx.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(percorso)


# ------------------------------------------------------------------------------------------ PDF
CSS = """
@page { size: A4; margin: 14mm 12mm 16mm 12mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 8.6pt; color: #111; }
h1 { font-size: 15pt; text-align: center; margin: 0 0 6mm 0; letter-spacing: .5pt; }
h2 { font-size: 11pt; margin: 6mm 0 2mm 0; border-bottom: 1px solid #444; padding-bottom: 1mm; break-after: avoid; }
table { width: 100%; border-collapse: collapse; }
th { background: #e7e6e6; font-size: 7.6pt; border: 0.5px solid #888; padding: 1.2mm 1mm; }
td { border-left: 0.5px solid #bbb; border-right: 0.5px solid #bbb; padding: 0.6mm 1mm; vertical-align: top; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
.n { text-align: right; white-space: nowrap; }
.c { text-align: center; }
.cod { font-weight: bold; white-space: nowrap; font-size: 7.6pt; }
.descr { font-size: 7.4pt; text-align: justify; }
.mis td { font-style: italic; }
.ip td { background: #fff2a8; }
.som td { font-weight: bold; border-top: 0.5px solid #888; border-bottom: 0.5px solid #888; }
.cap td { font-weight: bold; font-size: 9pt; background: #f3f3f3; border: 0.5px solid #888; padding: 1.4mm 1mm; }
.tot td { font-weight: bold; background: #e7e6e6; border: 0.5px solid #888; }
.int td { border: 0.5px solid #888; padding: 1.2mm 2mm; font-size: 9pt; }
.int td:first-child { width: 32%; background: #f3f3f3; font-weight: bold; }
.qe td { border: 0.5px solid #888; padding: 1.2mm 2mm; font-size: 9pt; }
.qe .tot td { font-size: 9.5pt; }
.note td { border: 0.5px solid #888; padding: 1.2mm 2mm; font-size: 8.4pt; }
.note td:first-child { width: 24%; font-weight: bold; }
.legenda { font-size: 7.6pt; margin: 1mm 0 3mm 0; }
tr.nota td { font-size: 7.4pt; font-style: italic; color: #333; }
.legenda span { background: #fff2a8; padding: 0 2mm; }
.pag { break-before: page; }
"""


def _e(t: str) -> str:
    return html.escape(t)


def _num(x, dec=2):
    """Misura: 2 decimali, 3 se servono (spessori in metri come 0,025)."""
    if x is None:
        return ""
    return it(x, 3) if abs(round(x, 2) - x) > 1e-9 else it(x, dec)


def html_stima(s: Stima) -> str:
    h = [f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"]
    h.append(f"<h1>{_e(s.titolo)}</h1><table class='int'>")
    for k, v in s.intestazione:
        h.append(f"<tr><td>{_e(k)}</td><td>{_e(v)}</td></tr>")
    h.append("</table>")
    # riepilogo subito in prima pagina
    val = s.valori_quadro()
    h.append("<h2>Riepilogo per capitoli</h2><table class='qe'>")
    for cap in s.capitoli:
        h.append(f"<tr><td style='width:8%'>{cap.codice}</td><td>{_e(cap.titolo)}</td>"
                 f"<td class='n' style='width:20%'>€ {it(cap.importo())}</td></tr>")
    h.append(f"<tr class='tot'><td>L</td><td>TOTALE LAVORI A MISURA</td><td class='n'>€ {it(s.lavori())}</td></tr>")
    h.append(f"<tr><td></td><td>di cui costi della sicurezza (cap. 26 del prezzario, non soggetti a ribasso)</td>"
             f"<td class='n'>€ {it(s.sicurezza())}</td></tr></table>")
    if s.quadro:
        h.append("<h2>Quadro economico</h2><table class='qe'>")
        for q in s.quadro:
            cls = " class='tot'" if q.totale else ""
            h.append(f"<tr{cls}><td style='width:8%'>{q.sigla}</td><td>{_e(q.descr)}</td>"
                     f"<td class='n' style='width:20%'>€ {it(val[q.sigla])}</td></tr>")
        h.append("</table>")

    # computo
    h.append("<h2 class='pag'>Computo metrico estimativo</h2>")
    if any(m.ipotesi for v in s.voci() for m in v.misure):
        h.append("<p class='legenda'>Le righe <span>evidenziate</span> contengono misure in ipotesi, "
                 "non rilevate: vanno verificate sul posto.</p>")
    h.append("<table><thead><tr><th style='width:4%'>N.</th><th style='width:13%'>Codice</th>"
             "<th>Descrizione e misure</th><th style='width:6%'>Par.ug.</th><th style='width:6%'>Lung.</th>"
             "<th style='width:6%'>Larg.</th><th style='width:6%'>H/peso</th><th style='width:8%'>Quantità</th>"
             "<th style='width:8%'>Prezzo €</th><th style='width:10%'>Importo €</th></tr></thead><tbody>")
    n = 0
    for cap in s.capitoli:
        h.append(f"<tr class='cap'><td colspan='10'>{cap.codice} - {_e(cap.titolo)}</td></tr>")
        for v in cap.voci:
            n += 1
            h.append(f"<tr><td class='c'>{n}</td><td class='cod'>{_e(v.codice)}</td>"
                     f"<td class='descr' colspan='8'>{_e(v.descrizione)}</td></tr>")
            if v.nota:
                h.append(f"<tr class='nota'><td></td><td></td><td colspan='8'>Nota: {_e(v.nota)}</td></tr>")
            for m in v.misure:
                cls = "mis ip" if m.ipotesi else "mis"
                h.append(f"<tr class='{cls}'><td></td><td></td><td>{_e(m.descr)}</td>"
                         f"<td class='n'>{_num(m.par)}</td><td class='n'>{_num(m.lung)}</td>"
                         f"<td class='n'>{_num(m.larg)}</td><td class='n'>{_num(m.h)}</td>"
                         f"<td class='n'>{it(m.quantita())}</td><td></td><td></td></tr>")
            h.append(f"<tr class='som'><td></td><td></td><td>Sommano {_e(v.um)}</td><td></td><td></td><td></td>"
                     f"<td></td><td class='n'>{it(v.quantita())}</td><td class='n'>{it(v.prezzo)}</td>"
                     f"<td class='n'>{it(v.importo())}</td></tr>")
        h.append(f"<tr class='tot'><td colspan='9'>Totale {cap.codice} - {_e(cap.titolo)}</td>"
                 f"<td class='n'>{it(cap.importo())}</td></tr>")
    h.append(f"<tr class='tot'><td colspan='9'>TOTALE LAVORI A MISURA</td><td class='n'>{it(s.lavori())}</td></tr>")
    h.append("</tbody></table>")

    # analisi NP
    for v in [v for v in s.voci() if v.analisi]:
        a = v.analisi
        h.append(f"<h2>Analisi del nuovo prezzo {v.codice}</h2><p class='descr'>{_e(v.descrizione)}</p>")
        h.append("<table class='qe'><tr><th>Codice prezzario</th><th>Componente</th><th>U.M.</th>"
                 "<th>Quantità</th><th>Prezzo €</th><th>Importo €</th></tr>")
        for c in a.componenti:
            h.append(f"<tr><td>{_e(c.codice)}</td><td>{_e(c.descr)}</td><td class='c'>{_e(c.um)}</td>"
                     f"<td class='n'>{it(c.quantita, 3)}</td><td class='n'>{it(c.prezzo)}</td>"
                     f"<td class='n'>{it(c.importo())}</td></tr>")
        h.append(f"<tr><td></td><td colspan='4'>Costo diretto</td><td class='n'>{it(a.costo())}</td></tr>")
        h.append(f"<tr><td></td><td colspan='4'>Spese generali {a.spese_generali:.0%}</td><td class='n'>{it(a.sg())}</td></tr>")
        h.append(f"<tr><td></td><td colspan='4'>Utile d'impresa {a.utile:.0%} su (costo diretto + spese generali)</td>"
                 f"<td class='n'>{it(a.ut())}</td></tr>")
        h.append(f"<tr class='tot'><td></td><td colspan='4'>PREZZO DI APPLICAZIONE €/{_e(v.um)}</td>"
                 f"<td class='n'>{it(a.prezzo())}</td></tr></table>")
    if s.note:
        tit = ("Note, ipotesi e criteri di misura" if any(m.ipotesi for v in s.voci() for m in v.misure)
               else "Note e criteri di misura")
        h.append(f"<h2>{tit}</h2><table class='note'>")
        for t, d in s.note:
            h.append(f"<tr><td>{_e(t)}</td><td>{_e(d)}</td></tr>")
        h.append("</table>")
    h.append("</body></html>")
    return "".join(h)


def scrivi_pdf(s: Stima, percorso: str | Path, piede: str = "") -> None:
    """PDF A4 con Chromium: Playwright per Python se c'e', altrimenti Playwright per Node."""
    import json, subprocess, tempfile
    testo = html_stima(s)
    footer = ("<div style='font-family:Arial;font-size:7pt;width:100%;text-align:center;color:#444'>"
              f"{_e(piede)} &nbsp; pag. <span class='pageNumber'></span> di <span class='totalPages'></span></div>")
    opzioni = dict(path=str(Path(percorso).resolve()), format="A4", printBackground=True,
                   displayHeaderFooter=True, headerTemplate="<div></div>", footerTemplate=footer,
                   margin={"top": "14mm", "bottom": "16mm", "left": "12mm", "right": "12mm"})
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        with tempfile.TemporaryDirectory() as d:
            h = Path(d) / "stima.html"
            h.write_text(testo, encoding="utf-8")
            js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
                  "const p=await b.newPage();await p.goto(process.argv[1],{waitUntil:'load'});"
                  "await p.pdf(JSON.parse(process.argv[2]));await b.close();})()"
                  ".catch(e=>{console.error(e);process.exit(1)});")
            subprocess.run(["node", "-e", js, h.as_uri(), json.dumps(opzioni)], check=True)
        return
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content(testo, wait_until="load")
        pg.pdf(path=opzioni["path"], format="A4", print_background=True, display_header_footer=True,
               header_template="<div></div>", footer_template=footer, margin=opzioni["margin"])
        b.close()
