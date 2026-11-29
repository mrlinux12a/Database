# -*- coding: utf-8 -*-
"""Dati di Fischer letti sulle pagine HTML di fischer.it (origine `sito`, fonte = pagina di famiglia). Nessun PDF.

Il codice fornitore del catalogo e' l'Art.-Nr. fischer con gli zeri davanti (00549922 = Art. 549922): un fatto vale per un
codice solo se quell'Art.-Nr. compare nella tabella della pagina. Tabelle lette due volte (seconda lettura con citazione
letterale delle righe e delle frasi sul materiale), 2026-11-23.

PUNTE SDS Plus (Quattric II, SDS Plus II Pointer V): colonne «Diametro foro( d0 )», «Lunghezza totale( l )», «Lunghezza di
  lavoro», «Attacco per elettroutensili: SDS-plus». La sigla del catalogo «10/150/215» = Ø / lunghezza di lavoro / lunghezza
  totale (stessi numeri della tabella). Entrano diametro (= d0) e lunghezza (= lunghezza totale) solo se il numero del
  catalogo e quello della tabella coincidono.
  Contraddizioni (lunghezza totale NON inserita, resta nel nome il numero del catalogo):
    549922 catalogo «10/100/160», sito 165 mm (designazione «10/100/165»); 549929 catalogo 260, sito 265; 549927 catalogo 310,
    sito 315. Sul sito anche 549932 e' scritto «12/110/160» nella designazione ma 165 mm in tabella (il catalogo dice 165: entra).
    531801 catalogo «11/110/160», sito lunghezza di lavoro 100 mm (la lunghezza di lavoro non e' un attributo; Ø e lunghezza
    totale coincidono ed entrano).
ANCORANTI FAZ II Plus (pagina «Versione in acciaio zincato.») e FBN II (titolo «FBN II Ancorante a battere in acciaio zincato
  con fascetta espandente»; FBN II R: «Versione in acciaio inossidabile R (ex nomenclatura "A4")»): materiale/finitura e
  diametro foro d0 per gli Art.-Nr. delle tabelle. NON sulle pagine (nessun dato): FAZ II Plus R, K, GS (564609, 564611,
  564617, 564623, 564627, 564632, 564659, 564671, 564674), FBN II 10/5 K (040946), FBN II 12/10 K (045273).
  Le pagine non dicono che cosa sia il secondo numero di «10/20» (la colonna «Spessore fissabile» ha due valori per due
  profondita' di ancoraggio): resta nel nome. FAZ II Classic (codici 5704xx): pagina non letta, nessun dato.
"""
import re

from ..comuni import F

U_QUATTRIC = ("https://www.fischer.it/it-it/prodotti/punte-e-inserti/punte-attacco-sds-plus-e-sds-max/"
              "punta-per-calcestruzzo-sds-plus-quattric-ii")
U_POINTER = ("https://www.fischer.it/it-it/prodotti/punte-e-inserti/punte-attacco-sds-plus-e-sds-max/"
             "punta-per-calcestruzzo-sds-plus-ii-pointer-v")
U_FAZ = ("https://www.fischer.it/it-it/prodotti/ancoranti-metallici/fissaggi-in-calcestruzzo-fessurato-e-sotto-azioni-sismiche/"
         "faz-ii-plus-ancorante-per-calcestruzzo-fessurato-e-applicazioni-sismiche/faz-ii-plus-ancorante-con-fascetta-espandente")
U_FBN = ("https://www.fischer.it/it-it/prodotti/ancoranti-metallici/fissaggi-in-calcestruzzo-non-fessurato/"
         "fbn-ii-ancorante-per-calcestruzzo-non-fessurato/fbn-ii-ancorante-a-battere-in-acciaio-zincato-con-fascetta-espandente")
U_FBN_R = ("https://www.fischer.it/it-it/prodotti/ancoranti-metallici/fissaggi-in-calcestruzzo-non-fessurato/"
           "fbn-ii-ancorante-per-calcestruzzo-non-fessurato/"
           "fbn-ii-r-ancorante-a-battere-in-acciaio-inossidabile-con-fascetta-espandente")

