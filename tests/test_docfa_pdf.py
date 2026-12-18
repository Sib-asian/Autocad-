"""D001: il PDF DOCFA aveva i poligoni spostati di 2 m dal disegno e il controllo formale non lo vede."""
import numpy as np
import cv2

from rilievo.docfa_pdf import FOGLIO_H, Poligono, poligoni, scostamento, stringa_pdf


def _file_poligono(pts, tipo="A", area="000000000007204"):
    gruppi = ["%06d%06d" % p for p in pts]
    righe, prima = [], True
    while gruppi or prima:
        pezzo, gruppi = gruppi[:5], gruppi[5:]
        corpo = " ".join(pezzo + ["000000000000"] * (5 - len(pezzo))) + " "
        testa = "2100000120%03d" % len(pts) if prima else "00"
        righe.append((testa + corpo).ljust(78)[:78] + ("1" if gruppi else "0"))
        prima = False
    righe.append(f"14000001AR{tipo} {area}00000000002000007204150".ljust(78) + "0")
    return "\r".join(righe)


def test_lettura_poligono_e_area():
    pts = [(1000, 1000), (1500, 1000), (1500, 1400), (1000, 1400), (1000, 1000), (1000, 1000)][:5]
    p = poligoni(_file_poligono(pts))[0]
    assert p.punti == pts and p.chiuso() and p.n_dichiarati == 5
    assert abs(p.area_m2() - 10.0 * 8.0) < 1e-9          # 500x400 unita' a 1:200 = 10 x 8 m
    assert p.area_dichiarata_m2() == 72.04


def test_scostamento_trovato_come_nel_caso_reale():
    img = np.full((2340, 1654), 255, np.uint8)
    k = 1654 / 2100
    vero = [(800, 1200), (1300, 1200), (1300, 1700), (800, 1700), (800, 1200)]
    q = np.array([[x * k, (FOGLIO_H - y) * k] for x, y in vero], np.int32)
    cv2.polylines(img, [q], True, 0, 1)
    spostato = Poligono("000001", "A", [(x + 100, y + 102) for x, y in vero], 5)
    (dx, dy), d0, d1 = scostamento(img, [spostato])
    assert abs(dx + 100) <= 2 and abs(dy + 102) <= 2
    assert d0 > 20 and d1 < 1.5


def test_stringa_pdf_come_docfa():
    assert stringa_pdf("A(1)\\\r\xff") == "(A\\(1\\)\\\\\\r\\377)"
