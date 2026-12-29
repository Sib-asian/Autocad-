# Rilievo → Tavole

Strumento per un tirocinante di ingegneria civile: dal sopralluogo (schizzo a mano, DWG, foto) alle tavole
tecniche (pianta, prospetti, sezioni) in DWG AutoCAD 2018 e PDF. Si risponde in italiano semplice.

- Procedura di lavoro: skill `rilievo` (`.claude/skills/rilievo/SKILL.md`).
- Si producono solo le tavole che l'utente chiede; di norma si consegna solo il DWG pulito (PDF solo su richiesta).
- Progetto e decisioni: `docs/superpowers/specs/2026-11-24-rilievo-tavole-design.md`.
- Ambiente: `pip install -e .[test]`; il DWG richiede ODA File Converter + `xvfb-run` (vedi README).
- Test: `pytest -q` (circa un minuto).
- Ogni dato non misurato va nel modello con `fonte: ipotesi`: esce in rosso nelle tavole e nel registro.
- Prima di ogni pratica leggere le lezioni in `docs/lezioni/` del tipo di lavoro (prospetti e sezioni: R001;
  piante da catastale e APE: C001-C008;
  completare tavole di un DWG esistente: T001, T002, T003 (layout attrezzature e sala); computo metrico: M001, M002 (estimativo con prezzario Sicilia), M004 (sanatoria con demolizione e ricostruzione); DOCFA: docs/guida/docfa.md e D001;
  quote sul PDF catastale: Q001, Q003; DOCFA respinta: D002; DOCFA completata dal PDF esportato: D003; integrazioni PdC/pratica edilizia: P001).
- Prima di ogni consegna: checklist della skill e `docs/lezioni/RETROSPETTIVA-2026-12.md` (schemi d'errore).
- Alla fine di ogni pratica, anche se è andata bene: lezione, test del caso reale, controllo automatico se
  possibile, procedura aggiornata (vedi `docs/lezioni/README.md`). Così ogni lavoro rende il successivo migliore.
