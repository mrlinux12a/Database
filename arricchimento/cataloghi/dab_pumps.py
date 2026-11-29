# -*- coding: utf-8 -*-
"""Catalogo "DAB Pumps" (DAB Pumps S.p.A., Mestrino PD). 1.824 articoli: circolatori (Evosta 2/3, Evoplus, Evoplus Small,
VS, BWO, versioni SAN/SOL), pompe in linea singole e gemellari (CP, CM, CP2, CM2, KLM, KLP, KLPE, ALM, ALP, con inverter
NGDRIVE / MCE), gruppi e sistemi di pressurizzazione (Esybox, Esybox Mini/Max/Diver/Pop, Esytwin, Aquajet), unita' di
controllo (NGDRIVE, Adac, MCE-C, MCE-P, Active Driver, NGPANEL, E-box, Control-D, Quickpress), pompe di superficie
(Jet, Euro, KPS/KPF, KI, Multi Inox), pompe sommerse e sommergibili (Divertron, Dtron, Pulsar, S4, SS, SMC, Micra, Nova,
Drenag, Feka, Grinder, FK), motori sommersi (4GG, 4OL, 4GX, 6GF, 6GX, TR), stazioni di sollevamento (Genix, Novabox,
Fekabox, Fekafos), quadri elettrici e 243 accessori.

Come si legge la descrizione (regole in `_analizza`, casi singoli in `FIX`):
  * Quasi sempre «<modello> <dati> <tipo di prodotto>»: «Evosta 2 40-70/130 (1") 1x230 Circolatore Elettronico»,
    «Cp-g 100-1950/a/baqe/5,5 Pompa In Linea Singola», «S4 1/19 0,75hp 1x230v/50hz 4gg Pompa Sommersa 4"». Il tipo di
    prodotto va davanti, i dati con le unita' dopo, il MODELLO in fondo -> tipo_base («Evosta 2 40-70/130»,
    «CP-G 100-1950/A/BAQE/5,5»). Lettere del modello (M/T = monofase/trifase, A/NA, BAQE, 40TH, 10H05…) restano nel modello:
    il catalogo non le spiega.
  * «1x230v», «3x400v», «1x220-240v», «3x230/400v», «- 230 V -» -> tensione; «50hz», «/50hz», «50/60» -> frequenza;
    «0,75 Kw» -> potenza; «0,75hp» -> potenza in HP (num convertito in kW: 1 HP = 0,7457 kW); «(1")», «(1"1/4)» -> attacco;
    «Dn40» -> DN; «Pn16» -> PN; «Pompa Sommersa 4"», «Motore Sommerso 6"» -> Ø nominale della pompa / del motore in pollici.
  * «Ie2/Ie3/Ie5» = classe di efficienza del motore: nessun attributo, resta nel nome (IE3).
  * «Per Acque Chiare / Grigie / Cariche / Reflue / Sabbiose» -> fluidi; «Ghisa», «Acciao Inossidabile» (refuso),
    «Tecnopolimero», «Aisi316» -> materiale (solo per il corpo pompa scritto dopo il tipo).
Dati del sito www.dabpumps.com (pagine HTML di GAMMA, nessun codice): dab_pumps_fonti.py.
"""
import re

from ..comuni import F, it, numero
from . import dab_pumps_fonti as fonti

VUOLE_RIGA = True

