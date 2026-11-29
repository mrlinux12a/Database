# -*- coding: utf-8 -*-
"""Catalogo "Neoperl" (Neoperl Italia = ex Parigi Industry, Monza). 565 articoli:
  * flessibili per acqua (Flexcore, Flexcore Green, Parinox 253, Mixinox 514, Lavinox, Kitchen-flex, AVC-I antivibranti),
    flessibili doccia (Chromalux Supreme / Zero, Silver Metallic), nipple, guarnizioni e rosoni in sacchetto;
  * gas: flessibili Supergas, SIM-G, giunti TAM ed estensibili, Parigas GD, RC per contatori, Parikit, rubinetto;
  * flessibili per bruciatori a gasolio ST 6 / ST 8;
  * aeratori e cartucce (Cascade, Honeycomb, Neostrahl, PCA Care/Spray, SSR, DL, Slim Air, Coin Slot, Cache…), regolatori di
    flusso PCW-01/02 e di portata, chiavi di montaggio, guarnizioni per cartucce.
I valori vengono dal TESTO (origine `descrizione`; per i ST il fluido «gasolio» dalla Linea del CSV, VUOLE_RIGA) e dai dati di
famiglia di `neoperl_fonti.py` (origine `web`/`sito`, con l'indirizzo).

Come si legge la descrizione: «<gamma> <tipo> <attacchi> <L.> <colore/finitura>».
  gamma all'inizio (Flexcore, Parinox 253, Cascade SLC AC, Honeycomb Clinic, Cach…) -> tipo_base, in fondo al nomeV1;
    «Cach» = «Cache» (scritto per intero in altre righe); «Blister» davanti = confezione; PCW-01/02 nel mezzo -> tipo_base.
  Ø1/2"mx3/8"f        attacchi in pollici dei due lati -> attacco «1/2" x 3/8"»; m = maschio, f = femmina -> maschio_femmina
                      «maschio/femmina» SOLO se tutti i lati sono m o f. Le altre sigle (mp, mg, cf, fc, fk, fgk, fe, ff, fp,
                      fl, tz) non sono spiegate ne' dal catalogo ne' dalle pagine lette (nessuna legenda): restano nel nome in
                      minuscolo, l'attacco in pollici si', maschio/femmina no (AMBIGUE).
  Ø10/1mok, Ø8/1tmok, Ø10mdb, 10tl, Øm15/1, Øm15x1   lati non in pollici e non spiegati: nessun attacco, lasciati nel nome.
  L.400 / L.200mm / L.130÷220 / 150cm   lunghezza; senza unita' = mm: le sorelle Flexcore Dn10 scrivono «L.200mm» e il codice
                      lo conferma (CX8757202001 = 0200, Parinox 253…250 = 250, …U00 = 1000, …D00 = 2000, Supergas …U50 = 1500).
                      «L.230/400» degli RC (due numeri con la barra) e «L.300» del pulisci tubi: lasciati nel nome (AMBIGUE).
  Dn10, Dn13…Dn65     -> dn;  Ø18,7mm, Ø9mm -> diametro;  24,5x9mm, (29,5x23x2mm) -> dimensioni.
  M24x1, M22x1/m24x1, M24x1xm24x1   filetto dell'aeratore -> attacco (num = diametro, unita' «M» come Fischer/Oter);
  M22/m24, M22/24, M28, M22 (cartucce, chiavi, guarnizioni) e STD/JR/TJ/TT (misure Cache) delle chiavi -> compatibilita
                      («per M22/M24»): una cartuccia non ha due filetti, va negli aeratori di quelle misure.
  Std/m24x1, Jr/m21,5x1, Tj/…, Tt/…   misure degli aeratori Cache: nome «M24x1 (STD)», attacco M24x1.
  15lt/min, 1,89lt/m, 1,3 L/min, 1,5gpm/5,7lt/min  -> portata in l/min (num in m³/h); i gpm restano tra parentesi;
                      «0,5 Gpm» senza l/min: nessuna portata (galloni non convertiti), lasciato nel nome.
  Cromato / Cr -> finitura cromato; Nichelato -> finitura; Cr/blu -> cromato + colore blu; colori (blu chiaro, verde ch.,
  grigio scuro, verde lime, silver grey, silver steel…) -> colore; «Plastica Rossa» delle chiavi -> materiale + colore.
  Sacchetto 100 Guarnizioni / 25 Rosoni / 10 Pezzi, (17 Pezzi), Blister, Blist. Con Scatola 10 Pezzi -> confezione.
  Con Anello Ptfe -> guarnizione «anello PTFE»; Alluminio / Nbr / Epdm / Gomma / Inox / Acciaio Zincato -> materiale (+finitura).
  Per Gas (descrizione) -> fluidi gas; Linea «020 Gasolio» (ST, il sito dice «hoses for gasoil burners») -> fluidi gasolio.
Correzioni: Flex. -> flessibile, Rettangolo -> rettangolare, Doccetta Cucina -> doccetta per cucina, Rubinetto Arresto ->
  rubinetto di arresto, Kit Montaggio -> kit di montaggio, Regolatore Flusso -> regolatore di flusso, Ch. -> chiaro,
  Blist. -> blister, Flessibile Contatori -> flessibile per contatori.
"""
import re

