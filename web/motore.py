# -*- coding: utf-8 -*-
"""Motore della RICERCA PER NOME (2026-11-29): si scrive che cosa serve, come lo direbbe un idraulico, e si trova l'articolo.

Come funziona
  * All'avvio del sito (e quando il database cambia) si costruisce in memoria un INDICE di tutti gli articoli: per ogni
    articolo le parole del nome (nomeV1, nomeV2), della famiglia (e della madre, dei tipi in cui sta ANCHE), della gamma /
    modello, del catalogo, della descrizione originale, dei valori degli attributi, e i CODICI (fornitore, interno, EAN).
  * Le MISURE si leggono allo stesso modo nella frase di chi cerca e negli articoli, e diventano "gettoni" uguali per tutte le
    grafie (vedi `misure`):
        pollici   1/2  1/2"  ½  mezzo  mezzo pollice  G1/2  Rp 1/2      -> p:1/2
                  1.1/4  1-1/4  1 1/4  1"1/4  11/4  pollice e un quarto  -> p:1.1/4
                  1"  un pollice  2 pollici                               -> p:1  p:2
        diametro  Ø20  ø 20  d20  d.20  diam 20  diametro 20             -> d:20      (20mm, 20 mm = Ø20 OPPURE 20 mm)
        DN / PN   DN20  dn 20  /  PN16  pn 10/16                         -> dn:20  /  pn:16
        filetto   M10  m 10  M8/M10                                      -> m:10
        maschio / femmina  maschio  femmina  M/F  mf  F/F  ff  1/2F  1/2" m  -> sx:m  sx:f  sx:mf  sx:ff  sx:mm
        altro     3 bar  230 V  1500 W  90°  90 gradi  3 vie  tre vie  300 mm  30 cm
    Un numero scritto da solo («tee 20», «valvola 1») vale per tutte le misure possibili: Ø, DN, pollici, mm, angolo...
    (l'ordine mette prima chi ha quel valore come attributo).
  * Le PAROLE si confrontano per radice (valvola = valvole, tubo = tubi, bianco = bianchi, doppia = doppio), con i
    sinonimi di sinonimi_ricerca.json e i nomi alternativi delle famiglie di alias_famiglie.json («clapet» = Valvola di
    ritegno). Una parola che non c'e' in nessun articolo si completa (press -> pressare, pressatrice) o si corregge se e'
    scritta male (valvla -> valvola).
  * Tutte le parole devono esserci (E). Se insieme non danno niente, si toglie la parola che blocca e si dice quale.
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
    s = s.replace("''", '"').replace("”", '"').replace("“", '"').replace("″", '"').replace("×", "x").replace("÷", "-")
    s = s.replace("’", "'").replace("–", "-").replace("—", "-").replace("Φ".lower(), "ø").replace("⌀", "ø")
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


# ---- modi di dire le misure a parole (prima di leggere le cifre) ------------------------------------------------------
_PAROLE_NUM = {"un": "1", "uno": "1", "una": "1", "due": "2", "tre": "3", "quattro": "4", "cinque": "5", "sei": "6"}
# (regex, gettoni): la misura detta a parole diventa SUBITO un gettone (se si riscrivesse in cifre, «un pollice 3/4» si
# leggerebbe 1.3/4 e «2" mezzo» 2.1/2). Solo nella frase di chi cerca.
_DETTE = [
    (r"\b(?:un\s+|1\s+)?pollic[ei]\s+e\s+(?:un\s+|1\s+)?mezzo\b", {"p:1.1/2"}),
    (r"\b(?:un\s+|1\s+)?pollic[ei]\s+e\s+(?:un\s+|1\s+)?quart[oi]\b", {"p:1.1/4"}),
    (r"\b(?:un|uno|1)\s+e\s+(?:un\s+)?mezzo\b", {"p:1.1/2"}),
    (r"\b(?:un|uno|1)\s+e\s+(?:un\s+)?quart[oi]\b", {"p:1.1/4"}),
    (r"\b(?:due|2)\s+(?:pollici\s+)?e\s+(?:un\s+)?mezzo\b", {"p:2.1/2"}),
    (r"\b(?:tre|3)\s+(?:pollici\s+)?e\s+(?:un\s+)?mezzo\b", {"p:3.1/2"}),
    (r"\bmezzo\s+metro\b", {"mm:500"}),
    (r"\bmezzo\s+pollice\b", {"p:1/2"}),
    # «mezzo manicotto», «mezzo giunto» sono pezzi, non misure
    (r"\bmezzo\b(?!\s+(?:manicott|giunt|tub|bocchetton|raccord|nippl|tee|curv|gomit|metr|cartell))", {"p:1/2"}),
    (r"\b(?:tre|3)\s*quart[io](?:\s+di\s+pollice)?\b", {"p:3/4"}),
    (r"\b(?:un|1)\s+quart[oi](?:\s+di\s+pollice)?\b", {"p:1/4"}),
    (r"\b(?:tre|3)\s+ottav[io](?:\s+di\s+pollice)?\b", {"p:3/8"}),
    (r"\b(?:un|1)\s+ottav[oi](?:\s+di\s+pollice)?\b", {"p:1/8"}),
    (r"\b(?:cinque|5)\s+ottav[io](?:\s+di\s+pollice)?\b", {"p:5/8"}),
    (r"(?<![/.,\d])\b(un|uno|due|tre|quattro|cinque|sei|[1-9])\s+pollic[ei]\b", lambda m: {"p:" + _PAROLE_NUM.get(m.group(1), m.group(1))}),
    (r"\bpollice\b", {"p:1"}),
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


SUFF_SESSO = r'(?:\s*(?P<sx>[mf])(?:\s*/\s*(?P<sx2>[mf]))?(?=$|[^a-z0-9]|x))?'
_MISURE = []


def _misura(rx):
    def dec(f):
        _MISURE.append((re.compile(rx), f))
        return f
    return dec


@_misura(r'(?<![\d./,])(?P<i>[12])(?P<f>1/[24])(?![\d/])' + r'(?:\s*")?' + SUFF_SESSO)      # 11/4 11/2 21/2 (Tirinnanzi)
def _m_tirinnanzi(m, dom):
    return [{"p:" + m["i"] + "." + m["f"]} | _sesso(m["sx"], m["sx2"])]


@_misura(r'(?<![\d./,a-z])(?:(?:g|r|rp|rc)\s?)?(?:(?P<i>[1-9])(?:\s*[.\-]\s*|\s+e\s+|"(?=\d)|\s+))?(?P<f>[1357]/(?:2|4|8|16))(?![\d/])'
         r'(?:\s*"|\s+(?:di\s+)?pollic[ei]\b)?' + SUFF_SESSO)
def _m_frazione(m, dom):
    return [{"p:" + _pollice(m["i"], m["f"])} | _sesso(m["sx"], m["sx2"])]


@_misura(r'(?<![\d./,])(?:(?:g|r|rp|rc)\s?)?(?P<i>[1-9])\s*"' + SUFF_SESSO)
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


@_misura(r'(?<![\d.,])(?P<n>' + NUM + r')\s*(?P<u>mbar|bar)\b')
def _m_bar(m, dom):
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


@_misura(r'\bmaschi[oe]?\s*[/\-]?\s*femmin[ae]\b|\bfemmin[ae]\s*[/\-]?\s*maschi[oe]?\b')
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


@_misura(r'(?<![a-z0-9])(?P<a>[mf])\s*/\s*(?P<b>[mf])(?![a-z0-9])')
def _m_mf_sigla(m, dom):
    return [_sesso(m["a"], m["b"])]


_SIGLE_SESSO = re.compile(r'(?<![a-z0-9.,])(ff|mf|fm|mm)(?![a-z0-9])')     # nella domanda: «valvola ff», «nipplo mm»
_SIGLE_SESSO_ART = re.compile(r'(?<![a-z0-9.,/])(ff|mf|fm)(?![a-z0-9/])')    # negli articoli («mm» = millimetri)
_NUMERO = re.compile(r'(?<![a-z0-9.,/])(' + NUM + r')(?![\d/])')
_PAROLA_VERA = re.compile(r"[a-z]{3,}")
_PAROLA = re.compile(r"\d+[.,]\d+(?![\d.,a-z])|[a-zø0-9]+(?:[-'][a-zø0-9]+)*")
ANGOLI = {"15", "30", "45", "60", "67", "87", "88", "90", "135", "180"}
PN_TIPICI = {"6", "10", "16", "25", "40"}
VOLT_TIPICI = {"12", "24", "230", "400"}


def misure(testo, domanda=False):
    """-> (resto del testo, [(testo trovato, {gettoni alternativi})]). `domanda`=True per la frase di chi cerca (alcune
    scritte valgono di piu': «20 mm» puo' essere un Ø; «ff» da sola = femmina/femmina)."""
    s = normalizza(testo)
    trovate = []
    if domanda:
        for rx, gettoni in _DETTE:
            def detta(m, gettoni=gettoni):
                trovate.append((m.group(0).strip(), gettoni(m) if callable(gettoni) else set(gettoni)))
                return " § "
            s = rx.sub(detta, s)
    for rx, f in _MISURE:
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
        self.doc_di = {}        # codice -> doc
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
        cur.execute("SELECT codice, cod_fornitore, catalogo, coalesce(marca, ''), coalesce(nomev1, ''), coalesce(nomev2, ''), "
                    "coalesce(descrizione, ''), coalesce(linea, ''), coalesce(serie, ''), famiglia_id FROM materiale")
        righe = cur.fetchall()

        gettoni = {}            # gettone -> {doc: peso}
        forme = {}              # radice -> parola intera come e' scritta nei nomi (valvol -> valvola): per dire che cosa si e' capito
        vere = {}               # parole intere dei nomi e dei valori -> quante volte: le parole su cui si corregge chi scrive male
        docs, codici, doc_di = [], {}, {}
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
            for w in _PAROLA_VERA.findall(normalizza(v1)):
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
                for w in _PAROLA_VERA.findall(normalizza(valore)):
                    vere[w] = vere.get(w, 0) + 1
                msa, pwa = analizza(valore)
                metti(doc, msa | set(_gettoni_attributo(chiave, valore, num)), P_MISURA_ATTR)
                metti(doc, pwa, P_BASE if chiave == "tipo_base" else P_ATTR)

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
        for w in vere:
            for i in range(len(w)):
                canc.setdefault(w[:i] + w[i + 1:], []).append(w)
        self.vere = vere
        self.docs, self.post, self.vocab, self.cancellazioni = docs, post, vocab, canc
        self.codici, self.codici_ord, self.famiglie, self.doc_di = codici, sorted(codici), famiglie, doc_di
        self.forme = forme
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


def alias():
    """[(chiave = radici della frase, [nomi di famiglia])] dal piu' lungo; si usano solo gli «alias» (non i da_confermare)."""
    dati = _leggi_json(FILE_ALIAS).get("famiglie", {})
    voci = {}
    for nome, d in dati.items():
        for a in d.get("alias", []):
            k = _chiave_frase(a)
            if k:
                voci.setdefault(k, set()).add(nome)
    return sorted(((k, sorted(v)) for k, v in voci.items()), key=lambda x: -len(x[0]))


