"""Pianta per APE dagli assi dei muri (pratica C003).

Quando la planimetria catastale ha muri inclinati, rientranze e locali non rettangolari, il rilievo per locali
rettangolari non basta e la vettorializzazione automatica dei pixel viene ondulata e piena di moncherini.
Qui si parte dagli **assi** letti a mano sul catastale raddrizzato (rette, quindi muri dritti per costruzione):

- `contorno`: anello degli assi dei muri esterni (spessore `esterni`, di norma 30 cm);
- `tramezzi`: segmenti d'asse dei muri interni (spessore `interni`, di norma 10 cm), con gli estremi sugli assi
  dei muri in cui si innestano;
- `porte_interne` (vani liberi; con `aperture_chiuse` anta e arco, o solo le facce con `anta: false`), `finestre`, `ingresso` (con anta e arco), `balconi` (solo il bordo libero).

Tutte le coordinate sono in metri, y verso l'alto. Il risultato e' la pianta "solo disegno" per Blumatica e
simili: un layer bianco, linee normali, niente scritte ne' quote, AutoCAD 2000, in metri (lezioni C001-C003).
"""
from __future__ import annotations

import math
import shutil
import tempfile
from pathlib import Path

import ezdxf
import numpy as np
import yaml
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

MITRA = {"join_style": "mitre", "mitre_limit": 10.0}


def carica(percorso: str | Path) -> dict:
    return yaml.safe_load(Path(percorso).read_text(encoding="utf-8"))


def _anello_spostato(esterno: list, spessori: list, frazione: float) -> tuple[list, list]:
    """Anello ottenuto spostando ogni lato del contorno esterno verso l'interno di `frazione` del suo spessore
    (1 = faccia interna, 0,5 = asse). Restituisce i vertici dell'anello e, per ogni lato, i suoi due estremi.
    Due lati consecutivi allineati con spessori diversi danno uno scalino (pratica C006)."""
    P = [np.array(p, float) for p in esterno]
    n = len(P)
    area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) / 2
    righe = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        u = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([-u[1], u[0]]) if area > 0 else np.array([u[1], -u[0]])  # verso l'interno
        righe.append((a + nrm * spessori[i] * frazione, u))
    vert, estremi = [], [[None, None] for _ in range(n)]
    for j in range(n):
        (p1, u1), (p2, u2) = righe[j - 1], righe[j]
        seno = u1[0] * u2[1] - u1[1] * u2[0]
        if abs(seno) < 1e-9:  # allineati: scalino nel vertice
            q1 = p1 + u1 * float(np.dot(P[j] - p1, u1))
            q2 = p2 + u2 * float(np.dot(P[j] - p2, u2))
            vert += [q1] if np.allclose(q1, q2) else [q1, q2]
        else:
            t = float(np.linalg.solve(np.array([u1, -u2]).T, p2 - p1)[0])
            q1 = q2 = p1 + u1 * t
            vert.append(q1)
        estremi[j - 1][1], estremi[j][0] = q1, q2
    return vert, estremi


def _contorno(d: dict) -> tuple[list, list, Polygon | None, Polygon | None]:
    """Contorno come assi (`contorno`, spessore unico) o come facce esterne con spessore per lato
    (`contorno_esterno` + `spessori_contorno`, pratica C006). Restituisce anello degli assi, segmenti d'asse
    dei lati, poligono esterno e poligono interno (None se si usa lo spessore unico)."""
    if "contorno_esterno" in d:
        est, sp = d["contorno_esterno"], d["spessori_contorno"]
        if len(sp) != len(est):
            raise ValueError("spessori_contorno: serve uno spessore per ogni lato del contorno_esterno")
        assi, estremi = _anello_spostato(est, sp, 0.5)
        interno, _ = _anello_spostato(est, sp, 1.0)
        segs = [(a, b, sp[i]) for i, (a, b) in enumerate(estremi)]
        return [tuple(map(float, p)) for p in assi], segs, Polygon(est), Polygon(interno)
    se = d["spessori"]["esterni"]
    c = [np.array(p, float) for p in d["contorno"]]
    return d["contorno"], [(c[i], c[(i + 1) % len(c)], se) for i in range(len(c))], None, None


