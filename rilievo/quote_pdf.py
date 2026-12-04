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


def quota(page, a, b, testo, h=2.6, lw=0.15, tacca=1.2, lato=-1, est=None, pos=0.5):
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
    if gradi > 90 or gradi <= -90:  # il testo si legge sempre da sinistra o dal basso
        gradi -= 180 if gradi > 0 else -180
    t = math.radians(gradi)
    ux, uy = math.cos(t), math.sin(t)
    nx, ny = uy, -ux  # normale verso "sopra" il testo
    off = 0.6
    base = pymupdf.Point(m.x - ux * larg / 2 + nx * off, m.y - uy * larg / 2 + ny * off)
    page.insert_text(base, testo, fontsize=h, fontname="helv", color=(0, 0, 0),
                     morph=(base, pymupdf.Matrix(-gradi)))


def pagina_in_scala(doc, src_page, clip, fattore: float, titolo: str | None = None):
    """Nuova pagina A4 (verticale o orizzontale) con il ritaglio `clip` ingrandito di `fattore`."""
    pno = src_page.number
    sorgente = pymupdf.open("pdf", doc.tobytes())  # copia con le quote gia' disegnate
    w, h = clip.width * fattore, clip.height * fattore
    A4 = (595.28, 841.89)
    pw, ph = (A4 if w <= A4[0] - 40 else A4[::-1])
    p = doc.new_page(width=pw, height=ph)
    r = pymupdf.Rect((pw - w) / 2, (ph - h) / 2, (pw + w) / 2, (ph + h) / 2)
    p.show_pdf_page(r, sorgente, pno, clip=clip)
    return p


def quota_planimetria(pdf: str, conf: str, out: str, px_m: float = 0.0254, scala: int | None = 100) -> str:
    """Disegna sul PDF le quote del file di configurazione (CROP, WH, ANGOLO, Q, TOTALI, CLIP: vedi
    pratiche/Q001/modello/quote.py) e, se `scala`, aggiunge la pagina con la pianta a quella scala."""
    import runpy
    c = runpy.run_path(conf)
    doc = pymupdf.open(pdf)
    pg = doc[0]
    m = Mappa(pg, c["CROP"], c["WH"], c["ANGOLO"])
    for q in c["Q"]:
        u1, v1, u2, v2 = q[:4]
        quota(pg, m(u1, v1), m(u2, v2), f"{math.hypot(u2 - u1, v2 - v1) * px_m:.2f}", pos=q[4] if len(q) > 4 else 0.5)
    for (u1, v1, u2, v2), est in c.get("TOTALI", []):
        quota(pg, m(u1, v1), m(u2, v2), f"{math.hypot(u2 - u1, v2 - v1) * px_m:.2f}",
              est=[(m(*a), m(*b)) for a, b in est])
    if scala:
        cu0, cv0, cu1, cv1 = c["CLIP"]
        pts = [m(cu0, cv0), m(cu1, cv0), m(cu0, cv1), m(cu1, cv1)]
        clip = pymupdf.Rect(min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
        pt_per_m = 1 / px_m / (m.sx)  # punti di pagina per metro reale
        scala_pdf = 1000 / (pt_per_m * PT_MM)
        pagina_in_scala(doc, pg, clip, scala_pdf / scala)
    doc.save(out, garbage=3, deflate=True)
    return out
