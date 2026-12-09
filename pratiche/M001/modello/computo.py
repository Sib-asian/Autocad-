"""M001 - computo metrico delle opere di completamento (edificio al rustico, 2 elevazioni + cantinato
+ sottotetto). Misure dal DWG di progetto (Tav. 2 a 1:100, Tav. 7 a 1:50) e dalle schede della
relazione ex Legge 10 (TerMus). L'intestazione con i dati del cliente sta in input/ (non pubblicato).

Uso:  python pratiche/M001/modello/computo.py  ->  pratiche/M001/output/computo_metrico_M001.xlsx
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from rilievo.computo import Capitolo, Computo, Infisso, Riga, Voce, scrivi_computo, scrivi_word  # noqa: E402

# ---------------------------------------------------------------- misure di base (metri)
L, B = 25.00, 17.70            # pianta (Tav. 2: 25,00 x 17,70)
H_PT, H_P1 = 4.26, 2.96        # interpiano piano terra e primo (Tav. 7, sez. A-A)
H_CANT = 3.26                  # interpiano cantinato
COP_L, COP_PROJ = 25.55, 9.20  # copertura: lunghezza e proiezione orizzontale di ciascuna falda
K35 = 1.0595                   # coefficiente di inclinazione falda al 35% = radice(1 + 0,35^2)
TIMPANO_H = 3.10               # altezza dei timpani E e O (8,85 x 0,35)
CORTILE = 24.14                # lunghezza delle pareti del cantinato sui cortili a N e S

# ---------------------------------------------------------------- infissi (dai prospetti)
# sigla, piano, prospetto, locale, tipo, L, H, n, requisito, rif L10, note
INF = [
    ("F1", "Primo", "N-S", "Letti (4 alloggi)", "Porta-finestra 2 ante", 1.50, 2.40, 4, "Uw ≤ 1,58", "FN3", ""),
    ("F2", "Primo", "E", "Letti lato est (all. 3 e 4)", "Porta-finestra 2 ante", 1.45, 2.40, 2, "Uw ≤ 1,58", "FN2", ""),
    ("F3", "Primo", "N", "Cucina-soggiorno all. 1", "Porta-finestra 2 ante", 2.70, 2.40, 1, "Uw ≤ 1,58", "FN5", ""),
    ("F4", "Primo", "S", "Cucine all. 2 e 4", "Porta-finestra 2 ante", 2.00, 2.40, 2, "Uw ≤ 1,58", "FN7 / FN5",
     "Misura dei prospetti (nella L.10 2,70 x 2,40)"),
    ("F5", "Primo", "N", "Cucina all. 3", "Finestra 2 ante", 3.00, 1.40, 1, "Uw ≤ 1,58", "FN1",
     "Misura dei prospetti (nella L.10 3,20 x 1,40)"),
    ("F6", "Primo", "N-S", "W.C. (4 alloggi)", "Finestra 1 anta (anta-ribalta)", 0.80, 1.40, 4, "Uw ≤ 1,58", "FN4",
     "Tutti e 4 come i prospetti (la L.10 ne riporta 2)"),
    ("F7", "Primo", "S", "Corridoio comune", "Finestra 2 ante", 1.30, 1.40, 1, "Uw ≤ 1,58", "FN6",
     "Misura dei prospetti (nella L.10 1,40 x 1,40)"),
    ("P1", "Primo", "N", "Ingresso corridoio comune (da scala esterna)", "Portoncino d'ingresso", 1.30, 2.40, 1,
     "U ≤ 1,66", "PR2", "Misura dei prospetti (nella L.10 circa 0,90 x 2,10)"),
    ("P2", "Primo", "-", "Ingressi alloggi dal corridoio", "Portoncino blindato", 0.90, 2.10, 4, "-", "(PR1)",
     "Proposta: nella relazione L.10 sono porte interne (PR1)"),
    ("P3", "Primo", "-", "Porte interne alloggi", "Porta interna in legno", 0.90, 2.10, 16, "-", "PR1",
     "4 per alloggio: letto, W.C., ripostiglio, lavanderia"),
    ("F8", "Terra", "N-S", "Deposito", "Finestra 2 ante", 2.00, 1.90, 4, "-", "-", "Locale non riscaldato"),
    ("F9", "Terra", "N-S", "Deposito", "Porta-finestra 2 ante", 2.00, 2.90, 3, "-", "-", "Locale non riscaldato"),
    ("F10", "Terra", "N", "Deposito (sotto il pianerottolo della scala)", "Porta-finestra 2 ante", 1.45, 2.90, 1,
     "-", "-", "Locale non riscaldato"),
    ("F11", "Terra", "O", "Deposito", "Finestra alta (davanzale a 2,50 m)", 3.90, 1.00, 1, "-", "-",
     "Locale non riscaldato"),
    ("P4", "Terra", "E", "Deposito", "Portone (apertura da 8,00 m in due portoni)", 4.00, 2.90, 2, "-", "-",
     "Tipo da confermare (sezionale o a battente)"),
    ("P5", "Terra", "-", "W.C. e ripostiglio del deposito", "Porta interna in legno", 0.80, 2.10, 2, "-", "-", ""),
    ("F12", "Sottotetto", "E-O", "Sottotetto non abitabile", "Finestra 2 ante", 3.90, 1.00, 2, "-", "-",
     "Locale non riscaldato"),
    ("P6", "Cantinato", "N-S", "Cantinato (sui cortili)", "Portone", 4.00, 2.50, 2, "-", "-", ""),
    ("P7", "Cantinato", "N-S", "Cantinato (sui cortili)", "Porta 2 ante", 1.40, 2.50, 2, "-", "-",
     "A nord il vano misura circa 1,45"),
]
I = {r[0]: r for r in INF}

# davanzali (finestre) e soglie (porte-finestre e porte su esterno): lunghezza = luce + 0,10
DAVANZALI = ["F5", "F6", "F7", "F8", "F11", "F12"]
SOGLIE = ["F1", "F2", "F3", "F4", "P1", "F9", "F10"]

# superfici dalle schede vano della relazione L.10 (somma di 27 vani, piano primo)
SUP_UTILE = 388.97          # superficie netta degli alloggi e del corridoio (= SL1 e SL2)
MR1, MR2, MR3 = 164.08, 665.32, 118.26   # muri esterni / tramezzi (due facce) / setti c.a. (due facce)
WC_PERIM, N_WC = 2 * (1.80 + 3.50), 4


def apri(sigla):
    s = I[sigla]
    return s[5], s[6], s[7]


def riga_apertura(sigla, n=None, segno=-1, prosp=""):
    lx, hx, nn = apri(sigla)
    nn = nn if n is None else n
    return Riga(f"a dedurre {sigla} {lx:.2f} x {hx:.2f}{' - ' + prosp if prosp else ''}".replace(".", ","),
                segno * nn, lx, None, hx)


def voci():
    cap = []

    # ---------------------------------------------------------------- A. opere provvisionali
    cap.append(Capitolo("A", "OPERE PROVVISIONALI", [
        Voce("A.01", "Ponteggio metallico di facciata",
             "Ponteggio metallico a tubi e giunti o a telai prefabbricati, conforme al D.Lgs. 81/2008 e al PiMUS, "
             "completo di parapetti, tavole fermapiede, mantovane, teli di protezione e messa a terra; compresi "
             "montaggio, noleggio per tutta la durata dei lavori di facciata e copertura, e smontaggio. Misurato in "
             "proiezione verticale di facciata, a 1,00 m dal muro, fino a 1,20 m oltre la gronda.",
             "m²", [
                 Riga("prospetti nord e sud: (25,00 + 2 x 1,00) x (7,22 + 1,20)", 2, 27.00, None, 8.42),
                 Riga("prospetti est e ovest: (17,70 + 2 x 1,00) x 8,42", 2, 19.70, None, 8.42),
                 Riga("timpani est e ovest (triangolo): 19,70 x 0,5 x 3,40", 2, 19.70, 0.5, 3.40),
             ]),
    ]))

    # ---------------------------------------------------------------- B. copertura
    falde = [Riga("falda nord: 25,55 x 9,20 x coeff. inclinazione 35%", 1, COP_L, COP_PROJ, K35),
             Riga("falda sud: 25,55 x 9,20 x coeff. inclinazione 35%", 1, COP_L, COP_PROJ, K35)]
    cap.append(Capitolo("B", "COPERTURA (solaio a falde in c.a. già realizzato, pendenza 35%)", [
        Voce("B.01", "Impermeabilizzazione del solaio di copertura",
             "Pulizia del piano di posa, mano di primer bituminoso e membrana impermeabilizzante "
             "bitume-polimero elastoplastomerica armata in poliestere, spessore 4 mm, flessibilità a freddo "
             "-20 °C, posata a fiamma con sormonti di 10 cm, risvolti sui bordi e sui camini. Il sottotetto non "
             "è riscaldato: secondo la relazione L.10 la copertura non richiede isolamento termico.",
             "m²", falde),
        Voce("B.02", "Listellatura porta-tegole in legno",
             "Listelli in abete impregnato in autoclave, sezione circa 4 x 4 cm, fissati al solaio con tasselli "
             "inox ad interasse secondo il passo delle tegole (circa 33-34 cm), con controlistelli per la "
             "ventilazione sotto il manto.",
             "m²", [Riga(r.descr, r.par, r.lung, r.larg, r.h) for r in falde]),
        Voce("B.03", "Manto di copertura in tegole portoghesi",
             "Manto in tegole portoghesi in laterizio (Tabella dei colori di progetto: 'tetto con tegole "
             "portoghesi'), circa 13-14 pezzi/m², agganciate ai listelli con ganci in acciaio inox e fissate a "
             "punti con schiuma poliuretanica nella fascia di gronda e lungo i bordi; compresi pezzi speciali, "
             "tegole di bordo e sfridi.",
             "m²", [Riga(r.descr, r.par, r.lung, r.larg, r.h) for r in falde]),
        Voce("B.04", "Colmo ventilato",
             "Colmo con coppi o tegole di colmo in laterizio dello stesso tipo del manto, posati su elemento "
             "sottocolmo aerato in alluminio/polimero con guarnizioni laterali, e reggicolmo metallici.",
             "m", [Riga("linea di colmo", 1, COP_L)]),
        Voce("B.05", "Canali di gronda",
             "Canali di gronda in lamiera di alluminio preverniciato colore grigio, spessore 8/10, sviluppo "
             "33 cm, con cicogne di sostegno ogni 50 cm, testate, bocchettoni e giunti sigillati.",
             "m", [Riga("gronde lati nord e sud", 2, COP_L)]),
        Voce("B.06", "Pluviali", "Pluviali in alluminio preverniciato grigio, diametro 100 mm, con collari a "
             "muro, curve e raccordo al pozzetto a terra. Numero di pluviali proposto: 6 (uno ogni 8-9 m di "
             "gronda), da coordinare con la rete di scarico delle acque bianche.",
             "m", [Riga("6 pluviali da 7,50 m (da gronda +7,22 a terra)", 6, 7.50)], proposta=True),
        Voce("B.07", "Scossaline sui bordi delle falde (timpani)",
             "Scossaline in lamiera di alluminio preverniciato grigio, spessore 8/10, sviluppo 33 cm, a "
             "protezione dei bordi inclinati delle falde sui timpani est e ovest, fissate con viti inox e "
             "sigillate.",
             "m", [Riga("4 bordi inclinati: 9,20 x coeff. 35%", 4, COP_PROJ, None, K35)]),
        Voce("B.08", "Linea vita sulla copertura",
             "Sistema di ancoraggio permanente anticaduta conforme a UNI EN 795 e UNI 11578 (obbligatorio in "
             "Sicilia per le coperture nuove: D.A. 5 settembre 2012 sulle cadute dall'alto): linea flessibile "
             "in fune inox sul colmo con ancoraggi di estremita' e intermedi fissati al solaio in c.a., "
             "assorbitore di energia, cartello e fascicolo con elaborato tecnico della copertura, collaudo.",
             "m", [Riga("linea sul colmo", 1, COP_L)]),
        Voce("B.09", "Passaggi in copertura per sfiati e tubazioni",
             "Tegole di aerazione/passaggio in laterizio con raccordo a tenuta per le ventilazioni primarie "
             "delle colonne di scarico e per i passaggi dell'impianto fotovoltaico.",
             "cad", [Riga("una per alloggio + una per l'impianto fotovoltaico", 5)], proposta=True),
    ]))

    # ---------------------------------------------------------------- C. facciate
    capp = [
        Riga("piano primo, prospetti nord e sud: 25,00 x 2,96", 2, L, None, H_P1),
        Riga("piano primo, prospetti est e ovest: 17,70 x 2,96", 2, B, None, H_P1),
    ]
    for s in ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "P1"]:
        capp.append(riga_apertura(s))
    risvolti = []
    for s in ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "P1"]:
        lx, hx, n = apri(s)
        risvolti.append(Riga(f"{s}: spalle 2 x {hx:.2f} + architrave {lx:.2f}".replace(".", ","), n,
                             round(2 * hx + lx, 2)))
    into = [
        Riga("piano terra, prospetti nord e sud: 25,00 x 4,26", 2, L, None, H_PT),
        Riga("piano terra, prospetti est e ovest: 17,70 x 4,26", 2, B, None, H_PT),
        Riga("timpani del sottotetto est e ovest: 17,70 x 0,5 x 3,10", 2, B, 0.5, TIMPANO_H),
        Riga("pareti del cantinato sui cortili nord e sud: 24,14 x 3,26", 2, CORTILE, None, H_CANT),
        riga_apertura("F9", prosp="vani > 4 m²"),
        riga_apertura("F10", prosp="vano > 4 m²"),
        riga_apertura("P4", prosp="portoni est"),
        riga_apertura("P6", prosp="portoni cantinato"),
        Riga("riquadrature vani dedotti F9: (2 x 2,90 + 2,00) x 0,30", 3, 7.80, None, 0.30),
        Riga("riquadrature vano dedotto F10: (2 x 2,90 + 1,45) x 0,30", 1, 7.25, None, 0.30),
        Riga("riquadrature portoni P4: (2 x 2,90 + 4,00) x 0,30", 2, 9.80, None, 0.30),
        Riga("riquadrature portoni P6: (2 x 2,50 + 4,00) x 0,30", 2, 9.00, None, 0.30),
    ]
    cap.append(Capitolo("C", "FACCIATE: CAPPOTTO, INTONACI E FINITURE ESTERNE", [
        Voce("C.01", "Isolamento termico a cappotto del piano primo (muro MR1 della relazione L.10)",
             "Sistema a cappotto ETICS certificato (ETA, UNI EN 13499/13500) sulle pareti esterne del piano "
             "primo riscaldato, sopra la muratura in blocchi P600 30x25x25: profilo di partenza in alluminio, "
             "collante-rasante minerale, pannelli in EPS con grafite (polistirene grigio) per cappotto, "
             "UNI EN 13163, spessore 5 cm, lambda ≤ 0,031 W/mK (resistenza R ≥ 1,61 m²K/W, maggiore di "
             "quella della scheda MR1, R 1,36: la parete rispetta la relazione L.10 con margine), tasselli "
             "ad espansione a taglio termico (circa 6/m²), rasatura armata con rete in fibra di vetro "
             "alcali-resistente da 160 g/m², paraspigoli e gocciolatoi in PVC con rete, primer e finitura a "
             "spessore silossanica 1,2-1,5 mm nei colori della Tabella dei colori (2 azzurro cielo splendente, "
             "3 rosa del tramonto, dove indicato nei prospetti). Non usare EPS bianco da 3 cm: non raggiunge "
             "la resistenza della relazione.",
             "m²", capp),
        Voce("C.02", "Risvolti del cappotto su spalle e architravi",
             "Risvolto dell'isolamento su spalle e cielini dei vani finestra del piano primo con pannelli dello "
             "stesso materiale di spessore 2 cm (dove il telaio lo consente), compresi paraspigoli con rete e gocciolatoio "
             "sull'architrave, rasatura armata e finitura come la facciata.",
             "m", risvolti),
        Voce("C.03", "Intonaco esterno tradizionale (piano terra, timpani, pareti del cantinato sui cortili)",
             "Intonaco civile per esterni su muratura e su c.a. (sul c.a. previo rinzaffo con malta "
             "aggrappante): rinzaffo, arriccio in malta di calce e cemento (spessore complessivo circa 2 cm, "
             "come strato esterno della scheda MR1) e strato di finitura fine, con paraspigoli zincati e "
             "rete porta-intonaco nei punti di contatto tra materiali diversi. Misurato vuoto per pieno, "
             "deducendo i vani di superficie maggiore di 4 m² e aggiungendo le loro riquadrature.",
             "m²", into),
        Voce("C.04", "Finitura delle facciate intonacate",
             "Primer fissativo e rivestimento a spessore silossanico (o tonachino ai silicati), granulometria "
             "1,2 mm, nei colori della Tabella dei colori di progetto. Stesse superfici della voce C.03.",
             "m²", [Riga(r.descr, r.par, r.lung, r.larg, r.h) for r in into]),
        Voce("C.05", "Intonaco e pittura di intradossi di balconi e cornicione",
             "Intonaco civile con malta di calce e cemento su c.a. previo rinzaffo aggrappante, e pittura "
             "silossanica per esterni bianca, sugli intradossi dei balconi, del pianerottolo della scala "
             "esterna e del cornicione (solaio del sottotetto sporgente).",
             "m²", [
                 Riga("balconi lato sud: 9,85 x 1,30", 2, 9.85, None, 1.30),
                 Riga("balcone lato nord (ovest): 9,35 x 1,30", 1, 9.35, None, 1.30),
                 Riga("pianerottolo scala esterna nord: 2,60 x 2,00", 1, 2.60, None, 2.00),
                 Riga("balcone lato nord (est): 4,10 x 1,30", 1, 4.10, None, 1.30),
                 Riga("balcone lato est: 10,50 x 2,50", 1, 10.50, None, 2.50),
                 Riga("cornicione lati nord e sud: 25,50 x 0,50", 2, 25.50, None, 0.50),
                 Riga("cornicione lati est e ovest: 17,70 x 0,25", 2, B, None, 0.25),
             ]),
        Voce("C.06", "Frontalini di balconi e cornicione (colore 1 grigio)",
             "Intonaco su c.a. e pittura silossanica colore grigio (Tabella dei colori: frontalini 1) sulle "
             "fasce frontali dei balconi (spessore circa 0,25 m) e del cornicione (circa 0,26 m), compreso "
             "gocciolatoio.",
             "m²", [
                 Riga("balconi sud: 9,85 + 2 x 1,30", 2, 12.45, None, 0.25),
                 Riga("balcone nord (ovest): 9,35 + 1,30", 1, 10.65, None, 0.25),
                 Riga("pianerottolo scala nord: 2,60 + 0,70", 1, 3.30, None, 0.25),
                 Riga("balcone nord (est): 4,10 + 2 x 1,30", 1, 6.70, None, 0.25),
                 Riga("balcone est: 10,50 + 2 x 2,50", 1, 15.50, None, 0.25),
                 Riga("cornicione: 2 x 25,50 + 2 x 18,70", 1, 88.40, None, 0.26),
             ]),
        Voce("C.07", "Davanzali in pietra",
             "Davanzali in pietra lavica dell'Etna (o marmo, a scelta della D.L.) spessore 3 cm, levigati, con "
             "gocciolatoio e pendenza verso l'esterno, profondità pari al muro finito (circa 0,38-0,40 m al "
             "piano primo con cappotto da 5 cm) più 3 cm di sporgenza, lunghezza = luce del vano + 0,10 m; posati su "
             "malta con taglio termico sotto il davanzale al piano primo.",
             "m", [Riga(f"{s} - {I[s][4]} luce {I[s][5]:.2f}".replace(".", ","), I[s][7], round(I[s][5] + 0.10, 2))
                   for s in DAVANZALI], proposta=True),
        Voce("C.08", "Soglie in pietra",
             "Soglie in pietra lavica dell'Etna (o marmo, a scelta della D.L.) spessore 3 cm per porte-finestre "
             "e portoncini, con battuta per l'infisso, lunghezza = luce del vano + 0,10 m, profondità pari al "
             "muro finito.",
             "m", [Riga(f"{s} - {I[s][4]} luce {I[s][5]:.2f}".replace(".", ","), I[s][7], round(I[s][5] + 0.10, 2))
                   for s in SOGLIE], proposta=True),
        Voce("C.09", "Ringhiere dei balconi e della scala esterna (colore bianco sporco)",
             "Ringhiere in ferro zincato a caldo e verniciato a polveri colore bianco sporco (Tabella dei "
             "colori), a bacchette verticali come nei prospetti, altezza 1,00 m dal piano finito, luce tra gli "
             "elementi non superiore a 10 cm, fissate al frontalino con piastre e tasselli chimici; compresa "
             "la ringhiera della rampa della scala esterna nord.",
             "m", [
                 Riga("balconi sud: 9,85 + 2 x 1,30", 2, 12.45),
                 Riga("balcone nord (ovest): 9,35 + 1,30", 1, 10.65),
                 Riga("pianerottolo scala nord: 2,60 + 0,70", 1, 3.30),
                 Riga("balcone nord (est): 4,10 + 2 x 1,30", 1, 6.70),
                 Riga("balcone est: 10,50 + 2 x 2,50", 1, 15.50),
                 Riga("rampa scala esterna nord: radice(6,00² + 4,26²)", 1, 7.36),
             ]),
        Voce("C.10", "Impermeabilizzazione e pavimento dei balconi",
             "Massetto delle pendenze (min. 1,5%) verso i bocchettoni/doccioni, impermeabilizzazione cementizia "
             "bicomponente elastica armata con rete e bandelle sugli angoli e sotto la soglia, pavimento in gres "
             "porcellanato per esterni antigelivo e antiscivolo (R11) posato con adesivo C2S1, zoccolino "
             "battiscopa e doccioni/bocchettoni di scarico.",
             "m²", [
                 Riga("balconi lato sud: 9,85 x 1,30", 2, 9.85, None, 1.30),
                 Riga("balcone lato nord (ovest): 9,35 x 1,30", 1, 9.35, None, 1.30),
                 Riga("pianerottolo scala esterna nord: 2,60 x 2,00", 1, 2.60, None, 2.00),
                 Riga("balcone lato nord (est): 4,10 x 1,30", 1, 4.10, None, 1.30),
                 Riga("balcone lato est: 10,50 x 2,50", 1, 10.50, None, 2.50),
             ]),
        Voce("C.11", "Parapetti dei cortili del cantinato e ringhiere delle rampe",
             "Ringhiere in ferro zincato e verniciato bianco sporco come la voce C.09, altezza 1,00 m, sul "
             "bordo dei cortili nord e sud del cantinato e sul lato libero delle 4 rampe che scendono al "
             "cantinato (misure lette sui prospetti, da verificare).",
             "m", [
                 Riga("bordo dei cortili nord e sud: (24,14 - 2 x 1,20 di attacco delle rampe)", 2, 21.74),
                 Riga("4 rampe: radice(5,00² + 3,26²)", 4, 5.97),
             ]),
        Voce("C.12", "Rivestimento delle scale esterne",
             "Pedate (sp. 3 cm, con toro) e alzate (sp. 2 cm) in pietra lavica dell'Etna bocciardata "
             "antiscivolo, posate su malta, compresi pianerottoli e zoccolino. Numero dei gradini ricavato "
             "dalle altezze di progetto (alzata circa 17-19 cm), da verificare sulle scale realizzate.",
             "m", [
                 Riga("scala nord al piano primo: 24 gradini x larghezza 1,20", 24, 1.20),
                 Riga("4 rampe dei cortili del cantinato: 18 gradini x 1,20", 4 * 18, 1.20),
             ], proposta=True),
    ]))

    # ---------------------------------------------------------------- D. infissi
    def rig(sigle):
        out = []
        for s in sigle:
            r = I[s]
            out.append(Riga(f"{s} - {r[4]} - {r[3]} ({r[1].lower()}, prosp. {r[2]})", r[7], r[5], None, r[6]))
        return out
    cap.append(Capitolo("D", "INFISSI E PORTE", [
        Voce("D.01", "Serramenti in alluminio a taglio termico del piano primo (alloggi e corridoio)",
             "Finestre e porte-finestre in alluminio a taglio termico colore grigio (Tabella dei colori: "
             "infissi in alluminio colore grigio), a due ante o ad un'anta come nell'abaco, con vetrocamera "
             "basso-emissiva (la relazione L.10 indica vetrocamera a due intercapedini), Ug ≤ 1,4 W/m²K e "
             "trasmittanza del serramento Uw ≤ 1,58 W/m²K per TUTTI i serramenti (il valore più severo delle "
             "schede FN1-FN7, così ogni infisso è almeno buono come nella relazione L.10 qualunque sia la "
             "misura), fattore solare circa 0,67; vetri stratificati di sicurezza nelle "
             "porte-finestre; guarnizioni, ferramenta, controtelaio coibentato e posa a regola d'arte con "
             "nastri sigillanti (posa qualificata UNI 11673). Il fornitore deve consegnare la dichiarazione "
             "di prestazione con il valore Uw di ogni tipo.",
             "m²", rig(["F1", "F2", "F3", "F4", "F5", "F6", "F7"])),
        Voce("D.02", "Serramenti in alluminio dei locali non riscaldati (deposito e sottotetto)",
             "Finestre e porte-finestre in alluminio colore grigio della stessa serie estetica del piano primo, "
             "con vetrocamera e vetri stratificati di sicurezza nelle porte-finestre; ferramenta, controtelai e "
             "posa.",
             "m²", rig(["F8", "F9", "F10", "F11", "F12"])),
        Voce("D.03", "Portoncino d'ingresso al corridoio comune (scheda PR2)",
             "Portoncino d'ingresso dall'esterno al corridoio comune del piano primo, con trasmittanza "
             "U ≤ 1,66 W/m²K (scheda PR2), serratura di sicurezza, maniglione e chiudiporta, finitura "
             "coordinata con gli infissi.",
             "m²", rig(["P1"])),
        Voce("D.04", "Portoncini blindati d'ingresso agli alloggi",
             "Portoncini blindati classe 3 (UNI EN 1627), struttura in acciaio, pannelli di rivestimento, "
             "serratura a cilindro europeo, guarnizioni e soglia mobile; nella relazione L.10 sono considerati "
             "porte interne (il corridoio è riscaldato).",
             "cad", [Riga("P2 - ingressi dei 4 alloggi dal corridoio", 4)], proposta=True),
        Voce("D.05", "Porte interne in legno",
             "Porte interne ad un'anta in legno (scheda PR1: porta in legno di abete), telaio e coprifili, "
             "cerniere, serratura e maniglia; misure da adattare ai vani (0,80-0,90 x 2,10 m).",
             "cad", [Riga("P3 - piano primo, 4 per alloggio", 16), Riga("P5 - piano terra, W.C. e ripostiglio", 2)]),
        Voce("D.06", "Portoni del deposito e del cantinato",
             "Portoni in acciaio zincato e verniciato colore grigio (sezionali coibentati o a battente, a scelta "
             "della D.L.), con serratura e, dove serve, porta pedonale incorporata; porte metalliche a due ante "
             "per il cantinato.",
             "m²", rig(["P4", "P6", "P7"])),
    ]))

    # ---------------------------------------------------------------- E. interni piano primo
    cap.append(Capitolo("E", "OPERE INTERNE DEL PIANO PRIMO (4 alloggi e corridoio comune)", [
        Voce("E.01", "Tramezzi in laterizio forato da 8 cm (scheda MR2)",
             "Tramezzi interni in mattoni forati di laterizio 25 x 8 x 25 cm legati con malta bastarda, compresi "
             "architravi dei vani porta e ammorsature. Superficie dalle schede vano della relazione L.10 (somma "
             "delle pareti MR2, contate da entrambi i lati, divisa per due); al netto delle porte. Da "
             "eseguire solo dove non già realizzati.",
             "m²", [Riga("superficie pareti MR2 (665,32 m² sui due lati) / 2", 0.5, MR2)]),
        Voce("E.02", "Controparete isolante sui setti in c.a. tra gli alloggi (scheda MR3)",
             "Pannelli in polistirene espanso estruso XPS spessore 2 cm (senza pelle, superficie ruvida per "
             "l'intonaco) incollati e tassellati sui setti in c.a. da 20 cm che separano gli alloggi, su "
             "entrambe le facce, con rete porta-intonaco. Superficie dalle schede MR3 della relazione L.10.",
             "m²", [Riga("superficie pareti MR3 (due facce)", 1, MR3)]),
        Voce("E.03", "Intonaco civile interno a base di calce e gesso",
             "Intonaco premiscelato a base di calce e gesso per interni, spessore 1,5-2 cm sulle pareti esterne "
             "e sui setti (schede MR1 e MR3), circa 1 cm sui tramezzi (scheda MR2), con paraspigoli zincati, "
             "rasato a finire; compresi i soffitti.",
             "m²", [
                 Riga("faccia interna dei muri esterni (MR1)", 1, MR1),
                 Riga("tramezzi, due facce (MR2)", 1, MR2),
                 Riga("setti tra gli alloggi, sopra la controparete (MR3)", 1, MR3),
                 Riga("soffitti di alloggi e corridoio", 1, SUP_UTILE),
             ]),
        Voce("E.04", "Tinteggiatura interna",
             "Fissativo e due mani di idropittura traspirante lavabile bianca su pareti e soffitti intonacati.",
             "m²", [
                 Riga("pareti e soffitti come voce E.03", 1, MR1 + MR2 + MR3 + SUP_UTILE),
                 Riga("a dedurre pareti dei W.C. rivestite (voce E.11)", -N_WC, WC_PERIM, None, 2.20),
             ]),
        Voce("E.05", "Sottofondo isolante in argilla espansa sul solaio verso il deposito (scheda SL2)",
             "Strato di argilla espansa LECA spessore 5 cm sul solaio del piano primo (verso il deposito non "
             "riscaldato), livellato e consolidato, per il passaggio degli impianti. L'isolamento che la "
             "relazione L.10 attribuisce a questo strato è integrato dal cappotto sotto il solaio, nel "
             "deposito (voce F.03): così l'altezza netta degli alloggi (2,70 m) non cambia.",
             "m²", [Riga("superficie netta del piano primo (schede vano L.10)", 1, SUP_UTILE)]),
        Voce("E.06", "Materassino anticalpestio CALPESTOP LECA 3 mm (scheda SL2)",
             "Materassino acustico anticalpestio spessore 3 mm con sormonti nastrati e fascia perimetrale "
             "desolidarizzante su tutte le pareti.",
             "m²", [Riga("superficie netta del piano primo", 1, SUP_UTILE)]),
        Voce("E.07", "Massetto LECAMIX FACILE spessore 5 cm (scheda SL2)",
             "Massetto alleggerito premiscelato LECAMIX FACILE spessore 5 cm, con rete elettrosaldata se "
             "richiesta dal produttore, staggiato e frattazzato, pronto per la posa del pavimento.",
             "m²", [Riga("superficie netta del piano primo", 1, SUP_UTILE)]),
        Voce("E.08", "Pavimento in gres porcellanato",
             "Pavimento in piastrelle di gres porcellanato di prima scelta (spessore circa 10 mm come scheda "
             "SL2), formato e colore a scelta della D.L., posato con adesivo cementizio C2 e fugato.",
             "m²", [Riga("superficie netta del piano primo", 1, SUP_UTILE)]),
        Voce("E.09", "Battiscopa",
             "Battiscopa in gres coordinato al pavimento, altezza 8 cm, posato con adesivo.",
             "m", [
                 Riga("sviluppo pareti: (164,08 + 665,32 + 118,26) m² / 2,70 m", 1, round((MR1 + MR2 + MR3) / 2.70, 2)),
                 Riga("a dedurre W.C. rivestiti", -N_WC, WC_PERIM),
             ]),
        Voce("E.10", "Rivestimento delle cucine (parete attrezzata)",
             "Rivestimento in piastrelle di ceramica sulla parete attrezzata delle cucine, altezza 1,60 m, "
             "lunghezza circa 3,00 m per alloggio.",
             "m²", [Riga("4 cucine: 3,00 x 1,60", 4, 3.00, None, 1.60)], proposta=True),
        Voce("E.11", "Rivestimento dei W.C.",
             "Rivestimento in piastrelle di ceramica smaltata posate con adesivo C2 su tutte le pareti dei W.C., "
             "altezza 2,20 m, con profili angolari.",
             "m²", [
                 Riga("4 W.C. (1,80 x 3,50 con antibagno): perimetro 10,60 x 2,20", N_WC, WC_PERIM, None, 2.20),
                 Riga("a dedurre porte 0,90 x 2,10", -N_WC, 0.90, None, 2.10),
             ], proposta=True),
    ]))

    # ---------------------------------------------------------------- F. solaio del sottotetto
    cap.append(Capitolo("F", "ISOLAMENTO DEI SOLAI (verso sottotetto e deposito non riscaldati)", [
        Voce("F.01", "Isolamento del solaio del sottotetto con pannelli in EPS con grafite 6 cm",
             "Pannelli in EPS con grafite UNI EN 13163, lambda ≤ 0,031 W/mK, spessore 6 cm (R ≥ 1,94 m²K/W), "
             "posati a giunti sfalsati sull'estradosso del solaio tra gli alloggi e il sottotetto, con telo "
             "in polietilene sopra i pannelli. Sostituisce lo strato di argilla espansa della relazione L.10 "
             "(lì R 1,667 con lambda 0,030, valore che l'argilla espansa reale non raggiunge): il solaio "
             "isola più di quanto calcolato nella relazione.",
             "m²", [Riga("superficie sopra gli alloggi e il corridoio (schede vano L.10)", 1, SUP_UTILE)]),
        Voce("F.02", "Massetto LECAMIX FACILE spessore 5 cm sul solaio del sottotetto",
             "Come voce E.07, gettato sopra i pannelli della voce F.01 (massetto galleggiante) per renderli "
             "calpestabili. Il pavimento del sottotetto non è previsto.",
             "m²", [Riga("superficie sopra gli alloggi e il corridoio", 1, SUP_UTILE)]),
        Voce("F.03", "Cappotto all'intradosso del solaio tra deposito e alloggi (EPS con grafite 4 cm)",
             "Sul soffitto del deposito (sotto gli alloggi): pannelli in EPS con grafite UNI EN 13163, lambda "
             "≤ 0,031 W/mK, spessore 4 cm (R ≥ 1,29 m²K/W), incollati e tassellati, rasatura armata con rete "
             "in fibra di vetro e finitura pronta per la tinteggiatura (voce G.03). Con l'argilla espansa "
             "reale della voce E.05 (circa 0,55 m²K/W) la resistenza totale è circa 1,84 m²K/W, maggiore di "
             "quella della relazione L.10 (1,667): la verifica del solaio è rispettata.",
             "m²", [Riga("soffitto del deposito 24,40 x 17,10", 1, 24.40, 17.10)]),
    ]))

    # ---------------------------------------------------------------- G. deposito e cantinato
    DEP = (24.40, 17.10)       # vano netto del deposito e del cantinato (25,00 x 17,70 meno i muri)
    PER = 2 * (DEP[0] + DEP[1])
    g02 = [Riga("deposito, pareti: perimetro 83,00 x 4,00", 1, PER, None, 4.00),
                 riga_apertura("F9", prosp="vani > 4 m²"),
                 riga_apertura("F10"),
                 riga_apertura("P4"),
                 Riga("deposito, 5 pilastri interni: 4 x 0,40 x 4,00", 5, 1.60, None, 4.00),
                 Riga("cantinato, pareti: perimetro 83,00 x 3,00", 1, PER, None, 3.00),
                 riga_apertura("P6"),
                 Riga("cantinato, 5 pilastri interni: 4 x 0,40 x 3,00", 5, 1.60, None, 3.00),
                 Riga("cantinato, soffitto", 1, DEP[0], DEP[1])]
    cap.append(Capitolo("G", "PIANO TERRA (DEPOSITO) E CANTINATO", [
        Voce("G.01", "Tramezzi del W.C. e del ripostiglio del deposito",
             "Tramezzi in laterizio forato da 8 cm come voce E.01, fino al solaio (h 4,00 m), per W.C., "
             "antibagno e ripostiglio indicati nella pianta del piano terra.",
             "m²", [Riga("sviluppo circa 10,76 m (pianta piano terra) x 4,00", 1, 10.76, None, 4.00)],
             proposta=True),
        Voce("G.02", "Intonaco interno di deposito e cantinato",
             "Intonaco civile per interni con malta di calce e cemento (rinzaffo aggrappante sul c.a.), "
             "su pareti, pilastri e soffitti.",
             "m²", g02, proposta=True),
        Voce("G.03", "Tinteggiatura di deposito e cantinato",
             "Fissativo e due mani di idropittura traspirante bianca sulle superfici della voce G.02.",
             "m²", [Riga(r.descr, r.par, r.lung, r.larg, r.h) for r in g02]
                   + [Riga("deposito, soffitto (sulla rasatura della voce F.03)", 1, DEP[0], DEP[1])], proposta=True),
        Voce("G.04", "Massetto e pavimento di deposito e cantinato",
             "Massetto in sabbia e cemento spessore 5-6 cm con rete elettrosaldata e pavimento in gres "
             "porcellanato per uso commerciale/industriale (o pavimento in calcestruzzo con spolvero al "
             "quarzo, a scelta della D.L.), compreso battiscopa.",
             "m²", [Riga("deposito", 1, DEP[0], DEP[1]), Riga("cantinato", 1, DEP[0], DEP[1])], proposta=True),
        Voce("G.05", "Rivestimento del W.C. del deposito",
             "Rivestimento in piastrelle di ceramica, altezza 2,20 m, come voce E.11.",
             "m²", [Riga("W.C. 1,68 x 1,70: perimetro 6,76 x 2,20", 1, 6.76, None, 2.20),
                    Riga("a dedurre porta 0,80 x 2,10", -1, 0.80, None, 2.10)], proposta=True),
    ]))

    # ---------------------------------------------------------------- H. sistemazioni esterne
    cap.append(Capitolo("H", "SISTEMAZIONI ESTERNE", [
        Voce("H.01", "Pavimentazione dell'area a parcheggio (Tav. 2)",
             "Scavo di sbancamento per 30 cm, sottofondo in misto granulare stabilizzato compattato "
             "(sp. 25 cm), pavimentazione in masselli autobloccanti di calcestruzzo sp. 8 cm su letto di "
             "sabbia (o conglomerato bituminoso binder + tappetino, a scelta della D.L.), cordoli e pendenze "
             "verso le caditoie. Superficie della verifica parcheggi della Tav. 2.",
             "m²", [Riga("28,00 x 4,95", 1, 28.00, None, 4.95), Riga("13,20 x 9,00", 1, 13.20, None, 9.00),
                    Riga("16,00 x 5,00", 1, 16.00, None, 5.00)], proposta=True),
        Voce("H.02", "Marciapiedi sui lati est e ovest",
             "Pavimento in pietra lavica o gres per esterni antiscivolo su massetto delle pendenze, sulle "
             "solette che coprono le intercapedini a est (2,45 m) e a ovest (1,30 m) (Tav. 7, sezione A-A).",
             "m²", [Riga("lato ovest: 17,70 x 1,30", 1, B, None, 1.30),
                    Riga("lato est: 17,70 x 2,45", 1, B, None, 2.45)], proposta=True),
        Voce("H.03", "Reti esterne di scarico e allacci",
             "Rete delle acque nere e delle acque bianche (pluviali, caditoie) in PVC SN8, pozzetti "
             "d'ispezione e sifone tipo Firenze, allaccio alla fognatura comunale e all'acquedotto, "
             "predisposizione degli allacci elettrici e del contatore gas/acqua secondo gli enti gestori "
             "(oneri degli enti esclusi).",
             "a corpo", [Riga("intero edificio", 1)]),
    ]))

    # ---------------------------------------------------------------- I. impianti
    cap.append(Capitolo("I", "IMPIANTI (con progetto e dichiarazione di conformità DM 37/2008)", [
        Voce("I.01", "Impianto elettrico degli alloggi",
             "Impianto elettrico sottotraccia conforme alla norma CEI 64-8 (livello 1 di prestazione, "
             "dotazioni minime di punti luce, prese e circuiti in base alla superficie dell'alloggio), quadro "
             "d'appartamento con differenziali e magnetotermici, linee dal contatore, impianto di terra "
             "collegato al dispersore, predisposizione per piano cottura a induzione e per la pompa di calore.",
             "cad", [Riga("4 alloggi", 4)]),
        Voce("I.02", "Impianto elettrico delle parti comuni, del deposito e del cantinato",
             "Illuminazione del corridoio comune, della scala esterna e delle parti esterne con crepuscolare, "
             "lampade di emergenza, impianto del deposito e del cantinato con quadro dedicato, "
             "dispersore di terra e collegamenti equipotenziali, vano contatori.",
             "a corpo", [Riga("intero edificio", 1)]),
        Voce("I.03", "Impianto idrico-sanitario e di scarico degli alloggi",
             "Distribuzione acqua fredda e calda in multistrato coibentato con collettore e valvole d'arresto "
             "per W.C., cucina e lavanderia; scarichi in polipropilene/PE silenziato fino alle colonne, colonne "
             "con ventilazione primaria in copertura, attacchi lavatrice e lavastoviglie.",
             "cad", [Riga("4 alloggi", 4)]),
        Voce("I.04", "Apparecchi sanitari degli alloggi",
             "Per ogni alloggio: vaso e bidet sospesi o a terra in vitreous-china con cassetta a doppio "
             "scarico, lavabo nel bagno e nell'antibagno, piatto doccia 80 x 100 con box, rubinetterie "
             "monocomando; lavatoio nella lavanderia.",
             "cad", [Riga("4 alloggi", 4)], proposta=True),
        Voce("I.05", "W.C. del deposito: impianto e sanitari",
             "Impianto idrico e di scarico, vaso, lavabo e rubinetterie per il W.C. del piano terra.",
             "a corpo", [Riga("1 W.C.", 1)], proposta=True),
        Voce("I.06", "Generatore di calore a pompa di calore (relazione L.10)",
             "Pompa di calore aria-acqua IMMERGAS Magis PRO 8 kW (o equivalente di pari COP 4,08), unità "
             "esterna su staffe o basamento antivibrante, collegamenti idraulici ed elettrici, vaso di "
             "espansione, defangatore, messa in servizio.",
             "cad", [Riga("come relazione L.10 (vedi nota sugli alloggi)", 1)]),
        Voce("I.07", "Radiatori",
             "Radiatori in alluminio (potenza nominale di riferimento 1.500 W come relazione L.10, da "
             "dimensionare locale per locale sul carico termico delle schede vano), con valvola "
             "termostatica, detentore e valvolina di sfogo; scaldasalviette nei W.C.",
             "cad", [Riga("letti 6, soggiorni 3, cucine 4, corridoio 1", 14),
                     Riga("scaldasalviette nei W.C.", 4)], proposta=True),
        Voce("I.08", "Distribuzione dell'impianto termico e contabilizzazione",
             "Tubazioni in multistrato coibentato (DPR 412/93) dal generatore ai collettori di alloggio e ai "
             "radiatori, cassette collettori, contatori di calore per ogni alloggio (relazione L.10: "
             "contabilizzazione diretta con contatori di calore), cronotermostato per alloggio.",
             "a corpo", [Riga("intero edificio", 1)]),
        Voce("I.09", "Produzione di acqua calda sanitaria",
             "Scaldacqua a pompa di calore da 100 litri per ogni alloggio, classe energetica A+, installato "
             "nella lavanderia, con collegamenti idraulici ed elettrici e scarico della condensa. La relazione "
             "L.10 non progetta l'acqua calda (impianto 'fittizio'): soluzione scelta per il computo.",
             "cad", [Riga("4 alloggi", 4)], proposta=True),
        Voce("I.10", "Impianto fotovoltaico 9 kW (relazione L.10)",
             "Impianto fotovoltaico connesso alla rete, moduli in silicio monocristallino integrati sulla "
             "falda sud (inclinazione 35%), potenza 9,00 kWp (obbligo P = S/50 con S = 450 m²), inverter, "
             "quadri di campo e di protezione, strutture di fissaggio sulla copertura, pratica di "
             "connessione.",
             "kWp", [Riga("potenza di picco", 1, 9.00)]),
        Voce("I.11", "Citofono, TV e infrastruttura in fibra ottica",
             "Videocitofono con pulsantiera all'ingresso, impianto TV terrestre e satellitare centralizzato, "
             "infrastruttura fisica multiservizio passiva con punto di accesso per la fibra ottica "
             "(obbligatoria: art. 135-bis DPR 380/2001).",
             "a corpo", [Riga("intero edificio", 1)]),
        Voce("I.12", "Assistenze murarie agli impianti",
             "Tracce, fori, passaggi, ripristini e chiusure per tutti gli impianti, fissaggio delle cassette "
             "e dei collettori, trasporto e scarico dei materiali.",
             "a corpo", [Riga("intero edificio", 1)]),
    ]))

    # ---------------------------------------------------------------- L. varie
    cap.append(Capitolo("L", "VARIE", [
        Voce("L.01", "Pulizia finale e smaltimento dei rifiuti",
             "Pulizia generale di fine lavori (vetri, pavimenti, aree esterne) e conferimento dei rifiuti di "
             "cantiere a impianto autorizzato, con formulari.",
             "a corpo", [Riga("intero cantiere", 1)]),
    ]))
    return cap


def abaco():
    return [Infisso(*r) for r in INF]


NOTE = [
    ("Fonti delle misure", "Misure lette sul DWG di progetto: Tav. 2 (piante, prospetti e sezioni a 1:100) e "
     "Tav. 7 (sezione A-A a 1:50: interpiani 3,26 - 4,26 - 2,96 m, solai 0,26 m, falde al 35%). Superfici "
     "interne di muri, tramezzi, setti e pavimenti dalle 27 schede vano della relazione ex Legge 10 (TerMus). "
     "Stratigrafie e trasmittanze dalle schede MR1, MR2, MR3, SL1, SL2, FN1-FN7, PR1, PR2."),
    ("Criteri di misura", "Intonaci esterni vuoto per pieno, deducendo i vani maggiori di 4 m² e "
     "computando le loro riquadrature. Cappotto al netto di tutti i vani, con i risvolti a parte (voce C.02). "
     "Copertura misurata in falda (proiezione orizzontale x 1,0595 per la pendenza del 35%)."),
    ("Prima dell'ordine", "Il fabbricato è al rustico: tutte le misure di infissi, davanzali, soglie e "
     "ringhiere vanno verificate sui vani murari reali prima degli ordini."),
    ("Infissi: misure dei prospetti", "In 5 punti la relazione L.10 ha misure diverse dai prospetti (cucina "
     "all. 2 2,70 x 2,40 invece di 2,00; cucina all. 3 3,20 invece di 3,00; corridoio 1,40 invece di 1,30; "
     "ingresso comune 0,90 x 2,10 invece di 1,30 x 2,40) e non riporta le finestre dei W.C. degli alloggi 3 e "
     "4. Scelta: si seguono i prospetti, cioè il progetto approvato e i vani già costruiti. La superficie "
     "vetrata totale è praticamente la stessa (+0,14 m²) e tutti i serramenti hanno Uw ≤ 1,58, il valore "
     "più severo delle schede: la prestazione della relazione è rispettata."),
    ("Cappotto", "La scheda MR1 indica 'polistirene' 3 cm con lambda 0,022, valore che il polistirene non "
     "raggiunge. Scelta: EPS con grafite 5 cm (lambda 0,031, R 1,61 contro 1,36 della relazione): materiale "
     "comune e certificato per cappotto, la parete isola più del calcolo."),
    ("Argilla espansa dei solai", "Le schede SL1 e SL2 danno all'argilla espansa lambda 0,030, mentre quella "
     "reale è circa 0,09. Scelta: sul solaio del sottotetto EPS con grafite 6 cm al posto dell'argilla "
     "(voce F.01); sul solaio verso il deposito l'argilla resta per gli impianti e si aggiunge un cappotto "
     "di 4 cm sul soffitto del deposito (voce F.03), senza ridurre l'altezza degli alloggi. Entrambi i solai "
     "isolano più del calcolo."),
    ("Relazione L.10 a fine lavori", "Le tre scelte migliorano tutte le prestazioni della relazione. A fine "
     "lavori la relazione aggiornata e l'APE si fanno con questi strati e con le misure reali degli infissi."),
    ("Proposte (in giallo)", "Voci o dati non indicati negli elaborati: numero dei pluviali, materiale di "
     "davanzali e soglie, portoncini blindati, altezze dei rivestimenti di W.C. e cucine. Da confermare."),
    ("Impianto termico", "La relazione L.10 calcola l'edificio come una sola unità, con una pompa di calore "
     "da 8 kW e 'nessun sistema di regolazione', ma gli alloggi sono 4. Scelta: si tiene l'impianto della "
     "relazione (una pompa di calore centralizzata, voce I.06) con contabilizzazione del calore per ogni "
     "alloggio (voce I.08) e valvole termostatiche su ogni radiatore (voce I.07), obbligatorie quando un "
     "impianto centralizzato serve più unità."),
    ("Acqua calda sanitaria", "Nella relazione L.10 l'impianto dell'acqua calda è 'fittizio', cioè non "
     "progettato. Scelta: uno scaldacqua a pompa di calore da 100 litri per alloggio (voce I.09), "
     "indipendente dal riscaldamento e semplice da contabilizzare."),
    ("Obblighi inclusi", "Linea vita in copertura (normativa regionale siciliana sulle cadute dall'alto), "
     "fotovoltaico 9 kWp (relazione L.10), infrastruttura in fibra ottica (art. 135-bis DPR 380/2001), "
     "dichiarazioni di conformità degli impianti (DM 37/2008)."),
    ("Esclusi dal computo", "Arredi ed elettrodomestici; oneri degli enti per gli allacci; progettazione degli "
     "impianti, direzione lavori, sicurezza (PSC) e pratiche; recinzione (già esistente); oscuranti e "
     "zanzariere (non previsti nei prospetti); finiture della scala interna tra cantinato e piano terra, se "
     "presente (non leggibile con certezza dalle tavole)."),
]


def main() -> int:
    base = QUI.parent
    ints = json.loads((base / "input" / "intestazione.json").read_text(encoding="utf-8"))
    c = Computo(ints["titolo"], [tuple(x) for x in ints["righe"]], voci(), abaco(), NOTE)
    out = base / "output" / "computo_metrico_M001.xlsx"
    scrivi_computo(c, out)
    scrivi_word(c, out.with_suffix(".docx"))
    print(out, out.with_suffix(".docx"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
