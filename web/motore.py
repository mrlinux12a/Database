# -*- coding: utf-8 -*-
"""Motore della RICERCA PER NOME (2026-11-29): si scrive che cosa serve, come lo direbbe un idraulico, e si trova l'articolo.

Come funziona
  * All'avvio del sito (e quando il database cambia) si costruisce in memoria un INDICE di tutti gli articoli: per ogni
    articolo le parole del nome (nomeV1, nomeV2), della famiglia (e della madre, dei tipi in cui sta ANCHE), della gamma /
    modello, del catalogo, della descrizione originale, dei valori degli attributi, e i CODICI (fornitore, interno, EAN).
  * Le MISURE si leggono allo stesso modo nella frase di chi cerca e negli articoli, e diventano "gettoni" uguali per tutte le
    grafie (vedi `misure`):
        pollici   1/2  1/2"  1/2''  ½  mezzo  un mezzo  mezzo pollice  G1/2  Rp 1/2  1/2 pp  1/2 poll  1/2 inch
                  0,5"  0.5 pollici                                               -> p:1/2
                  1.1/4  1-1/4  1 1/4  1"1/4  11/4  1 1/4poll  pollice e un quarto  5/4  cinque quarti  1,25"  -> p:1.1/4
                  1"  un pollice  1 pp  2 pollici  due pollici  6/4 (= 1.1/2)  8/4 (= 2)  10" (cartucce)   -> p:1  p:2
                  3/4x1/2  1x3/4  M10x1/2"F  Ø3/4"Mx1/2"F (anche negli articoli)  -> tutte e due le misure
        diametro  Ø20  ø 20  d20  d.20  diam 20  diametro 20  fi 20  φ20  diametro esterno 20  -> d:20
                  (20mm, 20 mm = Ø20 OPPURE 20 mm)
        DN / PN   DN20  dn 20  /  PN16  pn 10/16                         -> dn:20  /  pn:16
        filetto   M10  m 10  M8/M10                                      -> m:10
        maschio / femmina  maschio  femmina  fem  masc  M/F  mf  m-f  mxf  F/F  ff  f-f  fxf  f.f.  bimaschio  1/2F
                  1/2" m  1/2 mm (dopo un pollice = maschio/maschio)       -> sx:m  sx:f  sx:mf  sx:ff  sx:mm
        altro     3 bar  16 atm  230 V  1500 W  90°  90 gradi  novanta gradi  3 vie  tre vie  300 mm  30 cm  1 metro e mezzo
    I numeri si possono scrivere a parole («sedici per due», «curva a novanta»). Un numero scritto da solo («tee 20»,
    «valvola 1») vale per tutte le misure possibili: Ø, DN, pollici, mm, angolo... (l'ordine mette prima chi ha quel valore
    come attributo). Misure che per un idraulico sono la stessa valgono anche loro, ma dopo: 3/4" ~ DN20 ~ Ø26,9 del tubo
    d'acciaio. Un valore dentro un campo di un attributo vale («collare 28» -> collare 25-30 mm, «3 bar» -> campo 1÷6 bar).
  * Chi scrive come parla («mi serve una valvola…», «cerco», «avete», «c'è») non cerca quelle parole (STOP).
  * Le PAROLE si confrontano per radice (valvola = valvole, tubo = tubi, bianco = bianchi, doppia = doppio), con i
    sinonimi di sinonimi_ricerca.json e i nomi alternativi delle famiglie di alias_famiglie.json («clapet» = Valvola di
    ritegno). Una parola che non c'e' in nessun articolo si completa (press -> pressare, pressatrice) o si corregge se e'
    scritta male (valvla -> valvola), tranne le parole giuste che i cataloghi non hanno («conosciute» in
    sinonimi_ricerca.json: canapa, marche che non vendiamo).
  * Tutte le parole devono esserci (E). Se insieme non danno niente, si toglie la parola che blocca e si dice quale (prima
    le parole corrette o trovate solo nella descrizione, poi le misure, per ultimo il tipo di prodotto).
  Prova della lettura senza database: prova_lettura.py; registro delle ricerche vere: web/server.py + rivedi_ricerche.py.
  * ORDINE: prima chi ha le parole nel nome della famiglia / del tipo, poi nel nome dell'articolo, poi negli attributi, poi
    nella descrizione; a parita', il nome piu' corto (piu' vicino a quello che si e' scritto).
Gli alias e i sinonimi servono solo a TROVARE: non sono attributi e non si mostrano come dati del prodotto (regola 1).
"""
import array
import bisect
import json
import os
import re
import threading
import time
import unicodedata

import prodotti  # chiave del prodotto (articoli con lo stesso nome, web/prodotti.py)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_ALIAS = os.path.join(BASE, "alias_famiglie.json")
FILE_SINONIMI = os.path.join(BASE, "sinonimi_ricerca.json")

# ---- pesi: dove si trova la parola nell'articolo ---------------------------------------------------------------------
P_FAMIGLIA, P_ANCHE, P_V2, P_V1, P_BASE, P_ATTR, P_MISURA_ATTR, P_CATALOGO, P_CODICE, P_SERIE, P_DESCR = (
    10, 7, 6, 5, 5, 3, 5, 3, 3, 1, 1)
P_PARENTESI = 4                   # parole tra parentesi nel nome del tipo («… a saldare (acciaio, rame)»): sono un elenco, non il tipo
NON_TIPI = {"Ambiguità"}          # famiglie che non sono un tipo di prodotto (la «Ambiguità» raccoglie i dubbi)
CHIAVI_TESTO_NO = {"ean"}         # valori che non si spezzano in parole (vanno solo tra i codici)

STOP = {"a", "ad", "al", "ai", "agli", "alla", "alle", "allo", "c", "con", "col", "da", "dal", "dalla", "dalle", "dai",
        "dagli", "dei", "del", "della", "delle", "dello", "degli", "di", "e", "ed", "gli", "i", "il", "in", "nel", "nella",
        "nei", "la", "le", "lo", "l", "per", "su", "sul", "sulla", "un", "una", "uno", "o", "od", "x", "tipo", "mod"}
# chi scrive come parla («mi serve una valvola», «cerco», «avete…»): parole che in nessun articolo ci sono (controllato
# sul database il 2026-11-30; «ti», «te», «ce», «ne» invece ci sono: tee, marcatura CE). Prima «serve» si correggeva in
# «serie» e «cerco» si completava in «cercafughe».
STOP |= {"mi", "me", "ho", "hai", "ha", "abbiamo", "avete", "hanno", "serve", "servono", "servirebbe", "servirebbero",
         "cerco", "cercavo", "cerchiamo", "cercando", "vorrei", "voglio", "volevo", "vorremmo", "bisogno", "bisogna", "dammi",
         "datemi", "mandami", "mandatemi", "trovami", "mostrami", "dimmi", "quanto", "quanta", "quanti", "quante", "costa",
         "costano", "costo", "prezzo", "prezzi", "listino", "disponibile", "disponibili", "disponibilita", "che", "chi",
         "come", "dove", "quale", "quali", "qualcosa", "qualche", "anche", "grazie", "ciao", "salve", "buongiorno",
         "buonasera", "favore", "cortesia", "esiste", "esistono", "sono", "ordinare", "vedere"}

NUM = r"\d+(?:[.,]\d+)?"


# ======================================================================================================================
# testo
# ======================================================================================================================
_FRAZ = {"½": " 1/2 ", "¼": " 1/4 ", "¾": " 3/4 ", "⅛": " 1/8 ", "⅜": " 3/8 ", "⅝": " 5/8 ", "⅞": " 7/8 "}


def normalizza(s):
    """Minuscolo, senza accenti (resta ø), virgolette dei pollici uniformi (" ” ″ '' -> "), × -> x, ÷ -> -."""
    s = (s or "").lower()
    for k, v in _FRAZ.items():
        s = s.replace(k, v)
    s = s.replace("’", "'").replace("‘", "'").replace("´", "'").replace("`", "'").replace("′", "'")
    s = s.replace("''", '"').replace("”", '"').replace("“", '"').replace("″", '"').replace("＂", '"').replace("×", "x")
    s = s.replace("÷", "-").replace("–", "-").replace("—", "-").replace("Φ".lower(), "ø").replace("⌀", "ø")
    s = s.replace("ϕ", "ø")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return _A_T.sub(" a tee", s)


_A_T = re.compile(r"\s+a\s+t\b(?![\'.])")


def radice(w):
    """Radice di una parola fatta di sole lettere: singolare e plurale, maschile e femminile si trovano a vicenda
    (valvola/valvole -> valvol, tubo/tubi -> tub, bianco/bianchi/bianca/bianche -> bianc, accessorio/accessori -> accessor,
    doppio/doppia/doppie -> dopp). Parole corte (tee, gas, via) e con cifre restano come sono."""
    if not w.isalpha() or len(w) < 4:
        return w
    if len(w) >= 5 and w.endswith(("che", "chi", "ghe", "ghi")):
        return w[:-2]
    if len(w) >= 6 and w.endswith(("io", "ia", "ie")):
        return w[:-2]
    if w[-1] in "aeiou":
        return w[:-1]
    return w


def numero(t):
    """'2,5' -> '2.5', '20.0' -> '20', '050' -> '50' (forma unica per confrontare)."""
    t = t.replace(",", ".")
    try:
        x = float(t)
    except ValueError:
        return t
    return str(int(x)) if x == int(x) else ("%g" % x)


def _pollice(intero, fraz):
    return (intero + "." + fraz) if intero else fraz


# ---- la frase di chi cerca, prima di leggere le misure ----------------------------------------------------------------
_PAROLE_NUM = {"un": "1", "uno": "1", "una": "1", "due": "2", "tre": "3", "quattro": "4", "cinque": "5", "sei": "6"}


def _numeri_a_parole():
    """{'due': '2', 'sedici': '16', 'ventisei': '26', 'novanta': '90', 'centodieci': '110', ...} da 2 a 999 («un», «uno»,
    «una» no: sono articoli). Chi detta al telefono scrive «curva a novanta gradi», «multistrato sedici per due»."""
    unita = ["", "uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove"]
    dieci = ["dieci", "undici", "dodici", "tredici", "quattordici", "quindici", "sedici", "diciassette", "diciotto",
             "diciannove"]
    decine = ["", "", "venti", "trenta", "quaranta", "cinquanta", "sessanta", "settanta", "ottanta", "novanta"]

    def sotto100(n):
        if n < 10:
            return unita[n]
        if n < 20:
            return dieci[n - 10]
        d, u = divmod(n, 10)
        if u in (1, 8):
            return decine[d][:-1] + unita[u]           # ventuno, ventotto
        return decine[d] + unita[u]
    out = {}
    for n in range(2, 1000):
        c, r = divmod(n, 100)
        testa = "" if not c else ("cento" if c == 1 else unita[c] + "cento")
        forme = [testa + (sotto100(r) if r else "")]
        if c and r and sotto100(r)[0] in "ou":         # centotto, centottanta, centuno
            forme.append(testa[:-1] + sotto100(r))
        for f in forme:
            out[f] = str(n)
    return out


_NUMERI_PAROLE = _numeri_a_parole()
_RX_LETTERE = re.compile(r"[a-z]+")
_RX_ELISIONE = re.compile(r"\b(?:l|d|dell|dall|nell|sull|all|dagl|degl|negl|un|c|quest|quell)'")
# abbreviazioni e modi di scrivere di chi cerca (solo nella frase di chi cerca, prima di leggere le misure)
_ABBREV_DOMANDA = [(re.compile(a), b) for a, b in [
    (r"\bbi-?maschi[oe]?\b", " maschio maschio "),                # nipplo bimaschio
    (r"\bbi-?femmin[ae]\b", " femmina femmina "),
    (r"(?<![a-z])femm?\.?(?![a-z])", " femmina "),                # 1/2 fem, 1/2 femm.
    (r"(?<![a-z])masch?\.?(?![a-z])", " maschio "),               # 3/4 masc
    (r"(?<![a-z0-9])fi\s*(?=\d)", "ø"),                            # fi 20 = Ø20 (dal greco φ)
    # un intero accanto a un pollice con la «x» e' un pollice anche lui: «tee 1x3/4» = 1" x 3/4", «3/4x1» = 3/4" x 1"
    (r'(?<![\d./,])([1-6])(?=\s*x\s*\d{1,2}/\d)', r'\1"'),
    (r'((?:/\d{1,2})"?\s*x\s*)([1-6])(?![\d./,"])', r'\1\2"'),
]]


def _prepara_domanda(s):
    """La frase (gia' normalizzata) con le elisioni tolte (l'attacco, c'e'), i numeri detti a parole in cifre (novanta ->
    90; non «un/uno/una») e le abbreviazioni sciolte (fem -> femmina, bimaschio -> maschio maschio, fi 20 -> Ø20)."""
    s = _RX_ELISIONE.sub(" ", s)
    s = _RX_LETTERE.sub(lambda m: _NUMERI_PAROLE.get(m.group(0), m.group(0)), s)
    for rx, nuovo in _ABBREV_DOMANDA:
        s = rx.sub(nuovo, s)
    return s


# «Ø esterno 14», «diametro interno 20», «Ø est. 20»: il Ø e' il numero. Negli articoli la parola resta davanti («esterno
# ø14»), nella frase di chi cerca si toglie (chi scrive «diametro esterno 20» vuole il Ø20, anche se l'articolo non dice
# «esterno»).
_RX_DIAM_QUALE = re.compile(r"(ø|diam(?:etr[oi])?\.?)\s*(est(?:erno)?|int(?:erno)?|nom(?:inale)?)\.?\s*(?=\d)")
# (regex, sostituzione) per la frase di chi cerca E per gli articoli, prima di leggere le misure
_PREPARA = [(re.compile(a), b) for a, b in [
    # «1 1-4''» = 1 1/4" (con il trattino al posto della barra, solo con il segno del pollice)
    (r'(?<![\d./,-])([1357])-([248])(?=\s*")', r"\1/\2"),
    # «DN 1/2», «dn 3/4»: chi scrive cosi' intende il pollice
    (r"(?<![a-z0-9])dn\s*\.?\s*(?=[1-9](?:[.\-\s]?[1-9])?/\d)", " "),
]]

