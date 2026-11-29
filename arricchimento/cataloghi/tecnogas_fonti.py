# -*- coding: utf-8 -*-
"""Dati del sito www.tecnogas.net per il catalogo «Tecnogas» (origine `sito`, fonte = pagina prodotto).

Le pagine sono state lette con fonti/scrape_tecnogas.py (solo HTML, categorie Condizionamento e Ventilazione, nessun PDF:
le schede tecniche sono PDF e non sono state aperte); tecnogas_fonti_dati.py e' generato da fonti/genera_tecnogas_dati.py.
Collegamento CODICE PER CODICE: ogni pagina ha la tabella delle varianti con lo «sku» = codice fornitore con gli zeri davanti
(00000012510 = 12510) e il testo «modello» della variante. Un codice che non e' in nessuna tabella non prende nulla.

Che cosa si usa (e come):
  1. UNITA' delle misure che il catalogo scrive senza unita' («L.800 x P.265 x H.540», «790x390x30», «L.1800»): se la riga
     della variante (testo «modello» o riga «sku NNNNN | …» delle caratteristiche) ha GLI STESSI numeri seguiti da «mm»,
     l'unita' entra nel nome e la misura diventa attributo con origine sito (dimensioni o lunghezza). Numeri diversi = nessuna
     misura (il modulo scrive l'ambiguita' quando la conosce).
  2. Fatti della scheda («Caratteristiche tecniche»: righe CHIAVE | valore) solo se la pagina parla dello stesso tipo di
     prodotto del nome (prima parola del nome = prima parola del titolo della pagina, con pochi sinonimi): la pagina delle
     canaline Venere elenca anche il «passa fascetta», che non e' una canalina. Chiavi usate: MATERIALE / COSTRUZIONE ->
     materiale (solo se il valore e' un materiale riconosciuto: «PVC rigido antiurto…» -> «PVC rigido»); COLORE / COLORE
     VERNICIATURA -> colore (solo se il nome non dice un colore); PORTATA / PORTATA MASSIMA -> portata; TEMPERATURA … ->
     temperatura; GRADO DI PROTEZIONE -> grado_ip; PRESSIONE MASSIMA / MAX / DI ESERCIZIO -> pressione (in bar);
     TENSIONE / SPECIFICHE ELETTRICHE -> tensione (+ frequenza); POTENZA / POTENZA ELETTRICA -> potenza (solo W/kW);
     GAS COMPATIBILI -> fluidi; SPESSORE -> spessore; PESO -> peso. Un attributo che il catalogo ha gia' non si sostituisce.
  Non usati: «Dati fisici» della tabella (imballo/logistica), prezzi, VUOTO FINALE, RUMOROSITA', APPLICAZIONI, testi liberi.
"""
import re

from ..comuni import F, it, numero

try:
    from . import tecnogas_fonti_dati as D
except ImportError:                 # dati non ancora generati
    D = None

SINONIMI = {"coppia": {"staffa", "staffe", "coppia", "supporti", "supporto"}, "staffa": {"coppia", "staffa", "staffe"},
            "staffe": {"coppia", "staffa", "staffe"}, "base": {"supporto", "base", "coppia"}, "supporto": {"supporto", "supporti", "coppia", "base"},
            "tubo": {"tubo", "tubazione", "rotolo", "matassa", "fastpipe®"}, "pompa": {"pompa", "mini", "minipompa"},
            "minipompa": {"mini", "pompa", "minipompa"}, "kit": {"kit"}, "gruppo": {"gruppo", "manifold", "kit"},
            "barriera": {"barriera", "barriere", "natural", "hot", "fashion", "stealth", "soft", "frozen"},
            "sistema": {"sistema", "aire", "spectre", "assolo"}, "vmc": {"aire", "spectre", "assolo", "sistema", "vmc"},
            "canalina": {"canalina"}, "bombola": {"bombola", "bombole"}}
MATERIALI = [(r"\bPVC rigido\b", "PVC rigido"), (r"\bpolipropilene\b", "polipropilene"), (r"\bPVC\b", "PVC"),
             (r"\bABS\b", "ABS"), (r"\bacciaio inox\b|\binox\b", "acciaio inox"), (r"\blamiera zincata\b", "lamiera zincata"),
             (r"\bacciaio (?:elettro-?)?zincato\b", "acciaio zincato"), (r"\balluminio\b", "alluminio"), (r"\brame\b", "rame"),
             (r"\bottone\b", "ottone"), (r"\bpoliammide\b", "poliammide"), (r"\bnylon\b", "nylon"), (r"\bSBR\b", "SBR"),
             (r"\bEPDM\b", "EPDM"), (r"\bmateriale termoplastico\b", "materiale termoplastico")]