def _segmenti(d: dict) -> list[tuple[np.ndarray, np.ndarray, float]]:
    """Segmenti d'asse dei muri: prima i lati del contorno, poi i tramezzi ([a, b] o [a, b, spessore])."""
    si = d["spessori"]["interni"]
    segs = list(_contorno(d)[1])
    for t in d.get("tramezzi", []):
        segs.append((np.array(t[0], float), np.array(t[1], float), float(t[2]) if len(t) > 2 else si))
    return segs


def _dist(p, a, b) -> float:
    return LineString([tuple(a), tuple(b)]).distance(Point(tuple(p)))


def _muro_di(p, segs, escludi=None):
    """Il muro il cui asse passa piu' vicino al punto p."""
    cand = [s for s in segs if s is not escludi]
    return min(cand, key=lambda s: _dist(p, s[0], s[1]))


def _rettangolo(a, b, mezzo: float) -> Polygon:
    return LineString([tuple(a), tuple(b)]).buffer(mezzo, cap_style="flat")


def geometria(d: dict) -> dict:
    """Massa muraria (con i vani gia' tagliati) e simboli: finestre, ingresso, balconi."""
    assi, lati, esterno, interno = _contorno(d)
    anello = Polygon(assi)
    if not anello.is_valid or anello.area <= 0:
        raise ValueError("contorno degli assi non valido (si incrocia?)")
    if esterno is None:
        se = d["spessori"]["esterni"]
        fuori = anello.buffer(se / 2, **MITRA)
        pezzi = [fuori.difference(anello.buffer(-se / 2, **MITRA))]
    else:
        if not (esterno.is_valid and interno.is_valid):
            raise ValueError("contorno_esterno o spessori_contorno non validi (l'anello interno si incrocia?)")
        fuori = esterno
        pezzi = [esterno.difference(interno)]
    segs = _segmenti(d)
    for s in segs[len(lati):]:
        a, b, sp = s
        u = (b - a) / np.linalg.norm(b - a)
        # ogni estremo entra nel muro in cui si innesta di meta' del suo spessore: spigoli puliti, niente sporgenze
        ext = []
        for p in (a, b):
            altri = [t[2] for t in segs if t is not s and _dist(p, t[0], t[1]) < 1e-3]
            ext.append(max(altri) / 2 if altri else 0.0)
        pezzi.append(_rettangolo(a - u * ext[0], b + u * ext[1], sp / 2))
    massa = unary_union(pezzi).intersection(fuori)
    # muri fuori dal contorno (muro di confine che prosegue lungo una scala esterna, pratica C008): si uniscono
    # alla massa, cosi' il disegno resta un contorno unico senza linee doppie
    extra = [Polygon(p) for p in d.get("muri_extra", [])]
    if extra:
        massa = unary_union([massa, *extra])
    tagli, finestre, ingresso, porte = [], [], None, []

    def facce(muro):
        """Posizioni (lungo l'asse del muro) delle facce dei muri che vi s'innestano o lo incrociano."""
        a, b, _ = muro
        L = float(np.linalg.norm(b - a))
        u = (b - a) / L
        asse = LineString([tuple(a), tuple(b)])
        out = []
        for t in segs:
            if t is muro:
                continue
            v = (t[1] - t[0]) / np.linalg.norm(t[1] - t[0])
            seno = abs(float(u[0] * v[1] - u[1] * v[0]))
            if seno < 0.2 or LineString([tuple(t[0]), tuple(t[1])]).distance(asse) > t[2]:
                continue
            # punto in cui l'asse dell'altro muro taglia questo asse (rette)
            A = np.array([u, -v]).T
            s = float(np.linalg.solve(A, t[0] - a)[0])
            mezzo = t[2] / 2 / seno
            out.append((s - mezzo, s + mezzo))  # facce del muro che s'innesta: prima e dopo
        return out

    def vano(p, q, muro, tol=0.12):
        """Vano da p a q sull'asse del muro; un estremo a meno di `tol` dalla faccia di un muro che s'innesta
        arriva alla faccia: niente pezzetti di muro di pochi centimetri (pratica C003). 12 cm dalla C005: le
        crocette del catastale sono approssimate e un pezzetto da 8-12 cm si vede come un dentino."""
        a, b, _ = muro
        u = (b - a) / np.linalg.norm(b - a)
        s0, s1 = sorted(float(np.dot(np.asarray(x, float) - a, u)) for x in (p, q))
        for f0, f1 in facce(muro):
            # il vano arriva alla faccia del muro dalla sua parte, mai alla faccia opposta (non lo attraversa)
            if abs(s0 - f1) < tol:
                s0 = f1
            if abs(s1 - f0) < tol:
                s1 = f0
        return a + u * s0, a + u * s1, u

    for p in d.get("porte_interne", []):
        muro = _muro_di(p["centro"], segs)
        w = p.get("larghezza", 0.80)
        c = np.asarray(p["centro"], float)
        u0 = (muro[1] - muro[0]) / np.linalg.norm(muro[1] - muro[0])
        a, b, uu = vano(c - u0 * w / 2, c + u0 * w / 2, muro)
        tagli.append(_rettangolo(a, b, muro[2] / 2 + 0.01))
        # cerniera dalla parte del muro piu' vicino (l'anta aperta resta lungo il muro), salvo indicazione
        s_a = float(np.dot(a - muro[0], uu))
        s_b = float(np.dot(b - muro[0], uu))
        ff = [f for f in sum(facce(muro), ())] or [s_a - 9, s_b + 9]
        cern = p.get("cerniera") or ("da" if min(abs(s_a - f) for f in ff) <= min(abs(s_b - f) for f in ff) else "a")
        nn = np.array([-uu[1], uu[0]])
        if p.get("verso") is not None and float(np.dot(np.asarray(p["verso"], float) - (a + b) / 2, nn)) < 0:
            nn = -nn
        porte.append((a, b, nn, muro[2], cern if p.get("anta", True) else None))
    for f in d.get("finestre", []):
        muro = _muro_di((np.add(f["da"], f["a"])) / 2, segs)
        a, b, _ = vano(f["da"], f["a"], muro)
        tagli.append(_rettangolo(a, b, muro[2] / 2 + 0.01))
        finestre.append((a, b, muro[2]))
    if d.get("ingresso"):
        g = d["ingresso"]
        muro = _muro_di((np.add(g["da"], g["a"])) / 2, segs)
        a, b, u = vano(g["da"], g["a"], muro)
        if float(np.dot(np.subtract(g["a"], g["da"]), u)) < 0:
            a, b, u = b, a, -u  # cerniera dalla parte di `da`
        tagli.append(_rettangolo(a, b, muro[2] / 2 + 0.01))
        n = np.array([-u[1], u[0]])
        m = (a + b) / 2
        if not anello.contains(Point(tuple(m + n * 0.3))):
            n = -n  # verso l'interno
        ingresso = (a, b, n, muro[2])
    if tagli:
        massa = massa.difference(unary_union(tagli))
    bordi = []
    for pl in d.get("balconi", []):
        libero = LineString(pl).difference(fuori.buffer(0.005, **MITRA))
        bordi += [g for g in getattr(libero, "geoms", [libero]) if g.length > 0.05]
    # linee libere disegnate cosi' come sono: gradini e frecce delle scale, confini del cortile (pratica C008)
    linee = [LineString(pl) for pl in d.get("linee", []) if len(pl) >= 2]
    return {"massa": massa, "anello": anello, "fuori": fuori, "finestre": finestre, "ingresso": ingresso,
            "balconi": bordi, "porte": porte, "chiuse": bool(d.get("aperture_chiuse")), "linee": linee}


