# -*- coding: utf-8 -*-
"""Dati di famiglia di Eurotis letti sulle pagine HTML del produttore (origine `sito`, con la pagina come fonte): il sito
eurotis.it e il catalogo Eurotis 2025 sfogliabile in HTML su pinaxo.com (pagine 24, 29, 39, 40). Letto il 2026-11-23, solo
pagine HTML (nessun PDF scaricato); ogni frase usata e' stata riletta una seconda volta con una domanda diversa.

Come si collega un codice a un fatto (regola 3 di CLAUDE.md): per GAMMA scritta nella descrizione (Eurowater, Eurogas,
Euroklima, E-Press …, nome della guarnizione), tranne il kit Unipress, la cui pagina ha la tabella dei codici (A10-0001-06402 …).

Letto e usato (frasi della pagina):
  EUROWATER (catalogo p. 29) «Tubi corrugati formabili CSST in acciaio inox AISI 304 e AISI 316L per trasporto di acqua
    potabile (*), spessore 0,3 mm» -> fluidi «acqua potabile»; spessore 0,3 mm solo fino al DN25 (vedi sotto); «rivestimento
    isolante termico da 6 mm in polietilene espanso EPE privo di CFC» -> coibentazione dei tubi «Rivestito Epe». Pagina acqua:
    «… AISI 316L … austenitico conformi alla norma EN 10028-7» -> normativa.
  EUROGAS (catalogo p. 24) «Tubi CSST corrugati formabili in AISI 316L con rivestimento giallo in LDPE a norma UNI EN 15266,
    per impianti gas» -> tubi con rivestimento LDPE: normativa «UNI EN 15266», colore «giallo» (del rivestimento). Pagina gas:
    «… AISI 316L … dello spessore di 0,3 mm …» -> spessore (fino al DN25); «versione con rivestimento stellare conforme alla
    UNI 7129:2015 per impianti POST CONTATORE SOTTOTRACCIA» -> tubi «rivestimento stellare»: normativa, installazione (il
    colore dello stellare NON e' scritto: non messo).
  EUROKLIMA (catalogo p. 39) «Isolamento termico di 13mm in elastomero estruso ed espanso conforme allo standard EN 14304» ->
    coibentazione; «Classe di reazione al fuoco … EN 13501-1:E / DIN 4102:B2» (dell'isolante) -> reazione_fuoco. Tabella p. 40
    «Dimensioni dei tubi CSST in acciaio inossidabile austenitico AISI 304»: S = 0,3 mm per DN20 e DN25 (come la pagina pompe
    di calore «dello spessore di 0,3 mm»). Pagina pompe di calore: «Guaine termoretraibili nere per la protezione del
    rivestimento isolante in caso di installazioni esterne» -> guaine nere: uso «esterno».
  E-PRESS (pagina epress-system) «Tutti i raccordi ePRESS sono realizzati in ottone al cui interno è inserita una guarnizione in
    HNBR a norma EN 682 per gas» -> materiale «ottone» (dove la descrizione non lo scrive), normativa «EN 682» dei raccordi
    HNBR. Pagina sistema a pressare: «… con guarnizioni in EPDM idonee al trasporto di acqua potabile» -> fluidi dei raccordi
    con guarnizione EPDM.
  Sistema a flangiare (= cartellare, «Il sistema a flangiare (cartellare)…»): titolo «Dadi in ottone nichelato a sede speciale
    con filettatura femmina ISO 228 G» -> filettatura dei dadi «Sede Speciale».
  Guarnizioni (pagina guarnizioni): KLINGERSIL e AFM 34 «Temperatura di utilizzo in continuo: da -50°C a +200°C (vapori)/ +
    250°C (liquidi)»; GRAFITE «da -50°C a +650°C» («impianti solari»: non usato, non e' un fluido); NBR «Guarnizioni a norma EN
    682 per impianti gas … da -15°C a +100°C». Pagina acqua: «KLINGERSIL C4324: Guarnizioni piane a base di fibre sintetiche
    idonee al trasporto di acqua potabile»; «CENTELLEN WS 3820: … idonee al trasporto di acqua potabile e resistenti a
    temperature operative continue di 200°C».
  UNIPRESS (pagina unipress-kit): tabella CODICE/TERMINALI/DN/CONNESSIONE/LUNGHEZZA: i 7 codici del catalogo (06402, 06432,
    06434, 06435, 06440, 06441, 06442) hanno DN 12 e connessione «G 1/2» (lunghezze e terminali uguali alla descrizione) ->
    dn DN12 (nella descrizione «Ø12»), filettatura G; «Tubo corrugato CSST DN 12 in acciaio inossidabile AISI 316L rivestito
    in LDPE a norma 15266», «guarnizione interna in HNBR a norma EN 682 per gas», «conforme alla norma UNI 7129:2015» ->
    materiale (tubo), guarnizione, fluidi gas, normativa.
Letto e NON usato:
  spessore 0,3 mm per DN32 e oltre: la tabella AISI 304 del catalogo da' 0,35 mm per il DN32, le pagine dicono 0,3 mm per tutti
  (contraddizione) -> nessuno spessore dal DN32 in su; temperature Euroklima 150/175/-40 °C (nella pagina estratta etichette e
  valori sono separati: l'abbinamento non e' certo); EPDM-PEROX «fino a … 150°C» (la pagina a pressare dice solo «EPDM»: non si
  sa se e' la stessa guarnizione dei nostri codici); Timo/70 (nessuna pagina la nomina); «Kit allacciamento cucine» A10-0001-
  10197/98/99 (non sono nella tabella Unipress); ottone CW614N/CW617N (la pagina gas dice «o»: non si sa quale).
Sigle non spiegate da nessuna pagina: W-1P, 1P, R-1P, Fg/Mr/Frp, TFA, TFG.
"""
import re

