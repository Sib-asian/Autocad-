# Perizia giurata per condono (Sicilia: art. 17 L.R. 4/2003, art. 28 L.R. 16/2016) - controlli

Da usare quando l'utente porta uno schema di perizia da adattare (pratica T001). Lo schema e' quasi sempre
copiato da un'altra pratica: il rischio principale sono i pezzi rimasti dell'altro caso.

## Coerenza interna (errori trovati nello schema T001)
- Un solo tecnico in tutto il testo: chi firma la perizia, chi giura nel verbale, chi firma le tavole.
- Stessa destinazione d'uso in perizia, istanza, tavole e catasto (es. "deposito attrezzi" contro "civile
  abitazione").
- Un'unica epoca dell'abuso, uguale a Mod. 47/85 e atto notorio; per la L. 47/85 opere ultimate entro il
  1/10/1983. Se l'epoca dichiarata e' molto antica (prima del 1967 fuori dal centro abitato) va chiesto al
  tecnico se l'opera e' gia' legittima senza condono.
- Descrizione dell'immobile uguale alle tavole: elevazioni, copertura (falde o terrazzo), superfici, volume.
- Identificativi catastali uguali a visura e tavole (foglio, particella, subalterno), indirizzo esatto.
- Date in ordine: sopralluogo, dichiarazioni, firma della perizia, verbale di giuramento (dopo la firma).
- Rimandi interni giusti (es. "punto 19" che doveva essere il 15); niente frasi incollate o troncate.
- "L. 47/85" e' legge nazionale (non "L.R."); "concessione" o "permesso di costruire in sanatoria": uno solo.

## Da verificare con documenti (non si inventa)
- Numero e data dell'istanza, oblazione calcolata e versata, oneri, tipologia d'abuso coerente con l'uso.
- Vincoli (paesaggistico, idrogeologico PAI, sismico, fasce di rispetto) e zona urbanistica.
- Idoneita' statica, scarichi, requisiti igienico-sanitari: chi li ha firmati e quando; servono anche per un
  deposito solo se pertinenti (es. W.C. e scarico).
- Elenco degli allegati: tavole, foto, visure, planimetrie, ricevute.

## Come si modifica il documento senza cambiarne il formato
- Il .doc si corregge "sul posto" con LibreOffice via UNO (`/usr/bin/python3` con `uno`): ricerca e sostituzione
  esatta, si salva con il filtro "MS Word 97". Ogni sostituzione deve trovare il testo una volta sola (contarla).
- Se il testo sostitutivo contiene quello cercato, non ripetere la ricerca (si inserirebbe due volte).
- Non sostituire a cavallo di un pezzo in grassetto: il grassetto si sposta; fermare la ricerca prima.
- Controllo: conversione in PDF di originale e copia, stesse pagine e stessi caratteri, confronto a vista.
- Il documento contiene dati personali: resta in `pratiche/*/input|output` (fuori dal repository).
