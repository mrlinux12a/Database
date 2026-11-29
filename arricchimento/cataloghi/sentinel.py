# -*- coding: utf-8 -*-
"""Catalogo "Sentinel" (Sentinel Performance Solutions: trattamento dell'acqua degli impianti di riscaldamento). 40 articoli:
prodotti chimici X100…X910, HX850, Leaksealer, CalSanit; filtri magnetici Vortex; pompe di lavaggio Jetflush e accessori; SESI,
Condensafe+, tubo di torbidita', strisce X100Check.
I valori vengono dal TESTO della descrizione (origine `descrizione`), dal codice (solo la confezione dell'additivo X910, origine
`codice`) e dalle pagine HTML del produttore in `sentinel_fonti.py` (origine `sito`, codice per codice).

Come si legge la descrizione: «<modello> <tipo di prodotto> <confezione o misure> <frase di presentazione>», in Title Case.
  X100, X200, X300, X400, X500, X700, X800, HX850, Eliminator Vortex150/200/500/700, Vortex100, Vortex300 Versione 2025,
  Jetflush Rapid / Rapidplus / Filter, Rapidplus Heater / Magnet, Leaksealer, Calsanit Limescale Remover, Sesi 22 Mm,
  Condensafe(+), Condensafe+ Refill, Ecoprotection Pack     -> tipo_base (modello), in fondo al nomeV1 e tolto dal nomeV2
  Bottiglia 1lt / Bott. 1lt / Tanica 5lt / Rapid Dose Unità 250ml / Rapid Dose Unit 300ml / scatola da 50 strip
                                     -> confezione «bottiglia 1 l», «Rapid Dose 250 ml», «scatola da 50 strisce» (num in l / pz)
  200ml 3/4" Passo Gas M             filtri: capacita' del serbatoio filtrante (la pagina del sito dice «Capacità del serbatoio
                                     filtrante: 200ml») -> volume_acqua; attacco 3/4", maschio/femmina, filettatura «passo gas»
  Sesi 22 Mm                         collegamento a compressione da 22 mm (pagina SESI) -> diametro 22 mm, nel nome «Ø22 mm»
  Pdc                                pompa di calore («Filtro Impianti Specifico Pdc» = Vortex700, sul sito «pompe di calore»)
Correzioni: Imp. -> impianti, Riscald. -> riscaldamento, Incrostaz. -> incrostazioni, Inib. -> inibitore di, Concentraz. ->
  concentrazione, Bott. -> bottiglia, «P Erdite» -> perdite, «Dell Impianto» / «L Impianto» / «L Acidità» -> con l'apostrofo,
  «Della Caldaie» -> delle caldaie, «Un L Di» -> 1 l di, «Strip» -> strisce.
Il «12X1L» / «2X5L» del codice e' il cartone (12 bottiglie da 1 l): l'unita' di vendita e' il pezzo, non si usa.
Ambiguita' scritte (AMBIGUE): «Pack box Sentinel» (contenuto non scritto), confezione dell'additivo X910 presa dal codice,
  raccordi dei Vortex150/200 (il sito ne dice due: superiore femmina e posteriore maschio).
"""
import re

from ..comuni import F, it, numero
from . import sentinel_fonti

CORREZIONI = [
    (r"^leaksealer,", "leaksealer"), (r"\bp erdite\b", "perdite"), (r"\bimp\.", "impianti"),
    (r"\briscald\.", "riscaldamento"), (r"\bincrostaz\.", "incrostazioni"), (r"\binib\.", "inibitore di"),
    (r"\bconcentraz\.", "concentrazione"), (r"\bbott\.?(?= )", "bottiglia"), (r"\bun l di\b", "1 l di"),
    (r"\b(dell|l) (?=[aeiouàèéìòù])", r"\1'"), (r"\bdella caldaie\b", "delle caldaie"),
    (r"\s*-scatola\b", ", scatola"), (r"\b(\d+)\s?lt\b", r"\1 l"), (r"\b(\d+)\s?ml\b", r"\1 ml"),
    (r"\brapid dose unit[àa]?\b", "rapid dose"), (r"\bstrip\b", "strisce"),
    (r"\bimpianti riscaldamento\b", "impianti di riscaldamento"), (r"\bfino (\d)", r"fino a \1"),
    (r"\bspecifico pdc\b", "specifico per pompe di calore"), (r"\bfiltro impianti\b", "filtro per impianti"),
    (r"\bpompa lavaggio\b", "pompa di lavaggio"),
]
_CORR = [(re.compile(a), b) for a, b in CORREZIONI]

MODELLO = re.compile(
    r"^(eliminator vortex\d+|vortex\d+(?: versione 2025)?|hx850|x\d{3}|jetflush rapidplus (?:heater|magnet)|jetflush rapidplus|"
    r"jetflush rapid|jetflush filter|leaksealer|calsanit limescale remover|sesi 22 mm|condensafe\+ refill|condensafe|"
    r"ecoprotection pack:)\s*")

