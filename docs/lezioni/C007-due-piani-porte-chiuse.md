# C007: casa su due piani (piano terra + piano primo) per APE, porte e finestre chiuse

Pratica C007 (10/12/2026). Catastale del 1986, due piani nella stessa scheda. Richiesta: "massima attenzione,
completa di porte e finestre **senza lasciare aperture**, scala 1:100".

## Richiesta nuova e rimedio permanente
| Richiesta | Rimedio |
|---|---|
| Nessun vano aperto: in Blumatica ogni locale deve essere un contorno chiuso; prima le porte interne erano vani liberi | `aperture_chiuse: true` in `assi.yaml`: ogni porta ha le due linee sulle facce del muro, l'anta a 90 gradi e l'arco (cerniera dalla parte del muro piu' vicino, `verso` = punto del locale in cui apre). Le finestre avevano gia' le linee chiuse |
| Controllo automatico | `rilievo assi` verifica che ogni locale sia un contorno chiuso nel DXF (`locali_aperti`, test `test_porte_chiuse_ogni_locale_e_un_contorno_chiuso`) |

D'ora in poi le piante per APE si fanno sempre con `aperture_chiuse: true`.

## Metodo
- Due piani nello stesso DWG con `piante:` (come C006); **stesso ingombro esterno** ai due piani (media delle
  due letture: scarto 4 cm) perche' in Blumatica i piani si sovrappongono; spessori come disegnati.
- Linee sottili: crocetta lunga che esce dal muro = porta o porta-finestra; solo tacche = finestra.
- Linea singola sottile dove gli altri muri sono doppi (fianco della scala al piano primo) = non e' un muro.
- Scala interna e portico (corte con pilastri, coperta dalla tettoia tratteggiata al piano primo) non disegnati.
