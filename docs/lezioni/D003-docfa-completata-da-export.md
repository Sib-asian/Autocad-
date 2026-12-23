# D003 - DOCFA completata a partire dal PDF esportato dall'utente (C/2 con tettoia)

Pratica: variazione per ampliamento e ristrutturazione, un sub soppresso e uno costituito (C/2 deposito
con tettoia). L'utente ha compilato in DOCFA 4 i quadri B, U, D e il dichiarante, poi ha esportato il PDF;
io ho aggiunto 1N parte I e II, dati metrici, planimetria e poligoni.

## Cosa e' successo
1. L'utente non capiva "esporta la pratica": serve dirlo a passi (File > Chiudi, poi File > Esporta,
   tipo Variazione, numero della pratica, Desktop). "Esporta" e' grigio finche' la pratica e' aperta.
2. Il PDF esportato a meta' ha solo NCVnnn.DAT con i record A, C, L, M (1 pagina).
3. Prima prova di scheda: immagine tutta nera. `update_stream(..., compress=False)` toglie /Filter:
   dopo va rimesso `/CCITTFaxDecode` (D001 lo faceva, io l'avevo dimenticato).
4. `rilievo docfa-controlla` si fermava sui C/2: leggeva il quadro U come se fosse un'abitazione (gruppo R).
5. Il controllo "poligoni sul disegno" dava errore con i poligoni tagliati come vuole il DPR 138/98
   (i bordi stanno dentro i muri, non sulle linee).

6. Prima consegna: l'utente l'ha importata ma la scheda non c'era (Plan. e Polig. vuoti in "Gestione
   Elaborati Grafici"). Nel record area dei poligoni (14..AR) avevo scritto la scala '002' invece di '200'
   (colonne 38-40). Inoltre le annotazioni ATT/NMV fatte con `add_text_annot` si portavano dietro due
   annotazioni Popup che DOCFA non scrive mai.

7. Seconda consegna: ancora nessuna scheda. La vera causa: DOCFA lega la scheda all'unita' con il numero
   della planimetria (lo stesso del file Nxxxxxxx.001) scritto nel record C dell'unita' costituita o
   variata, colonne 221-227, seguito da '0'. Nel PDF esportato prima della scheda quel campo e' a zero.
   Trovato confrontando campo per campo tre PDF prodotti da DOCFA (NCV151, NCV008, NCV009).

8. Terza prova: la scheda risulta (Plan. "Si'", A4 1:200) ma poligoni "--" e "An attempt to open a file
   failed, it may not exist in the provided path" aprendo la scheda. Il formato dei poligoni e' identico a
   quello di DOCFA (controllato riga per riga); sospetto: la pratica 157 non e' stata cancellata prima di
   reimportare e DOCFA tiene il percorso del DXF associato a mano in precedenza (file poi cancellato).
   Regola: prima di reimportare si CANCELLA la pratica con lo stesso numero; come ripiego si associa in
   DOCFA la scheda DXF R12 (modello ufficiale) e si disegnano li' i poligoni.

## Rimedi (nel programma)
- `legame_schede` in `rilievo docfa-controlla`: ogni scheda citata da un record C, ogni unita' C/V con
  il suo numero di planimetria; ERRORE altrimenti.
- Regola: prima di dire "importabile", confrontare OGNI campo dei record con un PDF prodotto da DOCFA con
  la stessa struttura (stesso numero di unita' e schede), non solo i campi che si pensa di aver toccato.
- `rilievo docfa-controlla` segnala ERRORE se la scala del record area non e' quella della scheda.
- Le annotazioni dei file di scambio si scrivono come oggetti grezzi uguali a quelli di DOCFA
  (`/Type /Annot /Subtype /Text /Contents /T /NM /Name /Note /F 28 /Rect`), mai con `add_text_annot`.
- `docfa_pdf.dati_unita` riconosce i dati metrici dei gruppi R, P, T; il quadro U dei C non si legge come
  pertinenze di un'abitazione; `superficie_catastale_t` (gruppo T: A 100%, B 50%, C 25%, D/E/F 10%).
- Controllo poligoni: va bene se a spostamento nullo il poligono dista in media al massimo 0,25 m dalle
  linee (muri tagliati); errore solo se e' lontano E uno spostamento lo rimette sulle linee (caso D001).

## Metodo (da ripetere)
- Record mancanti (N/P 1N parte I, U H/I/L 1N parte II, NMV, ATT) presi da una DOCFA dello stesso
  fabbricato gia' fatta (stesso Ufficio): stessi dati del fabbricato, niente di inventato. Si cambiano solo
  progressivo, numero unita' nel quadro U, sub, superfici, altezze e osservazioni.
- Contatori del quadro B: 1N parte I = 1, 1N parte II = 1, planimetrie = 1; elaborato solo se c'e' in atti.
- Poligoni DPR 138/98: muri perimetrali fino a 50 cm, muri in comune con altre unita' al 50% fino a 25 cm.
  Qui 78,30 m2 contro 92,87 m2 della faccia esterna (la collega aveva messo 92: troppo).
- Tettoia aperta di un C/2 = poligono D (10%), nel 1N parte II nel campo portico/terrazzo coperto.
- Altezza media pesata sui vani: un vano con soffitto inclinato vale la media di Hmin e Hmax.
- La pagina della scheda si fa con l'intestazione della stessa Ufficio (cambiando solo subalterno e scala
  con i caratteri presi dalla stessa intestazione) e il disegno dal DXF alla scala dichiarata.
- Prima di consegnare: `rilievo docfa-controlla` a 0 errori, controllo campo per campo del quadro B,
  pagina renderizzata e immagine dei poligoni colorati mandata all'utente.
