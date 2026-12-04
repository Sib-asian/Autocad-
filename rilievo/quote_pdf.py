"""Quote disegnate direttamente sul PDF di una planimetria catastale (pratiche Q001, Q002).

Le misure si leggono sulla scansione raddrizzata (pixel), la scala viene dalla barra "10 metri" del PDF.
Le quote si disegnano in coordinate della pagina (vettoriali, sottili, nere), seguendo l'eventuale rotazione della
scansione. Opzionale: seconda pagina A4 con la pianta ingrandita esattamente alla scala voluta (es. 1:100).
"""
from __future__ import annotations

import math

import numpy as np
import pymupdf

PT_MM = 25.4 / 72


class Mappa:
    """Da coordinate della scansione raddrizzata (u, v in pixel) a coordinate della pagina PDF (punti)."""

    def __init__(self, pagina, crop_xy, crop_wh, angolo_gradi: float):
        import cv2
        xr = pagina.get_images()[0][0]
        self.r = pagina.get_image_rects(xr)[0]
        info = pagina.parent.extract_image(xr)
        self.sx = info["width"] / self.r.width
        self.sy = info["height"] / self.r.height
        w, h = crop_wh
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angolo_gradi, 1)
        self.inv = cv2.invertAffineTransform(M)
        self.x0, self.y0 = crop_xy

    def __call__(self, u, v):
        cx, cy = self.inv @ np.array([u, v, 1.0])
        return pymupdf.Point(self.r.x0 + (cx + self.x0) / self.sx, self.r.y0 + (cy + self.y0) / self.sy)


def quota(page, a, b, testo, h=2.6, lw=0.15, tacca=1.2, lato=-1, est=None, pos=0.5, verso=None, centro=None):
    """Linea di quota da a a b (punti pagina), tacche oblique, testo sopra la linea.
    est: coppie (da, a) di linee di richiamo opzionali; pos: posizione del testo lungo la linea (0..1)."""
    page.draw_line(a, b, color=(0, 0, 0), width=lw)
    ang = math.atan2(b.y - a.y, b.x - a.x)
    for p in (a, b):  # tacca a 45 gradi
        d = (math.cos(ang + math.pi / 4) * tacca / 2, math.sin(ang + math.pi / 4) * tacca / 2)
        page.draw_line(pymupdf.Point(p.x - d[0], p.y - d[1]), pymupdf.Point(p.x + d[0], p.y + d[1]),
                       color=(0, 0, 0), width=lw * 1.6)
    for p, q in est or []:
        page.draw_line(p, q, color=(0, 0, 0), width=lw)
    larg = pymupdf.get_text_length(testo, fontname="helv", fontsize=h)
    m = pymupdf.Point(a.x + (b.x - a.x) * pos, a.y + (b.y - a.y) * pos)
    gradi = math.degrees(ang)
    if centro is None and (gradi > 90 or gradi <= -90):  # il testo si legge sempre da sinistra o dal basso
        gradi -= 180 if gradi > 0 else -180
    t = math.radians(gradi)
    ux, uy = math.cos(t), math.sin(t)
    nx, ny = uy, -ux  # normale verso "sopra" il testo
    off = h * 0.25
    if verso is not None and ((verso.x - m.x) * nx + (verso.y - m.y) * ny) < 0:
        off = -(h + off)  # testo dalla parte del punto `verso` (l'interno del vano)
    base = pymupdf.Point(m.x - ux * larg / 2 + nx * off, m.y - uy * larg / 2 + ny * off)
    if centro is not None:  # posizione del testo gia' scelta (libera da muri, scritte e altre quote)
        base = pymupdf.Point(centro.x - ux * larg / 2 - nx * h * 0.35, centro.y - uy * larg / 2 - ny * h * 0.35)
    page.insert_text(base, testo, fontsize=h, fontname="helv", color=(0, 0, 0),
                     morph=(base, pymupdf.Matrix(-gradi)))


def pagina_in_scala(doc, src_page, clip, fattore: float, titolo: str | None = None, sorgente=None, pno: int = 0):
    """Nuova pagina A4 (verticale o orizzontale) con il ritaglio `clip` ingrandito di `fattore`."""
    if sorgente is None:
        pno = src_page.number
        sorgente = pymupdf.open("pdf", doc.tobytes())  # copia con le quote gia' disegnate
    w, h = clip.width * fattore, clip.height * fattore
    A4 = (595.28, 841.89)
    pw, ph = (A4 if w <= A4[0] - 40 else A4[::-1])
    p = doc.new_page(width=pw, height=ph)
    r = pymupdf.Rect((pw - w) / 2, (ph - h) / 2, (pw + w) / 2, (ph + h) / 2)
    p.show_pdf_page(r, sorgente, pno, clip=clip)
    return p


