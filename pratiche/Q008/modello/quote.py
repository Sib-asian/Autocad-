# Q008 - catastale 1970 a 1:100 (1 px = 1,27 cm), ruotato di 0,95 gradi; coordinate sulla scansione raddrizzata.
# I tre vani: contorno automatico. W.C., cucina e corridoio: lati letti a mano (segni delle porte nel disegno).
CROP = (650, 1250); WH = (1150, 830); ANGOLO = -0.95
MURI = "hv"
CHIUDI = 3
CONTORNI = [(450, 250), (850, 250), (850, 600, "b")]  # "b": porta nell'angolo, vano rettangolo intero
Q = [
 # w.c. 2,10 x 1,56
 (238, 490, 403, 490), (388, 473, 388, 596),
 # cucina a L
 (410, 490, 596, 490), (410, 597, 668, 597), (426, 472, 426, 611), (655, 528, 655, 611),
 (580, 472, 580, 528), (596, 542, 668, 542),
 # corridoio a L
 (168, 172, 326, 172), (311, 157, 311, 387), (326, 402, 665, 402), (650, 387, 650, 487),
 (239, 444, 607, 444), (182, 157, 182, 288), (254, 288, 254, 459), (168, 273, 239, 273),
]
TOTALI = []
CLIP = (20, 20, 1120, 800)
