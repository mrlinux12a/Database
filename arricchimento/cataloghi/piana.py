# -*- coding: utf-8 -*-
"""Catalogo "Piana" (Piana s.n.c. di Paolo Piana, Gozzano NO). 646 articoli di minuteria idrosanitaria in ottone:
aeratori, rompigetto, doccette e cannucce, canne universali; curvette sottolavabo e di raccordo; rubinetti sottolavabo (a sfera,
a vitone, con/senza filtro), combinati per lavatrice, per lavatrice, per cassetta WC; raccordi per scaldacqua; canotti, tubi a
gomito e a squadra, rosoni e piastre, prolunghe retrogruppo ed eccentrici; raccorderia gialla e cromata; tubetti, squadrette e
rotoli in rame; flessibili inox DN8/DN10/DN13 e antivibranti; prese acqua, tappi copriforo, pilette, sifoni, accessori.

Come si legge la descrizione (regole su testo minuscolo, poi `frase`):
  * attacchi in pollici scritti senza «"» (3/8, 1/2, 1"1/4, 1 1/4) -> «Ø3/8"», «Ø1.1/4"» come negli altri cataloghi; piu' lati
    con «x»: «Ø1/2"x3/8"»; il Ø di tubo dopo il pollice («1/2 Ø10») va nello stesso gruppo «Ø1/2"x10» (attacco 1/2", diametro
    10 mm). Maschio/femmina: coppia «M/f», «F/f», «M/m/f» o una lettera per lato («3/8m X 1/2f») -> maschio_femmina in parole
    («maschio/femmina») SOLO se tutti i lati hanno la lettera; se no le lettere restano nel gruppo («Ø1/2"Mx10»).
  * filetti metrici fini degli aeratori «24x1 M», «22x1 F», «16x1», «M10x1» -> attacco «M24x1» (unita' «M», come Neoperl): il
    sito dice «filetto maschio 24x1», «femmina M22x1»; la lettera dopo = maschio/femmina.
  * «Mm.150», «Mm 70», «40 Mm», «H.MM.20» -> lunghezza in mm; «20 Cm» -> lunghezza in cm; «Mt.5» -> 5 m; «15x25 Cm»,
    «200x300 Mm» -> dimensioni. Negli ECCENTRICI il numero in mm («38 Mm», «10 Mm») non si sa se e' la lunghezza o
    l'eccentricita': lasciato nel nome (AMBIGUE). «H.10», «H. 5», «D.16», «D.65», «6.2 X 6.2», «15x11x1,5» senza unita':
    lasciati nel nome (AMBIGUE, regole comuni).
  * Dn10 -> DN; «(conf.10 Pz)» -> confezione; «Passaggio 5 L/min», «Port. Costante 9 L/min» -> portata («Passaggio» scritto
    «portata costante» come le sorelle: il codice 0101C… e' l'Art. 0101 C del sito, «a portata ridotta costante»);
    «4 Vie», «Tre Vie» -> vie.
  * Cromato/Crom./Cr. -> finitura cromato; Nichel. -> nichelato; Grezzo/Grezza -> grezzo; Giallo (canotti grezzi TR) -> giallo;
    Giallo Sabb(iato) -> giallo sabbiato; Sabbiato; Sabb. Cromato -> sabbiato cromato; Vernic. Bianco -> verniciato + bianco.
    Ott./Ottone/Ot. -> materiale ottone; Rame -> rame; Inox (rosoni, flessibili, filtro) -> acciaio inox; Pvc, Abs, Nbr.
  * «Man. Ott.» = maniglia in ottone, «Man. 3p Zama/Abs» = maniglia a tre punte in zama/ABS (il sito: «Maniglia a tre punte per
    rubinetto lavatrice») -> comando, come la «leva in alluminio» di Effebi (il materiale e' della maniglia, non del rubinetto).
  * Il tipo non scritto si prende dalla Serie del CSV (VUOLE_RIGA): «Rubinetto A Sfera …» nella Serie «Rubinetti Sottolavabo» ->
    «Rubinetto sottolavabo a sfera …»; «Rubinetto Cassetta» -> «Rubinetto per cassetta WC»; «Rub. Combinato» -> «Rubinetto
    combinato sottolavabo e per lavatrice»; «Tappo …» nella Serie Pilette -> «Tappo per piletta». Per le CURVETTE la Serie e'
    mista: «sottolavabo» (Art. 0150/0160/0162/0167/0172) o «di raccordo» (Art. 0174/0175/0180/0182) come le chiama il sito.
  * Abbreviazioni sciolte: c/ = con, s/ = senza, Esag. = esagonale, Stamp. = stampata, Snod. = snodato, Allung. = allungabile,
    Prol./Prolung. = prolungato (sito: «Niples prolungato», «Eccentrico prolungato»), Cal. = calotta, Cal.svizz. = calotta
    svizzera, Front. = frontale, Retrogr. = retrogruppo, Distanz. = distanziatore, Orizz. = orizzontale, Valv. Non Rit. =
    valvola di non ritorno, Aerat. = aeratore, Riduz. = riduzione, Port. = portata, Inc. = per incasso (sito), Scald. =
    scaldacqua, Telesc. = telescopico, Fiss./Fissagg. = fissaggio, Giunz. = giunzione, Racc. = raccordo, Guarn. = guarnizione,
    Antif. = antifurto, Plast. = in plastica, Scar. = scarico, Rett. = rettangolare, Minim. = minimalista, Eccentr. Filett. =
    eccentrico, foro filettato, Univ. = universale, Bomb. = bombato, T/filetto = tutto filetto, C/t.p./S/t.p. = con/senza
    troppo pieno, S. Rapid = Simple Rapid (sito: «chiusura SIMPLE RAPID»), Eco = tipo economico (sito «TIPO ECONOMICO»).
    Descrizioni scritte tutte in maiuscolo o troncate: `FIX` (solo testo della descrizione, troncamenti ricomposti).

Dati dal sito (origine `sito`, fonte = pagina): `piana_fonti.py` collega il codice all'«Art.» delle pagine HTML
www.pianagozzano.it (il codice fornitore comincia con il numero d'articolo: 0070C2620CR = Art. 0070 C, 0350B400CR = Art.
0350 B). Vedi il docstring di piana_fonti.py.
"""
import re