FIX = {   # descrizioni in maiuscolo / fuori schema (testo del catalogo, abbreviazioni sciolte)
    "60151011": "Evoplus D 100/280.50 M Circolatore Elettronico Gemellare Flangiato",
    "60170056": "ED11T Quadro Elettrico 1 Pompa",
    "60167343": "DCM-G 150-2200/A/BAQE/18,5 Ie3 Pompa In Linea Gemellare",
    "60191465": "S4 2/14 1hp Kit 4gg 30m Pompa Sommersa 4\"",
    "60201853": "SS7A 09 Parte Idraulica Pompa Sommersa 7\" Accoppiamento Con Motore 6\" 37 Kw 50 Hp 5 Gas",
    "547121160": "Kit Raccordi Bocchettoni Rame A Saldare Ø28",
    "5030920": "Kit Connessione Cavo 6\" GF 4G4 4m",
    "60187267": "Evosta2 11/85 San (R1/2\") 1x230v Circolatore Elettronico",
    "60167303": "Dcm-ge 150-1600/a/baqe/11 T 3x400v Mce110/c Ie3",
}
# descrizioni senza il tipo di prodotto: tipo preso dalle sorelle (stessa Serie, stesso modello) -> frase di ambiguita'
TIPO_SORELLE = {"60167303": "Pompa In Linea Gemellare", "60167343": None}

TIPI = (r"circolatore(?: elettronico| elettrico)?(?: gemellare)?(?: flangiato)?(?: vortex)?|pompa in linea(?: singola| gemellare)?|"
        r"pompa sommersa multigirante|pompa sommersa|pompa sommergibile|pompa centrifuga(?: autoadescante| multistadio| periferica)?|"
        r"pompa multistadio|pompa autoadescante|pompa normalizzata monoblocco|gruppo elettronico (?:di )?pressurizzazione|"
        r"gruppo autoadescante di pressurizzazione|sistema elettronico (?:di )?pressurizzazione|stazione di sollevamento|"
        r"motore sommerso|parte idraulica(?: pompa)? sommersa|quadro (?:elettrico|elettromeccanico|elettronico|di comando)|"
        r"inverter per pompa|regolatore elettronico|unita controllo")
RX_TIPO = re.compile(r"\b(?:%s)\b" % TIPI)
MARCHI = {
    "evosta": "Evosta", "evosta2": "Evosta2", "evoplus": "Evoplus", "small": "Small", "san": "SAN", "sol": "SOL", "pwm": "PWM",
    "jet": "Jet", "jetinox": "Jetinox", "jetcom": "Jetcom", "aquajet": "Aquajet", "aquajet-inox": "Aquajet-Inox",
    "euro": "Euro", "euroinox": "Euroinox", "eurocom": "Eurocom", "divertek": "Divertek", "divertron": "Divertron",
    "dtron2": "Dtron2", "dtron3": "Dtron3", "nova": "Nova", "up": "Up", "drenag": "Drenag", "feka": "Feka", "grinder": "Grinder",
    "genix": "Genix", "comfort": "Comfort", "novabox": "Novabox", "fekabox": "Fekabox", "fekafos": "Fekafos", "maxi": "Maxi",
    "double": "Double", "pulsar": "Pulsar", "dry": "Dry", "micra": "Micra", "esybox": "Esybox", "mini": "Mini", "max": "Max",
    "diver": "Diver", "pop": "Pop", "esytwin": "Esytwin", "esywall": "Esywall", "esytank": "Esytank", "esydock": "Esydock",
    "soccorrer": "Soccorrer", "plus": "Plus", "control": "Control", "box": "Box", "active": "Active", "driver": "Driver",
    "adac": "Adac", "ngdrive": "NGDRIVE", "ngpanel": "NGPANEL", "quickpress": "Quickpress", "multi": "Multi", "inox": "Inox",
    "verty": "Verty", "dels": "Dels", "novair": "Novair", "wl": "WL", "vt": "VT", "vortex": "Vortex", "gset": "Gset",
    "control-d": "Control-D", "e-box": "E-box", "ebox": "E-box", "dconnect": "DConnect", "eswim": "Eswim", "key": "Key",
    "flygt": "Flygt", "kit": "kit", "gas": "gas", "esylink": "Esylink",
}


