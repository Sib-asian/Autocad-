"""Esportazione: DXF, DWG (AutoCAD 2018 via ODA File Converter), PDF in scala, anteprime PNG."""
from __future__ import annotations

import collections
import shutil
import subprocess
import tempfile
from pathlib import Path

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from ezdxf.addons.drawing import Frontend, RenderContext  # noqa: E402
from ezdxf.addons.drawing.config import (BackgroundPolicy, ColorPolicy, Configuration,  # noqa: E402
                                         LineweightPolicy)
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402


def oda_disponibile() -> bool:
    return shutil.which("ODAFileConverter") is not None


VERSIONI_DWG = ("ACAD2000", "ACAD2004", "ACAD2007", "ACAD2010", "ACAD2013", "ACAD2018")


def _oda(cartella_in: Path, cartella_out: Path, formato: str, filtro: str, versione: str = "ACAD2018") -> None:
    if versione not in VERSIONI_DWG:
        raise ValueError(f"Versione DWG sconosciuta: {versione} ({', '.join(VERSIONI_DWG)})")
    cmd = ["ODAFileConverter", str(cartella_in), str(cartella_out), versione, formato, "0", "1", filtro]
    if shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a"] + cmd
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)


def dxf_a_dwg(dxf: Path, dwg: Path, versione: str = "ACAD2018") -> Path:
    with tempfile.TemporaryDirectory() as tin, tempfile.TemporaryDirectory() as tout:
        shutil.copy(dxf, Path(tin) / dxf.name)
        _oda(Path(tin), Path(tout), "DWG", "*.dxf", versione)
        prodotto = Path(tout) / (dxf.stem + ".dwg")
        if not prodotto.exists():
            raise RuntimeError("La conversione in DWG non ha prodotto il file")
        shutil.copy(prodotto, dwg)
    return dwg


def dwg_a_dxf(dwg: Path, dxf: Path) -> Path:
    with tempfile.TemporaryDirectory() as tin, tempfile.TemporaryDirectory() as tout:
        shutil.copy(dwg, Path(tin) / dwg.name)
        _oda(Path(tin), Path(tout), "DXF", "*.dwg")
        prodotto = Path(tout) / (dwg.stem + ".dxf")
        if not prodotto.exists():
            raise RuntimeError("La conversione da DWG non ha prodotto il file")
        shutil.copy(prodotto, dxf)
    return dxf


def conta_entita(doc) -> dict[str, int]:
    return dict(collections.Counter(e.dxftype() for e in doc.modelspace()))


def roundtrip_ok(dwg: str | Path, doc) -> bool:
    with tempfile.TemporaryDirectory() as t:
        back = dwg_a_dxf(Path(dwg), Path(t) / "rt.dxf")
        return conta_entita(ezdxf.readfile(back)) == conta_entita(doc)


COLORI_STAMPA = {"IPOTESI_DA_VERIFICARE": 1, "COMPARATIVA_DEMOLIZIONI": 2, "COMPARATIVA_COSTRUZIONI": 1, "FOTO": 5, "DEGRADO": 6, "LINEE_SEZIONE": 7, "RETINI": 8, "SEZ_TRATTEGGI": 8,
                 "SEZ_VISTO": 8, "COPERTURA_PIANTA": 8}


def _figura(doc):
    """Disegna il modelspace in nero su bianco; ipotesi in rosso e degrado in magenta."""
    originali = {ly.dxf.name: ly.dxf.color for ly in doc.layers}
    try:
        for ly in doc.layers:
            ly.dxf.color = COLORI_STAMPA.get(ly.dxf.name, 7)
        fig = plt.figure()
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        cfg = Configuration(color_policy=ColorPolicy.COLOR, lineweight_policy=LineweightPolicy.ABSOLUTE,
                            background_policy=BackgroundPolicy.WHITE, min_lineweight=0.1)
        Frontend(RenderContext(doc), MatplotlibBackend(ax, adjust_figure=False), config=cfg).draw_layout(
            doc.modelspace(), finalize=False)
    finally:
        for ly in doc.layers:
            ly.dxf.color = originali[ly.dxf.name]
    return fig, ax


def _pulisci_vertici(pts, chiusa: bool, tol: float = 0.0005) -> list:  # 0,5 mm (in metri)
    """Toglie i vertici a meno di `tol` dal precedente e quelli allineati con i vicini."""
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    if chiusa and len(out) > 2 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    cambiato = True
    while cambiato and len(out) > 3:
        cambiato = False
        n = len(out)
        for i in range(n if chiusa else n - 1):
            if not chiusa and i == 0:
                continue
            a, b, c = out[i - 1], out[i], out[(i + 1) % n]
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) <= tol * max(
                    1.0, abs(c[0] - a[0]) + abs(c[1] - a[1])):
                out.pop(i)
                cambiato = True
                break
    return out