# unita' dei pollici scritte come capita: «1/2 poll», «1 1/4poll» (RS Components), «3/4pp», «1/2 inch», «2 pollici».
# Diventano il segno ". «pp» e «pol» solo dopo una frazione o un numero piccolo: «tubo 20 pp» e' polipropilene.
# Dopo una misura valgono anche scritte male: polll, polo, polici, pollico (ma non polietilene, polipropilene).
_U_TOLLERANTE = r'(?:pol{1,3}(?:i?c[eio]|ici|[ioe])?|pp|inch(?:es)?)\.?(?![a-z])'
_UNITA_POLLICE = [(re.compile(a), b) for a, b in [
    (r'(?<=/\d)\s*' + _U_TOLLERANTE, '"'),
    (r'(?<=/\d\d)\s*' + _U_TOLLERANTE, '"'),
    (r'(?<![\d.,/])((?:[1-6]|0)(?:[.,]\d{1,3})?)\s*' + _U_TOLLERANTE, r'\1"'),
    (r'(?<![\d.,/])(\d{1,2})\s*(?:pollic[ei]|poll|inch(?:es)?)\.?(?![a-z])', r'\1"'),
]]


def _quarti(n):
    """5 -> '1.1/4', 6 -> '1.1/2', 8 -> '2' (quarti di pollice: 5/4" = 1"1/4)."""
    i, r = divmod(int(n), 4)
    f = {0: "", 1: "1/4", 2: "1/2", 3: "3/4"}[r]
    return (str(i) + ("." + f if f else "")) if i else f


def _misto(m):
    """«1 e mezzo», «un pollice e un quarto», «2" e 1/2» -> p:1.1/2 ..."""
    i = _PAROLE_NUM.get(m.group("i") or "1", m.group("i") or "1")
    f = re.sub(r"\s+", " ", m.group("f"))
    f = {"mezzo": "1/2", "quarto": "1/4", "quarti": "1/4", "3 quarti": "3/4", "tre quarti": "3/4"}.get(f, f)
    return {"p:" + i + "." + f}


_U_POLL = r'(?:"|pollic[ei]\b|poll?\b\.?|pp\b\.?|inch(?:es)?\b)'
# (regex, gettoni): la misura detta a parole diventa SUBITO un gettone (se si riscrivesse in cifre, «un pollice 3/4» si
# leggerebbe 1.3/4 e «2" mezzo» 2.1/2). Solo nella frase di chi cerca.
_DETTE = [
    # pollice e mezzo / uno e un quarto / 2" e 1/2 / due pollici e mezzo (i numeri a parole sono gia' cifre, tranne «un»)
    (r'(?<![\d/.,])(?:\b(?P<i>un|uno|[1-4])\s*' + _U_POLL + r'?|\b(?:un\s+)?pollic[ei])\s+e\s+(?:un\s+|1\s+)?'
     r'(?P<f>mezzo|quart[oi]|1/2|1/4|3/4|(?:3|tre)\s+quarti)\b', _misto),
    (r"\b(un|uno|[1-9])\s+metr[oi]\s+e\s+mezzo\b",               # «un metro e mezzo» = 1,5 m, non mezzo pollice
     lambda m: {"mm:" + str(int(_PAROLE_NUM.get(m.group(1), m.group(1))) * 1000 + 500)}),
    (r"\bmezzo\s+metro\b", {"mm:500"}),
    (r"\bmezzo\s+pollice\b", {"p:1/2"}),
    # «mezzo manicotto», «mezzo giunto» sono pezzi, non misure
    (r"\bmezzo\b(?!\s+(?:manicott|giunt|tub|bocchetton|raccord|nippl|tee|curv|gomit|metr|cartell))", {"p:1/2"}),
    # «cinque quarti», «sei quarti» = 5/4" e 6/4" = 1"1/4 e 1"1/2 (anche «otto quarti» = 2")
    (r"\b(?P<n>[5-9]|10)\s*quart[io](?:\s+di\s+pollice)?\b", lambda m: {"p:" + _quarti(m.group("n"))}),
    (r"\b(?:tre|3)\s*quart[io](?:\s+di\s+pollice)?\b", {"p:3/4"}),
    (r"\b(?:un|1)\s+quart[oi](?:\s+di\s+pollice)?\b", {"p:1/4"}),
    (r"\b(?:tre|3)\s*ottav[io](?:\s+di\s+pollice)?\b", {"p:3/8"}),
    (r"\b(?:un|1)\s+ottav[oi](?:\s+di\s+pollice)?\b", {"p:1/8"}),
    (r"\b(?:cinque|5)\s*ottav[io](?:\s+di\s+pollice)?\b", {"p:5/8"}),
    # «un pollice», «2 pollici», «2pp» (il segno " lo legge _m_intero: '2"1/2' e' 2"1/2, non 2" e 1/2")
    (r'(?<![/.,\d])\b(un|uno|due|tre|quattro|cinque|sei|[1-9])\s*(?:pollic[ei]\b|poll?\b\.?|pp\b\.?|inch(?:es)?\b)'
     r'(?![\s"]*\d/\d)', lambda m: {"p:" + _PAROLE_NUM.get(m.group(1), m.group(1))}),
    # «pollice» da solo = 1", ma non dopo una misura: «1/2 pollice», «0,5 pollice» sono l'unita' della misura davanti
    # (prima «valvola sfera 1/2 pollice» cercava 1/2" E 1", non trovava niente e toglieva il 1/2: 2026-11-30)
    (r'(?<![\d"]\s)(?<![\d"]\s\s)(?<![\d"])(?<!\d\sdi\s)\bpollice\b', {"p:1"}),
    (r"\b(due|tre|quattro)\s+vie\b", lambda m: {"vie:" + _PAROLE_NUM[m.group(1)]}),
    (r"\bdoppi[ao]\s+femmin[ae]\b", {"sx:f", "sx:ff"}),
    (r"\bdoppi[ao]\s+maschi[oe]?\b", {"sx:m", "sx:mm"}),
]
_DETTE = [(re.compile(a), b) for a, b in _DETTE]


# ---- misure con le cifre: (regex, funzione(match, domanda) -> [alternative]) ------------------------------------------
def _sesso(*lati):
    """['m','f'] -> gettoni sx: un lato maschio e uno femmina = sx:m, sx:f, sx:mf."""
    lati = [x for x in lati if x]
    out = {"sx:" + x for x in lati}
    if len(lati) >= 2:
        coppia = "".join(sorted(lati[:2]))       # fm -> fm? ordinata: 'fm' -> 'fm'; usiamo mf/ff/mm
        out.add("sx:" + {"fm": "mf", "mf": "mf", "ff": "ff", "mm": "mm"}[coppia])
    return out


# maschio / femmina dopo la misura: 1/2F, 1/2 m, 3/4 ff, 3/4 m/f, 3/4 m-f, 3/4 mxf, 3/4 m.f., 1/2 mm (dopo un pollice
# «mm» e' maschio/maschio, non millimetri)
# (non la lettera prima di «maschio» / «femmina»: «3/4 m femmina» e' la coppia, la legge _m_mf)
SUFF_SESSO = r'(?:\s*(?P<sx>[mf])(?:\s*[/\-.x]?\s*(?P<sx2>[mf]))?\.?(?=$|[^a-z0-9]|x)(?!\s*[/\-x]?\s*(?:maschi|femmin)))?'
# prima di un pollice: niente cifre o lettere attaccate, ma si' la «x» di una misura doppia (3/4x1/2, Ø22x3/4", M10x1/2",
# 1/2"Mx3/8"). Prima il pollice dopo la «x» non si leggeva: «riduzione 3/4x1/2» cercava «x1» e 2.
_PRIMA_POLL = r'(?:(?<![\d./,a-z])|(?<=[\d"mf]x))'
_MISURE = []


def _misura(rx, solo_domanda=False):
    def dec(f):
        _MISURE.append((re.compile(rx), f, solo_domanda))
        return f
    return dec


@_misura(r'(?<![\d./,])(?P<i>[12])(?P<f>1/[24])(?![\d/])' + r'(?:\s*")?' + SUFF_SESSO)      # 11/4 11/2 21/2 (Tirinnanzi)
def _m_tirinnanzi(m, dom):
    return [{"p:" + m["i"] + "." + m["f"]} | _sesso(m["sx"], m["sx2"])]


_DECIMALI = {"125": "1/8", "25": "1/4", "375": "3/8", "5": "1/2", "625": "5/8", "75": "3/4", "875": "7/8"}


@_misura(_PRIMA_POLL + r'(?P<i>\d{1,2})[.,](?P<d>125|25|375|5|625|75|875)0*(?![\d/])\s*(?:"|pollic[ei]\b)' + SUFF_SESSO)
def _m_pollice_decimale(m, dom):
    """Pollici con i decimali, come li scrive chi non usa le frazioni: 0,5" / 0.5 pollici = 1/2", 1,25" = 1.1/4"."""
    i = m["i"].lstrip("0")
    return [{"p:" + _pollice(i, _DECIMALI[m["d"]])} | _sesso(m["sx"], m["sx2"])]


# quarti di pollice «impropri»: 5/4" = 1"1/4, 6/4" = 1"1/2, 8/4" = 2" (Geberit «Sifone bidet Ø5/4"x32mm»). Negli articoli
# solo con il segno del pollice; nella frase di chi cerca anche senza («valvola sfera 6/4»).
@_misura(_PRIMA_POLL + r'(?P<n>[5-9]|10)/4(?![\d/])\s*"' + SUFF_SESSO)
def _m_quarti(m, dom):
    return [{"p:" + _quarti(m["n"])} | _sesso(m["sx"], m["sx2"])]


@_misura(_PRIMA_POLL + r'(?P<n>[5-9]|10)/4(?![\d/])' + SUFF_SESSO, solo_domanda=True)
def _m_quarti_domanda(m, dom):
    return [{"p:" + _quarti(m["n"])} | _sesso(m["sx"], m["sx2"])]


@_misura(_PRIMA_POLL + r'(?:(?:g|r|rp|rc)\s?)?(?:(?P<i>[1-9])(?:\s*[.\-]\s*|\s+e\s+|"(?=\d)|\s+))?(?P<f>[1357]/(?:2|4|8|16))(?![\d/])'
         r'(?:\s*"|\s+(?:di\s+)?pollic[ei]\b)?' + SUFF_SESSO)
def _m_frazione(m, dom):
    return [{"p:" + _pollice(m["i"], m["f"])} | _sesso(m["sx"], m["sx2"])]


@_misura(r'(?<![\d./,])(?:(?:g|r|rp|rc)\s?)?(?P<i>1\d|20|[1-9])\s*"' + SUFF_SESSO)       # 1" ... 20" (cartucce 10", 20")
def _m_intero(m, dom):
    return [{"p:" + m["i"]} | _sesso(m["sx"], m["sx2"])]


@_misura(r'(?<![a-z0-9])dn\s*\.?\s*(?P<n>\d+)')
def _m_dn(m, dom):
    return [{"dn:" + numero(m["n"])}]


@_misura(r'(?<![a-z0-9])pn\s*\.?\s*(?P<a>' + NUM + r')(?:\s*[/\-]\s*(?P<b>\d+))?')
def _m_pn(m, dom):
    return [{"pn:" + numero(m["a"])} | ({"pn:" + numero(m["b"])} if m["b"] else set())]


@_misura(r'(?<![a-z0-9])m\s?(?P<n>[3-9]|[1-5]\d|6[0-4])(?:\s*x\s*(?P<p>' + NUM + r'))?(?![\d.,])(?!\s*(?:mm|cm|vie)\b)')
def _m_metrico(m, dom):
    return [{"m:" + numero(m["n"])}]


@_misura(r'(?:ø|(?<![a-z0-9])diam(?:etr[oi])?\.?|(?<![a-z0-9])d\.|(?<![a-z0-9])d(?=\s?\d)|(?<![a-z0-9])phi)\s*'
         r'(?P<n>' + NUM + r')(?P<resto>(?:\s*[x/\-]\s*' + NUM + r'(?![\d"/]))*)\s*(?:mm\b)?')
def _m_diametro(m, dom):
    nums = [m["n"]] + re.findall(NUM, m["resto"] or "")
    return [{"d:" + numero(x)} for x in nums]


@_misura(r'(?<![\d.,])(?P<n>' + NUM + r')(?P<resto>(?:\s*x\s*' + NUM + r')*)\s*(?P<u>mm|cm|mt|metri|metro)\b')
def _m_lunghezza(m, dom):
    f = {"mm": 1, "cm": 10, "mt": 1000, "metri": 1000, "metro": 1000}[m["u"]]
    out = []
    for x in [m["n"]] + re.findall(NUM, m["resto"] or ""):
        v = numero(str(float(x.replace(",", ".")) * f))
        out.append({"mm:" + v, "d:" + v} if dom and f == 1 else {"mm:" + v})
    return out


@_misura(r'(?<![\d.,])(?P<n>' + NUM + r')\s*(?:l|lt|litri|litro)\b(?!\s*/|\.\s*\d)')
def _m_litri(m, dom):
    return [{"l:" + numero(m["n"])}]


@_misura(r'(?<![\d.,])(?P<n>' + NUM + r')\s*(?P<u>mbar|bar|atm|atmosfere?)\b')
def _m_bar(m, dom):
    """3 bar, 300 mbar; «16 atm», «6 atmosfere» (come si diceva una volta) valgono come bar."""
    return [{("mbar:" if m["u"] == "mbar" else "bar:") + numero(m["n"])}]


@_misura(r'(?<![\d.,])(?P<n>\d+)\s*(?:v|volt|vac|vdc)\b')
def _m_volt(m, dom):
    return [{"v:" + numero(m["n"])}]


