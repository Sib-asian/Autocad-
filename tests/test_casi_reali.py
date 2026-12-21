"""Casi reali da non sbagliare mai piu'.

R001 (rustico, 24/11/2026): prospetti e sezioni rifatti molte volte. Errori trovati: pareti interne visibili nei
prospetti, gronde che sparivano, linee storte e dentelli negli angoli, totali diversi dalla pianta, tetti
reinterpretati dalle foto invece che presi dalle altezze scritte dall'utente. Questo test rigenera R001 e
pretende tavole pulite e coerenti con la pianta.
"""
from pathlib import Path

import pytest
import yaml

from rilievo.costruttore import costruisci
from rilievo.genera.tavola import componi_tavole
from rilievo.verifica import verifica

R001 = Path(__file__).parents[1] / "pratiche" / "R001" / "modello" / "rilievo.yaml"
C001 = Path(__file__).parents[1] / "pratiche" / "C001" / "modello" / "rilievo.yaml"
C002 = Path(__file__).parents[1] / "pratiche" / "C002" / "modello" / "rilievo.yaml"


@pytest.fixture(scope="module")
def r001():
    ed = costruisci(yaml.safe_load(R001.read_text(encoding="utf-8")))
    return ed, componi_tavole(ed, tavole={"prospetti", "sezioni"})


def test_r001_tetti_come_scritti_in_pianta(r001):
    ed, _ = r001
    alte = sorted(round(max(q.valore - f.spessore.valore for q in f.quote), 2) for f in ed.falde)
    assert len(ed.falde) == 3 and all(f.poligono for f in ed.falde)
    assert max(alte) >= 3.80  # H max 3,80 di Vano 1 e Vano 2 (piu' la pendenza sopra il muro)


def test_r001_verifica_senza_errori(r001):
    ed, t = r001
    rep = verifica(ed, t)
    errori = [(c.nome, c.dettagli[:3]) for c in rep.righe if c.esito == "ERRORE"]
    assert not errori
    nomi = {c.nome: c for c in rep.righe}
    assert nomi["Prospetti puliti"].esito == "OK"
    assert nomi["Catene di quote"].trovato.split()[0] != "0"


def test_r001_totali_dei_prospetti_uguali_alla_pianta(r001):
    _, t = r001
    testi = [d.dxf.text for d in t.doc.modelspace().query("DIMENSION")]
    # 0,35 + 6,35 + 0,35 + 3,85 + 0,45 = 11,35 (sud, nord, sezione A); 0,49 + 3,71 + 0,60 + 3,16 + 0,15 = 8,11
    assert testi.count("11,35") >= 2 and testi.count("8,11") >= 2
    assert "11,36" not in testi and "8,12" not in testi


# --- C001 (bottega da planimetria catastale, 25/11/2026): pianta per APE a 1:100. Al primo giro: 15 scritte
# sovrapposte nei locali piccoli, linee di sezione non richieste, quote totali doppie, ingresso tutto rosso
# anche se la larghezza era misurata, volume calcolato con 3,00 invece di 4,00, WC contato come residenziale.

@pytest.fixture(scope="module")
def c001():
    ed = costruisci(yaml.safe_load(C001.read_text(encoding="utf-8")))
    return ed, componi_tavole(ed, scala=100, tavole={"pianta"})


def test_c001_pianta_senza_scritte_sovrapposte(c001):
    from rilievo.verifica import testi_sovrapposti
    _, t = c001
    assert testi_sovrapposti(t.doc) == []


def test_c001_niente_linee_di_sezione_se_non_richieste(c001):
    _, t = c001
    assert len(t.doc.modelspace().query('*[layer=="LINEE_SEZIONE"]')) == 0


def test_c001_totali_esterni_una_volta_per_lato(c001):
    _, t = c001
    testi = [d.dxf.text for d in t.doc.modelspace().query("DIMENSION")]
    assert testi.count("4,95") == 2 and testi.count("7,65") == 2  # un totale per lato, non due


def test_c001_ingresso_misurato_disegnato_a_due_ante_e_non_rosso(c001):
    ed, t = c001
    msp = t.doc.modelspace()
    p1 = next(a for a in ed.aperture if a.id == "P1")
    assert p1.battente == "doppio" and abs(p1.larghezza - 2.31) < 0.005
    archi = [e for e in msp.query("ARC") if abs(e.dxf.radius * 1 - 2.31 / 2) < 0.01]
    assert len(archi) == 2
    rossi = [e for e in msp.query('LWPOLYLINE[layer=="IPOTESI_DA_VERIFICARE"]')
             if e.closed and abs(max(p[1] for p in e.get_points()) - min(p[1] for p in e.get_points()) - 2.31) < 0.02]
    assert not rossi  # rossa solo la sigla (altezza ipotizzata), non il vano misurato