# testo (minuscolo, gia' corretto) -> testo del nomeV1; tipo di prodotto e frase di presentazione
TESTI = [
    (r"^inibitore corrosione\b", "inibitore di corrosione"),
    (r"^biocida per impianti bassa temperatura\b", "biocida per impianti a bassa temperatura"),
    (r"^sigillante liquido piccole perdite\b", "sigillante liquido per piccole perdite"),
    (r"^pulitore neutro impianti\b", "pulitore neutro per impianti"),
    (r"^rimuove incrostazioni calcare fanghi di corrosione$", "rimuove incrostazioni di calcare e fanghi di corrosione"),
    (r"^rimuove residui combustione da lato fumi$", "rimuove i residui della combustione dal lato fumi"),
    (r"^disincrosta dal calcare l'impianto acqua sanitaria$", "disincrosta dal calcare l'impianto dell'acqua sanitaria"),
    (r"^trattamento per eliminare rumorosità dalle caldaie$", "trattamento per eliminare la rumorosità delle caldaie"),
    (r"^filtra i detriti dell'impianto, sottocaldaia con magnete", "filtra i detriti dell'impianto, sottocaldaia, con magnete"),
    (r"^filtra i detriti dell'impianto con magnete e griglia$", "filtra i detriti dell'impianto, con magnete e griglia"),
    (r"^filtra i detriti dell'impianto con magnete e vortice$", "filtra i detriti dell'impianto, con magnete e vortice"),
    (r"^pompa di lavaggio impianti di riscaldamento pompa alta circolazione lavaggio impianti pluripiano$",
     "pompa di lavaggio impianti di riscaldamento, ad alta circolazione, per impianti pluripiano"),
    (r"^filtro abbinabile a pompa di lavaggio per eliminare i detriti elimina i detriti magnetici durante il lavaggio$",
     "filtro abbinabile a pompa di lavaggio per eliminare i detriti, elimina i detriti magnetici durante il lavaggio"),
    (r"^elemento riscaldante per pompa di lavaggio impianti elemento riscaldante abbinabile a pompa jetflush rapidplus$",
     "elemento riscaldante per pompa di lavaggio impianti, per Jetflush Rapidplus"),
    (r"^magnete per pompa di lavaggio impianti magnete per filtrare i detriti abbinabile a pompa jetflush rapidplus$",
     "magnete per pompa di lavaggio impianti, per filtrare i detriti, per Jetflush Rapidplus"),
    (r"^tubo di torbidità misura torbidità acqua permette (.*)$",
     r"tubo di torbidità, misura la torbidità dell'acqua: permette \1"),
    (r"^inibitore elettrolitico calcare protegge (.*)$", r"inibitore elettrolitico del calcare Ø22 mm, protegge \1"),
    (r"^ricambi confezione ricambi per condensafe\+$", "confezione di ricambi per Condensafe+"),
    (r"^neutralizzatore condensa per caldaie murali neutralizza (.*)$",
     r"neutralizzatore di condensa per caldaie murali, neutralizza \1"),
    (r"^strisce per test di concentrazione inibitore x100 misurano la concentrazione dell'inibitore x100, (scatola da 50 strisce)$",
     r"strisce per test di concentrazione dell'inibitore X100, \1"),
    (r"^1 vortex150 e 1 l di x910 additivo coadiuvante della filtrazione kit filtrazione e protezione permanente$",
     "kit filtrazione e protezione permanente: 1 Vortex150 e 1 l di X910 additivo coadiuvante della filtrazione"),
    (r"^additivo x910l-12x1l-expb$", "additivo"),
]
_TESTI = [(re.compile(a), b) for a, b in TESTI]
GRAFIE = {"jetflush": "Jetflush", "rapidplus": "Rapidplus", "condensafe+": "Condensafe+", "condensafe": "Condensafe",
          "sentinel": "Sentinel", "rapid": "Rapid", "dose": "Dose", "eliminator": "Eliminator", "calsanit": "Calsanit",
          "limescale": "Limescale", "remover": "Remover", "leaksealer": "Leaksealer", "ecoprotection": "Ecoprotection",
          "pack": "Pack", "filter": "Filter", "heater": "Heater", "magnet": "Magnet", "refill": "Refill", "sesi": "SESI"}


def _parola(w):
    k = w.lower()
    if k in GRAFIE:
        return GRAFIE[k]
    m = re.fullmatch(r"vortex(\d+)", k)
    if m:
        return "Vortex" + m.group(1)
    if re.fullmatch(r"[a-z]+\d+", k):
        return k.upper()
    return w


