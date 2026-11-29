# -*- coding: utf-8 -*-
"""Catalogo "Effebi" (Effebi SpA: valvole a sfera in ottone per acqua e gas, rubinetti, valvole di ritegno e filtri, raccordi
in ottone e bronzo filettati / a pressare / per polietilene, raccordi in rame e bronzo a saldare, ricambi e accessori per
valvole industriali). 2.811 articoli. I valori vengono dal TESTO della descrizione (origine `descrizione`), dalla colonna
Linea del CSV (vedi sotto) e dalle pagine del produttore in `effebi_fonti.py` (origine `sito`).

Come si legge la descrizione: «<gamma> <modello> <tipo di prodotto> <specifiche>», in Title Case.
  Total 0121 Valvola Sfera …        tutto quello che sta prima della prima parola di prodotto (Valvola, Raccordo, Gomito,
  Tof Link 529/ot Prolunga …        Prolunga, Kit, Leva…) e' GAMMA + MODELLO Effebi -> tipo_base «Total 0121», scritto in fondo
  Effebi-solder Hr5131 Raccordo …   al nomeV1 («…, Total 0121») e tolto dal nomeV2. Dentro ci sono anche le sigle di
                                    certificazione della gamma (Aster ACS, Galaxy DVGW, Aster KIWA): vanno anche in normativa.
  Ø1/2"  Ø1.1/4"                    attacco in pollici
  Ø1/2"fx3/4"  Ø1/2"mx16/2          m = maschio, f = femmina (-> maschio_femmina, come le parole «Femmina/femmina»)
  Ø16/2x1/2"g  Ø16/2x3/8"r          Multipinza: g / r dopo il pollice -> filettatura «G» / «R» (nel nome «1/2"G»)
  Ø16/2  Ø20/2,25  Ø16x2            tubo multistrato «diametro/spessore»: diametro = il primo numero in mm
  Ø20x1/2"  Ø35x28x35  Ø15mm        diametro del tubo (polietilene, rame) = il primo numero in mm
  Npt, Rp                            filettatura
  Dn50mm, Pn16, Sdr 7,4              DN, PN, SDR; L.72mm -> lunghezza; 3vie -> 3 vie
  Con Leva Alluminio Nera           comando «leva in alluminio» (il materiale e' della leva, non della valvola: non va in
                                    materiale) e colore «nero» (della leva/farfalla: il colore entra solo se segue il comando)
  Con Cappuccio Quadro / Piombatura / Presa Stradale, Volantino, Levetta, Manopola -> comando
  Ottone, Bronzo, Rame, Ghisa, Aisi304, Acciaio Zincato, Ptfe/Nbr/Hnbr/Fkm (guarnizioni)  -> materiale
  Cromato, Nichelato, «Ottone Giallo» dei raccordi -> finitura («giallo» = ottone non cromato; nei raccordi Tof Link e nei
                                    rubinetti Sky la descrizione scrive «Giallo» al posto di «Cromato»)
  Pressare -> tipo_raccordo «a pressare»; Eurocono -> «eurocono»
  Per Polietilene, Per Pe, Per Tubo Pe -> compatibilita' «polietilene»; «Per Titan/Argos», «Per Moon/Selene», «Per Vega»…
                                    (ricambi) -> compatibilita'; nei ricambi anche il nome della gamma a cui vanno («Leva
                                    Alluminio Triflux», «Prolunga Total/Delta/Kosmos», «Kit Leva Di Manovra Incas M»)
  Atex, Uni 7141, Acs, Dvgw, Kiwa   normativa
  Gas (parola scritta), Linea «030 Valvole Sfera Gas» -> fluidi «gas»; Linea «010 Rubinetti Sfera Acqua» -> fluidi «acqua»;
  «Olii E Idrocarburi» -> fluidi; Linea «055 Raccordi Rame a Saldare» -> tipo_raccordo «a saldare» (colonne del CSV)
  Fino A 180°c -> temperatura
Casi lasciati nel nome (ambigui):
  i Ø dei ricambi e degli accessori (leve, farfalle, cappucci, prolunghe stelo, kit, guarnizioni, O-ring, anelli: e' la misura
  della valvola o del tubo a cui vanno, non un attacco), anche gli intervalli «Ø1/4"-1/2"», «Dn40÷100», «Dn25-32»;
  le lunghezze senza unita' di prolunghe e barilotti («Ø3/8"x15», «Ø1/2"x40"»), «H.40» dei gomiti con flangia, «Sp.2/Sp.3»
  dei tee Tof Lock (spessore del tubo senza unita'), «7/1», «Bic», «339 Ot», «Ot228»; «Uni7141-13» (13 = misura del
  portagomma? resta nel nome); «Øm24x20/2» (filetto M24?); «In Lega» delle Isis (quale lega non e' scritto); «Giallo» delle
  Venus 1210 «Con Sicurezza Giallo» (non segue un comando); «Cromato» dopo «Levetta» delle Miniball (della levetta o della
  valvola? non si sa); «Staffa Femmina», «Sonda Femmina» (maschio/femmina della staffa? non si usa).
Correzioni: le 13 descrizioni vecchie in maiuscolo («VALV.DEVIATRICI OTT. A T 11/2», «1001 V.SF.OTT.VENUS FF 1" LEVA
  ALLUM.GIA LLA ATEX», «BARILOTTI OTTONE 3/8-100») riscritte come le sorelle; «11/2» -> 1.1/2; «femminax» -> «fx»;
  «Femmina Maschio» -> femmina/maschio; «Ø3/4x10» e «Ø1/2 Nero» senza virgolette; «Ø1/2"x40"» (virgolette dopo la lunghezza);
  «Ø110xdn100» -> «Ø110 x DN100»; «Valvola Sfera» -> valvola a sfera, «Valvola Ritegno» -> valvola di ritegno.
"""
import re