def pianta_per_ape(ed, cartella: str | Path, nome: str, versione: str = "ACAD2000", testi: bool = False,
                   layer: str = "PIANTA", unita: str = "m") -> dict:
    """Pianta da importare nei programmi per l'APE (Blumatica, Termolog, TerMus...): solo muri, porte e nomi
    con superfici dei locali, in centimetri, spigolo esterno in basso a sinistra nell'origine, formato vecchio
    (AutoCAD 2000) e DXF di riserva. Lezione della pratica C001: Blumatica Energy 6.2 non apre il DWG 2018
    ("File non valido") e si confonde con tabelle, retini e quote. Pratica C002: l'utente vuole un solo layer
    bianco con linee normali e nessuna scritta (`layer`, `testi`)."""
    from ezdxf.math import Matrix44
    from .dxf.stile import nuovo_documento
    from .genera.pianta import disegna_pianta
    from .geometria import ingombro_muri
    cartella = Path(cartella)
    cartella.mkdir(parents=True, exist_ok=True)
    tmp = nuovo_documento(100)
    disegna_pianta(ed, tmp.modelspace(), 100, (0.0, 0.0), quote=False, titolo=None, linee_sezione=False)
    minx, miny, _, _ = ingombro_muri(ed).bounds
    # in metri (1 unita' = 1 m, come si disegna a 1:100: la stanza da 4,98 si misura 4,98); cm solo se chiesto
    fattore = 100.0 if unita == "cm" else 1.0
    m = Matrix44.translate(-minx, -miny, 0) @ Matrix44.scale(fattore, fattore, 1)
    geo = {"MURI", "TRAMEZZI", "APERTURE", "APERTURE_NASCOSTE"}
    doc = ezdxf.new("R2000", setup=False)
    doc.header["$INSUNITS"] = 5 if unita == "cm" else 6
    doc.header["$MEASUREMENT"] = 1
    if layer:
        doc.layers.add(layer, color=7)  # bianco, spessore di linea normale (di default)
    else:
        for ly in tmp.layers:
            if ly.dxf.name in geo | {"TESTI"} and ly.dxf.name not in doc.layers:
                doc.layers.add(ly.dxf.name, color=ly.dxf.color, lineweight=ly.dxf.lineweight)
    msp = doc.modelspace()
    for e in tmp.modelspace():
        t, lay = e.dxftype(), e.dxf.layer
        if t == "TEXT" and not testi:
            continue
        if t == "TEXT" and lay == "TESTI":
            testo = e.dxf.text.strip()
            if testo == "N" or testo.startswith("q."):
                continue  # nord senza simbolo e quote di pavimento: non servono al programma
        elif t not in ("LINE", "ARC", "LWPOLYLINE") or lay not in geo:
            continue  # retini, quote, sigle, simboli
        c = e.copy()
        c.transform(m)
        if t == "TEXT":
            c.dxf.style = "Standard"
        if t == "LWPOLYLINE":  # niente vertici doppi o allineati (residui numerici sotto il millimetro)
            pts = _pulisci_vertici([tuple(q[:2]) for q in c.get_points()], c.closed, tol=0.0005 * fattore)
            c.set_points(pts, format="xy")
        if layer:
            c.dxf.layer = layer
            for k in ("color", "lineweight", "linetype"):
                c.dxf.discard(k)  # tutto DaLayer: bianco, linea normale
            if t == "LWPOLYLINE":
                c.dxf.discard("const_width")
        msp.add_entity(c)
    dxf = cartella / f"{nome}_APE_{unita}_{versione}.dxf"
    doc.saveas(dxf)
    out = {"dxf": dxf}
    if oda_disponibile():
        with tempfile.TemporaryDirectory() as t:
            src = Path(t) / dxf.name
            shutil.copy(dxf, src)
            out["dwg"] = dxf_a_dwg(src, cartella / f"{nome}_APE_{unita}_{versione}.dwg", versione)
    return out


