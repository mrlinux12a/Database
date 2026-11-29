# -*- coding: utf-8 -*-
"""Catalogo "Tecnosystemi" (Tecnosystemi S.p.A. Societa' Benefit, Vittorio Veneto TV). 1.551 articoli in tre Linee:
  * «001 Smart Clima» (1.218): canaline in PVC Excellens / Optima e accessori (curve, derivazioni, manicotti, terminali,
    rosoni, tappi, riduzioni), raccorderia e tubi in rame per il condizionamento, antivibranti e basi a pavimento (Extreme,
    Suelo, Pitagora, Genius, Zeus, Hercules), bacinelle raccogli condensa e cavi scaldanti, mini pompe e pompe per condensa
    (Easy Flow, Easy One, Sorriso, Smart Flow, TS), predisposizioni da incasso, raccordi/pipette/pilette e sifoni per lo
    scarico condensa, coperture e gabbie per unita' esterne (TS-Cover, gusci, teli, tettucci), staffe e mensole (Galileo,
    Giotto, Leonardo, Donatello, Michelangelo, Raffaello, Keplero, Spirit, Classic, Mini-Chiller, Empire, Freedom, Mercury),
    tubi di scarico condensa rigidi TCR e flessibili, prodotti per pulizia e manutenzione;
  * «035 Toolsplit» (291): pompe per vuoto e stazioni di recupero, raccorderia SAE in ottone (bocchettoni, giunti a doppia
    cartella, rubinetti), tubi flessibili di carica, gruppi manometrici, utensili (flangiatubo, allargatubo, curvatubo,
    tagliatubi, sbavatubi), strumenti di misura, bombole, cercafughe;
  * «040 Showgas» (114): termostati, flessibili estensibili per gas e acqua (caldaie), regolatori ed elettrovalvole,
    pompe per condensa acida, canaline Refline e accessori, box copricaldaia, armadietti copricontatore.

Come si legge la descrizione (regole in `normalizza` / `_canaline` / `_attributi`, casi singoli in `FIX`):
  * Title Case regolare, poco abbreviato. «(conf. 5 Pz.)», «(5 Pz)», «(conf.10 Pz.)», «(box 10pz.)», «(conf. 5 Coppie)»,
    «Confezione 3 …» -> «, confezione da N pezzi/coppie» (confezione). «Rotolo 50 M» -> «rotolo da 50 m».
  * Canaline e accessori: la SIGLA del modello «Ca 100-exc», «T102 - Opt», «Cae Cae102 - Opt», «Tmq 102 Opt» -> «CA 100-EXC»,
    «T 102-OPT» e la gamma (Excellens / Optima) con la versione («Top Line», «New Line», «Eco Line», «Black/Brown/Grey Line»,
    «Clean») vanno in fondo al nomeV1 -> tipo_base («Excellens CA 100-EXC Black Line»). La gamma si scrive solo se il
    catalogo la scrive (il suffisso -EXC / -OPT della sigla resta nella sigla). «White/Black/Grey/Ivory/Brown» da soli =
    colore (bianco/nero/grigio/avorio/marrone); le «… Line» sono nomi di versione, non colori.
  * Pollici: «1"1/4», «1" 1/4», «1"-1/4», «Cu 3/4», «1/4 - 1/2» -> «Ø1.1/4"», «Ø3/4"», «Ø1/4" - 1/2"». Per i raccordi in
    rame a saldare, i tubi, l'isolante, le valvole a sfera «per tubo», i tappi e gli utensili per tubi il pollice e' il Ø
    del TUBO -> diametro (num in mm); per la raccorderia SAE filettata (bocchettoni, giunti a cartella, rubinetti,
    guarnizioni, flessibili, filtri) -> attacco. «F/f», «M/m», «M/f» -> maschio_femmina; «M 1/2" - F 3/8"» -> «Ø1/2"Mx3/8"F».
  * Tubi in rame: «1" (25 40mm)» = Ø 25,40 mm (virgola persa nel catalogo), «Sp. 1 25mm» = spessore 1,25 mm, «Sp. 1 0-1 0»
    = 1,0 / 1,0 mm (tubo accoppiato), «L=4m» -> lunghezza.
  * Gas refrigeranti «Per Gas R410a - R32» -> fluidi «gas R410A, R32»; «Tr422abcd (r22)» = TR422ABCD (R22).
  * kg di staffe, mensole e antivibranti = carico (portata), NON peso: nessun attributo, restano nel nome.
Dati del sito www.tecnosystemi.com (pagine HTML, collegamento codice per codice: il codice fornitore e' il codice del
modello della pagina): vedi tecnosystemi_fonti.py.
"""
import re

from ..comuni import F, it, numero
from . import tecnosystemi_fonti as fonti

VUOLE_RIGA = True

# nomi scritti a mano (descrizioni fuori schema): nomeV1 finale con il solo testo del catalogo, abbreviazioni sciolte
FIX = {
    "SCC600079BOX": "Deodorante spray per unità interne 7734802, espositore da banco, confezione da 12 pezzi",
    "SCC600115": "Purificatore d'aria per ambienti con lampade UV, filtro HEPA, Air Clean",
    "11126353": "Manicotto M.T.G., confezione da 10 pezzi",
    "SCC600095": "Espositore da banco completo di 40 profumatori (10 per fragranza)",
}

