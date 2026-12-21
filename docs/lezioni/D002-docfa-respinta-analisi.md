# D002 - DOCFA respinta: come si analizza prima di rifarla

Pratica di una collega (fabbricato con due unita' sulla stessa particella, ampliamento di un deposito e
diversa distribuzione dell'abitazione). Respinta piu' volte dall'Ufficio di Catania con la motivazione:
le planimetrie dei due sub accostate "non si incastrano", la corte non corrisponde a quella del Catasto
Terreni e la sagoma in mappa non corrisponde ai luoghi.

## Metodo (in quest'ordine)
1. Leggere la nota di rifiuto parola per parola: ogni frase e' un errore da dimostrare con un numero.
2. Decodificare ogni DOCFA (annotazioni NCV/NMV/N0): Quadro B (soppressioni/variazioni/costituzioni,
   Tipo Mappale, elaborato), righe del Quadro U, 1N, dati metrici, poligoni.
   `rilievo docfa-controlla` ora confronta il Quadro B stampato con le righe S/V/C del Quadro U.
3. Accostare le piante delle unita' confinanti in metri veri (dai DWG) sul muro in comune: sporgenze,
   rientranze, lunghezze e finestre devono combaciare. Qui: sporgenza 3,63 m contro rientranza 2,74 m,
   tratti 8,40 contro 9,03 m, due finestre una di fronte all'altra sullo stesso muro.
4. Misurare la sagoma e la corte sull'estratto di mappa (1:2000 a 300 dpi: 1 px = 0,169 m) e confrontarle
   con la somma delle piante e con la corte dichiarata (F).
5. Solo dopo: dire come si rifa' (Tipo Mappale, poi UNA DOCFA con tutte le unita' ed elaborato).

## Errori trovati (da cercare sempre)
- Due DOCFA separate per unita' che si toccano: l'ufficio le confronta con quelle in atti e non tornano.
  Unita' confinanti che cambiano insieme vanno in un solo documento, con elaborato planimetrico.
- Quadro B "soppressione 1" ma nessuna riga S nel Quadro U: la vecchia unita' non viene soppressa.
- Tipo Mappale con il numero dell'estratto di mappa (stesso numero e stesso giorno dell'estratto "Protocollo
  pratica T....."): il campo vuole il protocollo di APPROVAZIONE del Pregeo.
- Ampliamento o sagoma diversa senza Tipo Mappale approvato.
- Corte F dichiarata (170 m2) quasi doppia di quella che risulta in mappa (circa 90 m2): prima si sistema
  la corte al Catasto Terreni con il Tipo Mappale, poi si dichiara la stessa superficie in DOCFA.
- Testo della relazione finito in un campo del Mod. 1N parte II.

## Regola
Prima di rifare una DOCFA respinta si consegna un'analisi: cosa e' stato fatto, ogni errore con la prova
(numero o immagine), come si rifa', quali documenti mancano. Si rifa' solo dopo l'OK dell'utente.