from ..comuni import F, it, numero
from . import neoperl_fonti

VUOLE_RIGA = True

GAMME = [   # (regex all'inizio del testo minuscolo, nome della gamma)
    (r"avc-i (\d+)", r"AVC-I \1"),
    (r"flexcore green", "Flexcore Green"), (r"flexcore", "Flexcore"), (r"kitchen-flex", "Kitchen-flex"),
    (r"lavinox", "Lavinox"), (r"mixinox 514", "Mixinox 514"), (r"parinox 253", "Parinox 253"),
    (r"chromalux supreme", "Chromalux Supreme"), (r"chromalux zero", "Chromalux Zero"), (r"silver metallic", "Silver Metallic"),
    (r"parigas gd", "Parigas GD"), (r"parikit", "Parikit"), (r"rc", "RC"), (r"sim-g", "SIM-G"), (r"supergas", "Supergas"),
    (r"tam", "TAM"), (r"st (\d)", r"ST \1"), (r"power-jet maxi", "Power-jet Maxi"),
    (r"cach cascade slc pca", "Cache Cascade SLC PCA"), (r"cach cascade slc", "Cache Cascade SLC"),
    (r"cach honeycomb pca", "Cache Honeycomb PCA"), (r"cach honeycomb", "Cache Honeycomb"), (r"cache laminar", "Cache Laminar"),
    (r"cache?", "Cache"),
    (r"cascade slc ac", "Cascade SLC AC"), (r"cascade slc e safety", "Cascade SLC e Safety"),
    (r"cascade slc econom", "Cascade SLC Econom"), (r"cascade slc", "Cascade SLC"), (r"cascade scl", "Cascade SCL"),
    (r"cascade", "Cascade"), (r"coin slot pca", "Coin Slot PCA"), (r"coin slot", "Coin Slot"),
    (r"dl econom", "DL Econom"), (r"dl", "DL"), (r"dual-stream pca® dc", "Dual-stream PCA® DC"),
    (r"bubble-stream®", "Bubble-stream®"),
    (r"honeycomb clinic", "Honeycomb Clinic"), (r"honeycomb e laminar", "Honeycomb e Laminar"),
    (r"honeycomb econom", "Honeycomb Econom"), (r"honeycomb tt pca", "Honeycomb TT PCA"), (r"honeycomb tt", "Honeycomb TT"),
    (r"honeycomb laminar", "Honeycomb Laminar"), (r"honeycomb", "Honeycomb"),
    (r"neostrahl clinic", "Neostrahl Clinic"), (r"neostrahl", "Neostrahl"),
    (r"pca care safety", "PCA Care Safety"), (r"pca care", "PCA Care"), (r"pca spray itr", "PCA Spray ITR"),
    (r"pca spray safety", "PCA Spray Safety"), (r"pca spray", "PCA Spray"),
    (r"slim air pca", "Slim Air PCA"), (r"slim air", "Slim Air"), (r"ssr econom", "SSR Econom"), (r"ssr", "SSR"),
    (r"mikado", "Mikado"),
]
_GAMME = [(re.compile(r"^(?:%s)(?=\s|$)\s*" % a), b) for a, b in GAMME]     # non \b: «bubble-stream®»