from ..comuni import F, it, numero
from . import piana_fonti

VUOLE_RIGA = True

FIX = {   # descrizioni in maiuscolo / troncate, riscritte con il solo testo del catalogo
    "0350B40ECR": "Rubinetto sottolavabo a sfera senza snodo 1/2 X 10 dado basso",          # «RUB.SOTTOLAV.SFERA S/SNODO 1/2X10 DADO B ASSO»
    "0350S40ECR": "Rubinetto sottolavabo a sfera con filtro con leva dado alto",            # «… C/LEVA DADO A LTO» (Serie sottolavabo)
    "0414S400CR": "Rubinetto sottolavabo con vitone e filtro",                              # «RUBIN.SOTTOLAV.C/VITONE-FILTRO»
    "0414B400CR": "Rubinetto sottolavabo a vite con filtro 1/2 X 10 cromato",               # «Rubinetto Vite Con Filtro 1/2" X 10 Cr.»
    "0417B400CR": "Rubinetto sottolavabo con snodo 1/2 - 10",                              # «Rub.sottolavabo C/snodo 1/2" - 10»
    "20020400CR": "Rubinetto sottolavabo con filtro 1/2 Ø10 cromato",                       # «Rubinetto Sott.c/filtro 1/2 Ø10 Cromato»
    "007604060CR": "Canotto telescopico doppio Ø40 60 mm cromato",                          # «CANOTTO TELESC.DOPPIO 40 MM.60 CROMATO»
    "06220400CR": "Rosone 70 foro filettato 1/2 ottone cromato",                            # «ROSONE 70 FORO FILETTATO 1/2 OTT. CROMAT O»
    "00514020TR": "Prolunga 1/2 M/f 20 mm ottone grezzo",                                   # «PROLUNGA 1/2 M/F H.MM.20 OTTONE GREZZO»
    "0050B360CR": "Prolunga 3/8 F Ø10 60 mm cromata",                                       # «PROLUNGA 3/8 F 10 H.MM.60 CROMATA»
    "0093FF44050": "Flessibile inox Dn10 1/2 F/f 50 cm",                                    # «FLESSIBILE INOX DN10 1/2 F/F CM.50»
    "0095MK44050": "Flessibile inox Dn13 gigante con curva 1/2 M/f 50 cm",                  # «FLESSIBILE INOX DN13 GIGANTE C/CURVA …»
    "0107000100": "Interno per aeratore M24x1 maschio / M22x1 femmina (conf.10 Pz)",       # «Interno Per Aeratore 24x1m-22x1f»
    "04400C60TR": "Portagomma 2.1/2 M Ø60 ottone",                                          # «Portagomma Maschio 2"1/2 Ø60 Ottone»
}
# unita' / misure prese dalle sorelle: frase di ambiguita' per il codice
DA_SORELLE = {
    "007604060CR": "«40» scritto senza Ø: preso come Ø40 come le sorelle Ø26/Ø30/Ø32 (e il codice 0076 040 60), da controllare",
    "0050B360CR": "«10» scritto senza Ø: preso come Ø10 come la sorella 0050B340CR («Prolunga 3/8 F Ø10 40 Mm»), da controllare",
}
CURVETTE = {"0150": "sottolavabo", "0160": "sottolavabo", "0162": "sottolavabo", "0167": "sottolavabo",
            "0172": "sottolavabo", "0174": "di raccordo", "0175": "di raccordo", "0180": "di raccordo", "0182": "di raccordo"}

