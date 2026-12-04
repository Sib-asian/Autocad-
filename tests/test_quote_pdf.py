"""Quote disegnate sul PDF di una planimetria (rilievo/quote_pdf.py, pratiche Q001-Q002)."""
import numpy as np
import pymupdf
import pytest

cv2 = pytest.importorskip("cv2")


def _pdf_scansione(tmp_path):
    # scansione finta: 400x300 px, 1 px = 2,54 cm; immagine larga 96 pt -> 4,1667 px/pt (come i catastali)
    im = np.full((300, 400), 255, np.uint8)
    cv2.rectangle(im, (50, 50), (350, 250), 0, 3)
    png = tmp_path / "s.png"
    cv2.imwrite(str(png), im)
    doc = pymupdf.open()
    p = doc.new_page(width=595, height=842)
    p.insert_image(pymupdf.Rect(100, 100, 196, 172), filename=str(png))
    out = tmp_path / "s.pdf"
    doc.save(out)
    return out


def test_quote_sul_pdf_e_pagina_in_scala(tmp_path):
    from rilievo.quote_pdf import quota_planimetria
    pdf = _pdf_scansione(tmp_path)
    conf = tmp_path / "q.py"
    conf.write_text("CROP=(0,0)\nWH=(400,300)\nANGOLO=0.0\nQ=[(50,100,350,100),(200,50,200,250,0.3)]\n"
                    "TOTALI=[]\nCLIP=(0,0,400,300)\n", encoding="utf-8")
    out = quota_planimetria(str(pdf), str(conf), str(tmp_path / "o.pdf"), px_m=0.0254)
    d = pymupdf.open(out)
    testo = d[0].get_text()
    assert "7.62" in testo and "5.08" in testo  # 300 px e 200 px a 2,54 cm
    assert len(d) == 2
    # pagina in scala 1:100: 7,62 m = 76,2 mm sul foglio
    r = d[1].get_image_info()[0]["bbox"]
    assert abs((r[2] - r[0]) * 25.4 / 72 - 400 * 0.0254 * 10) < 0.5


def test_porta_non_spezza_la_parete():
    """Q003-Q006: la nicchia di una porta (o finestra) nel muro non divide la parete in due quote."""
    from rilievo.quote_pdf import _togli_nicchie
    # vano 100 x 60 px; sul lato in basso una nicchia di porta larga 30 e profonda 8
    poly = np.array([(0, 0), (100, 0), (100, 60), (70, 60), (70, 68), (40, 68), (40, 60), (0, 60)], float)
    out = _togli_nicchie(poly, prof_max=15, larg_max=60, tol=2)
    assert len(out) == 6  # restano i 4 angoli + i due estremi allineati della parete
    from rilievo.quote_pdf import _pulisci_poligono
    assert len(_pulisci_poligono(out)) == 4


def test_contorno_a_squadra_senza_tagli_obliqui():
    from rilievo.quote_pdf import _a_squadra
    # contorno di pixel di un vano con un gradino vero (20 px) e un gradino di rumore (1 px)
    pts = [(0, 0), (80, 0), (80, 1), (100, 1), (100, 50), (60, 50), (60, 70), (0, 70)]
    q = _a_squadra(np.array(pts), minimo=5)
    for i in range(len(q)):
        d = q[(i + 1) % len(q)] - q[i]
        assert abs(d[0]) < 1e-6 or abs(d[1]) < 1e-6  # solo lati orizzontali e verticali
    lati = sorted(round(float(np.linalg.norm(q[(i + 1) % len(q)] - q[i]))) for i in range(len(q)))
    assert 1 not in lati and 20 in lati  # il rumore di 1 px sparisce, il gradino da 20 resta
