# -*- coding: utf-8 -*-
"""Catalogo "Teco" (Teco SRL: raccordi a innesto Fastec®, kit di intercettazione e collettori sanitari da incasso K4 / K-Bloc,
rubinetti a sfera da incasso 164 e Ultra, valvole T4, motore E100; per il gas: sistema sottotraccia K2, valvole G2 Punto
Arancio / G4 / G5 / G6, valvole per apparecchi, prese R2/R4, dispositivi Firebag e GST; placche e ricambi). 276 articoli.
I valori vengono dal TESTO della descrizione (origine `descrizione`), dalla colonna Linea del CSV («Indice Gas» -> fluidi «gas»
per valvole, raccordi e collettori; `VUOLE_RIGA`) e dalle pagine del produttore in `teco_fonti.py` (origine `sito`).

Come si legge la descrizione: «<gamma/modello> <tipo di prodotto> <specifiche>», in Title Case.
  Fastec®, K4.0, K4.1, K4e, K4cc Mono/Duo, K4 B03, K-bloc Ck2/Ck3, Ckcc, 164 (Multipinza), Ultra, T4 (Multipinza), T4e, E100,
  K2 / K2.0…K2.4 (Sk), K2 B01, K164, K7, G2 Punto Arancio, G2, G4, G5, G6, R2, R4, Rtd, Firebag, Gst, Rk
                                     -> tipo_base (gamma + modello), in fondo al nomeV1 e tolto dal nomeV2
  F13, F14 (F13m, F13f/f, 3xf13)     misura della connessione Fastec -> attacco «F13» (m/f -> maschio_femmina); il sito non dice
                                     a che DN o filetto corrisponde: resta come sigla
  Ø1/2"f  Ø1"fx1"f  Ø1/2"f/f  Ø2"mf  attacco in pollici; m/f -> maschio_femmina
  Ø3/4"ek, Maschio Ek               «ek» = Eurokonus (eurocono: tra le connessioni della pagina K4.0 c'e' «Eurokonus») -> nel
                                     nome 3/4"E, tipo_raccordo «eurocono»
  Ø16x2  Ø26x3  Ø16mx1,8            tubo multistrato / PEX diametro x spessore: diametro = il primo numero (mm); la «m» di
                                     «Ø16mx1,8» (mm? maschio?) resta com'e' scritta
  Per Rame Ø14, Per Tubi Ø22        diametro del tubo (mm) e compatibilita' «rame»
  Rp1"-r1", Tc (= tenuta conica, «TENUTA CONICA TECO TC» sul sito), Dn15, 230v, 868mhz, 2vie, L.25mm, L110mm
  Bianco/Bianca, Nero, Silver, Soft Touch, Cromo Lucido, Cromo Satinato, Cromato -> colore / finitura
  Con Leva, Con Farfalla            comando
  Pressare -> a pressare, A Saldare -> a saldare, A Stringere -> a stringere (tipo_raccordo)
  Tiemme 1650, Safety Aquatechnik, Ivar Multi Press, Va Pexal Brass (Valsir, dalla pagina Fastec multistrato), Pex
                                     -> compatibilita' (tubo per cui e' il raccordo a pressare)
Casi lasciati nel nome (ambigui): misure senza unita' delle placche e dei box (135x90, 230x140, 750x50, 310x210x85), «Micro
  20"» del motore E100 (20 secondi? il sito dice «24s / 90°»: non usato), «Spst», «Contatore 2,5» (Q3?), «Gas 2,5» / «Gas 16»
  dei GST (portata: dalla pagina, origine sito), «6px3m» del cavo (-> «6P x 3 m», lunghezza cavo 3 m), «Duplex», «E-ready»,
  «Mono/Duo», «Sk», i DN dei ricambi (Kit Teco-control Leva … Dn15: e' la valvola a cui va, non un DN del ricambio).
Correzioni: «Sefra» -> sfera, «Istallazione» -> installazione, «Ø3/4"m3/4"f» -> Ø3/4"mx3/4"f, «Valvola Sfera» -> valvola a
  sfera, «Valvola Squadra» -> valvola a squadra, «Gst2.5» -> GST 2,5.
"""
import re

