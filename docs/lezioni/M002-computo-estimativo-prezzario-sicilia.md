# M002 - Computo metrico estimativo con il Prezzario Regione Sicilia 2024

**Richiesta**: appunti a mano (lavorazioni, metri, prezzi "di massima") + un secondo foglio con il quadro
economico; "bisogna raggiungere 75.000 euro", "usa il prezzario regionale siciliano 2024", PDF con misure e prezzi.

## Come si fa

| Passo | Come |
|---|---|
| Prezzario | XLS ufficiale dal sito della Regione (curl con il CA del proxy); colonne Codice, Descrizione, U.M., Prezzo |
| Scelta voci | cercare nel XLS per parole chiave; descrizione = testo della voce padre + sottovoce |
| Lavorazione senza voce | nuovo prezzo NP con analisi: materiali PR24_, manodopera RU24_M2/M3/M4, SG 15% + utile 10% |
| Controlli | `controlla()` (codici doppi, voci senza misure, NP diverso dalla sua analisi) e `verifica_prezzi()` contro il XLS: devono dare 0 errori |
| Uscite | `rilievo/stima.py`: Excel con formule (ricalcolo LibreOffice: 0 errori) e PDF A4 da HTML con Chromium |

## Regole nuove

- **Prezzi solo dal prezzario**: i prezzi degli appunti (50 €/m², 1000 € a porta...) servono solo a capire la
  lavorazione. Il prezzario 2024 include gia' spese generali 15% e utile 10% (cap. 26 sicurezza: solo SG).
- **Non si aggiustano misure o ipotesi per arrivare a una cifra obiettivo.** Si calcola con le misure del
  cliente e le ipotesi dichiarate, poi si dice di quanto si e' sopra o sotto e cosa si puo' togliere/aggiungere.
- **Ipotesi in giallo** (spessori dei muri, misure degli infissi, trabattello) e scritte nelle note con l'effetto
  sul totale (es. +10 cm di spessore sui muri perimetrali = +3.378 €).
- **Se due fogli del cliente danno misure diverse** (60+20 m contro 80+60 m) si usa il foglio principale e lo si
  dice nelle note.
- **Quadro economico**: sul compenso del tecnico va il contributo cassa 4% prima dell'IVA 22%, anche se negli
  appunti manca.
- Il XLS del prezzario contiene caratteri di controllo cp1252 (\x92 apostrofo, \x93/\x94 virgolette): si puliscono
  (`pulisci_testo`), altrimenti nel PDF escono quadratini.
- L'HTML del PDF deve avere `<!doctype html>`: senza, Chromium va in quirks mode e le tabelle non ereditano il
  corpo del testo (righe di misura enormi).
- Playwright per Python puo' mancare: `scrivi_pdf` usa Playwright per Node (preinstallato).

## Test

`tests/test_stima.py`: quantita' e importi, analisi NP (9,46 -> 11,97), quadro con cassa e IVA, controllo prezzi
contro un prezzario finto, testo pulito e doctype.