def _poll(t):
    """'3/4' -> 0.75, '1.1/4' -> 1.25, '1' -> 1.0"""
    intero, _, fraz = t.rpartition(".") if "." in t else ("", "", t)
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _render(t):
    t = " ".join(_parola(w) for w in t.split(" "))
    return t[:1].upper() + t[1:]


def _testo(t):
    for rx, b in _TESTI:
        t = rx.sub(b, t)
    return t


def analizza(cod, descr):
    s = " ".join(descr.split()).lower()
    for rx, b in _CORR:
        s = rx.sub(b, s)
    at = {}
    modello = ""
    m = MODELLO.match(s)
    if m:
        modello = m.group(1).rstrip(":")
        s = s[m.end():]
    if modello == "sesi 22 mm":
        modello = "sesi"
        at["diametro"] = F("22 mm", "descrizione", 22.0, "mm")
    elif s.startswith("additivo x910"):
        modello = "x910"
    parti = []
    mc = re.search(r"\b(bottiglia|tanica|rapid dose) (\d+(?:,\d+)?) (l|ml)\b", s)
    mf = re.search(r'\b(?:(\d+) ml )?(\d+(?:\.\d+/\d+|/\d+)?)" passo gas ([mf])\b', s)
    if mc:
        cont = "Rapid Dose" if mc.group(1) == "rapid dose" else mc.group(1)
        v = numero(mc.group(2))
        testo = "%s %s %s" % (cont, it(v), mc.group(3))
        at["confezione"] = F(testo, "descrizione", v / 1000 if mc.group(3) == "ml" else v, "l")
        parti = [_testo(s[:mc.start()].strip(" ,")), testo, _testo(s[mc.end():].strip(" ,"))]
    elif mf:
        poll, mfm = mf.group(2), mf.group(3).upper()
        ml = ""
        if mf.group(1):
            v = float(mf.group(1))
            at["volume_acqua"] = F("%d ml" % v, "descrizione", v / 1000, "l")
            ml = " %d ml" % v
        at["attacco"] = F(poll + '"', "descrizione", _poll(poll), '"')
        at["maschio_femmina"] = F({"M": "maschio", "F": "femmina"}[mfm], "descrizione")
        at["filettatura"] = F("passo gas", "descrizione")
        parti = ['%s%s Ø%s"%s passo gas' % (_testo(s[:mf.start()].strip(" ,")), ml, poll, mfm),
                 _testo(s[mf.end():].strip(" ,"))]
    else:
        parti = [_testo(s.strip(" ,"))]
        ms = re.search(r"scatola da (\d+) strisce", s)
        if ms:
            at["confezione"] = F("scatola da %s strisce" % ms.group(1), "descrizione", float(ms.group(1)), "pz")
    if modello == "x910":                    # «ADDITIVO X910L-12X1L-EXPB»: la confezione e' solo nel codice
        mk = re.match(r"X910L-12X1L\b", cod)
        if mk:
            at["confezione"] = F("1 l", "codice", 1.0, "l")
            parti.append("1 l")
    if "x100" in s and s.startswith("strisce"):
        at["compatibilita"] = F("inibitore X100", "descrizione")
    mcomp = re.search(r"\bper (jetflush rapidplus|condensafe\+)", " ".join(parti), re.I)
    if mcomp:
        at["compatibilita"] = F(_render(mcomp.group(1)), "descrizione")
    nome = ", ".join(_render(p) if i == 0 else " ".join(_parola(w) for w in p.split(" ")) for i, p in enumerate(parti) if p)
    if modello:
        tb = " ".join(_parola(w) for w in modello.split(" "))
        at["tipo_base"] = F(tb, "descrizione")
        nome = nome + ", " + tb
    return nome, sentinel_fonti.integra(cod, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMBIGUI = [
    (r"^pack box sentinel$", "«Pack box Sentinel»: la descrizione non dice che cosa contiene (il codice PACK-BOX-V150EPP richiama "
                            "l'Ecoprotection Pack VORTEX-V150EPP): nessun attributo, nome lasciato com'e'"),
    (lambda c, n, at: (at.get("confezione") or {}).get("origine") == "codice",
     "Confezione «1 l» presa dal codice (X910L-12X1L-…, come le altre «-12X1L» che sono bottiglie da 1 l): la descrizione non "
     "la scrive; la pagina X910C del sito e' un altro prodotto (5 l / 20 l): nessun dato del sito"),
    (lambda c, n, at: c.startswith(("ELIMV150", "ELIMV200")),
     "Raccordi: il sito dice «superiore femmina 3/4\" passo gas; posteriore maschio 3/4\" passo gas», il catalogo solo «3/4\" "
     "M»: preso il maschio scritto nel catalogo"),
]
_analizza_base = analizza


def analizza(cod, descr):
    nome, at = _analizza_base(cod, descr)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI)
    return nome, at