def _norm(s):
    return " ".join(s.replace(",", ".").replace("×", "x").split()).lower()


def _righe_sku(pagina, cod):
    """righe delle caratteristiche che parlano di questo codice («sku 11810 | …», «11634 | …», «… (sku 11761)»)"""
    out = []
    k = cod.lstrip("0")
    for l in pagina.get("caratteristiche") or []:
        if re.search(r"(?<![\w])(?:sku\s*)?%s(?![\w])" % re.escape(k), l, re.I):
            out.append(l)
    return out


def _gruppi_mm(testo):
    """gruppi di numeri seguiti da mm nel testo del sito: «800 x 265 x 540 mm» -> [(800, 265, 540)], «1800 mm» -> [(1800,)]"""
    t = _norm(testo)
    return [tuple(numero(n) for n in re.findall(r"\d+(?:\.\d+)?", g))
            for g in re.findall(r"(\d+(?:\.\d+)?(?:\s?x\s?\d+(?:\.\d+)?)*)\s?mm\b", t)]


def _stessa_famiglia(nome, pagina):
    a = nome.split(" ", 1)[0].lower()
    titolo = (pagina.get("titolo") or "").lower().replace("’", "'")
    b = titolo.split(" ", 1)[0] if titolo else ""
    return a == b or b in SINONIMI.get(a, ()) or a in titolo


def _valore(pagina, *chiavi):
    for l in pagina.get("caratteristiche") or []:
        if "|" not in l:
            continue
        k, v = [x.strip() for x in l.split("|", 1)]
        if k.upper() in chiavi and v and "|" not in v:
            return v
    return None


def _unita(cod, nome, at, url, testi):
    """misure senza unita' nel nome confermate dal sito (stessi numeri + mm)"""
    gruppi = [set(g) for t in testi for g in _gruppi_mm(t)]
    if not gruppi:
        return nome, at

    def uguale(nums):
        return any(set(nums) == g for g in gruppi)

    # «L.800 x P.265 x H.540» / «H.300 x P.420» (lettere davanti, senza unita')
    m = re.search(r"\b([LHP])\.(\d+)((?:\s?x\s?[LHP]\.\d+)+)(?!\s?(?:mm|cm|m)\b|\d)", nome)
    if m and "dimensioni" not in at:
        nums = [float(x) for x in re.findall(r"\d+", m.group(0))]
        if uguale(nums):
            testo = re.sub(r"\s?x\s?", " x ", m.group(0)) + " mm"
            nome = nome[:m.start()] + testo + nome[m.end():]
            at["dimensioni"] = F(testo, "sito", fonte=url)
            return nome, at
    # «790x390x30», «L.800x480» (senza lettere / con L. solo davanti)
    m = re.search(r"(?<![\w.,])(L\.)?(\d+(?:,\d+)?)x(\d+(?:,\d+)?)(?:x(\d+(?:,\d+)?))?(?![\d,]|\s?(?:mm|cm|m)\b)", nome)
    if m and "dimensioni" not in at:
        nums = [numero(x) for x in m.groups()[1:] if x]
        if uguale(nums):
            testo = "x".join(x for x in m.groups()[1:] if x) + " mm"
            nome = nome[:m.start()] + testo + nome[m.end():]          # «L.800x480» -> «800x480 mm» (la «L.» resterebbe sola)
            at["dimensioni"] = F(testo.replace("x", " x "), "sito", fonte=url)
            return nome, at
    # «L.1800» da solo -> lunghezza
    m = re.search(r"\bL\.(\d+)(?!\d|,\d|x|\s?(?:mm|cm|m)\b|\s?x)", nome)
    if m and "lunghezza" not in at and uguale([float(m.group(1))]):
        nome = nome[:m.start()] + "lunghezza %s mm" % m.group(1) + nome[m.end():]
        at["lunghezza"] = F("%s mm" % m.group(1), "sito", float(m.group(1)), "mm", url)
    return nome, at


