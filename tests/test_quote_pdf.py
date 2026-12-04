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
    out = quota_planimetria(str(pdf), str(conf), str(tmp_path / "o.pdf"))
    d = pymupdf.open(out)
    testo = d[0].get_text()
    assert "7.62" in testo and "5.08" in testo  # 300 px e 200 px a 2,54 cm
    assert len(d) == 2
    # pagina in scala 1:100: 7,62 m = 76,2 mm sul foglio
    r = d[1].get_image_info()[0]["bbox"]
    assert abs((r[2] - r[0]) * 25.4 / 72 - 400 * 0.0254 * 10) < 0.5
