# Q003-Q006: quotare tutti i vani sul PDF, pulito e professionale

Richiesta (04/12/2026): quattro planimetrie da quotare "il piu' possibile i vani", poi correzioni dell'utente:
"devi quotare tutto, anche i lati piu' corti" -> "i muri no, solo i vani: se un vano e' squadrato va quotato tutto"
-> "pulito e professionale, ci sono quote che si accavallano" -> "quote che si spezzano dove c'e' la porta: sbagliato".

## Errori e rimedi permanenti (rilievo/quote_pdf.py, configurazione CONTORNI)
| Errore | Causa | Rimedio |
|---|---|---|
| Solo larghezza e profondita' anche nei vani a L | Una quota orizzontale e una verticale per vano | `CONTORNI`: contorno di ogni vano, una quota per ogni lato; il rettangolo vero (4 angoli retti) resta a 2 quote |
| Quote dei muri e dei vani finestra | Il contorno entrava nei muri | Muri a due linee riempiti; via le sporgenze sottili (`APERTURA`) |
| Vani uniti attraverso le porte | Spazio libero continuo | `PORTE`: una linea (px) a meta' muro chiude ogni porta |
| Parete spezzata in due alla porta | Il contorno entra nella nicchia della porta | `_togli_nicchie` (nicchie fino a 60 cm fra lati allineati) e gradini fino a 20 cm spianati (porta vicino all'angolo) |
| Tagli obliqui finti sugli angoli (0.41, 0.51...) | Semplificazione del contorno con tolleranza in metri | Muri solo dritti (`MURI = "hv"`): contorno esatto a squadra (`_a_squadra`); `"t"` sul vano con muro inclinato |
| Numeri sovrapposti a muri, scritte, altre quote | Testo sempre a meta' linea | `_piazza`: per ogni numero prova posizioni lungo la linea, sopra/sotto, oltre gli estremi, e sposta un poco la linea nel vano; sceglie quella senza urti; controllo finale stampato ("N con il numero che tocca qualcosa") |
| Scritte a mano prese per muri | Tratti delle lettere lunghi | `LUNGHEZZA_MURO` piu' alto sulle scansioni a mano |
| Numeri troppo grandi | 2,5 mm a 1:100 | 1,8 mm a 1:100 (`TESTO_PT`) |

## Procedura
1. Un punto dentro ogni vano (`CONTORNI`), porte chiuse a meta' muro (`PORTE`), `MURI = "hv"` se i muri sono dritti.
2. Prima di quotare, disegnare i contorni sulla scansione e guardarli (un colore per vano).
3. `rilievo quota-pdf`; guardare la pagina 1:100 ingrandita; il controllo deve dare 0-1 urti, e quelli rimasti
   vanno guardati uno per uno.

## Q007-Q010 e richiamo dell'utente: "hai preso la linea della porta e l'hai considerata una stanza"
| Errore | Causa | Rimedio |
|---|---|---|
| Il vano entra nel vano di porte e finestre (fino alla linea del serramento) e ne escono quote finte (es. 0.58 x 1.19) | Dove il muro e' interrotto il contorno arriva alla linea sottile della porta/finestra | `togli_vani_porta`: rispetto al rettangolo piu' grande dentro il vano, le sporgenze profonde quanto un muro (`NICCHIA`, 45-60 cm) e larghe fino a 2 m si tolgono; `PORTE` sul filo interno del muro dove serve; flag `"b"` (rettangolo intero) per vani con porta nell'angolo o scala interna |
| Segni grafici presi per muri (tacche delle porte, linee di richiamo di "Balcone", frecce) | Linee lunghe attaccate ai muri | `CANCELLA`: linee da togliere prima di cercare i vani |
| Lato spezzato da uno scalino di 1-2 px | Contorno non a squadra dopo aver tolto le nicchie | `_a_squadra` raddrizza i lati quasi orizzontali/verticali |

Controllo obbligatorio prima di consegnare: disegno dei contorni sulla scansione con i lati corti (sotto 70 cm)
evidenziati e numerati; ognuno si guarda: e' una parete vera o il vano di una porta/finestra? Si controllano TUTTE
le planimetrie, non solo quella segnalata.
