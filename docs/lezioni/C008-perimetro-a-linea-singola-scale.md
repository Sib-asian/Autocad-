# C008: catastale con il perimetro a linea singola, scale e cortile (pianta 1:100)

Pratica C008 (21/12/2026). Catastale del 1987, scala 1:200: piano terra (corpo su strada h 4,20 + vani retro
con cucina e W.C.), cortile, piano semicantinato (ripostiglio h 1,80), terrazza con il torrino della scala e un
disegno a parte della scala. Richiesta: "stai attento alle porte, finestre, muri interni... scala 1:100,
professionale" e poi "nella planimetria mancano i muri esterni e li devi fare".

## Cosa c'era di nuovo
| Problema | Rimedio |
|---|---|
| Il perimetro sui confini (vicini a destra e a sinistra) e' disegnato a **linea singola**: e' la faccia interna, i muri mancano | Spessore aggiunto **verso l'esterno**, le facce interne restano quelle lette: 50 cm il corpo su strada (come la sua facciata e il muro retro), 40 cm i vani retro e il semicantinato (come i loro muri disegnati). Lati allineati con spessori diversi: scalino nel `contorno_esterno` con un lato di spessore 0 |
| Il muro di confine prosegue lungo la scala esterna, fuori dal contorno della casa | `muri_extra` (poligoni uniti alla massa: un contorno unico, niente linee doppie) |
| Scale (gradini, linea di taglio, freccia), confine del cortile | `linee` (polilinee libere) in `assi.yaml` |
| La scala dentro il corridoio dava "locale non chiuso" (falso allarme) | `locali_aperti` ora somma le facce dentro il locale e tiene conto dell'`origine` di ogni pianta |

## Metodo
- Gradini: posizioni con il profilo di nero della scansione (righe/colonne), non a occhio: a occhio sbagliavo di 10 px.
- Aperture verso il cortile dai vani: porta-finestra; dal corridoio: porta; sulla strada: finestra e ingresso.
  Il catastale non distingue porte e finestre (solo crocette): dirlo nella consegna e chiedere conferma.
- Terrazza = copertura del corpo su strada: bordo sulle facce esterne dei muri sotto; torrino della scala con
  i muri del perimetro che salgono (50 cm) e il muro verso la terrazza come nel catastale (20 cm). Parapetto non
  disegnato (non c'e' nel catastale).
- Controlli: DXF sovrapposto alla scansione (ogni faccia), `pezzetti` = 0, locali chiusi, anteprima intera.