def quota_planimetria(pdf: str, conf: str, out: str, px_m: float | None = None, scala: int | None = 100) -> str:
    """Disegna sul PDF le quote del file di configurazione (CROP, WH, ANGOLO, Q, TOTALI, CLIP: vedi
    pratiche/Q001/modello/quote.py) e, se `scala`, aggiunge la pagina con la pianta a quella scala."""
    import runpy
    c = runpy.run_path(conf)
    doc = pymupdf.open(pdf)
    pg = doc[0]
    px_m = px_m or metri_per_pixel(pg)
    m = Mappa(pg, c["CROP"], c["WH"], c["ANGOLO"])
    fattore = (1000 / (1 / px_m / m.sx * PT_MM)) / (scala or 100)  # ingrandimento della pagina in scala
    stile = {"h": c.get("TESTO_PT", 5.2) / fattore, "lw": 0.35 / fattore, "tacca": 2.6 / fattore}  # 1,8 mm a 1:100
    Q = list(c.get("Q", []))
    if c.get("VANI"):  # punti dentro i vani: le quote si trovano da sole sulle facce dei muri
        import cv2
        xr = pg.get_images()[0][0]
        info = doc.extract_image(xr)
        img = cv2.imdecode(np.frombuffer(info["image"], np.uint8), cv2.IMREAD_GRAYSCALE)
        x0, y0 = c["CROP"]
        w, h = c["WH"]
        img = img[y0:y0 + h, x0:x0 + w]
        if c["ANGOLO"]:
            M = cv2.getRotationMatrix2D((w / 2, h / 2), c["ANGOLO"], 1)
            img = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=255)
        muri = solo_muri(img, c.get("LUNGHEZZA_MURO", 20), modo=c.get("MURI", "tutti"), chiudi=c.get("CHIUDI", 0))
        for vano in c["VANI"]:
            u, v = vano[:2]
            fr = vano[2] if len(vano) > 2 else (0.25, 0.8)
            if isinstance(fr, str):  # "h" / "v" / "hv": quota esattamente per il punto dato
                f = facce(muri, u, v, banda=15)
                if "h" in fr and f["sx"] and f["dx"]:
                    Q.append((u - f["sx"] + 0.5, v, u + f["dx"] - 0.5, v))
                if "v" in fr and f["su"] and f["giu"]:
                    Q.append((u, v - f["su"] + 0.5, u, v + f["giu"] - 0.5))
            else:
                Q += quote_vano(muri, u, v, *fr)
    verso_di, meta = {}, {}
    contorni_finali = []  # (seme, poligono) per il disegno di controllo
    img = None
    if True:  # scansione raddrizzata: serve ai contorni dei vani e al controllo delle sovrapposizioni
        import cv2
        xr = pg.get_images()[0][0]
        info = doc.extract_image(xr)
        img = cv2.imdecode(np.frombuffer(info["image"], np.uint8), cv2.IMREAD_GRAYSCALE)
        x0, y0 = c["CROP"]
        w, h = c["WH"]
        img = img[y0:y0 + h, x0:x0 + w]
        if c["ANGOLO"]:
            M = cv2.getRotationMatrix2D((w / 2, h / 2), c["ANGOLO"], 1)
            img = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=255)
    if c.get("CONTORNI"):  # quota di ogni lato di ogni vano, lungo le pareti
        off_px = c.get("SCOSTAMENTO", 0.25) / px_m
        minimo = c.get("LATO_MINIMO", 0.40) / px_m
        semi = [tuple(x[:2]) for x in c["CONTORNI"]]
        modi = [("tutti" if (len(x) > 2 and "t" in x[2]) else c.get("MURI", "tutti")) for x in c["CONTORNI"]]
        risultati = [None] * len(semi)
        for modo_v in set(modi):  # vano per vano: muri dritti ("hv") o anche inclinati ("tutti", flag "t")
            idx = [i for i, mm in enumerate(modi) if mm == modo_v]
            rr = contorni_vani(img, [semi[i] for i in idx], px_m, modo_v, c.get("CHIUDI", 0), c.get("PORTE", ()),
                               lunghezza=c.get("LUNGHEZZA_MURO", 20), spessore_max=c.get("SPESSORE_MURO", 0.40),
                               apertura=c.get("APERTURA", 0.45), semplifica=c.get("SEMPLIFICA", 0.10),
                               rettangolo=c.get("RETTANGOLO", 1.01), gradino=c.get("GRADINO", 0.20),
                               nicchia_prof=c.get("NICCHIA", 0.45), aperture_max=c.get("APERTURE", 0.0),
                               sporgenze=c.get("SPORGENZE", 1.0), cancella=c.get("CANCELLA", ()),
                               aperti={j for j, i in enumerate(idx) if len(c["CONTORNI"][i]) > 2
                                       and "a" in c["CONTORNI"][i][2]})
            for i, r_ in zip(idx, rr):
                risultati[i] = r_
        for seme, ris in zip(c["CONTORNI"], risultati):
            if ris is None:
                print("seme nel muro:", seme)
                continue
            poly, mask, muri_v = ris
            if len(seme) > 2 and "b" in seme[2]:  # vano rettangolo con una porta nell'angolo: il rettangolo intero
                ys_, xs_ = np.nonzero(mask)
                a0, b0, a1, b1 = xs_.min(), ys_.min(), xs_.max() + 1, ys_.max() + 1
                poly = np.array([(a0, b0), (a0, b1), (a1, b1), (a1, b0)], float)
            if len(seme) > 2 and "r" in seme[2]:  # vano da quotare come rettangolo: il piu' grande dentro il vano
                ys_, xs_ = np.nonzero(mask)
                r_ = rettangolo_inscritto(mask[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1])
                a0, b0, a1, b1 = r_[0] + xs_.min(), r_[1] + ys_.min(), r_[2] + xs_.min() + 1, r_[3] + ys_.min() + 1
                poly = np.array([(a0, b0), (a0, b1), (a1, b1), (a1, b0)], float)
            contorni_finali.append((seme, poly))
            cx, cy = poly.mean(axis=0)
            area = mask.sum() * px_m ** 2
            if area > c.get("AREA_MAX", 80):
                print("vano troppo grande (aperto?):", seme, round(area, 1))
                continue
            lati = range(len(poly))
            rett = len(poly) == 4 and all(
                abs(np.dot(poly[(j + 1) % 4] - poly[j], poly[(j + 2) % 4] - poly[(j + 1) % 4]))
                < 0.09 * np.linalg.norm(poly[(j + 1) % 4] - poly[j]) * np.linalg.norm(poly[(j + 2) % 4] - poly[(j + 1) % 4])
                for j in range(4))
            if rett:  # vano rettangolare: larghezza e profondita' bastano
                lati = sorted(lati, key=lambda i: (poly[i][1] + poly[(i + 1) % 4][1]))[:1] + \
                    sorted(lati, key=lambda i: -(poly[i][0] + poly[(i + 1) % 4][0]))[:1]
            for i in lati:
                a, b = poly[i], poly[(i + 1) % len(poly)]
                L = float(np.linalg.norm(b - a))
                if L < minimo:
                    continue
                t = (b - a) / L
                nrm = np.array([-t[1], t[0]])
                mid = (a + b) / 2
                if rett:  # rettangolo: l'interno e' verso il centro
                    if np.dot(np.array([cx, cy]) - mid, nrm) < 0:
                        nrm = -nrm
                elif not mask[int(np.clip(mid[1] + nrm[1] * 3, 0, h - 1)), int(np.clip(mid[0] + nrm[0] * 3, 0, w - 1))]:
                    nrm = -nrm  # verso l'interno del vano
                # solo i lati lungo un muro: le linee di confine fra due spazi aperti non sono pareti
                vicino = 0
                campioni = np.linspace(0.15, 0.85, 9)
                for f_ in campioni:
                    pp = a + (b - a) * f_
                    if any(muri_v[int(np.clip(pp[1] - nrm[1] * d, 0, h - 1)), int(np.clip(pp[0] - nrm[0] * d, 0, w - 1))]
                           for d in range(1, 7)):
                        vicino += 1
                if vicino < 0.6 * len(campioni) and not rett:  # i rettangoli si quotano sempre
                    continue
                # lati lunghi: quota a 25 cm dalla parete; lati corti (gradini, nicchie): quasi sulla parete, cosi'
                # le loro linee non incrociano quelle dei lati lunghi
                o = off_px if L * px_m >= 0.80 else 0.07 / px_m
                if rett:  # rettangolo: quota dentro il vano, a un quarto della profondita'
                    prof = float(np.linalg.norm(poly[(i + 2) % 4] - poly[(i + 1) % 4]))
                    o = max(o, 0.22 * prof)
                p1, p2 = a + nrm * o, b + nrm * o
                Q.append((p1[0], p1[1], p2[0], p2[1]))
                verso_di[len(Q) - 1] = (cx, cy)
                meta[len(Q) - 1] = (nrm, mask)
    # posizione di ogni quota e del suo numero: dove non tocca muri, scritte o altre quote
    scuro = None
    if img is not None:
        import cv2
        scuro = cv2.dilate((img < 170).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    piazzati, rapporto = [], []
    for iq, q in enumerate(Q):
        testo = f"{math.hypot(q[2] - q[0], q[3] - q[1]) * px_m:.2f}"
        linea, centro, urti = _piazza(q, testo, stile["h"] * m.sx, scuro, piazzati, verso_di.get(iq),
                                      meta.get(iq), px_m)
        u1, v1, u2, v2 = linea
        quota(pg, m(u1, v1), m(u2, v2), testo, centro=m(*centro), **stile)
        rapporto.append((urti, linea, centro, testo))
    n_urti = sum(1 for u in rapporto if u[0])
    print(f"controllo: {len(Q)} quote, {n_urti} con il numero che tocca qualcosa")
    if img is not None:
        disegno_controllo(img, contorni_finali, rapporto, px_m, c, out)
    for (u1, v1, u2, v2), est in c.get("TOTALI", []):
        quota(pg, m(u1, v1), m(u2, v2), f"{math.hypot(u2 - u1, v2 - v1) * px_m:.2f}",
              est=[(m(*a), m(*b)) for a, b in est], **stile)
    if scala:
        clips = c["CLIP"] if isinstance(c["CLIP"][0], (list, tuple)) else [c["CLIP"]]  # una pagina per ritaglio
        pt_per_m = 1 / px_m / m.sx  # punti di pagina per metro reale
        scala_pdf = 1000 / (pt_per_m * PT_MM)
        sorgente = pymupdf.open("pdf", doc.tobytes())  # la pagina con le quote, prima di aggiungere le altre
        for cu0, cv0, cu1, cv1 in clips:
            pts = [m(cu0, cv0), m(cu1, cv0), m(cu0, cv1), m(cu1, cv1)]
            clip = pymupdf.Rect(min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts),
                                max(p.y for p in pts))
            pagina_in_scala(doc, pg, clip, scala_pdf / scala, sorgente=sorgente, pno=0)
    doc.save(out, garbage=3, deflate=True)
    print(f"scala del PDF 1:{1000 / (1 / px_m / m.sx * PT_MM):.0f}, quote {len(Q)}")
    return out