@_misura(r'(?<![\d.,])(?P<n>' + NUM + r')\s*(?P<u>kw|w|watt)\b')
def _m_watt(m, dom):
    v = float(m["n"].replace(",", ".")) * (1000 if m["u"] == "kw" else 1)
    return [{"w:" + numero(str(v))}]


@_misura(r'(?<![\d.,])(?P<n>\d+)\s*(?P<u>°\s*c\b|°|gradi\s+c\b|gradi\b)')
def _m_gradi(m, dom):
    n = numero(m["n"])
    if m["u"].endswith("c"):
        return [{"t:" + n}]
    return [{"g:" + n, "t:" + n}] if dom else [{"g:" + n}]


@_misura(r'(?<![\d.,])(?P<n>\d)\s*vie\b')
def _m_vie(m, dom):
    return [{"vie:" + m["n"]}]


# anche con una lettera sola e la «x» («maschio f», «m femmina», «f maschio», «maschio x femmina»: registro 2026-12-07,
# «valvola a sfera mezzo pollice mascio f» cercava maschio E femmina, 60 articoli invece dei 221 di «mf»)
@_misura(r'\bmaschi[oe]?\s*[/\-x]?\s*(?:femmin[ae]|f)\b|\bfemmin[ae]\s*[/\-x]?\s*(?:maschi[oe]?|m)\b'
         r'|(?<![a-z0-9])m\s*[/\-x]?\s*femmin[ae]\b|(?<![a-z0-9])f\s*[/\-x]?\s*maschi[oe]?\b')
def _m_mf(m, dom):
    return [_sesso("m", "f")]


@_misura(r'\bfemmin[ae]\s*[/\-]?\s*femmin[ae](?:\s*[/\-]?\s*femmin[ae])?\b')
def _m_ff(m, dom):
    return [_sesso("f", "f")]


@_misura(r'\bmaschi[oe]?\s*[/\-]?\s*maschi[oe]?(?:\s*[/\-]?\s*maschi[oe]?)?\b')
def _m_mm(m, dom):
    return [_sesso("m", "m")]


@_misura(r'\bmaschi[oe]?\b')
def _m_m(m, dom):
    return [{"sx:m"}]


@_misura(r'\bfemmin[ae]\b')
def _m_f(m, dom):
    return [{"sx:f"}]


@_misura(r'(?<![a-z0-9])(?P<a>[mf])\s*[/\-.x]\s*(?P<b>[mf])\.?(?![a-z0-9])')      # m/f, f-f, fxf, mxf, m.f.
def _m_mf_sigla(m, dom):
    return [_sesso(m["a"], m["b"])]


# nella domanda anche staccate da uno spazio: «mezzo pollice m f», «f f», «m m» (dopo un pollice in cifre lo legge gia'
# SUFF_SESSO; negli articoli no: «m» puo' essere metri)
@_misura(r'(?<![a-z0-9])(?P<a>[mf])\s+(?P<b>[mf])\.?(?![a-z0-9])', solo_domanda=True)
def _m_mf_staccate(m, dom):
    return [_sesso(m["a"], m["b"])]


_SIGLE_SESSO = re.compile(r'(?<![a-z0-9.,])(ff|mf|fm|mm)(?![a-z0-9])')     # nella domanda: «valvola ff», «nipplo mm»
_SIGLE_SESSO_ART = re.compile(r'(?<![a-z0-9.,/])(ff|mf|fm)(?![a-z0-9/])')    # negli articoli («mm» = millimetri)
_NUMERO = re.compile(r'(?<![a-z0-9.,/])(' + NUM + r')(?![\d/])')
_PAROLA_VERA = re.compile(r"[a-z]{3,}")
_PAROLA = re.compile(r"\d+[.,]\d+(?![\d.,a-z])|[a-zø0-9]+(?:[-'][a-zø0-9]+)*")
ANGOLI = {"15", "30", "45", "60", "67", "87", "88", "90", "135", "180"}
PN_TIPICI = {"6", "10", "16", "25", "40"}
VOLT_TIPICI = {"12", "24", "230", "400"}
# pollice -> DN nominale e Ø esterno del tubo d'acciaio filettato (EN 10255 / ISO 65). Servono solo a TROVARE: chi scrive
# «valvola DN20» trova anche le valvole da 3/4" (e chi scrive 3/4" anche le DN20), dopo quelle scritte come lui.
POLLICE_DN = {"1/8": "6", "1/4": "8", "3/8": "10", "1/2": "15", "3/4": "20", "1": "25", "1.1/4": "32", "1.1/2": "40",
              "2": "50", "2.1/2": "65", "3": "80", "4": "100", "5": "125", "6": "150"}
DN_POLLICE = {v: k for k, v in POLLICE_DN.items()}
POLLICE_OD = {"1/8": "10.2", "1/4": "13.5", "3/8": "17.2", "1/2": "21.3", "3/4": "26.9", "1": "33.7", "1.1/4": "42.4",
              "1.1/2": "48.3", "2": "60.3", "2.1/2": "76.1", "3": "88.9", "4": "114.3", "5": "139.7", "6": "168.3"}
OD_POLLICE = {v: k for k, v in POLLICE_OD.items()}
# un numero con i decimali scritto da solo puo' essere un pollice: «valvola 1,25» = 1"1/4
DECIMALI_POLLICE = {"0.125": "1/8", "0.25": "1/4", "0.375": "3/8", "0.5": "1/2", "0.75": "3/4", "1.25": "1.1/4",
                    "1.5": "1.1/2", "2.5": "2.1/2"}


def _equivalenti(gettoni):
    """Le misure che per un idraulico sono la stessa: [(gettone, qualita')] (3/4" ~ DN20 ~ Ø26,9 del tubo d'acciaio)."""
    out = []
    for g in gettoni:
        k, _, v = g.partition(":")
        if k == "p":
            if v in POLLICE_DN:
                out.append(("dn:" + POLLICE_DN[v], 0.8))
            if v in POLLICE_OD:
                out.append(("d:" + POLLICE_OD[v], 0.7))
        elif k == "dn" and v in DN_POLLICE:
            out.append(("p:" + DN_POLLICE[v], 0.8))
        elif k == "d" and v in OD_POLLICE:
            out.append(("p:" + OD_POLLICE[v], 0.7))
    return [x for x in out if x[0] not in gettoni]


def misure(testo, domanda=False):
    """-> (resto del testo, [(testo trovato, {gettoni alternativi})]). `domanda`=True per la frase di chi cerca (alcune
    scritte valgono di piu': «20 mm» puo' essere un Ø; «ff» da sola = femmina/femmina)."""
    s = normalizza(testo)
    if domanda:
        s = _prepara_domanda(s)
    if "est" in s or "int" in s or "nom" in s:
        s = _RX_DIAM_QUALE.sub(r"\1 " if domanda else r"\2 \1 ", s)
    if "dn" in s or "-" in s:
        for rx, nuovo in _PREPARA:
            s = rx.sub(nuovo, s)
    trovate = []
    if domanda:
        for rx, gettoni in _DETTE:
            def detta(m, gettoni=gettoni):
                trovate.append((m.group(0).strip(), gettoni(m) if callable(gettoni) else set(gettoni)))
                return " § "
            s = rx.sub(detta, s)
    if "pol" in s or "pp" in s or "inch" in s:              # dopo i modi di dire («un pollice e mezzo»)
        for rx, nuovo in _UNITA_POLLICE:
            s = rx.sub(nuovo, s)
    for rx, f, solo_domanda in _MISURE:
        if solo_domanda and not domanda:
            continue

        def sost(m):
            for alt in f(m, domanda):
                if alt:
                    trovate.append((m.group(0).strip(), alt))
            return " § "
        s = rx.sub(sost, s)
    def sigla(m):
        trovate.append((m.group(1), _sesso(*m.group(1))))
        return " § "
    s = (_SIGLE_SESSO if domanda else _SIGLE_SESSO_ART).sub(sigla, s)
    return s, trovate


def parole(testo):
    """Parole del testo (gia' senza le misure): radici; le parole con trattino danno anche la parola unita (pe-x -> pex,
    o-ring -> oring); le sigle lettere+cifre restano intere (upm3, r553fk, sigma20) e danno anche i pezzi."""
    out = ["n:" + numero(x) for x in re.findall(r"(?<![\d.,])\d+[.,]\d+(?![\d.,])", testo)]
    for w in _PAROLA.findall(testo):
        if w[0].isdigit() and re.fullmatch(r"\d+[.,]\d+", w):         # 220.40 -> 220.4, e anche 220 e 40
            out += ["n:" + numero(w)] + ["n:" + numero(x) for x in re.split(r"[.,]", w)]
            continue
        pezzi = re.split(r"[-']", w)
        if len(pezzi) > 1:
            unita = "".join(pezzi)
            if len(unita) <= 12:
                out.append(unita if not unita.isalpha() else radice(unita))
        for p in pezzi:
            if not p:
                continue
            if p.isdigit():
                out.append("n:" + numero(p))
            elif p.isalpha():
                out.append(radice(p))
            else:
                out.append(p)
                for q in re.findall(r"[a-zø]+|\d+", p):
                    out.append("n:" + numero(q) if q.isdigit() else radice(q))
    return out


def codice_norm(c):
    return re.sub(r"[\s.\-_/]", "", (c or "").lower())


_PREP_TESTA = re.compile(r"\s(?:per|di|da|a|al|alla|alle|ai|con|in|del|della|delle|dei|degli|e|su|sul|sulla|tra|fra)\s|[(,]")


def parole_testa(nome, prime=False):
    """Le parole (radici) che dicono CHE COSA e' un tipo di prodotto: quelle prima di «per / di / a / con / (»
    («Guarnizione per raccordi e bocchettoni» -> guarnizion; «Curva / Gomito a pressare» -> curv, gomit).
    prime=True: solo la PRIMA parola della testa e di ogni sua alternativa con «/» («Curva / gomito» -> curv, gomit;
    «Supporto curva 90°» -> support: «curva» c'e' ma non e' il prodotto)."""
    if not nome:
        return set()
    t = _PREP_TESTA.split(" " + normalizza(nome) + " ")[0]
    if prime:
        out = set()
        for parte in t.split("/"):
            ws = [g for g in parole(misure(parte)[0]) if g not in STOP and not g.startswith("n:")]
            if ws:
                out.add(ws[0])
        return out
    return {g for g in parole(misure(t)[0]) if g not in STOP and not g.startswith("n:")}


def gruppi_nome(nome):
    """I pezzi del nome di un tipo che chi cerca puo' scrivere, fuori dalle parentesi: [insieme di gettoni]. Le due parole
    ai lati di « / » sono un pezzo solo (vale l'una o l'altra: «Curva / gomito», «a compressione / meccanico»); una misura
    del nome («90°», «3 vie») e' un pezzo con i suoi gettoni. Servono a dire quanto il nome di un tipo e' piu' lungo di
    quello che si e' scritto («vite» -> prima i tipi della madre Vite, poi la Vite prolungata / tronchetto)."""
    if not nome:
        return []
    fuori, _ = _parentesi(nome)
    out, misure_nome = [], []
    for k, parte in enumerate(re.split(r"\s*/\s*", normalizza(fuori))):
        resto, trovate = misure(parte)
        misure_nome += [set(alt) for _, alt in trovate if alt]
        ws = [{g} for g in parole(resto) if g not in STOP and not g.startswith("n:")]
        if k and out and ws:                       # «curva / gomito»: l'ultima parola prima e la prima dopo la «/»
            out[-1] |= ws.pop(0)
        out += ws
    return out + misure_nome


