"""Registro delle fonti dei dati di una tavola (lezione T002).

Ogni dato che finisce in una tavola deve venire da un file della pratica o dall'utente.
Il registro (YAML) elenca i dati; il controllo blocca la consegna se un dato e' stato
"scelto" da me, se manca la fonte, o se due fonti danno valori diversi senza che l'utente
abbia deciso. Gli elementi aggiunti (es. gronda) sono dati come gli altri: senza fonte, no.

Formato del registro:
    dati:
      - {nome: altezza lato P1-P3, valore: 3.20, fonte: utente}
      - {nome: piastra, valore: "250x250", fonte: esempio}
      - {nome: piastra, valore: "250x250", fonte: schizzo}
    mancanti:            # dati che servono e non ci sono: si chiedono, non si disegnano
      - Nord
"""
from __future__ import annotations

from pathlib import Path

import yaml

# fonti che NON sono fonti: un dato con una di queste va chiesto all'utente
FONTI_VIETATE = {"", "scelta", "mia", "scelta mia", "ipotesi", "proposta", "default", "dedotto"}


def controlla(registro: dict) -> list[str]:
    """Problemi del registro: dati senza fonte valida, conflitti tra fonti non risolti."""
    problemi: list[str] = []
    per_nome: dict[str, list[dict]] = {}
    for d in registro.get("dati") or []:
        nome = str(d.get("nome", "")).strip()
        fonte = str(d.get("fonte", "")).strip().lower()
        if not nome:
            problemi.append(f"dato senza nome: {d}")
            continue
        if fonte in FONTI_VIETATE:
            problemi.append(f"'{nome}' = {d.get('valore')!r} non viene da nessun file: chiedere all'utente, "
                            "non disegnarlo")
        per_nome.setdefault(nome, []).append(d)
    for nome, voci in per_nome.items():
        valori = {str(v.get("valore")) for v in voci}
        if len(valori) > 1 and not any(str(v.get("fonte", "")).lower() == "utente" for v in voci):
            elenco = ", ".join(f"{v.get('valore')} ({v.get('fonte')})" for v in voci)
            problemi.append(f"'{nome}': le fonti non coincidono [{elenco}]: chiedere all'utente quale vale")
    for m in registro.get("mancanti") or []:
        problemi.append(f"manca '{m}': va chiesto (nella tavola resta vuoto o con i puntini)")
    return problemi


def controlla_file(percorso: str | Path) -> list[str]:
    return controlla(yaml.safe_load(Path(percorso).read_text(encoding="utf-8")) or {})