def metri_per_pixel(pagina) -> float:
    """Dalla barra vettoriale "10 metri" (linea verticale o orizzontale lunga sul bordo destro) e dalla risoluzione
    della scansione: metri per pixel dell'immagine."""
    lung = []
    for d in pagina.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                L = math.hypot(b.x - a.x, b.y - a.y)
                if L > 50 and (abs(a.x - b.x) < 0.1 or abs(a.y - b.y) < 0.1) and a.x > pagina.rect.width * 0.85:
                    lung.append(L)
    if not lung:
        raise ValueError("barra dei 10 metri non trovata")
    xr = pagina.get_images()[0][0]
    r = pagina.get_image_rects(xr)[0]
    sx = pagina.parent.extract_image(xr)["width"] / r.width
    return 10.0 / (max(lung) * sx)


def solo_muri(img_gray, lunghezza: int = 20, soglia: int = 150, modo: str = "tutti", chiudi: int = 0):
    """Muri senza scritte. modo "hv": solo linee orizzontali e verticali lunghe (via anche retini e diagonali delle
    volte); modo "tutti": anche i muri inclinati, togliendo i pezzi piccoli (lettere, simboli)."""
    import cv2
    b = (img_gray < soglia).astype(np.uint8)
    if chiudi:  # linee tratteggiate o spezzate dalla scansione: si richiudono prima
        b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (chiudi, chiudi)))
    o = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (lunghezza, 1)))
    v = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, lunghezza)))
    hv = (o | v).astype(bool)
    if modo == "hv":
        return hv
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    grandi = np.zeros(n, bool)
    grandi[1:] = np.maximum(st[1:, 2], st[1:, 3]) >= 2 * lunghezza
    return hv | grandi[lab]


