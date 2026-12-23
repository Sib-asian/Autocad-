"""Lettura e controllo del PDF DOCFA (file di scambio importabile in DOCFA 4.00.x).

Il PDF prodotto da DOCFA porta i dati come annotazioni di testo (/Contents = record a larghezza fissa):
  NCVxxx.DAT  quadri A, C, L, M, N (1N parte I), P, U (1N parte II, sottotipi H e I)
  NMVxxx.DAT  dati metrici per subalterno (R1, tipologie A/F con superficie)
  EPVxxx.DAT  elenco subalterni dell'elaborato planimetrico
  N9xxxxxx.001 / N0xxxxxx.001  poligoni della planimetria (una annotazione per scheda)
Le planimetrie sono immagini a 1 bit CCITT G4 1654x2340 px (A4 a 200 dpi).
Coordinate dei poligoni: decimi di millimetro sul foglio (A4 = 2100 x 2970), origine in basso a sinistra;
a 1:200 un'unita' vale 0,02 m.

Lezione D001: i poligoni erano spostati di 2 m rispetto al disegno e nessun controllo formale lo segnala.
`controlla` misura lo scostamento tra poligoni e disegno e lo dichiara errore sopra 0,10 m.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

FOGLIO_W, FOGLIO_H = 2100, 2970  # decimi di mm, A4 verticale


@dataclass
class Poligono:
    ident: str
    tipo: str = "?"          # A ambienti, F aree scoperte, ...
    punti: list = field(default_factory=list)
    n_dichiarati: int = 0
    record_area: str = ""

    def chiuso(self) -> bool:
        return len(self.punti) > 2 and self.punti[0] == self.punti[-1]

    def area_m2(self, scala: int = 200) -> float:
        p = self.punti
        s = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(p, p[1:]))
        u = scala / 10000.0  # 0,1 mm sul foglio -> metri
        return abs(s) / 2 * u * u

    def area_dichiarata_m2(self) -> float | None:
        m = re.match(r"14\d{6}AR[A-Z] (\d{15})", self.record_area)
        return int(m.group(1)) / 100 if m else None


def poligoni(contenuto: str) -> list[Poligono]:
    """Poligoni di un file N9xxxxxx.001 (righe separate da CR, 79 colonne, flag di continuazione in col. 79)."""
    righe = contenuto.replace("\n", "").split("\r")
    out, i, cur = [], 0, None
    while i < len(righe):
        r = righe[i]
        if r.startswith("21") and r[8:9] == "2":
            n = int(r[9:13]); corpo = r[13:78]; j = i
            while j + 1 < len(righe) and righe[j][78:79] == "1":
                j += 1; corpo += " " + righe[j][2:78]
            pts = [(int(g[:6]), int(g[6:])) for g in re.findall(r"(\d{12})", corpo)][:n]
            cur = Poligono(r[2:8], punti=pts, n_dichiarati=n); out.append(cur); i = j
        elif r.startswith("14") and r[8:10] == "AR" and cur is not None:
            cur.tipo = r[10]; cur.record_area = r
        i += 1
    return out


def stringa_pdf(s: str) -> str:
    """Stringa letterale PDF come la scrive DOCFA: CR come \\r, byte non ASCII in ottale (es. \\377)."""
    out = []
    for c in s:
        k = ord(c)
        if k > 255:
            raise ValueError(f"carattere non ammesso nel tracciato DOCFA: {c!r}")
        if c in "\\()":
            out.append("\\" + c)
        elif c == "\r":
            out.append("\\r")
        elif c == "\n":
            out.append("\\n")
        elif k < 32 or k > 126:
            out.append("\\%03o" % k)
        else:
            out.append(c)
    return "(" + "".join(out) + ")"


def scostamento(img: np.ndarray, polys: list[Poligono], raggio: int = 160, passo: int = 2) -> tuple[tuple[int, int], float, float]:
    """Spostamento (unita' DOCFA) che porta i bordi dei poligoni sulle linee del disegno.

    Ritorna (dx, dy), distanza media a spostamento nullo e distanza media al migliore (in pixel).
    """
    import cv2

    h, w = img.shape
    k = w / FOGLIO_W
    dist = cv2.distanceTransform((img >= 128).astype(np.uint8), cv2.DIST_L2, 3)
    campioni = []
    for p in polys:
        for (x1, y1), (x2, y2) in zip(p.punti, p.punti[1:]):
            n = max(2, int(np.hypot(x2 - x1, y2 - y1) / 4))
            for t in np.linspace(0, 1, n):
                campioni.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    c = np.array(campioni, float)

    def media(dx, dy):
        px = np.clip(((c[:, 0] + dx) * k).round().astype(int), 0, w - 1)
        py = np.clip(((FOGLIO_H - (c[:, 1] + dy)) * k).round().astype(int), 0, h - 1)
        return float(dist[py, px].mean())

    zero = media(0, 0)
    best = min(((media(dx, dy), dx, dy) for dy in range(-raggio, raggio + 1, passo * 4)
                for dx in range(-raggio, raggio + 1, passo * 4)))
    _, bx, by = best
    best = min(((media(dx, dy), dx, dy) for dy in range(by - 8, by + 9) for dx in range(bx - 8, bx + 9)))
    return (best[1], best[2]), zero, best[0]


def leggi(path: str) -> dict:
    """{titolo annotazione: (pagina 0-based, contenuto)} e immagini delle pagine con poligoni."""
    import pymupdf

    d = pymupdf.open(path)
    ann = {}
    for i, p in enumerate(d):
        for a in p.annots():
            ann[a.info["title"]] = (i, a.info["content"])
    return {"doc": d, "annotazioni": ann}


def immagine_pagina(doc, pagina: int) -> np.ndarray:
    import pymupdf

    xr = doc[pagina].get_images()[0][0]
    pix = pymupdf.Pixmap(doc, xr)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).copy()


def controlla(path: str, scala: int = 200, tolleranza_m: float = 0.10) -> list[str]:
    """Controlli che il controllo formale DOCFA non fa: righe di esito, 'ERRORE' davanti ai problemi."""
    r = leggi(path)
    doc, ann = r["doc"], r["annotazioni"]
    esito = []
    u = scala / 10000.0
    for titolo, (pg, cont) in sorted(ann.items()):
        if not re.match(r"N[09]\d{6}\.\d{3}$", titolo):
            continue
        ps = poligoni(cont)
        img = immagine_pagina(doc, pg)
        for p in ps:
            a, ad = p.area_m2(scala), p.area_dichiarata_m2()
            ok = p.chiuso() and len(p.punti) == p.n_dichiarati and ad is not None and abs(a - ad) < 0.02
            sc = p.record_area[37:40]
            if sc != f"{scala:03d}":   # lezione D003: con '002' al posto di '200' DOCFA non carica la scheda
                esito.append(f"ERRORE pag. {pg + 1} {titolo} poligono {p.tipo}: scala nel record area '{sc}', "
                             f"deve essere '{scala:03d}'")
            esito.append(f"{'' if ok else 'ERRORE '}pag. {pg + 1} {titolo} poligono {p.tipo}: {len(p.punti)} vertici, "
                         f"chiuso {'si' if p.chiuso() else 'NO'}, area {a:.2f} m2 (dichiarata {ad})")
        (dx, dy), d0, d1 = scostamento(img, ps)
        # px -> m: un pixel vale FOGLIO_W / larghezza unita' DOCFA
        m_px = FOGLIO_W / img.shape[1] * u
        sp = np.hypot(dx, dy) * u
        # lezione D003: con i muri tagliati come vuole il DPR 138/98 (meta' dei muri in comune, max 50 cm dei
        # perimetrali) i bordi stanno dentro lo spessore dei muri, non sulle linee: va bene se a spostamento
        # nullo il poligono dista in media al piu' 0,25 m dalle linee del disegno.
        vicino = d0 * m_px <= 0.25
        msg = (f"pag. {pg + 1} {titolo}: distanza media poligoni-linee {d0 * m_px:.2f} m; "
               f"miglior adattamento {dx * u:+.2f} m, {dy * u:+.2f} m")
        errore = sp > tolleranza_m and not vicino
        esito.append(("ERRORE " if errore else "") + msg +
                     (f" -> spostare i vertici di ({dx}, {dy}) unita'" if errore else ""))
    for titolo, (pg, cont) in ann.items():
        if titolo.startswith("NCV") and titolo.endswith(".DAT"):
            righe = [x.lstrip("\n") for x in cont.split("\r")]
            for x in righe:
                if x[7:8] == "U" and x[16:17] == "H" and x[246:247] != "C":
                    sub = x[20:40]
                    if x[157:159].strip("0") and x[183:185] != x[157:159]:
                        esito.append(f"ERRORE {titolo} quadro U {sub.strip()}: pertinenze scoperte {x[157:159]} "
                                     f"non ripetute nel campo 175-185 ({x[174:185]}) -> avviso W1022")
    esito += legame_schede(ann)
    esito += coerenza_superfici(ann)
    esito += coerenza_quadri(doc, ann)
    return esito


def superficie_catastale(a: float, f: float) -> int:
    """DPR 138/98 (gruppo R): vani al 100%, area scoperta esclusiva al 10% fino alla superficie dei vani, 2% oltre."""
    return round(a + 0.10 * min(f, a) + 0.02 * max(0.0, f - a))


def legame_schede(ann: dict) -> list[str]:
    """Lezione D003: DOCFA lega la scheda all'unita' con il numero della planimetria scritto nel record C
    dell'unita' (colonne 221-227, lo stesso numero del file Nxxxxxxx.001). Se manca, la scheda non si
    carica (Plan. e Polig. vuoti in Gestione Elaborati Grafici)."""
    esito = []
    schede = {t[1:8] for t in ann if re.match(r"N[09]\d{6}\.\d{3}$", t)}
    citate = set()
    for titolo, (_pg, cont) in ann.items():
        if not (titolo.startswith("NCV") and titolo.endswith(".DAT")):
            continue
        for x in (r.lstrip("\n") for r in cont.split("\r")):
            if x[7:8] == "C" and len(x) > 228 and x[24:25] in "CV":
                ident = x[220:227]
                sub = x[41:45].lstrip("0") or "0"
                if ident.strip("0"):
                    citate.add(ident)
                    ok = ident in schede
                    esito.append(f"{'' if ok else 'ERRORE '}sub {sub}: planimetria n. {ident}"
                                 + ("" if ok else " -> nel PDF non c'e' la scheda con questo numero"))
                elif schede:
                    esito.append(f"ERRORE sub {sub}: nessun numero di planimetria nel record C (col. 221-227): "
                                 "DOCFA non carica la scheda")
    for ident in sorted(schede - citate):
        esito.append(f"ERRORE scheda N{ident}: non e' collegata a nessuna unita' del quadro U")
    return esito


def superficie_catastale_t(d: dict) -> int:
    """DPR 138/98 gruppo T (C/1 escluso): A 100%, accessori indiretti B 50% e C 25%, balconi/portici D-E 10%,
    area scoperta esclusiva F 10%."""
    return round(d.get("A", 0) + 0.5 * d.get("B", 0) + 0.25 * d.get("C", 0)
                 + 0.10 * (d.get("D", 0) + d.get("E", 0) + d.get("F", 0)))


def dati_unita(ann: dict) -> dict:
    """{sub: {A, F (dati metrici), pert_U (due campi del quadro U), sup_cat (quadro C)}} dal PDF DOCFA."""
    u: dict = {}
    for titolo, (_pg, cont) in ann.items():
        for x in (r.lstrip("\n") for r in cont.split("\r")):
            if len(x) < 20:
                continue
            sub = x[8:11]
            if titolo.startswith("NMV") and re.match(r"[RPT]\d", x[17:19]):
                d = u.setdefault(sub, {})
                d["gruppo"] = x[17]
                for tipo, mq in re.findall(r"([A-Z])(\d{5})\d{8}", x[19:]):
                    d[tipo] = d.get(tipo, 0) + int(mq)
            elif titolo.startswith("NCV") and x[7:8] == "C" and x[24:25] == "C":
                m = re.search(r"\s(\d+,\d)(\d{5})(\d{10})\s", x) or \
                    re.search(r"[ABC]\d{4}[ \d,]{6}\d(\d{5})(\d{10})", x[100:])
                if m:
                    u.setdefault(sub, {})["sup_cat"] = int(m.group(m.lastindex - 1))
            elif titolo.startswith("NCV") and x[7:8] == "U" and x[16:17] == "H" and x[246:247] != "C":
                u.setdefault(sub, {})["pert_U"] = (int(x[157:159] or 0), int(x[183:185] or 0))
    return u


def coerenza_superfici(ann: dict) -> list[str]:
    """Lezione D001 (rev. 2): cortile diviso tra due unita'. Poligono F, dati metrici, quadro U e superficie
    catastale devono dire la stessa cosa, altrimenti W1022 o classamento sbagliato."""
    esito = []
    unita = dati_unita(ann)
    schede = []
    for titolo, (_pg, cont) in sorted(ann.items()):
        if re.match(r"N[09]\d{6}\.\d{3}$", titolo):
            ps = poligoni(cont)
            schede.append((titolo, sum(p.area_m2() for p in ps if p.tipo == "A"),
                           sum(p.area_m2() for p in ps if p.tipo == "F")))
    for sub, d in sorted(unita.items()):
        if "A" not in d:
            continue
        a, f = d["A"], d.get("F", 0)
        nome = f"sub {int(sub)}"
        gruppo_t = d.get("gruppo") == "T"
        pert = d.get("pert_U")
        if pert is not None:
            ok = pert[0] == pert[1] == f
            esito.append(f"{'' if ok else 'ERRORE '}{nome}: area scoperta dati metrici {f} m2, quadro U {pert[0]} e {pert[1]}"
                         + ("" if ok else " -> devono essere uguali (W1022)"))
        sc = d.get("sup_cat")
        if sc is not None:
            att = superficie_catastale_t(d) if gruppo_t else superficie_catastale(a, f)
            dett = ", ".join(f"{k} {d[k]}" for k in "ABCDEF" if d.get(k))
            esito.append(f"{'' if abs(sc - att) <= 1 else 'ERRORE '}{nome}: superficie catastale {sc} m2 "
                         f"(da dati metrici {dett} = {att})")
        sch = [s for s in schede if round(s[1]) == a]
        if gruppo_t and len(sch) == 1:
            esito.append(f"{nome}: poligono A in {sch[0][0]} {sch[0][1]:.2f} m2, dati metrici {a} m2")
            continue
        if len(sch) == 1:
            t, _, fp = sch[0]
            ok = round(fp) == f
            esito.append(f"{'' if ok else 'ERRORE '}{nome}: poligono F in {t} {fp:.2f} m2, dati metrici {f} m2")
        else:
            esito.append(f"ERRORE {nome}: nessuna scheda con poligono A di {a} m2 (o piu' d'una)")
    return esito


def quadro_b_stampato(doc) -> dict:
    """Numeri del Quadro B letti dalla prima pagina stampata: unita' in soppressione/variazione/costituzione,
    numero del Tipo Mappale e causale."""
    ws = sorted(doc[0].get_text("words"), key=lambda w: (round(w[1]), w[0]))
    stessa_riga = lambda w, y: abs(w[1] - y) < 3
    out = {"soppressione": 0, "variazione": 0, "costituzione": 0, "tipo_mappale": "", "causale": ""}
    for w in ws:
        if w[4] in ("soppressione", "variazione", "costituzione") and w[0] > 400:
            dopo = [v for v in ws if stessa_riga(v, w[1]) and v[0] > w[0] + 60 and v[4].isdigit()]
            out[w[4]] = int(dopo[0][4]) if dopo else 0
        elif w[4] == "Mappale":
            dopo = sorted((v for v in ws if stessa_riga(v, w[1]) and w[0] < v[0] < w[0] + 120), key=lambda v: v[0])
            num = [v[4] for v in dopo if v[4].isdigit()]
            out["tipo_mappale"] = num[0] if num else ""
        elif w[4] == "Causali:":
            dopo = sorted((v for v in ws if stessa_riga(v, w[1]) and v[0] > w[0]), key=lambda v: v[0])
            out["causale"] = " ".join(v[4] for v in dopo).lower()
    return out


def coerenza_quadri(doc, ann: dict) -> list[str]:
    """Quadro B stampato contro le righe del Quadro U: ogni unita' soppressa, variata o costituita deve avere
    la sua riga (S, V, C). Un ampliamento senza Tipo Mappale viene segnalato."""
    righe = []
    for titolo, (pg, cont) in ann.items():
        if titolo.startswith("NCV") and titolo.endswith(".DAT"):
            righe += [x.lstrip("\n") for x in cont.split("\r") if x.lstrip("\n")[7:8] == "C"]
    if not righe:
        return []
    ops = {"soppressione": "S", "variazione": "V", "costituzione": "C"}
    b = quadro_b_stampato(doc)
    esito = []
    for chiave, op in ops.items():
        n_u = sum(1 for x in righe if x[24:25] == op)
        ok = n_u == b[chiave]
        esito.append(f"{'' if ok else 'ERRORE '}Quadro B unita' in {chiave} {b[chiave]}, righe '{op}' nel Quadro U {n_u}")
    if "ampliamento" in b["causale"] and not b["tipo_mappale"]:
        esito.append("ERRORE causale 'ampliamento' senza Tipo Mappale: se cambia la sagoma serve prima il Pregeo approvato")
    if b["tipo_mappale"]:
        esito.append(f"VERIFICA Tipo Mappale n. {b['tipo_mappale']}: deve essere il protocollo di APPROVAZIONE del Pregeo, "
                     "non il numero dell'estratto di mappa")
    return esito
