# Q003 - planimetria DOCFA (scala 1:200), tre piani. VANI: un punto (px dell'immagine) dentro ogni vano.
CROP = (0, 0); WH = (1654, 2340); ANGOLO = 0.0
MURI = "hv"
CONTORNI = [
 # piano seminterrato
 (170, 1010, "r"), (265, 985), (210, 1100, "r"), (180, 1220, "t"), (370, 1410),
 # piano terra
 (650, 900), (620, 1030), (760, 1020, "r"), (720, 1120, "r"), (700, 1270), 
 # piano primo
 (1110, 840), (1100, 925), (1230, 870), (1230, 1050), (1120, 990, "r"), (1200, 1190), (1200, 1240), (1180, 1350),
]
# porte chiuse con una linea (px): ogni vano diventa uno spazio chiuso
PORTE = [(220, 1046, 247, 1046), (703, 982, 745, 982)]
Q = []
TOTALI = []
CLIP = [(60, 940, 430, 1460), (540, 730, 1000, 1660), (1050, 730, 1510, 1570)]
