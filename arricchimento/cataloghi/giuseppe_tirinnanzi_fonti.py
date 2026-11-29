# -*- coding: utf-8 -*-
"""Dati dal sito www.tirinnanzi.com (Giuseppe Tirinnanzi S.p.A., marchio GTL) per il catalogo «Giuseppe Tirinnanzi».

Letti con fonti/scrape_tirinnanzi.py (solo pagine HTML; robots.txt non esiste; nessun PDF; i prezzi del sito NON sono salvati):
  * fonti/tirinnanzi_com/elenco.json: elenco dei prodotti per categoria, 10.830 righe «titolo | cod. | pezzi per confezione |
    unita' di misura | EAN 13». Il «cod.» e' lo STESSO codice fornitore del catalogo (3.303 codici su 3.314 trovati).
  * fonti/tirinnanzi_com/pagine.json: pagina prodotto /prodotto/<EAN> dei codici del catalogo, con la «Scheda Tecnica»:
    MISURE (Ø esterno = pollice e mm, Ø interno, spessore, «Per flange DN 32»...), MATERIALI E FINITURA, PESO
    («gr 0,6/pz (netto)»), ISTRUZIONI DI UTILIZ(ZO) (temperature).

Collegamento CODICE PER CODICE (origine `sito`, fonte = pagina prodotto). Cosa si usa:
  * EAN 13 -> `ean` (sempre, dall'elenco);
  * «Pezzi per confezione» > 1 con unita' PZ -> `confezione` «confezione da N pezzi» se la descrizione non la dice (se la dice
    con un altro numero: frase di ambiguita', vale la descrizione);
  * dalla SCHEDA solo se la scheda e' DAVVERO di quell'articolo: alcune schede del sito sono copiate da altri prodotti (la
    guarnizione per flange 102700GT50 ha «Diametro foro vaso mm.52, Diametro canotto mm.40», la guarnizione per bocchettoni
    102200GT11/2 ha «Filetto 1/2", Broccia mm.9x18»). Si usa la scheda se almeno UNA sua misura combacia con la descrizione
    (stesso pollice, stesso DN, stesso numero di mm) e nessuna la contraddice (altro pollice/DN, Ø o spessore diverso):
    altrimenti nessun dato della scheda e una frase di ambiguita'.
      - Ø esterno / Ø interno / Ø (mm) -> `diametro` («18,5 mm (esterno), 10 mm (interno)»); se il nome ha la stessa misura
        senza nome («Guarnizione fibra 19 mm») il nome la scrive «Ø19»;
        «Diametro foro mm.25» (rosoni, piastre) conta come Ø per il controllo e si scrive «25 mm (foro)»; gli altri Ø della
        scheda («Diametro sfera», «Gattinara diametro») servono solo al controllo;
      - «Per tubi diametro mm.8-12» (fascette) -> `diametro` «8÷12 mm (tubo)» se il nome ha «8-12» (scritto «Ø8÷12 mm»);
        un campo diverso dal nome («12-20» / sito 12-18) contraddice;
      - Altezza -> `altezza`; «Ø25x20h» del nome (scritto «H.20») diventa «altezza 20 mm» se il sito dice 20 mm;
      - Spessore -> `spessore` (se il nome ha «N mm» uguale, diventa «spessore N mm»);
      - MATERIALI E FINITURA -> `materiale` (solo se la descrizione non lo dice; parole note: gommatela, NBR/nitrilica, EPDM,
        silicone, PTFE, cuoio, fibra vulcanizzata, grafite, giuntura senza amianto, cartoncino, rame, alluminio, ottone…),
        «colore X» -> `colore` se la descrizione non lo dice;
      - PESO «gr 0,6/pz (netto)» -> `peso` (0,6 g);
      - ISTRUZIONI «Temperatura esercizio continuo 60°C» -> `temperatura`.
Non usati: «ALTERNATIVE» (codici simili), durezze Shore e dati chimici (densita', carico di rottura), testi d'uso generici.
"""
import json
import os
import re

from ..comuni import F, it, numero

URL = "https://www.tirinnanzi.com/prodotto/%s"
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonti", "tirinnanzi_com")
N = r"\d+(?:[.,]\d+)?"


def _carica():
    el, pag = {}, {}
    p = os.path.join(DIR, "elenco.json")
    if os.path.exists(p):
        for r in json.load(open(p, encoding="utf-8")):
            el.setdefault(r["codice"], r)
    p = os.path.join(DIR, "pagine.json")
    if os.path.exists(p):
        pag = json.load(open(p, encoding="utf-8"))
    return el, pag


ELENCO, PAGINE = _carica()


def campi(scheda):
    out, k = {}, None
    for r in scheda:
        if r.endswith(":") and r.upper() == r and re.search(r"[A-Z]", r):
            k = r[:-1].strip()
            out[k] = []
            continue
        if k:
            out[k].append(r)
    return out


