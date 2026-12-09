# M001 - Computo metrico delle opere di completamento (edificio al rustico)

**Richiesta**: "devo dire ai muratori cosa usare come materiali: infissi, intonaco, cappotto, materiali per il
tetto"; DWG di progetto ("guarda la tavola 7 e quello che sta sotto"), relazione L.10 con schede TerMus, foto.

## Come si e' fatto

| Passo | Fonte | Strumento |
|---|---|---|
| Interpiani, solai, pendenza falde | Tav. 7, sezione A-A 1:50 | render dell'area con ezdxf |
| Infissi, balconi, ringhiere, sporti | Tav. 2 (sotto la Tav. 7): prospetti e piante 1:100 | render con griglia di 1 m |
| Colori e materiali di facciata, manto | Tabella dei colori della Tav. 2 | testo del DXF |
| Superfici interne, tramezzi, porte | 27 schede vano della L.10 | `rilievo termus` |
| Materiali da prescrivere | schede MR1-MR3, SL1-SL2, FN1-FN7, PR1-PR2 | `rilievo termus` |
| Excel con formule, riepilogo, abaco, note | - | `rilievo/computo.py` + ricalcolo LibreOffice |

## Cose trovate che il tecnico deve sapere

| Problema | Dove | Perche' conta |
|---|---|---|
| Finestre con misure diverse tra prospetti e L.10 (5 casi), 2 finestre dei W.C. mancanti nella L.10 | abaco infissi | si ordinano infissi sbagliati; la L.10/APE va allineata a fine lavori |
| Cappotto "polistirene" con lambda 0,022 | scheda MR1 | con EPS da 3 cm la parete non rispetta la relazione: serve PIR/fenolico o EPS grafitato da 5 cm |
| Argilla espansa con lambda 0,030 | schede SL1/SL2 | l'argilla espansa comune isola molto meno: verificare il prodotto |

## Regole nuove

- Unita' del DWG: in questo progetto 1 unita' = 1 cm di carta (1:100 -> 1 m reale; 1:50 -> 0,5 m). Si verifica
  con una quota nota (25,00 della pianta) prima di misurare.
- I DXF con retini esplosi (170.000 linee di tegole) si renderizzano escludendo quel layer: minuti -> secondi.
- Nei prospetti la sinistra del prospetto nord e' l'EST (si guarda verso sud). Controllare con le piante.
- Ogni quantita' ha la riga di misura leggibile (da dove viene il numero) e la formula in Excel.
- Le scelte non scritte nel progetto (numero pluviali, materiale davanzali, rivestimenti) sono "proposta" in giallo.
- Il computo dice cosa e' escluso (impianti, finiture di deposito e cantinato...).
- `rilievo termus` controlla i lambda: un avviso va sempre riportato al tecnico, non corretto in silenzio.

## Controllo automatico aggiunto

`rilievo/termus.py: controlla_lambda` (test in `tests/test_computo.py` con un PDF sintetico, senza dati del
cliente) e `scrivi_computo` che rifiuta codici ripetuti e voci senza misure.

## Secondo giro (richiesta: "più attento, aggiungi tutto ciò che manca, in Word")
- Consegna in **Word** (`scrivi_word`), oltre all'Excel con formule: l'utente lavora sul .docx.
  Tabelle a larghezza fissa (tblLayout fixed + gridCol), U.M. da 1,7 cm (se no "a corpo" va a capo),
  misure sempre con due decimali, solo Par.ug. intero. Controllo: render in PDF e guardare le pagine.
- **Lista "cosa manca" di un computo di completamento** (va scorsa SEMPRE, non solo murature e infissi):
  linea vita in copertura (obbligo Sicilia D.A. 5/9/2012), passaggi sfiati/FV in copertura,
  balconi (impermeabilizzazione + pavimento), parapetti dei cortili e rivestimento scale esterne,
  piano terra e cantinato (tramezzi, intonaci, pavimenti, W.C.), sistemazioni esterne (parcheggio,
  marciapiedi, reti e allacci), impianti completi (elettrico, idrico, sanitari, generatore, terminali,
  contabilizzazione, ACS, FV obbligatorio, citofono/TV/fibra art. 135-bis DPR 380), assistenze murarie,
  pulizia finale e smaltimento. Ciò che non è nei grafici o nella L.10 va in giallo come proposta.
- Incoerenze della L.10 da segnalare in nota: numero di unità (1 contro 4 alloggi), regolazione assente,
  ACS "fittizia".

## Terzo giro: le incoerenze si RISOLVONO, non si segnalano soltanto
L'utente: "il progetto non l'abbiamo fatto noi, dobbiamo arrangiarci". Quando la relazione L.10 o i grafici
hanno errori, il computo deve dare ai muratori una scelta tecnica precisa e motivata, che rispetti (o migliori)
le prestazioni della relazione. Regola: stessa resistenza termica o maggiore, senza ridurre le altezze
utili, con materiali comuni in zona. Casi M001:
- infissi diversi tra prospetti e L.10: si seguono i prospetti (vani già costruiti); un solo requisito Uw
  pari al valore più severo delle schede; controllo che la superficie vetrata totale sia simile;
- cappotto con lambda impossibile (polistirene 0,022): EPS con grafite di spessore tale che R ≥ R della scheda
  (3 cm → 5 cm); aggiornare davanzali e risvolti;
- argilla espansa con lambda 0,030 (reale circa 0,09): sottotetto → pannelli EPS al posto dell'argilla;
  solaio sopra un locale non riscaldato → argilla per gli impianti + cappotto all'intradosso del locale
  sotto (l'altezza netta degli alloggi, 2,70 m, non lo permette sopra). Togliere l'intonaco del soffitto
  sostituito dalla rasatura del cappotto;
- impianto calcolato come 1 unità ma con 4 alloggi: centralizzato + contabilizzazione + valvole
  termostatiche; ACS "fittizia": scaldacqua a pompa di calore per alloggio.
Le note diventano "Scelta: ...", non più gialle; resta una nota: relazione L.10 e APE a fine lavori con
gli strati reali. In giallo restano solo le proposte non presenti negli elaborati.