def _raggio(muri, u, v, du, dv, massimo=2000):
    h, w = muri.shape
    for k in range(1, massimo):
        x, y = int(round(u + du * k)), int(round(v + dv * k))
        if not (0 <= x < w and 0 <= y < h):
            return None
        if muri[y, x]:
            return k
    return None


def facce(muri, u, v, banda: int = 36, passo: int = 3):
    """Distanze dal punto (u, v) alle facce dei muri a sinistra, destra, sopra, sotto. Per ogni direzione si
    lanciano raggi paralleli su una banda larga e si tiene la distanza piu' frequente (a pari frequenza la piu'
    vicina): i raggi che escono da una porta vanno piu' lontano ma sono pochi, quindi non contano."""
    h, w = muri.shape
    out = {}
    for nome, du, dv in (("sx", -1, 0), ("dx", 1, 0), ("su", 0, -1), ("giu", 0, 1)):
        ks = []
        for o in range(-banda, banda + 1, passo):
            x, y = int(round(u + (o if dv else 0))), int(round(v + (o if du else 0)))
            if not (0 <= x < w and 0 <= y < h) or muri[y, x]:
                continue  # raggio che parte dentro un muro o fuori dal foglio
            k = _raggio(muri, x, y, du, dv)
            if k is not None:
                ks.append(k)
        if not ks:
            out[nome] = None
            continue
        ks = np.array(ks)
        conta = [(np.sum(np.abs(ks - k) <= 3), -k) for k in ks]
        migliore = ks[max(range(len(ks)), key=lambda i: conta[i])]
        vicini = ks[np.abs(ks - migliore) <= 3]
        out[nome] = float(np.median(vicini))
    return out


def quote_vano(muri, u, v, frazione_h: float = 0.25, frazione_v: float = 0.8):
    """Due quote interne di un vano dal punto (u, v): orizzontale a `frazione_h` della profondita' dall'alto,
    verticale a `frazione_v` della larghezza da sinistra (lontane dal centro, dove sta il nome del vano)."""
    f = facce(muri, u, v)
    if None in f.values():
        return []
    x0, x1, y0, y1 = u - f["sx"] + 0.5, u + f["dx"] - 0.5, v - f["su"] + 0.5, v + f["giu"] - 0.5
    yq = y0 + (y1 - y0) * frazione_h
    xq = x0 + (x1 - x0) * frazione_v
    fh = facce(muri, u, yq, banda=15)
    fv = facce(muri, xq, v, banda=15)
    q = []
    if fh["sx"] and fh["dx"]:
        q.append((u - fh["sx"] + 0.5, yq, u + fh["dx"] - 0.5, yq))
    if fv["su"] and fv["giu"]:
        q.append((xq, v - fv["su"] + 0.5, xq, v + fv["giu"] - 0.5))
    return q


