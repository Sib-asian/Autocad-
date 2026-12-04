# Q001-Q002: quotare una planimetria catastale direttamente sul PDF

Richiesta (04/12/2026): "quota queste planimetrie sul pdf stesso, scala 1:100, solo quote, non aggiungere nulla".

## Come si fa
1. Scala dalla barra vettoriale "10 metri" del PDF: nei PDF delle visure la pianta e' stampata a circa 1:300
   (10 m = 94,5 pt); 1 px della scansione = 2,54 cm.
2. Scansione raddrizzata (angolo dalla nitidezza delle proiezioni), linee lette con `rilievo linee`.
3. Facce interne: muri a doppia linea -> centro della linea interna; muri pieni (es. catastali su carta
   millimetrata) -> bordo della linea (centro +/- meta' spessore). Le linee della millimetrata (sottili) si scartano
   filtrando per spessore.
4. Le misure (u1, v1, u2, v2 in pixel raddrizzati) vanno in `pratiche/<codice>/modello/quote.py`; poi
   `rilievo quota-pdf <pdf> <quote.py> <uscita.pdf>`: quote vettoriali nere e sottili sul PDF originale, ruotate
   come la scansione, e una pagina A4 con la pianta esattamente alla scala chiesta (1:100).
5. Controllo a vista: nessun numero sopra scritte del catasto, muri o linee della griglia; se serve, la quota si
   sposta o il testo si sposta lungo la linea (5o valore = posizione 0..1).

## Regole
- Quote interne di ogni locale (larghezza e profondita'), balconi, totale esterno; niente altro sul disegno.
- Le misure valgono quanto il catastale (+/- 3-5 cm): va detto all'utente.
