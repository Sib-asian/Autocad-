# Rilievo → Tavole

Dal materiale di un sopralluogo (schizzo con misure a mano, pianta DWG/DXF, foto) alle tavole tecniche:
**pianta, prospetti, sezioni** in **DWG (AutoCAD 2018)**, **PDF in scala** e DXF, con cartiglio, tabella delle
superfici, legenda, note sulle ipotesi e un **report di verifica** automatico. Pensato per lavorare in una
sessione con Claude, che legge gli schizzi, fa le domande e guida lo strumento (vedi `CLAUDE.md`).

## Installazione

```bash
pip install -e .[test]
# DWG: ODA File Converter (gratuito) + display virtuale
sudo apt-get install -y ./ODAFileConverter_QT6_lnxX64_*.deb xvfb libopengl0 libegl1
```
Senza ODA lo strumento produce comunque DXF e PDF (il DXF si apre in AutoCAD).

## Uso

```bash
rilievo nuova P001                 # crea pratiche/P001 con il modello vuoto
rilievo costruisci pratiche/P001   # dal rilievo per locali (modello/rilievo.yaml) al modello completo
rilievo analizza-dwg pianta.dwg    # bozza del modello da un DWG esistente
rilievo genera pratiche/P001       # tavole DWG/PDF + verifica + registro ipotesi (profilo dal tipo di pratica:
                                   #   rilievo, sanatoria, cila, scia, permesso, progetto, perizia)
rilievo scheda -                   # scheda di sopralluogo da stampare
rilievo punti foto.jpg             # pagina per cliccare i punti su una foto
rilievo raddrizza foto.jpg p.json  # raddrizza la facciata e misura
rilievo banco 7                    # caso di prova inventato (schizzo, DWG, foto)
```

## Come e' fatto

`edificio.yaml` (modello unico, ogni dato con la sua fonte) → modello 3D a facce → proiezione ortogonale con
parti nascoste → pianta, prospetti, sezioni con ezdxf → impaginazione → DWG/PDF → controlli.
Dettagli: `docs/superpowers/specs/2026-11-24-rilievo-tavole-design.md`. Guida: `docs/guida/`.

Font Caveat (scrittura a mano del banco di prova): SIL Open Font License, `assets/fonts/OFL-Caveat.txt`.

## Pack AutoCAD in Python (prodotto a pagamento, separato)

Se ti servono solo le 11 automazioni rapide sui DXF — pulizia disegno,
superfici dei vani con CSV, tavola con cartiglio e viewport in scala
1:50, computo blocchi e lunghezze, standardizzazione layer, verifica
del disegno, scheda di sintesi, chiusura dei contorni quasi-chiusi,
controllo di consegna GO/NO-GO, verifica delle quote scritte rispetto alle misure reali e lavoro in lotto su una cartella —
c'è un piccolo pack a pagamento, pronto all'uso, con pianta di esempio
(5 vani, 70 m²), 13 sottocomandi e 50 test automatici: 19 €, pagamento unico.

https://francesco670.gumroad.com/l/pack-autocad-in-python-v2

Limiti onesti: lavora solo su file DXF (guida alla conversione inclusa),
non è un plugin dentro AutoCAD e la viewport non è stata provata in
AutoCAD vero. C'è anche una versione gratuita che fa solo la pulizia,
per provarlo prima di comprare.
