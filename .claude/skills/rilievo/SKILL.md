---
name: rilievo
description: Trasforma il materiale di un sopralluogo in tavole tecniche (pianta, prospetti, sezioni in DWG e PDF). Usala quando l'utente carica uno schizzo con misure a mano, una pianta DWG/DXF/PDF o foto di un edificio, oppure chiede prospetti, sezioni, una sanatoria, una CILA/SCIA, una perizia o una scheda di sopralluogo.
---

# Rilievo → tavole

L'utente e' un tirocinante: parla in italiano semplice e spiega il *perche'* di ogni domanda e di ogni scelta.
Lo strumento e' il pacchetto `rilievo` di questo repository (`rilievo --help`); il modello unico
`pratiche/<codice>/modello/edificio.yaml` e' la sola fonte di verita': ogni tavola nasce da li'.

## Cosa consegnare: lo decide l'utente, ogni volta

- Fai solo le tavole che chiede: a volte solo la pianta (es. per un APE), a volte stato di fatto + progetto, a volte
  prospetti e sezioni. `rilievo genera <pratica> --tavole pianta` (oppure `pianta,prospetti`, `sezioni`, ...).
  Se la richiesta non e' chiara su cosa produrre, chiedi prima di disegnare.
- Consegna di norma solo il **DWG, ordinato e pulito** (layer con nome, niente entita' inutili). Il PDF solo se lo
  chiede (`--pdf`). Le anteprime PNG in `output/anteprime/` servono a te per controllare, non si consegnano.

## Planimetrie catastali vecchie (anni '70 e simili)

Disegni imprecisi: interpretali con buon senso da tecnico, non ricalcarli.
- Una riga singola tra due locali e' un **tramezzo da 10 cm**: disegnalo con le due facce.
- Le linee storte per l'imprecisione del disegno vanno **raddrizzate**: muri ortogonali e allineati, salvo
  che la storpiatura sia reale (lo dicono le misure o le foto).
- Ogni scelta interpretativa va nelle domande o tra le ipotesi; i casi dubbi si discutono con l'utente.
- PDF catastale: e' una scansione. La scala si prende dalla barra vettoriale "10 metri" del PDF; si misura con i
  profili dei pixel; muri dello spessore indicato dall'utente centrati sugli assi del catastale.
- Per un APE consegna anche `rilievo genera <pratica> --tavole pianta --ape`: pianta solo geometria, in metri, in
  formato AutoCAD 2000 (i programmi APE come Blumatica non aprono il DWG 2018), un solo layer bianco, linee
  normali, niente quote ne' scritte. Lezioni: `docs/lezioni/C001-...`, `C002-...`.
- Catastale storto: raddrizzarlo prima di misurare (angolo dalla nitidezza delle proiezioni dei pixel).
- Muri inclinati o locali non rettangolari: non vettorializzare i pixel (escono muri ondulati e moncherini).
  Leggi a mano gli assi (rette) sulla scansione raddrizzata con griglia, sovrapponili alla scansione per
  controllo, scrivili in `modello/assi.yaml` (metri) e lancia `rilievo assi <pratica>`: muri 30/10 dritti,
  vani, ingresso con anta, balconi; segnala i lati sotto i 9 cm. Lezione `docs/lezioni/C003-...`.
- `rilievo assi` va bene anche per le piante ortogonali (C004): muri esterni dalla faccia interna del
  catastale + 15 cm; linee lette con `rilievo linee <png>`; porte sulle crocette; scale e corti non si disegnano.
  Se si cambia `assi.py`, rigenerare e confrontare le pratiche gia' consegnate (lezione C005).
  Linea sottile lungo un muro esterno con porte-finestre o finestre = balcone: solo il bordo, senza chiedere.
- Muri del perimetro di spessore diverso (es. verso vano scala o lavanderia): `contorno_esterno` +
  `spessori_contorno`; tramezzi e pilastri `[a, b, spessore]`; piu' unita' in un DWG con `piante:` (lezione C006).
  Sempre: sovrapporre il DXF alla scansione e guardare ogni faccia; pilastri = riquadri che sporgono nei vani.
- Piante per APE SEMPRE con `aperture_chiuse: true`: porte con linee sulle facce, anta e arco; ogni locale
- Pianta APE: disegnare **tutto** cio' che il contorno dell'unita' racchiude nel catastale (corridoi, scale
  private); escludere una parte solo se il catastale la separa, e dirlo (lezione C006 v2). Basculanti e portoni
  scorrevoli: porta con `anta: false`.
- Perimetro a linea singola nel catastale (muri sui confini) = faccia interna: aggiungere lo spessore verso
  l'esterno, come i muri dello stesso corpo; muri fuori dal contorno con `muri_extra`, scale e confini con
  `linee`; posizioni dei gradini dal profilo della scansione (lezione C008).