def _pulisci(pts, chiusa: bool, tol: float = 0.0005) -> list:
    from .esporta import _pulisci_vertici
    return _pulisci_vertici(pts, chiusa, tol=tol)


def piante(d: dict) -> list[dict]:
    """Le piante del file: una sola (il file stesso) o l'elenco `piante` (piu' unita' nello stesso DWG, pratica
    C006), ognuna con `nome` e `origine` (dove va lo spigolo esterno in basso a sinistra, in metri); gli
    `spessori` e `aperture_chiuse` non indicati si prendono dal file."""
    if "piante" not in d:
        return [d]
    comuni = {k: v for k, v in d.items() if k in ("spessori", "aperture_chiuse")}
    return [{**comuni, **p} for p in d["piante"]]


def disegna_dxf(d: dict, dxf: str | Path) -> dict:
    """DXF R2000 in metri, un solo layer bianco PIANTA. Ogni pianta ha lo spigolo esterno in basso a sinistra
    nella sua `origine` (0,0 se c'e' una pianta sola)."""
    doc = ezdxf.new("R2000", setup=False)
    doc.header["$INSUNITS"] = 6  # metri
    doc.header["$MEASUREMENT"] = 1
    doc.layers.add("PIANTA", color=7)
    msp = doc.modelspace()
    att = {"layer": "PIANTA"}
    tutte = []
    for pianta in piante(d):
        g = geometria(pianta)
        tutte.append(g)
        _disegna(msp, g, att, pianta.get("origine", (0.0, 0.0)))
    doc.saveas(dxf)
    if len(tutte) == 1:
        return tutte[0]
    return {"piante": tutte, "fuori": unary_union([g["fuori"] for g in tutte])}