def test_c001_superfici_e_volume_per_ape(c001):
    from rilievo.genera.tabelle import dati_generali
    ed, _ = c001
    dg = dati_generali(ed)
    assert float(dg.su) == 0.0  # bottega: anche WC e antibagno sono superficie non residenziale
    assert float(dg.snr) == pytest.approx(30.14, abs=0.01)
    assert float(dg.volume_vpp) == pytest.approx(float(dg.superficie_lorda) * 4.00, abs=0.05)  # h 4,00, non 3,00


# --- C002 (appartamento da planimetria catastale, 25/11/2026): il disimpegno largo 87 cm fu scambiato per un
# muro da 87 cm e due tramezzi si allungarono fino a metà corridoio, chiudendo lo spazio aperto.

def test_c002_niente_muri_dentro_i_locali():
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    from rilievo.geometria import poligono_locale
    ed = costruisci(yaml.safe_load(C002.read_text(encoding="utf-8")))
    assert max(m.spessore.valore for m in ed.muri) <= 0.30 + 1e-6  # solo muri da 30 e tramezzi da 10
    dati = yaml.safe_load(C002.read_text(encoding="utf-8"))
    from shapely.geometry import box
    stanze = unary_union([box(d["origine"][0], d["origine"][1], d["origine"][0] + d["larghezza"],
                              d["origine"][1] + d["profondita"]) for d in dati["locali"]])
    for m in ed.muri:
        asse = LineString(m.asse)
        assert asse.intersection(stanze.buffer(-0.02)).length < 0.01, m.id  # nessun asse passa in un locale


# --- C003 (appartamento al primo piano da catastale con muri inclinati, 25/11/2026): la vettorializzazione
# automatica dei pixel dava tramezzi ondulati, moncherini e scalini. Rimedio: assi dei muri letti a mano
# (rette) in modello/assi.yaml e muri costruiti dagli assi (rilievo/assi.py).
C003 = Path(__file__).parents[1] / "pratiche" / "C003" / "modello" / "assi.yaml"


def test_c003_pianta_ape_da_assi_pulita(tmp_path):
    import ezdxf
    from rilievo.assi import carica, locali, pezzetti, pianta_ape_da_assi
    d = carica(C003)
    out = pianta_ape_da_assi(d, tmp_path, "C003")
    doc = ezdxf.readfile(out["dxf"])
    assert doc.dxfversion == "AC1015" and doc.header["$INSUNITS"] == 6  # AutoCAD 2000, metri
    msp = doc.modelspace()
    assert {e.dxf.layer for e in msp} == {"PIANTA"}
    assert {e.dxftype() for e in msp} <= {"LWPOLYLINE", "LINE", "ARC"}  # niente scritte ne' quote
    assert pezzetti(out["dxf"]) == []  # nessun moncherino o scalino sotto i 9 cm
    sup = sorted(p.area for p in locali(d))
    assert len(sup) == 8 and abs(sum(sup) - 83.5) < 0.5  # 8 locali, ~83,5 m2 calpestabili (in metri!)
    x0, y0, x1, y1 = out["geometria"]["fuori"].bounds
    assert 9 < x1 - x0 < 14 and 11 < y1 - y0 < 16


def test_vano_vicino_a_un_tramezzo_arriva_alla_faccia():
    from shapely.geometry import box
    from rilievo.assi import geometria
    d = {"spessori": {"esterni": 0.30, "interni": 0.10},
         "contorno": [[0, 0], [6, 0], [6, 4], [0, 4]],
         "tramezzi": [[[3, 0], [3, 4]], [[3, 2], [6, 2]]],
         # porta sul tramezzo verticale che finisce a 4 cm dalla faccia del tramezzo orizzontale (y = 1,95)
         "porte_interne": [{"centro": [3, 1.51], "larghezza": 0.80}]}
    g = geometria(d)
    assert not g["massa"].intersects(box(2.95, 1.12, 3.05, 1.94))
    pezzo = g["massa"].intersection(box(2.9, 1.9, 3.1, 1.95))
    assert pezzo.area < 1e-6  # il vano arriva alla faccia: nessun pezzetto da 4 cm