# ======================================================================================================================
# indice
# ======================================================================================================================
class Indice:
    def __init__(self):
        self.pronto = False
        self.firma = None
        self.docs = []          # [(codice, famiglia_id, n parole del nomeV2)]
        self.post = {}          # gettone -> (array doc, array peso)
        self.vocab = []         # parole (radici) ordinate, per completare e correggere
        self.cancellazioni = {}  # parola con una lettera in meno -> parole (correzione degli errori di battitura)
        self.codici = {}        # codice normalizzato -> [doc]
        self.codici_ord = []    # codici normalizzati ordinati (per i codici scritti a meta')
        self.famiglie = {}      # id -> (nome, madre)
        self.teste_fam = {}     # id -> (parole (radici) della testa del nome del tipo, della testa della madre) (ordina_tipi)
        self.prime_fam = {}     # id -> (prima parola della testa del tipo e delle sue alternative con «/», idem della madre)
        self.gruppi_fam = {}    # id -> (pezzi del nome del tipo, pezzi del nome della madre) (gruppi_nome)
        self.parole_fam = {}    # id -> tutte le parole (radici) del nome del tipo e della madre
        self.anche_doc = {}     # doc -> (famiglie in cui l'articolo sta ANCHE, tipo_incerto non principale)
        self.doc_di = {}        # codice -> doc
        self.prodotti = []      # doc -> chiave del prodotto (catalogo + nomeV2, web/prodotti.py)
        self.costruito = 0.0
        self.durata = 0.0

    # -------------------------------------------------------------------------------------------------------------
    def costruisci(self, cur):
        t0 = time.time()
        cur.execute("SELECT id, nome, madre FROM famiglia")
        famiglie = {i: (nome, madre) for i, nome, madre in cur.fetchall()}
        cur.execute("SELECT to_regclass('tipo_incerto') IS NOT NULL")
        anche = {}
        if cur.fetchone()[0]:
            cur.execute("SELECT codice, famiglia_id FROM tipo_incerto WHERE NOT principale")
            for codice, fid in cur.fetchall():
                anche.setdefault(codice, []).append(fid)
        cur.execute("SELECT codice, chiave, valore, valore_num FROM materiale_attributo")
        attributi = {}
        for codice, chiave, valore, num in cur.fetchall():
            attributi.setdefault(codice, []).append((chiave, valore, num))
        # dati ricavati dai nomi (deriva.py, passo 5 del piano della ricerca, 2026-12-09): solo quelli che aggiungono parole
        # che il nome non ha. Il tubo su cui va il raccordo («gomito 20 multistrato» trova i TECEflex, che nel nome non
        # dicono «multistrato») e la forma uguale / ridotto («tee ridotto 20» trova i tee con le uscite diverse anche se
        # «ridotto» non e' scritto). Misure, angolo e tubo Ø x spessore sono gia' nei nomi; il gruppo del materiale ha
        # «(non specificato)». Con STRATO_DERIVATO=0 niente.
        if os.environ.get("STRATO_DERIVATO", "1") != "0":
            cur.execute("SELECT to_regclass('materiale_derivato') IS NOT NULL")
            if cur.fetchone()[0]:
                cur.execute("SELECT codice, chiave, valore, valore_num FROM materiale_derivato WHERE chiave = 'tubo' OR "
                            "(chiave = 'forma' AND valore IN ('uguale', 'ridotto'))")
                for codice, chiave, valore, num in cur.fetchall():
                    valore = re.sub(r"\s*\(non specificat[oa]\)", "", valore)
                    attributi.setdefault(codice, []).append((chiave, valore, num))
        cur.execute("SELECT codice, cod_fornitore, catalogo, coalesce(marca, ''), coalesce(nomev1, ''), coalesce(nomev2, ''), "
                    "coalesce(descrizione, ''), coalesce(linea, ''), coalesce(serie, ''), famiglia_id FROM materiale")
        righe = cur.fetchall()

        gettoni = {}            # gettone -> {doc: peso}
        forme = {}              # radice -> parola intera come e' scritta nei nomi (valvol -> valvola): per dire che cosa si e' capito
        vere = {}               # parole intere dei nomi e dei valori -> quante volte: le parole su cui si corregge chi scrive male
        docs, codici, doc_di, pk = [], {}, {}, []
        intervalli = {}         # prefisso (d, bar, mbar, t, mm) -> [(lo, hi, doc)]
        cache_testo = {}

        def analizza(testo):
            """(misure, parole) di un testo, con una cache: molti nomi e valori si ripetono."""
            r = cache_testo.get(testo)
            if r is None:
                resto, trovate = misure(testo)
                ms = set()
                for scritta, alt in trovate:
                    ms |= alt
                    for x in re.findall(r"\d+(?:[.,]\d+)?", scritta):
                        if "/" not in scritta and '"' not in scritta:
                            ms.add("n:" + numero(x))
                r = cache_testo[testo] = (ms, parole(resto))
                if len(cache_testo) > 400000:
                    cache_testo.clear()
            return r

        def metti(doc, gs, peso):
            for g in gs:
                d = gettoni.get(g)
                if d is None:
                    gettoni[g] = {doc: peso}
                elif d.get(doc, 0) < peso:
                    d[doc] = peso

        for doc, (codice, forn, catalogo, marca, v1, v2, descr, linea, serie, fid) in enumerate(righe):
            doc_di[codice] = doc
            nome_fam, madre = famiglie.get(fid, ("", None))
            ms2, pw2 = analizza(v2)
            docs.append((codice, fid, len([p for p in pw2 if not p.startswith("n:") and p not in STOP]), catalogo))
            pk.append(prodotti.chiave(catalogo, v2, codice))
            for c in (forn, codice):
                k = codice_norm(c)
                if k:
                    codici.setdefault(k, []).append(doc)
                    if k.startswith("0") and k.lstrip("0") and k.lstrip("0") != k:      # 00549922 = 549922
                        codici.setdefault(k.lstrip("0"), []).append(doc)
            if nome_fam and nome_fam not in NON_TIPI:
                for t in (nome_fam, madre):
                    if t:
                        fuori, dentro = _parentesi(t)
                        metti(doc, analizza(fuori)[1], P_FAMIGLIA)
                        metti(doc, analizza(fuori)[0], P_FAMIGLIA)
                        metti(doc, analizza(dentro)[1], P_PARENTESI)
            for f2 in anche.get(codice, ()):
                n2, m2 = famiglie.get(f2, ("", None))
                if n2 and n2 not in NON_TIPI:
                    for t in (n2, m2):
                        if t:
                            fuori, dentro = _parentesi(t)
                            metti(doc, analizza(fuori)[1], P_ANCHE)
                            metti(doc, analizza(dentro)[1], P_PARENTESI - 1)
            metti(doc, pw2, P_V2)
            metti(doc, ms2, P_V1)
            for w in _parole_vere(normalizza(v1)):
                vere[w] = vere.get(w, 0) + 1
                if len(w) >= 4:
                    forme.setdefault(radice(w), w)
            ms1, pw1 = analizza(v1)
            metti(doc, pw1, P_V1)
            metti(doc, ms1, P_V1)
            for t, p in ((catalogo, P_CATALOGO), (marca, P_CATALOGO), (linea, P_SERIE), (serie, P_SERIE)):
                if t:
                    metti(doc, analizza(t)[1], p)
            msd, pwd = analizza(descr)
            metti(doc, pwd, P_DESCR)
            metti(doc, msd, P_DESCR)
            metti(doc, [codice_norm(forn)], P_CODICE)
            for chiave, valore, num in attributi.get(codice, ()):
                if chiave == "ean":
                    k = codice_norm(valore)
                    if k:
                        codici.setdefault(k, []).append(doc)
                    continue
                for w in _parole_vere(normalizza(valore)):
                    vere[w] = vere.get(w, 0) + 1
                msa, pwa = analizza(valore)
                metti(doc, msa | set(_gettoni_attributo(chiave, valore, num)), P_MISURA_ATTR)
                metti(doc, pwa, P_BASE if chiave == "tipo_base" else P_ATTR)
                for pref, lo, hi in _intervalli_attributo(chiave, valore):
                    intervalli.setdefault(pref, []).append((lo, hi, doc))

        post = {}
        for g, d in gettoni.items():
            ks = sorted(d)
            post[g] = (array.array("I", ks), array.array("B", (d[k] for k in ks)))
        gettoni.clear()
        vocab = sorted(g for g in post if ":" not in g and len(g) >= 3 and not g.isdigit())
        for nome, madre in famiglie.values():           # anche le parole dei nomi delle famiglie
            for t in (nome, madre):
                for w in _PAROLA_VERA.findall(normalizza(t or "")):
                    vere[w] = vere.get(w, 0) + 5
        canc = {}                                       # parola con una lettera in meno -> parole vere (correzione veloce)
        vere_rad = {}                                   # radice -> quante volte (pozzo non e' un errore se c'e' «pozzi»)
        for w, n in vere.items():
            for i in range(len(w)):
                canc.setdefault(w[:i] + w[i + 1:], []).append(w)
            r = radice(w)
            vere_rad[r] = vere_rad.get(r, 0) + n
        self.vere, self.vere_rad = vere, vere_rad
        # intervalli dei valori («25-30 mm» di un collare, «1÷6 bar»): [lo], [(lo, hi, doc)] ordinati per lo
        self.intervalli = {pref: ([x[0] for x in sorted(v)], sorted(v)) for pref, v in intervalli.items()}
        self.teste_fam = {i: (parole_testa(nome), parole_testa(madre)) for i, (nome, madre) in famiglie.items()}
        self.prime_fam = {i: (parole_testa(nome, True), parole_testa(madre, True)) for i, (nome, madre) in famiglie.items()}
        self.gruppi_fam = {i: (gruppi_nome(nome), gruppi_nome(madre)) for i, (nome, madre) in famiglie.items()}
        self.parole_fam = {i: {g for t in (nome, madre) if t for g in parole(misure(normalizza(t))[0])
                               if g not in STOP and not g.startswith("n:")} for i, (nome, madre) in famiglie.items()}
        self.anche_doc = {doc_di[c]: tuple(f for f in fids if famiglie.get(f, ("", None))[0] not in NON_TIPI)
                          for c, fids in anche.items() if c in doc_di}
        self.anche_doc = {d: t for d, t in self.anche_doc.items() if t}
        self.docs, self.post, self.vocab, self.cancellazioni = docs, post, vocab, canc
        self.codici, self.codici_ord, self.famiglie, self.doc_di = codici, sorted(codici), famiglie, doc_di
        self.forme = forme
        self.prodotti = pk
        self.pronto, self.costruito, self.durata = True, time.time(), time.time() - t0
        _CACHE.clear()

    # -------------------------------------------------------------------------------------------------------------
    def forma(self, g):
        """La parola come si legge (valvol -> valvola) per mostrare come e' stata capita la frase."""
        return getattr(self, "forme", {}).get(g, g)

    def postings(self, g):
        return self.post.get(g)

    def df(self, g):
        p = self.post.get(g)
        return len(p[0]) if p else 0

    def completa(self, w, quanti=40):
        """Parole dell'indice che cominciano con w (w gia' radice o pezzo di parola)."""
        i = bisect.bisect_left(self.vocab, w)
        out = []
        while i < len(self.vocab) and self.vocab[i].startswith(w) and len(out) < quanti:
            if self.vocab[i] != w:
                out.append(self.vocab[i])
            i += 1
        return out

    def correggi(self, w, quante=4):
        """Le parole vere vicine a w scritta male: una lettera in piu', in meno, cambiata, due lettere scambiate (distanza 1;
        2 per le parole di 6 lettere e piu'). -> [(parola, distanza, quante volte)] dalla piu' vicina e piu' usata. Le parole
        di 3 lettere si correggono solo verso parole comuni; la prima lettera cambia solo a distanza 1. Contano anche le
        parole dei nomi alternativi e dei sinonimi («clappet» -> clapet)."""
        if not w.isalpha() or len(w) < 3:
            return []
        maxd = 1 if len(w) <= 5 else 2
        vere = self.vere
        prove = {w} | {w[:i] + w[i + 1:] for i in range(len(w))}
        cand = set()
        for x in prove:
            cand.update(self.cancellazioni.get(x, ()))
            if x in vere:
                cand.add(x)
        if maxd == 2:
            for x in list(prove):
                for i in range(len(x)):
                    y = x[:i] + x[i + 1:]
                    cand.update(self.cancellazioni.get(y, ()))
                    if y in vere:
                        cand.add(y)
        cand.update(x for x in parole_extra() if abs(len(x) - len(w)) <= maxd)
        out = []
        for c in cand:
            if c == w:
                continue
            d = distanza(c, w)
            n = vere.get(c, 50)
            if d > maxd or (len(w) == 3 and n < 20) or (c[0] != w[0] and d > 1):
                continue
            doppia = len(c) == len(w) + 1 and any(c[:i] + c[i + 1:] == w and c[i] == c[i - 1] for i in range(1, len(c)))
            scempia = len(c) == len(w) - 1 and any(w[:i] + w[i + 1:] == c and w[i] == w[i - 1] for i in range(1, len(w)))
            # una lettera cambiata con un tasto lontano e' un errore meno probabile di una lettera saltata (lina -> linea,
            # non link)
            lontano = len(c) == len(w) and d == 1 and any(x != y and not _tasti_vicini(x, y) for x, y in zip(c, w))
            out.append((d - (0.5 if doppia or scempia else 0) + (0.3 if lontano else 0), c[0] != w[0], -n, c))
        out.sort()
        return [(c, int(d + 0.5), -n) for d, _, n, c in out[:quante]]


_RIGHE_TASTIERA = ("qwertyuiop", "asdfghjkl", "zxcvbnm")
_POS_TASTO = {ch: (r, c) for r, riga in enumerate(_RIGHE_TASTIERA) for c, ch in enumerate(riga)}


def _tasti_vicini(a, b):
    """True se a e b sono tasti vicini sulla tastiera (errore di battitura probabile)."""
    pa, pb = _POS_TASTO.get(a), _POS_TASTO.get(b)
    if not pa or not pb:
        return False
    return abs(pa[0] - pb[0]) <= 1 and abs(pa[1] - pb[1]) <= 1


def _parentesi(t):
    """(testo fuori dalle parentesi, testo dentro)."""
    dentro = " ".join(re.findall(r"\(([^)]*)\)", t))
    return re.sub(r"\([^)]*\)", " ", t), dentro


def _gettoni_attributo(chiave, valore, num):
    """Gettoni di misura che vengono dal TIPO di attributo (il valore da solo non lo dice): diametro «20 mm» = Ø20,
    lunghezza / altezza / dimensioni in mm, maschio/femmina, vie, DN, PN."""
    v = normalizza(valore)
    out = []
    if chiave == "diametro":
        if '"' not in v:
            out += ["d:" + numero(x) for x in re.findall(NUM, v.split("(")[0])]
    elif chiave in ("lunghezza", "altezza", "spessore", "dimensioni", "interasse", "larghezza", "profondita"):
        if num is not None:
            out.append("mm:" + numero(str(num)))
        if "mm" in v:
            out += ["mm:" + numero(x) for x in re.findall(NUM, v)]
    elif chiave == "maschio_femmina":
        lati = re.findall(r"maschi|femmin", v)
        lati = ["m" if x == "maschi" else "f" for x in lati]
        out += list(_sesso(*lati)) if lati else []
    elif chiave == "vie":
        out += ["vie:" + numero(x) for x in re.findall(r"\d+", v)[:1]]
    elif chiave == "temperatura":
        out += ["t:" + numero(x) for x in re.findall(r"\d+", v)]
    return out


_RX_TRATTINO = re.compile(r"[a-z]+(?:-[a-z]+)+")


def _parole_vere(testo):
    """Le parole intere di un testo (gia' normalizzato) su cui si corregge chi scrive male: quelle di 3 lettere e piu' e
    quelle col trattino scritte unite («o-ring» -> oring, «pp-r» -> ppr: prima «oring» si correggeva in «ring»)."""
    out = _PAROLA_VERA.findall(testo)
    if "-" in testo:
        out += [u for u in (x.replace("-", "") for x in _RX_TRATTINO.findall(testo)) if len(u) >= 3]
    return out


_RX_INTERVALLO = re.compile(r"(?<![\d.,/])(-?\d+(?:[.,]\d+)?)\s*-\s*(\d+(?:[.,]\d+)?)(?![\d/.,])\s*(mbar|bar|°\s*c|mm|cm)?(?![a-z0-9])")
_CHIAVI_LUNGHEZZA = ("lunghezza", "altezza", "larghezza", "profondita", "interasse", "campo_regolazione", "dimensioni")


