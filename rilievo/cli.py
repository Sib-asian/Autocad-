"""Riga di comando: `rilievo <comando> ...` (vedi `rilievo --help`)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MODELLO_VUOTO = """# Modello dell'edificio. Unita': metri. Un numero da solo = misura presa sul posto.
# Per un dato non misurato: {valore: 2.10, fonte: ipotesi, nota: "da foto"}
pratica:
  codice: {codice}
  tipo: rilievo        # rilievo | sanatoria | cila | scia | permesso | perizia | progetto
  titolo: ""
  committente: ""
  comune: ""
nord_gradi: 90         # direzione del Nord in pianta (90 = verso l'alto)
nord_ipotizzato: true
muri: []
aperture: []
locali: []
falde: []
sezioni: []
"""


def cmd_nuova(a) -> int:
    base = Path("pratiche") / a.codice
    for sub in ("input/schizzi", "input/dwg", "input/foto", "modello", "output"):
        (base / sub).mkdir(parents=True, exist_ok=True)
    m = base / "modello" / "edificio.yaml"
    if not m.exists():
        m.write_text(MODELLO_VUOTO.replace("{codice}", a.codice), encoding="utf-8")
    d = base / "modello" / "domande.md"
    if not d.exists():
        d.write_text(f"# Domande aperte - pratica {a.codice}\n\n", encoding="utf-8")
    print(f"Creata la pratica in {base}")
    return 0


def _carica(pratica: Path):
    from .modello import carica
    return carica(pratica / "modello" / "edificio.yaml")


def cmd_costruisci(a) -> int:
    """Dal rilievo descritto per locali (modello/rilievo.yaml) al modello completo (modello/edificio.yaml)."""
    import yaml

    from .costruttore import costruisci
    from .modello import salva
    base = Path(a.pratica)
    src = base / "modello" / "rilievo.yaml"
    if not src.exists():
        print(f"Manca {src}: vedi l'esempio esempi/rilievo_caso_2031.yaml")
        return 2
    try:
        ed = costruisci(yaml.safe_load(src.read_text(encoding="utf-8")))
    except (ValueError, KeyError) as e:
        print("Il rilievo ha un problema:", e)
        return 2
    err = ed.valida()
    salva(ed, base / "modello" / "edificio.yaml")
    print(f"Modello scritto: {len(ed.muri)} muri, {len(ed.aperture)} aperture, {len(ed.locali)} locali, "
          f"{len(ed.falde)} falde, {len(ed.sezioni)} sezioni")
    for e in err:
        print("Da controllare:", e)
    return 0 if not err else 1


def cmd_genera(a) -> int:
    from .esporta import esporta
    from .genera.tavola import componi_tavole
    from .verifica import verifica
    base = Path(a.pratica)
    ed = _carica(base)
    err = ed.valida()
    if err:
        print("Il modello ha errori da correggere prima di disegnare:")
        for e in err:
            print(" -", e)
        return 2
    altri = {}
    for nome in ("legittimo", "progetto"):
        f = base / "modello" / f"{nome}.yaml"
        if f.exists():
            from .modello import carica
            altri[nome] = carica(f)
            print(f"Letto lo stato {nome}: {f}")
    studio = _studio()
    try:
        tavole = {x.strip().lower() for x in a.tavole.split(",")} if a.tavole else None
        t = componi_tavole(ed, profilo=a.profilo, scala=a.scala, studio=studio, tavole=tavole, **altri)
    except ValueError as e:
        print("Impossibile comporre le tavole:", e)
        return 2
    out = esporta(t, base / "output", base.resolve().name, dwg=not a.no_dwg, pdf=a.pdf, versione=a.versione_dwg)
    if a.ape:  # pianta semplificata per i programmi dell'APE (Blumatica, Termolog, TerMus...)
        from .esporta import pianta_per_ape
        out.update({f"ape_{k}": v for k, v in pianta_per_ape(ed, base / "output", base.resolve().name).items()})
    if ed.foto:
        from .genera.perizia import documentazione_fotografica_pdf
        out["foto"] = documentazione_fotografica_pdf(ed, base / "output" / "documentazione_fotografica.pdf",
                                                     base=base)
    rep = verifica(ed, t, dwg=out.get("dwg"))
    (base / "output" / "verifica.md").write_text(rep.markdown(), encoding="utf-8")
    (base / "output" / "registro_ipotesi.md").write_text(registro(ed), encoding="utf-8")
    for k, v in out.items():
        print(f"{k}: {v}")
    print(f"Verifica: {'superata' if rep.ok else 'CON ERRORI'} (vedi output/verifica.md)")
    return 0 if rep.ok else 1


def _studio() -> dict:
    """Dati del tecnico per il cartiglio (config/studio.yaml), se presenti."""
    import yaml
    for p in (Path("config/studio.yaml"), Path.home() / ".config" / "rilievo" / "studio.yaml"):
        if p.exists():
            return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {}


def registro(ed) -> str:
    righe = [f"# Registro dei dati da verificare - {ed.pratica.codice}", ""]
    if ed.nord_ipotizzato:
        righe.append("- Orientamento del Nord: ipotizzato")
    for ogg, campo, val in ed.ipotesi():
        righe.append(f"- {ogg} - {campo}: {val.valore:.2f} m (ipotesi{': ' + val.nota if val.nota else ''})")
    fonti = {}
    from .modello import V

    def conta(o):
        for _, x in o:
            if isinstance(x, V):
                fonti[x.fonte] = fonti.get(x.fonte, 0) + 1
            elif isinstance(x, list):
                for y in x:
                    if isinstance(y, V):
                        fonti[y.fonte] = fonti.get(y.fonte, 0) + 1
    for g in (ed.muri, ed.aperture, ed.locali, ed.falde):
        for o in g:
            conta(o)
    righe += ["", "## Provenienza dei dati", ""] + [f"- {k}: {n}" for k, n in sorted(fonti.items())]
    return "\n".join(righe) + "\n"


def cmd_verifica(a) -> int:
    from .genera.tavola import componi_tavole
    from .verifica import verifica
    ed = _carica(Path(a.pratica))
    rep = verifica(ed, componi_tavole(ed))
    print(rep.markdown())
    return 0 if rep.ok else 1


def cmd_scheda(a) -> int:
    from .genera.scheda import scheda_sopralluogo
    if a.pratica == "-":
        p = scheda_sopralluogo(Path("scheda_sopralluogo.pdf"))
    else:
        base = Path(a.pratica)
        p = scheda_sopralluogo(base / "output" / "scheda_sopralluogo.pdf", _carica(base))
    print(p)
    return 0


def cmd_zoom(a) -> int:
    import cv2
    img = cv2.imread(a.immagine)
    if img is None:
        print("Immagine non leggibile")
        return 2
    x, y, w, h = a.x, a.y, a.w, a.h
    crop = img[y:y + h, x:x + w]
    crop = cv2.resize(crop, None, fx=a.fattore, fy=a.fattore, interpolation=cv2.INTER_CUBIC)
    out = a.out or str(Path(a.immagine).with_name(f"{Path(a.immagine).stem}_zoom_{x}_{y}.png"))
    cv2.imwrite(out, crop)
    print(out)
    return 0


def cmd_griglia(a) -> int:
    """Sovrappone una griglia numerata (in pixel) per scegliere le zone da ingrandire."""
    import cv2
    img = cv2.imread(a.immagine)
    H, W = img.shape[:2]
    for x in range(0, W, a.passo):
        cv2.line(img, (x, 0), (x, H), (0, 0, 255), 1)
        cv2.putText(img, str(x), (x + 3, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    for y in range(0, H, a.passo):
        cv2.line(img, (0, y), (W, y), (0, 0, 255), 1)
        cv2.putText(img, str(y), (3, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    out = a.out or str(Path(a.immagine).with_name(Path(a.immagine).stem + "_griglia.png"))
    cv2.imwrite(out, img)
    print(out)
    return 0


def cmd_analizza_dwg(a) -> int:
    from .ingresso.dwg import analizza_pianta, bozza_modello, leggi_dwg
    from .modello import salva
    doc = leggi_dwg(a.file)
    an = analizza_pianta(doc)
    ed = bozza_modello(an)
    out = Path(a.out or Path(a.file).with_suffix(".bozza.yaml"))
    salva(ed, out)
    print(f"Unita' del disegno: x{an.fattore} -> metri")
    print(f"Muri: {len(ed.muri)}, aperture: {len(ed.aperture)}, locali: {len(ed.locali)}")
    for av in an.avvisi:
        print("Avviso:", av)
    for e in ed.valida():
        print("Da controllare:", e)
    print(f"Bozza del modello: {out}")
    return 0


def cmd_punti(a) -> int:
    from .foto.raddrizza import pagina_punti
    out = pagina_punti(a.foto, a.out or Path(a.foto).with_suffix(".punti.html"))
    print(out)
    return 0


def cmd_raddrizza(a) -> int:
    import cv2
    from .foto.raddrizza import leggi_exif, raddrizza, stima_K, stima_k1
    img = cv2.imread(a.foto)
    ex = leggi_exif(a.foto)
    K = stima_K(img.shape[1], img.shape[0], focale_35mm=ex.get("focale_35mm"))
    k1, metodo = (a.k1, "fornito") if a.k1 is not None else stima_k1(img, K)
    dati = json.loads(Path(a.punti).read_text())
    out, H, ppm = raddrizza(img, dati["punti_px"][:4], dati["punti_m"], K=K, k1=k1, px_per_m=a.px_per_m)
    dest = a.out or str(Path(a.foto).with_name(Path(a.foto).stem + "_raddrizzata.jpg"))
    cv2.imwrite(dest, out)
    print(f"Distorsione k1 = {k1:.3f} ({metodo}); EXIF: {ex or 'assenti'}")
    print(f"Immagine raddrizzata ({ppm} px/m): {dest}")
    from .foto.raddrizza import misura_con_incertezza
    extra = dati["punti_px"][4:]
    if extra:
        for i, r in enumerate(misura_con_incertezza(dati["punti_px"][:4], dati["punti_m"], extra, K, k1), start=5):
            print(f"punto {i}: X = {r['X']:.3f} m, Z = {r['Z']:.3f} m  (incertezza +/- {r['incertezza_m'] * 100:.0f} cm)")
        print("Le misure da foto entrano nel modello con fonte: foto e la loro incertezza nella nota.")
    return 0


def cmd_banco(a) -> int:
    """Genera un caso inventato: verita' (nascosta), schizzo, DWG del 'collega', foto delle facciate."""
    from .banco.caso import genera_caso
    from .banco.foto_sintetiche import foto_facciata
    from .banco.schizzo import schizzo
    from .dxf.stile import nuovo_documento
    from .esporta import dxf_a_dwg, oda_disponibile
    from .genera.pianta import disegna_pianta
    from .genera.prospetti import lati_prospetto
    from .modello import salva
    ed = genera_caso(a.seed)
    base = Path(a.out) / f"caso_{a.seed}"
    (base / "_verita").mkdir(parents=True, exist_ok=True)
    salva(ed, base / "_verita" / "verita.yaml")
    schizzo(ed, base / "schizzo.jpg", seed=a.seed)
    doc = nuovo_documento(50)
    disegna_pianta(ed, doc.modelspace(), 50, quote=False, titolo=None)
    for e in list(doc.modelspace()):
        if e.dxf.layer in ("TESTI",) and e.dxftype() == "TEXT" and not e.dxf.text.isupper():
            doc.modelspace().delete_entity(e)
    doc.saveas(base / "pianta_collega.dxf")
    if oda_disponibile():
        dxf_a_dwg(base / "pianta_collega.dxf", base / "pianta_collega.dwg")
        (base / "pianta_collega.dxf").unlink()
    for i, v in enumerate(lati_prospetto(ed)):
        foto_facciata(ed, v, base / f"foto_{i + 1}_{v.nome.split()[-1].lower()}.jpg", k1=-0.14, seed=a.seed + i,
                      yaw=(-1) ** i * 10)
    print(base)
    return 0


