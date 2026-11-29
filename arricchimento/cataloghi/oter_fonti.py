# -*- coding: utf-8 -*-
"""Dati di Oter letti sulle pagine HTML di oterspa.it (origine `sito`, fonte = pagina dell'articolo). Nessun PDF.

oterspa.it (www.oter.it reindirizza li') ha una pagina per articolo, /it/prodotti/<articolo>--<titolo>, con il testo
(«Materiale: …», «CARATTERISTICHE: …», «UTILIZZO: …») e la TABELLA DEI CODICI: la prima colonna e' il codice fornitore del
catalogo (84601, 100G71, M31009…). Un fatto vale per un codice solo se quel codice e' nella tabella della pagina
(`oter_fonti_dati.PAGINE`, generato dalle 354 pagine il 2026-11-23: 1.313 codici su 1.325 sono in una tabella; mancano
100G83, 111G82, 14430, 14440, 193930, 81228, 85505, 89114, M15003-M15006, che non prendono nulla). Le pagine sono state lette
con un estrattore di testo (non un riassuntore) e i fatti qui sotto riletti sul testo letterale.
Le intestazioni delle colonne sono quasi tutte ICONE (immagini): si usano solo le colonne con intestazione scritta, e solo
«RAL» (blister) entra come valore; «Ø» e' servita a controllare il catalogo (vedi contraddizioni in oter.py).

Che cosa entra (solo se la descrizione non ha gia' quell'attributo; mai sovrascrivere il testo del catalogo):
  materiale      dalla riga «Materiale: …» quando descrive UN materiale del pezzo: «S235JR EN 10025» -> «acciaio S235JR»,
                 «DD11 EN 10111» -> «acciaio DD11», «DX51 - Z140 EN 10142» -> «acciaio DX51», «C4C EN 10263» -> «acciaio C4C»,
                 «tubo saldato UNI EN 10255» (tubi d'acciaio non legato, come dice la pagina) -> «acciaio», «Cu-DHP» -> «rame
                 Cu-DHP»… Non le composizioni (vite/dado/rondella di 120-01, 153-01, 5000-01, 5030, 857-I, 891…).
  guarnizione    «il rivestimento interno e' in EPDM» (832-IG, 833-G, 837-IG, 838-G, 843, 846, 848), «… in PVC» (1001, 1031,
                 1041); «Guarnizione EPDM» (100-VG, 111-VG), «Guarnizione montata O-RING in EPDM» (100-C), «Materiale
                 guarnizione: teflon» (145)
  temperatura    100-C e 133-EPDM -30÷120 °C; 833-G, 838-G -30÷100 °C; 849 -30÷120 °C; 1045, 1050 -40÷100 °C; 133-C max 110 °C;
                 145 e 150 max 80 °C; 147 max 110 °C; 7001 max 180 °C; slitte 149-09, 149-11, 179-04 -30÷200 °C
  pressione      147 «Pressione massima di esercizio 10 bar»; 7001 «Pressione massima di esercizio 80 Bar» (non le «pressioni di
                 collaudo» di 145 e 150)
  filettatura    «Filettatura UNI - ISO 228/1 CL.B» -> «ISO 228/1»; 290-Z «Filettatura CONICA UNI 339 ISO R7»
  normativa      268, 269, 270, 271 «EN 10241» (dimensioni); raccordi a saldare 700, 720, 740, 750, 751 «UNI EN 10253-1»;
                 891 «ETA 18/0854»; 5120 «ETA-21/0275»; rondelle 119-02, 149-07, 169-02 «UNI 6593, ISO 7089»; 179-02
                 «UNI 5588 (DIN 934)»; 849 «DIN 4109»; 495-MT-DS «UNI EN 14688»; 496-BD «UNI EN 14528»
  fluidi         271 e 268-SP «conforme … al trasporto di acqua potabile» -> «acqua potabile» (NON 630-Z/632-Z: li' la frase
                 riguarda la zincatura)
  colore         «Verniciatura a polvere bianco RAL 9010» / «Verniciata/Plastificata bianco RAL 9010» -> «bianco RAL 9010»;
                 1050 «PVC nero» -> «nero»; blister: colonna RAL della tabella (solo 9010 per i codici del catalogo)
  finitura       813 «Cromatura» -> «cromato» (la descrizione dice «Rame/cromo», lasciato nel nome)
Contraddizioni (valore NON inserito, anche quello del catalogo):
  100-C (100C01, 100C02): catalogo «Riduzione Cromata», pagina «Riduzione DX nichelata» con «Nichelatura UNI EN ISO 4526»
    (e nell'UTILIZZO «riduzione in ottone cromata»): nessuna finitura.
  414-V, 414-V-S, 415-V, 415-V-S: catalogo «Mensole … Verniciate», pagina «mensole plastificate», «Plastificata bianco RAL
    9010»: nessuna finitura (il colore bianco RAL 9010 si').
  178-01: la Serie del catalogo dice inox AISI 304, la pagina «Acciaio INOX A4 AISI 316»: nessun materiale.
  C1207: catalogo «5120-01 Vite Autofilettante M6x55», pagina 5120-01 «Vite per calcestruzzo Ø6 M8/M10 removibile»: pezzi
    diversi, nessun dato del sito.
Nomi diversi fra catalogo e sito (lasciato il nome del catalogo, dati del sito usati perche' riguardano il materiale):
  144-06 «Supporto … Orizzontale» (sito: «Supporto verticale»; il 144-07 e' l'orizzontale); 121-03 «Piastra Angolare 90° A 3
  Bulloni» (sito: «Angolare a 90° a quattro asole»); 406-V «Mensole Telescopiche» (sito: «mensola schiacciata»).
Non usati: zincatura UNI ISO 2081 (la finitura «zincato» c'e' gia'), carichi (colonne a icona), «EI 120/180» del 891, le
  composizioni dei kit, «Materiale: Giuntura … NBR» della 7001 (il catalogo dice gia' «senza amianto»), 806-T «Polipropilene
  grigio» (il catalogo dice «In Tessuto»: non e' una contraddizione, resta la descrizione).
"""
from ..comuni import F
from .oter_fonti_dati import PAGINE, RAL