def contorni_vani(img_gray, semi, px_m: float, modo: str = "tutti", chiudi: int = 0, chiusure=(),
                  lunghezza: int = 20, spessore_max: float = 0.40, apertura: float = 0.45,
                  semplifica: float = 0.10, rettangolo: float = 0.93, nicchia_prof: float = 0.45,
                  nicchia_larg: float = 2.0, gradino: float = 0.20, aperture_max: float = 0.0, aperti=(),
                  sporgenze: float = 1.0, cancella=()):
    """Contorno interno (poligono in pixel) del vano che contiene ogni seme. `chiusure`: linee (u1, v1, u2, v2)
    che chiudono le porte, cosi' ogni vano e' uno spazio chiuso a se'."""
    import cv2
    b = (img_gray < 150).astype(np.uint8)
    if chiudi:
        b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (chiudi, chiudi)))
    lunghezza = max(lunghezza, int(round(0.30 / px_m)))  # tratti sotto i 30 cm (gradini, sguanci, lettere): via
    o = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (lunghezza, 1)))
    v = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, lunghezza)))
    muri = o | v
    if modo != "hv":  # anche i muri inclinati: pezzi grandi del disegno
        n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
        grandi = np.zeros(n, bool)
        grandi[1:] = np.maximum(st[1:, 2], st[1:, 3]) >= 2 * lunghezza
        muri = muri | grandi[lab].astype(np.uint8)
    k = int(round(spessore_max / px_m)) | 1  # muro a due linee: pieno fra le due linee (niente intercapedini)
    muri = cv2.morphologyEx(muri, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    for u1, v1, u2, v2 in cancella:  # segni di porte presi per muri (tacche, battute): via
        cv2.line(muri, (int(u1), int(v1)), (int(u2), int(v2)), 0, 5)
    for u1, v1, u2, v2 in chiusure:  # porte e finestre chiuse sul filo interno del muro
        cv2.line(muri, (int(u1), int(v1)), (int(u2), int(v2)), 1, 3)
    if aperture_max:
        # porte e finestre: il muro e' interrotto. Si richiude sul suo stesso allineamento (tutto lo spessore), cosi'
        # il vano finisce sul filo interno del muro e non entra nel vano della porta o della finestra (Q003-Q010)
        D = int(round(aperture_max / px_m))
        L = int(round(0.25 / px_m))
        bh = cv2.morphologyEx(muri, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (L, 1)))
        bv = cv2.morphologyEx(muri, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, L)))
        bh = cv2.morphologyEx(bh, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (D, 1)))
        bv = cv2.morphologyEx(bv, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (1, D)))
        muri_chiusi = (muri | bh | bv).astype(bool)
    muri = muri.astype(bool)
    if not aperture_max:
        muri_chiusi = muri
    libero = (~muri).astype(np.uint8)
    libero_c = (~muri_chiusi).astype(np.uint8)
    n, comp0 = cv2.connectedComponents(libero, connectivity=4)
    n, comp1 = cv2.connectedComponents(libero_c, connectivity=4)
    out = []
    for i_s, (u, v_) in enumerate(semi):
        comp = comp0 if (aperti and i_s in aperti) or not comp1[int(v_), int(u)] else comp1
        kk = comp[int(v_), int(u)]
        if kk == 0:
            out.append(None)
            continue
        mask = (comp == kk).astype(np.uint8)
        if apertura:  # via le sporgenze sottili del vano dentro i muri (vani finestra, nicchie delle porte)
            ka = int(round(apertura / px_m)) | 1
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (ka, ka)))
            nn, ll, st, _ = cv2.connectedComponentsWithStats(mask, connectivity=4)
            if nn > 2:
                kq = ll[int(v_), int(u)] or 1 + int(np.argmax(st[1:, 4]))
                mask = (ll == kq).astype(np.uint8)
        if mask.sum() == 0:
            out.append(None)
            continue
        if modo == "hv":
            mask = togli_vani_porta(mask, nicchia_prof / px_m, nicchia_larg / px_m)
        cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        if modo == "hv":  # muri solo dritti: contorno esatto a squadra (niente tagli obliqui sugli angoli)
            poly = _a_squadra(c[:, 0, :], max(semplifica, gradino) / px_m)
        else:
            eps = max(2.0, semplifica / px_m)
            poly = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float)
        if modo == "hv":
            poly = _pulisci_poligono(_togli_nicchie(poly, nicchia_prof / px_m, nicchia_larg / px_m, 0.08 / px_m,
                                                    spina=0.15 / px_m))
            poly = _a_squadra(poly, max(semplifica, gradino) / px_m)  # gradini di 1-2 px rimasti dopo le nicchie
        else:
            poly = _semplifica(poly, minimo=semplifica / px_m)
            poly = _semplifica(_togli_nicchie(poly, nicchia_prof / px_m, nicchia_larg / px_m, 0.08 / px_m),
                               minimo=semplifica / px_m)
        # vano rettangolo con sporgenze dentro porte, finestre o nicchie: si quota il rettangolo piu' grande tutto
        # dentro il vano (le sporgenze non sono parte del vano). Lezione Q007-Q010.
        ys_, xs_ = np.nonzero(mask)
        y0_, y1_, x0_, x1_ = ys_.min(), ys_.max(), xs_.min(), xs_.max()
        r_ = rettangolo_inscritto(mask[y0_:y1_ + 1, x0_:x1_ + 1])
        if r_ is not None and len(poly) > 4:
            ra = (r_[2] - r_[0] + 1) * (r_[3] - r_[1] + 1)
            if mask.sum() / max(ra, 1) <= sporgenze + 1e-9:
                a0, b0, a1, b1 = r_[0] + x0_, r_[1] + y0_, r_[2] + x0_ + 1, r_[3] + y0_ + 1
                poly = np.array([(a0, b0), (a0, b1), (a1, b1), (a1, b0)], float)
        out.append((poly, mask, muri_chiusi))
    return out