# --- C004 (piano terra, catastale ortogonale, 26/11/2026): `rilievo assi` pulito al primo giro.
C004 = Path(__file__).parents[1] / "pratiche" / "C004" / "modello" / "assi.yaml"


def test_c004_pianta_ape_da_assi(tmp_path):
    import ezdxf
    from rilievo.assi import carica, locali, pezzetti, pianta_ape_da_assi
    d = carica(C004)
    out = pianta_ape_da_assi(d, tmp_path, "C004")
    doc = ezdxf.readfile(out["dxf"])
    assert doc.header["$INSUNITS"] == 6 and {e.dxf.layer for e in doc.modelspace()} == {"PIANTA"}
    assert pezzetti(out["dxf"]) == []  # anche lo scalino di 1 mm del primo giro
    sup = sorted(p.area for p in locali(d))
    assert len(sup) == 9 and abs(sum(sup) - 110.7) < 0.5 and abs(sup[-1] - 31.4) < 0.2  # soggiorno 31,4 m2


def test_vano_non_attraversa_il_tramezzo():
    """C005: con la tolleranza a 12 cm una finestra arrivava alla faccia opposta di un tramezzo innestato."""
    from shapely.geometry import box
    from rilievo.assi import geometria
    d = {"spessori": {"esterni": 0.30, "interni": 0.10},
         "contorno": [[0, 0], [6, 0], [6, 4], [0, 4]],
         "tramezzi": [[[0, 2], [6, 2]]],
         # finestra sul muro est che finisce 2 cm sotto il tramezzo (faccia a y = 1,95)
         "finestre": [{"da": [6, 1.0], "a": [6, 1.93]}]}
    g = geometria(d)
    a, b, _ = g["finestre"][0]
    assert abs(max(a[1], b[1]) - 1.95) < 1e-6  # alla faccia dalla sua parte, non a 2,05
    assert g["massa"].intersection(box(5.85, 1.96, 6.15, 2.04)).area > 0.02  # il nodo del tramezzo resta


# --- C005 (secondo piano, appartamento stretto, 26/11/2026)
C005 = Path(__file__).parents[1] / "pratiche" / "C005" / "modello" / "assi.yaml"


def test_c005_pianta_ape_da_assi(tmp_path):
    from rilievo.assi import carica, locali, pezzetti, pianta_ape_da_assi
    d = carica(C005)
    out = pianta_ape_da_assi(d, tmp_path, "C005")
    assert pezzetti(out["dxf"]) == []
    sup = sorted(p.area for p in locali(d))
    assert len(sup) == 9 and abs(sum(sup) - 91.2) < 0.5


def test_contorno_esterno_con_spessore_per_lato():
    """C006: facce esterne + spessore di ogni lato; due lati allineati con spessori diversi fanno uno scalino."""
    from rilievo.assi import geometria, locali
    d = {"spessori": {"esterni": 0.30, "interni": 0.10},
         "contorno_esterno": [[0, 0], [6, 0], [6, 2], [6, 4], [0, 4]],
         "spessori_contorno": [0.30, 0.10, 0.30, 0.30, 0.20],
         "tramezzi": [[[0, 2], [6, 2], 0.15]]}
    g = geometria(d)
    assert abs(g["fuori"].area - 24.0) < 1e-9
    sup = sorted(p.area for p in locali(d))
    # sotto: 0,20..5,90 x 0,30..1,925 ; sopra: 0,20..5,70 x 2,075..3,70
    assert abs(sup[0] - 5.5 * 1.625) < 1e-6 and abs(sup[1] - 5.7 * 1.625) < 1e-6


# --- C006 (appartamento + garage in un solo DWG, 09/12/2026)
C006 = Path(__file__).parents[1] / "pratiche" / "C006" / "modello" / "assi.yaml"