def _num(s):
    return numero(s.replace(" ", ""))


def _pollice(s):
    """'1"1/4' / '1/2"' / '1"' -> '1.1/4"' ecc. (come nel nome)"""
    s = s.replace(" ", "")
    m = re.match(r'(\d)"(\d/\d)', s)
    if m:
        return '%s.%s"' % (m.group(1), m.group(2))
    m = re.match(r'(\d+/\d+)"?|(\d)"', s)
    if m:
        return (m.group(1) or m.group(2)) + '"'
    return None


def misure(righe):
    """-> dict con est, int, d, sp, pollici [..], dn [..], altri numeri [..]"""
    t = " | ".join(righe)
    tl = t.lower().replace("intermo", "interno").replace("intero", "interno").replace("est.", "esterno")
    out = {"pollici": [], "dn": [], "numeri": []}
    # (?![\d.,]) dopo il numero: senza, «mm.21x21» dava «2» (il numero si accorcia per evitare la «x»)
    m = re.search(r"diametro esterno\s*(?:(\d\"\d/\d|\d+/\d+\"|\d\")\s*)?=?\s*(?:mm\.?\s*)?(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)
    if m:
        out["est"] = _num(m.group(2))
        if m.group(1):
            out["pollici"].append(_pollice(m.group(1)))
    m = re.search(r"diametro interno\s*=?\s*(?:mm\.?\s*)?(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)
    if m:
        out["int"] = _num(m.group(1))
    m = re.search(r"diametro\s*(?:mm\.?\s*)(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)
    if m:
        out["d"] = _num(m.group(1))
    m = re.search(r"diametro foro\s*=?\s*(?:mm\.?\s*)?(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)
    if m:
        out["foro"] = _num(m.group(1))
    # tutti i Ø della scheda (anche «Diametro sfera», «Gattinara diametro»): servono solo per il controllo
    out["tutti_d"] = [_num(x) for x in re.findall(r"diametro[a-z ]*?\s*=?\s*(?:mm\.?\s*)(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)]
    m = re.search(r"spessore\s*=?\s*(?:mm\.?\s*)?(%s)(?![\d.,/\"-])(?!\s*micron)" % N, tl)
    if m:
        out["sp"] = _num(m.group(1))
    m = re.search(r"altezza\s*=?\s*(?:mm\.?\s*)(%s)(?![\d.,/\"-])(?!\s*x)" % N, tl)
    if m:
        out["alt"] = _num(m.group(1))
    m = re.search(r"per tubi diametro\s*(?:mm\.?\s*)(%s)\s?-\s?(%s)(?![\d.,])" % (N, N), tl)
    if m:                                       # fascette e collari: «Per tubi diametro mm.8-12»
        out["tubo"] = (_num(m.group(1)), _num(m.group(2)))
    for m in re.finditer(r"(\d\"\s?\d/\d|\d+/\d+\"|\d\")", t):
        p = _pollice(m.group(1))
        if p and p not in out["pollici"]:
            out["pollici"].append(p)
    out["dn"] = [int(x) for x in re.findall(r"\bdn\s?(\d+)", tl)]
    out["numeri"] = [_num(x) for x in re.findall(r"(?<![\d/\"])(%s)(?![\d/\"])" % N, re.sub(r"\d\"\s?\d/\d|\d+/\d+\"|\d\"", "", tl))]
    return out


MAT_SITO = [(r"giuntura (?:esente amianto|senza amianto)", "giuntura senza amianto"), (r"gommatela", "gommatela"),
            (r"\bnbr\b|nitrilica", "NBR"), (r"\bepdm\b", "EPDM"), (r"siliconica|silicone", "silicone"),
            (r"\bptfe\b", "PTFE"), (r"cuoio", "cuoio"), (r"fibra vulcanizzata", "fibra vulcanizzata"), (r"grafite", "grafite"),
            (r"giuntura (?:esente amianto|senza amianto)", "giuntura senza amianto"), (r"cartoncino", "cartoncino"),
            (r"^rame\b", "rame"), (r"^alluminio\b", "alluminio"), (r"^ottone\b", "ottone"), (r"^para\b", "para"),
            (r"gomma naturale", "gomma naturale"), (r"gomma sintetica", "gomma sintetica"), (r"^gomma\b", "gomma")]
# materiale della descrizione compatibile con quello del sito (stesso materiale detto in un altro modo)
COMPATIBILI = {("gomma", "NBR"), ("gomma", "EPDM"), ("gomma", "gomma naturale"), ("gomma", "gomma sintetica"),
               ("gomma", "silicone"), ("NBR", "gomma sintetica"), ("grafite espansa", "grafite"), ("carbografite", "grafite"),
               ("para", "gomma naturale"), ("gommatela", "gomma"), ("SBR", "gomma sintetica")}


def integra(cod, nome, at, amb):
    e = ELENCO.get(cod)
    if not e or not e.get("ean"):
        return nome, at
    fonte = URL % e["ean"]
    at["ean"] = F(e["ean"], "sito", None, None, fonte)
    try:
        pz = int(e.get("pezzi") or 0)
    except ValueError:
        pz = 0
    if e.get("um") == "PZ" and pz > 1:
        if "confezione" not in at:
            at["confezione"] = F("confezione da %d pezzi" % pz, "sito", float(pz), "pz", fonte)
        elif at["confezione"].get("num") and int(at["confezione"]["num"]) != pz:
            amb.append("Confezione: la descrizione dice %s, il sito %d pezzi per confezione: vale la descrizione"
                       % (at["confezione"]["valore"], pz))
    pag = PAGINE.get(e["ean"])
    if not pag:
        return nome, at
    c = campi(pag.get("scheda") or [])
    ms = misure(c.get("MISURE", []))
    # --- la scheda e' di questo articolo? --------------------------------------------------------------------------
    nl = nome.lower()
    att = at.get("attacco", {}).get("valore", "")
    poll_nome = re.findall(r'\d\.\d/\d+"|\d+/\d+"|\d"', att)
    dn_nome = int(at["dn"]["num"]) if "dn" in at else None
    num_nome = [numero(x) for x in re.findall(r"(?<![\d/\"])(%s)(?![\d/\"])" % N, re.sub(r'\d\.\d/\d+"|\d+/\d+"|\d"', "", nl))]
    pro, contro = 0, []
    if ms["pollici"] and poll_nome:              # «Diametro raccordo MF1/2"x3/4"» per la guarnizione da 3/4": basta un pollice uguale
        if set(ms["pollici"]) & set(poll_nome):
            pro += 1
        else:
            contro.append("pollice %s (descrizione %s)" % (", ".join(ms["pollici"]), ", ".join(poll_nome)))
    for d in ms["dn"]:
        if dn_nome is not None:
            if d == dn_nome:
                pro += 1
            else:
                contro.append("DN%d (descrizione DN%d)" % (d, dn_nome))
    if "diametro" in at and at["diametro"].get("num") is not None and "(" not in at["diametro"]["valore"]:
        dv = at["diametro"]["num"]
        principali = [x for x in (ms.get("est"), ms.get("d"), ms.get("foro")) if x is not None]
        tutti = set(ms["tutti_d"]) | set(principali) | ({ms["int"]} if ms.get("int") is not None else set())
        if dv in tutti or (tutti and dv in ms["numeri"]):   # «Diametro mm.80x52» per «Ø80x52»
            pro += 1
        elif principali:
            contro.append("Ø %s mm (descrizione Ø%s)" % (it(principali[0]), it(dv)))
    if ms.get("tubo") and "diametro" not in at:    # «Fascetta stringitubo 12-20», sito «Per tubi diametro mm.12-18»
        r_nome = re.search(r"(?<![\w,.])(\d+)-(\d+)(?![\d,])", nome)
        if r_nome:
            if (numero(r_nome.group(1)), numero(r_nome.group(2))) == ms["tubo"]:
                pro += 1
            else:
                contro.append("per tubi Ø %s-%s mm (descrizione %s)" % (it(ms["tubo"][0]), it(ms["tubo"][1]), r_nome.group(0)))
    h_nome = re.search(r"\bH\.(%s)(?![\d,])" % N, nome)
    if h_nome and ms.get("alt") is not None:
        if numero(h_nome.group(1)) == ms["alt"]:
            pro += 1
        else:
            contro.append("altezza %s mm (descrizione H.%s)" % (it(ms["alt"]), h_nome.group(1)))
    if "spessore" in at and ms.get("sp") is not None:
        if at["spessore"]["num"] == ms["sp"]:
            pro += 1
        else:
            contro.append("spessore %s mm (descrizione %s)" % (it(ms["sp"]), at["spessore"]["valore"]))
    for x in ms["numeri"]:
        if x >= 5 and x in num_nome:           # i numeri piccoli (1, 2, 3) sono dappertutto: non bastano a dire che e' lui
            pro += 1
    if contro:
        amb.append("Scheda del sito non usata: dice %s, diverso dalla descrizione" % "; ".join(contro))
        return nome, at
    if not pro:
        return nome, at                     # nessuna misura in comune: non si sa se la scheda e' di questo articolo
    # --- misure ------------------------------------------------------------------------------------------------------
    if "diametro" not in at:
        parti = []
        if ms.get("est") is not None:
            parti.append("%s mm (esterno)" % it(ms["est"]))
        elif ms.get("d") is not None:
            parti.append("%s mm" % it(ms["d"]))
        if ms.get("int") is not None:
            parti.append("%s mm (interno)" % it(ms["int"]))
        if ms.get("foro") is not None:
            parti.append("%s mm (foro)" % it(ms["foro"]))
        if parti:
            v = next(x for x in (ms.get("est"), ms.get("d"), ms.get("int"), ms.get("foro")) if x is not None)
            at["diametro"] = F(", ".join(parti), "sito", v, "mm", fonte)
            # la stessa misura scritta nel nome senza dire che cosa e' («Guarnizione fibra 19 mm») -> «Ø19»
            if (ms.get("int") is None or ms.get("est") is None and ms.get("d") is not None) and \
                    len(re.findall(r"\d mm\b", nome)) == 1:
                nome = re.sub(r"(?<![\d,x/-])(?<!x )(?:da )?%s mm\b(?!\s?x)" % re.escape(it(v)), "Ø%s" % it(v), nome, count=1)
    if ms.get("sp") is not None and "spessore" not in at:
        at["spessore"] = F("%s mm" % it(ms["sp"]), "sito", ms["sp"], "mm", fonte)
        nome = re.sub(r"(?<![\d,x/-])(?<!spessore )(?<!x )%s mm\b(?!\s?x)" % re.escape(it(ms["sp"])), "spessore %s mm" % it(ms["sp"]),
                      nome, count=1)
    if ms.get("tubo") and "diametro" not in at:
        a, b = ms["tubo"]
        mt = re.search(r"(?<![\w,.])%s-%s(?![\d,])" % (re.escape(it(a)), re.escape(it(b))), nome)
        if mt:                                  # «Fascetta stringitubo 8-12»: il sito dice che e' il Ø del tubo in mm
            at["diametro"] = F("%s÷%s mm (tubo)" % (it(a), it(b)), "sito", a, "mm", fonte)
            nome = nome[:mt.start()] + "Ø%s÷%s mm" % (it(a), it(b)) + nome[mt.end():]
    if ms.get("alt") is not None and "altezza" not in at and not re.match(r"nastro|rotolo", nome, re.I):
        at["altezza"] = F("%s mm" % it(ms["alt"]), "sito", ms["alt"], "mm", fonte)
        if h_nome:                              # «Rosone Ø32 H.10»: il sito dice l'unita' -> «altezza 10 mm»
            nome = nome[:h_nome.start()] + "altezza %s mm" % it(ms["alt"]) + nome[h_nome.end():]
    # --- materiale e colore ----------------------------------------------------------------------------------------
    mat = " | ".join(c.get("MATERIALI E FINITURA", []))
    if mat:
        ml = mat.lower()
        prima = ml.split(" | ")[0]                # la prima riga e' il materiale; le altre: colore, durezza, composizione
        val = next((v for rx, v in MAT_SITO if re.search(rx, prima)), None)
        if val and nome.lower().startswith(val.lower()):
            pass                                  # «Gommatela nera …»: il materiale e' il prodotto (il nomeV2 resterebbe vuoto)
        elif val:
            if "materiale" not in at:
                at["materiale"] = F(val, "sito", None, None, fonte)
            else:
                dv = at["materiale"]["valore"]
                if dv.lower() != val.lower() and (dv, val) not in COMPATIBILI and not (val in dv or dv in val):
                    amb.append("Materiale: la descrizione dice %s, il sito «%s»: vale la descrizione" % (dv, mat.split(" | ")[0]))
        mc = re.search(r"colore ([a-z]+(?:-[a-z]+)?)", ml) or re.search(r"\b(nero|nera|bianco|bianca|rosso|rossa|grigio|grigia|"
                                                                        r"verde|blu|trasparente)\b", ml)
        if mc and "colore" not in at:
            col = {"nera": "nero", "bianca": "bianco", "rossa": "rosso", "grigia": "grigio"}.get(mc.group(1), mc.group(1))
            at["colore"] = F(col, "sito", None, None, fonte)
    # --- peso, temperatura --------------------------------------------------------------------------------------------
    peso = " ".join(c.get("PESO", []))
    m = re.search(r"gr\.?\s*(%s)\s*/\s*pz" % N, peso.lower())
    if m and "peso" not in at:
        g = numero(m.group(1))
        at["peso"] = F("%s g" % it(g), "sito", g / 1000, "kg", fonte)
    ist = " ".join(c.get("ISTRUZIONI DI UTILIZ", []) + c.get("ISTRUZIONI DI UTILIZZO", []))
    m = re.search(r"temperatura (?:di )?esercizio continuo\s*(%s)\s*°\s*c" % N, ist.lower())
    if m and "temperatura" not in at:
        v = numero(m.group(1))
        at["temperatura"] = F("%s °C (esercizio continuo)" % it(v), "sito", v, "°C", fonte)
    return nome, at