def togli_vani_porta(mask, prof_max: float, larg_max: float):
    """Toglie dal vano le parti che stanno dentro i vani di porte e finestre: rispetto al rettangolo piu' grande
    dentro il vano, ogni sporgenza profonda al massimo `prof_max` (spessore di un muro) e larga al massimo
    `larg_max` non e' vano. Le sporgenze piu' grandi (bracci di un vano a L) restano. Pratiche Q003-Q010."""
    import cv2
    m = mask.astype(np.uint8)
    for _ in range(3):
        ys, xs = np.nonzero(m)
        if not len(xs):
            break
        y0, x0 = ys.min(), xs.min()
        r = rettangolo_inscritto(m[y0:ys.max() + 1, x0:xs.max() + 1])
        if r is None:
            break
        R = np.zeros_like(m)
        R[r[1] + y0:r[3] + y0 + 1, r[0] + x0:r[2] + x0 + 1] = 1
        resto = (m & (1 - R)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(resto, connectivity=4)
        tolto = False
        for k in range(1, n):
            bx, by, bw, bh = st[k][:4]
            lato_x = bx + bw <= r[0] + x0 + 1 or bx >= r[2] + x0  # a sinistra o a destra del rettangolo
            prof, larg = (bw, bh) if lato_x else (bh, bw)
            if prof <= prof_max and larg <= larg_max:
                m[lab == k] = 0
                tolto = True
        if not tolto:
            break
    return m


def rettangolo_inscritto(mask):
    """Il rettangolo (lati orizzontali e verticali) piu' grande tutto dentro la maschera: (x0, y0, x1, y1)."""
    m = mask.astype(bool)
    h, w = m.shape
    alt = np.zeros(w, int)
    migliore, ris = 0, None
    for y in range(h):
        alt = np.where(m[y], alt + 1, 0)
        pila = []  # istogramma: area massima
        for x in range(w + 1):
            a = alt[x] if x < w else 0
            inizio = x
            while pila and pila[-1][1] >= a:
                xi, ai = pila.pop()
                area = ai * (x - xi)
                if area > migliore:
                    migliore, ris = area, (xi, y - ai + 1, x - 1, y)
                inizio = xi
            pila.append((inizio, a))
    return ris


def _a_squadra(punti, minimo: float):
    """Contorno di pixel -> poligono con soli lati orizzontali e verticali; i gradini piu' piccoli di `minimo`
    (rumore di un pixel o due) si spianano."""
    pts = np.asarray(punti, float)
    # vertici dove cambia la direzione
    v = [pts[0]]
    for i in range(1, len(pts)):
        if len(v) >= 2:
            d1 = v[-1] - v[-2]
            d2 = pts[i] - v[-1]
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) < 1e-9 and np.dot(d1, d2) > 0:
                v[-1] = pts[i]
                continue
        v.append(pts[i])
    v = np.array(v)
    # lati diagonali (passi di un pixel) -> angolo retto
    q = []
    for i in range(len(v)):
        a, b = v[i], v[(i + 1) % len(v)]
        q.append(a)
        if abs(a[0] - b[0]) > 0.5 and abs(a[1] - b[1]) > 0.5:
            q.append(np.array([b[0], a[1]]) if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else np.array([a[0], b[1]]))
    q = np.array(q)
    # spiana i gradini corti: un lato corto fra due lati paralleli e concordi -> si allinea il piu' corto dei due
    cambiato = True
    while cambiato and len(q) > 4:
        cambiato = False
        n = len(q)
        L = [np.linalg.norm(q[(i + 1) % n] - q[i]) for i in range(n)]
        for i in sorted(range(n), key=lambda k: L[k]):
            if L[i] >= minimo:
                break
            a0, a1, a2, a3 = q[(i - 1) % n], q[i], q[(i + 1) % n], q[(i + 2) % n]
            d0, d2 = a1 - a0, a3 - a2
            if np.dot(d0, d2) <= 0:
                continue  # nicchia o sporgenza: la tratta _togli_nicchie
            # si sposta il lato vicino piu' corto sulla linea dell'altro
            if np.linalg.norm(d0) < np.linalg.norm(d2):
                delta = a2 - a1
                q[(i - 1) % n] = a0 + delta
                q[i] = a1 + delta
            else:
                delta = a1 - a2
                q[(i + 1) % n] = a2 + delta
                q[(i + 2) % n] = a3 + delta
            # via i vertici doppi e allineati
            q = _pulisci_poligono(q)
            cambiato = True
            break
    q = _pulisci_poligono(q)
    # lati quasi orizzontali o verticali (scarto di pochi pixel): resi esatti, si sposta il vertice di arrivo
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        if 0 < dy <= max(2.0, minimo / 3) and dx > dy:
            q[(i + 1) % len(q)] = np.array([b[0], a[1]])
        elif 0 < dx <= max(2.0, minimo / 3) and dy > dx:
            q[(i + 1) % len(q)] = np.array([a[0], b[1]])
    return _pulisci_poligono(q)


def _pulisci_poligono(q):
    out = []
    for p in q:
        if out and np.linalg.norm(p - out[-1]) < 1e-6:
            continue
        out.append(p)
    if len(out) > 1 and np.linalg.norm(out[0] - out[-1]) < 1e-6:
        out.pop()
    cambiato = True
    while cambiato and len(out) > 3:
        cambiato = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            d1, d2 = b - a, c - b
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) < 1e-6:
                out.pop(i)
                cambiato = True
                break
    return np.array(out)