U = {k: v[0] for k, v in PAGINE.items()}
PAGINA_DI = {}
for _k, (_u, _m, _cc) in PAGINE.items():
    for _c in _cc:
        PAGINA_DI.setdefault(_c, _k)          # 14935/14936 e le flange PN10/PN16 stanno in due pagine: conta la prima

ESCLUSI = {"C1207"}
NO_FINITURA = {"100-C", "414-V", "414-V-S", "415-V", "415-V-S"}
NO_MATERIALE = {"178-01"}

# ambiguita' tra catalogo e sito, per pagina (articolo del sito) o per codice: vanno in oter.AMBIGUE (famiglia «Ambiguità»)
_PLAST = ("Finitura: il catalogo dice «verniciate», il sito «mensole plastificate» («Plastificata bianco RAL 9010»): "
          "finitura non inserita, «verniciate» resta nel nome")
AMBIGUITA_PAGINA = {
    "100-C": "Finitura: il catalogo dice «cromata», il sito «Riduzione DX nichelata» («Nichelatura UNI EN ISO 4526», ma "
             "nell'UTILIZZO «riduzione in ottone cromata»): finitura non inserita, «cromata» resta nel nome",
    "414-V": _PLAST, "414-V-S": _PLAST, "415-V": _PLAST, "415-V-S": _PLAST,
    "178-01": "Materiale: la Serie del catalogo dice acciaio inox AISI 304, il sito «Acciaio INOX A4 AISI 316»: materiale "
              "non inserito",
    "144-06": "Nome: il catalogo dice «Supporto … orizzontale», il sito chiama l'articolo 144-06 «Supporto verticale» (e' il "
              "144-07 l'orizzontale): lasciato il nome del catalogo",
    "121-03": "Nome: il catalogo dice «a 3 bulloni» (come il 121-02), il sito «Angolare a 90° a quattro asole»: lasciato il "
              "nome del catalogo",
    "406-V": "Nome: il catalogo dice «mensole telescopiche», il sito «mensola schiacciata»: lasciato il nome del catalogo",
    "806-T": "Materiale: il catalogo dice «in tessuto», il sito «Polipropilene grigio»: tenuto «tessuto» (puo' essere un "
             "tessuto di polipropilene)",
}
AMBIGUITA_CODICE = {
    "C1207": "Il catalogo dice «5120-01 Vite autofilettante M6x55», la pagina 5120-01 del sito «Vite per calcestruzzo Ø6 M8/M10 "
             "removibile»: pezzi diversi, nessun dato del sito usato",
}


def ambiguita_sito(cod):
    """Frasi di ambiguita' tra catalogo e sito per questo codice."""
    out = [AMBIGUITA_CODICE[cod]] if cod in AMBIGUITA_CODICE else []
    k = PAGINA_DI.get(cod)
    if k in AMBIGUITA_PAGINA and cod not in ESCLUSI:
        out.append(AMBIGUITA_PAGINA[k])
    return out


def _t(lo, hi=None):
    if hi is None:
        return ("max %d °C" % lo, float(lo), "°C")
    return ("%d ÷ %d °C" % (lo, hi), float(hi), "°C")


