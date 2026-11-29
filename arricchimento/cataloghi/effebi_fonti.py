# -*- coding: utf-8 -*-
"""Dati di famiglia di Effebi letti sulle pagine HTML del produttore https://www.effebi.com/ita/prodotti/<categoria>/<gamma>
(origine `sito`, con la pagina come fonte). Letto il 2026-11-23, solo pagine HTML (nessun PDF aperto: schede tecniche,
certificati ACS/DVGW/KIWA e dichiarazioni ATEX sono PDF). effebi.it mostra solo la pagina predefinita di Apache (e ha un
certificato non valido): il sito vero e' effebi.com (certificato valido, robots.txt senza divieti).

Come si collega un codice a una pagina (regola 3 di CLAUDE.md):
  VALVOLE: ogni pagina elenca gli articoli («Art. 0101 F/F con leva in alluminio da 1/8” a 3”»); il codice fornitore comincia
    con il numero d'articolo (0101N202). Un fatto vale per i codici che cominciano con un «Art.» di quella pagina (con il
    suffisso quando la pagina lo scrive: «Art. 0524V...L» -> 0524V…L). «Art. K016G425» (kit raccordo universale) e' in tutte le
    pagine: non usato.
  RACCORDI: le pagine non elencano i codici; un fatto vale per la gamma scritta nella descrizione (tipo_base «Tof Link …»,
    «Tof Lock …», «Tof-Multipinza U…», «Kronos …», «Tof/FE …», «Tof/C …», «Tof/… Push-PE» = pagina TOF PUSH con anello
    plastico, «Tof/… OT» = TOF PUSH OT con anello metallico).

Letto e usato (frasi della pagina):
  Limiti di temperatura «per fluidi da -20°C a +130°C» (Total, Kosmos, Rolly, Collettore K), «da -15°C a +120°C» (Mercury,
    Galaxy, Galaxy Lock/Key, Presstige, Isis, Isis Filtro), «da -15°C a +110°C» (Aster, Aster ACS/KIWA/DVGW, Comet, Collettore
    A, Incas M/Extra, Extension, Tappy, Sonda, Gladius, contatore), «da -15°C a +100°C» (Triflux), «da -10°C a +100°C»
    (Delta), «da -10°C a +90°C» (Miniball, Incas V Press, Star), «da -15°C a +90°C» (Space), «da -20°C a +90°C» (Viva),
    «da -30°C a +120°C» (Sky), «per gas da -20°C a +60°C» (Venus e varianti, Athena, e il gas di Total), «per aria da 0°C a
    +60°C» (Airy), «-20°C +120°C» (Clapet), «da –5°C a +110°C» (Hexa), «da -10°C a +80°C» (Hipress), «max 90°C» / «+90°C»
    (Aster Flow, Silver); raccordi: Tof Lock «min. +5°C - max +85°C», Multipinza «(-20 +120°C)», Kronos «per fluidi da -20°C
    a +90°C, per gas da -20°C a +60°C», Tof FE «Temperatuara max 90°», Tof/C «temperatura 80°C».
  Pressione (solo dove la pagina da' UN valore per tutta la famiglia): «40 bar» (Aster, Aster ACS/KIWA/DVGW, Comet,
    Collettore A, Tappy, Sonda), «PN40»/«PN 40» (Aster ACS contatore squadra, spurgo, Star, Viva), «PN16» (Aster Flow, Incas
    Extra, Force «P.N. 16»), «16 bar» (Clapet, Miniball «fino a un massimo di 16 bar»), «PN25» (Gladius, Extension, Isis Filtro
    art. 2435V2), «PN 16» (Isis art. 2415), «63 bar» (Incas M), «80 bar» (Collettore K), «PN10» (Incas V Press, Tof Link),
    «PN 100» (Sky), «210 bar» (Hipress), «12 bar» per aria (Airy), «MOP5» per gas (Venus, Athena: nessun numero in bar
    sulla pagina -> solo testo), «10 bar» (Multipinza, Tof FE «con tubo Ferro»), «PN16 (20°C)» (Tof Push, Tof Push OT, Tof/C).
  Guarnizioni laterali «PTFE vergine ad alta resistenza» (quasi tutte le valvole), «DELRIN» (Hipress); Multipinza «doppio
    O-ring in EPDM perossidico»; Tof/C «gomma nitrilica NBR».
  Materiale: la pagina mette la gamma sotto «Valvole in ottone» -> ottone; Clapet, Gladius, Isis, Isis Filtro «realizzata in
    DZR, un'ottone speciale anti dezincificante» -> «ottone DZR»; Force «ottone stampato OT 58»; Tof Link «UNI EN 12165
    CW617N»; Multipinza «ottone giallo CW602N (lega antidecinficazione)» (quando la descrizione scrive gia' «ottone» resta
    quello della descrizione).
  Filettatura «UNI ISO 7/1 (UNI EN 10226)» (Total, Athena, Airy, Hipress, Kronos), «ISO 228/1» (Tappy, Sonda, Tof Link
    tranne la fig. 282, Tof/C), «ISO 228» (Tof Lock, Tof FE). Normativa «EN 331» (Venus fino al 2", Athena, varianti Venus
    con girello / portagomma / squadra con girello «certificata secondo la normativa EN331»). Fluidi «aria» (Airy), «acqua
    potabile» (Tof/C). Tof Push e Tof Push OT: «giunto a compressione di tipo A, secondo la norma EN1254-3» -> tipo_raccordo
    «a compressione», normativa «EN 1254-3».
Letto e NON usato:
  intervalli di pressione che dipendono dalla misura («da 100 bar a 40 bar», «da 63 bar a 40 bar», «da 40 bar a 10 bar», Hexa
  «da 25 bar a 8 bar», Presstige «da PN40 a PN16», Isis «da PN 40 - a PN 20»): la pagina non dice quale misura ha quale PN;
  «da 40 bar» / «da 25 bar» (contatore, Collettore O: «da» senza fine); Silver «PN 10 senza portagomma» (i nostri hanno il
  portagomma); Kronos: due tabelle di PN per misura diverse sulla stessa pagina (contraddizione); Tof Link temperatura
  «min. -20°C + 130°C - max +85°C (per raccordi con guarnizioni)» (non si capisce); Tof Copper (temperature diverse per kit);
  Space gas «(FF)» solo per una parte; Tof PE/F e Tof PE-OT/F (filetti ISO 228) contro Tof Push / Push OT (filetti UNI ISO
  7/1): non si sa quale pagina corrisponde ai nostri codici -> filettatura non messa ai raccordi Push; Isol T (nessun dato);
  Collettore squadra (nessun «Art.»); Galaxy DVGW, Total DVGW (nessun dato tecnico).
Valori contraddittori (NON inseriti, segnalati): la pagina Galaxy elenca anche «Art. 1041, 1042, 1051, 1052» (cappuccio quadro
  / prese stradali), che sono gli stessi numeri della pagina Venus: per quei codici (Venus nel catalogo) le due pagine danno
  temperature diverse (-15÷120 °C fluidi contro -20÷60 °C gas) -> nessun dato di sito; resta solo quello che le due pagine
  dicono uguale (guarnizioni PTFE).
"""
import re