ABBREV = [   # (regex sul testo minuscolo, sostituzione) nell'ordine
    (r"\bunita\b", "unità"), (r"\bindustry\b", "Industry"), (r"\bindusty\b", "Industry"),
    (r"\bincl\.\s*", "inclinato "), (r"\breg\.\s*col\b", "regolabile colore"), (r"\breg\.\s*", "regolabile "),
    (r"\bfis\.\s*", "fissaggio "), (r"\batt\.\s*", "attacco "), (r"\bcond\.\s*", "condensa "), (r"\bmod\.\s*", "modello "),
    (r"\blarg\.\s*", "larghezza "), (r"\blung\.\s*", "lunghezza "), (r"\bn°\s*(?=\d)", ""), (r"\bshuko\b", "Schuko"),
    (r"\bclass 1\b", "classe I"), (r"\ba/c\b", "A/C"), (r"\bn\.c\.-n\.a\.", "NC-NA"), (r"\b2p\+e\b", "2P+E"),
    (r"\bazotoidrogeno\b", "azoto-idrogeno"), (r"\btermina uscita\b", "terminale uscita"),
    (r"\bcurva\s+angolo interna\b", "curva ad angolo interno"), (r"\bcurva\s+angolo\b", "curva ad angolo"),
    (r"\bderivazione a t\b", "derivazione a T"), (r"\braccordo a t\b", "raccordo a T"), (r"\bgiunto a t\b", "giunto a T"),
    (r"\braccordo a y\b", "raccordo a Y"), (r"\braccordo y\b", "raccordo a Y"), (r"\bderivazione a y\b", "derivazione a Y"),
    (r"\bad s\b", "a S"), (r"\bfornit[oa] in valig(?:etta|ia)\b", "in valigetta"), (r"\bin valigia\b", "in valigetta"),
    (r"\bcrick\b", "cricchetto"), (r"\bcricco b\b", "cricchetto B"),
    (r"\bda sotto-split\b", "da sotto split"), (r"\bfan-coil\b", "fan coil"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

COLORI_EN = {"white": "bianco", "black": "nero", "grey": "grigio", "ivory": "avorio", "brown": "marrone", "avorio": "avorio"}


def _conf(t):
    """«(conf. 5 Pz.)», «(5 Pz)», «(box 10pz.)», «(conf. 5 Coppie)», «(200pz)» -> testo senza, (n, unita)"""
    m = re.search(r"\(\s*(?:conf|box)?\.?\s*(\d+)\s*(pz|coppie)\.?\s*\)", t)
    if m:
        return (t[:m.start()] + t[m.end():]).strip(), (int(m.group(1)), m.group(2))
    m = re.match(r"^confezione (\d+) (?:pz )?(.*)$", t)
    if m:
        return m.group(2), (int(m.group(1)), "pz")
    return t, None


def normalizza(descr):
    t = " ".join(descr.split())
    # virgolette intorno ai nomi: «"extreme 100 - 20" 1000», «"raccordo A "t" Per», «Ts-cover" Large» (non i pollici 1/2")
    t = re.sub(r'(?:^|(?<=[\s(]))"([^"]*?[A-Za-z][^"]*?)"', r"\1", t)
    t = re.sub(r'(?<=[A-Za-z])"|(?:^|(?<=\s))"(?=[A-Za-z])', "", t)
    t = t.replace("''", "")
    t = t.lower().replace("ø", "Ø")
    t, conf = _conf(t)
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    # unita' di misura
    t = re.sub(r"(\d)\s*lt\b\.?", r"\1 l", t)
    t = re.sub(r"(\d)\s*ml\b", r"\1 ml", t)
    t = re.sub(r"(\d)\s*mt\b\.?", r"\1 m", t)
    t = re.sub(r"(\d)\s*mm\b\.?", r"\1 mm", t)
    t = re.sub(r"(\d)\s*cm\b\.?", r"\1 cm", t)
    t = re.sub(r"(\d)\s*kg\b\.?", r"\1 kg", t)
    t = re.sub(r"(\d)\s*kw\b", r"\1 kW", t)
    t = re.sub(r"(\d)\s*w/m\b", r"\1 W/m", t)
    t = re.sub(r"(\d)\s*v\b", r"\1 V", t)
    t = re.sub(r"(\d)\s*m\b(?!/)", r"\1 m", t)
    t = re.sub(r"(\d) hp\b", r"\1 HP", t)
    t = re.sub(r"(\d)hp\b", r"\1 HP", t)
    t = re.sub(r"(\d)\s*bar\b", r"\1 bar", t)
    # virgola decimale persa: «(25 40mm)» -> «(25,40 mm)», «sp. 1 25 mm» -> «sp. 1,25 mm», «sp. 1 0-1 0» -> «sp. 1,0-1,0»
    t = re.sub(r"\((\d+) (\d{2}) mm\)", r"(\1,\2 mm)", t)
    t = re.sub(r"\bsp\.\s?(\d) (\d{1,2})(?= mm|-| l=|\s|$)", r"sp. \1,\2", t)
    t = re.sub(r"-(\d) (\d)\b", r"-\1,\2", t)
    t = re.sub(r"(?<=\dx)(\d+) (5) mm\b", r"\1,\2 mm", t)           # «Ø6x9 5 mm» -> «Ø6x9,5 mm»
    t = re.sub(r"Ø(\d+) ÷ Ø(\d+)", r"Ø\1÷\2", t)                    # tagliatubo «Ø3 ÷ Ø28»
    t = re.sub(r"\blunghezza (\d+) mt? x (\d+) (mm|cm)\b", r"lunghezza \1 m, larghezza \2 \3", t)
    t = re.sub(r"\blarghezza\s?(\d+) mm x lunghezza (\d+) m\b", r"larghezza \1 mm, lunghezza \2 m", t)
    t = re.sub(r"\bmanicotti Ø(\d+/\d+) - Ø(\d+/\d+) ?-?alternati\b", r"manicotti alternati Ø\1 e Ø\2", t)
    t = re.sub(r"\b(12|7) (5) (l|ml)\b", r"\1,\2 \3", t)             # «12 5 lt», «7 5 ml»
    # lunghezze
    t = re.sub(r"\bl\s?[=.]\s?(\d+(?:,\d+)?(?:-\d+)?)\s?(mm|cm|m)\b", r"lunghezza \1 \2", t)
    t = re.sub(r"\bl (\d+) mm\b", r"lunghezza \1 mm", t)
    t = re.sub(r"\s-\s(\d+(?:,\d+)?) m$", r", lunghezza \1 m", t)    # cavi «… - Class 1 - 3m»
    t = re.sub(r"\brotolo (\d+) m\b", r"rotolo da \1 m", t)
    t = re.sub(r"\bmini rotolo\b", "mini rotolo", t)
    # pollici: 1"1/4 · 1" 1/4 · 1"-1/4 -> 1.1/4" (non «3/4" - 7/8"»)
    t = re.sub(r'(?<![\d/.])(\d)"(?:\s|-)?(\d/\d)(?!\d)"?', r'\1.\2"', t)
    t = re.sub(r'(?<![\w./"Ø])(\d{1,2})/(\d{1,2})(?![\d"/]| ?[hH][pP]\b)',
               lambda m: m.group(0) + ('"' if int(m.group(2)) in (2, 4, 8, 16) and int(m.group(1)) < int(m.group(2)) else ""), t)
    t = re.sub(r"\s{2,}", " ", t).strip(" -")
    return t, conf


# ---------------------------------------------------------------------------------------------------------------------
# canaline Excellens / Optima e accessori: sigla del modello, gamma, versione, colore
SIGLE = (r"tb|tp|ta|tc|ts|tmq|tmr|tm|t|cas|cae|cai|ca|cps|cp|dt|mgfo|mgf|mg|mf|mru|mrd|mrs|mcs|mp|rc|rm|rle|rlo")
RX_MOD = re.compile(r"\b(%s)\s?(\d{2,3}(?:/\d{2,3})?)(?:\s?-\s?|\s)?(excp|exc|opt)?\b(?!\s?mm)" % SIGLE)
RX_LINE = re.compile(r"\b(top|new|eco|black|brown|grey|ri-) ?line\b")
RX_COL = re.compile(r"(?:-|\s)\s*(white|black|grey|ivory|brown)\b")


def _canaline(t):
    """-> (testo, tipo_base, colore) oppure None"""
    if not re.search(r"\b(?:excellens|optima)\b|-(?:exc|opt)\b|\b(?:%s)\s?\d{2,3}\s?-?\s?(?:exc|opt)\b|\btm\d{2,3}\b" % SIGLE, t):
        return None
    if "+" in t or t.startswith(("kit antistrappo", "fascetta", "ferma tubi", "fissaggio", "pinza", "kit fissaggio",
                                 "kit pompa", "rosone antistrappo", "rosone di finitura")):
        return None
    t = re.sub(r"\b(%s) \1(?=\d)" % SIGLE, r"\1", t)                         # «cae cae102» -> «cae102»
    t = re.sub(r"\s*-\s*fc\b|\s+fc\b|-fcp?\b", "", t)                        # «- Fc» = full cover (gia' scritto)
    gamma = None
    m = re.search(r"\b(?:linea )?(excellens|optima)\b", t)
    if m:
        gamma = m.group(1).capitalize()
        t = (t[:m.start()] + " " + t[m.end():]).strip()
    mm = RX_MOD.search(t)
    if not mm:
        return None
    sig, num, suf = mm.group(1), mm.group(2), mm.group(3)
    modello = "%s %s%s" % (sig.upper(), num, ("-" + suf.upper()) if suf else "")
    t = (t[:mm.start()] + " " + t[mm.end():])
    line = None
    ml = RX_LINE.search(t)
    if ml:
        line = ("Ri-Line" if ml.group(1) == "ri-" else ml.group(1).capitalize() + " Line")
        t = t[:ml.start()] + " " + t[ml.end():]
    clean = bool(re.search(r"\bclean\b", t))
    t = re.sub(r"\bclean\b", " ", t)
    colore = None
    mc = RX_COL.search(t)
    if mc:
        colore = COLORI_EN[mc.group(1)]
        t = t[:mc.start()] + " " + t[mc.end():]
    t = re.sub(r"\bt (full cover)\b", r"\1", t)                              # «Canalina Linea Optima T Full Cover T102»
    t = re.sub(r"\b(?:t|tp) (?=full cover)", "", t)
    t = re.sub(r"\s+-\s*$|\s+-\s+(?=,|$)", "", " ".join(t.split()))
    t = re.sub(r"^canalina linea\b", "canalina", t)
    t = re.sub(r"\bpvc\b", "in PVC", t)
    tb = " ".join(x for x in (gamma, modello, line, "Clean" if clean else None) if x)
    t = " ".join(t.split()).strip(" -,")
    return t, tb, colore


# ---------------------------------------------------------------------------------------------------------------------
PROPRI = {
    "excellens": "Excellens", "optima": "Optima", "karfe": "Karfe", "extreme": "Extreme", "suelo": "Suelo", "maxi": "Maxi",
    "mini": "Mini", "tekno": "Tekno", "hercules": "Hercules", "genius": "Genius", "zeus": "Zeus", "pitagora": "Pitagora",
    "giraffa": "Giraffa", "infinity": "Infinity", "blue": "Blue", "river": "River", "industry": "Industry", "easy": "Easy",
    "flow": "Flow", "one": "One", "aqua": "Aqua", "split": "Split", "sorriso": "Sorriso", "clima": "Clima", "smart": "Smart",
    "boxclima": "Boxclima", "compact": "Compact", "classic": "Classic", "elite": "Elite", "professional": "Professional",
    "plus": "Plus", "metal": "Metal", "elisyum": "Elisyum", "hydronic": "Hydronic", "evo": "Evo", "flat": "Flat",
    "rapid": "Rapid", "regio": "Regio", "siphon": "Siphon", "stop": "Stop", "scudo": "Scudo", "big": "Big",
    "ts-cover": "TS-Cover", "modular": "Modular", "silent": "Silent", "box": "Box", "floor": "Floor", "wall": "Wall",
    "large": "Large", "medium": "Medium", "small": "Small", "x-large": "X-Large", "xl-large": "XL-Large",
    "galileo": "Galileo", "giotto": "Giotto", "leonardo": "Leonardo", "michelangelo": "Michelangelo",
    "donatello": "Donatello", "raffaello": "Raffaello", "keplero": "Keplero", "spirit": "Spirit", "basic": "Basic",
    "start": "Start", "standard": "standard", "empire": "Empire", "freedom": "Freedom", "mercury": "Mercury",
    "leonida": "Leonida", "chiller": "Chiller", "mini-chiller": "Mini-Chiller", "devio": "Devio", "refline": "Refline",
    "schuko": "Schuko", "ideat": "Ideat", "universal": "Universal", "high": "High", "tech": "Tech", "premium": "Premium",
    "pronto": "Pronto", "slim": "Slim", "turbo": "Turbo", "map": "Map", "neutro": "Neutro", "sirio": "Sirio",
    "regolo": "Regolo", "light": "Light", "ice": "Ice", "smart-ice": "Smart-Ice", "articulated": "Articulated",
    "long": "Long", "short": "Short", "wellness": "Wellness", "hepa": "HEPA", "air": "Air", "clean": "Clean",
    "ultra": "Ultra", "hydro": "Hydro", "machine": "Machine", "battery": "Battery", "lampo": "Lampo", "rw": "RW",
    "aery": "Aery", "airy": "Airy", "caery": "Caery", "cairy": "Cairy", "gry": "Gry", "mcry": "Mcry", "tdry": "Tdry",
    "tsry": "Tsry", "bcb": "BCB", "bcbc": "BCBC", "ag": "AG", "gfptr": "GFPTR", "gfper": "GFPER", "gfpir": "GFPIR",
    "gfdtr": "GFDTR", "fmgz": "FMGZ", "tgz": "TGZ", "sbp": "SBP", "spk": "SPK", "spk-m": "SPK-M", "sbr": "SBR",
    "pvc": "PVC", "abs": "ABS", "uv": "UV", "led": "LED", "sae": "SAE", "acme": "ACME", "din": "DIN", "poe": "POE",
    "hs": "HS", "ka": "KA", "ra": "RA", "rfe": "RFE", "kmf": "KMF", "krq": "KRQ", "krt": "KRT", "req": "REQ", "ret": "RET",
    "rcg": "RCG", "tfpt": "TFPT", "mgf": "MGF", "tse": "TSE", "tsm": "TSM", "tsmc": "TSMC", "tssc": "TSSC", "mgl": "MGL",
    "mg": "MG", "sg": "SG", "sgl": "SGL", "skp": "SKP", "sd": "SD", "sm": "SM", "sr": "SR", "tsct": "TSCT", "tsp": "TSP",
    "tms": "TMS", "tmsp": "TMSP", "tmb": "TMB", "tmpc": "TMPC", "tstt": "TSTT", "tstl": "TSTL", "mr": "MR", "tp": "TP",
    "spt2": "SPT2", "spt3": "SPT3", "xs": "XS", "xl": "XL", "xxl": "XXL", "tcr": "TCR", "ca": "CA", "mp": "MP",
    "bbr": "BBR", "bev": "BEV", "bevbo": "BEVBO", "bev-mb": "BEV-MB", "rhts": "RHTS", "rhtsb": "RHTSB", "hp": "HP",
    "nc-na": "NC-NA", "a/c": "A/C", "ef": "EF", "efv": "EFV", "sc": "SC", "sca": "SCA", "sf": "SF", "pa-plus": "PA-Plus",
    "tsce-h": "TSCE-H", "dx": "destro", "sx": "sinistro", "telo": "telo", "max": "Max", "aa": "AA", "aar": "AAR",
    "mgfo": "MGFO", "mrd": "MRD", "mrs": "MRS", "height": "Height", "hard": "hard", "soft": "soft",
}
GAS_NOMI = {"r134a": "R134a", "r410a": "R410A", "r407c": "R407C", "tr422abcd": "TR422ABCD", "r134": "R134"}


def maiuscole(t):
    out = []
    for w in t.split(" "):
        core = w.strip(",.;:()")
        low = core.lower()
        if low in PROPRI:
            nw = w.replace(core, PROPRI[low])
        elif re.fullmatch(r"t?r\d{2,4}[a-z]{0,4}", low):
            nw = w.replace(core, GAS_NOMI.get(low, low.upper()))
        elif re.fullmatch(r"[\d.,]+(?:x[\d.,]+)+(?:mm|cm)?|[lhpd][\d.,]+(?:x[lhp]?[\d.,]+)*(?:mm)?", low):
            nw = w.replace(core, re.sub(r"[lhp](?=\d)", lambda m: m.group(0).upper(), core))
        elif re.search(r"\d", core) and re.search(r"[a-z]", low) and not re.search(
                r'(?:mm|cm|ml|kg|°|"|l/min|l/h|bar|kw|w/m)$|^ø|^\d+[,.]?\d*[a-z]$|^\d+(?:[,.]\d+)?(?:l|m|v)$', low):
            nw = w.replace(core, core.upper())
        else:
            nw = w
        out.append(nw)
    s = " ".join(out)
    s = re.sub(r"\bA T\b", "a T", s)
    s = re.sub(r"\bTS-Cover\b", "TS-Cover", s)
    return s[:1].upper() + s[1:]


# ---------------------------------------------------------------------------------------------------------------------
P = r'\d(?:\.\d)?/\d{1,2}"|\d"'                                         # un pollice: 1/4"  1.1/8"  1"
MF = {"m": "maschio", "f": "femmina"}


def _poll(p):
    p = p.rstrip('"')
    intero, fraz = (p.split(".", 1) if "." in p else ("", p))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _riscrivi(t):
    """riscritture dei gruppi regolari (testo minuscolo, dopo normalizza)"""
    # coppie di lettere (prima delle lettere singole davanti al pollice)
    t = re.sub(r"\bm-m-m\b", "maschio/maschio/maschio", t)
    t = re.sub(r"\b([mf])/([mf])\b", lambda m: "%s/%s" % (MF[m.group(1)], MF[m.group(2)]), t)
    # lati maschio/femmina con il pollice: «m 1/2" - f 3/8"», «1/2"m-3/4"f», «f 1/4" - f 5/16"»
    t = re.sub(r'\b([mf]) (%s) ?- ?([mf]) (%s)' % (P, P), lambda m: 'Ø%s%sx%s%s' % (m.group(2), m.group(1).upper(),
                                                                                       m.group(4), m.group(3).upper()), t)
    t = re.sub(r'(?<![\w.])(%s)([mf])-(%s)([mf])\b' % (P, P), lambda m: 'Ø%s%sx%s%s' % (m.group(1), m.group(2).upper(),
                                                                                         m.group(3), m.group(4).upper()), t)
    t = re.sub(r'\b([mf]) (%s) ?x ?(%s) sae-?([mf])' % (P, P), lambda m: 'Ø%s%sx%s%s SAE' % (
        m.group(2), m.group(1).upper(), m.group(3), m.group(4).upper()), t)
    t = re.sub(r'(?<![\w.])(%s) sae-m x (%s) sae-m' % (P, P), r'Ø\1Mx\2M SAE', t)
    t = re.sub(r'\battacco f(%s)-f(%s)' % (P, P), r'attacco Ø\1Fx\2F', t)
    t = re.sub(r'\battacco f(%s)' % P, r'attacco Ø\1F', t)
    t = re.sub(r'\b(m|f) (%s)' % P, lambda m: 'Ø%s%s' % (m.group(2), m.group(1).upper()), t)
    t = re.sub(r'\bf(%s)' % P, r'Ø\1F', t)                                       # «W20x14 - F3/8"»
    # pollici rimasti senza Ø (solo quelli staccati)
    # gruppi di pollici «1/4 - 1/2», «1" e 1"1/8», «1"1/4 + 1"3/8», «1/4" - 5/16" - 3/8"» -> «Ø1/4"-1/2"» (un solo gruppo per v2)
    t = re.sub(r'(?<![\w.Ø/"x])((?:%s)(?:\s?(?:-|e|\+)\s?(?:%s))*)' % (P, P),
               lambda m: "Ø" + re.sub(r"\s?(?:-|e|\+)\s?", "-", m.group(1)), t)
    t = re.sub(r'(Ø(?:%s)(?:-(?:%s))*) - (%s)' % (P, P, P), r'\1-\2', t)         # «Ø1" - 1.1/8"» rimasti
    t = re.sub(r'Ø(%s) \+ Ø(%s)' % (P, P), r'Ø\1-\2', t)                          # collari «Ø1"1/4 + 1"3/8»
    # tubi in rame «Ø1" (25,40 mm)»: il mm entra nel valore del Ø
    # gas refrigeranti «per gas r410a - r32» -> «per gas R410A, R32»
    t = re.sub(r"\bper gas ((?:t?r\d{2,4}[a-z]{0,4})(?: \(r\d+\))?(?: - (?:t?r\d{2,4}[a-z]{0,4})(?: \(r\d+\))?)+)",
               lambda m: "per gas " + m.group(1).replace(" - ", ", "), t)
    t = re.sub(r"\bper ((?:t?r\d+[a-z]*)(?: \(r\d+\))?(?: - (?:t?r\d+[a-z]*)(?: \(r\d+\))?)+)",
               lambda m: "per gas " + m.group(1).replace(" - ", ", "), t)
    t = re.sub(r"\bper (r32|r410a)\b", r"per gas \1", t)
    t = re.sub(r"\bper gas (r410a)-(r32)\b", r"per gas \1, \2", t)
    t = re.sub(r"\bper gas (r32)-(r410a)-(r134a)\b", r"per gas \1, \2, \3", t)
    # dimensioni con «x» senza spazi uniformi
    t = re.sub(r"(\d) x (\d)", r"\1x\2", t)
    t = re.sub(r"\bh\s?\.?\s?(\d)", r"H.\1", t)
    t = re.sub(r"\bl\.(\d)", r"L.\1", t)
    return t


def _prima(t):
    """riscritture prima dei pollici (testo minuscolo)"""
    # basi Extreme «"extreme 100 - 8" 250 - Base A Pavimento»: il tipo davanti, la gamma con la misura (A [mm] del sito) in fondo
    t = re.sub(r"^extreme (\d+) ?- ?(\w+) (\d+) - base a pavimento$", r"base a pavimento, extreme \1-\2 \3", t)
    t = re.sub(r"^(rialzo per base a pavimento (?:\d+ - )?\d+) extreme height (\d+)$", r"\1, extreme height \2", t)
    t = re.sub(r"\bcolore (bianco|nero|giallo|grigio|avorio|black|ivory|white|grey)\b", r"\1", t)
    t = re.sub(r"\bcu (?=\d)", "", t)                                                # «Cu 3/4» (il tubo e' gia' «rame»)
    t = re.sub(r"\bsp\.\s?(\d+(?:,\d+)?(?:-\d+(?:,\d+)?)?)(?: mm)?", r"spessore \1 mm", t)
    t = re.sub(r"\s-\s(\d+(?:,\d+)?) (l|ml)$", r", \1 \2", t)                         # «Bombola azoto 200 bar - 5 lt»
    t = re.sub(r"\bfiletto a dx\b", "filetto destro", t)
    t = re.sub(r"\bfiletto a sx\b", "filetto sinistro", t)
    t = re.sub(r"\bkit ([a-z]) ?:", lambda m: "kit " + m.group(1).upper() + ":", t)
    t = re.sub(r"\b(\d[yuc](?:/\d?[yucr])*(?:\+\d[yuc](?:/[yucr])*)*) x (\d+ kW)\b", r"\1 per \2", t)
    t = re.sub(r"\b(2y \+ 1y/r) x (\d+ kW)\b", r"\1 per \2", t)
    t = re.sub(r"(da ispezione) - ([ab])$", lambda m: m.group(1) + ", modello " + m.group(2).upper(), t)
    t = re.sub(r"\s-\s([st]\d{1,3})$", r", modello \1", t)                           # antivibranti per staffe «- S100»
    t = re.sub(r"\s-\s(\d) piedini\b", r", \1 piedini", t)
    t = re.sub(r"\bmetri\b", "m", t)
    t = re.sub(r"\bkit di curvatura - (\d)pz\. \(", r"kit di curvatura \1 pezzi (", t)
    t = re.sub(r"\b(\d)y\b", r"\1Y", t)
    t = re.sub(r"\b1y/r\b", "1Y/R", t)
    t = re.sub(r"\s-\s(\d+) m bianco$", r", lunghezza \1 m bianco", t)                # TFPT «- 10 metri - White»
    t = re.sub(r"\s-\s(telo [a-g])$", r", \1", t)
    t = re.sub(r"\bmodular ([abc])\b", lambda m: "modular " + m.group(1).upper(), t)
    t = re.sub(r"\b(tse|tmb|tssc|tsp|tms|tmsp|mr) ?- ?(\d+)\b", r"\1-\2", t)          # mensole «Tse - 250» -> «TSE-250»
    t = re.sub(r"\s-\s(?=manicotti\b|rotolo da\b|lunghezza\b)", ", ", t)
    t = re.sub(r"\s-(alternati)\b", r" \1", t)
    t = re.sub(r"\s-\s(\d+(?:,\d+)?) kg$", r", portata \1 kg", t)                     # staffe e mensole: carico, non peso
    t = re.sub(r"\bpompe (?=easy flow)", "per pompe ", t)
    t = re.sub(r"\b(\d) x (\d) (?=per pompe|pompe)", r"Ø\1x\2 ", t)                  # «4 X 6 Pompe» (le sorelle: Ø4x6)
    t = re.sub(r"\bsp\.?\s?(\d+(?:,\d+)?)-\1 mm\b", r"spessore \1 mm", t)
    t = re.sub(r"\bspessore (\d+(?:,\d+)?)-\1 mm\b", r"spessore \1 mm", t)           # tubi accoppiati «1,0-1,0» = 1,0
    return t


# gamme e modelli spostati in fondo al nomeV1 (-> tipo_base): (regex sul testo minuscolo, gruppo del modello)
MODELLI = [
    r"\b((?:modello )?ts\d+ (?:bev-mb|bevbo|bev|bbr))\b", r"\b(rhtsb?)\b", r"\b(tsce-(?:\d+|h))\b",
    r"\b(ts(?:rt|at|tu|ti|tp|t)1)\b", r"\b(dt2|wt 1)\b", r"\b(pa-plus)\b", r"\b(ts (?:120|200|380|460))$",
    r"\b(easy flow \d+ l)\b", r"\s(?:- )?(efv?-?\d+(?:-av?)?)\b", r"\b(aqua split \d+ l)\.?", r"\b(sorriso(?: clima)?(?: led)?-sca? \d+ l)\b",
    r"\b(easy one,? -? ?\d+ l)\b", r"\b(smart flow(?: -|-)? ?sf \d+(?: l| a)?)\b", r"\b(rw mini)\b",
    r"\b(siphon stop \d+)$", r"\b(giraffa \d+)$", r"\b(tekno \d+)\b", r"\b(premium \d+)$", r"\b(scudo big)$",
    r"\b(smart plus bianco(?: aar?)?)$", r"\b(smart sirio)$", r"\b(smart-ice(?: plus)?)\b", r"\b(regolo light)$", r"\b(ice)$",
    r"\b(neutro box mini 20\")$", r"\b(devio)\b", r"\b(karfe)\b", r"\b((?:modello )?metal box)\b", r"\b(rapid plus)\b",
    r", (telo [a-g])$", r", (extreme (?:height \d+|\d+-\w+ \d+))$",
    r", (modello [ab])$", r", (modello [st]\d{1,3})$", r"\b(universal high tech plus)$", r"\b(ideat)\b",
    r"(?<=predisposizione )((?:con sifone )?(?:compact|professional|flat|evo|boxclima) split(?: classic| elite| plus| maxi)?)",
    r"(?<=predisposizione )(elisyum hydronic (?:classic|elite))\b",
]
_MODELLI = [re.compile(r) for r in MODELLI]


def _modelli(t):
    """-> (testo senza i modelli, [modelli])"""
    trovati = []
    for rx in _MODELLI:
        m = rx.search(t)
        if m:
            g = m.group(1)
            if g.startswith("con sifone "):
                g = g[len("con sifone "):]
                t = t[:m.start(1)] + "con sifone " + t[m.end(1):]
            else:
                t = t[:m.start(1)] + t[m.end(1):]
            trovati.append(g.replace(" - ", " ").replace("-sc", "-SC"))
    if trovati:
        t = re.sub(r"\s+-\s*(?=,|$)|\s+-\s+-\s+", " ", t)
    t = re.sub(r"\bmodello\s*(?=,|$)", "", t)
    t = re.sub(r",\s*(?=,|$)", "", " ".join(t.split())).strip(" ,-")
    return t, trovati


def _ordina_conf(nome, conf):
    if conf:
        n, u = conf
        nome = nome.rstrip(" ,") + ", confezione da %d %s" % (n, "pezzi" if u == "pz" and n != 1 else
                                                              ("pezzo" if u == "pz" else ("coppie" if n != 1 else "coppia")))
    return nome


# ---------------------------------------------------------------------------------------------------------------------
# tipi in cui il pollice e' il Ø del TUBO (non un attacco filettato)
TUBO = re.compile(r"(?i)^(?:curva|manicotto|tee|riduzione|giunto flessibile|giunto diritto a saldare|isolante|tubo rame|"
                  r"valvola a sfera|tappo per chiusura|collare isolato|proiettile|molla|anima|kit anime|raddrizza|calibratore|"
                  r"kit di curvatura|piegatubi|raccordo con valvolina a saldare|giunzione diritta autoflangiante|"
                  r"raccordo autoflangiante)")
COLORI = [(r"\bbianc[oa]\b", "bianco"), (r"\bner[oa]\b", "nero"), (r"\bgrigi[oa]\b", "grigio"), (r"\bblu\b", "blu"),
          (r"\bross[oa]\b", "rosso"), (r"\bgiall[oa]\b", "giallo"), (r"\bazzurr[oa]\b", "azzurro"), (r"\bavorio\b", "avorio"),
          (r"\bmarrone\b", "marrone"), (r"\btrasparente\b", "trasparente")]
MATERIALI = [(r"\bin acciaio zincato preverniciato\b", "acciaio zincato preverniciato"), (r"\bin acciaio inox\b", "acciaio inox"),
             (r"\bin acciaio\b", "acciaio"), (r"\bin ottone\b", "ottone"), (r"\bin rame\b", "rame"), (r"\bin alluminio\b", "alluminio"),
             (r"\bin PVC\b", "PVC"), (r"\bin polipropilene\b", "polipropilene"), (r"\bin gomma naturale vulcanizzata\b", "gomma naturale vulcanizzata"),
             (r"\bin gomma vulcanizzata SBR\b", "gomma vulcanizzata SBR"), (r"\bin gomma vulcanizzata e sughero\b", "gomma vulcanizzata e sughero"),
             (r"\bin gomma\b", "gomma"), (r"\bin silicone\b", "silicone"), (r"\bin plastica ABS\b", "plastica ABS"),
             (r"\bin plastica PVC\b", "plastica PVC"), (r"\bin plastica\b", "plastica"), (r"\bin metallo\b", "metallo"),
             (r"\bin nylon\b", "nylon"), (r"\bin spugna\b", "spugna"), (r"\bin teflon\b", "teflon"), (r"\bneoprene\b", "neoprene"),
             (r"\bin poliolefine\b", "poliolefine"), (r"\bin acciaio inox accoppiato\b", "acciaio inox")]
GAS = r"(?:T?R\d{2,4}[A-Za-z]{0,4}(?: \(R\d+\))?)"


def _attributi(nome, cod, serie):
    at = {}
    tubo = bool(TUBO.search(nome))
    # --- pollici --------------------------------------------------------------------------------------------------------
    gruppi = re.findall(r'Ø((?:%s)[MF]?(?:\s?(?:x|-|\+|e)\s?(?:%s)[MF]?)*)' % (P, P), nome)
    if gruppi:
        pp = [x for g in gruppi for x in re.findall(r'(%s)([MF]?)' % P, g)]
        if len(gruppi) == 1:
            testo = re.sub(r"[MF](?=x|$|\s)", "", gruppi[0]).replace("x", " x ")
        else:
            testo = " - ".join(dict.fromkeys(re.sub(r"[MF](?=x|$|\s)", "", g).replace("x", " x ") for g in gruppi))
        m = re.search(r'Ø%s \((\d+,\d+) mm\)' % re.escape(pp[0][0]), nome)
        if tubo and m:
            at["diametro"] = F('%s (%s mm)' % (testo, m.group(1)), "descrizione", numero(m.group(1)), "mm")
        elif tubo:
            at["diametro"] = F(testo, "descrizione", round(_poll(pp[0][0]) * 25.4, 2), "mm")
        else:
            at["attacco"] = F(testo, "descrizione", _poll(pp[0][0]), '"')
        lettere = [l for _, l in pp]
        if all(lettere) and len(gruppi) == 1:
            at["maschio_femmina"] = F("/".join(MF[l.lower()] for l in lettere), "descrizione")
    m = re.search(r"\b((?:maschio|femmina)(?:/(?:maschio|femmina))+)\b", nome)
    if m and "maschio_femmina" not in at:
        at["maschio_femmina"] = F(m.group(1), "descrizione")
    fil = [f for f in ("SAE", "ACME") if re.search(r"\b%s\b" % f, nome)]
    if fil:
        at["filettatura"] = F(", ".join(fil), "descrizione")
    # --- Ø in mm ----------------------------------------------------------------------------------------------------------
    dm = [x for x in re.finditer(r"Ø(\d+(?:,\d+)?)((?:\s?[x/-]\s?\d+(?:,\d+)?)*)(?:\s?mm)?(?![\d\"/.]|,\d)", nome)]
    m = re.search(r"Ø interno (\d+) mm", nome)
    if m and "diametro" not in at:
        at["diametro"] = F(m.group(1) + " mm (interno)", "descrizione", float(m.group(1)), "mm")
    if dm and "diametro" not in at:
        if len(dm) == 1:
            m = dm[0]
            parti = [m.group(1)] + re.findall(r"\d+(?:,\d+)?", m.group(2))
            sep = " x " if "x" in m.group(2) else ("/" if "/" in m.group(2) else "-")
            v = sep.join(parti) + " mm"
            prima = nome[:m.start()]
            if re.search(r"interno\s*$|diametro interno\s*$", prima) or re.match(r"\s*mm interno", nome[m.end():]):
                v += " (interno)"
            at["diametro"] = F(v, "descrizione", numero(m.group(1)), "mm")
        else:
            parti = []
            for m in dm:
                prima = nome[max(0, m.start() - 22):m.start()]
                parte = ("macchina" if "macchina" in prima else "manicotti" if "manicott" in prima else
                         "tubo" if "tubo" in prima else "ghiera" if "ghiera" in prima else None)
                v = m.group(0).replace("Ø", "").replace(" mm", "").strip() + " mm"
                parti.append(v + (" (%s)" % parte if parte else ""))
            at["diametro"] = F(", ".join(dict.fromkeys(parti)), "descrizione", numero(dm[0].group(1)), "mm")
    # --- dimensioni, lunghezza, altezza, spessore ----------------------------------------------------------------------
    m = re.search(r"\b(\d+(?:,\d+)?(?:x\d+(?:,\d+)?)+)\s?(mm|cm)\b", nome)
    if m:
        at["dimensioni"] = F(m.group(1).replace("x", " x ") + " " + m.group(2), "descrizione")
    m = re.search(r"\blunghezza (\d+(?:,\d+)?)(?:-(\d+))? (mm|cm|m)\b", nome)
    if m:
        k = {"mm": 1, "cm": 10, "m": 1000}[m.group(3)]
        if m.group(2):
            at["lunghezza"] = F("%s÷%s %s" % (m.group(1), m.group(2), m.group(3)), "descrizione", numero(m.group(2)) * k, "mm")
        else:
            at["lunghezza"] = F("%s %s" % (m.group(1), m.group(3)), "descrizione", numero(m.group(1)) * k, "mm")
    m = re.search(r"\blarghezza (\d+(?:,\d+)?) (mm|cm)\b", nome)
    if m:
        at["dimensioni"] = F("larghezza %s %s" % (m.group(1), m.group(2)), "descrizione")
    m = re.search(r"\bspessore (\d+(?:,\d+)?(?:-\d+(?:,\d+)?)?) mm\b", nome)
    if m:
        at["spessore"] = F(m.group(1).replace("-", " / ") + " mm", "descrizione", numero(m.group(1).split("-")[0]), "mm")
    # --- elettrico, pressione, portata, volume -------------------------------------------------------------------------
    m = re.search(r"\b(\d+(?:-\d+)?) V( DC| AC)?\b", nome)
    if m:
        at["tensione"] = F(m.group(1) + " V" + (m.group(2) or ""), "descrizione", float(m.group(1).split("-")[0]), "V")
    m = re.search(r"\b(\d+(?:,\d+)?) (kW|W)\b(?!/)", nome)
    if m:
        at["potenza"] = F(m.group(1) + " " + m.group(2), "descrizione", numero(m.group(1)), m.group(2))
    m = re.search(r"\b(\d+(?:,\d+)?) W/m\b", nome)
    if m:
        at["potenza"] = F(m.group(1) + " W/m", "descrizione", numero(m.group(1)), "W/m")
    m = re.search(r"\b(\d+(?:,\d+)?) bar\b", nome)
    if m:
        at["pressione"] = F(m.group(1) + " bar", "descrizione", numero(m.group(1)), "bar")
    m = re.search(r"\bclasse I\b", nome)
    if m:
        at["classe_isolamento"] = F("classe I", "descrizione")
    g1 = GAS
    m = re.search(r"\bper gas (%s(?:, %s)*)" % (g1, g1), nome)
    if m:
        at["fluidi"] = F("gas " + m.group(1), "descrizione")
    m = re.search(r"\b(\d) vie\b|\b(1) via\b", nome)
    if m:
        n = m.group(1) or m.group(2)
        at["vie"] = F(n, "descrizione", float(n))
    m = re.search(r"\b(?:bombola|tanica|flacone|spray|bomboletta|spruzzino|ampollina|siringa|confezione da \d+ siringhe)\b[^,]*?"
                  r"\b(?:da )?(\d+(?:,\d+)?) (l|ml)\b", nome)
    if m and re.match(r"^(?:bombola|tanica|flacone)", nome, re.I):
        at["volume_acqua"] = F(m.group(1) + " " + m.group(2), "descrizione", numero(m.group(1)), m.group(2))
    # --- materiale (prima di «per …»), colore, finitura ------------------------------------------------------------------
    prima = re.split(r"\sper\s", nome)[0]
    for rx, mat in MATERIALI:
        if re.search(rx, prima, re.I):
            at["materiale"] = F(mat, "descrizione")
            break
    colori = [c for rx, c in COLORI if re.search(rx, nome, re.I)]
    if colori:
        at["colore"] = F(", ".join(dict.fromkeys(colori)), "descrizione")
    m = re.search(r"\brovere (?:chiaro|scuro|bianco)\b", nome, re.I)
    if m:
        at["finitura"] = F(m.group(0).lower(), "descrizione")
    # --- confezione -------------------------------------------------------------------------------------------------------
    m = re.search(r"\bconfezione da (\d+) (pezzi|pezzo|coppie|coppia)\b", nome)
    if m:
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(1)), "pz" if m.group(2).startswith("pezz") else "coppie")
    m = re.search(r"\brotolo da (\d+) m\b", nome)
    if m and "confezione" not in at:
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(1)), "m")
    # --- tipo di raccordo, compatibilita' ---------------------------------------------------------------------------------
    if re.search(r"\ba saldare\b", nome):
        at["tipo_raccordo"] = F("a saldare", "descrizione")
    elif re.search(r"\bdoppia cartella\b", nome):
        at["tipo_raccordo"] = F("a doppia cartella", "descrizione")
    elif re.search(r"\bautoflangiante\b", nome):
        at["tipo_raccordo"] = F("autoflangiante", "descrizione")
    return at


