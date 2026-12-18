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