CORREZIONI = [
    (r"\bflex\. antivibrante$", "flessibile antivibrante"),
    (r"^aeratore rettangolo\b", "aeratore rettangolare"),
    (r"^doccetta cucina\b", "doccetta per cucina"),
    (r"^rubinetto arresto\b", "rubinetto di arresto"),
    (r"^kit montaggio\b", "kit di montaggio"),
    (r"^regolatore flusso\b", "regolatore di flusso"),
    (r"^flessibile contatori rivestito\b", "flessibile per contatori, rivestito"),
    (r"^flessibile gas\b", "flessibile per gas"),
    (r"\bch\.$", "chiaro"),
    (r"\bblist\.\s*con scatola (\d+) pezzi\b", r"blister con scatola da \1 pezzi"),
    (r"\bblister (\d+) pezzo\b", r"blister da \1 pezzo"),
    (r"(\d)\s*(?:lt/min|lt/m|l/min)(?!\w)", r"\1 l/min"),
    (r"(\d)\s*gpm\b", r"\1 gpm"),
    (r"\bcr/(?=[a-z])", "cromato, "), (r"\bcr$", "cromato"),
    (r"\bmax(\d)", r"max \1"),
    (r"\bm22/24\b", "m22/m24"),
]
_CORR = [(re.compile(a), b) for a, b in CORREZIONI]

POLL = r'(?:\d\.\d/\d|\d+/\d+|\d)"'
ATTACCHI = re.compile(r'ø(%s)([a-z]{0,4})(?:x(%s)([a-z]{0,4}))?(?=[\s,]|$)' % (POLL, POLL))
COLORI = re.compile(r"\b(blu|giall[oa]|grigi[oa]|ner[oa]|rosa|ross[oa]|verde|bianc[oa]|arancione|silver grey|silver steel)"
                    r"(?:\s+(chiar[oa]|scur[oa]|lime))?\b")
MASCHILE = {"gialla": "giallo", "grigia": "grigio", "nera": "nero", "rossa": "rosso", "bianca": "bianco",
            "chiara": "chiaro", "scura": "scuro"}
MAIUSCOLE = {"ptfe": "PTFE", "nbr": "NBR", "epdm": "EPDM", "std": "STD", "jr": "JR", "tj": "TJ", "tt": "TT",
             "pl-rc": "PL-RC", "fl-fl": "FL-FL", "gds-mm": "GDS-MM", "slim": "Slim", "air": "Air", "y": "Y", "z": "Z",
             "watersaving": "Watersaving", "supreme": "Supreme"}


def _poll(t):
    """'3/4"' -> 0.75, '1.1/4"' -> 1.25, '1"' -> 1.0"""
    t = t.rstrip('"')
    intero, _, fraz = t.rpartition(".") if "." in t else ("", "", t)
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _mm(x):
    return it(numero(x))