PAROLE = {"per", "con", "di", "e", "da", "a", "in", "solo", "base", "singola", "vasca", "senza", "x", "dual", "voltage", "kit"}
SIGLE = {"mce", "nbb", "dp", "nfc", "dna", "dnm", "fk", "fx", "bms", "wras", "ad", "pt100", "std", "a316", "ce", "gf", "i/o",
         "ups", "led", "pvc", "aisi", "epdm", "ngdrive", "nkv", "aeg", "esy"}


def _cap_modello(m):
    out = []
    for w in m.split():
        low = w.lower()
        if low in MARCHI:
            out.append(MARCHI[low])
        elif low in PAROLE:
            out.append(low)
        elif re.search(r"\d", w) or len(w) <= 5 or re.fullmatch(r"[a-z]{1,5}-[a-z]{1,3}", low):
            out.append(w.upper())
        else:
            out.append(w.capitalize())
    s = " ".join(out)
    return s.replace("PWM", "PWM")


def _hp_kw(v):
    return round(numero(v) * 0.7457, 3)


def _poll(p):
    p = p.rstrip('"')
    intero, fraz = (p.split(".", 1) if "." in p else ("", p))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _specs(s, at):
    """estrae dal pezzo «modello + dati» tensione, frequenza, potenza, attacco, DN, PN, IE; -> (modello, [dati])"""
    dati = []
    m = re.search(r'\((\d(?:"\d/\d|\.\d/\d"?|/\d"?)?"?)\)', s)
    if m:
        p = m.group(1).replace('"', "")
        p = re.sub(r"^(\d)(\d/\d)$", r"\1.\2", p) + '"'
        at["attacco"] = F(p, "descrizione", _poll(p), '"')
        dati.append("Ø" + p)
        s = s[:m.start()] + " " + s[m.end():]
    m = re.search(r"\bdn ?(\d+)\b", s)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        dati.append("DN" + m.group(1))
        s = s[:m.start()] + " " + s[m.end():]
    m = re.search(r"\bpn ?(\d+)\b", s)
    if m:
        at["pn"] = F("PN" + m.group(1), "descrizione", float(m.group(1)), "PN")
        dati.append("PN" + m.group(1))
        s = s[:m.start()] + " " + s[m.end():]
    V = r"(?:1[12]\d|2[0-4]\d|3[89]\d|4[0-8]\d)"                              # 110…129, 200…249, 380…399, 400…489 V
    m = re.search(r"(?:\b([13])\s?x\s?)?(?<!\d)(%s(?:[-/]%s)?)\s?v(?![a-z])(?:(?:\s?[-/]\s?|\s)(50[-/]60|50|60)(?![\d.,])(?:\s?hz)?)?"
                  % (V, V), s) or \
        re.search(r"\b([13])\s?x\s?(%s(?:[-/]%s)?)(?![\d.,])(?:\s(50/60))?" % (V, V), s)
    if m:
        v = ("%sx%s V" % (m.group(1), m.group(2))) if m.group(1) else m.group(2) + " V"
        at["tensione"] = F(v, "descrizione", float(re.split(r"[-/]", m.group(2))[0]), "V")
        dati.append(v)
        if m.group(3):
            fq = m.group(3).replace("-", "/")
            at["frequenza"] = F(fq + " Hz", "descrizione", float(fq.split("/")[0]), "Hz")
            dati.append(fq + " Hz")
        s = s[:m.start()] + " " + s[m.end():]
    m = re.search(r"\b(50/60|50|60)\s?hz\b", s)
    if m and "frequenza" not in at:
        at["frequenza"] = F(m.group(1) + " Hz", "descrizione", float(m.group(1).split("/")[0]), "Hz")
        dati.append(m.group(1) + " Hz")
        s = s[:m.start()] + " " + s[m.end():]
    m = re.search(r"\b(\d+(?:[.,]\d+)?)\s?kw\b", s)
    if m:
        v = m.group(1).replace(".", ",")
        at["potenza"] = F(v + " kW", "descrizione", numero(v), "kW")
        dati.append(v + " kW")
        s = s[:m.start()] + " " + s[m.end():]
    else:
        m = re.search(r"\b(\d+(?:[.,]\d+)?)\s?hp\b", s)
        if m:
            v = m.group(1).replace(".", ",")
            at["potenza"] = F(v + " HP", "descrizione", _hp_kw(v), "kW")
            dati.append(v + " HP")
            s = s[:m.start()] + " " + s[m.end():]
    m = re.search(r"\bie([1-5])\b", s)
    if m:
        dati.append("IE" + m.group(1))
        s = s[:m.start()] + " " + s[m.end():]
    s = re.sub(r"\s+-\s+(?=-|$)|^\s*-\s*|\s*-\s*$", " ", s)
    s = re.sub(r"(?:\s+-)+(?=\s|$)", " ", s)                                  # «6gf - 11 kw 3x400v» -> «6gf»
    s = re.sub(r"(?<=\s)/(?=\s|$)|/$", " ", s)                               # «1x230v/» rimasto
    s = " ".join(s.split()).strip(" -/")
    return s, dati