from ..comuni import F, it, numero
from . import effebi_fonti

VUOLE_RIGA = True

PRODOTTI = (r"valvola|valvole|rubinetto|raccordo|raccordi|gomito|curva|tee|manicotto|riduzione|nipples?|tappo|prolunga|"
            r"barilotto|bocchettone|codolo|portagomma|controdado|piletta|ghiera|tubo|boccola|kit|collare|staffa|bussola|anello|"
            r"guarnizione|o-ring|leva|farfalla|cappuccio|filtro|saracinesca|attacco|aeratore|riduttore|dispositivo|adattatore")
_RX_PROD = re.compile(r"(?<![\w/-])(?:%s)(?![\w-])" % PRODOTTI, re.I)
ACCESSORI = (r"(?:leva|levetta|farfalla|cappuccio|prolunga stelo|kit|guarnizione|o-ring|anello|chiave|rosone|riduttore|"
             r"dispositivo|disco|stelo)\b")
NON_ACCESSORI_RICAMBI = r"(?:filtro|attacco|aeratore|portagomma)\b"   # ricambi con un attacco vero

SIGLE = {"ptfe", "nbr", "hnbr", "fkm", "fpm", "epdm", "npt", "pe", "sdr", "aisi", "dn", "pn", "atex", "acs", "dvgw", "kiwa",
         "sae", "uni", "rp", "ot", "wp", "lp", "mp"}
GRAFIE = {"o-ring": "O-ring", "titan/argos": "Titan/Argos", "artemis/thesis": "Artemis/Thesis", "moon/selene": "Moon/Selene",
          "atlantis/polaris": "Atlantis/Polaris", "sky/viva": "Sky/Viva", "total/delta/kosmos": "Total/Delta/Kosmos",
          "total/kosmos": "Total/Kosmos", "galaxy/mercury": "Galaxy/Mercury", "tof-mp/lp": "TOF-MP/LP", "f-t": "F-T",
          "moon": "Moon", "vega": "Vega", "sun": "Sun", "total": "Total", "gemini": "Gemini", "antares": "Antares", "sky": "Sky",
          "viva": "Viva", "incas": "Incas", "mercury": "Mercury", "kosmos": "Kosmos", "delta": "Delta", "triflux": "Triflux",
          "venus": "Venus", "galaxy": "Galaxy", "monoblock": "Monoblock", "drainy": "Drainy", "rallenty": "Rallenty",
          "excelsior": "Excelsior", "roma": "Roma", "alba": "Alba", "tof": "Tof", "push": "Push", "extra": "Extra",
          "e-v": "E-V", "k-m": "K-M", "k-m-e": "K-M-E", "el-eh": "EL-EH", "star": "Star"}
