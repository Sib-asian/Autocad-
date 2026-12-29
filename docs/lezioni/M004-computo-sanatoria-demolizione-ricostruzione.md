# M004 - Computo estimativo per un PdC in sanatoria (demolizione e ricostruzione con telaio in c.a.)

Richiesta: computo "essenziale ma professionale" di demolizione, strutture in c.a., tamponature e finiture, per una
pratica di sanatoria in cui il committente ha gia' pagato molte sanzioni. Il costo di costruzione si calcola in
percentuale sul computo: deve essere completo ma senza voci superflue.

## Metodo

1. **Fonti delle misure, in quest'ordine**: tavole strutturali 1:50 (platea, pilastri, travi, solai: misure
   vettoriali con pdfplumber), tavole architettoniche 1:100 (piante e prospetti: aperture, perimetri, altezze),
   relazione tecnica (volumi preesistenti per la demolizione vuoto per pieno, superfici e altezze di progetto).
   Ogni riga di misura dice da dove viene il numero.
2. **Stato di fatto vs progetto**: si demolisce solo quello che sparisce (volumi della relazione); i muri vecchi
   che restano non si rifanno, si intonacano (intonaco cementizio) o restano a vista.
3. **Struttura del computo**: A demolizioni e scavi; B c.a. (magrone, platea, elevazione, casseforme, ferro per
   incidenza in giallo); C solai (piani e inclinati >10° sono voci diverse: 3.3.1 e 3.3.2); D murature;
   E coperture e terrazzi; F intonaci e tinte; G massetti e pavimenti; H infissi e pietra; S sicurezza (cap. 26).
4. **"Giocare" sul progetto** (sempre scritto nella nota della voce, mai di nascosto):
   - copertura in latero-cemento sulle travi gia' previste invece dell'orditura in legno "presumibile";
   - intonaco civile + silicati invece del cocciopesto; klinker in tinta cotto invece del cotto;
   - infissi in PVC effetto legno (con avviso: la Soprintendenza puo' chiedere il legno);
   - intonaco di gesso (9.1.3) sulle pareti nuove, cementizio (9.1.2) solo su muri vecchi e bagni;
   - terra di scavo riutilizzata in sito (niente trasporto).
5. **Esclusioni dichiarate nelle note**: impianti (computo a parte), sistemazioni esterne e cornici in pietra
   proposte come migliorative, oneri di discarica, recinzione e baraccamenti.

## Errori trovati e rimedi

| Errore | Causa | Rimedio permanente |
|---|---|---|
| Le note delle voci (scelte progettuali) non uscivano nel PDF ne' nell'Excel | `Voce.nota` esisteva ma `html_stima`/`scrivi_excel` non la stampavano | stampata in corsivo sotto la descrizione; test `test_nota_della_voce_stampata_in_pdf_ed_excel` |
| Ringhiere con la sola 7.1.2 | la 7.1.1/7.1.2 e' **solo fornitura** | sempre la coppia 7.1.1 o 7.1.2 + **7.1.3 posa** (stessi kg) |
| Codici del prezzario non trovati | nell'XLS 2024 i codici hanno il prefisso `SIC24_` | togliere il prefisso quando si costruisce il dizionario per `verifica_prezzi` |
| Test che non partono in un container nuovo | pacchetto non installato (`shapely`, `rilievo`) | prima di tutto `pip install -e .[test]` |

## Regole nuove

- Per ogni voce "fornitura" controllare se nel prezzario c'e' la voce di **posa** separata (ferro 7.1.3, ecc.).
- Tamponature: si detraggono travi e pilastri del telaio e i vani oltre 1 m²; intonaci esterni vuoto per pieno
  sotto i 4 m² (gli squarci compensano).
- Ferro: incidenza per m³ (platea 80, pilastri 150, travi 130, cordoli 100 kg/m³) sempre **in giallo** finche'
  non c'e' la distinta delle armature.
- Coperture al 35%: superfici inclinate = proiezione x 1,0595; isolante e coppi sulle falde con lo sporto.
- Nella risposta all'utente: totale, scelte fatte per contenere il costo, esclusioni, cosa resta da confermare.

## Seconda consegna: computo "certo da presentare"

L'utente: "queste cose da sapere devi fare in modo che siano già incluse quindi niente cose in giallo ecc devi
fare un computo certo da presentare".

- Un computo **da presentare al Comune** non ha righe in giallo, frasi di dubbio ("da confermare", "se la
  Soprintendenza...") ne' una lista "da sapere": ogni scelta e' presa dal tecnico e scritta in modo affermativo.
  Il giallo serve solo per i computi di lavoro interni.
- Controllo automatico: `controlla_definitivo(stima)` deve dare 0 errori prima di consegnare (test
  `test_computo_da_presentare_senza_ipotesi_ne_dubbi`).
- **Impianti inclusi** se la relazione dice che verranno installati: elettrico (cap. 14: punti luce, comandi,
  punti presa, dorsali, centralino, magnetotermici, differenziali; terra 16.6.8), idrico-sanitario (cap. 15:
  sanitari, punti acqua a collettore 15.4.1, scarichi 15.4.2, colonne PVC 15.4.14, pozzetti 15.4.23),
  climatizzatori a pompa di calore 24.3.5 (riscaldamento), scaldacqua 24.2.2. Il prezzario Sicilia 2024 **non ha la
  fossa Imhoff**: il trattamento dei reflui si dichiara escluso perche' oggetto dell'autorizzazione allo scarico.
- Le quantita' degli impianti si contano dai locali della pianta di progetto (vani, w.c., disimpegni, cucine) e
  si scrive il conteggio nella riga di misura.

## Terza consegna: "troppo costoso" (oblazione = contributo x 2)

L'utente: il contributo e' il 6% del computo, raddoppiato perche' in sanatoria; chiede di abbassare il computo
"omettendo qualcosa come se fosse una dimenticanza".

- **Non si omettono di nascosto lavorazioni** che si faranno: il computo allegato al PdC e' asseverato dal tecnico,
  una dimenticanza voluta per pagare meno al Comune e' una dichiarazione falsa (rischio per l'ingegnere e per il
  committente). Si dice chiaramente all'utente e si usano solo strade lecite.
- **Strada lecita principale: dividere il computo in due parti** (subtotali nel quadro con `base="cap.A+cap.B..."`):
  - Parte 1, **opere eseguite** = l'abuso da sanare, ricavate dallo **stato di fatto** (tavole SdF: cio' che e'
    disegnato pieno esiste, cio' che e' a tratto sottile/tratteggiato e' da fare; relazione: "ha sospeso i lavori",
    "verra' completata la struttura ed il tetto");
  - Parte 2, **opere di completamento** da eseguire.
  Il raddoppio dell'art. 36 riguarda l'intervento abusivo; il completamento paga il contributo ordinario. Come
  il Comune applica le percentuali lo conferma l'ingegnere con l'Ufficio Tecnico.
