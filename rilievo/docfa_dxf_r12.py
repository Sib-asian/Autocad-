"""Scheda DOCFA dal modello ufficiale dell'Agenzia (DXF R12): copia i byte del modello e aggiunge nella sezione
ENTITIES linee e testi del disegno (layer 0) e i poligoni (POLYLINE chiuse sul layer DOCFA_POLIGONI, spento)."""
import ezdxf
from pathlib import Path

MODELLI = Path(__file__).parent / "dati" / "docfa_modelli"   # modelli ufficiali Agenzia (A4/A3, 1:100/200/500)


def scheda_r12(src, out, poligoni, modello="A4_200"):
    """Scheda DOCFA importabile ("Archivio DXF non conforme" evitato): disegno di `src` (DXF in metri, riquadro in
    0,0) nel modello ufficiale R12; `poligoni` = liste di vertici (m), chiuse sul layer DOCFA_POLIGONI spento."""
    tmpl = MODELLI / f"{modello}.dxf"
    return _scrivi(tmpl, src, out, poligoni)


def _scrivi(tmpl, src, out, poligoni):
    L = open(tmpl, newline='').read().split('\r\n')
    seed_i = L.index('$HANDSEED') + 2
    h = int(L[seed_i].strip(), 16)
    hh = [h]
    def H():
        hh[0] += 1; return format(hh[0], 'X')
    def g(c, v): return [f'{c:>3}', v if isinstance(v, str) else (f'{v:>6}' if isinstance(v, int) else repr(float(v)))]
    ent = []
    m = ezdxf.readfile(src).modelspace()
    nl = nt = 0
    for e in m:
        t = e.dxftype()
        if t == 'LINE':
            s, f = e.dxf.start, e.dxf.end
            ent += g(0,'LINE')+g(5,H())+g(8,'0')+g(10,s.x)+g(20,s.y)+g(30,0.0)+g(11,f.x)+g(21,f.y)+g(31,0.0); nl += 1
        elif t == 'TEXT':
            p = e.dxf.insert
            ent += g(0,'TEXT')+g(5,H())+g(8,'0')+g(10,p.x)+g(20,p.y)+g(30,0.0)+g(40,e.dxf.height)+g(1,e.dxf.text)
            if e.dxf.get('rotation',0): ent += g(50,e.dxf.rotation)
            ent += g(7,'STANDARD'); nt += 1
    for P in poligoni:
        ent += g(0,'POLYLINE')+g(5,H())+g(8,'DOCFA_POLIGONI')+g(66,1)+g(10,0.0)+g(20,0.0)+g(30,0.0)+g(70,1)
        for x, y in P: ent += g(0,'VERTEX')+g(5,H())+g(8,'DOCFA_POLIGONI')+g(10,x)+g(20,y)+g(30,0.0)
        ent += g(0,'SEQEND')+g(5,H())+g(8,'DOCFA_POLIGONI')
    # layer DOCFA_POLIGONI spento (colore negativo)
    i = L.index('LAYER'); j = i + 2; assert L[j-1].strip() == '70'
    L[j] = f'{int(L[j])+1:>6}'
    k = L.index('ENDTAB', j)
    L[k-1:k-1] = g(0,'LAYER')+g(2,'DOCFA_POLIGONI')+g(70,0)+g(62,-1)+g(6,'CONTINUOUS')
    L[seed_i] = format(hh[0] + 1, 'X')
    e_end = len(L) - 1 - L[::-1].index('ENDSEC')
    L[e_end-1:e_end-1] = ent
    open(out, 'w', newline='').write('\r\n'.join(L))
    d = ezdxf.readfile(out)
    from collections import Counter
    return d.dxfversion, nl, nt  # noqa
    print(d.dxfversion, nl, 'linee', nt, 'testi', Counter((x.dxftype(), x.dxf.layer) for x in d.modelspace()), d.layers.get('DOCFA_POLIGONI').is_off())