def analizza(cod, descr, riga=None):
    t = " ".join(descr.split()).lower()
    at = {}
    conf = None
    if t.startswith("blister "):
        t = t[len("blister "):]
        conf = "blister"
    gamma = ""
    for rx, g in _GAMME:
        m = rx.match(t)
        if m:
            gamma = m.expand(g)
            t = t[m.end():]
            break
    m = re.search(r"\b(pcw-0\d)\s*", t)
    if m:
        gamma = m.group(1).upper()
        t = (t[:m.start()] + t[m.end():]).strip()
    if gamma.startswith("AVC-I"):       # «AVC-I 19 1"1/4 L.500 FLEX. ANTIVIBRANTE»: il tipo prima dell'attacco
        m = re.match(r'^(\d"\d/\d|\d/\d"|\d")\s+(.*?)\s*flex\. antivibrante$', t)
        if m:
            p = m.group(1)
            p = re.sub(r'^(\d)"(\d/\d)$', r'\1.\2"', p)          # 1"1/4 -> 1.1/4"
            t = "flessibile antivibrante ø%s %s" % (p, m.group(2))
    for rx, b in _CORR:
        t = rx.sub(b, t)
    t = re.sub(r'(\d")(?=\d+\s?cm\b)', r"\1 ", t)                # Ø1/2"150cm
    t = re.sub(r'^(regolatore di flusso .*) (\d/\d")$', r"\1 ø\2", t)   # «… 3 l/min 1/2"»
    t = re.sub(r"^(fl-fl|gds-mm) giunto\b", r"giunto \1", t)

    # --- attacchi in pollici --------------------------------------------------------------------------------------
    strane = []

    def _att(m):
        lati = [(m.group(1), m.group(2))] + ([(m.group(3), m.group(4))] if m.group(3) else [])
        poll = [p for p, _ in lati]
        at["attacco"] = F(" x ".join(poll), "descrizione", _poll(poll[0]), '"')
        sig = [s for _, s in lati]
        if all(s in ("m", "f") for s in sig) and all(sig):
            at["maschio_femmina"] = F("/".join({"m": "maschio", "f": "femmina"}[s] for s in sig), "descrizione")
        strane.extend(s for s in sig if s not in ("", "m", "f"))
        return "Ø" + "x".join(p + (s.upper() if s in ("m", "f") else s) for p, s in lati)
    t = ATTACCHI.sub(_att, t, count=1)
    if strane:
        AMB_LOC.append("Sigle degli attacchi «%s» non spiegate (ne' dal catalogo ne' dalle pagine lette): lasciate nel nome, "
                       "attacco in pollici inserito, maschio/femmina no" % "», «".join(dict.fromkeys(strane)))

    # --- filetti metrici degli aeratori e compatibilita' -----------------------------------------------------------
    chiave = t.startswith(("chiave", "chiavi"))
    m = re.search(r"\b(?:(std|jr|tj|tt)/)?m(\d+(?:,\d+)?)x1(?:\s*(?:(/)|x)\s*m(\d+(?:,\d+)?)x1)?\b", t)
    if m and not chiave:
        a = "M%sx1" % m.group(2)
        if m.group(4):
            a += ("/" if m.group(3) else " x ") + "M%sx1" % m.group(4)
        at["attacco"] = F(a, "descrizione", numero(m.group(2)), "M")
        testo = a + (" (%s)" % m.group(1).upper() if m.group(1) else "")
        t = t[:m.start()] + testo + t[m.end():]
    mc = re.search(r"\b((?:std|jr\+slim air|tj|tt)/m\d+(?:,\d+)?x1|(?:ø3/8\"/)?m\d\d(?:/m\d\d)*)\b", t) if (
        chiave or re.search(r"\b(cartuccia|aeratore m22/m24)\b", t)) else None
    if mc and "attacco" not in at:
        v = mc.group(1).replace("jr+slim air", "jr + slim air")
        v = re.sub(r"\bm(\d)", r"M\1", v)
        v = re.sub(r"\b(std|jr|tj|tt)\b", lambda x: x.group(1).upper(), v).replace("slim air", "Slim Air").replace("ø", "Ø")
        at["compatibilita"] = F(v, "descrizione")
        t = t[:mc.start()] + "per " + v + t[mc.end():]

    # --- portata ------------------------------------------------------------------------------------------------
    m = re.search(r"(?:(max) )?(\d+(?:,\d+)?) l/min", t)
    if m:
        v = numero(m.group(2))
        testo = ("max " if m.group(1) else "") + "%s l/min" % it(v)
        at["portata"] = F(testo, "descrizione", round(v * 0.06, 4), "m³/h")
        mg = re.search(r"(\d+(?:,\d+)?) gpm\s*/?\s*", t)
        gpm = " (%s gpm)" % mg.group(1) if mg else ""
        if mg:
            t = t[:mg.start()] + t[mg.end():]
            t = re.sub(r"-\s*(?=\(|$)", " ", t)
        t = re.sub(r"(?:max )?\d+(?:,\d+)? l/min", testo + gpm, t, count=1)
        t = re.sub(r"(m\d+(?:,\d+)?x1)-\s*", r"\1 ", t, flags=re.I)

    # --- lunghezza ----------------------------------------------------------------------------------------------
    m = re.search(r"\bl\.(\d+)(?:÷(\d+))?(?:mm)?(?![\d/])", t)
    if m and not gamma.startswith("Power-jet"):
        testo = m.group(1) + ("÷" + m.group(2) if m.group(2) else "") + " mm"
        at["lunghezza"] = F(testo, "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + "lunghezza " + testo + t[m.end():]
    m = re.search(r"(?<![\w.])(\d+)\s?cm\b", t)
    if m:
        at["lunghezza"] = F("%s cm" % m.group(1), "descrizione", float(m.group(1)) * 10, "mm")
        t = t[:m.start()] + "lunghezza %s cm" % m.group(1) + t[m.end():]

    # --- DN, diametro, dimensioni ---------------------------------------------------------------------------------
    m = re.search(r"\bdn(\d+)\b", t)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        t = t[:m.start()] + "DN" + m.group(1) + t[m.end():]
    m = re.search(r"ø(\d+(?:,\d+)?)mm\b", t)
    if m:
        v = numero(m.group(1))
        at["diametro"] = F("%s mm" % it(v), "descrizione", v, "mm")
        t = t[:m.start()] + "Ø%s mm" % it(v) + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?)x(\d+(?:,\d+)?)(?:x(\d+(?:,\d+)?))?mm\b", t)
    if m:
        testo = " x ".join(_mm(g) for g in m.groups() if g) + " mm"
        at["dimensioni"] = F(testo, "descrizione")
        t = t[:m.start()] + testo + t[m.end():]

    # --- confezione ---------------------------------------------------------------------------------------------
    m = re.match(r"sacchetto (\d+) (guarnizioni|rosoni) ", t)
    if m:
        conf = "sacchetto da %s pezzi" % m.group(1)
        t = {"guarnizioni": "guarnizione ", "rosoni": "rosone "}[m.group(2)] + t[m.end():]
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = t + ", " + conf
    m = re.search(r"\bsacchetto (\d+) pezzi\b", t)
    if m:
        conf = "sacchetto da %s pezzi" % m.group(1)
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = (t[:m.start()] + t[m.end():]).strip() + ", " + conf
    m = re.search(r"\bblister (?:con scatola da|da) (\d+) pezz[oi]\b", t)
    if m:                                             # in fondo, dopo il colore
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(1)), "pz")
        t = (t[:m.start()] + t[m.end():]).strip(" ,") + ", " + m.group(0)
    m = re.search(r"\(?(\d+) pezzi\)?$", t)
    if m and "confezione" not in at:
        conf = "%s pezzi" % m.group(1)
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = t[:m.start()].rstrip(" ,") + ", " + conf
    if conf == "blister" and "confezione" not in at:
        at["confezione"] = F("blister", "descrizione")
        t = t + ", blister"

    # --- materiale, finitura, colore, guarnizione, fluidi -------------------------------------------------------------
    for rx, mat, testo in [(r"\bacciaio zincato\b", "acciaio", "in acciaio zincato"),
                           (r"\balluminio per gas\b", "alluminio", "in alluminio per gas"),
                           (r"\bnbr per gas\b", "NBR", "in NBR per gas"),
                           (r"(Ø1/2\") epdm\b", "EPDM", r"in EPDM \1"),
                           (r"\besagonale inox\b", "acciaio inox", "esagonale in acciaio inox"),
                           (r"\bgomma per\b", "gomma", "in gomma per"),
                           (r"\bplastica (?=ross|grig|verd|giall|blu)", "plastica", "in plastica ")]:
        if re.search(rx, t):
            at["materiale"] = F(mat, "descrizione")
            t = re.sub(rx, testo, t)
            break
    if "acciaio zincato" in t:
        at["finitura"] = F("zincato", "descrizione")
    for fin in ("cromato", "nichelato"):
        if re.search(r"\b%s\b" % fin, t):
            at["finitura"] = F(fin, "descrizione")
    m = COLORI.search(t)
    if m:
        col = " ".join(MASCHILE.get(x, x) for x in m.groups() if x)
        at["colore"] = F(col, "descrizione")
    if "con anello ptfe" in t:
        at["guarnizione"] = F("anello PTFE", "descrizione")
    if re.search(r"\bper gas\b", t):
        at["fluidi"] = F("gas", "descrizione")
    elif riga and (riga.get("linea") or "").lower().endswith("gasolio"):
        at["fluidi"] = F("gasolio", "descrizione")

    # --- nome ---------------------------------------------------------------------------------------------------
    if gamma.startswith("Chromalux Zero"):           # «Nero Flessibile Ø1/2" 150cm»: il colore prima del tipo
        mz = re.match(r"(nero|silver grey|silver steel) (flessibile)\b", t)
        if mz:
            t = mz.group(2) + " " + mz.group(1) + t[mz.end():]
    t = re.sub(r"\bm(\d)", r"M\1", t)
    t = re.sub(r"ø(m(?=\d))?", lambda x: "Ø" + ("M" if x.group(1) else ""), t)
    t = re.sub(r"\bl\.(\d)", r"L.\1", t)
    t = re.sub(r"(\d)mm\b", r"\1 mm", t)
    t = " ".join(MAIUSCOLE.get(w, w) for w in t.split(" "))
    t = re.sub(r"\s{2,}", " ", t)
    t = re.sub(r"\s+,", ",", t).strip(" ,")
    nome = t[:1].upper() + t[1:]
    if gamma:
        at["tipo_base"] = F(gamma, "descrizione")
        nome += ", " + gamma
    return nome, neoperl_fonti.integra(cod, gamma, nome, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMB_LOC = []        # frasi trovate da analizza per l'articolo in corso
AMBIGUI = [
    (r"(Ø(?:M?\d+/1t?mok|\d+mdb|M15/1|M15x1)\S*)",
     "Attacco «%s» non in pollici e non spiegato (filetto M10x1/M8x1/M15x1? tubo Ø10 mm?): nessun attacco, lasciato nel nome"),
    (r"\b(L\.\d+/\d+)", "«%s»: due lunghezze con la barra (minima/massima dell'estensibile? due misure?): lasciato nel nome, "
                        "nessuna lunghezza"),
    (r", (AVC-I \d+)$", "Il numero dopo AVC-I («%s») non e' spiegato: forse il diametro nominale (la scheda AVC dice «nominal "
                        "diameter 13 to 75»), ma non e' scritto come DN: lasciato nella gamma, nessun Ø/DN"),
    (lambda c, n, at: "portata" not in at and re.search(r"\d gpm", n) and "si",
     "Portata scritta solo in gpm (galloni US): non convertita, nessuna portata, lasciata nel nome"),
    (r"plastica Supreme", "«plastica Supreme»: non si capisce se e' il materiale dell'aeratore o il nome del flessibile: lasciato nel "
                          "nome, nessun materiale"),
    (r", TAM$", "TAM: il catalogo lo mette nella Linea «Gas», la scheda Parigi dice «for connection between water network and wall "
                "boilers»: nessun fluido inserito"),
    (r", Cascade SCL$", "«Cascade SCL»: forse refuso di «Cascade SLC», lasciato com'e'"),
    (r"^(Pulisci tubi L\.\d+)", "«%s» senza unita' (mm? cm?): nessuna lunghezza, lasciata nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