def cmd_assi(a) -> int:
    """Pianta per APE dagli assi dei muri (modello/assi.yaml): catastali con muri inclinati (lezione C003)."""
    from .assi import carica, locali, pezzetti, pianta_ape_da_assi, piante  # noqa: F401
    base = Path(a.pratica)
    d = carica(base / "modello" / "assi.yaml")
    out = pianta_ape_da_assi(d, base / "output", base.resolve().name, versione=a.versione_dwg)
    for p in piante(d):
        sup = sorted((round(x.area, 2) for x in locali(p)), reverse=True)
        from .assi import geometria
        lorda = geometria(p)["fuori"].area
        print(f"{p.get('nome', 'Pianta')} - locali (m2 calpestabili): {sup}  totale {sum(sup):.2f}  lorda {lorda:.2f}")
    for k in ("dxf", "dwg"):
        if k in out:
            print(f"{k}: {out[k]}")
    if getattr(a, "separati", False) and len(piante(d)) > 1:
        from .assi import piante_separate
        for i, o in enumerate(piante_separate(d, base / "output", base.resolve().name, versione=a.versione_dwg)):
            print(f"piano {i + 1} da solo (origine 0,0): {o.get('dwg', o['dxf'])}")
    corti = pezzetti(out["dxf"])
    for a_, b_ in corti:
        print(f"ATTENZIONE pezzetto di muro sotto i 9 cm: {a_} -> {b_}")
    aperti = []
    if d.get("aperture_chiuse"):
        from .assi import locali_aperti
        aperti = locali_aperti(d, out["dxf"])
        for nome, area in aperti:
            print(f"ATTENZIONE locale non chiuso nel disegno: {nome}, {area} m2")
        if not aperti:
            print("Tutti i locali sono contorni chiusi (porte e finestre chiudono i vani).")
    return 1 if corti or aperti else 0


