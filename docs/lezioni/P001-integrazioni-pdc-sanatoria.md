# P001 - Integrazioni richieste dal Comune per un PdC in sanatoria

Lavoro: il Comune sospende la richiesta di Permesso di Costruire in sanatoria (art. 36 DPR 380) e chiede
documenti. L'utente segna quelli che ha gia' (tavole, relazione, pareri). Dati presi da relazione tecnica e
delega di incarico; nessun dato inventato.

## Cosa si redige e su quale norma (Sicilia)

| Richiesta del Comune | Documento | Riferimento giusto |
|---|---|---|
| Lettera di affidamento incarico | firmata da tutti i proprietari/committenti + accettazione del tecnico | art. 31 L.R. 23/2021 (l'art. 36 L.R. 1/2019 citato nei vecchi modelli e' abrogato) e art. 9 c.4 D.L. 1/2012 |
| Dichiarazione di soddisfo spettanze | testo dell'**Allegato A** della L.R. 23/2021 (modello regionale), firmata dal progettista | art. 31 c.2 L.R. 23/2021, art. 47 DPR 445 |
| Autocertificazione igienico-sanitaria | modello dello studio, con le altezze del progetto | art. 96 L.R. 11/2010, D.M. 5/7/1975 |
| Dichiarazione di conformita' urbanistica | asseverazione del progettista: PRG, regolamento, norme di settore, doppia conformita' | art. 20 c.1 DPR 380; art. 36 recepito dall'art. 16 L.R. 27/2024 |
| Dichiarazione antimafia | una per ogni persona nominata dal Comune | art. 89 e art. 67 D.Lgs. 159/2011, artt. 46-47 DPR 445 |
| Calcolo oneri concessori | serve la tabella oneri del Comune e le superfici delle tavole | art. 16 DPR 380; in sanatoria oblazione = contributo doppio |
| Marche da bollo | non e' un documento: si comprano | - |

## Regole

- Prima di scrivere si **controlla la norma citata** nei modelli: L.R. 1/2019 art. 36 e L.R. 16/2016 art. 14 sono
  abrogati (da L.R. 23/2021 e L.R. 27/2024). Si cita la norma vigente e si avvisa l'utente se la relazione
  gia' depositata cita quella abrogata.
- Si **ricontano i numeri della relazione** prima di asseverarli: qui il volume tornava (1922,15 -> 1912,09 mc)
  ma la superficie coperta a piano terra cresceva di 10,89 mq mentre il testo diceva "inalterata". Lo si dice
  all'utente: la dichiarazione assevera solo cio' che torna (il volume).
- Data e firme restano da mettere a mano al momento della firma (sono i soli campi vuoti; `controlla-doc` li elenca).
- Dove manca un dato (approvvigionamento idrico, scarico reflui, zona di PRG) si scrive la frase vera e generale
  ("secondo le modalita' indicate negli elaborati di progetto") e si chiede il dato per renderla specifica.
- Gli oneri non si calcolano senza la delibera comunale delle tariffe: si chiede subito la tabella (o un calcolo
  precedente dello studio per lo stesso Comune) e le superfici utili/non residenziali delle tavole.

## Seconda consegna
- Il **modulo PdC** (Mod. PdC L.R. 16/2016) gia' presentato contiene molti dati che servono alle integrazioni: zona di
  PRG (quadro 3), scarichi (quadro 15), vincolo paesaggistico (16), sismica (12), tecnici incaricati, e se il calcolo del
  contributo e' stato chiesto allo Sportello Unico (f.2.1). **Va chiesto e letto per primo.** I valori scritti a macchina
  sono in un font diverso dal modulo (qui Arial): si estraggono per font; le spunte sono glifi, si guardano in immagine.
- Controllo incrociato: nel modulo 562,57 mq (= s.l.p., piano terra + primo) era scritto nella riga della superficie
  coperta. Si segnala all'utente, non si corregge da soli.