ISO228 = ("filettatura", "ISO 228/1")
EPDM = ("guarnizione", "EPDM")
BIANCO = ("colore", "bianco RAL 9010")
FATTI = {
    "100-C": [("guarnizione", "O-ring in EPDM"), ("temperatura", _t(-30, 120)), ISO228],
    "100-VG": [EPDM, BIANCO, ISO228], "111-VG": [EPDM, BIANCO, ISO228],
    "100-Z": [ISO228], "111-Z": [ISO228], "122-N": [ISO228],
    "1001": [("guarnizione", "PVC")], "1031": [("guarnizione", "PVC")], "1041": [("guarnizione", "PVC")],
    "1045": [("temperatura", _t(-40, 100))], "1050": [("temperatura", _t(-40, 100)), ("colore", "nero")],
    "133-C": [("temperatura", _t(110))], "133-EPDM": [("temperatura", _t(-30, 120))],
    "145": [("guarnizione", "teflon"), ("temperatura", _t(80)), ISO228],
    "147": [("temperatura", _t(110)), ("pressione", ("10 bar", 10.0, "bar"))],
    "150": [("temperatura", _t(80)), ISO228],
    "7001": [("temperatura", _t(180)), ("pressione", ("80 bar", 80.0, "bar"))],
    "149-09": [("temperatura", _t(-30, 200))], "149-11": [("temperatura", _t(-30, 200))],
    "179-04": [("temperatura", _t(-30, 200))],
    "832-IG": [EPDM], "837-IG": [EPDM], "843": [EPDM], "846": [EPDM], "848": [EPDM],
    "833-G": [EPDM, ("temperatura", _t(-30, 100))], "838-G": [EPDM, ("temperatura", _t(-30, 100))],
    "849": [("temperatura", _t(-30, 120)), ("normativa", "DIN 4109")],
    "268": [ISO228, ("normativa", "EN 10241")], "269": [ISO228, ("normativa", "EN 10241")],
    "270": [ISO228, ("normativa", "EN 10241")],
    "271": [ISO228, ("normativa", "EN 10241"), ("fluidi", "acqua potabile")],
    "268-SP": [ISO228, ("fluidi", "acqua potabile")],
    "290-Z": [("filettatura", "UNI 339 / ISO R7 (conica)")],
    "700": [("normativa", "UNI EN 10253-1")], "720": [("normativa", "UNI EN 10253-1")],
    "740": [("normativa", "UNI EN 10253-1")], "750/90°": [("normativa", "UNI EN 10253-1")],
    "751/90° SS": [("normativa", "UNI EN 10253-1")],
    "891": [("normativa", "ETA 18/0854")], "5120": [("normativa", "ETA-21/0275")],
    "119-02": [("normativa", "UNI 6593, ISO 7089")], "149-07": [("normativa", "UNI 6593, ISO 7089")],
    "169-02": [("normativa", "UNI 6593, ISO 7089")], "179-02": [("normativa", "UNI 5588 (DIN 934)")],
    "495-MT-DS": [("normativa", "UNI EN 14688")], "496-BD/WC": [("normativa", "UNI EN 14528")],
    "813": [("finitura", "cromato")],
    "883": [BIANCO], "402-V": [BIANCO], "403-V": [BIANCO], "404-V": [BIANCO], "406-V": [BIANCO], "408-V": [BIANCO],
    "410-V": [BIANCO], "414-V": [BIANCO], "414-V-S": [BIANCO], "415-V": [BIANCO], "415-V-S": [BIANCO], "419": [BIANCO],
}
for _k in ("240-Z", "241-Z", "245-Z", "246-I", "246-Z", "280-Z", "292-Z", "300-Z", "310-Z", "529-Z", "531-Z",
           "630-Z", "631", "632-Z", "650-N"):
    FATTI.setdefault(_k, []).append(ISO228)
assert all(k in PAGINE for k in FATTI), [k for k in FATTI if k not in PAGINE]


def integra(cod, articolo, at):
    k = PAGINA_DI.get(cod)
    if k is None or cod in ESCLUSI:
        return at
    url = U[k]
    if k in NO_FINITURA:
        at.pop("finitura", None)
    if k in NO_MATERIALE:
        at.pop("materiale", None)
    mat = PAGINE[k][1]
    if mat and "materiale" not in at and k not in NO_MATERIALE:
        at["materiale"] = F(mat, "sito", fonte=url)
    for chiave, v in FATTI.get(k, []):
        if chiave in at:
            continue
        if isinstance(v, tuple):
            at[chiave] = F(v[0], "sito", v[1], v[2], url)
        else:
            at[chiave] = F(v, "sito", fonte=url)
    if cod in RAL and "colore" not in at:
        at["colore"] = F("RAL " + RAL[cod], "sito", fonte=url)
    return at