from ..comuni import F, it, numero
from . import teco_fonti

VUOLE_RIGA = True

POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'
PREF = re.compile(
    r"^(fastec|k4\.\d|k4e|k4cc (?:mono|duo)|k4cc|k4 [bde]03|k-bloc(?: ck\d)?|ckcc|164 multipinza|164 - ultra|164|ultra|t4e|"
    r"t4 multipinza|t4|e100|k2\.\d(?: sk)?|k2 [bd]01|k2|k164|k7|g2 punto arancio|g[2456]|r[24]|rtd|firebag|gst|rk)\b")
GRAFIA_PREF = {"fastec": "Fastec", "k4e": "K4E", "ckcc": "CKCC", "164 - ultra": "164 Ultra", "ultra": "Ultra", "t4e": "T4E",
               "g2 punto arancio": "G2 Punto Arancio", "rtd": "RTD", "firebag": "Firebag", "gst": "GST", "rk": "RK"}
GRAFIE = {"pex": "PEX", "fastec": "Fastec", "multipinza": "Multipinza", "ultra": "Ultra", "firebag": "Firebag", "gst": "GST",
          "tecofix": "Tecofix", "k-bloc": "K-Bloc", "teco": "Teco", "teco-control": "Teco-control", "key-click": "Key-Click",
          "lorawan": "LoRaWAN", "m-bus": "M-Bus", "evo": "Evo", "microfit": "Microfit", "spst": "SPST", "tiemme": "Tiemme",
          "twin": "Twin", "extender": "Extender",
          "e-ready": "E-ready", "unipress": "Unipress", "sj": "SJ", "mono": "Mono", "duo": "Duo", "sk": "SK", "rk": "RK",
          "tc": "TC", "o-ring": "O-ring", "dn": "DN", "duplex": "Duplex", "green": "Green", "control": "Control",
          "punto": "Punto", "arancio": "Arancio", "c01": "C01", "u4": "U4", "mhz": "MHz", "v": "V", "mm": "mm", "m": "m",
          "lucido": "lucido", "silver": "silver"}
CORREZIONI = [
    (r"®", ""), (r"\bsefra\b", "sfera"), (r"\bistallazione\b", "installazione"),
    (r'Ø(%s)m(\d)' % POLL, r'Ø\1mx\2'), (r"\bvalvola sfera\b", "valvola a sfera"), (r"\bvalvola squadra\b", "valvola a squadra"),
    (r"\bgst\s?2\.5\b", "GST 2,5"), (r"\b(\d+)xf1([34])", r"\1 x F1\2"), (r"\b(f1[34][mf])[x-](?=\d)", r"\1 x "),
    (r"\bl\.\s?(\d+(?:,\d+)?)\s?mm\b", r"lunghezza \1 mm"), (r"\bl(\d+)mm\b", r"lunghezza \1 mm"),
    (r"\b(\d+)\s?mm\b", r"\1 mm"), (r"\b(\d+)v\b", r"\1 V"), (r"\b(\d+)mhz\b", r"\1 MHz"), (r"\b(\d)vie\b", r"\1 vie"),
    (r"\b6px3m\b", "6P x 3 m"), (r'\brp(\d+)"-r(\d+)"', r'Ø\1"Rpx\2"R'), (r"\btc (?=Ø)", "tenuta conica "),
    (r'\bmaschio ek Ø(%s)' % POLL, r'maschio Ø\1ek'), (r'\bdn(\d+) f(\d/\d")', r'DN\1 Ø\2f'),
    (r"\bva pexal brass\b", "Valsir Pexal Brass"), (r'Ø(%s)\s?f\b' % POLL, r'Ø\1f'),
]
_CORR = [(re.compile(a, re.I), b) for a, b in CORREZIONI]
COMPATIBILI = {"tiemme 1650": "Tiemme 1650", "safety aquatechnik": "Safety Aquatechnik",
               "ivar multi press": "Ivar Multi Press", "valsir pexal brass": "Valsir Pexal Brass"}