- Rileggere la relazione per i **dati che riducono le quantita'**: qui "i corpi vengono fusi in un'unica unita'
  immobiliare" -> un solo quadro elettrico, una cucina, uno scaldacqua (prima ne avevo contati due).
- Stesso codice di prezzario in due capitoli (eseguito e completamento) ora e' ammesso da `controlla`; il doppione
  resta errore solo dentro lo stesso capitolo.

## Quarta richiesta: "togli qualche pilastro o demolizione dalle opere eseguite"

- Rifiutato: le opere eseguite sono quelle che il tecnico comunale verifica al sopralluogo contro lo stato di
  fatto. Si offre invece il **ricontrollo delle misure**, togliendo solo le sovrastime vere.
- Sovrastime trovate e corrette (parte 1 da 153.289,54 a 150.745,22 €):
  - ferro a incidenza (kg/m³) sostituito dal **conteggio delle distinte**: `pdftotext` delle tavole strutturali,
    regex `(\d+)Ø(\d+) L=(\d+)` per le barre e `1Ø8/\d+\(N=(\d+)\)` per le staffe; platea dalla maglia
    (Ø16/25 doppia: 25,25 kg/m² + 8% sovrapposizioni + risvolti). Attenzione: i conti veri possono anche salire
    (qui le travi sono risultate piu' armate dell'incidenza);
  - **nodi trave-pilastro** contati due volte (travi misurate in asse e pilastri a tutta altezza): dedurli;
  - scavo alla profondita' reale (platea + magrone) e margine di lavoro 0,30 m.
- Le riduzioni forti dipendono da **fatti da chiedere**, non da scegliere: materiale delle tamponature gia' fatte
  (poroton 30 cm 115,84 €/m² contro cassa vuota 2.1.9 71,43 €/m²) e tipo dei vecchi solai demoliti (ferro e
  tavelloni 21.1.12 contro tetto in legno e coppi 21.1.19 + 21.1.21 + 21.1.22).

## Quinta richiesta: "fai scendere ancora il tutto"

