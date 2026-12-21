# M002 - Computo metrico estimativo con il Prezzario Regione Sicilia 2024

**Richiesta**: appunti a mano (lavorazioni, metri, prezzi "di massima") + un secondo foglio con il quadro
economico; "bisogna raggiungere 75.000 euro", "usa il prezzario regionale siciliano 2024", PDF con misure e prezzi.

## Come si fa

| Passo | Come |
|---|---|
| Prezzario | XLS ufficiale dal sito della Regione (curl con il CA del proxy); colonne Codice, Descrizione, U.M., Prezzo |
| Scelta voci | cercare nel XLS per parole chiave; descrizione = testo della voce padre + sottovoce |
| Lavorazione senza voce | nuovo prezzo NP con analisi: materiali PR24_, manodopera RU24_M2/M3/M4, SG 15% + utile 10% |
| Controlli | `controlla()` (codici doppi, voci senza misure, NP diverso dalla sua analisi) e `verifica_prezzi()` contro il XLS: devono dare 0 errori |
| Uscite | `rilievo/stima.py`: Excel con formule (ricalcolo LibreOffice: 0 errori) e PDF A4 da HTML con Chromium |

## Regole nuove

- **Prezzi solo dal prezzario**: i prezzi degli appunti (50 €/m², 1000 € a porta...) servono solo a capire la
  lavorazione. Il prezzario 2024 include gia' spese generali 15% e utile 10% (cap. 26 sicurezza: solo SG).
- **Non si aggiustano misure o ipotesi per arrivare a una cifra obiettivo.** Si calcola con le misure del
  cliente e le ipotesi dichiarate, poi si dice di quanto si e' sopra o sotto e cosa si puo' togliere/aggiungere.
- **Ipotesi in giallo** (spessori dei muri, misure degli infissi, trabattello) e scritte nelle note con l'effetto
  sul totale (es. +10 cm di spessore sui muri perimetrali = +3.378 €).
- **Se due fogli del cliente danno misure diverse** (60+20 m contro 80+60 m) si usa il foglio principale e lo si
  dice nelle note.
- **Quadro economico**: sul compenso del tecnico va il contributo cassa 4% prima dell'IVA 22%, anche se negli
  appunti manca.
- Il XLS del prezzario contiene caratteri di controllo cp1252 (\x92 apostrofo, \x93/\x94 virgolette): si puliscono
  (`pulisci_testo`), altrimenti nel PDF escono quadratini.
- L'HTML del PDF deve avere `<!doctype html>`: senza, Chromium va in quirks mode e le tabelle non ereditano il
  corpo del testo (righe di misura enormi).
- Playwright per Python puo' mancare: `scrivi_pdf` usa Playwright per Node (preinstallato).

## Seconda consegna (correzioni dell'utente)

- La cifra (75.000 €) era il **costo complessivo da raggiungere**: le voci del secondo foglio erano "riempitivi"
  da aggiungere solo se servivano. Prima consegna: 82.262 € (troppo). Si e' arrivati a **75.636 €**, vicino
  ai 75.830 € del foglio del cliente, senza toccare misure ne' qualita' dei materiali:
  1. **Vani porta dedotti dalla fascia di base** dei muri perimetrali (barriera chimica, preparazione, intonaco,
     pittura): sotto una porta non c'e' muratura da trattare. Andava fatto dall'inizio.
  2. **Niente "incantieramento 2%"**: impianto e smobilizzo del cantiere e trasporti sono gia' nelle spese
     generali 15% del prezzario (premessa, art. 31 All. I.7 D.Lgs. 36/2023). Contarli a parte e' un doppione.
  3. **Niente "sicurezza 2%"**: i costi della sicurezza si stimano analiticamente (All. XV D.Lgs. 81/2008),
     qui con le voci del cap. 26. Resta il 2% per trasporti e **oneri di discarica**, esclusi dai prezzi.
- Quando l'utente dice che le misure sono verificate, si tolgono il giallo e le parole "ipotesi"/"da confermare";
  la legenda e il titolo delle note spariscono da soli se non ci sono misure in ipotesi.
- Regola: prima di aggiustare, chiedere (o capire dalla richiesta) se la cifra e' un tetto, un minimo o un
  obiettivo; poi correggere i **doppioni** e le **misure non dedotte**, mai abbassare materiali o quantita'.

## Secondo caso (M003): piccola manutenzione di copertura e parapetti

- Il foglio "con la somma" ripeteva le stesse voci del primo con importi a corpo: la cifra (8.824 €) era il
  **totale lavori, IVA esclusa**, senza quadro economico. Risultato: 8.873,31 € (+0,6%).
- Voci che il prezzario Sicilia **non ha** e vanno fatte come nuovo prezzo con analisi: scossaline/copertine in
  lamiera (solo per porte REI), ripassatura del manto (la 21.5.17 e' la revisione completa con smontaggio di
  tutto il manto: per una "revisione" a ~10 €/m2 degli appunti si intende la ripassatura), pulizia dei canali di
  gronda, controllo del cornicione.
- Per il materiale di un NP senza codice esatto si usa il materiale del prezzario piu' simile e lo si dichiara
  (scossalina a C: lamiera preverniciata della grondaia di pari sviluppo, PR24_15M0112).
- Stessa voce in due lavorazioni (intonaco di parapetti e sarcitura): **una sola voce con piu' righe di misura**,
  non due voci con lo stesso codice (`controlla` lo segnala).
- Spessori in metri (0,025) nelle misure: a video si mostrano con 3 decimali, altrimenti 0,03 sembra un errore.
- Intonaco esterno "rinzaffo + sestiato" degli appunti = voce 9.1.7; "rete da gruppo" = rete porta intonaco 21.9.8;
  ponteggio piccolo a telaio = 26.1.1.1 + smontaggio 26.1.3; macerie: trasporto 21.1.25.

## Test

`tests/test_stima.py`: quantita' e importi, analisi NP (9,46 -> 11,97), quadro con cassa e IVA, controllo prezzi
contro un prezzario finto, testo pulito e doctype, legenda delle ipotesi solo se servono.