from ..comuni import F

URL = "https://www.effebi.com/ita/prodotti/%s"
V, G = "valvole-in-ottone/", "valvole-a-sfera-per-gas/"


def T(testo, mx):
    return ("temperatura", testo, float(mx), "°C")


def P(testo, num):
    """«PN16 (20 °C)» -> attributo pn (come la descrizione: «PN16»); «40 bar» -> pressione"""
    m = re.match(r"PN\s?(\d+)", testo)
    if m:
        return ("pn", "PN" + m.group(1), float(m.group(1)), "PN")
    return ("pressione", testo, float(num) if num is not None else None, "bar" if num is not None else None)


PTFE = ("guarnizione", "PTFE (guarnizioni laterali)", None, None)
OTTONE = ("materiale", "ottone", None, None)
DZR = ("materiale", "ottone DZR (antidezincificante)", None, None)
ISO7 = ("filettatura", "UNI ISO 7/1 (UNI EN 10226)", None, None)
ISO228_1 = ("filettatura", "UNI ISO 228/1", None, None)
EN331 = ("normativa", "EN 331", None, None)
GAS_T, GAS_P = T("-20÷60 °C (gas)", 60), P("MOP5 (gas)", None)
VENUS = [GAS_T, GAS_P, PTFE]

# (pagina, articoli, fatti); un articolo e' «prefisso» oppure «prefisso...suffisso»
VALVOLE = [
    (V + "total", "0101 0102 0103 0104 0121 0122 0123 0141 0151 0152 0153 0161 0181",
     [T("-20÷130 °C (fluidi), -20÷60 °C (gas)", 130), PTFE, OTTONE, ISO7]),
    (V + "kosmos", "0301 0302 0321 0322 0381", [T("-20÷130 °C", 130), PTFE, OTTONE]),
    (V + "mercury", "0401 0402 0411 0412 0421 0422", [T("-15÷120 °C", 120), PTFE, OTTONE]),
    (V + "galaxy", "0501 0502 0511 0512 0521 0522 0594 0504 1041 1042 1051 1052", [T("-15÷120 °C", 120), PTFE, OTTONE]),
    (V + "galaxy-key", "0524V...L", [T("-15÷120 °C", 120), PTFE, OTTONE]),
    (V + "aster", "0801 0802 0811 0812 0821 0822 0828 0861 0862 0881", [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE]),
    (V + "aster-acs", "0804 0805 0806 0814 0815 0816 0824 0825 0826 0884 0885",
     [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE]),
    (V + "aster-acs-contatore", "2162R424 2164R405 4W02N406", [T("-15÷110 °C", 110), PTFE, OTTONE]),
    (V + "aster-acs-contatore-squadra", "2166R424 2168R405", [T("-15÷110 °C", 110), P("PN40", 40), PTFE, OTTONE]),
    (V + "aster-acs-spurgo", "2373 2374 2375", [T("-15÷110 °C", 110), P("PN40", 40), PTFE, OTTONE]),
    (V + "aster-flow", "2315", [T("max 90 °C", 90), P("PN16", 16), PTFE, OTTONE]),
    (V + "comet", "0901 0902 0911 0912 0921 0922", [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE]),
    (V + "triflux", "1100 1120", [T("-15÷100 °C", 100), PTFE, OTTONE]),
    (V + "delta", "1150", [T("-10÷100 °C", 100), PTFE, OTTONE]),
    (V + "rolly", "1216", [T("-20÷130 °C", 130), PTFE, OTTONE]),
    (V + "miniball", "1501 1502 1503 1571 1572 1592", [T("-10÷90 °C", 90), P("16 bar", 16), OTTONE]),
    (V + "miniball-al", "1506 1507 1508 1596 1597", [T("-10÷90 °C", 90), P("16 bar", 16), OTTONE]),
    (V + "incas-m-new", "1640", [T("-15÷110 °C", 110), P("63 bar", 63), OTTONE]),
    (V + "incas-extra", "1680 1684", [T("-15÷110 °C", 110), P("PN16", 16), OTTONE]),
    (V + "incas-v-press", "1687", [T("-10÷90 °C", 90), P("PN10", 10), OTTONE]),
    (V + "space", "2070 2071 2073", [T("-15÷90 °C (fluidi)", 90), PTFE, OTTONE]),
    (V + "collettore-k", "2027", [T("-20÷130 °C", 130), P("80 bar", 80), PTFE, OTTONE]),
    (V + "collettore-m", "2037", [T("-15÷120 °C", 120), PTFE, OTTONE]),
    (V + "collettore-a", "2047 2048", [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE]),
    (V + "collettore-o", "2087", [T("-15÷110 °C", 110), PTFE, OTTONE]),
    (V + "extension", "2191 2197", [T("-15÷110 °C", 110), P("PN25", 25), PTFE, OTTONE]),
    (V + "tappy", "2151 2152 2156 2157 2161", [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE, ISO228_1]),
    (V + "hipress", "2321", [T("-10÷80 °C", 80), P("210 bar", 210), ("guarnizione", "Delrin (guarnizioni laterali)", None, None),
                             OTTONE, ISO7]),
    (V + "airy", "2351", [T("0÷60 °C (aria)", 60), P("12 bar (aria)", 12), ("fluidi", "aria", None, None), PTFE, OTTONE, ISO7]),
    (V + "airy-lock", "2353", [T("0÷60 °C (aria)", 60), P("12 bar (aria)", 12), ("fluidi", "aria", None, None), PTFE, OTTONE,
                               ISO7]),
    (V + "sonda", "4789", [T("-15÷110 °C", 110), P("40 bar", 40), PTFE, OTTONE, ISO228_1]),
    (V + "presstige", "0701 0702 0721 0722 0724 0781", [T("-15÷120 °C", 120), PTFE, OTTONE]),
    (V + "clapet", "2311", [T("-20÷120 °C", 120), P("16 bar", 16), DZR]),
    (V + "gladius", "2341 2342", [T("-15÷110 °C", 110), P("PN25", 25), DZR]),
    (V + "hexa", "2301 2304", [T("-5÷110 °C", 110), OTTONE]),
    (V + "isis", "2411 2415 2421", [T("-15÷120 °C", 120), PTFE, DZR]),
    (V + "isis", "2415", [P("PN16", 16)]),
    (V + "isis-filtro", "2435", [T("-15÷120 °C", 120), PTFE, DZR]),
    (V + "isis-filtro", "2435V2", [P("PN25", 25)]),
    (V + "force", "2361", [("materiale", "ottone OT 58", None, None), P("PN16", 16)]),
    (V + "sky", "1750", [T("-30÷120 °C", 120), P("PN100", 100), PTFE, OTTONE]),
    (V + "silver", "1730", [T("max 90 °C", 90), PTFE, OTTONE]),
    (V + "star", "1720 1722", [T("-10÷90 °C", 90), P("PN40", 40), PTFE, OTTONE]),
    (V + "viva", "1740", [T("-20÷90 °C", 90), P("PN40", 40), PTFE, OTTONE]),
    (G + "venus", "1001 1002 1011 1012 1021 1022 1041 1042 1051 1052 1061 1062", VENUS),
    (G + "venus-con-girello", "1021...XG 1022...XG", VENUS + [EN331]),
    (G + "venus-con-portagomma-uni", "1021...XB 1022...XA 1022...XB", VENUS + [EN331]),
    (G + "venus-contatore-gas", "1024G 1025G 1034G 1035G 1036G", VENUS),
    (G + "venus-lock", "1011...B", VENUS),
    (G + "venus-squadra", "1071 1072 1073 1074", VENUS),
    (G + "venus-squadra-con-girello", "1076...XG 1079...XG 2168G405", VENUS + [EN331]),
    (G + "venus-squadra-con-portagomma-uni", "1076...XA 1076...XB 1079...XA 1079...XB", VENUS + [EN331]),
    (G + "venus-test-gas", "1031 1032", VENUS),
    (G + "athena", "4210 4211 4212 4213 4271 4272 4551", VENUS + [EN331, ISO7]),
]

