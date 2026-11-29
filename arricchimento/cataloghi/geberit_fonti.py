# -*- coding: utf-8 -*-
"""Dati del sito per il catalogo «Geberit»: pagine HTML del catalogo prodotti catalog.geberit.it (it-IT), lette con
fonti/scrape_geberit.py e ridotte ai codici del catalogo con fonti/genera_geberit_dati.py -> geberit_fonti_dati.py.

Il codice fornitore e' il NUMERO D'ARTICOLO Geberit: ogni pagina prodotto elenca i suoi articoli («No. art.») con EAN,
descrizione breve e attributi tecnici dell'articolo (d ø, L, H, B, T, s, PN, filetto G/R/Rp/M, colore/superficie,
denominazione del materiale, portata di scarico); la pagina ha poi i «Dati tecnici» del prodotto (materiale, temperatura
dell'acqua, grado di protezione, tensione, frequenza, potenza, lunghezza del cavo) e le «Destinazioni d'uso». Collegamento
ESATTO codice per codice (un codice che non e' su una pagina non prende nulla); origine `sito`, fonte = pagina prodotto.

Che cosa si usa (sempre e solo se la descrizione non ha gia' quel dato; se lo ha e il sito dice un'altra cosa: frase di
ambiguita', valore del sito non usato):
  * EAN dell'articolo -> `ean`.
  * Le misure scritte SENZA unita' nel nome («L.200», «l.3,6», «H.97», «L.17») prendono l'unita' se il sito da' per
    quell'articolo lo stesso numero (L in cm = 3,6 -> «lunghezza 3,6 cm»; L in cm = 20 con «L.200» -> mm). I numeri «130 cm»
    dei moduli e «45 cm» dei mobili diventano «altezza / larghezza / lunghezza / profondità N cm» se UNA sola misura
    dell'articolo sul sito (H, B, L, T) ha quel valore.
  * diametro (d ø, con d1/d2), spessore (s), PN, attacco (G/R/Rp/M), portata di scarico, colore/finitura («Colore /
    superficie»), materiale («Denominazione del materiale» dell'articolo, poi «Materiale» della pagina se uno solo),
    temperatura dell'acqua max, grado IP, tensione, frequenza, potenza, lunghezza del cavo.
  * lunghezza (L) e altezza (H) dal sito solo per pezzi che non sono raccordi (per i raccordi sono quote di disegno).
  * fluidi: solo le destinazioni d'uso riconosciute (acqua potabile, acque reflue, acque meteoriche, acqua di
    riscaldamento/raffreddamento, aria compressa, gas inerti, acqua di mare, acqua antincendio).
Non usati: angoli, quote Z/X/K/a/h del disegno, temperatura d'installazione/stoccaggio, dilatazione termica, schede PDF.
"""
import re

from ..comuni import F, it, numero

try:
    from .geberit_fonti_dati import DATI, RICAMBI
except ImportError:          # dati non ancora generati
    DATI, RICAMBI = {}, {}

FITTING = re.compile(r"^(?:raccordo|curva|gomito|tee|t |adattatore|bocchettone|giunto|riduzione|tappo|manicotto|braga|"
                     r"colletto|coperchietto|ispezione|anello riduzione|curva tecnica|braccialetto|collare|coppell)", re.I)
FLUIDI = [   # (frase della destinazione d'uso, valore)
    (r"^Per acqua potabile", "acqua potabile"),
    (r"^Per l'evacuazione delle acque reflue nere e bianche", "acque reflue nere e bianche"),
    (r"^Per acque meteoriche", "acque meteoriche"),
    (r"^Per acqua di raffreddamento e di riscaldamento", "acqua di riscaldamento e raffreddamento"),
    (r"^Per aria compressa", "aria compressa"), (r"^Per gas inerti", "gas inerti"), (r"^Per acqua di mare", "acqua di mare"),
    (r"^Per acqua per il sistema antincendio", "acqua antincendio"),
]
CONTRO = set()          # attributi dell'articolo in cui catalogo e sito non concordano (il sito non si usa)
COLORI = {"bianco": "bianco", "nero": "nero", "grigio": "grigio", "blu": "blu", "rosso": "rosso", "verde": "verde",
          "giallo": "giallo", "beige": "beige", "trasparente": "trasparente"}