def _togli_nicchie(poly, prof_max: float, larg_max: float, tol: float, spina: float = 0.0):
    """Toglie dal contorno le nicchie di porte e finestre (e i piccoli pilastri): due lati corti e opposti con in
    mezzo un tratto, fra due lati allineati. La parete resta un solo lato, da quotare per intero."""
    pts = [np.asarray(p, float) for p in poly]
    cambiato = True
    while cambiato and len(pts) > 5:
        cambiato = False
        n = len(pts)
        for i in range(n):
            p0, p1, p2, p3, p4, p5 = (pts[(i + k) % n] for k in range(6))
            s2, s3, s4 = p2 - p1, p3 - p2, p4 - p3
            l2, l3, l4 = np.linalg.norm(s2), np.linalg.norm(s3), np.linalg.norm(s4)
            stecca = l3 <= spina  # segno di una porta (linea sottile nel vano o fuori): si toglie anche se lungo
            if min(l2, l3, l4) < 1e-6 or l3 > larg_max or ((l2 > prof_max or l4 > prof_max) and not stecca):
                continue
            if np.dot(s2, s4) / (l2 * l4) > -0.8:  # i due lati della nicchia vanno in versi opposti
                continue
            d1 = p1 - p0
            ld1 = np.linalg.norm(d1)
            if ld1 < 1e-6:
                continue
            t = d1 / ld1
            nrm = np.array([-t[1], t[0]])
            if abs(np.dot(p4 - p1, nrm)) > tol:  # prima e dopo la nicchia la parete e' la stessa linea
                continue
            del_idx = sorted({(i + 2) % n, (i + 3) % n}, reverse=True)
            for k in del_idx:
                pts.pop(k)
            # p1 e p4 ora sono consecutivi e sulla stessa linea: il vertice di mezzo si toglie dopo
            cambiato = True
            break
    return np.array(pts)


def _semplifica(poly, minimo: float = 4.0, angolo: float = 10.0):
    """Toglie i vertici quasi allineati e i lati piu' corti di `minimo` pixel (residui della scansione)."""
    pts = [p for p in poly]
    cambiato = True
    while cambiato and len(pts) > 3:
        cambiato = False
        for i in range(len(pts)):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            v1, v2 = b - a, c - b
            n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if n1 < 1e-6 or n2 < 1e-6:
                pts.pop(i); cambiato = True; break
            cosang = np.dot(v1, v2) / (n1 * n2)
            if cosang < -0.5:  # punta (es. il segno di una porta): il contorno torna indietro
                pts.pop(i); cambiato = True; break
            if cosang > math.cos(math.radians(angolo)) or n2 < minimo and n1 >= minimo:
                pts.pop(i if cosang > math.cos(math.radians(angolo)) else (i + 1) % len(pts))
                cambiato = True
                break
    return np.array(pts)


def _rett_testo(c, r, tw, th):
    """Rettangolo del testo (shapely) di centro c, direzione di lettura r, larghezza tw, altezza th (pixel)."""
    from shapely.geometry import Polygon
    n = np.array([r[1], -r[0]])
    c = np.asarray(c, float)
    return Polygon([c - r * tw / 2 - n * th / 2, c + r * tw / 2 - n * th / 2, c + r * tw / 2 + n * th / 2,
                    c - r * tw / 2 + n * th / 2])


def _pixel_scuri(scuro, poly):
    if scuro is None:
        return 0
    import cv2
    m = np.zeros(scuro.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(poly.exterior.coords)).astype(np.int32)], 1)
    return int((scuro & m.astype(bool)).sum())


def _piazza(q, testo, th, scuro, piazzati, verso, meta, px_m):
    """Sceglie la posizione della linea di quota (spostandola un poco dentro il vano se serve) e del numero (lungo la
    linea, sopra o sotto, o oltre un estremo se la quota e' corta) con meno urti: pixel scuri della scansione (muri,
    scritte, porte) e testi o linee delle quote gia' messe. Aggiorna `piazzati`."""
    from shapely.geometry import LineString
    u1, v1, u2, v2 = q[:4]
    a, b = np.array([u1, v1], float), np.array([u2, v2], float)
    L = float(np.linalg.norm(b - a))
    r = (b - a) / L
    if r[0] < -1e-9 or (abs(r[0]) < 1e-9 and r[1] > 0):  # verso di lettura: da sinistra o dal basso
        r = -r
        a, b = b, a
    n = np.array([r[1], -r[0]])  # "sopra" il testo
    tw = pymupdf.get_text_length(testo, fontname="helv", fontsize=1) * th
    gap = th * 0.25
    spost = [0.0]
    if meta is not None:
        nrm, mask = meta
        spost = [0.0, 0.08, 0.16, 0.26, 0.38]
    migliore = None
    for k, sp in enumerate(spost):
        da, db = (a, b) if meta is None else (a + meta[0] * sp / px_m, b + meta[0] * sp / px_m)
        if meta is not None and sp:
            mid = ((da + db) / 2).astype(int)
            hh, ww = meta[1].shape
            if not (0 <= mid[0] < ww and 0 <= mid[1] < hh) or not meta[1][mid[1], mid[0]]:
                continue  # la linea uscirebbe dal vano
        lin = LineString([da, db])
        tratto = LineString([da + (db - da) * 0.08, db - (db - da) * 0.08]).buffer(1.0)
        costo_linea = 0.15 * _pixel_scuri(scuro, tratto) + 40 * sum(tratto.intersection(p).area > 0
                                                                       for p in piazzati if p.geom_type == "Polygon")
        cand = []
        dentro = tw < 0.85 * L
        for pos in ((0.5, 0.38, 0.62, 0.27, 0.73, 0.18, 0.82) if dentro else ()):
            for lato in (1, -1):
                cand.append((da + (db - da) * pos + n * lato * (gap + th / 2), abs(pos - 0.5) * 2, lato))
        for est, segno in ((db, 1), (da, -1)):  # oltre gli estremi (quote corte)
            for lontano in (1.0, 1.7):
                cand.append((est + r * segno * (tw / 2 + gap * 2) * lontano, 1.5 + lontano, 0))
                for lato in (1, -1):
                    cand.append((est + r * segno * (tw / 2 + gap * 2) * lontano + n * lato * (gap + th / 2),
                                 1.8 + lontano, lato))
        if not dentro:  # quota corta: anche di fianco, un poco piu' lontano dalla linea
            for lato in (1, -1):
                for lontano in (0.6,):
                    cand.append(((da + db) / 2 + n * lato * (gap + th / 2) * (1 + lontano), 1.0 + lontano, lato))
        for c, pen, lato in cand:
            rt = _rett_testo(c, r, tw, th)
            urti_scan = _pixel_scuri(scuro, rt)
            urti_q = sum(rt.intersection(p).area for p in piazzati)
            dalla_parte = 0
            if verso is not None and lato:
                dalla_parte = 0 if np.dot(np.asarray(verso) - c, n * lato) < 0 or True else 0
            fuori = 0
            if meta is not None:  # il numero sta dentro il suo vano
                fuori = _rett_testo(c, r, tw, th).area - _pixel_scuri(meta[1].astype(bool), rt)
            costo = urti_scan + 20 * urti_q + 3 * pen + costo_linea + 4 * k + 1.0 * max(fuori, 0)
            if migliore is None or costo < migliore[0]:
                migliore = (costo, (da, db), c, rt, urti_scan + urti_q + max(fuori, 0), lin)
    costo, (da, db), c, rt, urti, lin = migliore
    piazzati.append(rt.buffer(th * 0.1))
    piazzati.append(lin.buffer(0.8))
    return (da[0], da[1], db[0], db[1]), tuple(c), urti > 2