def test_c006_due_piante_in_un_dwg(tmp_path):
    import ezdxf
    from rilievo.assi import carica, locali, pezzetti, pianta_ape_da_assi, piante
    d = carica(C006)
    out = pianta_ape_da_assi(d, tmp_path, "C006")
    assert pezzetti(out["dxf"]) == []
    doc = ezdxf.readfile(out["dxf"])
    xs = [p[0] for e in doc.modelspace().query("LWPOLYLINE") for p in e.get_points()]
    assert min(xs) >= -0.01 and max(xs) > 14.0  # il garage sta a destra dell'appartamento
    app, gar = piante(d)
    s_app = sorted(p.area for p in locali(app))
    # v2: compreso il corridoio d'ingresso a ovest con la scala (17,8 m2), che la prima consegna aveva lasciato
    # fuori scambiandolo per vano scala condominiale
    assert len(s_app) == 10 and abs(sum(s_app) - 119.1) < 0.5 and 17.3 < s_app[-3] < 18.3
    assert abs(sum(p.area for p in locali(gar)) - 14.30) < 0.1
    from rilievo.assi import locali_aperti
    assert locali_aperti(d, out["dxf"]) == []  # porte, finestre e basculante chiudono ogni vano


def test_porta_senza_anta_chiude_il_vano_senza_arco(tmp_path):
    """Basculante del garage (C006 v2): solo le due facce del muro, niente anta da 2,20 m."""
    import ezdxf
    from rilievo.assi import locali_aperti, pianta_ape_da_assi
    d = {"spessori": {"esterni": 0.30, "interni": 0.10}, "aperture_chiuse": True,
         "contorno": [[0, 0], [6, 0], [6, 4], [0, 4]],
         "porte_interne": [{"centro": [6, 2], "larghezza": 2.2, "anta": False}]}
    out = pianta_ape_da_assi(d, tmp_path, "garage")
    assert locali_aperti(d, out["dxf"]) == []
    assert len(ezdxf.readfile(out["dxf"]).modelspace().query("ARC")) == 0


def test_porte_chiuse_ogni_locale_e_un_contorno_chiuso(tmp_path):
    """C007: con aperture_chiuse le porte hanno le linee sulle facce del muro, l'anta e l'arco: in Blumatica
    ogni vano deve essere un contorno chiuso."""
    import ezdxf
    from rilievo.assi import locali_aperti, pianta_ape_da_assi
    d = {"spessori": {"esterni": 0.30, "interni": 0.10},
         "contorno": [[0, 0], [6, 0], [6, 4], [0, 4]],
         "tramezzi": [[[3, 0], [3, 4]]],
         "porte_interne": [{"centro": [3, 2], "larghezza": 0.8, "verso": [4, 2]}],
         "ingresso": {"da": [0, 1], "a": [0, 1.9]}}
    out = pianta_ape_da_assi(d, tmp_path, "aperta")
    assert locali_aperti({**d, "aperture_chiuse": True}, out["dxf"])  # senza: la porta lascia il vano aperto
    out = pianta_ape_da_assi({**d, "aperture_chiuse": True}, tmp_path, "chiusa")
    assert locali_aperti({**d, "aperture_chiuse": True}, out["dxf"]) == []
    tipi = [e.dxftype() for e in ezdxf.readfile(out["dxf"]).modelspace()]
    assert tipi.count("ARC") == 2  # porta interna e ingresso con l'arco di apertura


C007 = Path(__file__).parents[1] / "pratiche" / "C007" / "modello" / "assi.yaml"


def test_c007_due_piani_porte_chiuse(tmp_path):
    from rilievo.assi import carica, locali, locali_aperti, pezzetti, pianta_ape_da_assi, piante
    d = carica(C007)
    out = pianta_ape_da_assi(d, tmp_path, "C007")
    assert pezzetti(out["dxf"]) == [] and locali_aperti(d, out["dxf"]) == []
    pt, pp = piante(d)
    assert abs(sum(p.area for p in locali(pt)) - 40.76) < 0.3 and len(locali(pp)) == 5


def test_piante_separate_un_dwg_per_piano_con_origine_zero(tmp_path):
    """BlumatiCAD Energy lavora a livelli: ogni piano si importa da solo e i piani devono sovrapporsi."""
    import ezdxf
    from ezdxf import bbox
    from rilievo.assi import carica, piante_separate
    d = carica(Path(__file__).parents[1] / "pratiche" / "C007" / "modello" / "assi.yaml")
    out = piante_separate(d, tmp_path, "t")
    assert len(out) == 2
    ext = [bbox.extents(ezdxf.readfile(o["dxf"]).modelspace()) for o in out]
    for e in ext:
        assert abs(e.extmin.x) < 0.5 and abs(e.extmin.y) < 0.5
    assert abs(ext[0].extmax.x - ext[1].extmax.x) < 0.5