# Art.-Nr. -> (diametro d0 mm, lunghezza totale mm, lunghezza di lavoro mm)   [solo i codici del catalogo]
PUNTE = {
    # Quattric II
    549922: (10, 165, 100, U_QUATTRIC), 549925: (10, 215, 150, U_QUATTRIC), 549929: (10, 265, 200, U_QUATTRIC),
    549927: (10, 315, 250, U_QUATTRIC), 549930: (10, 455, 390, U_QUATTRIC), 549932: (12, 165, 110, U_QUATTRIC),
    549936: (12, 215, 160, U_QUATTRIC), 549934: (12, 265, 210, U_QUATTRIC), 549939: (12, 315, 260, U_QUATTRIC),
    549941: (14, 165, 110, U_QUATTRIC), 549944: (14, 215, 160, U_QUATTRIC), 549945: (14, 315, 260, U_QUATTRIC),
    549950: (16, 165, 110, U_QUATTRIC), 549951: (16, 215, 160, U_QUATTRIC), 549952: (16, 265, 210, U_QUATTRIC),
    549953: (16, 315, 260, U_QUATTRIC), 549956: (18, 250, 200, U_QUATTRIC), 549958: (20, 250, 200, U_QUATTRIC),
    549959: (20, 450, 400, U_QUATTRIC), 549960: (22, 250, 200, U_QUATTRIC), 549961: (22, 450, 400, U_QUATTRIC),
    549974: (5, 165, 100, U_QUATTRIC), 549973: (5, 115, 50, U_QUATTRIC), 549979: (6, 165, 100, U_QUATTRIC),
    549981: (6, 215, 150, U_QUATTRIC), 549983: (6, 115, 50, U_QUATTRIC), 549988: (8, 165, 100, U_QUATTRIC),
    549990: (8, 215, 150, U_QUATTRIC), 549993: (8, 115, 50, U_QUATTRIC),
    # SDS Plus II Pointer V
    531792: (10, 160, 100, U_POINTER), 531793: (10, 210, 150, U_POINTER), 531794: (10, 260, 200, U_POINTER),
    531803: (12, 160, 110, U_POINTER), 531805: (12, 260, 210, U_POINTER), 531815: (14, 160, 110, U_POINTER),
    531816: (14, 210, 160, U_POINTER), 531822: (15, 160, 110, U_POINTER), 531827: (16, 210, 160, U_POINTER),
    531843: (20, 200, 150, U_POINTER), 531755: (5, 110, 50, U_POINTER), 531766: (6, 160, 100, U_POINTER),
    531765: (6, 110, 50, U_POINTER), 531836: (18, 200, 150, U_POINTER), 531780: (8, 160, 100, U_POINTER),
    531788: (9, 160, 100, U_POINTER), 531801: (11, 160, 100, U_POINTER),
}

# Art.-Nr. -> (diametro foro d0 mm, materiale, finitura, fonte)
ZINC, INOX = ("acciaio", "zincato"), ("acciaio inox A4", None)
ANCORANTI = {
    # FAZ II Plus (zincato)
    564572: (6,) + ZINC + (U_FAZ,), 564574: (8,) + ZINC + (U_FAZ,), 564576: (8,) + ZINC + (U_FAZ,),
    564579: (10,) + ZINC + (U_FAZ,), 564582: (10,) + ZINC + (U_FAZ,), 564586: (12,) + ZINC + (U_FAZ,),
    564587: (12,) + ZINC + (U_FAZ,), 564594: (16,) + ZINC + (U_FAZ,), 564595: (16,) + ZINC + (U_FAZ,),
    564602: (20,) + ZINC + (U_FAZ,), 564603: (20,) + ZINC + (U_FAZ,),
    # FBN II (zincato)
    505527: (6,) + ZINC + (U_FBN,), 40662: (8,) + ZINC + (U_FBN,), 40664: (8,) + ZINC + (U_FBN,), 40700: (8,) + ZINC + (U_FBN,),
    40771: (8,) + ZINC + (U_FBN,), 40777: (8,) + ZINC + (U_FBN,), 40783: (8,) + ZINC + (U_FBN,), 40827: (10,) + ZINC + (U_FBN,),
    40851: (10,) + ZINC + (U_FBN,), 40854: (10,) + ZINC + (U_FBN,), 40855: (10,) + ZINC + (U_FBN,), 40943: (10,) + ZINC + (U_FBN,),
    40950: (12,) + ZINC + (U_FBN,), 44558: (12,) + ZINC + (U_FBN,), 45263: (12,) + ZINC + (U_FBN,), 45264: (12,) + ZINC + (U_FBN,),
    45266: (12,) + ZINC + (U_FBN,), 45267: (12,) + ZINC + (U_FBN,), 45567: (16,) + ZINC + (U_FBN,), 45568: (16,) + ZINC + (U_FBN,),
    45574: (20,) + ZINC + (U_FBN,),
    # FBN II R (inox, «R (ex nomenclatura "A4")»)
    507556: (8,) + INOX + (U_FBN_R,), 507557: (8,) + INOX + (U_FBN_R,), 507558: (10,) + INOX + (U_FBN_R,),
    507559: (10,) + INOX + (U_FBN_R,), 507560: (10,) + INOX + (U_FBN_R,), 507561: (10,) + INOX + (U_FBN_R,),
    507563: (12,) + INOX + (U_FBN_R,),
}


def _metti(at, chiave, valore):
    """Un dato del sito entra solo se la descrizione non ne ha gia' uno (mai sovrascrivere il testo del catalogo)."""
    if chiave not in at:
        at[chiave] = valore


def integra(cod, descr, at):
    try:
        art = int(cod)
    except ValueError:
        return at
    if art in PUNTE:
        d, tot, lav, url = PUNTE[art]
        m = re.search(r"(\d+(?:,\d)?)/(\d+)/(\d+)", descr.lower().replace("pointer v", "pointer v "))
        if m and float(m.group(1).replace(",", ".")) == d:
            _metti(at, "diametro", F("%d mm" % d, "sito", float(d), "mm", url))
            if int(m.group(3)) == tot:
                _metti(at, "lunghezza", F("%d mm" % tot, "sito", float(tot), "mm", url))
    if art in ANCORANTI:
        d, mat, fin, url = ANCORANTI[art]
        _metti(at, "diametro", F("%d mm" % d, "sito", float(d), "mm", url))
        _metti(at, "materiale", F(mat, "sito", fonte=url))
        if fin:
            _metti(at, "finitura", F(fin, "sito", fonte=url))
    return at