def _num(v):
    v = str(v).strip().replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def _att(d, nome):
    """valore di un attributo dell'articolo dal nome completo («L / Lunghezza (cm)») o dalla sigla («L»)."""
    for n, u, v in d.get("a", []):
        if n == nome:
            return v, u
    return None, None


def _sigla(d, sigla, unita=None):
    for n, u, v in d.get("a", []):
        if n.split(" / ")[0].strip() == sigla and (unita is None or u == unita):
            return v, u
    return None, None


def _mm(v, u):
    n = _num(v)
    if n is None:
        return None
    return n * {"mm": 1, "cm": 10, "m": 1000}.get(u, 1)


def _tec(d, etichetta):
    vals = [v for k, v in d.get("k", []) if k == etichetta]
    vals = list(dict.fromkeys(vals))
    return vals[0] if len(vals) == 1 else None


def _pollici(v):
    """«1 1/2» -> «1.1/2"», «3/4» -> «3/4"»."""
    v = v.strip()
    m = re.fullmatch(r"(\d+) (\d+/\d+)", v)
    if m:
        return '%s.%s"' % (m.group(1), m.group(2))
    return v + '"'


def _poll_num(v):
    m = re.fullmatch(r"(\d+)(?: (\d+)/(\d+))?|(\d+)/(\d+)", v.strip())
    if not m:
        return None
    if m.group(4):
        return float(m.group(4)) / float(m.group(5))
    return float(m.group(1)) + (float(m.group(2)) / float(m.group(3)) if m.group(2) else 0)


def _unita_nome(nome, at, d, S, amb):
    """«l.200», «h.97», «130 cm» del nome: unita' e attributo dal sito se il numero coincide."""
    misure = {}
    for sig, chiave in (("L", "lunghezza"), ("H", "altezza"), ("B", "larghezza"), ("T", "profondità")):
        for n, u, v in d.get("a", []):
            if n.split(" / ")[0].strip() == sig and _num(v) is not None and u in ("mm", "cm", "m"):
                misure.setdefault(chiave, (_num(v), u))
    # «l.200», «h.97» senza unita'
    for lettera, chiave, attr in (("l", "lunghezza", "lunghezza"), ("h", "altezza", "altezza")):
        m = re.search(r"\b%s\.\s?(\d+(?:,\d+)?)(?![\w.,]|\s?(?:mm|cm|m)\b)" % lettera, nome, re.I)
        if not m:
            continue
        x = numero(m.group(1))
        if chiave not in misure:
            continue
        s, u = misure[chiave]
        smm = s * {"mm": 1, "cm": 10, "m": 1000}[u]
        unita = None
        for cand, fatt in (("mm", 1), ("cm", 10), ("m", 1000)):
            if abs(x * fatt - smm) < 1e-6:
                unita = cand
        if unita:
            testo = "%s %s %s" % (chiave, m.group(1), unita)
            nome = nome[:m.start()] + testo + nome[m.end():]
            if attr not in at:
                at[attr] = S("%s %s" % (m.group(1), unita), x * {"mm": 1, "cm": 10, "m": 1000}[unita], "mm")
        else:
            amb.append("«%s» senza unita' e il sito da' %s %s %s: misura lasciata nel nome, valore del sito non usato"
                       % (m.group(0), chiave, it(s), u))
            CONTRO.add(attr)
    # «130 cm», «45 cm» senza nome davanti
    for m in list(re.finditer(r"(?<![\w.,/÷-])(\d+(?:,\d+)?) cm\b", nome))[::-1]:
        prima = nome[:m.start()].rstrip().lower()
        if re.search(r"(?:lunghezza|altezza|larghezza|profondità|da|fino a|cassett[ae](?: \w+)*|sigma\d*|omega\d*|incasso|"
                     r"spessore|isolante|x)$", prima):
            continue
        x = numero(m.group(1))
        uguali = [k for k, (s, u) in misure.items() if u == "cm" and abs(s - x) < 1e-6]
        if len(uguali) != 1:
            continue
        chiave = uguali[0]
        nome = nome[:m.start()] + "%s %s cm" % (chiave, m.group(1)) + nome[m.end():]
        if chiave in ("lunghezza", "altezza") and chiave not in at:
            at[chiave] = S("%s cm" % m.group(1), x * 10, "mm")
        elif chiave == "larghezza" and "dimensioni" not in at:
            at["dimensioni"] = S("larghezza %s cm" % m.group(1))
    return nome