def test_t002_registro_fonti_blocca_dati_inventati_e_conflitti():
    """T002: pendenza +2,90, piastra 30x30 e gronda erano scelte mie: il controllo deve fermarle."""
    from rilievo.fonti import controlla
    reg = {"dati": [
        {"nome": "altezza lato P1-P3", "valore": 2.90, "fonte": "scelta"},
        {"nome": "gronda", "valore": "si", "fonte": "proposta"},
        {"nome": "piastra", "valore": "300x300", "fonte": "esecutivi"},
        {"nome": "piastra", "valore": "250x250", "fonte": "schizzo"},
        {"nome": "acciaio", "valore": "S235", "fonte": "esempio"},
    ], "mancanti": ["Nord"]}
    p = " | ".join(controlla(reg))
    assert "altezza lato P1-P3" in p and "gronda" in p and "piastra" in p and "Nord" in p
    assert "acciaio" not in p
    # quando l'utente decide, il conflitto e' risolto
    ok = {"dati": [{"nome": "piastra", "valore": "300x300", "fonte": "esempio"},
                   {"nome": "piastra", "valore": "250x250", "fonte": "utente"}]}
    assert controlla(ok) == []


def test_t002_registro_della_pratica_ha_solo_dati_con_fonte():
    from pathlib import Path
    from rilievo.fonti import controlla_file
    f = Path(__file__).resolve().parents[1] / "pratiche" / "T002" / "modello" / "fonti.yaml"
    p = controlla_file(f)
    assert all(x.startswith("manca ") for x in p), p      # restano solo le domande aperte


def test_pdf_tavola_in_scala_vera_solo_il_riquadro(tmp_path):
    """T002: il PDF della tavola e' in scala vera (1 unita' = 10 mm) e contiene solo il foglio."""
    import ezdxf
    import pymupdf
    from rilievo.esporta import pdf_tavola
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (20, 0), (20, 10), (0, 10)], close=True, dxfattribs={"layer": "RIQUADRO"})
    msp.add_line((2, 2), (12, 2))                         # 10 unita' = 100 mm
    msp.add_line((-50, -50), (-40, -40))                 # materiale del cliente fuori dal foglio
    f = tmp_path / "t.dxf"; doc.saveas(f)
    w, h = pdf_tavola(f, tmp_path / "t.pdf", (0, 0, 20, 10), margine_mm=5)
    assert (round(w), round(h)) == (210, 110)
    pag = pymupdf.open(tmp_path / "t.pdf")[0]
    assert round(pag.rect.width / 72 * 25.4) == 210
    xs = [p.x for g in pag.get_drawings() for it in g["items"] for p in it[1:] if hasattr(p, "x")]
    assert (max(xs) - min(xs)) / 72 * 25.4 < 202           # niente fuori dal riquadro
    linee = [it for g in pag.get_drawings() for it in g["items"] if it[0] == "l"]
    assert any(abs(abs(it[2].x - it[1].x) / 72 * 25.4 - 100) < 0.5 for it in linee)


C008 = Path(__file__).parents[1] / "pratiche" / "C008" / "modello" / "assi.yaml"


def test_c008_muri_aggiunti_scale_e_confini(tmp_path):
    """C008: il catastale ha il perimetro a linea singola (facce interne): i muri si aggiungono verso
    l'esterno; il muro di confine prosegue lungo la scala esterna (`muri_extra`) e scale e confine del
    cortile sono `linee` libere. Tre piante: piano terra, semicantinato, terrazza."""
    import ezdxf
    from rilievo.assi import carica, geometria, locali, pezzetti, pianta_ape_da_assi, piante
    d = carica(C008)
    out = pianta_ape_da_assi(d, tmp_path, "C008")
    assert pezzetti(out["dxf"]) == []
    pt, sem, ter = piante(d)
    assert len(locali(pt)) == 7 and abs(sum(p.area for p in locali(pt)) - 93.6) < 0.5
    g = geometria(pt)
    from shapely.geometry import Polygon
    extra = Polygon(pt["muri_extra"][0])
    pezzo = [q for q in g["massa"].geoms if q.intersects(extra)]
    assert len(pezzo) == 1 and pezzo[0].area > extra.area * 5  # si fonde con il muro della casa, nessun doppione
    assert len(g["linee"]) > 15  # gradini, frecce, confine del cortile
    assert abs(g["fuori"].bounds[2] - g["fuori"].bounds[0] - 8.11) < 0.05  # 7,11 interni + 2 x 0,50
    assert len(ezdxf.readfile(out["dxf"]).modelspace().query("ARC")) == 12