GEN_LETTERE = {"f/f": "FF", "m/f": "MF", "f/m": "FM", "mf": "MF", "ff": "FF", "mm": "MM", "f": "F", "m": "M"}
GENERE = {"M": "maschio", "F": "femmina"}


def _poll(t):
    t = t.rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _correggi(descr):
    s = " ".join(descr.split())
    for rx, b in _CORR:
        s = rx.sub(b, s)
    return " ".join(s.split())


class _St:
    def __init__(self):
        self.at, self.poll, self.fastec, self.gen, self.fil = {}, [], [], [], []

    def metti(self, k, v, num=None, unita=None, origine="descrizione"):
        self.at.setdefault(k, F(v, origine, num, unita))


def _od(st, m, s):
    """un gruppo Ø: -> testo normalizzato per il nome"""
    corpo = m.group(1)
    prima = s[:m.start()].lower()
    per_tubo = re.search(r"\bper (?:rame|tubi|tubo)\s*$", prima)
    testi = []
    for p, l, n, lm, sep in re.findall(r'(%s)(f/f|m/f|f/m|mf|ff|mm|ek|rp|f|m|r)?|(\d+(?:,\d+)?)(m(?=x))?|([x-])' % POLL,
                                       corpo, flags=re.I):
        if sep:
            testi.append("x" if sep.lower() == "x" else "-")
        elif p:
            l = (l or "").lower()
            testi.append(p + {"ek": "E", "rp": "Rp", "r": "R"}.get(l, "/".join(GEN_LETTERE.get(l, ""))))
            st.poll.append(p)
            if l in GEN_LETTERE:
                st.gen += [GENERE[c] for c in GEN_LETTERE[l]]
            elif l == "ek":
                st.metti("tipo_raccordo", "eurocono")
            elif l in ("r", "rp"):
                st.fil.append({"r": "R", "rp": "Rp"}[l])
        else:
            testi.append(n + (lm or ""))
            if not any(k in st.at for k in ("diametro",)):
                v = numero(n)
                st.metti("diametro", it(v) + " mm", v, "mm")
                if per_tubo and "rame" in per_tubo.group(0):
                    st.metti("compatibilita", "rame")
    return "Ø" + "".join(testi)


def _render(s):
    out = []
    for w in s.split(" "):
        if w.startswith("Ø") or not w:
            out.append(w)
            continue
        k = re.sub(r"[^\w/+-]", "", w).lower()
        if re.fullmatch(r"\d+(?:x\d+)+", k):              # 135x90, 310x210x85 (misure senza unita')
            out.append(w.lower())
        elif k in GRAFIE:
            out.append(re.sub(re.escape(k), GRAFIE[k], w, flags=re.I))
        elif re.search(r"\d", w) and re.search(r"[A-Za-z]", w):
            out.append(w.upper())
        else:
            out.append(w.lower())
    r = " ".join(out)
    r = re.sub(r'"u"', '"U"', r)
    return r[:1].upper() + r[1:]


