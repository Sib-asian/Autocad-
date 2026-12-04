# Q003 - planimetria DOCFA (scala 1:200), tre piani. VANI: un punto (px dell'immagine) dentro ogni vano.
CROP = (0, 0); WH = (1654, 2340); ANGOLO = 0.0
MURI = "hv"
NICCHIA = 0.60  # nicchie delle porte fino a 60 cm (muri spessi)
CONTORNI = [
 # "b" = vano con la scala dentro: rettangolo da muro a muro (la scala non si quota)
 # piano seminterrato
 (170, 1010, "r"), (265, 985, "b"), (210, 1100, "b"), (180, 1220, "t"), (370, 1410),
 # piano terra
 (650, 900), (620, 1030), (760, 1020, "r"), (720, 1120, "b"), (700, 1270), 
 # piano primo
 (1110, 840), (1100, 925, "b"), (1230, 870, "b"), (1230, 1050), (1120, 990, "b"), (1200, 1190), (1200, 1240), (1180, 1350),
]
# porte chiuse con una linea (px): ogni vano diventa uno spazio chiuso
PORTE = [
 # seminterrato: passaggio fra vano in alto a destra e vano scala chiuso ai due fili; porta del secondo ingresso
 # e finestra del vano in alto a destra chiuse sul filo interno del muro
 (212, 1019, 248, 1019), (212, 1048, 248, 1048), (300, 1080, 300, 1148), (300, 982, 300, 1012),
 (703, 982, 745, 982),
 # piano terra: angolo della cucina, finestra del bagno a destra
 (581, 760, 581, 796), (565, 781, 596, 781), (804, 976, 804, 1014),
 # primo piano: finestre dei due bagni e del vano in basso, sul filo interno del muro di destra
 (1253, 1156, 1253, 1226), (1253, 1216, 1253, 1260), (1254, 1260, 1254, 1292),
]
# tacca della porta d'ingresso presa per muro
CANCELLA = [(779, 1528, 779, 1545), (781, 1176, 781, 1196)]
Q = []
TOTALI = []
CLIP = [(60, 940, 430, 1460), (540, 730, 1000, 1660), (1050, 730, 1510, 1570)]