def lato_su_muro(img_gray, a, b, nrm_esterno, px_m: float, spessore_min: float = 0.08, soglia: int = 150) -> float:
    """Quota parte del lato a-b ha dietro (verso `nrm_esterno`) un muro vero, cioe' un tratto scuro spesso almeno
    `spessore_min`. Le linee sottili di porte, finestre e segni grafici non contano (pratiche Q003-Q010)."""
    h, w = img_gray.shape
    tmin = max(2, int(round(spessore_min / px_m)))
    cerca = int(round(0.25 / px_m))
    a, b, nrm = np.asarray(a, float), np.asarray(b, float), np.asarray(nrm_esterno, float)
    ok = n = 0
    for f in np.linspace(0.1, 0.9, 15):
        p = a + (b - a) * f
        n += 1
        run, visto = 0, False
        for d in range(1, cerca + tmin + 2):
            x, y = int(round(p[0] + nrm[0] * d)), int(round(p[1] + nrm[1] * d))
            if not (0 <= x < w and 0 <= y < h):
                break
            scuro = img_gray[y, x] < soglia
            if scuro:
                run += 1
                visto = True
                if run >= tmin:
                    ok += 1
                    break
            elif visto:
                run, visto = 0, False
                if d > cerca:
                    break
    return ok / max(n, 1)


def disegno_controllo(img, contorni, rapporto, px_m: float, c: dict, out: str, corto: float = 0.70) -> list:
    """Disegno di controllo (non si consegna): sulla scansione, contorno di ogni vano in verde, lati corti (sotto
    `corto` m: possibili vani di porte o finestre presi per stanza) in rosso e numerati, linee di quota in blu, numeri
    che toccano qualcosa in arancione. Scrive <uscita>_controllo.png in una cartella "anteprime" accanto all'uscita
    e restituisce l'elenco dei lati corti, da guardare uno per uno prima di consegnare (lezioni Q003-Q010)."""
    import cv2
    from pathlib import Path
    col = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    corti = []
    for seme, poly in contorni:
        for j in range(len(poly)):
            a, b = poly[j], poly[(j + 1) % len(poly)]
            L = float(np.linalg.norm(b - a)) * px_m
            if L < corto:
                corti.append((tuple(int(v) for v in seme[:2]), tuple(int(v) for v in a), tuple(int(v) for v in b), L))
                k = len(corti)
                cv2.line(col, tuple(int(v) for v in a), tuple(int(v) for v in b), (0, 0, 255), 3)
                cv2.putText(col, str(k), (int((a[0] + b[0]) / 2) + 4, int((a[1] + b[1]) / 2) - 4), 0, 0.5,
                            (0, 0, 255), 1)
            else:
                cv2.line(col, tuple(int(v) for v in a), tuple(int(v) for v in b), (0, 160, 0), 1)
    for urti, (u1, v1, u2, v2), centro, testo in rapporto:
        cv2.line(col, (int(u1), int(v1)), (int(u2), int(v2)), (255, 120, 0), 1)
        if urti:
            cv2.circle(col, (int(centro[0]), int(centro[1])), 9, (0, 140, 255), 2)
    clips = c["CLIP"] if isinstance(c["CLIP"][0], (list, tuple)) else [c["CLIP"]]
    cartella = Path(out).parent / "anteprime"
    cartella.mkdir(exist_ok=True)
    for k_, (a0, b0, a1, b1) in enumerate(clips):
        crop = col[int(b0):int(b1), int(a0):int(a1)]
        f = min(2.2, 1400 / max(crop.shape[:2]))
        nome = cartella / f"{Path(out).stem}_controllo{'' if len(clips) == 1 else f'_{k_ + 1}'}.png"
        cv2.imwrite(str(nome), cv2.resize(crop, None, fx=f, fy=f, interpolation=cv2.INTER_AREA))
    print(f"controllo dei vani: {len(corti)} lati sotto {corto:.2f} m da guardare (porte/finestre prese per "
          f"stanza?) -> {cartella}")
    for k, (seme, a, b, L) in enumerate(corti, 1):
        print(f"  {k}: vano {seme}, lato {a}-{b}, {L:.2f} m")
    return corti