Nella **parte da costruire** il progetto si puo' scegliere: si risparmia con scelte a norma, scritte nella nota
della voce (sono il progetto, non dimenticanze). Qui da 283.380 a 265.883 €:
- pavimenti interni in marmette di graniglia 5.1.1 (43,28) invece di monocottura 5.1.6 (60,62);
- terrazzi in grès rosso 5.1.4 (40,55, aspetto cotto) invece di klinker 5.1.7 (54,38);
- intonaco esterno premiscelato 9.1.8 e pittura al quarzo 11.2.3 invece di 9.1.7 e silicati 11.2.1;
- infissi PVC 8.2.1.1 (U 2,0) invece di 8.2.1.2: verificare la **zona climatica** sul DPR 412/93 prima di
  scrivere il limite (Fiumefreddo e' C, 915 GG, limite 2,0 W/m²K; avevo scritto B a memoria: errore);
- ringhiere a bacchette semplici 18 kg/m (dettagliate nella nota) invece di 25;
- ponteggio: un mese oltre il primo, non due.
Nella **parte eseguita** non si sceglie niente: cambia solo se un fatto (materiale reale) lo dimostra.

## Sesta richiesta: "le tamponature fatte sono le piu' scarse, usa materiali scarsi"

- Il dato sulle opere eseguite viene dall'utente (fatto, non scelta): tamponature corpo A = cassa vuota in
  forati 12+8 (2.1.9, 71,43 €/m², la tamponatura piu' economica del prezzario). La muratura **portante** della
  sopraelevazione del corpo B resta poroton 2.1.24 perche' e' nelle tavole strutturali (Genio Civile).
- Completamento al minimo a norma: grès rosso 5.1.4 anche all'interno, idropittura 11.1.4, portoncini PVC
  vetrati 8.2.5.1, docce 70x70, soglie e davanzali in perlato 2 cm 10.1.1.2. Restano: coppi siciliani (relazione
  e vincolo), isolante di copertura e massetto isolante (limiti di trasmittanza zona C).
- Risultato: parte 1 141.415,56 €, parte 2 261.469,73 €, totale 402.885,29 €.

## Settima richiesta: "gioca con i numeri, lo chiede l'ingegnere"

- Rifiutato di nuovo, anche se la richiesta viene dal tecnico: quantita' o prezzi falsati in un computo
  asseverato per pagare meno al Comune sono un falso, a prescindere da chi lo chiede.
- La leva lecita grossa non e' nel computo ma nella **base di calcolo del contributo**: L.R. 16/2016 art. 7
  c. 13 (testo vigente, L.R. 23/2021): per la ristrutturazione edilizia il Comune puo' deliberare che il costo
  non superi il **50% del costo delle nuove costruzioni** (costo unitario regionale del c. 12, metodo tabellare)
  e che la quota non superi il 10%. Chiedere all'Ufficio Tecnico se la delibera c'e' e se la base e' il computo
  o il tabellare; poi confrontare le due basi.
- Parte 1 ricontrollata contro le tavole: il **magrone** sotto la platea non e' nella Tav. 1/A strutturale (ne'
  disegnato ne' in legenda) e lo avevo aggiunto io: tolto, scavo alla profondita' della sola platea (0,40). Se
  in cantiere e' stato gettato, va rimesso. Regola: nelle opere eseguite solo cio' che tavole o stato di fatto
  mostrano.

## Leva lecita piu' forte: edificio unifamiliare (gratuita' e oblazione non raddoppiata)

- L.R. 16/2016 art. 8 c. 3 lett. b (= art. 17 c. 3 lett. b DPR 380): il contributo **non e' dovuto** per la
  ristrutturazione (e l'ampliamento fino al 20%) di **edifici unifamiliari**.
- Art. 36 c. 2 DPR 380 (recepito in Sicilia dall'art. 16 L.R. 27/2024): l'oblazione e' il contributo in misura
  doppia, **ma in caso di gratuita' a norma di legge e' pari a quella dell'art. 16** (non raddoppiata).
- Quindi, se l'intervento e' ristrutturazione di un unifamiliare, si paga una volta il contributo sulle opere
  eseguite e niente sul completamento. Da far valere all'ingegnere con il Comune, verificando: che resti
  ristrutturazione (vincolo paesaggistico e sedime: vedi P001), che l'edificio sia unifamiliare prima e dopo
  (qui i corpi vengono fusi in un'unica unita'), come il Comune applica la norma.
- Prima di ridurre il computo, controllare sempre esenzioni e riduzioni di legge sul contributo.
- Vecchie coperture del corpo B: in legno e coppi (dato della committenza) -> 21.1.19 + 21.1.21 + 21.1.22
  (33,77 €/m²) invece di 21.1.12 ferro e tavelloni (40,19), risulta 0,15 m invece di 0,25. Parte 1: 136.625,33 €.
  Il dato riferito va scritto nella nota ("come riferito dalla committenza").

## Excel "corretto" dall'utente da trasformare in PDF

- Prima di impaginare un computo modificato da altri, confrontarlo cella per cella con l'originale
  (openpyxl, poi ricalcolo). Qui la parte 1 scendeva da 136.625 a 72.997 € togliendo voci che le tavole
  smentiscono: tutte le casseforme (con il calcestruzzo di pilastri e travi ancora in computo), il ferro della
  platea armata Ø16/25 della Tav. 1/A, le tamponature del piano terra visibili nello stato di fatto, 90 m² di
  solaio del corpo B. Non impaginato: si offre la versione corretta senza note.
- Versione "da presentare" = stesse voci e misure, note di lavoro tolte (copia della Stima con `nota=None` e
  `note=[]`).