def cmd_quota_pdf(a) -> int:
    from .quote_pdf import quota_planimetria
    print(quota_planimetria(a.pdf, a.quote, a.out, scala=a.scala or None))
    return 0


def cmd_controlla_doc(a) -> int:
    from .documenti import controlla
    tot = 0
    for f in a.file:
        p = controlla(f, [v.strip() for v in (a.vietate or "").split(",") if v.strip()], a.campi, a.esempio)
        print(f"{f}: {'OK' if not p else 'DA CORREGGERE'}")
        for x in p:
            print("  -", x)
        tot += len(p)
    return 1 if tot else 0


def cmd_docfa_accosta(a) -> int:
    """Due schede DOCFA (DXF) di unita' confinanti accostate: muri di una dentro i locali dell'altra (D002)."""
    from .docfa_schede import muri_dentro_locali
    err = muri_dentro_locali(a.scheda_a, a.scheda_b, a.dx, a.dy)
    for chi, area, bb in err:
        print(f"ERRORE {chi}: {area} m2 in {bb}")
    print("Le schede si incastrano." if not err else "Le schede NON si incastrano: l'Ufficio le respinge.")
    return 1 if err else 0


def cmd_docfa_controlla(a) -> int:
    from .docfa_pdf import controlla
    esito = controlla(a.pdf)
    for r in esito:
        print(r)
    errori = sum(r.startswith("ERRORE") for r in esito)
    print(f"{errori} errori")
    return 1 if errori else 0