ABBREV = [   # (regex sul testo minuscolo, sostituzione) nell'ordine
    (r"\brub\.\s*", "rubinetto "), (r"\brubin\.\s*", "rubinetto "),
    (r"\bc/t\.p\.", "con troppo pieno"), (r"\bs/t\.p\.", "senza troppo pieno"), (r"\bt/filetto\b", "tutto filetto"),
    (r"\bs\. rapid\b", "Simple Rapid"),
    (r"\bman\.\s*ott\.", "@MAN_OTT@"), (r"\bman\.\s*3p\s*zama\b", "@MAN_ZAMA@"), (r"\bman\.\s*3p\s*abs\b", "@MAN_ABS@"),
    (r"\bc/valv\.\s*non rit\.", "con valvola di non ritorno"),
    (r"\bc/cal\.\s*conica\b", "con calotta conica"), (r"\bc/cal\.conica\b", "con calotta conica"),
    (r"\bc/cal\.\s*e rosone\b", "con calotta e rosone"), (r"\bc/cal\.\s*bassa\b", "con calotta bassa"),
    (r"\bc/cal\.", "con calotta"),
    (r"\bcal\.\s*alta\b", "calotta alta"), (r"\bcal\.\s*bassa\b", "calotta bassa"), (r"\bcal\.\s*svizz\.", "calotta svizzera"),
    (r"\bcal\.\s*plast\.\s*ott\.", "e calotta in plastica, ottone"), (r"\bcal\.\s*plast\.", "e calotta in plastica"),
    (r"\bc/aerat\.-", "con aeratore, "), (r"\bc/aerat\.", "con aeratore"), (r"\bc/riduz\.", "con riduzione"),
    (r"\bc/distanz\.", "con distanziatore"), (r"\bc/portag\.", "con portagomma"), (r"\bc/racc\.\s*prol\.", "con raccordo prolungato"),
    (r"\bc/racc\.", "con raccordo"), (r"\bc/guarn\.", "con guarnizione"), (r"\bc/", "con "), (r"\bs/", "senza "),
    (r"\bport\.\s*costante\b", "portata costante"), (r"\bpassaggio (?=\d)", "portata costante "),   # sito Art. 0101 C «a portata ridotta costante»
    (r"\btappo x rubinetti\b", "tappo per rubinetti"),
    (r"\besag\.\s*", "esagonale "), (r"\bstamp\.", "stampata"), (r"\bsnod\.", "snodato"), (r"\ballung\.", "allungabile"),
    (r"\bprolung\.", "prolungato"), (r"\bprol\.", "prolungato"), (r"\bcon cal\.", "con calotta"), (r"\bcon or\b", "con O-ring"),
    (r"\braccordo giunzione\b", "raccordo di giunzione"), (r"\ba y\b", "a Y"), (r"\bcrom$", "@CROM@"),
    (r"\bplast\. ott\.", "plastica, ottone"),(r"\bfront\.", "frontale"), (r"\bretrogr\.", "per retrogruppo"),
    (r"\borizz\.", "orizzontale"), (r"\binc\.", "per incasso"), (r"\bincasso\b(?<!per incasso)", "per incasso"),
    (r"\bscald\.", "scaldacqua"), (r"\btelesc\.", "telescopico "), (r"\bfiss\.\s*", "di fissaggio "),
    (r"\bfissagg\.", "di fissaggio"), (r"\bgiunz\.", "giunzione"), (r"\bracc\.", "raccordo "), (r"\bantif\.", "antifurto"),
    (r"\bscar\.\s*libero\b", "scarico libero"), (r"\brett\.", "rettangolare"), (r"\bminim\.\s*lusso\b", "minimalista tipo lusso"),
    (r"\beccentr\.\s*filett\.", "eccentrico, foro filettato"), (r"\buniv\.", "modello universale"), (r"\bbomb\.", "bombato"),
    (r"\bvernic\.", "verniciato"), (r"\bsabb\.", "sabbiato"), (r"\bnichel\.", "nichelato"), (r"\bott\.\s*", "ottone "),
    (r"\bot\.\s*", "ottone "), (r"\bcrom\.", "@CROM@"), (r"\bcr\.$", "@CROM@"), (r"\bcromat[oa]\b", "@CROM@"),
    (r"\bh\.mm\.\s*(\d+)", r"\1 mm"), (r"\bmm\.\s*(\d+)", r"\1 mm"), (r"\bmm\s+(\d+)", r"\1 mm"), (r"\bcm\.\s*(\d+)", r"\1 cm"),
    (r"\bmt\.\s*(\d+)", r"lunghezza \1 m"),
    (r"\beco\b", "tipo economico"), (r"\bcon marchio\b", "con marchio"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]
FEMM = {"curvetta", "prolunga", "riduzione", "ghiera", "calotta", "canna", "squadretta", "cannuccia", "doccetta", "barra",
        "piastra", "piletta", "presa", "vite", "guarnizione", "maniglia"}

POL = r'\d\.\d/\d"|\d/\d"|\d"'
MET = r"m?\d\dx1(?![\d,])"
TUB = r"ø\s?\d+(?:,\d+)?"
LATO = r"(?:(%s)|(%s)|(%s))(?:\s?([mf])(?![a-z/]))?" % (POL, MET, TUB)
GRUPPO = re.compile(r"(?<![\w.,/])%s(?:(?:\s*x\s*|\s+(?=ø))%s)*(?:\s+([mf](?:/[mf]){1,2})\b)?" % (LATO, LATO))
_LATO = re.compile(LATO)
MF = {"m": "maschio", "f": "femmina"}


def _poll(t):
    """'3/4"' -> 0.75, '1.1/4"' -> 1.25, '1"' -> 1.0"""
    t = t.rstrip('"')
    intero, fraz = (t.split(".", 1) if "." in t else ("", t))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _serie(riga):
    return re.sub(r"^\d+\s*", "", (riga or {}).get("serie") or "").lower()


def analizza(cod, descr, riga=None):
    at = {}
    amb = []
    t = FIX.get(cod, descr)
    t = " ".join(t.split()).lower()
    # pollici: 1"1/4 -> 1.1/4", 1 1/4 -> 1.1/4", 3/8 -> 3/8"
    t = re.sub(r'(\d)"\s?(\d/\d)', r'\1.\2"', t)
    t = re.sub(r"(?<![\w./])(\d) (\d/\d)(?![\d\"])", r'\1.\2"', t)      # «1 1/4», non «Dn8 3/8»
    t = re.sub(r"(?<=[a-z])\.(?=\d)", ". ", t)                             # «Esag.3/8», «Fiss.1/2f»
    t = re.sub(r"\b(\d/\d)m prol\. x ø(\d+)", r"\1m x ø\2 prolungato", t)   # flessibile «1/2m Prol. X Ø10» (sito: maschio prolungato)
    t = re.sub(r'(?<![\d./])(\d/\d)(?![\d"])', r'\1"', t)
    t = re.sub(r'(?<![\d./])(\d\.\d/\d)(?![\d"])', r'\1"', t)
    t = re.sub(r"\bø\s+(\d)", r"ø\1", t)
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = re.sub(r"\(conf\.\s*(\d+) pz\)", r"@CONF\1@", t)

    # --- comando (maniglia): il materiale e' della maniglia ---------------------------------------------------------
    for seg, val in (("@MAN_OTT@", "maniglia in ottone"), ("@MAN_ZAMA@", "maniglia a tre punte in zama"),
                     ("@MAN_ABS@", "maniglia a tre punte in ABS")):
        if seg in t:
            at["comando"] = F(val, "descrizione")
            t = t.replace(seg, "").strip() + " " + "@COM@"

    # --- attacchi -------------------------------------------------------------------------------------------------
    poll, metr, tubi = [], [], []
    mf_tutti = []

    def _gruppo(m):
        testo = m.group(0)
        lati = []
        for x in _LATO.finditer(testo):
            if x.group(0).strip():
                lati.append(x)
        coppia = m.group(m.lastindex) if m.group(0).rstrip().endswith(tuple("mf")) and re.search(r"\s[mf](?:/[mf]){1,2}$", testo) else None
        segni = [x.group(4) for x in lati]
        pezzi = []
        for x in lati:
            if x.group(1):
                poll.append(x.group(1))
                pezzi.append(("P", x.group(1), x.group(4)))
            elif x.group(2):
                v = x.group(2).lstrip("m")
                metr.append("M" + v)
                pezzi.append(("M", "M" + v, x.group(4)))
            else:
                v = x.group(3).replace("ø", "").strip()
                tubi.append(v)
                pezzi.append(("T", v, x.group(4)))
        if coppia:
            mf = "/".join(MF[s] for s in coppia.split("/"))
        elif all(segni) and segni:
            mf = "/".join(MF[s] for s in segni)
        else:
            mf = None
        if mf and mf_tutti and len(pezzi) == 1 and pezzi[0][0] == "P":
            mf = None                    # secondo gruppo «… 1/2 F» (prolunga 0063F): lettera nel gruppo, maschio_femmina del primo
        if mf:
            mf_tutti.append(mf)
        lettere = not mf
        r, dopo = "", []
        for i, (tipo, v, s) in enumerate(pezzi):
            if tipo == "M":
                pezzo = v
                if lettere and s:
                    dopo.append(MF[s])
            else:
                pezzo = ("Ø" if i == 0 or pezzi[i - 1][0] == "M" else "") + v + ((s or "").upper() if lettere else "")
            r = pezzo if i == 0 else r + "x" + pezzo
        return r + "".join(" " + d for d in dopo) + ((" " + mf) if mf else "")

    t = GRUPPO.sub(_gruppo, t)
    t = t.replace("Ø", "@D@")      # proteggi da lower()
    if poll:
        at["attacco"] = F(" x ".join(poll + [m for m in metr]) if metr else " x ".join(poll), "descrizione", _poll(poll[0]), '"')
    elif metr:
        at["attacco"] = F(" x ".join(metr), "descrizione", numero(metr[0][1:3]), "M")
    if tubi and cod != "08530000CR":                      # «Ø60x48 H.31» del distanziale: non si sa che cosa misura
        v = [numero(x) for x in tubi]
        testo = " x ".join(it(x) for x in v) + " mm"
        at["diametro"] = F(testo, "descrizione", v[0], "mm")
    if mf_tutti:
        at["maschio_femmina"] = F(mf_tutti[0], "descrizione")

    # --- lunghezze, dimensioni, DN, portata, confezione ---------------------------------------------------------------
    m = re.search(r"\b(\d+(?:,\d+)?)\s?x\s?(\d+(?:,\d+)?)\s?(mm|cm)\b", t)
    if m:
        testo = "%s x %s %s" % (m.group(1), m.group(2), m.group(3))
        at["dimensioni"] = F(testo, "descrizione")
        t = t[:m.start()] + testo + t[m.end():]
    eccentrico = t.startswith("eccentrico")
    m = re.search(r"(?<![\dx,.])(\d+) (mm|cm)\b", t)
    if m and "dimensioni" not in at or (m and m.start() > (re.search(r"\d+ x \d+ (?:mm|cm)", t) or m).end()):
        if eccentrico:
            amb.append("«%s %s» dell'eccentrico: lunghezza o eccentricita'? Nessun attributo, lasciato nel nome" % (m.group(1), m.group(2)))
        else:
            n = float(m.group(1))
            at["lunghezza"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione", n * (10 if m.group(2) == "cm" else 1), "mm")
            t = t[:m.start()] + "lunghezza %s %s" % (m.group(1), m.group(2)) + t[m.end():]
    m = re.search(r"\blunghezza (\d+) m\b", t)
    if m:
        at["lunghezza"] = F("%s m" % m.group(1), "descrizione", float(m.group(1)) * 1000, "mm")
    m = re.search(r"\bdn\s?(\d+)\b", t)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        t = t[:m.start()] + "@DN" + m.group(1) + "@" + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?) l/min\b", t)
    if m:
        v = numero(m.group(1))
        at["portata"] = F("%s l/min" % it(v), "descrizione", round(v * 0.06, 4), "m³/h")
    t = re.sub(r"\btre vie\b", "3 vie", t)
    m = re.search(r"\b(\d) vie\b", t)
    if m:
        at["vie"] = F(m.group(1), "descrizione", float(m.group(1)))          # come la maggior parte dei cataloghi: «3»
    m = re.search(r"@CONF(\d+)@", t)
    if m:
        conf = "confezione da %s pezzi" % m.group(1)
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = t[:m.start()].rstrip() + ", " + conf + t[m.end():]

    # --- materiale, finitura, colore -------------------------------------------------------------------------------
    for rx, mat in [(r"\bottone\b", "ottone"), (r"\brame\b", "rame"), (r"\binox\b", "acciaio inox"), (r"\bpvc\b", "PVC"),
                    (r"\babs\b", "ABS"), (r"\bnbr\b", "NBR")]:
        if re.search(rx, t):
            at["materiale"] = F(mat, "descrizione")
            if mat in ("ottone", "rame"):
                t = re.sub(r"\b(?:in )?%s\b" % mat, "in " + mat, t, count=1)
            elif mat == "acciaio inox":
                t = re.sub(r"\binox\b", "in acciaio inox", t, count=1)
            else:
                t = re.sub(r"\b%s\b" % mat.lower(), "in " + mat, t, count=1)
            break
    fin = None
    if re.search(r"\bgiallo sabbiato\b", t):
        fin = "giallo sabbiato"
    elif re.search(r"\bsabbiato @CROM@", t):
        fin = "sabbiato cromato"
    elif "@CROM@" in t:
        fin = "cromato"
    elif re.search(r"\bnichelato\b", t):
        fin = "nichelato"
    elif re.search(r"\bgrezz[oa]\b", t):
        fin = "grezzo"
    elif re.search(r"\bsabbiato\b", t):
        fin = "sabbiato"
    elif re.search(r"\bverniciato\b", t):
        fin = "verniciato"
    elif re.search(r"\bgiallo$", t):
        fin = "giallo"
    if fin:
        at["finitura"] = F(fin, "descrizione")
    m = re.search(r"\b(bianco|nero)$", t)
    if m:
        at["colore"] = F(m.group(1), "descrizione")

    # --- tipo dalla Serie, gamma «Simple Rapid» ---------------------------------------------------------------------------
    serie = _serie(riga)
    prima = t.split(" ", 1)[0]
    if prima == "rubinetto":
        if t.startswith("rubinetto combinato"):
            t = t.replace("rubinetto combinato", "rubinetto combinato per sottolavabo e lavatrice", 1)
        elif t.startswith("rubinetto cassetta"):
            t = t.replace("rubinetto cassetta", "rubinetto per cassetta WC", 1)
        elif t.startswith("rubinetto lavatrice"):
            t = t.replace("rubinetto lavatrice", "rubinetto per lavatrice", 1)
        elif "sottolavabo" in serie and "sottolavabo" not in t and "per lavatrice" not in serie or (
                "rubinetti e curvette" in serie and "sottolavabo" not in t):
            t = t.replace("rubinetto", "rubinetto sottolavabo", 1)
    if re.match(r"completo (?:per )?cassetta\b", t):
        t = re.sub(r"^completo (?:per )?cassetta\b", "completo per cassetta WC", t)
    if prima == "tappo" and "pilette" in serie:
        t = t.replace("tappo", "tappo per piletta", 1)
    if prima == "curvetta" and cod[:4] in CURVETTE:
        t = re.sub(r"^curvetta (?:in rame )?", lambda x: x.group(0).rstrip() + " " + CURVETTE[cod[:4]] + " ", t, count=1)
        t = re.sub(r"^curvetta in rame (sottolavabo|di raccordo) ", r"curvetta \1 in rame ", t)
    m = re.match(r"canna (s|u|j)\b ?(?:attacco )?", t)
    if m:
        t = "canna tipo %s " % m.group(1).upper() + t[m.end():]
    t = re.sub(r"\battacco (?=@D@|M\d)", "", t)
    t = re.sub(r"^rosone (70) foro", r"rosone @D@\1 foro", t)    # sito: «Rosone diametro 70 con foro filettato» (Art. 0622)
    t = re.sub(r"^sifone a esse\b", "sifone a S", t)
    if t.startswith("piletta"):                                  # sito: «tappo quadro bombato», «tappo tondo bombato»
        t = re.sub(r"\b(quadro|tondo) bombato\b", r"tappo \1 bombato", t)
    t = re.sub(r"\b([hd])\.\s?(\d)", lambda x: x.group(1).upper() + "." + x.group(2), t)

    # --- nome ------------------------------------------------------------------------------------------------------
    femm = t.split(" ", 1)[0] in FEMM
    t = t.replace("@CROM@", "cromata" if femm else "cromato")
    t = t.replace("@COM@", ", " + at["comando"]["valore"] if "comando" in at else "")
    t = re.sub(r"@DN(\d+)@", r"DN\1", t)
    t = t.replace("@D@", "Ø")
    t = re.sub(r"\bm(\d\dx1)\b", r"M\1", t)
    t = re.sub(r"\bmodello universale\b", "modello universale", t)
    t = re.sub(r"\bwc\b", "WC", t)
    t = re.sub(r"\babs\b", "ABS", t).replace(" pvc", " PVC").replace(" nbr", " NBR")
    t = re.sub(r"\bsimple rapid\b", "Simple Rapid", t)
    t = re.sub(r"\btipo (s|u|j)\b", lambda x: "tipo " + x.group(1).upper(), t)
    t = re.sub(r"\s*,(?!\d)\s*", ", ", t)
    t = re.sub(r"\s{2,}", " ", t).strip(" ,-")
    nome = t[:1].upper() + t[1:]
    if cod in DA_SORELLE:
        amb.append(DA_SORELLE[cod])
    nome, at = piana_fonti.integra(cod, nome, at, amb)
    AMB_LOC[:] = amb
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMB_LOC = []        # frasi trovate da analizza per l'articolo in corso
AMBIGUI = [
    (r"\b(snodo 22/19)\b", "«22/19» dello snodo non spiegato (due diametri? due filetti?): lasciato nel nome"),
    (r"(1/2\" x 10|1/2\" - 10)", "«%s»: il 10 non ha ne' Ø ne' unita' (tubo Ø10 come le sorelle?): attacco 1/2\" inserito, "
                                           "il 10 lasciato nel nome"),
    (r"\b(NBR 60)\b", "«%s»: il 60 non e' spiegato (durezza Shore?): materiale NBR inserito, il 60 lasciato nel nome"),
    (r"\b(foro \d+,\d)\b", "«%s» del niples senza unita' (mm?): nessun attributo, lasciato nel nome"),
    (r"\b(450µm)", "Filtro «%s»: grado di filtrazione, nessun attributo (lasciato nel nome)"),
    (r"(Ø60x48)", "«%s H.31» del distanziale: Ø e altezza di che cosa, in che unita'? Nessun attributo, lasciato nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