def _tabella_sku(pagina, cod):
    """tabelle con una riga per codice («SKU | VOLTAGE | … | LENGTH | WEIGHT» e poi «14282 | 230 V 50 Hz | …»):
    {INTESTAZIONE: valore} della riga di questo codice"""
    out = {}
    testa = None
    k = cod.lstrip("0")
    for l in pagina.get("caratteristiche") or []:
        celle = [x.strip() for x in l.strip().strip("|").split("|")]
        if celle and celle[0].upper() == "SKU":
            testa = [c.upper() for c in celle]
            continue
        if testa and celle and celle[0].lower().replace("sku", "").strip() == k and len(celle) == len(testa):
            out.update(dict(zip(testa[1:], celle[1:])))
        elif testa and celle and not re.fullmatch(r"(?:sku\s*)?[\w/]+", celle[0], re.I):
            testa = None
    return out


def _temperatura(v):
    """«- 10°C ÷ 40°C ≤ 75% di umidita' relativa» -> («-10÷40 °C», 40)"""
    m = re.findall(r"([+-]?)\s?(\d+(?:[.,]\d+)?)\s?°\s?C", v)
    if not m:
        return None
    nums = [("-" if s == "-" else "") + n.replace(".", ",") for s, n in m]
    testo = ("%s÷%s °C" % (nums[0], nums[1])) if len(nums) >= 2 else nums[0] + " °C"
    return testo, numero(nums[-1].lstrip("-")) * (-1 if nums[-1].startswith("-") else 1)


def _da_tabella(at, riga, url):
    for k, v in riga.items():
        if k in ("VOLTAGE", "TENSIONE") and "tensione" not in at:
            m = re.search(r"\b(\d+)\s?V\b", v)
            if m:
                at["tensione"] = F(m.group(1) + " V", "sito", float(m.group(1)), "V", url)
            m = re.search(r"\b(\d+(?:[-/]\d+)?)\s?Hz\b", v)
            if m and "frequenza" not in at:
                at["frequenza"] = F(m.group(1).replace("-", "/") + " Hz", "sito", float(re.split(r"[-/]", m.group(1))[0]), "Hz", url)
        elif k in ("MAX AIR VOLUME", "PORTATA", "PORTATA ARIA") and "portata" not in at:
            m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?(m3/h|m³/h)", v)
            if m:
                at["portata"] = F(it(numero(m.group(1))) + " m³/h", "sito", numero(m.group(1)), "m³/h", url)
        elif k in ("WEIGHT", "PESO") and "peso" not in at:
            m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?kg", v)
            if m:
                at["peso"] = F(it(numero(m.group(1))) + " kg", "sito", numero(m.group(1)), "kg", url)
        elif k in ("MOTOR POWER", "POTENZA") and "potenza" not in at:
            m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?(W|kW)", v)
            if m:
                at["potenza"] = F("%s %s" % (it(numero(m.group(1))), m.group(2)), "sito", numero(m.group(1)), m.group(2), url)
    return at


