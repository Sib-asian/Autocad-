"""Lettura delle schede TerMus (relazione ex Legge 10) e controlli di plausibilita'.

- `schede_vano(pdf)`: per ogni scheda "Vano" nome, superficie, volume ed elementi disperdenti
  (muri, finestre, porte, solai) con scheda di riferimento (MR1, FN3, ...) e superficie.
- `totali(vani)`: somme per scheda (es. MR2 = tramezzi contati sui due lati) e conteggio di
  finestre e porte per tipo: le quantita' interne di un computo metrico.
- `strati(pdf)`: strati delle schede dei componenti opachi (descrizione, spessore, lambda).
- `controlla_lambda(strati)`: segnala conducibilita' troppo basse per il materiale dichiarato
  (es. "polistirene" con lambda 0,022, argilla espansa con 0,030): sono errori frequenti che
  rendono impossibile rispettare la relazione con il materiale scritto.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

SCHEDA = re.compile(r"(MR|FN|PR|SL|PV|CP)\d+")

# lambda minimo plausibile [W/mK] per famiglia di materiale (valori di catalogo correnti)
LAMBDA_MIN = [
    (r"polistirene espanso estruso|xps", 0.027),
    (r"polistirene|eps", 0.029),
    (r"argilla espansa", 0.07),
    (r"lana di roccia|lana minerale|lana di vetro", 0.031),
    (r"fibra di legno", 0.036),
    (r"sughero", 0.038),
    (r"laterizio|forato|poroton", 0.10),
    (r"intonaco|malta", 0.30),
]


def _righe(pagina) -> list[str]:
    return [x.strip() for x in pagina.get_text().split("\n")]


def schede_vano(pdf) -> list[dict]:
    import pymupdf
    doc = pymupdf.open(pdf) if isinstance(pdf, str) or hasattr(pdf, "__fspath__") else pdf
    out = []
    for p in doc:
        L = _righe(p)
        if "Vano:" not in L or "Superficie netta calpestabile" not in L:
            continue
        nome = L[L.index("Vano:") + 1]
        sup = float(L[L.index("Superficie netta calpestabile") + 1])
        vol = float(L[L.index("Volume netto") + 1]) if "Volume netto" in L else None
        el = []
        for k, t in enumerate(L):
            if not SCHEDA.fullmatch(t) or k + 2 >= len(L):
                continue
            try:
                area = float(L[k + 1])
            except ValueError:
                continue
            prima = " ".join(L[max(0, k - 4):k - 1]).lower()
            if L[k - 2] in ("Muro", "Finestra", "Porta"):
                tipo = L[k - 2]
            elif "super" in prima:
                tipo = "Solaio superiore"
            elif "infer" in prima or "pavimento" in prima:
                tipo = "Solaio inferiore"
            else:
                tipo = L[k - 2]
            el.append({"tipo": tipo, "codice": L[k - 1], "scheda": t, "area": area, "verso": L[k + 2]})
        out.append({"nome": nome, "superficie": sup, "volume": vol, "elementi": el})
    return out


def totali(vani: list[dict]) -> dict:
    area = defaultdict(float)
    pezzi = Counter()
    for v in vani:
        for e in v["elementi"]:
            area[e["scheda"]] += e["area"]
            if e["tipo"] in ("Finestra", "Porta"):
                pezzi[(e["scheda"], e["area"])] += 1
    return {
        "superficie": round(sum(v["superficie"] for v in vani), 2),
        "volume": round(sum(v["volume"] or 0 for v in vani), 2),
        "area": {k: round(x, 2) for k, x in sorted(area.items())},
        "pezzi": dict(sorted(pezzi.items())),
    }


def strati(pdf) -> list[dict]:
    import pymupdf
    doc = pymupdf.open(pdf) if isinstance(pdf, str) or hasattr(pdf, "__fspath__") else pdf
    out = []
    for p in doc:
        L = _righe(p)
        if "DESCRIZIONE STRATO" not in " ".join(L):
            continue
        m = re.search(r"Scheda: (\S+)", "\n".join(L))
        scheda = m.group(1) if m else "?"
        struttura = ""
        if "Descrizione Struttura:" in L:
            i0 = L.index("Descrizione Struttura:") + 1
            i1 = next((i for i in range(i0, len(L)) if L[i] in ("N.", "Dimensioni:")), i0)
            struttura = " ".join(L[i0:i1])
        k = 0
        while k < len(L):
            if L[k].isdigit() and k + 3 < len(L):
                j = k + 1
                desc = []
                while j < len(L) and not re.fullmatch(r"\d+", L[j]):
                    desc.append(L[j])
                    j += 1
                testo = " ".join(desc)
                if (j + 1 < len(L) and desc and int(L[k]) > 0 and re.search(r"[A-Za-z]", testo)
                        and not desc[0].startswith("Adduttanza")):
                    try:
                        s = float(L[j])
                        lam = float(L[j + 1])
                    except ValueError:
                        k += 1
                        continue
                    out.append({"scheda": scheda, "strato": int(L[k]), "descrizione": testo,
                                "spessore_mm": s, "lambda": lam, "struttura": struttura})
                    k = j + 2
                    continue
            k += 1
    return out


def controlla_lambda(lista: list[dict]) -> list[str]:
    avvisi = []
    for s in lista:
        d = s["descrizione"].lower()
        if re.search(r"coibent|isolant|pannell", d) and not any(re.search(p, d) for p, _ in LAMBDA_MIN):
            d = d + " " + s.get("struttura", "").lower()   # strato generico: vale il materiale della struttura
        for pat, minimo in LAMBDA_MIN:
            if re.search(pat, d):
                if 0 < s["lambda"] < minimo:
                    avvisi.append(f"{s['scheda']} strato {s['strato']}: '{s['descrizione']}' con lambda "
                                  f"{s['lambda']} W/mK: troppo basso per questo materiale (di solito >= {minimo})")
                break
    return avvisi