GAMME = (r"(?:Extreme(?: Height)? [\d -]+[A]?|Suelo M(?:ini|axi) ?\d*|Pitagora \d+|Tekno \d+|Genius \d+R?|Genius Modular \d|"
         r"Hercules Modular \d|Hercules|Zeus|Infinity|Blue River|Industry|Easy Flow [\w ,]+|Easy One - \d+ l|Aqua Split [\w ]+|"
         r"Sorriso[\w -]+|Smart Flow-?S?F?[\w ]*|Siphon Stop \d+|Regio|Scudo Big|Giraffa \d+|Devio|Refline|Rapid Plus|Metal Box|"
         r"Boxclima Split Plus|Compact Split \w+|Professional Split \w+|Evo Split(?: Maxi)?|Flat Split \w+|Elisyum Hydronic \w+)")


def _analizza(cod, descr, riga):
    serie = ((riga or {}).get("serie") or "").lower()
    linea = ((riga or {}).get("linea") or "").lower()
    if cod in FIX:
        t, conf = normalizza(FIX[cod])
        nome = FIX[cod]
        tb = colore = None
        conf = None
    else:
        t, conf = normalizza(descr)
        tb = colore = None
        # kit e accessori con la sigla davanti «Kmf - Kit Manicotto …»: la sigla va in fondo
        sig = None
        m = re.match(r"^(kmf|krq|krt|mgf|rcg|req|ret|tfpt) - (.*)$", t)
        if m:
            sig, t = m.group(1).upper(), m.group(2)
            t = re.sub(r"\bdiametro (\d+) mm interno\b|\bdiametro interno (\d+) mm\b",
                       lambda x: "Ø interno %s mm" % (x.group(1) or x.group(2)), t)
            t = re.sub(r"\bdiametro (\d+) mm\b", r"Ø\1 mm", t)
            t = re.sub(r"\s-\s(?=Ø)", " ", t)
            t = re.sub(r"(\d) mm-? (white|grey|black)\b", r"\1 mm \2", t)
        c = None if sig and "+" in t else _canaline(t)
        if c:
            t, tb, colore = c
        else:
            # colori inglesi da soli (non «… Line») -> italiano
            t = re.sub(r"(?:\s-)?\s\b(white|black|grey|ivory|brown)\b(?! line)", lambda m: " " + COLORI_EN[m.group(1)], t)
        t = _prima(t)
        t = _riscrivi(t)
        modelli = []
        if not tb:
            ml = RX_LINE.search(t)
            if ml:
                t = (t[:ml.start()] + " " + t[ml.end():])
                t = " ".join(t.split())
            t, modelli = _modelli(t)
            if ml:
                modelli.append("Ri-Line" if ml.group(1) == "ri-" else ml.group(1).capitalize() + " Line")
        if sig:
            modelli.append(sig)
        nome = maiuscole(t)
        if modelli:
            tb = " ".join(maiuscole(x) if not x.endswith("Line") else x for x in modelli)
            tb = re.sub(r"^Modello\b", "modello", tb)
            tb = re.sub(r"\b(SF \d+) a$", r"\1 A", tb)
        if tb:
            nome = nome.rstrip(" ,-") + ", " + tb
        if colore:
            nome += ", " + colore
        nome = _ordina_conf(nome, conf)
    nome = re.sub(r"\s+,", ",", " ".join(nome.split()))
    at = _attributi(nome, cod, serie)
    if tb:
        at["tipo_base"] = F(tb, "descrizione")
    for k in ("tipo_base", "compatibilita", "confezione"):          # ogni testo che v2 deve togliere deve essere nel nome
        if k in at and at[k]["valore"].lower() not in nome.lower():
            raise ValueError("%s: %s «%s» non e' nel nome «%s»" % (cod, k, at[k]["valore"], nome))
    nome, at = fonti.integra(cod, nome, at, AMB_LOC)
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMB_LOC = []
AMBIGUE = {}


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza(cod, descr, riga)
    regole = [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
