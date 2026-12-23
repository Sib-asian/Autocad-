"""Schede DOCFA in DXF (metri): locali e accostamento di due unita' confinanti (lezione D002).

L'Ufficio respinge le planimetrie di unita' confinanti che "non si incastrano": il muro in comune deve essere lo
stesso nelle due schede. Qui si accostano due schede con uno spostamento (dx, dy) e si cercano i muri di una che
cadono dentro i locali dell'altra."""
from __future__ import annotations

from pathlib import Path

import ezdxf
from shapely.affinity import translate
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union

STRATI_MURI = ("TESTO", "SF - MURI", "MURI")


def facce(dxf: str | Path) -> tuple[list, list]:
    """Facce chiuse disegnate dalle linee dei muri e testi della scheda (posizione, testo)."""
    m = ezdxf.readfile(str(dxf)).modelspace()
    linee = [LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
             for e in m.query("LINE") if e.dxf.layer.upper() in STRATI_MURI]
    testi = [(Point(t.dxf.insert.x, t.dxf.insert.y), t.dxf.text.strip()) for t in m.query("TEXT")]
    return list(polygonize(unary_union(linee))), testi


def locali(dxf: str | Path, minimo: float = 2.0) -> list:
    """Locali della scheda: facce di almeno `minimo` m2 con un'etichetta dentro, o quasi rettangolari (le masse
    murarie poligonizzate sono strette e frastagliate)."""
    ff, testi = facce(dxf)
    out = []
    for f in ff:
        if f.area < minimo:
            continue
        x0, y0, x1, y1 = f.bounds
        compatta = f.area / ((x1 - x0) * (y1 - y0)) > 0.8 and min(x1 - x0, y1 - y0) > 1.0
        if compatta or any(f.contains(p) for p, _ in testi):
            out.append(f)
    return out


def muri_dentro_locali(dxf_a: str | Path, dxf_b: str | Path, dx: float, dy: float = 0.0,
                       tolleranza: float = 0.05) -> list[tuple[str, float, tuple]]:
    """Accosta la scheda B alla A spostandola di (dx, dy): restituisce i muri di una scheda che cadono dentro un
    locale dell'altra (chi, m2, ingombro). Lista vuota = le schede si incastrano."""
    fa, _ = facce(dxf_a)
    fb, _ = facce(dxf_b)
    fb = [translate(f, dx, dy) for f in fb]
    la = locali(dxf_a)
    lb = [translate(f, dx, dy) for f in locali(dxf_b)]
    muri_a = unary_union(fa).difference(unary_union(la))
    muri_b = unary_union(fb).difference(unary_union(lb))
    out = []
    for chi, muri, loc in (("muro di B nel locale di A", muri_b, la), ("muro di A nel locale di B", muri_a, lb)):
        for L in loc:
            x = muri.intersection(L.buffer(-tolleranza))
            if x.area > 0.2:
                out.append((chi, round(x.area, 2), tuple(round(v, 2) for v in x.bounds)))
    return out