from ..comuni import F

P = "https://www.pinaxo.com/public/2d18b4fba992c90bab1f64807506428f/eurotis-2025-rev.01/%d"
U_ACQUA = "https://eurotis.it/impianti-idrotermosanitari-aisi-304-316l-csst-acciaio/"
U_GAS = "https://eurotis.it/impianti-gas-aisi-316l-csst-acciaio/"
U_PDC = "https://eurotis.it/pompe-di-calore/"
U_EPRESS = "https://eurotis.it/epress-system/"
U_PRESS = "https://eurotis.it/homepage/raccordi-per-tubo-csst/sistema_pressare/"
U_FLANG = "https://eurotis.it/homepage/raccordi-per-tubo-csst/sistema-a-flangiare/"
U_GUARN = "https://eurotis.it/guarnizioni-csst-eurotis/"
U_UNI = "https://eurotis.it/unipress-kit/"

UNIPRESS = {"A10-0001-06402", "A10-0001-06432", "A10-0001-06434", "A10-0001-06435", "A10-0001-06440", "A10-0001-06441",
            "A10-0001-06442"}
T_KLINGER = "-50÷200 °C (vapori), fino a 250 °C (liquidi)"


def integra(cod, nome, at):
    def s(k, v, fonte, num=None, unita=None, sopra=False):
        if sopra or k not in at:
            at[k] = F(v, "sito", num, unita, fonte)

    gamma = at.get("tipo_base", {}).get("valore", "")
    dn = at.get("dn", {}).get("num")
    low = nome.lower()
    if gamma in ("Eurowater", "Eurogas", "Euroklima") and dn and dn <= 25:
        s("spessore", "0,3 mm", {"Eurowater": P % 29, "Eurogas": U_GAS, "Euroklima": P % 40}[gamma], 0.3, "mm")
    if gamma == "Eurowater":
        s("fluidi", "acqua potabile", P % 29)
        s("normativa", "EN 10028-7", U_ACQUA)
        if "rivestito epe" in low:
            s("coibentazione", "polietilene espanso EPE, 6 mm", P % 29)
    elif gamma == "Eurogas":
        if "rivestimento ldpe" in low:
            s("normativa", "UNI EN 15266", P % 24)
            s("colore", "giallo", P % 24)
        elif "rivestimento stellare" in low:
            s("normativa", "UNI 7129:2015", U_GAS)
            s("installazione", "post contatore, sottotraccia", U_GAS)
    elif gamma == "Euroklima":
        s("coibentazione", "elastomero espanso, 13 mm (EN 14304)", P % 39)
        s("reazione_fuoco", "EN 13501-1: E; DIN 4102: B2 (isolante)", P % 39)
    elif low.startswith("guaina termoretraibile nera"):
        s("uso", "esterno", U_PDC)
    elif gamma.startswith("E-Press"):
        s("materiale", "ottone", U_EPRESS)
        g = at.get("guarnizione", {}).get("valore")
        if g == "HNBR":
            s("normativa", "EN 682", U_EPRESS)
        elif g == "EPDM":
            s("fluidi", "acqua potabile", U_PRESS, sopra=True)
    elif low.startswith("dado") and "sede speciale" in low:
        s("filettatura", "ISO 228 (G)", U_FLANG)
    elif low.startswith("guarnizione"):
        if gamma == "Klingersil C4324":
            s("fluidi", "acqua potabile", U_ACQUA)
            s("temperatura", T_KLINGER, U_GUARN, 250.0, "°C")
        elif gamma == "AFM34":
            s("temperatura", T_KLINGER, U_GUARN, 250.0, "°C")
        elif gamma == "Centellen WS 3820":
            s("fluidi", "acqua potabile", U_ACQUA)
            s("temperatura", "fino a 200 °C (in continuo)", U_ACQUA, 200.0, "°C")
        elif "grafite" in low:
            s("temperatura", "-50÷650 °C", U_GUARN, 650.0, "°C")
        elif at.get("materiale", {}).get("valore") == "NBR" and "gas" in low:
            s("normativa", "EN 682", U_GUARN)
            s("temperatura", "-15÷100 °C", U_GUARN, 100.0, "°C")
    if cod in UNIPRESS:
        s("dn", "DN12", U_UNI, 12.0, "DN")
        s("filettatura", "G", U_UNI)
        s("materiale", "acciaio inox AISI 316L rivestito in LDPE (tubo)", U_UNI)
        s("guarnizione", "HNBR (raccordi), NBR (guarnizioni piane)", U_UNI)
        s("fluidi", "gas", U_UNI)
        s("normativa", "EN 15266 (tubo), EN 682 (guarnizioni), UNI 7129:2015", U_UNI)
    return at
