# DOCFA 4.0 - guida di lavoro (si arricchisce a ogni pratica)

L'utente usa DOCFA 4.0. Ogni pratica DOCFA aggiunge qui cio' che ha insegnato (casi, causali, errori di
validazione e rimedi). Si risponde in italiano semplice, quadro per quadro, con il perche' di ogni scelta.

## Quadro B - Dati generali (Denuncia di variazione)

### Causale di presentazione: Variazione, tipo
| Caso | Cosa spuntare |
|---|---|
| Ampliamento | 1 - Planimetrica, sotto-causale **d - ampliamento** |
| Ampliamento + ristrutturazione | 1 - Planimetrica: **d** + **h - ristrutturazione** (sub 8 Platania, 23/12/2026) |
| Ampliamento + diversa distribuzione interna | 1 - Planimetrica: **d** + **g - diversa distribuzione degli spazi interni** |
| Divisione / fusione / frazionamento | 1 - Planimetrica: a / c / b, i |
| Caso non previsto dalle sotto-causali | 5 - Altre, con il testo |
| Unita' prima "in corso di costruzione" (F/3) ora finita | 3 - Ultimazione di fabbricato urbano |
| Solo cambio d'uso | 4 - di Destinazione (da ... a ...) |
| Planimetria mai presentata | 6 - Presentazione planimetria mancante |
| Unita' collabente F/2 recuperata (es. magazzino C/2) | 1 - Planimetrica, **h - ristrutturazione**; unita' **in variazione** (V), stesso sub; planimetria + elaborato planimetrico aggiornato (Vademecum DOCFA, Agenzia Entrate) |

- In DOCFA 4 il punto **1 - Planimetrica** apre l'elenco delle sotto-causali codificate (a-i): usare quelle.
  "5 - Altre" (testo libero) solo se nessuna va bene. (Errore mio del 03/12: avevo indicato 5 - Altre.)
- Ubicazione: scegliere la via dallo **stradario** (pulsante a sinistra); scritta a mano da' l'avviso W0525.
- "Variazione completata in data": data di fine dei lavori della variazione (da titolo edilizio o atto).

### Unita' e altri campi
- Ampliamento di un'unita': 1 in soppressione, 1 in costituzione, 1 derivata a destinazione ordinaria.
- Tipo Mappale (protocollo e data): obbligatorio se la variazione cambia la sagoma in mappa (nuovo corpo a terra,
  ampliamento in pianta): prima Pregeo, poi DOCFA. Vuoto se la sagoma non cambia.
- Elaborati grafici: Planimetrie = numero delle planimetrie delle unita' costituite.

## Il PDF DOCFA (file di scambio)
- I dati sono annotazioni di testo nel PDF: NCVxxx.DAT (quadri), NMVxxx.DAT (dati metrici), EPVxxx.DAT
  (elenco subalterni), N9xxxxxx.001 (poligoni, uno per scheda). Planimetrie: immagini G4 1654x2340 (A4, 200 dpi).
- Poligoni in decimi di mm sul foglio (A4 = 2100 x 2970, origine in basso a sinistra); a 1:200 1 unita' = 0,02 m.
- Cortile esclusivo: poligono F, dati metrici "F 29", e nel quadro U la superficie va in due campi
  (stampato e col. 175-185), altrimenti W1022. Superficie catastale A/4: vani + 10% delle pertinenze scoperte.
- Prima di consegnare: `rilievo docfa-controlla file.pdf` (vedi lezione D001) e le pagine guardate una per una.

### Cortile o area scoperta esclusiva
- Poligono di tipo **F** nella scheda dell'unita' che ne ha l'uso esclusivo; se il cortile e' diviso, un F per
  ciascuna, con la linea di divisione disegnata anche nell'elaborato planimetrico.
- La stessa superficie (m2 interi) va in: dati metrici (F), quadro U pertinenze scoperte (entrambi i campi,
  altrimenti avviso **W1022**) e, tramite DPR 138/98, nella superficie catastale del quadro C.
- Controllo: `rilievo docfa-controlla file.pdf` (righe "area scoperta", "superficie catastale", "poligono F").

## Pratiche fatte
| Data | Caso | Note |
|---|---|---|
| 03/12/2026 | Ampliamento (1 sub soppresso, 1 costituito) | Causale: 1 - Planimetrica, d - ampliamento (corretto il 23/12) |
| 18/12/2026 | Divisione (1 soppresso, 2 costituiti, cortile esclusivo) | PDF corretto: poligoni, W1022, 1N parte I, Nord (D001) |