# grafia dei pezzi del prefisso (gamma + modello)
GRAFIE_PREF = {"tof": "Tof", "link": "Link", "lock": "Lock", "copper": "Copper", "cold": "Cold", "gas": "Gas", "push": "Push",
               "multipinza": "Multipinza", "effebi": "Effebi", "solder": "Solder", "press": "Press", "unico": "Unico",
               "isol": "Isol", "sky": "Sky", "star": "Star", "viva": "Viva", "flow": "Flow", "extra": "Extra", "new": "New",
               "kiwa": "KIWA", "acs": "ACS", "dvgw": "DVGW", "ast": "AST", "fe": "FE", "pe": "PE", "ot": "OT", "ht": "HT",
               "guaritof": "Guaritof", "kittf": "KITTF", "kitcg": "KITCG", "kanx": "KANX", "kabb": "KABB", "lvq": "LVQ",
               "sga": "SGA", "sgb": "SGB", "kgua": "KGUA", "al": "AL", "rd": "RD"}
CERTIFICAZIONI = {"acs": "ACS", "dvgw": "DVGW", "kiwa": "KIWA", "atex": "ATEX"}
GAMME_RICAMBI = ["Titan/Argos", "Artemis/Thesis", "Moon/Selene", "Atlantis/Polaris", "Sky/Viva", "Total/Delta/Kosmos",
                 "Total/Kosmos", "Galaxy/Mercury", "Incas Extra", "Incas M", "Incas K-M-E", "Incas K-M", "Incas E-V", "Sun WP",
                 "Monoblock", "Antares", "Gemini", "Moon", "Vega", "Total", "Triflux", "Mercury", "Venus", "Sky", "Viva",
                 "Tof Push", "TOF-MP/LP F-T"]
DN_NORMALI = {6, 8, 10, 15, 20, 25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300}
COLORI = {"bianco": "bianco", "bianca": "bianco", "nero": "nero", "nera": "nero", "rosso": "rosso", "rossa": "rosso",
          "verde": "verde", "blu": "blu", "grigio": "grigio", "grigia": "grigio", "giallo": "giallo", "gialla": "giallo"}
MATERIALI = [  # (regex sul testo minuscolo, testo)
    (r"aisi\s*316", "acciaio inox AISI 316"), (r"acciaio\s+inox\s+aisi\s*316", "acciaio inox AISI 316"),
    (r"aisi\s*304", "acciaio inox AISI 304"), (r"acciaio\s+inox|inox", "acciaio inox"), (r"acciaio\s+zincato", "acciaio zincato"),
    (r"ottone", "ottone"), (r"bronzo", "bronzo"), (r"rame", "rame"), (r"ghisa", "ghisa"), (r"nylon", "nylon"),
    (r"alluminio", "alluminio"), (r"plastica", "plastica"), (r"ptfe", "PTFE"), (r"hnbr", "HNBR"), (r"nbr", "NBR"),
    (r"fkm", "FKM"), (r"fpm", "FPM"), (r"epdm", "EPDM"), (r"gomma", "gomma")]
COMANDI = r"(?:levetta|leva|farfalla|volantino|manopola|cappuccio (?:quadro|piombatura|presa stradale)|presa stradale)"
MAT_COMANDO = r"(?:alluminio|acciaio inox|acciaio|inox|plastificata)"
QUAL_COMANDO = r"(?:lucchettabile|forata|rallenty|prolungata)"     # restano nel valore del comando («farfalla forata»)

# --- descrizioni vecchie in maiuscolo: riscritte come le sorelle -------------------------------------------------------------
VECCHIE = [
    (r"^VALV\.DEVIATRICI OTT\. A T (\d+)/?(\d)?$", None),
    (r"^1001 V\.SF\.OTT\.VENUS FF 1\" LEVA ALLUM\.GIA LLA ATEX$",
     'Venus 1001 Valvola Sfera Ø1" Femmina/femmina Con Leva Alluminio Gialla Atex'),
    (r"^BARILOTTI OTTONE 3/8-100$", 'Barilotto Ø3/8"x100 Ottone'),
]
_POLL_VECCHI = {"1/2": "1/2", "3/4": "3/4", "1": "1", "11/4": "1.1/4", "11/2": "1.1/2", "2": "2"}

