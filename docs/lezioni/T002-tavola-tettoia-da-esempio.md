# T002 - Tavola unica di una tettoia in acciaio, sul modello di una tavola d'esempio

## Richiesta
Completare un DWG con il solo rilievo del lotto e lo schizzo della tettoia, facendo una tavola "come
l'esempio" (tavola di presentazione di un'altra tettoia in acciaio dello stesso studio), usando gli esecutivi
strutturali (pilastri, travi, quote d'imposta).

## Cosa si consegna (stesso schema dell'esempio)
Planimetria 1:100 con ingombro e superficie; pianta struttura 1:50 (pilastri numerati, travi, sbalzo);
pianta copertura 1:50 (orditura dei pannelli); prospetto 1:50; sezione A-A 1:50; particolare piastra di
base 1:5 (pianta + sezione, fori, tirafondi, saldatura); particolare termocopertura 1:10; note; cartiglio
copiato dall'esempio con oggetto e titolo aggiornati.

## Errori e richiami dell'utente
1. **"Hai capito che anche questa e' una tettoia in acciaio?"**: l'esempio non e' solo un modello grafico,
   e' anche la fonte delle specifiche dello studio. Acciaio, piastre, tirafondi, saldatura e copertura
   dell'esempio diventano dati di progetto (in nero), non ipotesi in rosso. In rosso/puntini resta solo
   cio' che non e' in nessun file (Comune, Ditta, catasto).
2. Le sezioni dei profili si prendono dagli esecutivi (qui RHS 150x150x4), non dall'esempio (120x120x4).

## Tecnica (vale per ogni tavola composta in spazio modello)
- Convenzione dell'esempio: 1 unita' = 1 cm di carta a 1:100; le viste 1:50 si disegnano x2, 1:10 x10,
  1:5 x20, con stili di quota a `dimlfac` corretto (la quota scrive la misura vera).
- Il cartiglio si importa dall'esempio con `Importer` selezionando per riquadro (largo quanto basta:
  un riquadro stretto lo taglia) e si trasla; poi si sostituiscono i testi.
- MTEXT dell'oggetto: allineamento in alto a sinistra sotto la scritta "Oggetto:", mai sulla stessa riga.
- Niente `\P` dentro MTEXT costruiti a mano se poi si rende con ezdxf: usare righe TEXT separate.
- Profilo cavo (RHS) in sezione: contorno esterno + interno + 4 strisce SOLID, non un hatch a due bordi
  (alcuni visualizzatori lo riempiono tutto).
- Quote troppo piccole per la scala (es. 5 cm di pannello a 1:50) non si mettono in prospetto: vanno nel
  particolare.
- Gli oggetti originali del DWG del cliente non si toccano: controllo finale per handle (0 mancanti,
  0 cambiati) e la tavola si mette accanto, in un riquadro proprio.
- Controllo visivo a ingrandimento di ogni vista prima della consegna (sovrapposizioni testo/quote).

## Esito
Consegnata la tavola unica (DWG AutoCAD 2000), originali intatti (66 entita' su 66).