## Da sviluppare insieme
- Quadri successivi (dati delle unita', classamento proposto, poligoni e superfici catastali).
- Planimetria DOCFA dal nostro DWG (scala, formato e stile richiesti dal catasto) con il programma `rilievo`.


## DOCFA respinta (lezione D002)
- Leggere la nota di rifiuto e dimostrare ogni frase con un numero prima di toccare la pratica.
- Unita' confinanti che cambiano insieme: UNA sola DOCFA, con elaborato planimetrico ed elenco subalterni;
  le piante accostate in metri veri devono incastrarsi (sporgenze, rientranze, finestre).
- Ampliamento o sagoma diversa: prima il Tipo Mappale (Pregeo) approvato; in DOCFA va il suo protocollo di
  approvazione, non il numero dell'estratto di mappa.
- Ogni unita' in soppressione del Quadro B deve avere la sua riga S nel Quadro U (`rilievo docfa-controlla`).
- La corte dichiarata deve essere quella del Catasto Terreni dopo il Tipo Mappale.

## Mod. 1N parte II, quadro C/1 (dati metrici) dalla scheda DXF
- Superficie lorda, accessori indiretti, dipendenze e pertinenze scoperte (grigi) li calcola DOCFA dai poligoni:
  si compilano solo i campi bianchi/viola.
- Superfici utili: si convertono il DWG della scheda in DXF (metri) e si poligonizzano le linee dei muri; ogni
  faccia con un'etichetta di locale (o un vano chiaro senza etichetta) e' un locale. Scartare le masse murarie
  (facce strette e irregolari), scale e pianerottoli in corte.
- Vani principali: camere, stanze, cucine (anche "ingresso-cucina"). Accessori diretti: bagni/W.C.; corridoi,
  ingressi, disimpegni, ripostigli, lavanderie dentro l'unita'. Superfici in m2 interi.
- Altezza media utile (cm): media delle altezze pesata sulle superfici utili di principali e accessori diretti;
  un locale senza "h" prende l'altezza del corpo di fabbrica in cui sta (dirlo all'utente).
- Giardino/cortile = il totale delle pertinenze scoperte calcolato da DOCFA (poligono F).

## Unita' confinanti: accostare le schede prima di tutto
`rilievo docfa-accosta A.dxf B.dxf --dx <m>`: con le schede DXF (metri) di due unita' che si toccano, segnala i
muri di una che cadono dentro i locali dell'altra. Le planimetrie che non si incastrano vengono respinte (D002).
Quadro D (relazione tecnica): formato breve voluto dall'utente, es. "PRATICA CILA N. 137 PROT. 15003 DEL
12/05/2023 AMPLIAMENTO" (titolo edilizio + causale); non aggiungere altro se non lo chiede.
DOCFA gira solo su Windows: per "farla tutta" serve il PDF della pratica esportato da DOCFA (come in D001),
che si completa e si reimporta; da zero mancano identificativi, intestati e dati dell'unita' soppressa.

## Errore IGE_IMAGE_IS_LOCKED all'associazione della planimetria
Cause, in ordine di frequenza: (1) il file e' ancora aperto in AutoCAD o in anteprima in Esplora risorse;
(2) e' un DWG/DXF troppo recente: DOCFA vuole **DXF 2000** (i DWG non permettono il layer DOCFA_POLIGONI);
(3) Windows 64 bit: copiare `ADINIT.DAT` da `DOCFA\PGM` in `C:\Windows\SysWOW64` (32 bit: `System32`) e
riavviare DOCFA. Il riquadro deve avere il vertice in basso a sinistra in 0,0 e 1 unita' = 1 m.
Si consegna il DXF R2000 gia' pronto (ezdxf: nuovo documento R2000 e copia delle entita'), con i poligoni come
polilinee chiuse sul layer DOCFA_POLIGONI spento.

## "Archivio DXF non conforme"
DOCFA legge i DXF partendo dal suo modello ufficiale (R12, AC1009: `rilievo/dati/docfa_modelli/`, dal sito
dell'Agenzia). Un DXF 2000 scritto da ezdxf e' stato rifiutato (sub 8 Platania, 23/12/2026); anche i nomi di layer
con spazi ("SF - MURI") non sono validi in R12. Soluzione: `rilievo.docfa_dxf_r12.scheda_r12(src, out, poligoni)`
copia il modello ufficiale e aggiunge linee e testi sul layer 0 e i poligoni come POLYLINE chiuse sul layer
DOCFA_POLIGONI spento. In alternativa, da AutoCAD: "Salva con nome" > DXF AutoCAD R12/LT2 o 2000, file chiuso.

## Farla "tutta io": dal PDF esportato
L'utente compila in DOCFA i quadri che ha davanti (B, U, D, dichiarante), poi esporta il documento
(NCVnnn.PDF, n = numero della variazione in basso a destra). Io aggiungo planimetria, poligoni e Mod. 1N,
controllo tutto (`rilievo docfa-controlla`) e rimando il PDF da reimportare. Senza l'esportazione non si parte:
i dati d'archivio (intestati, classamento) stanno in DOCFA.
Tracciati ufficiali (DocumentiAttuali, DatiMetrici, DettaglioPoligoniNTF) scaricabili dal sito dell'Agenzia.
Ricetta completa e trappole (immagine nera senza /Filter, poligoni DPR 138, C/2 con tettoia): lezione D003.

## Unita' F/2 recuperata: scheda ed elaborato pronti da associare
Pianta = stato di PROGETTO (com'e' dopo i lavori). Dal DWG si tengono muri, aperture, confini e scritte; si
tolgono quote, retini, linee di sezione e impianti (fossa). Scheda A4 1:200 con `scheda_r12` (poligoni A
principali, B accessori diretti, F cortile) ed elaborato A4 1:500 (perimetri e numero del sub). Nord preso dal
simbolo della tavola (attenzione: puo' non essere in alto). Superficie catastale gruppo T: A + 50% B + 10% F.