# raccordi: (pagina, regex sul tipo_base, fatti)
RACCORDI = [
    ("raccordi/tof-link", r"^Tof Link (?!B\d)(?!.*\b282/)", [P("PN10", 10), ("materiale", "ottone CW617N", None, None),
                                                             ("filettatura", "ISO 228/1", None, None)]),
    ("raccordi/tof-lock", r"^Tof Lock ", [T("5÷85 °C", 85), ("filettatura", "ISO 228", None, None)]),
    ("raccordi/tof-multipinza", r"^Tof-Multipinza U", [T("-20÷120 °C", 120), P("10 bar", 10),
                                                        ("materiale", "ottone CW602N (antidezincificante)", None, None),
                                                        ("guarnizione", "doppio O-ring EPDM perossidico", None, None)]),
    ("raccordi/kronos-push", r"^Kronos ", [T("-20÷90 °C (fluidi), -20÷60 °C (gas)", 90), ISO7]),
    ("raccordi/tof-fe", r"^Tof/FE ", [T("max 90 °C", 90), P("10 bar (con tubo ferro)", 10), ("filettatura", "ISO 228", None, None)]),
    ("raccordi/tof-c", r"^Tof/C$", [T("max 80 °C", 80), P("PN16", 16), ("fluidi", "acqua potabile", None, None), ISO228_1,
                                   ("guarnizione", "NBR", None, None)]),
    ("raccordi/tof-push", r"^Tof/(?!FL\b).*Push-PE$", [P("PN16 (20 °C)", 16), ("tipo_raccordo", "a compressione", None, None),
                                              ("normativa", "EN 1254-3", None, None)]),
    ("raccordi/tof-push-ot", r"^Tof(?! Link)[/ ].*\sOT$", [P("PN16 (20 °C)", 16), ("tipo_raccordo", "a compressione", None, None),
                                                ("normativa", "EN 1254-3", None, None)]),
]


