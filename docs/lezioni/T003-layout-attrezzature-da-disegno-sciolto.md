# T003: inserire un layout di attrezzature (cucina) e una sala in una tavola esistente

Pratica T003 (29/12/2026). Nel DWG: varie versioni della stessa tavola (cornici datate), la tavola nuova con
"pianta dei locali" e "pianta disposizione attrezzature" ancora vuota, e FUORI dalla cornice il layout della
cucina disegnato a parte. Richiesta: inserire la cucina, numerarla, aggiornare la tabella, mettere i tavoli
della sala "come nell'esempio".

## Errore commesso al primo giro (segnalato dall'utente)
Il layout sciolto e' stato SPOSTATO in blocco, con i suoi muri. Quei muri venivano da un rilievo vecchio,
diverso di 3-13 cm (e un pilastro 19 cm piu' corto) da quello della tavola: linee doppie quasi sovrapposte
e attrezzature dentro i muri. In piu' la sala era rimasta vuota.

## Metodo giusto (script in pratiche/T003/input/script, la geometria e' generica)
1. Registrare il layout sulla pianta (traslazione dai vertici dei muri coincidenti).
2. COPIARE SOLO le attrezzature: blocchi (tranne le porte), piani/banchi (polilinee), dettagli dei blocchi
   esplosi. Esclusi: layer muri/porte e le linee del layer 0 fuori dai banchi (sono i muri del vecchio rilievo).
   Vale sempre la pianta della tavola: i muri non si ridisegnano.
3. Controllo automatico attrezzature/muri con l'ingombro reale del blocco (senza i simboli di allaccio
   *_CON_* che sporgono di qualche cm) e senza i tratti d'asse delle finestre.
4. Dove tocca: spostare il GRUPPO (fila lungo un muro, isola di cottura) del minimo necessario, tutto insieme
   per tenere gli allineamenti; se il locale reale e' piu' corto, accorciare il banco generico, non i blocchi
   delle macchine. I numeri seguono il proprio gruppo.
5. Togliere le scritte piccole del layout (capovolte o sbagliate): le sostituiscono numeri e legenda.
6. Sala: stesso blocco tavolo dell'esempio, stessi interassi (1,00 m tra tavoli e tra file), quote come
   l'esempio, margini uguali verso i muri, area di passaggio lasciata libera, testo "SALA ... N POSTI MAX".
7. Legenda: solo le voci disegnate, piu' i tavoli. Nessun'altra entita' originale toccata (confronto per
   handle), giro DWG 2018 -> DXF con conteggi identici.

## Da dire all'utente
- Il numero di posti e' una scelta del tecnico (incide su servizi igienici e uscite).
- Le attrezzature spostate (di quanto) e i banchi accorciati.
- Gli elementi del layout di cui non e' chiaro il significato restano senza numero.