def _ricambi(cod, at):
    """Pagine «Pezzi di ricambio per: ...»: il codice e' una posizione dei ricambi di quei prodotti -> compatibilita' e
    anni di produzione dei prodotti (validita' del ricambio)."""
    gruppi = RICAMBI.get(cod) or []
    if not gruppi:
        return
    nomi = list(dict.fromkeys(g["g"] for g in gruppi if g.get("g")))
    url = gruppi[0]["u"]
    if nomi and "compatibilita" not in at and len(nomi) <= 3:
        at["compatibilita"] = F("; ".join(nomi), "sito", None, None, url)
    da = [g["da"] for g in gruppi if isinstance(g.get("da"), int)]
    a = [g["a"] for g in gruppi if isinstance(g.get("a"), int)]
    if da and "validita_ricambio" not in at and len(nomi) <= 3:
        testo = "prodotti dal %d" % min(da) + (" al %d" % max(a) if len(a) == len(gruppi) else "")
        at["validita_ricambio"] = F(testo, "sito", float(min(da)), None, url)


def integra(cod, nome, at, amb):
    _ricambi(cod, at)
    d = DATI.get(cod)
    if not d:
        return nome, at
    url = d["u"]

    def S(v, num=None, unita=None):
        return F(v, "sito", num, unita, url)

    if d.get("e"):
        at["ean"] = S(d["e"])
    CONTRO.clear()
    nome = _unita_nome(nome, at, d, S, amb)
    fitting = bool(FITTING.match(nome))
    tubo = bool(re.match(r"tubo\b", nome, re.I))

    # --- diametro -------------------------------------------------------------------------------------------------------
    dd = [v for sig in ("d, ø", "d1, ø", "d2, ø") for v in [_sigla(d, sig, "mm")[0]] if v and _num(v) is not None]
    if dd:
        if "diametro" not in at:
            at["diametro"] = S(" x ".join(it(_num(v)) for v in dd) + " mm", _num(dd[0]), "mm")
        elif (fitting or tubo) and not re.search(r"piletta|sifone|doccia|griglia", nome, re.I) and re.fullmatch(r"\d+(?:,\d+)?(?: x \d+(?:,\d+)?)* mm", at["diametro"]["valore"]):
            nums = [numero(x) for x in re.findall(r"\d+(?:,\d+)?", at["diametro"]["valore"])]
            if nums and _num(dd[0]) not in nums and not any(abs(_num(v) - nums[0]) < 0.6 for v in dd):
                amb.append("Ø %s nel catalogo, il sito da' d %s mm per questo articolo: valore del sito non usato"
                           % (at["diametro"]["valore"], " / ".join(it(_num(v)) for v in dd)))
    # --- spessore, PN, attacco, portata -----------------------------------------------------------------------------------
    v, u = _sigla(d, "s", "mm")
    if v and _num(v) is not None and "spessore" not in at:
        at["spessore"] = S("%s mm" % it(_num(v)), _num(v), "mm")
    v, u = _sigla(d, "PN")
    if v and _num(v) is not None and "pn" not in at:
        at["pn"] = S("PN" + it(_num(v)), _num(v), "PN")
    if "attacco" not in at:
        for sig, pre in (("G", "G"), ("R", "R"), ("Rp", "Rp")):
            v, u = _sigla(d, sig)
            if v and _poll_num(v) is not None:
                at["attacco"] = S(pre + _pollici(v), _poll_num(v), '"')
                break
        else:
            v, u = _sigla(d, "M", "mm")
            if v and re.fullmatch(r"\d+(?: / \d+)*", v):
                at["attacco"] = S("/".join("M" + x for x in v.split(" / ")), float(v.split(" / ")[0]), "M")
    v, u = _att(d, "Portata di scarico (l/s)")
    if v and _num(v) is not None and "portata" not in at:
        at["portata"] = S("%s l/s" % it(_num(v)), _num(v) * 3.6, "m³/h")
    # --- lunghezza / altezza dei pezzi che non sono raccordi -----------------------------------------------------------------
    if not fitting:
        for sig, chiave in (("L", "lunghezza"), ("H", "altezza")):
            if chiave in at or chiave in CONTRO or (chiave == "lunghezza" and "confezione" in at):
                continue
            for un in ("cm", "m", "mm"):
                v, u = _sigla(d, sig, un)
                if v and _num(v) is not None:
                    at[chiave] = S("%s %s" % (it(_num(v)), u), _mm(v, u), "mm")
                    break
    # --- colore / finitura ------------------------------------------------------------------------------------------------
    v, u = _att(d, "Publication.ColourSurface")
    if v and "colore" not in at and "finitura" not in at and len(v) <= 40 and ":" not in v:
        testo = re.sub(r"\s*/\s*", " ", v.strip()).lower()
        if testo in COLORI:
            at["colore"] = S(COLORI[testo])
        else:
            at["finitura"] = S(testo)
    # --- materiale ----------------------------------------------------------------------------------------------------------
    if "materiale" not in at:
        v, u = _att(d, "Denominazione del materiale")
        v = v or _tec(d, "Materiale")
        if v:
            if re.match(r"[A-Z][a-zà-ù]", v):
                v = v[0].lower() + v[1:]                 # «Acciaio» -> «acciaio»; «PE-HD», «CuNi10Fe1.6Mn» restano
            at["materiale"] = S(re.sub(r"\s*/\s*", " / ", v))
    # --- dati tecnici della pagina -------------------------------------------------------------------------------------------
    v = _tec(d, "Temperatura dell'acqua max")
    m = re.fullmatch(r"(\d+(?:\.\d+)?) °C", v or "")
    if m and "temperatura" not in at:
        at["temperatura"] = S("acqua max %s °C" % it(float(m.group(1))), float(m.group(1)), "°C")
    v = _tec(d, "Temperatura di esercizio")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*[–-]\s*\+?(\d+(?:\.\d+)?) °C", v or "")
    if m and "temperatura" not in at:
        at["temperatura"] = S("%s÷%s °C" % (it(float(m.group(1))), it(float(m.group(2)))), float(m.group(1)), "°C")
    if "normativa" not in at:
        norme = []
        for riga in d.get("p", []):
            if " secondo " in riga:
                for n in re.findall(r"\b((?:UNI )?(?:EN|DIN)(?: EN)? \d{2,5}(?:-\d+)?(?::\d{4})?)", riga):
                    if n not in norme:
                        norme.append(n)
        if norme:
            at["normativa"] = S(", ".join(norme))
    v = _tec(d, "Grado di protezione")
    if v and re.fullmatch(r"IP ?X?\d[\dX]", v) and "grado_ip" not in at:
        at["grado_ip"] = S(v.replace(" ", ""))
    v = _tec(d, "Tensione nominale") or _tec(d, "Tensione di esercizio")
    m = re.match(r"(\d+(?:\.\d+)?)(?:\s*[–/-]\s*\d+(?:\.\d+)?)?\s*V\b", v or "")
    if m and "tensione" not in at:
        at["tensione"] = S(v.replace(".", ","), float(m.group(1)), "V")
    v = _tec(d, "Frequenza di rete")
    m = re.match(r"(\d+)(?:\s*[/–-]\s*\d+)?\s*Hz", v or "")
    if m and "frequenza" not in at:
        at["frequenza"] = S(v, float(m.group(1)), "Hz")
    v = _tec(d, "Potenza assorbita")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(W|kW)", v or "")
    if m and "potenza" not in at:
        at["potenza"] = S("%s %s" % (it(float(m.group(1))), m.group(2)), float(m.group(1)), m.group(2))
    v = _tec(d, "Lunghezza del cavo") or _tec(d, "Lunghezza del cavo elettrico")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(m|cm|mm)", v or "")
    if m and "lunghezza_cavo" not in at:
        at["lunghezza_cavo"] = S("%s %s" % (it(float(m.group(1))), m.group(2)), _mm(m.group(1), m.group(2)), "mm")
    # --- fluidi dalle destinazioni d'uso ---------------------------------------------------------------------------------------
    if "fluidi" not in at:
        fl = []
        for riga in d.get("p", []):
            for rx, val in FLUIDI:
                if re.match(rx, riga) and val not in fl:
                    fl.append(val)
        if fl:
            at["fluidi"] = S(", ".join(fl))
    return nome, at