- Pianta APE su piu' piani: `rilievo assi <pratica> --separati` e consegnare anche un DWG per piano (origine 0,0),
  da importare uno per livello in BlumatiCAD Energy (lezione C007).
  contorno chiuso (controllo automatico di `rilievo assi`). Piu' piani: stesso ingombro esterno (lezione C007).

## Completare tavole di un DWG esistente (lezione T001)

- DWG -> DXF con ODA; trovare le tavole (cornici) e cosa manca rispetto all'esempio; copiare stile di testi,
  quote, retini e layer dell'esempio; geometria dalla tavola approvata.
- Non toccare le tavole che l'utente approva: confronto automatico entita' per entita' prima di consegnare.
- Consegna nello stesso formato DWG dell'originale. Quello che manca nel file si chiede, non si inventa.
- Documenti Word della pratica (perizia giurata, idoneita' statica, igienico-sanitaria, relazione, incarico) da
  esempi dello studio: `rilievo/documenti.py` (formato invariato), controlli in `docs/guida/perizia-giurata-condono.md`.

## Quote sul PDF di una planimetria catastale

- `rilievo quota-pdf` (lezioni `docs/lezioni/Q001-...`, `Q003-...`): quote vettoriali sul PDF originale + pagina a
  1:100. Solo i vani, ogni lato (rettangoli: 2 quote), porte chiuse a meta' muro, nessuna parete spezzata dalla
  porta, nessun numero sovrapposto (controllo finale = 0).

## Computo metrico (lezione M001)

- Leggere le tavole indicate dall'utente (anche "quello che sta sotto"): sezioni per interpiani e solai,
  prospetti per finestre e balconi (griglia di 1 m sul render), piante per balconi e locali, tabella dei colori.
- Relazione ex L.10 (TerMus): `rilievo termus <pdf>` da' superfici interne, tramezzi, finestre per tipo e il
  controllo dei lambda. Le stratigrafie delle schede sono i materiali da prescrivere.
- Confrontare sempre infissi di progetto e della L.10, voce per voce: le differenze vanno nelle note (in giallo).
- `rilievo/computo.py`: Excel con una formula per riga (Par.ug. x Lung. x Larg. x H), deduzioni negative,
  riepilogo, abaco infissi, note e fonti; le scelte non scritte nel progetto sono "proposta" (in giallo).
  Ricalcolo con LibreOffice (0 errori) e confronto con le quantita' calcolate in Python prima di consegnare.
- Senza prezzi (computo metrico) se l'utente non chiede l'estimativo; esclusioni scritte in chiaro.
- Consegna in Word (`scrivi_word`) + Excel; prima di consegnare scorrere la lista "cosa manca" della lezione M001 (linea vita, balconi, piano terra/cantinato, esterni, impianti completi, fibra, pulizia).
- Errori della L.10 o dei grafici: proporre e scrivere la soluzione tecnica (R uguale o maggiore, senza ridurre le altezze), non lasciarli come dubbio (lezione M001, terzo giro).

## DOCFA (catasto)

- L'utente usa DOCFA 4.0: guida e casi in `docs/guida/docfa.md`, da aggiornare a ogni pratica.

## Passi

1. **Pratica.** `rilievo nuova <codice>`; copia gli input in `input/schizzi`, `input/dwg`, `input/foto`
   (le foto originali dal repo hanno gli EXIF; quelle in chat no). Fatto quando ogni file caricato sta nel fascicolo.
2. **Lettura.** Per ogni input:
   - schizzo: segui [lettura-schizzo.md](lettura-schizzo.md);
   - DWG/DXF: `rilievo analizza-dwg <file> --out modello/bozza_dwg.yaml`, poi guarda l'anteprima e correggi la bozza;
   - foto: assegna ogni foto a facciata o locale; per misurare usa `rilievo punti` + `rilievo raddrizza`.
   Fatto quando ogni numero e ogni segno dell'input e' trascritto nel modello oppure e' una domanda aperta.
3. **Domande.** Scrivi in `modello/domande.md` e in chat le domande numerate, raggruppate, ognuna con il motivo
   ("serve per..."). Ogni valore che resta incerto entra nel modello con `fonte: ipotesi` e una `nota`.
   Fatto quando non resta nessun dato inventato in silenzio.
4. **Modello.** Scrivi il rilievo per locali in `modello/rilievo.yaml` (come si misura: locali con dimensioni
   interne e posizione reciproca, spessori, aperture con progressive dal punto 0, coperture con H min/H max;
   esempio `esempi/rilievo_caso_2031.yaml`) e lancia `rilievo costruisci <pratica>`: muri, falde e sezioni
   si calcolano da soli. Le coperture si prendono dalle altezze scritte dall'utente (H min sul lato basso,
   H max sul lato alto): non reinterpretarle dalle foto e non inventare sporti o elementi che non ha dato
   (`sporto: 0` se non e' indicato). Dove due tetti si incontrano il piu' alto poggia sul muro in comune.
   Scrivi `edificio.yaml` a mano solo per forme che la descrizione per locali non copre
   (schema: `rilievo/modello.py`). `rilievo verifica <pratica>` deve dare "Dati del modello: OK".
   Pratiche con piu' stati: `legittimo.yaml` (sanatoria) o `progetto.yaml` (CILA/SCIA/permesso) accanto a
   `edificio.yaml`, oppure `stato: demolire|nuovo` su muri e aperture; il tipo di pratica sceglie le tavole.
5. **Tavole.** `rilievo genera <pratica>`. Apri i PNG in `output/` e guardali davvero: quote leggibili, nessuna
   scritta coperta, prospetti coerenti con la pianta. Correggi e rigenera finche' il report e' senza ERRORE.
   Prima di consegnare prospetti e sezioni (la prima consegna deve essere quella giusta):
   - guarda il DXF anche come lo vede l'utente in AutoCAD (sfondo nero, colori dei layer), non solo il PNG;
   - ogni prospetto: si distinguono muro, testa del tetto e manto; nessuna linea storta, doppia o di pochi cm;
     nessuna parete interna visibile; niente sporti, coppi, travi o altri elementi che l'utente non ha dato;
   - totali dei prospetti = misure esterne della pianta; stesse quote di gronda e colmo in prospetti e sezioni;
   - se qualcosa non torna, si corregge il programma (con un test) prima di consegnare, non dopo.
   Errori gia' fatti e da non ripetere: `docs/lezioni/R001-errori-da-non-ripetere.md` (leggerlo prima).
6. **Consegna.** Invia solo il DWG pulito delle tavole richieste (PDF solo se l'utente lo chiede). Nel messaggio: cosa c'e', i controlli
   superati con i numeri, l'elenco delle ipotesi da verificare, e che le tavole vanno firmate da un tecnico abilitato.
7. **Lezione.** Finita la pratica: lezione in `docs/lezioni/`, test del caso reale, controllo automatico se
   l'errore si può riconoscere, regole nuove qui. Procedura completa in `docs/lezioni/README.md`.

## Prima di ogni consegna (qualsiasi lavoro)

1. Guardare il prodotto finale ingrandito come lo apre l'utente (AutoCAD sfondo nero / PDF a scala / Word).
2. Controlli automatici a zero: `rilievo verifica`, `quota-pdf` (lati corti e numeri nel disegno di controllo in
   `anteprime/`), `controlla-doc` (campi vuoti, residui dell'esempio).
3. Pronto all'uso: niente "da compilare" per dati che si trovano nei file della pratica.
4. Nessun elemento inventato; le deduzioni si elencano all'utente, una riga ciascuna.
5. Se l'utente segnala un errore: causa, correzione nel programma, ricontrollo di TUTTO il lotto, test, lezione.
Schemi d'errore e motivi: `docs/lezioni/RETROSPETTIVA-2026-12.md`.

## Regole che non si piegano

- Quote progressive: la misura e' la distanza dal punto 0, non il parziale. Nel modello `da`/`a` sono progressive
  dal `zero` del muro (lo spigolo interno da cui si e' misurato).
- Le dimensioni scritte dentro un locale sono **interne**; gli assi dei muri si ricavano aggiungendo meta' spessore.
- Un valore barrato non vale; vale quello riscritto accanto. Una cifra illeggibile e' una domanda, mai una stima.
- Profili di pratica e contenuti tipici: [../../../docs/guida/pratiche.md](../../../docs/guida/pratiche.md).

- **Layout di attrezzature disegnato fuori tavola (T003)**: si copiano solo le attrezzature, mai i muri del
  disegno sciolto (vale la pianta); controllo automatico attrezzature/muri e spostamento minimo per gruppi.
- **Tavola "come l'esempio" (T002)**: l'esempio dello studio fornisce layout, cartiglio E specifiche
  (materiali, piastre, bulloni, saldature): usarle come dati di progetto in nero; i profili si prendono
  dagli esecutivi. Originali del cliente intatti (controllo per handle), tavola in un riquadro accanto,
  controllo visivo ingrandito di ogni vista. Lezione `docs/lezioni/T002-tavola-tettoia-da-esempio.md`.
  **Registro delle fonti obbligatorio** (`modello/fonti.yaml`) e `rilievo fonti` a zero prima di consegnare:
  nessun dato "scelto da me", nessuna misura del cliente cambiata, nessun elemento aggiunto; cio' che
  manca (altezze, Nord, cartiglio) si chiede NELLA PRIMA consegna.
  **Chiedere subito se la tavola e' un architettonico (per il Comune) o un esecutivo (per chi monta)**:
  l'esecutivo di una struttura metallica ha tracciamento, carpenteria con marche, nodi, distinta materiali
  e sequenza di montaggio (lezione T002).