CORREZIONI = [
    (r"ø", "Ø"), (r"(?<=[a-zà-ù])Ø", " Ø"), (r"''", '"'),
    (r"\bfemminax", "fx"), (r"\bfemmina\s+maschio\b", "femmina/maschio"),
    (r'Ø([1357]/[248])x(\d)', r'Ø\1"x\2'), (r'Ø([1357]/[248])(?=\s)', r'Ø\1"'),     # non i multistrato «Ø16/2»
    (r'(Ø\d+(?:\.\d+/\d+|/\d+)?")x(\d+)"', r"\1x\2"),
    (r"Ø(\d+)xdn(\d+)", r"Ø\1 x DN\2"), (r"\bdn(\d+)mm\b", r"DN\1"),
    (r"\b(valvola|valvole|rubinetto) sfera\b", r"\1 a sfera"), (r"\ba sfera squadra\b", "a sfera a squadra"),
    (r"\bvalvola squadra\b", "valvola a squadra"), (r"\bvalvola ritegno\b", "valvola di ritegno"),
    (r"\b(\d)vie\b", r"\1 vie"), (r'\ba "([lt])"', lambda m: "a " + m.group(1).upper()),
    (r"(?<!\ba )\bpressare\b", "a pressare"), (r"\bper pe\b", "per polietilene"), (r"\bper tubo pe\b", "per tubo polietilene"),
    (r"\b(\d)chiavi\b", r"\1 chiavi"), (r"\btee (\d+x\d+)", r"tee Ø\1"), (r"\baisi(\d{3})\b", r"AISI \1"),
    (r"\buni\s?(\d{4})-(\d+)\b", r"UNI \1-\2"), (r"(\d)°c\b", r"\1 °C"), (r"\bmorosita'", "morosità"),
    (r"\bart-the\b", "Artemis/Thesis"), (r"\ba y\b", "a Y"), (r"\bresa stradale\b", "presa stradale"),
    (r'"atex"', "ATEX"), (r"Ø(\d+) x DN(\d+)", r"Ø\1, DN\2"), (r"(?<!\bper )(?<!\btubo )\bpolietilene$", "per polietilene"),
    (r"\bcollettore ([kma])\b", lambda m: "collettore " + m.group(1).upper()),
    (r"\b(diritto|doppio) (\d+x\d+)", r"\1 Ø\2"), (r'Ø(\d(?:\.\d)?/[248])(?=[mf]x)', r'Ø\1"'),
    (r'(Ø\S+") ([tl]) (?=bic |per )', lambda m: m.group(1) + " a " + m.group(2).upper() + " "),
    (r"\bottone/hnbr\b", "ottone e HNBR"),
]
_CORREZIONI = [(re.compile(a, re.I), b) for a, b in CORREZIONI]

_A, _B, _BASE = "⁣", "⁤", 0xE100
_RX_SEGNA = re.compile(_A + "(.)" + _B)
POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'
GEN = r"(?:m/m|f/f|m/f|f/m|mf|fm|ff|mm|m|f|g|r)"
MMP = r"\d+(?:,\d+)?(?:/\d+(?:,\d+)?)?"
PARTE = r'(?:%s%s?|%s)' % (POLL, GEN, MMP)
_GEN_TESTO = {"": "", "m": "M", "f": "F", "g": "G", "r": "R", "mf": "M/F", "fm": "F/M", "ff": "F/F", "mm": "M/M",
              "m/m": "M/M", "f/f": "F/F", "m/f": "M/F", "f/m": "F/M"}
_GENERI = {"m": "maschio", "f": "femmina"}


def _pollici(t):
    t = t.rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _vecchia(s):
    m = re.match(VECCHIE[0][0], s)
    if m:
        p = _POLL_VECCHI.get(m.group(1) + ("/" + m.group(2) if m.group(2) else ""), m.group(1))
        return 'Valvola Deviatrice A T Ø%s" Ottone' % p
    for rx, nuovo in VECCHIE[1:]:
        if re.match(rx, s):
            return nuovo
    return s


def _correggi(descr):
    s = _vecchia(" ".join(descr.split()))
    for rx, sost in _CORREZIONI:
        s = rx.sub(sost, s)
    return " ".join(s.split())


def _pref(tok):
    """grafia di un pezzo del prefisso (gamma + modello)"""
    def una(p):
        if not p:
            return p
        if re.search(r"\d", p):
            return p.upper()
        if p.lower() in GRAFIE_PREF:
            return GRAFIE_PREF[p.lower()]
        if len(p) <= 2:
            return p.upper()
        return p[:1].upper() + p[1:].lower()
    return "".join(una(x) if i % 2 == 0 else x for i, x in enumerate(re.split(r"([/-])", tok)))


