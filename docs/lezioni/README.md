# Lezioni dalle pratiche reali

Ogni pratica insegna qualcosa. Qui si raccolgono gli errori fatti e i rimedi, perché non si ripetano.
Prima di iniziare una pratica si leggono tutte le lezioni del tipo di lavoro richiesto.

| Pratica | Lavoro | Lezione |
|---|---|---|
| R001 | prospetti e sezioni da pianta DWG + altezze | [R001-errori-da-non-ripetere.md](R001-errori-da-non-ripetere.md) |
| C001 | pianta da planimetria catastale (PDF) per APE | [C001-pianta-catastale-per-ape.md](C001-pianta-catastale-per-ape.md) |
| C002 | appartamento da catastale storto per APE (solo disegno) | [C002-appartamento-catastale-per-ape.md](C002-appartamento-catastale-per-ape.md) |
| C003 | catastale con muri inclinati per APE (assi a mano) | [C003-catastale-muri-inclinati-per-ape.md](C003-catastale-muri-inclinati-per-ape.md) |
| C004 | catastale ortogonale per APE con `rilievo assi` | [C004-catastale-ortogonale-assi.md](C004-catastale-ortogonale-assi.md) |
| C005 | appartamento stretto per APE; vani e facce dei tramezzi | [C005-catastale-appartamento-stretto.md](C005-catastale-appartamento-stretto.md) |
| C006 | Appartamento + garage in un DWG per APE: facce esterne con spessore per lato, pilastri, piu' piante | `C006-appartamento-e-garage-un-dwg.md` |
| C007 | Casa su due piani per APE: porte disegnate e chiuse (`aperture_chiuse`), stesso ingombro ai piani | `C007-due-piani-porte-chiuse.md` |
| D001 | PDF DOCFA di divisione: poligoni spostati di 2 m, W1022, Nord e sub mancanti (`rilievo docfa-controlla`) | `D001-docfa-divisione-pdf.md` |
| D003 | DOCFA completata dal PDF esportato: 1N, dati metrici, scheda e poligoni DPR 138 per un C/2 con tettoia | `D003-docfa-completata-da-export.md` |
| P001 | integrazioni chieste dal Comune per un PdC in sanatoria: affidamento, spettanze (All. A L.R. 23/2021), igienico-sanitaria, conformita' urbanistica, antimafia | `P001-integrazioni-pdc-sanatoria.md` |
| Q001 | quote disegnate sul PDF della planimetria catastale (+ pagina a 1:100) | [Q001-quote-su-pdf-catastale.md](Q001-quote-su-pdf-catastale.md) |
| Q003 | tutti i lati di tutti i vani, senza sovrapposizioni ne' pareti spezzate dalle porte | [Q003-quote-vani-pulite.md](Q003-quote-vani-pulite.md) |
| M001 | computo metrico delle opere di completamento da DWG + relazione L.10 | [M001-computo-metrico-completamento.md](M001-computo-metrico-completamento.md) |
| M004 | computo per PdC in sanatoria: demolizione, telaio in c.a., finiture essenziali e scelte che contengono il costo | `M004-computo-sanatoria-demolizione-ricostruzione.md` |
| T001 | completare una tavola di un DWG esistente su una tavola d'esempio | [T001-completare-tavola-da-esempio.md](T001-completare-tavola-da-esempio.md) |

Revisione generale degli schemi d'errore: [RETROSPETTIVA-2026-12.md](RETROSPETTIVA-2026-12.md) (leggere sempre).

## Alla fine di ogni pratica (obbligatorio, anche se è andata bene)

1. **Lezione**: `docs/lezioni/<codice>-<argomento>.md` con la tabella errore / causa / rimedio permanente e le
   regole nuove. Una riga in più nella tabella qui sopra. Se non ci sono stati errori, si annota cosa ha funzionato
   e cosa ha chiesto l'utente (preferenze di disegno, formato di consegna).
2. **Test del caso reale**: in `tests/test_casi_reali.py`, con i dati del modello (`modello/rilievo.yaml`), mai con
   foto, DWG o PDF del cliente (il repository è pubblico). Il test pretende ciò che l'utente ha corretto.
3. **Controllo automatico**: se l'errore si può riconoscere da un programma, si aggiunge a `rilievo/verifica.py`
   (con un test che lo fa scattare) così vale per tutte le pratiche future.
4. **Procedura**: le regole nuove vanno nella skill `rilievo` (`.claude/skills/rilievo/SKILL.md`), sezione giusta.
5. **Suite completa** (`pytest -q`) verde, poi commit e push.

Un errore che l'utente ha dovuto segnalare due volte è un errore della procedura, non solo del disegno.