- Le tariffe degli oneri del Comune non sono in rete: si chiedono all'ufficio tecnico (o un calcolo dello studio).

## Revisione sul modello dell'utente
- L'utente ha riscritto la lettera di affidamento nello stile dello studio (intestazione dei committenti, oggetto suo).
  Quando l'utente corregge **un** documento di un pacchetto, quello diventa il modello: stesso **oggetto**, stessi
  titoli e nomi (es. sempre "Dott. Ing.") in **tutti** gli altri, senza aspettare che lo chieda.
- Si modifica il suo file (XML del docx) e non si rigenera da zero, cosi' le sue scelte di formato restano.
- Refusi tipici da cercare nel file ritoccato a mano: righe unite ("n. 6195018"), la parola "Schema" rimasta nel
  titolo, frasi tolte che servono (la copia del documento d'identita' per il DPR 445).

## Demolizione e ricostruzione in zona E (verifica sulle fonti)
- Fonti: NTA del PRG di Fiumefreddo (sito del Comune, ed. 2013) e D.D.G. 991/DRU del 20/12/2010 (archivio PRG
  SITR Regione). Il decreto contiene prescrizioni che nelle NTA non ci sono: si leggono **tutti e due**.
- Zona E (NTA artt. 61-64): nuove case solo per chi conduce il fondo (0,03 mc/mq, lotto >= 5.000 mq); sugli
  edifici esistenti valgono le norme regionali (art. 62.2) e il riuso dell'esistente e' preferito (art. 62.4).
- D.D.G. 991: gli edifici "di particolare interesse testimoniale" segnati sulla planimetria di piano (E1/E2)
  ammettono solo manutenzione, restauro e ristrutturazione per agriturismo/turismo rurale: niente demolizione.
- Art. 3 c.1 lett. d) DPR 380 (recepito dinamicamente, art. 1 L.R. 16/2016): demolire e ricostruire e'
  ristrutturazione anche con sagoma/sedime diversi, MA se l'immobile e' vincolato (D.Lgs. 42/2004, fuori dalle
  aree artt. 136 c.1 c-d e 142) serve stessa sagoma, prospetti, sedime e volume, altrimenti e' nuova costruzione.
- Quindi prima di asseverare: sottozona (E1/E2/E3), edificio non "testimoniale" sulla tavola, tipo di vincolo
  dal parere della Soprintendenza, sedime invariato.

## Trovare da soli posizione e vincolo paesaggistico (metodo)
- Posizione della particella: WMS del Catasto (Agenzia Entrate, servizio INSPIRE), GetMap con `CRS=EPSG:6706`
  (ordine lat,lon), al massimo 2048 px. Layer `CP.CadastralZoning` per trovare il foglio, poi
  `CP.CadastralParcel,codice_plla,fabbricati` per leggere i numeri. GetFeatureInfo e' disattivato (ERRX-2).
  Il layer `acque` serve per misurare la distanza edifici-corso d'acqua (fascia di 150 m dell'art. 142 lett. c).
- Strade, ferrovie e torrenti con il nome: Overpass sul mirror maps.mail.ru (gli altri qui non rispondono).
- Piano Paesaggistico di Catania: i perimetri delle aree art. 134 lett. c sono descritti **a parole** nelle
  "schede lett. c" degli allegati; i livelli di tutela dei contesti sono nelle norme di attuazione.
- Regola: un'area art. 134 lett. c **non** rientra nelle eccezioni dell'art. 3 lett. d) DPR 380 (solo
  art. 136 c.1 lett. c-d e art. 142): demolire e ricostruire resta ristrutturazione solo con stessa sagoma,
  prospetti, sedime e volume; altrimenti e' nuova costruzione.
- Le tavole di zonizzazione del PRG spesso non sono online: la sottozona si chiede all'ufficio tecnico o si
  legge sul certificato di destinazione urbanistica.