def _dividi(s):
    """-> (prefisso gamma+modello con la grafia giusta, resto che comincia con il tipo di prodotto)"""
    m = _RX_PROD.search(s)
    if not m or m.start() == 0:
        return "", s
    return " ".join(_pref(t) for t in s[:m.start()].split()), s[m.start():]


class _Stato:
    def __init__(self):
        self.pezzi, self.at = [], {}

    def segna(self, testo):
        self.pezzi.append(testo)
        return _A + chr(_BASE + len(self.pezzi) - 1) + _B

    def metti(self, chiave, valore, num=None, unita=None):
        self.at.setdefault(chiave, F(valore, "descrizione", num, unita))


def _render(testo, pezzi):
    parole = []
    for w in testo.split(" "):
        base = re.sub(r"[^\w+/-]", "", w).lower()
        if _A in w or not w:
            parole.append(w)
        elif base in GRAFIE:
            parole.append(re.sub(re.escape(base), GRAFIE[base], w, flags=re.I))
        elif base in SIGLE or base in ("l", "t", "y"):
            parole.append(w.upper())
        elif re.search(r"\d", w) and re.search(r"[A-Za-z]", w):
            parole.append(w.upper())
        else:
            parole.append(w.lower())
    s = " ".join(parole)
    s = _RX_SEGNA.sub(lambda m: pezzi[ord(m.group(1)) - _BASE], s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s[:1].upper() + s[1:]


def analizza(cod, descr, riga=None):
    riga = riga or {}
    linea = riga.get("linea") or ""
    ricambio = linea.startswith("110")
    st = _Stato()
    prefisso, s = _dividi(_correggi(descr))
    tipo = s.lower()
    accessorio = bool(re.match(ACCESSORI, tipo)) or (ricambio and not re.match(NON_ACCESSORI_RICAMBI, tipo))
    valvola = bool(re.match(r"(?:valvola|valvole|rubinetto|saracinesca)", tipo))
    raccordo = not valvola and not accessorio and linea.startswith(("040", "055"))
    lunghezza_dopo = bool(re.match(r"(?:prolunga|barilotto|tubo filettato)", tipo))

    # --- gruppi Ø: il primo (fuori da «per …», non negli accessori) da' attacco / diametro ---------------------------------
    usato = {"fatto": False}
    s_corr = s

    def f_od(m):
        mm_finale = bool(m.group(2))
        corpo = m.group(1)
        intervallo = "÷" in corpo or (ricambio and "-" in corpo)
        parti = [p for p in re.split(r"[x÷-]", corpo, flags=re.I) if p]
        sep = re.findall(r"[x÷-]", corpo, flags=re.I)
        testi, attacchi, numeri, lettere, filetti = [], [], [], [], []
        for p in parti:
            mp = re.fullmatch(r'(%s)(%s)?' % (POLL, GEN), p, re.I)
            if mp:
                g = (mp.group(2) or "").lower()
                testi.append(mp.group(1) + _GEN_TESTO[g])
                attacchi.append((mp.group(1), g))
                lettere += [c for c in g if c in "mf"]
                filetti += [c.upper() for c in g if c in "gr"]
            else:
                testi.append(p)
                numeri.append(p)
        testo = "Ø" + "".join(t + (sep[i].lower() if i < len(sep) else "") for i, t in enumerate(testi)) + (" mm" if mm_finale else "")
        prima = s_corr[:m.start()]
        fuori = re.search(r"\bper\s+(?!(?:collettore|gas)\b)(?:(?!(?:tubo|tubi|rame|polietilene)\b)\S+\s+){1,3}$", prima, re.I)
        if usato["fatto"] or intervallo or fuori or accessorio:
            return st.segna(testo)
        usato["fatto"] = True
        if attacchi:
            st.metti("attacco", " x ".join(p + ({"": ""}.get(g, " " + _GEN_TESTO[g]) if g in ("", "m", "f", "mf", "fm",
                                                    "ff", "mm", "m/m", "f/f", "m/f", "f/m") else "") for p, g in attacchi),
                     _pollici(attacchi[0][0]), '"')
            if lettere:
                st.at["_gen"] = F("/".join(_GENERI[c] for c in lettere) if len(lettere) > 1 else _GENERI[lettere[0]])
            if filetti and len(set(filetti)) == 1:
                st.metti("filettatura", filetti[0])
        if numeri and not (attacchi and lunghezza_dopo):     # «Prolunga Ø1/2"x100»: il numero e' la lunghezza (senza unita')
            v = numero(numeri[0].split("/")[0])
            if v > 0:
                st.metti("diametro", it(v) + " mm", v, "mm")
        return st.segna(testo)
    rx_od = re.compile(r'Ø\s?(%s(?:\s?[x÷-]\s?Ø?%s)*)(\s?mm)?(?![\w"/])' % (PARTE, PARTE), re.I)
    out, pos = [], 0
    for m in rx_od.finditer(s):
        out.append(s[pos:m.start()])
        out.append(f_od(m))
        pos = m.end()
    out.append(s[pos:])
    s = "".join(out)

    # --- DN, PN, SDR, vie, lunghezza, temperatura ------------------------------------------------------------------------
    def f_dnr(m):
        return st.segna("DN%s%s%s" % (m.group(1), m.group(2), m.group(3)))
    s = re.sub(r"\bdn\s?(\d+)\s*([÷-])\s*(\d+)\b", f_dnr, s, flags=re.I)

    def f_dn(m):
        n = int(m.group(1))
        if n in DN_NORMALI and not accessorio:
            st.metti("dn", "DN%d" % n, float(n), "DN")
        return st.segna("DN%d" % n)
    s = re.sub(r"\bdn\s?(\d+)\b", f_dn, s, flags=re.I)

    def f_pn(m):
        st.metti("pn", "PN" + m.group(1), float(m.group(1)), "PN")
        return st.segna("PN" + m.group(1))
    s = re.sub(r"\bpn\s?(\d+)\b", f_pn, s, flags=re.I)

    def f_sdr(m):
        v = numero(m.group(1))
        st.metti("sdr", "SDR " + it(v), v)
        return st.segna("SDR " + it(v))
    s = re.sub(r"\bsdr\s?(\d+(?:,\d+)?)", f_sdr, s, flags=re.I)

    def f_vie(m):
        st.metti("vie", m.group(1), float(m.group(1)))
        return st.segna(m.group(1) + " vie")
    s = re.sub(r"\b(\d)\s*vie\b", f_vie, s, flags=re.I)

    def f_lung(m):
        v = numero(m.group(1))
        st.metti("lunghezza", it(v) + " mm", v, "mm")
        return "lunghezza " + st.segna(it(v) + " mm")
    s = re.sub(r"(?<![\w.])l\.\s*(\d+(?:,\d+)?)\s*mm\b", f_lung, s, flags=re.I)

    def f_temp(m):
        v = numero(m.group(1))
        st.metti("temperatura", "max %s °C" % it(v), v, "°C")
        return "fino a " + st.segna(it(v) + " °C")
    s = re.sub(r"\bfino a\s+(\d+)\s*°C", f_temp, s, flags=re.I)
    s = re.sub(r"(?<=\d)°", lambda m: st.segna("°"), s)

    basso = s.lower()

    # --- comando (valvole e rubinetti): leva / farfalla … con il materiale della leva e il colore che la segue ------------------
    if valvola:
        mco = re.search(r"\b(%s)(?:\s+(%s))?(?:\s+(%s))?\b" % (COMANDI, MAT_COMANDO, QUAL_COMANDO), basso)
        if mco:
            com = mco.group(1)
            if mco.group(2) and mco.group(2) != "plastificata":
                com += " in " + mco.group(2)
            elif mco.group(2):
                com += " " + mco.group(2)
            if mco.group(3):
                com += " " + ("Rallenty" if mco.group(3) == "rallenty" else mco.group(3))
            st.metti("comando", com)
            dopo = basso[mco.end():].split()[:3]
            for w in dopo:
                w = re.sub(r"[^\w]", "", w)
                if w in COLORI:
                    st.metti("colore", COLORI[w])
                    break
                if w in ("con", "e", "per") or _A in w:
                    break
            if mco.group(2) or mco.group(3):     # «leva alluminio» -> «leva in alluminio» nel nome
                a, b = mco.span()
                s = s[:a] + com + s[b:]
                basso = s.lower()
    elif re.match(r"(?:kit\s+)?(?:leva|farfalla|levetta)\b", tipo) or re.match(r"kit (?:leva|farfalla)", tipo):
        mc = re.search(r"(?<![\w-])(%s)(?![\w-])" % "|".join(COLORI), basso)
        if mc:
            st.metti("colore", COLORI[mc.group(1)])

    # --- materiale (non quello del comando delle valvole, non dopo «per», «girello», «raccordo», «tubo») ------------------------
    materiali = []
    for rx, testo in MATERIALI:
        for mm_ in re.finditer(r"(?<![\w-])(?:%s)(?![\w-])" % rx, basso):
            prima = basso[:mm_.start()]
            if (re.search(r"\bper\s+(?:\S+\s+){0,2}$", prima) or re.search(r"\b(?:girello in|con raccordo)\s+$", prima)
                    or (valvola and re.search(r"\btubo\s+$", prima))):
                continue
            if valvola and re.search(r"\b%s\s+(?:in\s+)?$" % COMANDI, prima):
                continue
            if any(testo in x or x in testo for x in materiali):
                continue
            materiali.append(testo)
    if "ottone" in materiali and re.search(r"ottone/hnbr", basso):
        materiali = ["ottone", "HNBR"]
    if materiali:
        st.metti("materiale", ", ".join(materiali))

    # --- finitura, colore dei raccordi -----------------------------------------------------------------------------------------
    mf = re.search(r"\b(cromato|cromata|nichelato|nichelata)\b", basso)
    if mf and not re.search(r"\blevetta\s+$", basso[:mf.start()]):
        st.metti("finitura", {"cromata": "cromato", "nichelata": "nichelato"}.get(mf.group(1), mf.group(1)))
    elif (raccordo or tipo.startswith("rubinetto")) and re.search(r"\bgiall[oa]\b", basso) and "colore" not in st.at:
        st.metti("finitura", "giallo")

    # --- normativa, fluidi, tipo di raccordo, compatibilita' -----------------------------------------------------------------
    norme = []
    for w, t in CERTIFICAZIONI.items():
        if re.search(r"(?<![a-z])%s(?![a-z])" % w, (prefisso + " " + s).lower()):
            norme.append("AST-DVGW" if t == "DVGW" and re.search(r"\bast-dvgw\b", basso) else t)
    mu = re.search(r"\buni\s?(\d{4}(?:-\d+)?)\b", s, re.I)
    if mu:
        norme.append("UNI " + mu.group(1))       # «UNI 7141-13» come scritto (il -13 non si sa cosa sia: resta attaccato)
    if norme:
        st.metti("normativa", ", ".join(norme))
    fluidi = []
    if re.search(r"\bgas\b", (prefisso + " " + s).lower()) or linea.startswith("030"):
        fluidi.append("gas")
    if linea.startswith("010"):
        fluidi.append("acqua")
    if re.search(r"\bolii e idrocarburi\b", basso):
        fluidi.append("olii, idrocarburi")
    if fluidi:
        st.metti("fluidi", ", ".join(fluidi))
    if re.search(r"\ba pressare\b", basso):
        st.metti("tipo_raccordo", "a pressare")
    elif re.search(r"\beurocono\b", basso):
        st.metti("tipo_raccordo", "eurocono")
    elif linea.startswith("055"):
        st.metti("tipo_raccordo", "a saldare")
    mfil = re.search(r"\b(npt|rp)\b", basso)
    if mfil:
        st.metti("filettatura", mfil.group(1).upper() if mfil.group(1) == "npt" else "Rp")

    # --- maschio / femmina: parole scritte (fuori da «per …», non «staffa/sonda femmina») o lettere dopo il pollice -----------
    gen = st.at.pop("_gen", None)
    testo_mf = re.sub(r"\bper\b(?!\s+(?:collettore|gas)\b).*$", "", s, flags=re.I)
    testo_mf = re.sub(r"\b(?:staffa|sonda)\s+(?:maschio|femmina)\b", "", testo_mf, flags=re.I)
    parole = {"/".join(x for x in p if x).lower()
              for p in re.findall(r"\b(maschio|femmina)(?:\s*/\s*(maschio|femmina))?(?:\s*/\s*(maschio|femmina))?\b", testo_mf, re.I)}
    if len(parole) == 1:
        st.metti("maschio_femmina", parole.pop())
    elif not parole and gen is not None:
        st.at["maschio_femmina"] = gen

    nome = _render(s, st.pezzi)
    nome = re.sub(r"\bcollettore ([kma])\b", lambda m: "collettore " + m.group(1).upper(), nome)   # «per collettore K»

    # --- compatibilita': tubo (polietilene, rame) o gamma/modello a cui va il ricambio ----------------------------------------
    mtubo = re.search(r"\bper\s+((?:tubo\s+)?polietilene)\b", nome, re.I)
    mcoll = re.search(r"\bper\s+(collettore(?: [KMA])?)(?=\s|$)", nome)
    if mtubo:
        st.metti("compatibilita", mtubo.group(1))
    elif mcoll:
        st.metti("compatibilita", mcoll.group(1))
    elif valvola and re.search(r"\btubo rame\b", nome, re.I):
        st.metti("compatibilita", "tubo rame")
        nome = re.sub(r"\btubo rame\b", "per tubo rame", nome)
    else:
        mp = re.search(r"\bper\s+([A-Z][\w/-]*(?:\s+(?:[A-Z][\w/-]*|WP|F-T))*)", nome)
        if mp and not re.match(r"(?:Ø|DN)", mp.group(1)):
            st.metti("compatibilita", mp.group(1))
        elif ricambio:
            trovate = [g for g in GAMME_RICAMBI if re.search(r"(?<![\w/-])%s(?![\w/-])" % re.escape(g), nome, re.I)]
            trovate = [g for g in trovate if not any(g != h and g.lower() in h.lower() for h in trovate)]
            if trovate:
                st.metti("compatibilita", ", ".join(trovate))
        mpp = re.search(r"\bper\s+(pompe|attuatori?(?:\s+\w+)*?(?=\s+(?:semplice|doppio)|$|\s+DN))", nome, re.I)
        if "compatibilita" not in st.at and mpp:
            st.metti("compatibilita", mpp.group(1))

    if prefisso:
        st.metti("tipo_base", prefisso)
        nome = nome.rstrip(" ,") + ", " + prefisso
    return nome, effebi_fonti.integra(cod, {k: v for k, v in st.at.items() if not k.startswith("_")})


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}