def cmd_fonti(a) -> int:
    from .fonti import controlla_file
    p = controlla_file(a.registro)
    print("OK: ogni dato ha la sua fonte" if not p else "DA CHIARIRE PRIMA DI CONSEGNARE:")
    for x in p:
        print("  -", x)
    return 1 if p else 0


def cmd_termus(a) -> int:
    from .termus import controlla_lambda, schede_vano, strati, totali
    v = schede_vano(a.pdf)
    t = totali(v)
    print(f"{len(v)} schede vano - superficie netta {t['superficie']} m², volume netto {t['volume']} m³")
    print("Superfici per scheda (le pareti interne sono contate da entrambi i lati):")
    for k, x in t["area"].items():
        print(f"  {k:5s} {x:9.2f} m²")
    print("Finestre e porte (scheda, superficie): numero")
    for (k, ar), n in t["pezzi"].items():
        print(f"  {k:5s} {ar:6.2f} m²: {n}")
    avvisi = controlla_lambda(strati(a.pdf))
    print("Controllo dei lambda:", "OK" if not avvisi else "DA VERIFICARE")
    for x in avvisi:
        print("  -", x)
    return 0


def cmd_linee(a) -> int:
    from .assi import linee_scansione
    for nome, righe in linee_scansione(a.immagine, a.lunghezza).items():
        print(nome.upper(), "(posizione, da, a, spessore) in pixel")
        for r in righe:
            print(" ", r)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rilievo", description="Dal rilievo alle tavole tecniche")
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("nuova", help="crea la cartella di una nuova pratica")
    s.add_argument("codice")
    s.set_defaults(f=cmd_nuova)
    s = sp.add_parser("costruisci", help="dal rilievo per locali (modello/rilievo.yaml) al modello completo")
    s.add_argument("pratica")
    s.set_defaults(f=cmd_costruisci)
    s = sp.add_parser("genera", help="disegna le tavole (DWG, PDF) e le verifica")
    s.add_argument("pratica")
    s.add_argument("--profilo", help="rilievo, sanatoria, cila, scia, permesso, progetto, perizia "
                                     "(se manca: il tipo scritto nel modello)")
    s.add_argument("--scala", type=int)
    s.add_argument("--no-dwg", action="store_true")
    s.add_argument("--tavole", help="solo queste, separate da virgola: pianta, prospetti, sezioni, comparativa, "
                                    "documentazione, quadro (se manca: tutte quelle del tipo di pratica)")
    s.add_argument("--pdf", action="store_true", help="produce anche il PDF (di norma solo DWG)")
    s.add_argument("--ape", action="store_true",
                   help="produce anche la pianta per i programmi APE: solo muri e porte, metri, AutoCAD 2000")
    s.add_argument("--versione-dwg", default="ACAD2018",
                   help="formato del DWG: ACAD2000, ACAD2004, ACAD2007, ACAD2010, ACAD2013, ACAD2018")
    s.set_defaults(f=cmd_genera)
    s = sp.add_parser("assi", help="pianta per APE dagli assi dei muri (modello/assi.yaml), in metri, AutoCAD 2000")
    s.add_argument("pratica")
    s.add_argument("--versione-dwg", default="ACAD2000")
    s.add_argument("--separati", action="store_true",
                   help="anche un DWG per piano, tutti con origine 0,0 (da importare uno per livello)")
    s.set_defaults(f=cmd_assi)
    s = sp.add_parser("quota-pdf", help="disegna le quote sul PDF di una planimetria catastale (+ pagina in scala)")
    s.add_argument("pdf")
    s.add_argument("quote", help="file .py con CROP, WH, ANGOLO, Q, TOTALI, CLIP (es. pratiche/Q001/modello/quote.py)")
    s.add_argument("out")
    s.add_argument("--scala", type=int, default=100, help="scala della pagina aggiunta (0 = nessuna)")
    s.set_defaults(f=cmd_quota_pdf)
    s = sp.add_parser("controlla-doc", help="controlla documenti Word da consegnare: campi vuoti, residui dell'esempio")
    s.add_argument("file", nargs="+")
    s.add_argument("--vietate", help="parole dell'esempio che non devono restare, separate da virgola")
    s.add_argument("--campi", type=int, default=0, help="campi vuoti ammessi (firma, data del cancelliere...)")
    s.add_argument("--esempio", help="documento d'esempio da cui e' nato (per i doppi spazi nuovi)")
    s.set_defaults(f=cmd_controlla_doc)
    s = sp.add_parser("docfa-accosta", help="due schede DOCFA (DXF) confinanti: si incastrano sul muro comune?")
    s.add_argument("scheda_a")
    s.add_argument("scheda_b")
    s.add_argument("--dx", type=float, required=True, help="spostamento della scheda B (m) per accostarla alla A")
    s.add_argument("--dy", type=float, default=0.0)
    s.set_defaults(f=cmd_docfa_accosta)
    s = sp.add_parser("docfa-controlla", help="PDF DOCFA: poligoni chiusi, aree, posizione sul disegno, campo pertinenze (W1022)")
    s.add_argument("pdf")
    s.set_defaults(f=cmd_docfa_controlla)
    s = sp.add_parser("fonti", help="controlla che ogni dato della tavola venga da un file o dall'utente")
    s.add_argument("registro", help="registro dei dati (YAML), es. pratiche/T002/modello/fonti.yaml")
    s.set_defaults(f=cmd_fonti)
    s = sp.add_parser("termus", help="quantita' dalle schede vano TerMus (L.10) e controllo dei lambda")
    s.add_argument("pdf")
    s.set_defaults(f=cmd_termus)
    s = sp.add_parser("linee", help="linee orizzontali e verticali di una scansione raddrizzata (per gli assi)")
    s.add_argument("immagine")
    s.add_argument("--lunghezza", type=int, default=20, help="lunghezza minima in pixel")
    s.set_defaults(f=cmd_linee)
    s = sp.add_parser("verifica", help="controlli automatici sul modello e sulle tavole")
    s.add_argument("pratica")
    s.set_defaults(f=cmd_verifica)
    s = sp.add_parser("scheda", help="scheda di sopralluogo (PDF); '-' per quella generica")
    s.add_argument("pratica")
    s.set_defaults(f=cmd_scheda)
    s = sp.add_parser("zoom", help="ritaglia e ingrandisce una zona di un'immagine (per leggere le cifre)")
    s.add_argument("immagine")
    for k in ("x", "y", "w", "h"):
        s.add_argument(k, type=int)
    s.add_argument("--fattore", type=float, default=3)
    s.add_argument("--out")
    s.set_defaults(f=cmd_zoom)
    s = sp.add_parser("griglia", help="sovrappone una griglia in pixel a un'immagine")
    s.add_argument("immagine")
    s.add_argument("--passo", type=int, default=200)
    s.add_argument("--out")
    s.set_defaults(f=cmd_griglia)
    s = sp.add_parser("analizza-dwg", help="ricava una bozza del modello da una pianta DWG/DXF")
    s.add_argument("file")
    s.add_argument("--out")
    s.set_defaults(f=cmd_analizza_dwg)
    s = sp.add_parser("punti", help="pagina HTML per segnare i punti su una foto")
    s.add_argument("foto")
    s.add_argument("--out")
    s.set_defaults(f=cmd_punti)
    s = sp.add_parser("raddrizza", help="raddrizza una foto di facciata e misura i punti")
    s.add_argument("foto")
    s.add_argument("punti", help="JSON con punti_px (4 + altri) e punti_m (4 coordinate reali X,Z)")
    s.add_argument("--k1", type=float)
    s.add_argument("--px-per-m", type=int, default=100)
    s.add_argument("--out")
    s.set_defaults(f=cmd_raddrizza)
    s = sp.add_parser("banco", help="genera un caso di prova inventato")
    s.add_argument("seed", type=int)
    s.add_argument("--out", default="banco_out")
    s.set_defaults(f=cmd_banco)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