def _disegna(msp, g: dict, att: dict, origine) -> None:
    massa = g["massa"]
    x0, y0 = g["fuori"].bounds[:2]
    ox, oy = float(origine[0]), float(origine[1])
    T = lambda p: (round(float(p[0]) - x0 + ox, 4), round(float(p[1]) - y0 + oy, 4))  # noqa: E731
    poligoni = massa.geoms if isinstance(massa, MultiPolygon) else [massa]
    for pg in poligoni:
        for r in [pg.exterior, *pg.interiors]:
            msp.add_lwpolyline(_pulisci([T(p) for p in r.coords[:-1]], True), close=True, dxfattribs=att)
    for a, b, sp in g["finestre"]:  # le due facce del muro e la doppia linea del vetro
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        for k in (-sp / 2, sp / 2, -0.01, 0.01):
            msp.add_line(T(a + n * k), T(b + n * k), dxfattribs=att)
    def porta(a, b, n, sp, chiudi):
        """Anta aperta a 90 gradi dalla cerniera `a` verso n, arco di apertura; con `chiudi` anche le due linee
        sulle facce del muro, cosi' ogni locale resta un contorno chiuso (pratica C007, per Blumatica)."""
        if chiudi:
            for k in (-sp / 2, sp / 2):
                msp.add_line(T(a + n * k), T(b + n * k), dxfattribs=att)
        w = float(np.linalg.norm(b - a))
        cern = a + n * sp / 2
        msp.add_line(T(cern), T(cern + n * w), dxfattribs=att)
        ang_b = math.degrees(math.atan2(*(b - a)[::-1]))
        ang_p = math.degrees(math.atan2(n[1], n[0]))
        s, e = (ang_b, ang_p) if (ang_p - ang_b) % 360 < 180 else (ang_p, ang_b)
        msp.add_arc(T(cern), w, s, e, dxfattribs=att)

    if g["ingresso"] is not None:  # anta aperta a 90 gradi verso l'interno e arco di apertura
        a, b, n, sp = g["ingresso"]
        porta(a, b, n, sp, g.get("chiuse"))
    if g.get("chiuse"):  # porte interne disegnate (con aperture_chiuse); altrimenti restano vani liberi
        for a, b, n, sp, cern in g["porte"]:
            if cern is None:  # senza anta (basculante, portone scorrevole): solo le facce del muro, vano chiuso
                for k in (-sp / 2, sp / 2):
                    msp.add_line(T(a + n * k), T(b + n * k), dxfattribs=att)
                continue
            if cern == "a":
                a, b = b, a
            porta(a, b, n, sp, True)
    for ln in g["balconi"] + g.get("linee", []):
        msp.add_lwpolyline(_pulisci([T(p) for p in ln.coords], False), dxfattribs=att)


def pianta_ape_da_assi(d: dict, cartella: str | Path, nome: str, versione: str = "ACAD2000") -> dict:
    from .esporta import dxf_a_dwg, oda_disponibile
    cartella = Path(cartella)
    cartella.mkdir(parents=True, exist_ok=True)
    dxf = cartella / f"{nome}_APE_m_{versione}.dxf"
    g = disegna_dxf(d, dxf)
    out = {"dxf": dxf, "geometria": g}
    if oda_disponibile():
        with tempfile.TemporaryDirectory() as t:
            src = Path(t) / dxf.name
            shutil.copy(dxf, src)
            out["dwg"] = dxf_a_dwg(src, cartella / f"{nome}_APE_m_{versione}.dwg", versione)
    return out


