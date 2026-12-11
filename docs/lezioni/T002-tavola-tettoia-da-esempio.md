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

## Revisione da ingegnere (richiesta dell'utente: "deve essere perfetta")
Errori trovati nella prima consegna, da controllare SEMPRE in una tettoia/copertura:
1. **Copertura piana**: gli esecutivi danno una sola quota d'imposta (+2,80), ma un pannello coibentato
   piano non scola. L'esempio aveva la pendenza (pilastri di altezza diversa). Scelta: +2,80 sul lato dello
   sbalzo (quota degli esecutivi, altezza minima invariata) e +2,90 sul lato opposto = 3,6%, verso lo
   sbalzo; gronda e pluviale. In sezione e prospetto: pannello inclinato, quote 2,80/2,90/2,95.
2. **Piastra di base incompatibile con il profilo**: la 250x250 con fori a 3 cm va bene col 120 dell'esempio
   (35 mm tra foro e faccia), non col 150 degli esecutivi (rondella contro la saldatura). Regola: tenere la
   distanza foro-faccia dell'esempio -> proposta piastra 300x300. **L'utente ha deciso: piastra 25x25 con fori
   a 3 cm, come nell'esempio e nello schizzo.** Le misure date dal cliente nello schizzo non si cambiano: al
   massimo si segnala il dubbio una volta, senza modificarle.
3. **Nord non noto**: nessun simbolo nel DWG -> niente "prospetto sud" / "SUD-NORD"; i lati si chiamano con
   i pilastri (lato P4-P6). Chiedere il Nord all'utente.
4. Quote altimetriche a 10-15 cm di distanza a 1:50 si sovrappongono: una sola quota con simbolo, l'altra
   come quota lineare.
5. Confrontare sempre le misure dello schizzo del cliente con gli esecutivi: qui 5,05/2,41/2,50 sono le
   luci tra le piastre da 25 cm (interassi meno 25 cm), quindi coerenti.
6. **Non aggiungere elementi che non ci sono** (qui gronda e pluviale): l'utente li ha tolti. Si disegna
   solo cio' che c'e' negli esecutivi, nell'esempio o nello schizzo; le aggiunte si propongono a parole.
7. **Altezze della tettoia**: l'utente ha dato 3,20 da un lato e 2,80 dall'altro (pendenza 14,5%), non le
   +2,90 che avevo scelto io. Prima di inventare una pendenza "minima", chiedere le altezze reali: chi ha
   fatto il sopralluogo/progetto le conosce. Nel generatore le scritte di quote e pendenza sono calcolate
   dai dati, cosi' cambiando un numero si aggiorna tutta la tavola.

## Architettonico o esecutivo? (richiesta dell'ingegnere)
La tavola va al cliente che deve MONTARE la struttura: non e' un architettonico ma un **esecutivo di
montaggio**. Chiedere sempre a chi va la tavola e cosa ci deve fare. Un esecutivo di carpenteria metallica
contiene:
1. **Pianta di tracciamento**: fili dei pilastri con bolle (A-B-C, 1-2), piastre, quote agli assi, luci nette
   tra le piastre e quote di riferimento da elementi esistenti (muro di confine, ripostiglio); quota di posa.
2. **Carpenteria** con le **marche** dei pezzi (P1-P6, T1-T4) e la quota d'estradosso di ogni trave.
3. **Nodi** numerati (N1 piastra di base, N2 trave/pilastro/pannello) con saldature e fissaggi.
4. **Distinta materiali**: marca, descrizione, profilo, numero, lunghezza di taglio, kg/m, peso; totale.
   Le lunghezze si calcolano dai dati (altezze - trave - piastra; trasversali inclinate tra le facce interne);
   peso RHS da tabelle EN 10219.
5. **Sequenza di montaggio** numerata e note (quote agli assi, ±0,00 = piano di posa, lunghezze da
   verificare in opera).
6. Cio' che non c'e' (ancoraggio dei tirafondi, protezione dell'acciaio) resta con i puntini e si chiede.
Prospetto e sezione restano, piu' piccoli; la planimetria diventa un inquadramento 1:200.

## PDF della tavola
`rilievo.esporta.pdf_tavola(dxf, pdf, riquadro, mm_per_unita=10, margine_mm=5)`: PDF vettoriale in SCALA
VERA (foglio in metri a 1:100 -> 1 unita' = 10 mm), solo cio' che sta nel riquadro del foglio (il resto del
DWG del cliente no), nero su bianco, spessori per layer (`SPESSORI_TAVOLA`), Liberation Sans al posto di
arial/shx. T002: foglio 104,1 x 58 cm -> PDF 105,3 x 59,2 cm, stampabile al 100% su rotolo da 61 cm.
Controllo: misurare nel PDF una linea nota (test `test_pdf_tavola_in_scala_vera_solo_il_riquadro`).

## Pianta copertura: si disegna il manto
L'utente: "dovevi disegnare la termocopertura nella pianta copertura". In pianta copertura va il MANTO
(come nell'esempio: greche a coppie di linee nel senso della pendenza, campitura interrotta da una linea
ondulata), non solo il contorno, le travi nascoste e le frecce. Prima di consegnare, confrontare vista per
vista con la tavola d'esempio: ogni cosa disegnata nell'esempio deve esserci anche nella nostra.
