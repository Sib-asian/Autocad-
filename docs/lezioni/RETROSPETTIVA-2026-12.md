# Revisione generale (dicembre 2026): cosa insegnano R001, C001-C005, T001, Q001-Q010

Letta da ingegnere: non i singoli errori (sono nelle lezioni), ma gli schemi che si ripetono e il rimedio di metodo.

## Gli schemi d'errore
| Schema | Dove e' successo | Perche' | Rimedio di metodo (vale per ogni lavoro) |
|---|---|---|---|
| Consegnare prima di vedere il risultato come lo vede l'utente | R001 (prospetti), C001 (scritte), Q001-Q010 (quote) | Mi fidavo dei numeri del programma o di un'anteprima piccola | Si guarda SEMPRE il prodotto finale ingrandito, nel formato in cui l'utente lo apre (AutoCAD a sfondo nero, PDF a 1:100, Word stampato). Il controllo automatico aiuta ma non sostituisce lo sguardo |
| Correggere solo il caso segnalato | Q007-Q010 ("anche su altre piante hai fatto questo errore") | Correzione locale invece che di causa | Un errore segnalato = si cerca la causa e si ricontrolla TUTTO il lotto (tutte le tavole, tutte le planimetrie, tutti i documenti) prima di rispondere |
| Lasciare all'utente cio' che avevo gia' | T001 ("dovevi darmi tutto compilato") | Dati in schemi precedenti, DWG, prospetti non sfruttati | Prima di scrivere "da compilare" si cercano i dati in tutti i file della pratica; resta vuoto solo cio' che si compila a mano (firme, cancelleria) |
| Ipotesi di comodo presentate come fatti | C001/C002 (cm invece di m), R001 (sporti, coppi), T001 ("conforme" copiato) | Default del programma o dell'esempio | Le preferenze dell'utente diventano default del programma; cio' che non e' dato non si inventa; cio' che si deduce si dice in una riga |
| Euristiche fragili sui disegni | C003 (pixel ondulati), Q003-Q010 (contorni nelle porte) | Algoritmo "furbo" senza verifica | Metodo deterministico (assi a mano, porte chiuse a mano, CANCELLA) + disegno di controllo; l'euristica propone, l'ingegnere verifica |
| Correzioni che rompono altro | Q003 (scala tagliata via dal rettangolo inscritto), C005 | Regola nuova provata su un solo caso | Ogni regola nuova si riprova su tutte le pratiche precedenti dello stesso tipo e si confronta |

## Controlli diventati automatici
- `rilievo quota-pdf`: oltre al PDF scrive `anteprime/<nome>_controllo.png` con i contorni dei vani, i lati sotto
  70 cm numerati in rosso (porte/finestre prese per stanza?) e i numeri che toccano qualcosa; li elenca a schermo.
- `rilievo controlla-doc`: campi vuoti oltre a quelli del modulo, parole rimaste dall'esempio, doppi spazi nuovi.
- `rilievo assi`: lati sotto 9 cm (moncherini). `rilievo genera`: report di verifica (scritte, catene, prospetti).

## Cosa resta da fare (prossime pratiche)
- Planimetrie DOCFA dal nostro DWG (formato e stile del catasto).
- Riconoscimento automatico delle porte nei catastali (oggi si chiudono a mano con PORTE).

## Aggiunta 10/12: parti dell'unita' escluse per ipotesi
- C006: una striscia dentro il contorno dell'unita' (corridoio con scala privata) esclusa come "vano scala
  condominiale". Si disegna tutto quello che il contorno dell'unita' racchiude; escludere solo se il catastale
  lo separa davvero, e dirlo chiaramente nella consegna.

## Aggiunta 11/12: buchi nei dati riempiti con scelte mie (T002)
| Schema | Dove | Rimedio |
|---|---|---|
| Un dato manca e lo "scelgo" io invece di chiederlo | T002: pendenza +2,90 (era 3,20), Nord ("prospetto sud") | Si cerca in TUTTI i file; se non c'e', si chiede subito, nella prima consegna, invece di inventare |
| Correggo una misura data dal cliente perche' "sarebbe meglio" | T002: piastra 25x25 -> 30x30 | Le misure dello schizzo/esempio/esecutivi non si cambiano; il dubbio si dice in una riga, decide l'utente |
| Aggiungo elementi che nessuno ha chiesto | T002: gronda e pluviale | Si disegna solo cio' che ha una fonte; le aggiunte si propongono a parole |

**Controllo automatico**: `rilievo fonti pratiche/<P>/modello/fonti.yaml`. Ogni dato della tavola ha la sua
fonte (esecutivi, esempio, schizzo, utente, catastale...). Blocca: fonte "scelta/ipotesi/proposta", fonti
in conflitto non decise dall'utente; elenca i dati mancanti da chiedere. Si compila mentre si legge il
materiale e si lancia prima di ogni consegna di una tavola composta.
