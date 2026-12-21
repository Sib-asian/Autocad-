# D001 - DOCFA di divisione: correggere il PDF importabile (dicembre 2026)

Caso: divisione di un'abitazione A/4 al piano terra in due unita' (1 soppressa, 2 costituite), una con
cortile esclusivo. Arrivava un PDF DOCFA prodotto da un altro strumento che passava il controllo formale
con due soli avvisi (W0525 stradario, W1022 pertinenze). Riferimento usato: la DOCFA ufficiale gia'
registrata dello stesso fabbricato (stesso formato, stesso disegno): e' la fonte piu' affidabile per i
campi del tracciato quando il tracciato ufficiale non si riesce a scaricare.

## Errori trovati (il controllo formale DOCFA non li vede)
1. **Poligoni spostati di 2 m** rispetto al disegno su entrambe le schede (aree giuste, posizione sbagliata).
   Causa: il programma che esportava usava un'origine diversa da quella del disegno.
2. **W1022**: la superficie del cortile era nel campo stampato ma non nel secondo campo del quadro U (col. 175-185).
3. **Mod. 1N parte I diverso dalla dichiarazione ufficiale dello stesso fabbricato**: anno di ristrutturazione
   mancante, "1 scala" in un edificio a un piano, affacci e serramenti diversi.
4. **Simbolo del Nord assente** su schede ed elaborato; **elaborato senza numeri di subalterno**.
5. Scritte del disegno sopra tramezzi e porte; descrizioni dell'elenco subalterni con nomi di lavoro ("unita A").

## Come si fa
- `rilievo docfa-controlla file.pdf`: poligoni chiusi, area calcolata = area dichiarata, **scostamento tra
  poligoni e disegno** (errore oltre 0,10 m, con lo spostamento da applicare), campo pertinenze del quadro U.
  Va lanciato su ogni PDF DOCFA ricevuto e su quello consegnato; sulla DOCFA ufficiale dello stesso
  fabbricato da' 0 errori (scostamento 0,04 m).
- Modifiche solo chirurgiche sulle annotazioni (`docfa_pdf.stringa_pdf`: CR come \r, byte non ASCII in ottale,
  lunghezza delle righe invariata). Confronto campo per campo con il file di partenza: devono cambiare solo
  le posizioni previste.
- Immagini: G4 con gli stessi DecodeParms dell'originale (senza BlackIs1), decodifica verificata pixel per pixel.
- Ritocchi grafici con i caratteri gia' presenti nel disegno (copiati), non con un font diverso.
- Il pacchetto si consegna con la stessa struttura ricevuta, con PDF, pratica (.json), DXF e scheda dati
  tutti allineati, checklist con i numeri e residui onesti (stradario, data fine lavori, intestazione,
  classamento, finiture, firma e invio).

## Da ricordare
- Non fidarsi di "controllo formale senza errori": il controllo non guarda dove stanno i poligoni.
- Quando l'utente manda un pacchetto "esempio" di un altro strumento, chiedere/capire se va corretto quello o
  consegnato il proprio: qui voleva il nostro, con la stessa struttura del suo zip.

## Revisione 2: il cortile e' diviso tra le due unita'
Ho dato per scontato "cortile tutto del sub 3" dal testo della richiesta. La divisione vera era nel DWG del
cliente (linee gialla e verde): un pezzo di cortile (6 m2) va al sub 2, il resto (23 m2) al sub 3.
- **La geometria si prende dal DWG con la divisione, non dal testo.** Se il cliente manda un DWG con i
  perimetri colorati, i poligoni si ricavano da li' (vertici comuni agganciati a quelli del poligono A).
- Il cortile diviso cambia **quattro posti che devono dire la stessa cosa**: poligono F della scheda, dati
  metrici (F), quadro U (pertinenze scoperte, **tutti e due i campi**), superficie catastale del quadro C
  (DPR 138/98: scoperto al 10% fino alla superficie dei vani, 2% oltre). Ora `rilievo docfa-controlla` li
  confronta e segna errore se non tornano (`coerenza_superfici`).
- Etichette di confine richieste dal cliente: sulla scheda di un sub si scrive il confinante ("sub 3",
  "P.LLA 45"), non il proprio numero. "PIANO TERRA" staccato dal disegno (circa 2 cm sulla carta).
- **Mandare le anteprime delle schede con i poligoni sovrapposti prima di chiudere il PDF**: il cliente le
  approva e non si va a tentativi. L'ha chiesto esplicitamente.
- Scritte nuove sulle immagini: carattere a tratto singolo assottigliato fino alla stessa densita' di
  inchiostro delle scritte originali; il '6' di OpenCV e' deformato, va disegnato a mano.
- Le descrizioni dell'elenco subalterni devono stare su una riga della pagina stampata ("ABITAZIONE CON CORTILE").

## Revisione 3: ritocchi grafici sulle schede
- Dopo una divisione ogni vano della nuova unita' deve avere il suo nome: nella scheda del sub 2 il vano
  piccolo in alto a sinistra era senza scritta (DIS.). Controllo da fare su ogni scheda: ogni locale chiuso ha
  un nome.
- Le porte del vecchio subalterno vanno ridistribuite: il cancello sul cortile aveva due segni; uno resta al
  sub 3, l'altro diventa la porta del pezzo di cortile del sub 2.
- Per segni e scritte si copiano i pixel gia' presenti nel disegno (stesso carattere, stesso spessore); si
  verifica che non tocchino nulla e che le annotazioni dati restino identiche.
- **Ogni locale nominato nella scheda va nel Mod. 1N parte II della sua unita'** (decisione da ingegnere, non
  da chiedere): il DIS. del sub 2 (1,62 m2 dal DWG) e' un accessorio a servizio diretto -> "Corridoi,
  ripostigli" n. 1 / 2 m2, come il DIS. del sub 3. Si aggiornano quadro U del DAT, pagina stampata e .json;
  si verifica che superficie lorda, consistenza (3 + 2/3 = 3,67 -> 3,5 vani) e rendita non cambino.