def _intervalli_attributo(chiave, valore):
    """[(prefisso, lo, hi)] dei campi scritti in un valore di attributo: «25-30 mm» di un diametro (un collare va su tutti i
    tubi da 25 a 30), «1÷6 bar», «-20÷120 °C», «980÷1020 mm». Chi cerca «collare 28» trova anche il collare 25-30."""
    if "-" not in valore and "÷" not in valore:
        return []
    out = []
    for a, b, u in _RX_INTERVALLO.findall(normalizza(valore)):
        lo, hi = float(a.replace(",", ".")), float(b.replace(",", "."))
        u = u.replace(" ", "")
        if not lo < hi:
            continue
        if chiave == "diametro" and u in ("", "mm"):
            out.append(("d", lo, hi))
        elif u in ("bar", "mbar"):
            out.append((u, lo, hi))
        elif u == "°c":
            out.append(("t", lo, hi))
        elif u in ("mm", "cm") and chiave in _CHIAVI_LUNGHEZZA:
            f = 10 if u == "cm" else 1
            out.append(("mm", lo * f, hi * f))
    return out


def distanza(a, b):
    """Distanza di Damerau-Levenshtein (con lo scambio di due lettere vicine)."""
    if a == b:
        return 0
    la, lb = len(a), len(b)
    d = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        d[i][0] = i
    for j in range(lb + 1):
        d[0][j] = j
    for i in range(1, la + 1):
        for j in range(1, lb + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[la][lb]


# ======================================================================================================================
# alias delle famiglie e sinonimi (file JSON, si rileggono quando cambiano)
# ======================================================================================================================
_FILE = {}


def _leggi_json(percorso):
    try:
        mt = os.path.getmtime(percorso)
    except OSError:
        return {}
    v = _FILE.get(percorso)
    if not v or v[0] != mt:
        try:
            with open(percorso, encoding="utf-8") as f:
                dati = json.load(f)
        except (OSError, ValueError):
            dati = {}
        _FILE[percorso] = v = (mt, dati)
        _CACHE.clear()
    return v[1]


def _chiave_frase(testo):
    resto = misure(testo, domanda=True)[0]
    return tuple(p for w in re.findall(r"[a-zø0-9]+(?:[-'][a-zø0-9]+)*", resto) if w not in STOP for p in parole(w)[:1])


_CALCOLATI = {}


def _da_file(nome, dati, calcola):
    """Il risultato di calcola(dati), rifatto solo quando il file JSON cambia (`_leggi_json` da' lo stesso oggetto finche'
    il file non cambia). Prima alias() rileggeva tutte le frasi a ogni parola cercata: 7 volte piu' lento (2026-11-30)."""
    v = _CALCOLATI.get(nome)
    if v is None or v[0] is not dati:
        v = _CALCOLATI[nome] = (dati, calcola(dati))
    return v[1]


def alias():
    """[(chiave = radici della frase, [nomi di famiglia])] dal piu' lungo; si usano solo gli «alias» (non i da_confermare).
    Il risultato e' condiviso: non va cambiato."""
    return _da_file("alias", _leggi_json(FILE_ALIAS), _calcola_alias)


def _calcola_alias(dati):
    voci = {}
    for nome, d in dati.get("famiglie", {}).items():
        for a in d.get("alias", []):
            k = _chiave_frase(a)
            if k:
                voci.setdefault(k, set()).add(nome)
    return sorted(((k, sorted(v)) for k, v in voci.items()), key=lambda x: -len(x[0]))


def sinonimi():
    """{radice: [radici equivalenti]} da sinonimi_ricerca.json: «gruppi» = parole che valgono l'una per l'altra,
    «verso» = una parola che vale anche per altre (lavandino -> lavabo, lavello), non il contrario. Condiviso: non cambiarlo."""
    return _da_file("sinonimi", _leggi_json(FILE_SINONIMI), _calcola_sinonimi)


def _calcola_sinonimi(dati):
    out = {}
    for gruppo in dati.get("gruppi", []):
        rad = [radice(normalizza(w)) for w in gruppo if " " not in w.strip()]
        for r in rad:
            out.setdefault(r, set()).update(x for x in rad if x != r)
    for w, altre in dati.get("verso", {}).items():
        out.setdefault(radice(normalizza(w)), set()).update(radice(normalizza(a)) for a in altre if " " not in a.strip())
    return {k: sorted(v) for k, v in out.items()}


_CONOSCIUTE = {"dati": None, "radici": set()}


def conosciute():
    """Le radici delle parole GIUSTE che negli articoli non ci sono («canapa», «ricotto», «chiusino», marche che i
    cataloghi non hanno): non si correggono in un'altra parola (prima «canapa» diventava «canna» e trovava 2.038 canne
    fumarie, «ricotto» diventava «ridotto»). Se non trovano niente si tolgono e la pagina lo dice. sinonimi_ricerca.json,
    voce «conosciute»."""
    dati = _leggi_json(FILE_SINONIMI)
    if _CONOSCIUTE["dati"] is not dati:
        _CONOSCIUTE["radici"] = {radice(normalizza(w)) for w in dati.get("conosciute", []) if w.strip()}
        _CONOSCIUTE["dati"] = dati
    return _CONOSCIUTE["radici"]


# ======================================================================================================================
# ricerca
# ======================================================================================================================
INDICE = Indice()
_CACHE = {}
_LOCK = threading.Lock()


class Condizione:
    """Un pezzo della frase che l'articolo deve avere: un insieme di gettoni alternativi (ognuno con una qualita' 0-1)
    oppure, per un nome alternativo di famiglia, l'appartenenza alle famiglie indicate."""

    def __init__(self, testo, tipo, alternative, etichetta="", famiglie=(), frase=()):
        self.testo, self.tipo, self.alternative, self.etichetta = testo, tipo, alternative, etichetta
        self.famiglie, self.frase = list(famiglie), list(frase)
        self.n = 0
        self.pos = 99                  # posizione della parola nella frase (per l'ordine dei tipi: la prima e' il tipo)

    def punteggi(self, ix):
        """{doc: punteggio} degli articoli che soddisfano la condizione."""
        out = {}
        for g, q in self.alternative:
            p = ix.post.get(g)
            if not p:
                continue
            docs, pesi = p
            for d, w in zip(docs, pesi):
                s = w * q
                if out.get(d, 0) < s:
                    out[d] = s
        con_parola = set(out) if self.famiglie else ()         # chi ha la parola scritta (per il nome alternativo)
        rng = getattr(ix, "intervalli", None)
        if rng:                                                # il valore cade in un campo («collare 28» -> 25-30 mm)
            # «90 gradi» puo' essere un angolo: allora niente campi di temperatura (quasi tutti i raccordi vanno a 90 °C)
            angolo = any(g.startswith("g:") for g, _ in self.alternative)
            for g, q in self.alternative:
                pref, _, val = g.partition(":")
                lista = rng.get(pref)
                if not lista or (pref == "t" and angolo):
                    continue
                try:
                    v = float(val)
                except ValueError:
                    continue
                los, campi = lista
                s = P_MISURA_ATTR * q * 0.9
                for k in range(bisect.bisect_right(los, v)):
                    lo, hi, d = campi[k]
                    if hi >= v and out.get(d, 0) < s:
                        out[d] = s
        if self.frase:                                         # o la frase scritta (tutte le sue parole)
            inter = None
            for g in self.frase:
                p = ix.post.get(g)
                pp = dict(zip(p[0], p[1])) if p else {}
                inter = pp if inter is None else {d: inter[d] + w for d, w in pp.items() if d in inter}
                if not inter:
                    break
            q_frase = getattr(self, "peso_frase", 0.9)        # 2.0: due parole staccate scritte («porta gomma»)
            for d, s in (inter or {}).items():
                out[d] = max(out.get(d, 0), q_frase * s / max(1, len(self.frase)))
            if self.famiglie:
                con_parola = set(inter or ())
        if self.famiglie:
            # gli articoli della famiglia; prima quelli che hanno anche le parole scritte («piletta click clack»: prima
            # le click-clack, poi le altre pilette)
            ids = {i for i, (nome, madre) in ix.famiglie.items() if nome in self.famiglie or madre in self.famiglie}
            for d, (_, fid, _, _) in enumerate(ix.docs):
                if fid in ids:
                    out[d] = max(out.get(d, 0), P_FAMIGLIA) + (1.5 if d in con_parola else 0.0)
        self.n = len(out)
        return out


def _etichetta_misura(g):
    k, v = g.split(":", 1)
    return {"p": v + '"', "d": "Ø" + v + " mm", "mm": v + " mm", "dn": "DN" + v, "pn": "PN" + v, "m": "M" + v,
            "bar": v + " bar", "mbar": v + " mbar", "v": v + " V", "w": v + " W", "g": v + "°", "t": v + " °C",
            "vie": v + " vie", "l": v + " l", "n": v,
            "sx": {"m": "maschio", "f": "femmina", "mf": "maschio/femmina", "ff": "femmina/femmina",
                   "mm": "maschio/maschio"}.get(v, v)}.get(k, g)


# parole che servono a leggere le misure: si correggono PRIMA di leggere la frase («police» -> pollice, «femnina» -> femmina)
CHIAVI_MISURE = ("maschio", "maschi", "femmina", "femmine", "pollice", "pollici", "mezzo", "quarti", "quarto", "ottavi",
                 "ottavo", "diametro", "diametri", "gradi", "metro", "metri", "litri", "litro", "volt", "watt", "quattro", "cinque",
                 "trequarti", "doppia", "doppio", "masc")


def correggi_chiavi(q, ix):
    """La frase con le parole delle misure scritte male corrette (solo parole che negli articoli non ci sono) e l'elenco
    delle correzioni [(scritta, corretta)]."""
    corrette = []
    testo = _prepara_domanda(normalizza(q))       # prima le abbreviazioni («bimaschio» = maschio maschio, «fem»)

    def sost(m):
        w = m.group(0)
        if w in CHIAVI_MISURE or getattr(ix, "vere", {}).get(w, 0) >= 5 or len(w) < 4 or w in STOP \
                or radice(w) in conosciute() or w in _NUMERI_PAROLE:
            return w
        maxd = 1 if len(w) <= 6 else 2
        vicine = sorted((distanza(w, c), c) for c in CHIAVI_MISURE if abs(len(c) - len(w)) <= maxd)
        if not vicine or vicine[0][0] > maxd:
            return w
        d, giusta = vicine[0]
        prima = testo[:m.start()].split()[-1:] or [""]
        if prima[0] in ("un", "1", "tre", "3", "e") and any(c.startswith("quart") for x, c in vicine if x == d):
            giusta = "quarti" if prima[0] in ("tre", "3") else "quarto"      # «tre quatri», «e un quatto»: quarti di pollice
        elif len(vicine) > 1 and vicine[1][0] == d and vicine[1][1][:5] != giusta[:5]:
            return w                                     # due parole delle misure ugualmente vicine: non si sa quale
        altre = [x for x in (ix.correggi(w) if hasattr(ix, "vere") else []) if x[0] not in CHIAVI_MISURE]
        if altre and altre[0][1] < d:
            return w                                     # una parola vera e' piu' vicina: la corregge _leggi_parola
        corrette.append((w, giusta))
        return giusta
    return re.sub(r"[a-z]+", sost, testo), corrette


def parole_extra():
    """Le parole dei nomi alternativi delle famiglie e dei sinonimi (non sono scritte negli articoli, ma si correggono).
    Si rifanno solo quando uno dei due file cambia."""
    chiave = (id(_leggi_json(FILE_ALIAS)), id(_leggi_json(FILE_SINONIMI)))
    v = _CALCOLATI.get("extra")
    if v is None or v[0] != chiave:
        out = set()
        for k, _ in alias():
            for w in k:
                if w.isalpha():
                    out.add(w)
        for k, s in sinonimi().items():
            out.add(k)
            out.update(s)
        v = _CALCOLATI["extra"] = (chiave, {w for w in out if len(w) >= 4})
    return v[1]


_COPPIE = {"dati": None, "coppie": set()}


def _coppie_alias():
    """Le coppie di radici che stanno nello stesso nome alternativo di famiglia (si rifanno quando il file cambia)."""
    dati = _leggi_json(FILE_ALIAS)
    if _COPPIE["dati"] is not dati:
        _COPPIE["coppie"] = {(x, y) for k, _ in alias() if len(k) > 1 for x in k for y in k if x != y}
        _COPPIE["dati"] = dati
    return _COPPIE["coppie"]


def _unisci_staccate(ix, a, b):
    """Due parole staccate che nei nomi sono una parola sola («porta gomma» -> portagomma, «sotto lavello», «mano
    metro»), anche con una lettera sbagliata («porta goma»). -> la parola unita, o None. Chi cerca la parola unita trova
    anche gli articoli che scrivono le due parole staccate (Condizione.frase)."""
    if not (a.isalpha() and b.isalpha()) or len(a) < 3 or len(b) < 3 or a in STOP or b in STOP:
        return None
    if ((parole(a) or [a])[0], (parole(b) or [b])[0]) in _coppie_alias():   # «anti gelo» e' un nome alternativo: resta
        return None
    vere = getattr(ix, "vere", {})
    w = a + b
    if vere.get(w, 0) >= 3 and radice(w) in ix.post:
        return w
    # una lettera sbagliata: solo se una delle due parole non c'e' nei nomi («goma»), se no sono due parole vere
    if len(w) >= 8 and vere and min(vere.get(a, 0), vere.get(b, 0)) < 3:
        cand = set()                              # distanza 1 con le parole vere (senza i nomi alternativi di correggi)
        for x in {w} | {w[:i] + w[i + 1:] for i in range(len(w))}:
            cand.update(ix.cancellazioni.get(x, ()))
            if x in vere:
                cand.add(x)
        buone = [c for c in cand if c != w and c[:3] == w[:3] and vere.get(c, 0) >= 3 and radice(c) in ix.post
                 and distanza(c, w) == 1]
        if buone:
            return max(buone, key=lambda c: (vere[c], c))
    return None


def non_abbiamo(condizioni):
    """Le parole della frase che sono marche / prodotti di nessun catalogo (sinonimi_ricerca.json, «non_abbiamo») e che non
    hanno trovato niente: [{"parola", "prova"}], dove «prova» e' che cosa proporre al suo posto."""
    tabella = _leggi_json(FILE_SINONIMI).get("non_abbiamo", {})
    return [{"parola": c["testo"], "prova": tabella[normalizza(c["testo"])]}
            for c in condizioni if c.get("n") == 0 and normalizza(c["testo"]) in tabella]


def riscritture():
    """[(parola o frase scritta, come si legge)] da sinonimi_ricerca.json, voce «riscritture»: «te» = tee, «teflo» = teflon,
    «raccordo a l» = gomito. La usano il motore e la pagina Categorie (che le riceve con /api/famiglie)."""
    return _da_file("riscritture", _leggi_json(FILE_SINONIMI),
                    lambda d: sorted(d.get("riscritture", {}).items(), key=lambda x: -len(x[0])))


def riscrivi(q):
    for scritta, come in riscritture():
        q = re.sub(r"(?<![\w/.\-])" + re.escape(scritta) + r"(?![\w/.\-])", come, q, flags=re.I)
    return q


def intere():
    """Le parole INTERE con un significato loro, che sembrano l'inizio o l'errore di un'altra («colla» non e' «collare» o
    «collettore» a meta', «collante» non e' «collare» scritto male): non si correggono e, se non si stanno ancora scrivendo,
    non si completano. Si confronta la parola come e' scritta, non la radice («coll» si completa ancora).
    sinonimi_ricerca.json, voce «intere»."""
    return _da_file("intere", _leggi_json(FILE_SINONIMI), lambda d: {normalizza(w) for w in d.get("intere", [])})


def _leggi_parola(ix, tok, sin, ultima):
    """Una parola della frase -> dict: gettoni alternativi (la parola, i sinonimi, le correzioni se e' scritta male, i
    completamenti se e' a meta'), etichetta, tipo, la radice con cui si legge (per i nomi alternativi), le correzioni di
    riserva (per una parola giusta che insieme alle altre non trova niente) e i pezzi di una parola attaccata."""
    gs = parole(tok)
    if not gs:
        return None
    principale = gs[0]                 # la parola intera (radice), o la sigla intera (upm3), o la parola unita (pe-x -> pex)
    alt = [(principale, 1.0)] + [(x, 0.9) for x in sin.get(principale, ())]
    etich, tipo, lettura, riserva, unite = tok, "parola", principale, [], None
    if principale in conosciute():     # parola giusta che i cataloghi non hanno («canapa»): ne' corretta ne' completata
        return {"gs": gs, "principale": principale, "alt": alt, "etich": etich, "tipo": tipo, "lettura": lettura,
                "riserva": [], "unite": None, "corr": []}
    df = sum(ix.df(g) for g, _ in alt)
    alias1 = {k[0] for k, _ in alias() if len(k) == 1}
    corr = []                          # (radice, parola) delle correzioni, dalla piu' vicina
    intera = tok in intere()           # «colla»: ne' corretta ne' (se finita di scrivere) completata
    if tok.isalpha() and len(tok) >= 3 and not intera:
        for c, d, n in ix.correggi(tok):
            r = radice(c)
            if r != principale and (r in ix.post or r in alias1) and r not in [x for x, _ in corr]:
                corr.append((r, c))
    # quante volte c'e' la parola, contando le altre forme (pozzo / pozzi): prima «pompa pozzo» diventava «pompa pezzo»
    n_tok = max(ix.vere.get(tok, 0), getattr(ix, "vere_rad", {}).get(principale, 0))
    # 3 lettere che nei nomi ci sono poco («rac», «rid», «gom», «man») sono abbreviazioni: si completano anche loro
    corta = len(principale) == 3 and n_tok < 20
    pref0 = ix.completa(radice(tok) if ultima else principale, 60) if (len(principale) >= 4 or corta or ultima and len(tok) >= 2) \
        and principale.isalpha() and not (intera and not ultima) else []
    if pref0:                                   # le piu' comuni prima (sono quelle che si dicono nell'etichetta)
        pref0 = sorted(pref0, key=lambda g: -ix.df(g))[:25 if ultima else 60]
    completata = False
    if df and pref0 and (ultima or df < 30 or 4 * df < sum(ix.df(g) for g in pref0)):   # «press» = anche «pressare»
        alt += [(g, 0.7) for g in pref0]
        etich = tok + "… (" + ", ".join(ix.forma(g) for g in pref0[:3]) + ("…" if len(pref0) > 3 else "") + ")"
        completata = True
    if not df:
        pref = pref0 if ultima else (sorted(ix.completa(principale), key=lambda g: -ix.df(g)) if len(principale) >= 3 else [])
        # abbreviazione («rac», «racc», «rid», «gom»): l'inizio di parole molto comuni vale piu' di una correzione verso
        # una parola rara (prima «rac 3/4» diventava «rav»)
        n_pref = sum(ix.df(g) for g in pref[:10])
        n_corr = ix.df(corr[0][0]) if corr else 0
        abbrev = bool(pref) and bool(corr) and (len(tok) <= 4 and n_pref >= 3 * n_corr or n_pref >= 20 * max(1, n_corr))
        if corr and not abbrev:        # scritta male: le parole vere piu' vicine
            alt += [(g, 0.65 if j == 0 else 0.55) for j, (g, _) in enumerate(corr[:3])]
            etich, tipo, lettura = tok + " → " + corr[0][1], "corretta", corr[0][0]
        elif abbrev:
            corr = []
        if pref and (ultima or not corr):          # a meta' («valv»): le parole che cominciano cosi'
            alt += [(g, 0.6) for g in pref]
            if not corr:
                etich = tok + "… (" + ", ".join(ix.forma(g) for g in pref[:3]) + ("…" if len(pref) > 3 else "") + ")"
                tipo = "completata"
    # due parole attaccate («valvolasfera»): se le due parole separate sono molto piu' comuni della parola attaccata
    if tok.isalpha() and len(tok) >= 7 and tipo != "corretta" and df < 30:
        migliore = None
        for k in range(3, len(tok) - 2):
            a, b = tok[:k], tok[k:]
            if a in ix.vere and b in ix.vere and radice(a) in ix.post and radice(b) in ix.post:
                v = min(ix.vere[a], ix.vere[b])
                if v > 20 * max(1, ix.vere.get(tok, 0)) and (not migliore or v > migliore[0]):
                    migliore = (v, a, b)
        if migliore:
            unite = [radice(migliore[1]), radice(migliore[2])]
            etich, tipo = tok + " → " + migliore[1] + " " + migliore[2], "corretta"
            return {"gs": gs, "principale": principale, "alt": alt, "etich": etich, "tipo": tipo, "lettura": principale,
                    "riserva": [], "unite": unite, "corr": corr}
    if df and corr and not (completata and len(principale) <= 4) and n_tok <= 3 \
            and ix.vere.get(corr[0][1], 0) >= 20 * max(1, n_tok):
        # c'e', ma quasi solo come errore di un catalogo («valvla»): anche la parola giusta
        alt += [(corr[0][0], 0.65)]
        etich, tipo = tok + " → " + corr[0][1], "corretta"
    else:
        riserva = [(g, 0.6) for g, _ in corr[:2] if g not in [a for a, _ in alt]]
    return {"gs": gs, "principale": principale, "alt": alt, "etich": etich, "tipo": tipo, "lettura": lettura,
            "riserva": riserva, "unite": unite, "corr": corr}


def capisci(q, ix=None, finale=False):
    """La frase di chi cerca -> [Condizione]. Prima le misure (in tutte le grafie), poi i nomi alternativi delle famiglie,
    poi le parole (radice, sinonimi, completamento, correzione). finale=True: l'ultima parola si sta ancora scrivendo
    («valvola a sf»), vale anche come inizio di parola."""
    ix = ix or INDICE
    finale = finale and not q.endswith(" ")
    q, chiavi_corrette = correggi_chiavi(riscrivi(q), ix)
    resto, trovate = misure(q, domanda=True)
    conds = []
    for scritta, alt in trovate:
        sx = [g for g in alt if g.startswith("sx:")]
        altre = [g for g in alt if not g.startswith("sx:")]
        if altre:
            etich = " o ".join(_etichetta_misura(g) for g in sorted(altre))
            simili = _equivalenti(altre)                       # 3/4" ~ DN20 (dopo chi ha la misura scritta come la frase)
            dn = [_etichetta_misura(g) for g, _ in simili if not g.startswith("d:")]
            conds.append(Condizione(scritta, "misura", [(g, 1.0) for g in sorted(altre)] + simili,
                                    etich + (" (o " + ", ".join(dn) + ")" if dn else "")))
        if sx:                                                 # «ff» = femmina/femmina (meglio) o almeno un lato femmina
            piu = max(sx, key=len)
            conds.append(Condizione(scritta, "misura", [(g, 1.0 if g == piu else 0.6) for g in sx], _etichetta_misura(piu)))
    # parole e numeri rimasti, in ordine («16x2» = 16 e 2; «16x1/2» = 16 e il pollice gia' letto)
    resto = re.sub(r"(?<=[\d§])\s*x\s*(?=[\d§])", " ", resto)
    pezzi, staccate = [], {}               # staccate: posizione -> le due parole scritte («porta gomma» = portagomma)
    grezzi = re.findall(r"\d+(?:[.,]\d+)?(?![\d.,a-z])|[a-zø0-9]+(?:[-'][a-zø0-9]+)*|§", resto)
    j = 0
    while j < len(grezzi):
        tok = grezzi[j]
        j += 1
        if tok == "§" or tok in STOP:
            continue
        unita = _unisci_staccate(ix, tok, grezzi[j]) if j < len(grezzi) else None
        if unita:
            staccate[len(pezzi)] = (tok, grezzi[j])
            tok = unita
            j += 1
        pezzi.append(tok)
    # ogni parola letta una volta: radice, sinonimi, correzione se scritta male, completamento se a meta'
    sin = sinonimi()
    letture = {}
    for i, t in enumerate(pezzi):
        if not re.fullmatch(NUM, t) and t not in ("m", "f"):
            letture[i] = _leggi_parola(ix, t, sin, finale and i == len(pezzi) - 1)
    # nomi alternativi delle famiglie (frasi): consumano le loro parole (anche scritte male: «clappet» = clapet)
    # ogni parola si legge come e' scritta e, se e' stata corretta, anche come la correzione («clic» -> clix: il nome
    # alternativo «clic clac» vale lo stesso)
    rad = {i: ({letture[i]["lettura"], letture[i]["principale"]} if letture.get(i) else {(parole(t) or [""])[0]})
           for i, t in enumerate(pezzi)}
    usati = set()
    for chiave, nomi in alias():                       # tutte le parole del nome alternativo, in qualunque ordine
        idx = []
        for w in chiave:
            i = next((i for i, r in rad.items() if w in r and i not in usati and i not in idx), None)
            if i is None:
                break
            idx.append(i)
        else:
            idx.sort()
            usati.update(idx)
            testo = " ".join(pezzi[i] for i in idx)
            if len(chiave) == 1:                       # una parola: la famiglia, la parola o i suoi sinonimi
                alt = [(chiave[0], 1.0)] + [(s, 0.9) for s in sinonimi().get(chiave[0], ())]
                c = Condizione(testo, "alias", alt, "«" + testo + "» = " + " / ".join(nomi), famiglie=nomi)
            else:
                c = Condizione(testo, "alias", [], "«" + testo + "» = " + " / ".join(nomi), famiglie=nomi,
                               frase=list(chiave))
            c.pos = idx[0]
            conds.append(c)
    for i, tok in enumerate(pezzi):
        if i in usati:
            continue
        if re.fullmatch(NUM, tok):
            n = numero(tok)
            alt = [("n:" + n, 0.5), ("d:" + n, 1.0), ("dn:" + n, 1.0), ("mm:" + n, 0.9)]
            if n in {"1", "2", "3", "4", "5", "6"}:
                alt.append(("p:" + n, 1.0))
            elif n in {"7", "8", "10", "12"}:
                alt.append(("p:" + n, 0.8))
            if n in {"2", "3", "4"}:
                alt.append(("vie:" + n, 0.8))
            if n in ANGOLI:
                alt.append(("g:" + n, 1.0))
            if n in PN_TIPICI:
                alt.append(("pn:" + n, 0.8))
            if n in VOLT_TIPICI:
                alt.append(("v:" + n, 0.8))
            if n.isdigit() and 3 <= int(n) <= 30:
                alt.append(("m:" + n, 0.7))
            if n in DECIMALI_POLLICE:                          # «valvola 1,25» = 1"1/4, «0,5» = 1/2"
                alt.append(("p:" + DECIMALI_POLLICE[n], 0.8))
            if n in OD_POLLICE:                                # «tubo 33,7» = il tubo d'acciaio da 1"
                alt.append(("p:" + OD_POLLICE[n], 0.7))
            conds.append(Condizione(tok, "numero", alt, n + " (Ø, DN, pollici, mm…)"))
            continue
        if tok in ("m", "f"):
            conds.append(Condizione(tok, "misura", [("sx:" + tok, 1.0), (tok, 1.0)], {"m": "maschio", "f": "femmina"}[tok]))
            continue
        L = letture.get(i)
        if not L:
            continue
        gs, principale, alt, etich, tipo = L["gs"], L["principale"], L["alt"], L["etich"], L["tipo"]
        if i in staccate:                   # due parole staccate: la parola unita, o le due parole nel nome
            a, b = staccate[i]
            scritta = a + " " + b
            # vale come due parole: chi le ha staccate prende la somma delle due (come prima), chi ha la parola unita il doppio
            c = Condizione(scritta, "corretta", [(g, 2 * q) for g, q in alt], scritta + " → " + tok,
                           frase=[(parole(a) or [a])[0], (parole(b) or [b])[0]])
            c.peso_frase, c.parole_n, c.pos = 2.0, 2, i
            conds.append(c)
            continue
        if L["unite"]:                      # due parole attaccate: tutte e due
            c = Condizione(tok, tipo, alt, etich, frase=L["unite"])
            c.pos = i
            conds.append(c)
            continue
        pezzi_sigla = [g for g in gs[1:] if g not in STOP and g != "x"] if not principale.isalpha() else []
        if len(pezzi_sigla) > 1:            # sigla o parola col trattino: intera, o tutti i suoi pezzi (sigma20 = sigma e 20)
            c = Condizione(tok, "sigla" if tipo == "parola" else tipo, alt, etich, frase=pezzi_sigla)
        else:
            c = Condizione(tok, tipo, alt, etich)
        c.riserva = L["riserva"]
        c.parola_giusta = L["corr"][0][1] if L["corr"] else ""
        c.pos = i
        conds.append(c)
    for scritta, giusta in chiavi_corrette:  # le parole delle misure corrette: si dice anche quelle
        conds.append(Condizione(scritta, "nota", [], scritta + " → " + giusta))
    return conds


def cerca(q, finale=False):
    """-> dict con 'docs' = [(doc, punteggio)] dal piu' pertinente, 'condizioni' (come e' stata letta la frase),
    'tolte' (parole tolte perche' insieme alle altre non davano niente), 'codice' (True se la frase e' un codice).
    finale=True per il menu che si apre mentre si scrive (l'ultima parola puo' essere a meta')."""
    ix = INDICE
    chiave = ("…" if finale and not q.endswith(" ") else "") + normalizza(q).strip()
    with _LOCK:
        c = _CACHE.get(chiave)
    if c is not None:
        return c
    risultato = _cerca(ix, q, finale)
    with _LOCK:
        if len(_CACHE) > 300:
            _CACHE.clear()
        _CACHE[chiave] = risultato
    return risultato


def _cerca(ix, q, finale=False):
    vuoto = {"docs": [], "condizioni": [], "tolte": [], "codice": False, "ix": ix}
    if not ix.pronto or not (q or "").strip():
        return vuoto
    # 1. un codice (fornitore, interno, EAN) scritto per intero: solo quello. Anche con davanti «cod.», «codice», «rif.»,
    #    «ean» («codice 549922»: prima «codice» restava una parola da cercare e il numero valeva come misura)
    m = re.match(r"\s*(?:cod(?:ice)?|rif(?:erimento)?|ean)\b\.?\s*:?\s*(\S.*)$", q, re.I)
    if m and codice_norm(m.group(1)) in ix.codici and any(ch.isdigit() for ch in codice_norm(m.group(1))):
        q = m.group(1)
    k = codice_norm(q)
    codice_lettere = bool(k) and k in ix.codici and not any(ch.isdigit() for ch in k) and len(q.split()) == 1
    if k and k in ix.codici and any(ch.isdigit() for ch in k) and len(q.split()) <= 5:
        docs = [(d, 1000.0) for d in ix.codici[k]]
        return {"docs": docs, "condizioni": [{"testo": q.strip(), "tipo": "codice", "etichetta": "codice " + q.strip(), "n": len(docs)}],
                "tolte": [], "codice": True, "ix": ix}
    conds = capisci(q, ix, finale)
    # 2. un codice scritto a meta' (almeno 4 caratteri con una cifra): anche quelli, in cima
    per_codice = {}
    if k and " " not in q.strip() and len(k) >= 4 and any(ch.isdigit() for ch in k):
        i = bisect.bisect_left(ix.codici_ord, k)
        while i < len(ix.codici_ord) and ix.codici_ord[i].startswith(k) and len(per_codice) < 500:
            for d in ix.codici[ix.codici_ord[i]]:
                per_codice[d] = 200.0
            i += 1
    if codice_lettere:
        for d in ix.codici[k]:
            per_codice[d] = 500.0
    note = [c for c in conds if c.tipo == "nota"]     # parole delle misure corrette: solo da dire, non da cercare
    conds = [c for c in conds if c.tipo != "nota"]
    if not conds:
        docs = sorted(per_codice.items(), key=lambda x: -x[1])
        return dict(vuoto, docs=docs, codice=bool(docs))
    mappe = [c.punteggi(ix) for c in conds]
    attive = list(range(len(conds)))
    tolte = []

    def unisci(indici):
        if not indici:
            return {}
        ordine = sorted(indici, key=lambda i: len(mappe[i]))
        acc = dict(mappe[ordine[0]])
        for i in ordine[1:]:
            m = mappe[i]
            acc = {d: s + m[d] for d, s in acc.items() if d in m}
            if not acc:
                break
        return acc

    acc = unisci(attive)
    # 3a. niente con tutte le parole: forse una parola che esiste e' un'altra scritta male («tubo rana 22» = rame).
    #     Si prova, dalla parola piu' rara, ad aggiungere le sue correzioni: si tiene la prima che fa trovare qualcosa.
    if not acc and len(attive) > 1:
        for i in sorted(attive, key=lambda i: len(mappe[i])):
            c = conds[i]
            if not getattr(c, "riserva", None):
                continue
            vecchie, vecchia_mappa = c.alternative, mappe[i]
            c.alternative = vecchie + c.riserva
            mappe[i] = c.punteggi(ix)
            acc = unisci(attive)
            if acc:
                c.tipo, c.etichetta = "corretta", c.testo + " → " + (getattr(c, "parola_giusta", "") or ix.forma(c.riserva[0][0]))
                break
            c.alternative, mappe[i] = vecchie, vecchia_mappa
            c.n = len(vecchia_mappa)
    # 3b. ancora niente: si toglie la parola che blocca. Prima quelle che non trovano niente da sole, poi quelle corrette o
    #     completate (le meno sicure), poi quelle trovate solo nella descrizione del catalogo («femm» di un'abbreviazione),
    #     poi le misure e le parole che non sono il TIPO di prodotto («valvola sfera 7/8» senza valvole da 7/8: si tolgono
    #     i 7/8 e si mostrano le valvole a sfera; prima si toglieva «valvola», la piu' comune), infine la piu' comune.
    #     Il SOGGETTO della frase (la prima parola scritta che e' nel nome di una famiglia, non «kit» o «raccordo») si
    #     toglie solo se non c'e' altro (2026-12-09: «gomito 20 multistrato» mostrava tubi, «termometro bimetallico» un
    #     termostato).
    soggetto = next((i for i in sorted(attive, key=lambda i: conds[i].pos)
                     if conds[i].tipo in ("parola", "alias", "corretta")
                     and (conds[i].tipo == "alias" or max(mappe[i].values(), default=0) >= P_FAMIGLIA - 1e-9)
                     and not {g for g, _ in conds[i].alternative} & NON_SOGGETTI), None)

    def da_togliere(i):
        mp = mappe[i]
        massimo = max(mp.values()) if mp else 0
        tipo_prodotto = conds[i].tipo == "alias" or massimo >= P_FAMIGLIA * 0.6 - 1e-9     # c'e' nel nome di una famiglia
        return (i != soggetto, conds[i].tipo in ("corretta", "completata"), massimo <= P_DESCR + 1e-9, not tipo_prodotto,
                len(mp))
    while not acc and len(attive) > 1:
        vuote = [i for i in attive if not mappe[i]]
        if vuote:
            via = vuote[0]
        else:
            buone = [i for i in attive if unisci([j for j in attive if j != i])]
            via = max(buone or attive, key=da_togliere)
        attive.remove(via)
        tolte.append(conds[via].testo)
        acc = unisci(attive)
    # 3c. «forse cercavi»: una parola vera che puo' essere un'altra scritta male («grigia per piletta»: grigia = il colore,
    #     ma con «griglia» gli articoli sono molti di piu'). Non si cambia la ricerca: si propone la frase corretta.
    forse = ""
    if acc and len(attive) > 1:
        for i in attive:
            c = conds[i]
            if c.tipo != "parola" or not getattr(c, "riserva", None) or not getattr(c, "parola_giusta", ""):
                continue
            if ix.vere.get(c.parola_giusta, 0) < 2 * ix.vere.get(normalizza(c.testo), 0):
                continue                                  # la parola scritta e' comune quanto l'altra: e' voluta (rosone)
            vecchia = mappe[i]
            mappe[i] = Condizione(c.testo, "parola", c.riserva).punteggi(ix)
            n_alt = len(unisci(attive))
            mappe[i] = vecchia
            if n_alt >= max(20, 5 * len(acc)):
                forse = re.sub(r"(?<![a-z0-9])" + re.escape(c.testo) + r"(?![a-z0-9])", c.parola_giusta, normalizza(q), count=1)
                break
    # 4. ordine (ordina_articoli): prima gli articoli dei tipi che rispondono alla frase come tipo di prodotto, poi chi
    #    risponde bene nell'ordine dei tipi, poi il punteggio + quanto del nome dell'articolo e' coperto dalla frase.
    #    Le parole della frase nell'ordine in cui sono scritte, ognuna con i suoi gettoni (e le famiglie, per un nome
    #    alternativo), e tutti i gettoni della frase (parole e misure): servono anche a ordina_tipi.
    frase = [({g for g, _ in conds[i].alternative}, set(conds[i].famiglie))
             for i in sorted(attive, key=lambda i: conds[i].pos)
             if conds[i].tipo in ("parola", "alias", "completata", "corretta", "sigla")]
    gettoni = set()
    for i in attive:
        gettoni.update(g for g, _ in conds[i].alternative)
        gettoni.update(conds[i].frase)
    n_parole = sum(getattr(conds[i], "parole_n", 1) for i in attive
                   if conds[i].tipo in ("parola", "alias", "completata", "corretta"))
    out, base = ordina_articoli(ix, acc, per_codice, frase, gettoni, n_parole)
    vista = []
    for i, c in enumerate(conds):
        vista.append({"testo": c.testo, "tipo": c.tipo, "etichetta": c.etichetta, "n": c.n, "tolta": i not in attive})
    for c in note:
        vista.append({"testo": c.testo, "tipo": "corretta", "etichetta": c.etichetta, "n": None, "tolta": False})
    # per l'ordine dei TIPI (ordina_tipi): il punteggio senza il premio del nome corto (allineato a docs)
    return {"docs": out, "condizioni": vista, "tolte": tolte, "codice": bool(per_codice) and not acc, "ix": ix, "forse": forse,
            "base": base, "frase": frase, "gettoni": gettoni}


def codici_di(risultato):
    """I codici interni dei risultati, nell'ordine di pertinenza."""
    if "codici" not in risultato:
        ix = risultato.get("ix") or INDICE
        risultato["codici"] = [ix.docs[d][0] for d, _ in risultato["docs"]]
    return risultato["codici"]


_RESIDUO = re.compile(r"da precisare|ricambi|^accessori|^assortiment|^parte di", re.I)
FORTE = 2.0                       # un articolo «risponde bene» se il suo punteggio e' al massimo FORTE sotto il migliore
NESSUNA = 6                       # «come» di un tipo che non ha in testa al nome nessuna parola della frase
# parole che dicono la CATEGORIA, non il tipo: «raccordo curvo» e' una curva, «raccordo a T» un tee, «raccordo a gomito» un
# gomito. Se la frase ha anche una parola che e' la prima del nome di un tipo trovato, per il tipo conta quella.
GENERICHE = {"raccord"}
# parole che non dicono QUALE pezzo si cerca («kit canotto»): non sono il soggetto da proteggere quando si toglie una parola
NON_SOGGETTI = {"raccord", "kit", "set", "coppi", "ricamb", "accessor", "seri"}


def frase_per_testa(ix, frase, fids):
    """La frase nell'ordine con cui si cerca la parola in testa al nome dei tipi (rango_tipo): come e' scritta, ma le parole
    GENERICHE («raccordo») dopo le altre, se un'altra parola e' la prima del nome di uno dei tipi `fids` (o della madre)."""
    if not any(gs & GENERICHE for gs, _ in frase):
        return frase
    prime = set()
    for fid in fids:
        for p in getattr(ix, "prime_fam", {}).get(fid, ()):
            prime |= p
    if not any(gs & prime for gs, _ in frase if not gs & GENERICHE):
        return frase
    return [x for x in frase if not x[0] & GENERICHE] + [x for x in frase if x[0] & GENERICHE]


def rango_tipo(ix, fid, frase, gettoni=()):
    """Quanto il NOME di un tipo risponde alla frase come tipo di prodotto (piu' piccolo = meglio), per l'ordine dei tipi
    (ordina_tipi) e degli articoli (ordina_articoli): (testa, -coperte, come, residuo, extra).
      testa    la prima parola scritta (in ordine di scrittura) che c'e' in testa al nome del tipo o della madre (prima di
               «per / di / a / con / (»), o che e' un nome alternativo della famiglia; len(frase) se nessuna: «guarnizione
               per bocchettone» -> prima le guarnizioni, poi i bocchettoni; «bocchettone 3/4» non mette in cima
               «Guarnizione per raccordi e bocchettoni» ne' «Dado per bocchettone»;
      coperte  quante parole della frase ci sono nel nome del tipo o della madre: «valvola a sfera» -> Valvola a sfera …
               prima di Valvola di ritegno (che ha «a sfera» solo nel nome degli articoli);
      come     0 nome alternativo della famiglia («miscelatore» = Valvola miscelatrice); 1 e' la PRIMA parola del nome del
               tipo (o di una sua alternativa con «/»: «Curva / gomito»); 2 e' in testa al nome ma non per prima («curva»
               in «Supporto curva 90°»); 3 e 4 lo stesso, ma solo nel nome della madre («pulsante scarico wc»: Pulsante per
               cassetta… prima di Comando di scarico WC a distanza, tipo della madre Pulsante di scarico WC); NESSUNA;
      residuo  1 per i tipi «da precisare», i ricambi, gli accessori, gli assortimenti (dopo gli altri);
      extra    quanti pezzi del nome del tipo, o della madre se ne ha meno (gruppi_nome), la frase NON dice (parole e misure):
               «vite» -> prima i tipi della madre Vite, poi Vite prolungata / tronchetto e Vite per piletta; «flangia» ->
               prima Flangia, poi Flangia per piletta; «raccordo meccanico» -> prima Raccordo meccanico."""
    n = len(frase)
    nome, madre = ix.famiglie.get(fid, ("", None)) if fid is not None else ("", None)
    if not nome or nome in NON_TIPI:
        return (n, 0, NESSUNA, 0, 0)
    propria, della_madre = getattr(ix, "teste_fam", {}).get(fid, (set(), set()))
    prima, prima_madre = getattr(ix, "prime_fam", {}).get(fid, (set(), set()))
    tutte = getattr(ix, "parole_fam", {}).get(fid, set())
    testa, coperte, come, del_nome = n, 0, NESSUNA, False
    for r, (gs, fams) in enumerate(frase):
        in_fam = bool(fams) and (nome in fams or madre in fams)
        del_nome |= in_fam
        if in_fam or gs & tutte:
            coperte += 1
        if testa == n:
            c = (0 if in_fam else 1 if gs & prima else 2 if gs & propria else 3 if gs & prima_madre
                 else 4 if gs & della_madre else NESSUNA)
            if c < NESSUNA:
                testa, come = r, c
    extra = 0
    if testa < n and not del_nome:
        gruppi = [gr for gr in getattr(ix, "gruppi_fam", {}).get(fid, ((), ())) if gr]
        if gruppi:
            extra = min(sum(1 for g in gr if not g & gettoni) for gr in gruppi)
    return (testa, -coperte, come, 1 if _RESIDUO.search(nome) else 0, extra)


def ordina_articoli(ix, acc, per_codice, frase, gettoni, n_parole):
    """L'ordine degli ARTICOLI trovati (2026-12-07; prima contava solo il punteggio, e «bocchettone 3/4» metteva in cima le
    guarnizioni «per raccordi e bocchettoni», «doccetta» i flessibili per doccetta, «vite» le viti prolungate).
      1. il tipo dell'articolo (o un tipo in cui sta ANCHE) come risponde alla frase: rango_tipo, lo stesso dei tipi in cima
         alla pagina (prima i tipi con in testa al nome la prima parola scritta, ...);
      2. tra gli articoli con lo stesso rango, prima quelli che rispondono bene (punteggio senza il premio del nome corto
         entro FORTE dal migliore), raccolti per tipo nell'ordine dei tipi (prima il tipo con piu' articoli che rispondono
         bene): «valvola a sfera 1/2» -> le valvole a sfera filettate, poi quelle per gas, ...;
      3. dentro il tipo il punteggio: dove sono le parole (nome del tipo, nomeV2, nomeV1, attributi, descrizione) + il
         premio del nome corto (quanto del nomeV2 dice la frase: «Bocchettone» prima di «Bocchettone curvo»);
      4. chi risponde meno bene: per punteggio, poi per tipo.
    Un codice scritto a meta' resta in cima. -> ([(doc, valore)] dal primo, array dei punteggi senza premio). Il valore
    scende di 1 a ogni chiave diversa: due articoli hanno lo stesso valore solo se sono alla pari (prova_raggiungibili.py
    conta cosi' le posizioni)."""
    ranghi = {}
    anche = getattr(ix, "anche_doc", {})
    if frase and any(gs & GENERICHE for gs, _ in frase):
        tutti = {ix.docs[d][1] for d in acc}
        for d in acc:
            tutti.update(anche.get(d, ()))
        frase = frase_per_testa(ix, frase, tutti)

    def rango(fid):
        r = ranghi.get(fid)
        if r is None:
            r = ranghi[fid] = rango_tipo(ix, fid, frase, gettoni)
        return r

    righe = []                                      # (rango, tipo, doc, punteggio con il premio del nome corto, senza)
    da_anche = set()                                # articoli messi nel tipo in cui stanno ANCHE: dopo quelli sicuri
    for d, s in acc.items():
        if d in per_codice:
            continue
        _, fid, lv2, _ = ix.docs[d]
        copertura = min(1.0, n_parole / lv2) if lv2 else (1.0 if n_parole == 0 else 0.5)
        r, t = rango(fid), fid
        for f2 in anche.get(d, ()):                 # un tipo in cui sta ANCHE puo' rispondere meglio
            r2 = rango(f2)
            if r2 < r:
                r, t = r2, f2
        if t != fid:
            da_anche.add(d)
        righe.append((r, t, d, s + 3.0 * copertura, s))
    migliore = {}                                   # rango -> miglior punteggio senza premio
    for r, t, d, p, s in righe:
        if s > migliore.get(r, -1.0):
            migliore[r] = s
    stat = {}                                       # tipo -> [rango, articoli che rispondono bene, miglior s, miglior p]
    for r, t, d, p, s in righe:
        e = stat.get(t)
        if e is None:
            e = stat[t] = [r, 0, s, p]
        if s >= migliore[r] - FORTE:
            e[1] += 1
        if s > e[2]:
            e[2] = s
        if p > e[3]:
            e[3] = p
    posto = {t: k for k, t in enumerate(sorted(stat, key=lambda t: (stat[t][0], -stat[t][1], -stat[t][2], -stat[t][3],
                                                                    -1 if t is None else t)))}
    chiave = {d: (r, -p, posto[t], d in da_anche) for r, t, d, p, s in righe}
    ordinati = sorted(chiave, key=lambda d: (chiave[d], d))
    out, base = [], array.array("f")
    n = float(len(ordinati) + 1)
    # un codice scritto a meta': in cima (una volta sola: prima l'articolo trovato anche dalle parole compariva due volte)
    for d in sorted(per_codice, key=lambda d: (-(per_codice[d] + (200.0 if d in acc else 0.0)), d)):
        v = per_codice[d] + (200.0 if d in acc else 0.0)
        out.append((d, n + v))
        base.append(v)
    valore, prec = n, None
    for d in ordinati:
        k = chiave[d]
        if k != prec:
            valore -= 1.0
            prec = k
        out.append((d, valore))
        base.append(acc[d])
    return out, base


def ordina_tipi(risultato, catalogo=""):
    """I tipi (famiglie) dei risultati nell'ordine in cui mostrarli: [{id, n, np}] (2026-12-07; prima l'ordine era quello
    del primo articolo, e vinceva il tipo con l'articolo dal nome piu' corto, spesso un «… da precisare»).
      1. come il nome del tipo risponde alla frase (rango_tipo: prima parola scritta in testa al nome, parole della frase nel
         nome, prima parola del nome o solo in testa, nome alternativo, «da precisare» / ricambi dopo, pezzi del nome
         che la frase non dice);
      2. chi ha piu' articoli che rispondono quasi come il migliore dello stesso rango (punteggio senza il premio del nome
         corto, entro FORTE);
      3. il miglior articolo del tipo, poi la posizione del primo articolo.
    Un codice, o un risultato senza la frase letta: come prima (la posizione del primo articolo). `catalogo`: solo gli
    articoli di quel catalogo (la pagina filtrata per catalogo)."""
    cache = risultato.setdefault("_tipi", {})
    if catalogo in cache:
        return cache[catalogo]
    ix = risultato.get("ix") or INDICE
    base, frase = risultato.get("base"), risultato.get("frase")
    sel = []
    for pos, (d, s) in enumerate(risultato["docs"]):
        _, fid, _, cat = ix.docs[d]
        if fid is None or catalogo and cat != catalogo:
            continue
        sel.append((fid, base[pos] if base is not None else s, pos, d))
    con_frase = frase is not None and not risultato.get("codice")
    rango = {}
    if con_frase:
        gettoni = risultato.get("gettoni", set())
        rango = {fid: rango_tipo(ix, fid, frase, gettoni) for fid in {x[0] for x in sel}}
    soglia = {}                                        # rango -> miglior punteggio - FORTE (senza la frase: uno solo)
    for fid, b, _, _ in sel:
        r = rango.get(fid)
        if b - FORTE > soglia.get(r, -1e9):
            soglia[r] = b - FORTE
    per = {}                                           # id -> [articoli, miglior punteggio, prima posizione, prodotti, forti]
    for fid, b, pos, d in sel:
        e = per.get(fid)
        if e is None:
            e = per[fid] = [0, b, pos, set(), 0]
        e[0] += 1
        if b > e[1]:
            e[1] = b
        if ix.prodotti:
            e[3].add(ix.prodotti[d])
        if b >= soglia[rango.get(fid)]:
            e[4] += 1
    if not con_frase:
        chiave = lambda fid: (per[fid][2], -per[fid][0])                     # noqa: E731
    else:
        def chiave(fid):
            e = per[fid]
            return rango[fid] + (-e[4], -e[1], e[2])
    out = [{"id": fid, "n": per[fid][0], "np": len(per[fid][3]) or per[fid][0]} for fid in sorted(per, key=chiave)]
    cache[catalogo] = out
    return out


def famiglie_di(risultato, quante=8, catalogo=""):
    """Le famiglie (tipi) dei risultati, dalla piu' pertinente (ordina_tipi): [{id, nome, madre, n, np}]."""
    ix = risultato.get("ix") or INDICE
    return [dict(t, nome=ix.famiglie.get(t["id"], ("", None))[0], madre=ix.famiglie.get(t["id"], ("", None))[1])
            for t in ordina_tipi(risultato, catalogo)[:quante]]


def suggerimenti(q, quanti=8):
    """Per il menu che si apre mentre si scrive: le famiglie il cui nome (o nome alternativo) contiene le parole scritte,
    l'ultima anche a meta' («valv» -> valvola)."""
    ix = INDICE
    if not ix.pronto:
        return []
    resto, _ = misure(q, domanda=True)
    toks = [t for t in re.findall(r"[a-zø0-9]+", resto) if t not in STOP]
    if not toks:
        return []
    finale = not q.endswith(" ")
    nomi = {}
    for fid, (nome, madre) in ix.famiglie.items():
        for t in (nome, madre):
            if t and t not in NON_TIPI:
                nomi.setdefault(t, set()).add(fid)
    for k, fams in alias():
        for nome in fams:
            nomi.setdefault(nome, set())
    al = {}
    for k, fams in alias():
        for nome in fams:
            al.setdefault(nome, []).append(" ".join(k))
    out = []
    for nome in nomi:
        pz = set(parole(misure(nome)[0])) | {p for a in al.get(nome, []) for p in a.split()}
        ok = True
        for j, t in enumerate(toks):
            r = parole(t)
            if not r:
                continue
            r = r[0]
            if j == len(toks) - 1 and finale:
                if not any(p.startswith(r) for p in pz):
                    ok = False
                    break
            elif r not in pz:
                ok = False
                break
        if ok:
            out.append(nome)
    out.sort(key=lambda n: (len(n), n))
    return out[:quanti]


# ======================================================================================================================
# costruzione in sottofondo e aggiornamento quando il database cambia
# ======================================================================================================================
_STATO = {"ultimo_controllo": 0.0, "in_corso": False}
OGNI = 60.0


def firma(cur):
    """Cambia quando cambiano articoli, attributi o famiglie. Prima i contatori di PostgreSQL (righe inserite / cambiate /
    cancellate: costano niente), se non si leggono un conto delle righe (qualche decimo di secondo)."""
    cur.execute("SELECT count(*), sum(n_tup_ins + n_tup_upd + n_tup_del) FROM pg_stat_user_tables "
                "WHERE relname IN ('materiale', 'materiale_attributo', 'famiglia', 'tipo_incerto', 'materiale_derivato')")
    n, conta = cur.fetchone()
    if n and conta is not None:
        return ("stat", int(conta))
    cur.execute("SELECT count(*), coalesce(sum(hashtext(codice || coalesce(nomev1, '') || coalesce(famiglia_id::text, ''))), 0) "
                "FROM materiale")
    a = cur.fetchone()
    cur.execute("SELECT count(*), coalesce(sum(hashtext(codice || chiave || valore)), 0) FROM materiale_attributo")
    b = cur.fetchone()
    cur.execute("SELECT count(*), coalesce(sum(hashtext(nome || coalesce(madre, '') || id::text)), 0) FROM famiglia")
    c = cur.fetchone()
    cur.execute("SELECT to_regclass('tipo_incerto') IS NOT NULL")
    d = (0, 0)
    if cur.fetchone()[0]:
        cur.execute("SELECT count(*), coalesce(sum(hashtext(codice || famiglia_id::text)), 0) FROM tipo_incerto")
        d = cur.fetchone()
    return (tuple(a), tuple(b), tuple(c), tuple(d))


def aggiorna(con_cursore, subito=False):
    """Ricostruisce l'indice se il database e' cambiato (controllo al massimo ogni OGNI secondi). Con subito=False la
    costruzione va in sottofondo e intanto si usa l'indice di prima (o la ricerca semplice se non c'e' ancora)."""
    adesso = time.time()
    if _STATO["in_corso"] or (not subito and adesso - _STATO["ultimo_controllo"] < OGNI and INDICE.pronto):
        return
    _STATO["ultimo_controllo"] = adesso

    def lavoro():
        try:
            f = con_cursore(firma)
            if f != INDICE.firma or not INDICE.pronto:
                nuovo = Indice()
                con_cursore(nuovo.costruisci)
                nuovo.firma = f
                _scambia(nuovo)
                print("Ricerca per nome: indice di %d articoli pronto in %.1f s" % (len(nuovo.docs), nuovo.durata), flush=True)
        except Exception as e:                       # il sito resta su: si usa la ricerca semplice
            print("Indice della ricerca non costruito:", repr(e), flush=True)
        finally:
            _STATO["in_corso"] = False

    _STATO["in_corso"] = True
    if subito:
        lavoro()
    else:
        threading.Thread(target=lavoro, daemon=True).start()


def _scambia(nuovo):
    global INDICE
    with _LOCK:
        INDICE = nuovo
        _CACHE.clear()
