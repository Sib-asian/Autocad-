"""D002: due schede di unita' confinanti devono incastrarsi sul muro in comune."""
import ezdxf

from rilievo.docfa_schede import locali, muri_dentro_locali


def _scheda(path, rett, testi):
    doc = ezdxf.new("R2000")
    m = doc.modelspace()
    for x0, y0, x1, y1 in rett:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            m.add_line(a, b, dxfattribs={"layer": "TESTO"})
    for (x, y), t in testi:
        m.add_text(t, dxfattribs={"layer": "PORTE", "insert": (x, y), "height": 0.4})
    doc.saveas(path)
    return path


def test_schede_che_non_si_incastrano(tmp_path):
    # A: vano 0,3-4,3 con muri da 30 cm (esterno 0-4,6)
    a = _scheda(tmp_path / "a.dxf", [(0, 0, 4.6, 4), (0.3, 0.3, 4.3, 3.7)], [((2, 2), "cucina")])
    # B giusta: comincia dove finisce il muro di A (4,6) -> nessun errore
    b = _scheda(tmp_path / "b.dxf", [(0, 0, 4, 4), (0.3, 0.3, 3.7, 3.7)], [((2, 2), "deposito")])
    assert [round(x.area, 2) for x in locali(b)] == [11.56]
    assert muri_dentro_locali(a, b, 4.6) == []
    # B spostata di 70 cm verso A: il suo muro cade nella cucina di A e il muro di A nel deposito
    err = muri_dentro_locali(a, b, 3.9)
    assert {e[0] for e in err} == {"muro di B nel locale di A", "muro di A nel locale di B"}


def test_scheda_r12_dal_modello_ufficiale(tmp_path):
    from rilievo.docfa_dxf_r12 import scheda_r12
    src = _scheda(tmp_path / "s.dxf", [(10, 10, 14, 14), (10.3, 10.3, 13.7, 13.7)], [((12, 12), "deposito")])
    out = tmp_path / "o.dxf"
    v, nl, nt = scheda_r12(src, out, [[(10, 10), (14, 10), (14, 14), (10, 14)]])
    d = ezdxf.readfile(out)
    assert v == d.dxfversion == "AC1009" and (nl, nt) == (8, 1)
    assert d.layers.get("DOCFA_POLIGONI").is_off()
    assert all(" " not in la.dxf.name for la in d.layers)  # R12: niente spazi nei nomi dei layer
    p = d.modelspace().query('POLYLINE[layer=="DOCFA_POLIGONI"]')[0]
    assert p.is_closed and len(list(p.vertices)) == 4
