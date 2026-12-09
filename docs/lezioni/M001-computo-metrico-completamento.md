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