def analizza(cod, descr, riga=None):
    riga = riga or {}
    linea = (riga.get("linea") or "").lower()
    s = _correggi(descr)
    st = _St()
    gamma = ""
    m = PREF.match(s.lower())
    if m:
        g = m.group(1)
        gamma = GRAFIA_PREF.get(g) or " ".join(t.upper() if re.search(r"\d", t) or len(t) <= 2 else t.capitalize()
                                                for t in g.split())
        gamma = gamma.replace("K-BLOC", "K-Bloc").replace("K-bloc", "K-Bloc")
        s = s[m.end():].strip(" -")
        mf = re.match(r"(f1[34]) (\S+)(.*)$", s, re.I) if g == "fastec" else None
        if mf:        # «Fastec F13 Raccordo …»: F13 e' la connessione, non la gamma -> dopo il tipo («Raccordo F13 …»)
            s = "%s %s%s" % (mf.group(2), mf.group(1), mf.group(3))
    s = re.sub(r"\bk-bloc\b", "K-Bloc", s, flags=re.I)

    # --- gruppi Ø --------------------------------------------------------------------------------------------------------
    PARTE = r'(?:%s(?:f/f|m/f|f/m|mf|ff|mm|ek|rp|f|m|r)?|\d+(?:,\d+)?(?:m(?=x))?)' % POLL
    rx = re.compile(r'Ø\s?(%s(?:[x-]%s)*)(?![\w"/])' % (PARTE, PARTE), re.I)
    out, pos = [], 0
    for mo in rx.finditer(s):
        out.append(s[pos:mo.start()])
        out.append(_od(st, mo, s))
        pos = mo.end()
    out.append(s[pos:])
    s = "".join(out)

    # --- connessione Fastec F13 / F14 (e pollice che la segue: «F13m x 1/2"») ----------------------------------------------
    for mf in re.finditer(r'\b(f1[34])(f/f1[34]m|f/f|m|f)?\b(?: x (%s))?' % POLL, s, re.I):
        st.fastec.append(mf.group(1).upper())
        lett = (mf.group(2) or "").lower()
        if lett == "f/f13m" or lett == "f/f14m":
            st.gen += ["femmina", "femmina"]          # «F13f/f13m»: femmina/femmina da un lato, maschio dall'altro: solo testo
        elif lett:
            st.gen += [GENERE[c] for c in GEN_LETTERE[lett]]
        if mf.group(3):
            st.poll.append(mf.group(3))
    low = s.lower()

    # --- attacco, maschio/femmina, filettatura --------------------------------------------------------------------------
    att = list(dict.fromkeys(st.fastec)) + st.poll
    if att:
        st.metti("attacco", " x ".join(att), _poll(st.poll[0]) if st.poll else None, '"' if st.poll else None)
    parole = re.findall(r"\b((?:maschio|femmina)(?:/(?:maschio|femmina))*)\b", low)
    if len(set(parole)) == 1:
        st.metti("maschio_femmina", parole[0])
    elif not parole and st.gen and not re.search(r"f1[34]f/f1[34]m", low):
        st.metti("maschio_femmina", "/".join(st.gen))
    if st.fil:
        st.metti("filettatura", ", ".join(dict.fromkeys(st.fil)))

    # --- DN, vie, lunghezza, tensione, frequenza, cavo ---------------------------------------------------------------------
    ricambio = linea.startswith("020")
    for md in re.finditer(r"\bdn\s?(\d+)\b", low):
        if not ricambio:
            st.metti("dn", "DN" + md.group(1), float(md.group(1)), "DN")
        s = s[:md.start()] + "DN" + md.group(1) + s[md.end():]
    mv = re.search(r"\b(\d) vie\b", low)
    if mv:
        st.metti("vie", mv.group(1), float(mv.group(1)))
    ml = re.search(r"\blunghezza (\d+(?:,\d+)?) mm\b", low)
    if ml:
        v = numero(ml.group(1))
        st.metti("lunghezza", it(v) + " mm", v, "mm")
    mt =re.search(r"\b(\d+) v\b", low)
    if mt:
        st.metti("tensione", mt.group(1) + " V", float(mt.group(1)), "V")
    mh = re.search(r"\b(\d+) mhz\b", low)
    if mh:
        st.metti("frequenza", mh.group(1) + " MHz", float(mh.group(1)), "MHz")
    if "6p x 3 m" in low:
        st.metti("lunghezza_cavo", "3 m", 3000.0, "mm")

    # --- colore, finitura, comando, materiale --------------------------------------------------------------------------------
    mc = re.search(r"\b(bianc[oa]|ner[oa])\b", low)
    if mc:
        st.metti("colore", "bianco" if mc.group(1).startswith("bianc") else "nero")
    for rxf, val in ((r"\bcromo lucido\b", "cromo lucido"), (r"\bcromo satinato\b", "cromo satinato"),
                     (r"\bcromato\b", "cromato"), (r"\bcromo\b", "cromo"), (r"\bsilver\b", "silver"),
                     (r"\bsoft touch\b", "soft touch")):
        if re.search(rxf, low):
            st.metti("finitura", val)
            break
    mco = re.search(r"\bcon (leva|farfalla)\b", low)
    if mco and re.search(r"\b(?:valvola|rubinetto)\b", low):
        st.metti("comando", mco.group(1))
    if re.search(r"\binox\b", low):
        st.metti("materiale", "acciaio inox")

    # --- tipo di raccordo, compatibilita', fluidi -----------------------------------------------------------------------------
    if re.search(r"\bpressare\b", low):
        s = re.sub(r"\b(?:a )?pressare\b", "a pressare", s, flags=re.I)
        st.metti("tipo_raccordo", "a pressare")
    elif re.search(r"\ba saldare\b", low):
        st.metti("tipo_raccordo", "a saldare")
    elif re.search(r"\ba stringere\b", low):
        st.metti("tipo_raccordo", "a stringere")
    mcomp = re.search(r"\b(tiemme 1650|safety aquatechnik|ivar multi press|valsir pexal brass)\b", s, re.I)
    if mcomp:
        testo = COMPATIBILI[mcomp.group(1).lower()]
        s = s[:mcomp.start()] + "per " + testo + s[mcomp.end():]
        st.metti("compatibilita", testo, origine="sito" if "valsir" in testo.lower() else "descrizione")
        if "valsir" in testo.lower():
            st.at["compatibilita"]["fonte"] = teco_fonti.U_MULTISTRATO
    elif re.search(r"\bper tubo pex\b", low):
        st.metti("compatibilita", "tubo PEX")
    elif re.search(r"\bper k2\b", low):
        st.metti("compatibilita", "K2")
    prodotto_gas = re.match(r"(?:kit )?(?:valvola|raccordo|collettore|presa|innesto|tubo|adattatore)\b", low)
    if re.search(r"\bgas\b", low) or ("gas" in linea and prodotto_gas and not ricambio):
        st.metti("fluidi", "gas")

    nome = _render(s)
    nome = re.sub(r"\bK-bloc\b", "K-Bloc", nome)
    for k, v in COMPATIBILI.items():
        nome = re.sub(r"\b%s\b" % k, v, nome, flags=re.I)
    if gamma:
        st.metti("tipo_base", gamma)
        nome = nome.rstrip(" ,") + ", " + gamma
    return nome, teco_fonti.integra(cod, nome, gamma, st.at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}