def sinonimi():
    """{radice: [radici equivalenti]} da sinonimi_ricerca.json: «gruppi» = parole che valgono l'una per l'altra,
    «verso» = una parola che vale anche per altre (lavandino -> lavabo, lavello), non il contrario."""
    dati = _leggi_json(FILE_SINONIMI)
    out = {}
    for gruppo in dati.get("gruppi", []):
        rad = [radice(normalizza(w)) for w in gruppo if " " not in w.strip()]
        for r in rad:
            out.setdefault(r, set()).update(x for x in rad if x != r)
    for w, altre in dati.get("verso", {}).items():
        out.setdefault(radice(normalizza(w)), set()).update(radice(normalizza(a)) for a in altre if " " not in a.strip())
    return {k: sorted(v) for k, v in out.items()}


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
        if self.famiglie:
            ids = {i for i, (nome, madre) in ix.famiglie.items() if nome in self.famiglie or madre in self.famiglie}
            for d, (_, fid, _, _) in enumerate(ix.docs):
                if fid in ids:
                    out[d] = max(out.get(d, 0), P_FAMIGLIA)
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
                 "ottavo", "diametro", "diametri", "gradi", "metro", "metri", "litri", "litro", "volt", "watt", "quattro", "cinque")


def correggi_chiavi(q, ix):
    """La frase con le parole delle misure scritte male corrette (solo parole che negli articoli non ci sono) e l'elenco
    delle correzioni [(scritta, corretta)]."""
    corrette = []
    testo = normalizza(q)

    def sost(m):
        w = m.group(0)
        if w in CHIAVI_MISURE or getattr(ix, "vere", {}).get(w, 0) >= 5 or len(w) < 4:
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
    """Le parole dei nomi alternativi delle famiglie e dei sinonimi (non sono scritte negli articoli, ma si correggono)."""
    out = set()
    for k, _ in alias():
        for w in k:
            if w.isalpha():
                out.add(w)
    for k, v in sinonimi().items():
        out.add(k)
        out.update(v)
    return {w for w in out if len(w) >= 4}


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
    df = sum(ix.df(g) for g, _ in alt)
    alias1 = {k[0] for k, _ in alias() if len(k) == 1}
    corr = []                          # (radice, parola) delle correzioni, dalla piu' vicina
    if tok.isalpha() and len(tok) >= 3:
        for c, d, n in ix.correggi(tok):
            r = radice(c)
            if r != principale and (r in ix.post or r in alias1) and r not in [x for x, _ in corr]:
                corr.append((r, c))
    pref0 = ix.completa(radice(tok) if ultima else principale, 60) if (len(principale) >= 4 or ultima and len(tok) >= 2) \
        and principale.isalpha() else []
    if ultima and pref0:
        pref0 = sorted(pref0, key=lambda g: -ix.df(g))[:25]
    if df and pref0 and (ultima or df < 30 or 4 * df < sum(ix.df(g) for g in pref0)):   # «press» = anche «pressare»
        alt += [(g, 0.7) for g in pref0]
        etich = tok + "… (" + ", ".join(ix.forma(g) for g in pref0[:3]) + ("…" if len(pref0) > 3 else "") + ")"
    if not df:
        if corr:                       # scritta male: le parole vere piu' vicine
            alt += [(g, 0.65 if j == 0 else 0.55) for j, (g, _) in enumerate(corr[:3])]
            etich, tipo, lettura = tok + " → " + corr[0][1], "corretta", corr[0][0]
        pref = pref0 if ultima else (ix.completa(principale) if len(principale) >= 3 else [])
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
    if df and corr and ix.vere.get(tok, 0) <= 3 and ix.vere.get(corr[0][1], 0) >= 20 * max(1, ix.vere.get(tok, 0)):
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
    q, chiavi_corrette = correggi_chiavi(q, ix)
    resto, trovate = misure(q, domanda=True)
    conds = []
    for scritta, alt in trovate:
        sx = [g for g in alt if g.startswith("sx:")]
        altre = [g for g in alt if not g.startswith("sx:")]
        if altre:
            conds.append(Condizione(scritta, "misura", [(g, 1.0) for g in sorted(altre)],
                                    " o ".join(_etichetta_misura(g) for g in sorted(altre))))
        if sx:                                                 # «ff» = femmina/femmina (meglio) o almeno un lato femmina
            piu = max(sx, key=len)
            conds.append(Condizione(scritta, "misura", [(g, 1.0 if g == piu else 0.6) for g in sx], _etichetta_misura(piu)))
    # parole e numeri rimasti, in ordine («16x2» = 16 e 2)
    resto = re.sub(r"(?<=\d)\s*x\s*(?=\d)", " ", resto)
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
    rad = {i: (letture[i]["lettura"] if letture.get(i) else (parole(t) or [""])[0]) for i, t in enumerate(pezzi)}
    usati = set()
    for chiave, nomi in alias():                       # tutte le parole del nome alternativo, in qualunque ordine
        idx = []
        for w in chiave:
            i = next((i for i, r in rad.items() if r == w and i not in usati and i not in idx), None)
            if i is None:
                break
            idx.append(i)
        else:
            idx.sort()
            usati.update(idx)
            testo = " ".join(pezzi[i] for i in idx)
            if len(chiave) == 1:                       # una parola: la famiglia, la parola o i suoi sinonimi
                alt = [(chiave[0], 1.0)] + [(s, 0.9) for s in sinonimi().get(chiave[0], ())]
                conds.append(Condizione(testo, "alias", alt, "«" + testo + "» = " + " / ".join(nomi), famiglie=nomi))
            else:
                conds.append(Condizione(testo, "alias", [], "«" + testo + "» = " + " / ".join(nomi), famiglie=nomi,
                                        frase=list(chiave)))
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
            c.peso_frase, c.parole_n = 2.0, 2
            conds.append(c)
            continue
        if L["unite"]:                      # due parole attaccate: tutte e due
            conds.append(Condizione(tok, tipo, alt, etich, frase=L["unite"]))
            continue
        pezzi_sigla = [g for g in gs[1:] if g not in STOP and g != "x"] if not principale.isalpha() else []
        if len(pezzi_sigla) > 1:            # sigla o parola col trattino: intera, o tutti i suoi pezzi (sigma20 = sigma e 20)
            c = Condizione(tok, "sigla" if tipo == "parola" else tipo, alt, etich, frase=pezzi_sigla)
        else:
            c = Condizione(tok, tipo, alt, etich)
        c.riserva = L["riserva"]
        c.parola_giusta = L["corr"][0][1] if L["corr"] else ""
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
    # 1. un codice (fornitore, interno, EAN) scritto per intero: solo quello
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
    # 3b. ancora niente: si toglie la parola che blocca (prima quelle che non trovano niente da sole, poi quelle corrette o
    #     completate, che sono le meno sicure, poi la piu' comune, che dice meno sull'articolo)
    while not acc and len(attive) > 1:
        vuote = [i for i in attive if not mappe[i]]
        if vuote:
            via = vuote[0]
        else:
            buone = [i for i in attive if unisci([j for j in attive if j != i])]
            via = max(buone or attive, key=lambda i: (conds[i].tipo in ("corretta", "completata"), len(mappe[i])))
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
    # 4. ordine: punteggio + quanto del nome dell'articolo e' coperto dalla frase
    n_parole = sum(getattr(conds[i], "parole_n", 1) for i in attive
                   if conds[i].tipo in ("parola", "alias", "completata", "corretta"))
    out = []
    for d, s in acc.items():
        _, fid, lv2, _ = ix.docs[d]
        copertura = min(1.0, n_parole / lv2) if lv2 else (1.0 if n_parole == 0 else 0.5)
        out.append((d, s + 3.0 * copertura))
    for d, s in per_codice.items():
        if d not in acc:
            out.append((d, s))
        else:
            out.append((d, s + 200.0))
    out.sort(key=lambda x: -x[1])
    vista = []
    for i, c in enumerate(conds):
        vista.append({"testo": c.testo, "tipo": c.tipo, "etichetta": c.etichetta, "n": c.n, "tolta": i not in attive})
    for c in note:
        vista.append({"testo": c.testo, "tipo": "corretta", "etichetta": c.etichetta, "n": None, "tolta": False})
    return {"docs": out, "condizioni": vista, "tolte": tolte, "codice": bool(per_codice) and not acc, "ix": ix, "forse": forse}


def codici_di(risultato):
    """I codici interni dei risultati, nell'ordine di pertinenza."""
    if "codici" not in risultato:
        ix = risultato.get("ix") or INDICE
        risultato["codici"] = [ix.docs[d][0] for d, _ in risultato["docs"]]
    return risultato["codici"]


def famiglie_di(risultato, quante=8):
    """Le famiglie (tipi) dei risultati, dalla piu' pertinente: [{id, nome, madre, n}]."""
    ix = risultato.get("ix") or INDICE
    per = {}
    for pos, (d, s) in enumerate(risultato["docs"]):
        fid = ix.docs[d][1]
        if fid is None:
            continue
        e = per.setdefault(fid, [0, 0.0, pos])
        e[0] += 1
        e[1] += s
    elenco = sorted(per.items(), key=lambda x: (x[1][2], -x[1][0]))[:quante]
    return [{"id": fid, "nome": ix.famiglie.get(fid, ("", None))[0], "madre": ix.famiglie.get(fid, ("", None))[1], "n": e[0]}
            for fid, e in elenco]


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
                "WHERE relname IN ('materiale', 'materiale_attributo', 'famiglia', 'tipo_incerto')")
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