def esporta(tavole, cartella: str | Path, nome: str, dwg: bool = True, pdf: bool = True,
            png: bool = True, versione: str = "ACAD2018") -> dict:
    cartella = Path(cartella)
    cartella.mkdir(parents=True, exist_ok=True)
    out: dict = {}
    dxf = cartella / f"{nome}.dxf"
    tavole.doc.saveas(dxf)
    out["dxf"] = dxf
    if dwg and oda_disponibile():
        out["dwg"] = dxf_a_dwg(dxf, cartella / f"{nome}.dwg", versione)
    if pdf or png:
        fig, ax = _figura(tavole.doc)
        if pdf:
            out["pdf"] = cartella / f"{nome}.pdf"
            with PdfPages(out["pdf"]) as pp:
                for f in tavole.fogli:
                    _inquadra(fig, ax, f)
                    pp.savefig(fig)
        if png:
            out["png"] = []
            for f in tavole.fogli:
                _inquadra(fig, ax, f)
                (cartella / "anteprime").mkdir(exist_ok=True)
                p = cartella / "anteprime" / f"{nome}_tav{f.numero}.png"
                fig.savefig(p, dpi=110)
                out["png"].append(p)
        plt.close(fig)
    return out


def _inquadra(fig, ax, foglio):
    fig.set_size_inches(foglio.larghezza_mm / 25.4, foglio.altezza_mm / 25.4)
    x0, y0, x1, y1 = foglio.bbox
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal", adjustable="box")


# spessori di stampa per layer (1/100 mm) delle tavole composte (T001, T002)
SPESSORI_TAVOLA = {"RIQUADRO": 70, "IMP_PILASTRI": 35, "IMP_TRAVI": 35, "MURI": 35, "IMP_SOLAI": 25,
                   "Linee sezione": 25, "PORTE": 18, "IMP_TXT_PILASTRI": 18, "QUOTE": 13, "Linee_leggere": 13,
                   "TRATTEGGI": 9, "0": 25}


def pdf_tavola(dxf: str | Path, pdf: str | Path, riquadro: tuple[float, float, float, float],
               mm_per_unita: float = 10.0, margine_mm: float = 10.0, spessori: dict | None = None,
               font: str = "LiberationSans-Regular.ttf") -> tuple[float, float]:
    """PDF vettoriale IN SCALA VERA della tavola contenuta nel riquadro (x0, y0, x1, y1) dello spazio modello.

    mm_per_unita: millimetri di carta per unita' di disegno (fogli in metri a 1:100 -> 10).
    Solo cio' che sta nel riquadro va nel PDF (il resto del DWG del cliente no); tutto nero su bianco,
    spessori per layer, font disponibili al posto di arial/shx. Restituisce (larghezza, altezza) in mm.
    """
    import ezdxf
    from ezdxf import bbox as _bbox
    from ezdxf.addons.drawing import Frontend, RenderContext, layout, pymupdf
    from ezdxf.addons.drawing.config import (BackgroundPolicy, ColorPolicy, Configuration,
                                             LineweightPolicy)
    from ezdxf.math import BoundingBox2d

    doc = ezdxf.readfile(str(dxf))
    for nome, lw in (spessori or SPESSORI_TAVOLA).items():
        if doc.layers.has_entry(nome):
            doc.layers.get(nome).dxf.lineweight = lw
    for st in doc.styles:
        f = (st.dxf.get("font") or "").lower()
        if f.endswith(".shx") or "arial" in f or not f:
            st.dxf.font = font
    x0, y0, x1, y1 = riquadro
    cache = _bbox.Cache()

    def dentro(e) -> bool:
        try:
            b = _bbox.extents([e], cache=cache)
        except Exception:
            return False
        return b.has_data and b.extmin.x >= x0 - 1e-6 and b.extmax.x <= x1 + 1e-6 \
            and b.extmin.y >= y0 - 1e-6 and b.extmax.y <= y1 + 1e-6

    cfg = Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE,
                        lineweight_policy=LineweightPolicy.ABSOLUTE)
    be = pymupdf.PyMuPdfBackend()
    Frontend(RenderContext(doc), be, config=cfg).draw_layout(doc.modelspace(), filter_func=dentro)
    w = (x1 - x0) * mm_per_unita + 2 * margine_mm
    h = (y1 - y0) * mm_per_unita + 2 * margine_mm
    pagina = layout.Page(w, h, layout.Units.mm, margins=layout.Margins.all(margine_mm))
    imp = layout.Settings(fit_page=False, scale=mm_per_unita)
    Path(pdf).write_bytes(be.get_pdf_bytes(pagina, settings=imp, render_box=BoundingBox2d([(x0, y0), (x1, y1)])))
    return w, h
