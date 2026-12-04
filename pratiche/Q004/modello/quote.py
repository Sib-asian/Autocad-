# Q004 - planimetria DOCFA (scala 1:200), linee sottili spezzate: si richiudono (CHIUDI)
CROP = (0, 0); WH = (1654, 2340); ANGOLO = 0.0
CHIUDI = 3
MURI = "hv"
SPESSORE_MURO = 0.55
# un punto dentro ogni vano (px dell'immagine)
CONTORNI = [
 (650, 1250), (870, 1110), (870, 1200), (830, 1300), (620, 1370), (895, 1410),
 (650, 1480), (775, 1520), (870, 1500), (765, 1300),
]
# porte chiuse con una linea (px): ogni vano diventa uno spazio chiuso
PORTE = [
 (742, 1247, 742, 1281), (700, 1330, 700, 1361), (703, 1400, 737, 1400), (792, 1236, 792, 1266),
 (792, 1372, 792, 1402), (862, 1362, 862, 1392), (765, 1466, 783, 1466), (792, 1432, 792, 1462),
 (745, 1150, 791, 1150),
]
# linee di richiamo delle scritte "Balcone"/"Veranda" e freccia dell'ingresso: entrano nei vani, non sono muri
CANCELLA = [(515, 1251, 594, 1251), (515, 1491, 594, 1491), (918, 1231, 985, 1231), (918, 1316, 985, 1316),
            (918, 1459, 985, 1459), (866, 1070, 866, 1099)]
Q = []
TOTALI = []
CLIP = (500, 1040, 1010, 1640)