def _gamma(at):
    return (at.get("tipo_base") or {}).get("valore", "")


AMBIGUI = [
    (r"\b(bic|339 OT|OT228|7/1)\b", "«%s»: sigla non spiegata: lasciata nel nome"),
    (r"\b(UNI ?7141-\d+)\b", "«%s»: il numero dopo la norma e' la misura del portagomma? Lasciato nel nome"),
    (r"(ØM24X20/2)", "«%s»: filetto M24? Non e' chiaro: nessun attacco, lasciato nel nome"),
    (r"\bin lega\b", "«In lega»: quale lega non e' scritto: nessun materiale"),
    (r"\bcon sicurezza giall[oa]\b", "«Giallo» dopo «con sicurezza»: colore della sicura, della leva o della valvola? Nessun colore"),
    (r"\blevetta cromat[oa]\b", "«Cromato» dopo «levetta»: finitura della levetta o della valvola? Nessuna finitura"),
    (r"\b((?:staffa|sonda) femmina)\b", "«%s»: maschio/femmina della staffa o della sonda, non della valvola: non usato"),
    (lambda c, n, at: c[:4] in effebi_fonti.IN_DUE_PAGINE and "venus" in _gamma(at).lower(),
     "Le pagine Galaxy e Venus elencano entrambe questo articolo con temperature diverse (-15÷120 °C contro -20÷60 °C): "
     "nessuna temperatura dal sito"),
    (lambda c, n, at: _gamma(at).lower().startswith("kronos"),
     "PN: la pagina Kronos ha due tabelle di PN per misura diverse fra loro: nessun PN dal sito"),
    (lambda c, n, at: "push" in _gamma(at).lower() and "filettatura" not in at,
     "Filettatura: non si sa se vale la pagina Tof PE/F (ISO 228) o Tof Push (UNI ISO 7/1): filettatura non inserita"),
]
_TESTI = {"diametro": "«%s» del ricambio/accessorio: e' la misura della valvola o del tubo a cui va, non un attacco: "
                      "nessun attributo"}
_analizza_base = analizza


def analizza(cod, descr, *riga):
    nome, at = _analizza_base(cod, descr, *riga)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI, testi=_TESTI)
    return nome, at