def _gamma(at):
    return (at.get("tipo_base") or {}).get("valore", "")


AMBIGUI = [
    (r'\bmicro 20"', "«Micro 20\"» del motore E100: 20 secondi? (il sito dice «24 s / 90°»): lasciato nel nome, nessun attributo"),
    (r"\bSPST\b", "«SPST»: sigla non spiegata dal sito (tipo di contatto?): lasciata nel nome"),
    (r"\b(contatore 2,5)\b", "«%s»: Q3 o portata del contatore? Non e' scritto: lasciato nel nome"),
    (r"\b(gas (?:2,5|16))\b", "«%s» dei raccordi GST: classe di portata (la portata viene dalla pagina del sito), lasciato nel nome"),
    (r"\b(duplex|e-ready)\b", "«%s»: sigla non spiegata dal sito: lasciata nel nome"),
    (r"\b(mono|duo)\b(?!-| intercettazione)", "«%s»: una o due utenze? Non e' spiegato: lasciato nel nome"),
    (r"\bSK\b", "«SK»: sigla non spiegata dal sito: lasciata nel nome"),
    (r"^kit teco-control.*\b(DN\d+)", "«%s» del ricambio: e' il DN della valvola a cui va, non del ricambio"),
    (r"(Ø16mx1,[58])", "«%s»: la «m» e' mm o maschio? Lasciato com'e' scritto, diametro 16 mm"),
    (lambda c, n, at: _gamma(at) == "Ultra" and n.lower().startswith("rubinetto"),
     "Temperatura: la pagina Ultra dice +5÷95 °C, il capitolato «Temperatura massima d'esercizio 70 °C»: nessuna temperatura"),
    (lambda c, n, at: _gamma(at) == "K4.2",
     "Temperatura: la pagina K4.2 dice +5÷95 °C, il capitolato +65 °C: nessuna temperatura"),
]
_analizza_base = analizza


def analizza(cod, descr, *riga):
    nome, at = _analizza_base(cod, descr, *riga)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI)
    return nome, at