FLUIDI = r"acque chiare e sabbiose|acque chiare|acque grigie|acque cariche|acque reflue|acqua reflue|acque sabbiose"
MATERIALI = [(r"\bghisa\b", "ghisa"), (r"\bacciao inossidabile\b|\bacciaio inossidabile\b", "acciaio inossidabile"),
             (r"\btecnopolimero\b", "tecnopolimero"), (r"\baisi ?316\b", "acciaio inox AISI 316"), (r"\baisi ?304\b", "acciaio inox AISI 304"),
             (r"\bottone\b", "ottone"), (r"\bpvc\b", "PVC"), (r"\bghisa\b", "ghisa")]


def _analizza(cod, descr, riga):
    serie = ((riga or {}).get("serie") or "").strip()
    t = " ".join(FIX.get(cod, descr).split()).lower().replace("ø", "Ø")
    t = t.replace("acciao", "acciaio")
    t = re.sub(r"(\d)\s?bar\b", r"\1 bar", t)
    t = re.sub(r"\b(\d+(?:[.,]\d+)?)-(\d+(?:[.,]\d+)?) bar\b", r"\1÷\2 bar", t)
    if TIPO_SORELLE.get(cod):
        t += " " + TIPO_SORELLE[cod].lower()
        AMB_LOC.append("Tipo di prodotto non scritto nella descrizione: «%s» come le sorelle della stessa Serie" % TIPO_SORELLE[cod].lower())
    t = re.sub(r'\(r(\d/\d)"\)', r'(\1")', t)                                     # Evosta2 SAN «R1/2"»: filetto R
    if cod == "60187267":
        at_r = True
    at = {}
    amb = AMB_LOC
    m = RX_TIPO.search(t)
    tb = None
    if m and m.start() > 0 and not (re.search(r"\b(?:per|di|con|colonna)\b", t[:m.start()]) or
                                    (not re.search(r"\d", t[:m.start()]) and (t.split()[0] not in MARCHI or t.split()[0] in PAROLE))):
        testa, coda = t[:m.start()], t[m.start():]
        modello, dati = _specs(testa, at)
        # coda: tipo + qualifiche («pompa sommersa 4"», «per acque chiare», «con inverter ngdrive», «ghisa»)
        coda = re.sub(r"\bunita controllo\b", "unità di controllo", coda)
        mm = re.search(r'\b(pompa sommersa|motore sommerso|parte idraulica(?: pompa)? sommersa)( multigirante)? (\d+)"', coda)
        if mm:
            at["diametro"] = F(mm.group(3) + '"', "descrizione", round(float(mm.group(3)) * 25.4, 1), "mm")
            coda = coda[:mm.start()] + "%s%s Ø%s\"" % (mm.group(1), mm.group(2) or "", mm.group(3)) + coda[mm.end():]
        mf = re.search(r"\bper (%s)\b" % FLUIDI, coda)
        if mf:
            at["fluidi"] = F(mf.group(1).replace("acqua reflue", "acque reflue"), "descrizione")
            coda = coda.replace(mf.group(1), mf.group(1).replace("acqua reflue", "acque reflue"))
        for rx, mat in MATERIALI:
            mm = re.search(rx, coda)
            if mm:
                at["materiale"] = F(mat, "descrizione")
                coda = coda[:mm.start()] + "in " + mat + coda[mm.end():]
                break
        coda = re.sub(r"\bcon inverter (ngdrive|mce\d*)\b", lambda x: "con inverter " + x.group(1).upper(), coda)
        coda = re.sub(r"\bmce(\d+)/c\b", r"MCE\1/C", coda)
        coda, dati2 = _specs(coda, at)
        dati += dati2
        tb = _cap_modello(modello) if modello else None
        nome = coda[:1].upper() + coda[1:]
        if dati:
            nome += " " + " ".join(dati)
        if tb:
            nome += ", " + tb
            at["tipo_base"] = F(tb, "descrizione")
    else:
        resto, dati = _specs(t, at)
        nome = resto[:1].upper() + resto[1:]
        if dati:
            nome += " " + " ".join(dati)
    # marchi e sigle nel resto del nome
    nome = re.sub(r"(?<![\w-])([a-z][a-z0-9-]*)(?![\w-])",
                  lambda x: MARCHI[x.group(1)] if x.group(1) in MARCHI and MARCHI[x.group(1)][:1].isupper() else
                  (x.group(1).upper() if x.group(1) in SIGLE else x.group(1)), nome)
    nome = re.sub(r"(?<![\w-])([a-z]{1,3}\d[a-z\d]*)(?![\w-])", lambda x: x.group(1).upper(), nome)   # «f3h13», «d400»
    nome = nome[:1].upper() + nome[1:]
    m = re.search(r"\b(\d+(?:,\d+)?)÷(\d+(?:,\d+)?) bar\b", nome)
    if m:
        at["campo_regolazione"] = F("%s÷%s bar" % (m.group(1), m.group(2)), "descrizione", numero(m.group(2)), "bar")
    else:
        m = re.search(r"\b(\d+(?:,\d+)?) bar\b", nome)
        if m:
            at["pressione"] = F(m.group(1) + " bar", "descrizione", numero(m.group(1)), "bar")
    m = re.search(r"\b(\d+(?:,\d+)?) ?(?:lt|l)\b", nome)
    if m and re.match(r"(?i)(?:serbatoio|esytank|vasca|kit vasca)", nome):
        at["volume_acqua"] = F(m.group(1) + " l", "descrizione", numero(m.group(1)), "l")
    m = re.search(r"Ø(\d(?:\.\d/\d)?\"|\d/\d\")", nome)
    if m and "attacco" not in at and "diametro" not in at:
        at["attacco"] = F(m.group(1), "descrizione", _poll(m.group(1)), '"')
    if re.match(r"(?i)soccorrer \d+ (?:plus )?\dp\+", nome):
        amb.append("Sigle «1p/2p», «2b45», «4b100», «sup» del Soccorrer non spiegate: lasciate nel nome")
    if cod == "60187267":
        at["filettatura"] = F("R", "descrizione")
    nome = " ".join(nome.split())
    # --- ambiguita' ---------------------------------------------------------------------------------------------------------
    m = re.search(r'(?i)pompa sommersa Ø\d+" (\d+) ?m\b', nome)
    if m:
        amb.append("«%s m» dopo la pompa sommersa: lunghezza del cavo? (non scritto): lasciato nel nome" % m.group(1))
    nome, at = fonti.integra(cod, nome, at, amb, serie)
    if "tipo_base" in at and at["tipo_base"]["origine"] == "descrizione" and at["tipo_base"]["valore"].lower() not in nome.lower():
        raise ValueError("%s: tipo_base «%s» non e' nel nome «%s»" % (cod, at["tipo_base"]["valore"], nome))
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