IN_DUE_PAGINE = {"1041", "1042", "1051", "1052"}
GAMMA_PAGINA = {"collettore-k": "Kosmos", "collettore-m": "Mercury", "collettore-a": "Aster", "collettore-o": "Orion"}


def _gamma(pagina):
    """gamma che la descrizione deve avere perche' la pagina valga (prima parola del tipo_base)"""
    nome = pagina.rsplit("/", 1)[1]
    return GAMMA_PAGINA.get(nome, nome.split("-")[0].capitalize())


def _art(cod, art):
    pre, _, suf = art.partition("...")
    return cod.startswith(pre) and cod.endswith(suf)


def _fatti(cod, tipo_base):
    """-> {chiave: (valore, num, unita, url)} con i fatti in contrasto tolti (e l'insieme delle chiavi in contrasto)"""
    trovati, contrasti = {}, set()
    cod = cod.upper()
    raccordo = bool(tipo_base and re.match(r"(?:Tof|Kronos|Effebi|Guaritof)", tipo_base))   # 01020004P non e' l'Art. 0102
    for pagina, arts, fatti in VALVOLE:
        if (not raccordo and any(_art(cod, a) for a in arts.split())
                and re.split(r"[\s-]", tipo_base or "")[0] == _gamma(pagina)):     # Aster ACS 1079R244XG non e' la Venus 1079
            for k, v, n, u in fatti:
                if k in trovati and trovati[k][0] != v:
                    contrasti.add(k)
                trovati.setdefault(k, (v, n, u, URL % pagina))
    for pagina, rx, fatti in RACCORDI:
        if tipo_base and re.search(rx, tipo_base):
            for k, v, n, u in fatti:
                if k in trovati and trovati[k][0] != v:
                    contrasti.add(k)
                trovati.setdefault(k, (v, n, u, URL % pagina))
    for k in contrasti:
        trovati.pop(k, None)
    if cod[:4] in IN_DUE_PAGINE:                  # Galaxy e Venus elencano lo stesso articolo: resta solo cio' che dicono uguale
        trovati = {k: v for k, v in trovati.items() if k == "guarnizione"}
    return trovati, contrasti


def integra(cod, attrs):
    """Aggiunge i dati di famiglia senza toccare quelli letti nella descrizione (che restano quelli usati)."""
    tipo_base = (attrs.get("tipo_base") or {}).get("valore")
    trovati, _ = _fatti(cod, tipo_base)
    for k, (v, n, u, url) in trovati.items():
        if k == "normativa" and v == "EN 331" and re.match(r"^10[0-6]\d", cod) and (attrs.get("attacco") or {}).get("num", 0) > 2:
            continue                       # Venus: «secondo la norma EN331 … fino al 2”»
        attrs.setdefault(k, F(v, "sito", n, u, url))
    return attrs