def piante_separate(d: dict, cartella: str | Path, nome: str, versione: str = "ACAD2000") -> list[dict]:
    """Un DWG per ogni pianta, tutte con origine 0,0: per programmi a livelli (BlumatiCAD Energy) che
    sovrappongono i piani. Il file unico affianca i piani; questi si importano uno per livello (lezione C007)."""
    out = []
    for i, p in enumerate(piante(d)):
        q = {k: v for k, v in d.items() if k != "piante"}
        q["piante"] = [{**p, "origine": [0.0, 0.0]}]
        out.append(pianta_ape_da_assi(q, cartella, f"{nome}_piano{i + 1}", versione=versione))
    return out


def locali(d: dict) -> list[Polygon]:
    """Superfici calpestabili: l'interno del contorno meno i muri (i vani delle porte uniscono i locali,
    quindi si calcolano sulla massa senza tagli). Con piu' piante, quelle della prima: vedi `piante`."""
    d = piante(d)[0]
    d2 = {k: v for k, v in d.items() if k not in ("porte_interne", "finestre", "ingresso")}
    g = geometria(d2)
    vuoti = g["fuori"].difference(g["massa"])
    return [p for p in getattr(vuoti, "geoms", [vuoti]) if p.area > 0.5 and g["anello"].contains(p.centroid)]


def locali_aperti(d: dict, dxf: str | Path, tol: float = 0.02) -> list[tuple[str, float]]:
    """Con `aperture_chiuse`: i locali che nel DXF non sono un contorno chiuso (le linee delle porte e delle
    finestre devono chiudere ogni vano, come vuole Blumatica; pratica C007). Restituisce (pianta, m2)."""
    from shapely.ops import polygonize
    doc = ezdxf.readfile(str(dxf))
    linee = []
    for e in doc.modelspace():
        if e.dxftype() == "LWPOLYLINE":
            p = [(q[0], q[1]) for q in e.get_points()]
            linee.append(LineString(p + p[:1] if e.closed else p))
        elif e.dxftype() == "LINE":
            linee.append(LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]))
    facce = list(polygonize(unary_union(linee)))
    out = []
    from shapely.affinity import translate
    for p in piante(d):
        x0, y0 = geometria(p)["fuori"].bounds[:2]
        ox, oy = (float(v) for v in p.get("origine", (0.0, 0.0)))
        for loc in locali(p):
            loc = translate(loc, ox - x0, oy - y0)  # nel DXF ogni pianta e' spostata nella sua origine
            # un locale e' chiuso se le facce che lo compongono lo coprono tutto: una scala disegnata dentro il
            # vano lo divide in piu' facce, ma resta chiuso (pratica C008)
            dentro = sum(f.area for f in facce if loc.buffer(tol).contains(f))
            if abs(dentro - loc.area) >= tol * max(1.0, loc.length):
                out.append((p.get("nome", "Pianta"), round(loc.area, 2)))
    return out


def pezzetti(dxf: str | Path, minimo: float = 0.09) -> list[tuple]:
    """Lati dei contorni dei muri piu' corti di `minimo` (in metri): moncherini, scalini, residui di taglio.
    I lati da 10 cm delle testate dei tramezzi sono ammessi (minimo 9 cm)."""
    doc = ezdxf.readfile(str(dxf))
    out = []
    for e in doc.modelspace().query("LWPOLYLINE"):
        p = [tuple(q[:2]) for q in e.get_points()]
        if e.closed:
            p.append(p[0])
        out += [(a, b) for a, b in zip(p, p[1:]) if math.dist(a, b) < minimo]
    return out


def linee_scansione(immagine: str | Path, lunghezza: int = 20, soglia: int = 150) -> dict:
    """Linee orizzontali e verticali di una scansione raddrizzata (apertura morfologica): per ognuna la posizione
    media in pixel, l'inizio, la fine e lo spessore. Serve a leggere gli assi dei muri (lezione C004)."""
    import cv2
    img = cv2.imread(str(immagine), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(immagine)
    b = (img < soglia).astype(np.uint8)
    out = {}
    for nome, k in (("orizzontali", (lunghezza, 1)), ("verticali", (1, lunghezza))):
        o = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, k))
        n, lab, st, _ = cv2.connectedComponentsWithStats(o)
        righe = []
        for i in range(1, n):
            x, y, w, h, _a = (int(v) for v in st[i])
            ys, xs = np.nonzero(lab == i)
            if nome == "orizzontali":
                righe.append((round(float(ys.mean()), 1), x, x + w, h))
            else:
                righe.append((round(float(xs.mean()), 1), y, y + h, w))
        out[nome] = sorted(righe)
    return out
