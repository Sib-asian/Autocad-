# C006: appartamento al piano primo + garage al piano S1, un solo DWG per APE

Pratica C006 (09/12/2026). Due planimetrie catastali a 1:200 dello stesso fabbricato; richiesta: pianta per APE
"al solito" (metri, un layer bianco, niente quote), **massima precisione**, un unico DWG con entrambe.

## Cosa e' cambiato nel programma
| Problema | Rimedio permanente |
|---|---|
| Il catastale disegna muri di spessore diverso sullo stesso perimetro (30 cm fuori, 10-20 cm verso il vano scala e la lavanderia, 15 cm sul vano verso il pianerottolo): con lo spessore unico la faccia esterna faceva scalini inesistenti | `assi.yaml` accetta `contorno_esterno` (facce esterne) + `spessori_contorno` (uno per lato). Due lati allineati con spessori diversi fanno lo scalino solo all'interno (test `test_contorno_esterno_con_spessore_per_lato`) |
| Tramezzi e pilastri di spessore diverso da 10 cm | Tramezzo `[a, b, spessore]`: muro tra cucina e ripostiglio da 15 cm, pilastri come tratti corti e spessi |
| Piu' unita' nello stesso DWG | `piante:` con `nome` e `origine` (metri): ogni pianta ha il suo spigolo in basso a sinistra nell'origine (test `test_c006_due_piante_in_un_dwg`) |

## Metodo (precisione)
1. Scansione dall'immagine del PDF (2338 x 1648, 1 px = 2,54 cm a 1:200, scala dalla barra "10 metri").
2. Raddrizzamento: angolo dalla nitidezza delle proiezioni, cercato in un intervallo ampio (il garage disegnato
   a mano era storto di 1,9 gradi, fuori dall'intervallo +/-1,5 usato prima: se l'angolo trovato e' al bordo
   dell'intervallo, allargarlo).
3. `rilievo linee` + zoom con griglia su ogni zona; i pilastri sono i piccoli riquadri che sporgono nei vani.
4. Sovrapposizione del DXF alla scansione (contorni rossi) per controllare ogni faccia: scarti entro 1 px.
5. Pezzetti sotto 9 cm: due da 1 cm (faccia del muro esterno e faccia del tramezzo a 0,5 px di distanza):
   le facce che si continuano devono avere lo stesso valore, non due letture vicine.

## Scelte di interpretazione
- Vano scala condominiale (sub 57 = condominio grande) e pianerottolo non disegnati; la porta d'ingresso e'
  quella sul pianerottolo, con anta e arco.
- Riga sottile singola dentro il W.C. senza porta: non e' un muro (chiedere se e' un antibagno).
- Garage: faccia interna dal catastale, muri da 30 cm; crocetta sul lato est = accesso (vano 2,20 m senza anta).