def _scheda(nome, at, pagina, url):
    """fatti della tabella «Caratteristiche tecniche» della pagina (stesso tipo di prodotto). Le pagine divise in sezioni
    («| MODALITA' COOL / HOT / STEAM», «| DATI TECNICI») non si usano: i valori dipendono dalla sezione. Portata, potenza,
    peso, tensione solo se la pagina ha UNA variante (con piu' varianti il valore di pagina non si sa a quale vada)."""
    if any(l.startswith("|") for l in pagina.get("caratteristiche") or []):
        return at
    una = pagina.get("n_varianti", 0) == 1
    v = _valore(pagina, "MATERIALE", "COSTRUZIONE", "MATERIALI")
    if v and "materiale" not in at:
        for rx, mat in MATERIALI:
            if re.search(rx, v, re.I):
                at["materiale"] = F(mat, "sito", fonte=url)
                break
    v = _valore(pagina, "COLORE", "COLORE VERNICIATURA")
    if v and "colore" not in at and len(v) < 30:
        at["colore"] = F(v, "sito", fonte=url)
    v = _valore(pagina, "PORTATA", "PORTATA MASSIMA", "PORTATA MAX")
    if v and "portata" not in at and una:
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?(l/min|l/h|m3/h|m³/h)", v.strip(), re.I)
        if m:
            n, u = numero(m.group(1)), m.group(2).lower().replace("m3", "m³")
            at["portata"] = F("%s %s" % (it(n), u), "sito", round(n * {"l/min": 0.06, "l/h": 0.001}.get(u, 1), 4), "m³/h", url)
    v = _valore(pagina, "TEMPERATURA MASSIMA DI UTILIZZO", "TEMPERATURA DI ESERCIZIO", "TEMPERATURA DI LAVORO",
                "TEMPERATURA DI FUNZIONAMENTO", "TEMPERATURA DI UTILIZZO", "TEMPERATURA D'ESERCIZIO")
    if v and "temperatura" not in at and "°" in v:
        x = _temperatura(v)
        if x:
            at["temperatura"] = F(x[0], "sito", x[1], "°C", url)
    v = _valore(pagina, "GRADO DI PROTEZIONE")
    if v and "grado_ip" not in at:
        m = re.search(r"\bIP\s?(\d\d|X\d)\b", v)
        if m:
            at["grado_ip"] = F("IP" + m.group(1), "sito", fonte=url)
    v = _valore(pagina, "PRESSIONE MASSIMA DI UTILIZZO", "PRESSIONE MAX", "PRESSIONE MASSIMA")
    if v and "pressione" not in at:
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?bar", v.strip(), re.I)
        if m:
            at["pressione"] = F(it(numero(m.group(1))) + " bar", "sito", numero(m.group(1)), "bar", url)
    v = _valore(pagina, "TENSIONE", "SPECIFICHE ELETTRICHE", "ALIMENTAZIONE ELETTRICA")
    if v and una:
        m = re.search(r"\b(\d+)\s?V(?:AC)?\b", v)
        if m and "tensione" not in at:
            at["tensione"] = F(m.group(1) + " V", "sito", float(m.group(1)), "V", url)
        m = re.search(r"\b(\d+(?:[-/]\d+)?)\s?Hz\b", v)
        if m and "frequenza" not in at:
            at["frequenza"] = F(m.group(1).replace("-", "/") + " Hz", "sito", float(re.split(r"[-/]", m.group(1))[0]), "Hz", url)
    v = _valore(pagina, "POTENZA", "POTENZA ELETTRICA", "POTENZA ASSORBITA")
    if v and "potenza" not in at and una:
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?(W|kW)", v.strip())
        if m:
            at["potenza"] = F("%s %s" % (it(numero(m.group(1))), m.group(2)), "sito", numero(m.group(1)), m.group(2), url)
    v = _valore(pagina, "GAS COMPATIBILI")
    if v and "fluidi" not in at and len(v) < 60:
        at["fluidi"] = F("gas " + v, "sito", fonte=url)
    v = _valore(pagina, "SPESSORE")
    if v and "spessore" not in at:
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s?(mm|µm)", v.strip())
        if m:
            n = numero(m.group(1)) / (1000 if m.group(2) == "µm" else 1)
            at["spessore"] = F(v.strip(), "sito", n, "mm", url)
    v = _valore(pagina, "PESO")
    if v and "peso" not in at and una:
        m = re.fullmatch(r"(?:circa\s)?(\d+(?:[.,]\d+)?)\s?(g|kg)", v.strip(), re.I)
        if m:
            n = numero(m.group(1)) / (1000 if m.group(2).lower() == "g" else 1)
            at["peso"] = F(v.strip(), "sito", round(n, 4), "kg", url)
    return at


def integra(cod, nome, at, amb):
    if D is None or cod not in D.CODICI:
        return nome, at
    d = D.CODICI[cod]
    if d.get("altre"):                                       # lo stesso codice in piu' pagine: solo cio' che e' uguale
        return nome, at
    pagina = D.PAGINE[d["p"]]
    url = pagina["url"]
    testi = [d["modello"]] + _righe_sku(pagina, cod)
    riga = _tabella_sku(pagina, cod)
    if riga.get("LENGTH") or riga.get("LUNGHEZZA"):
        testi.append(riga.get("LENGTH") or riga.get("LUNGHEZZA"))
    nome, at = _unita(cod, nome, at, url, testi)
    # filetto SAE / NPT scritto nel testo della variante («1/4" SAE x 1/4" SAE»), se il nome ha l'attacco ma non il filetto
    if "attacco" in at and "filettatura" not in at:
        fil = [f for f in ("SAE", "NPT") if re.search(r'\d"\s?%s\b' % f, d["modello"])]
        if fil:
            at["filettatura"] = F(", ".join(fil), "sito", fonte=url)
    if _stessa_famiglia(nome, pagina):
        at = _da_tabella(at, riga, url)
        at = _scheda(nome, at, pagina, url)
    return nome, at
