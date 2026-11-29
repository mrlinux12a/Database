# -*- coding: utf-8 -*-
"""Catalogo "Plasson" (Plasson Italia S.r.l.). 1.763 articoli in tre Linee:
  * «001 PP-Compressione» (630): raccordi a compressione in polipropilene per tubi in PE (gamma standard «Pp» = serie
    P7 Bianco & Nero sul sito, serie Uno, G-Plass, Ecofit, Irrifit, Subito Bianco & Nero, URC), raccordi in PP filettati,
    prese a staffa (Plassaddle), valvole, ricambi (anelli, bussole, O-ring) e chiavi;
  * «010 EF-Elettrofusione» (789): raccordi elettrosaldabili in PE («Pe Ef»: manicotti PN16, Lightfit PN10, Heavyfit PN25,
    gomiti, tee, collari di presa, prese in carico, fine linea), valvole a sfera PE100, raccordi di transizione PE/acciaio,
    PE/ottone, PE/ghisa, PE/rame, raccordi testa/testa in PE100 (SDR 11/17/7,4: gomiti, tee, riduzioni, cartelle, calotte),
    flange e guarnizioni, attrezzature (saldatrici, raschiatori, allineatori, tagliatubi);
  * «030 Ghisa» (344): raccordi e collari in ghisa, giunti universali / antisfilamento / Neo, fasce di riparazione, flange,
    valvole (ritegno a palla, farfalla wafer e lug), saracinesche (corpo piatto / ovale / cilindrico, Next) e accessori.

Come si legge la descrizione (regole in `normalizza` e `_analizza`, casi singoli in `FIX`):
  * Title Case molto abbreviato: «Racc.» = raccordo, «Manic./Man.» = manicotto, «Fil./Filet./Filt.» = filettato,
    «Femm./F.» = femmina, «M./Mas.» = maschio, «Der./Deriv.» = derivazione, «Trans./Tran./Transiz.» = transizione,
    «Ott.» = ottone, «Rid.» = ridotto, «Riduz.» = riduzione, «Rinf.» = rinforzo, «Univ./Univers.» = universale,
    «Multimater.» = multimateriale, «Flang./Flan.» = flangiato, «Sarac.» = saracinesca, «C.piatto/C.p.» = corpo piatto,
    «C.ovale» = corpo ovale, «C.gom.» = cuneo gommato, «C/vol» = con volantino, «Antisf.» = antisfilamento, «Orient.» =
    orientabile, «Ti»/«T» = tee, «Ef» = elettrofusione, «An.acciaio» = anima in acciaio (il sito: «GUARNIZIONE ANIMA
    ACCIAIO»), «Gas/acq» = gas/acqua; sciolti con il nome della famiglia sul sito: «Gd» = grande diametro, «Ind.ap» =
    indicatore di apertura, «1b/3b» delle fasce = 1 / 3 bulloni.
  * Misure in fondo: «20x1/2» = Ø del tubo 20 mm x filetto 1/2" (-> «Ø20x1/2"»: diametro + attacco), «32x32», «25x20x25» =
    Ø dei lati in mm, «D.90-160», «46-76», «117/147» = campo di Ø (il sito: «Dmin-Dmax 117÷147») -> «Ø117÷147»;
    «Dn100x65» = DN; «Pn10-16» = PN; «Sdr11», «Sdr7.4» = SDR del raccordo testa/testa.
  * Gamma («Uno», «G-Plass», «Ecofit», «Irrifit», «Lightfit», «Heavyfit», «Smartfit», «Plassaddle», «Next», «Neo»,
    «Bianco & Nero», «URC», «QTV»…) -> tipo_base in fondo al nomeV1. Materiale del corpo («Pp», «Pe», «Pe100», «Ghisa»,
    «Pom», «Alluminio»…) -> materiale; NON l'ottone dei raccordi di transizione e dei «plotto» (il sito: «PP-OTTONE»:
    corpo in PP con l'inserto filettato in ottone) ne' l'inox dei rinforzi delle staffe.
  * Tipo di giunzione: «a elettrofusione» (raccordi «Ef»), «testa/testa» (Serie «Raccordi Testa/Testa» del CSV), «a
    compressione» (Linea «PP-Compressione», solo i raccordi: dalla colonna Linea, VUOLE_RIGA).
  * Le «Sezioni A/B/C Blu/Giallo» e il «Listino Grigio» delle Serie sono sezioni del listino, NON colori.
Dati del sito www.plasson.it (pagine HTML di famiglia, «Cod. Mistral» = codice fornitore): plasson_fonti.py.
"""
import re

from ..comuni import F, it, numero
from . import plasson_fonti as fonti

VUOLE_RIGA = True

FIX = {   # descrizioni fuori schema (testo del catalogo, abbreviazioni sciolte)
    "DFIX10P": "Dentini di aggraffaggio 2940D per giunti antisfilamento 39-228",
    "49546010": "Asta per collare con valvola 9540 0,8-1,10",
    "29142.0200.007": "Coppia adattatori Smartfuse 4/4,7 mm",
    "4921N7032010": "Adattatore Pe/pa filettato maschio 32x1",
    "653008625": "Asta telescopica per valvola 436207",
    "493803400010": "Presa manometrica filettata in ottone 110-400x1",
    "493803400005": "Presa manometrica filettata in ottone 110-400x1/2",
    "493803400007": "Presa manometrica filettata in ottone 110-400x3/4",
}

ABBREV = [   # (regex sul testo minuscolo, sostituzione) nell'ordine
    (r"\bflan\.\s*polipr\.\s*scorr\.\s*", "flangia in polipropilene scorrevole "),
    (r"\bot\.m\b", "OT.M"), (r"\bf\.\s*f\b\.?\s*", "filettato femmina "), (r"\bf\.\s*m\b\.?\s*", "filettato maschio "),
    (r"\(2 pz\.\)", "(confezione da 2 pezzi)"), (r"\b2940d\b", "2940D"), (r"\bdn (?=\d/\d)", ""),
    (r"\bpresa carico\b", "presa in carico"), (r"\bpe/ott\b", "pe/ottone"), (r"\bantisf\.\s*", "antisfilamento "),
    (r"\bracc\.\s*", "raccordo "), (r"\bracc\b", "raccordo"), (r"\bmanic\.\s*", "manicotto "), (r"\bman\.\s*", "manicotto "),
    (r"\bunivers?\.\s*", "universale "), (r"\buniv\b", "universale"), (r"\bmultimater\.\s*", "multimateriale "),
    (r"\bfil(?:et|t)?\.\s*f(?:emm)?\.\s*", "filettato femmina "), (r"\bfil(?:et|t)?\.\s*m(?:as|asch)?\.\s*", "filettato maschio "),
    (r"\bfil(?:et|t)?\.\s*", "filettato "), (r"\bfemm\.\s*", "femmina "), (r"\bmas\.\s*", "maschio "),
    (r"\bderiv\.\s*ort\.\s*f\.\s*", "con derivazione ortogonale femmina "),
    (r"\bder(?:iv)?\.\s*", "derivazione "), (r"\btrans(?:iz)?\.\s*", "transizione "), (r"\btran\.\s*", "transizione "),
    (r"\bott\.\s*", "ottone "), (r"\bpe/acc\.\s*", "pe/acciaio "), (r"\bpe/acc\b", "pe/acciaio"), (r"\bacc\.\s*riv\.", "acciaio rivestito"),
    (r"\briv\.\s*", "rivestito "), (r"\briduz\.\s*", "riduzione "), (r"\brid\.\s*", "ridotto "), (r"\brinf\.\s*", "rinforzo "),
    (r"\bflang?\.\s*", "flangiato "), (r"\bsarac\.\s*", "saracinesca "), (r"\bc\.\s*piatto\b", "corpo piatto"),
    (r"\bc\.\s*p\.\s*", "corpo piatto "), (r"\bc\.\s*ovale\b", "corpo ovale"), (r"\bc\.\s*gomm?\.\s*", "cuneo gommato "),
    (r"\bc/vol\b", "con volantino"), (r"\bantisf\.\s*", "antisfilamento "), (r"\borient\.\s*", "orientabile "),
    (r"\bserr\.\s*", "serraggio "), (r"\bguarn\.\s*", "guarnizione "), (r"\ban\.\s*acc(?:iaio)?\b\.?", "con anima in acciaio"),
    (r"\bval\.\s*", "valvola "), (r"\bvalv\.\s*", "valvola "), (r"\bmanometr\.\s*", "manometrica "),
    (r"\btronch\.\s*", "tronchetto "), (r"\bcil\.\s*", "cilindrico "), (r"\badatt\.\s*", "adattatore "),
    (r"\bflan\.\s*polipr\.\s*scorr\.\s*", "flangia in polipropilene scorrevole "), (r"\bcompr\.\s*", "compressione "),
    (r"\bpass\.\s*", "passaggio "), (r"\bindeleb\.\s*", "indelebili "), (r"\bind\.\s*ap\b", "indicatore di apertura"),
    (r"\bgas/acq\b", "gas/acqua"), (r"\bb&n\b", "bianco & nero"), (r"\bbianco&nero\b", "bianco & nero"),
    (r"\bsrd\s?(\d)", r"sdr\1"), (r"\bmaschio-femmina\b", "maschio/femmina"), (r"\bm/f\b", "maschio/femmina"),
    (r"\bf/f\b", "femmina/femmina"), (r"\bmanicotto transizione f\.\s*", "manicotto transizione femmina "),
    (r"\bmanicotto transizione m\.\s*", "manicotto transizione maschio "), (r"\bgd\b", "grande diametro"),
    (r"\bottone m\b", "ottone maschio"),
    (r"\bfascia riparazione\b", "fascia di riparazione"), (r"\b1b\b", "1 bullone"), (r"\b3b\b", "3 bulloni"),
    (r"\bfil\b", "filettato"), (r"\bgom\.\s*", "gomito "),
    (r"\bfilettato m$", "filettato maschio"), (r"\bfilettato f$", "filettato femmina"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]


def normalizza(descr):
    t = " ".join(descr.split()).lower()
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = re.sub(r"(?<=[a-z])\.(?=\d)", " ", t)            # «Filettato.63x2», «Fil.femm.16x3/4x16»
    t = re.sub(r"\.(?=[a-z])", ". ", t)
    t = re.sub(r"(?<=[a-z])\.(?=\s|$)", "", t)          # punti rimasti dopo le parole («ottone m.»)
    t = re.sub(r"(?<=[a-wyz])(?=\d{2,3}x)", " ", t)        # «femmina20x1/2» (dopo lo scioglimento)
    t = re.sub(r"\s{2,}", " ", t).strip()
    return t


GAMME = [("uno", "serie Uno"), ("g-plass", "G-Plass"), ("ecofit-irrifit", "Ecofit-Irrifit"), ("ecofit", "Ecofit"),
         ("irrifit", "Irrifit"), ("lightfit", "Lightfit"), ("heavyfit", "Heavyfit"), ("smartfit", "Smartfit"),
         ("plassaddle tapper", "Plassaddle Tapper"), ("plassaddle", "Plassaddle"), ("plasson barrier", "Plasson Barrier"),
         ("subito bianco & nero", "Subito Bianco & Nero"), ("bianco & nero", "Bianco & Nero"), ("urc", "URC"),
         ("next", "Next"), ("neo", "Neo"), ("qtv", "QTV"), ("lite", "Lite"), ("easy clamp plus", "Easy Clamp Plus"),
         ("easy clamp s", "Easy Clamp S"), ("strap clamp s", "Strap Clamp S"), ("polycode smart", "Polycode Smart"),
         ("smartfuse", "Smartfuse"), ("polymatic smart", "Polymatic Smart"), ("monomatic smart", "Monomatic Smart"),
         ("xl", "XL")]
MATERIALI = [  # (regex, valore) sul testo minuscolo: il primo che combacia; None = nessun materiale (pezzi misti)
    (r"\bpe/(?:pe|acciaio|ottone|ott|ghisa|rame|pa)\b|\bacc(?:iaio)?/ghisa\b|\bpp/acciaio\b|\btransizione\b|\bplotto\b|\bottone\b", None),
    (r"\bpe100\b", "PE100"), (r"\bpolietilene\b", "polietilene"), (r"\bpolipropilene\b", "polipropilene"), (r"\bpom\b", "POM"),
    (r"\bnbr\b", "NBR"), (r"\bepdm\b", "EPDM"), (r"\bghisa\b", "ghisa"), (r"^anello aggraffaggio inox\b", "acciaio inox"),
    (r"\balluminio\b", "alluminio"), (r"\bin acciaio\b", "acciaio"),
]
POLL = r'(?:\d\.\d/\d|\d/\d|[1-6])"?'
NUMS = r"\d{2,3}(?:,\d+)?"
TOKEN = r'(?:%s(?:[-/÷]%s)*|%s(?:-%s)*)' % (NUMS, NUMS, POLL, POLL)
RX_MIS = re.compile(r'(?:\bd\.?\s?)?(?<![\w.,/-])(%s(?:\s?x\s?%s)*)(?:\s?mm)?$' % (TOKEN, TOKEN))


def _poll(p):
    p = p.rstrip('"')
    intero, fraz = (p.split(".", 1) if "." in p else ("", p))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def _misura(m):
    """«20x1/2» -> («Ø20x1/2"», diametro, attacco); «46-76» -> «Ø46÷76»; «1.1/2-2» -> «Ø1.1/2"-2"»"""
    parti = m.replace(" ", "").split("x")
    mm, pol, out = [], [], []
    for p in parti:
        if re.fullmatch(r"%s(?:[-/÷]%s)*" % (NUMS, NUMS), p):
            q = re.sub(r"[-/]", "÷", p) if re.search(r"[-/÷]", p) else p
            mm.append(q)
            out.append(q)
        else:
            q = "-".join(x if x.endswith('"') else x + '"' for x in p.split("-"))
            pol.append(q)
            out.append(q)
    diam = None
    if mm:
        v = mm[0] + " mm" if len(set(mm)) == 1 else " x ".join(mm) + " mm"
        diam = F(v, "descrizione", numero(re.split(r"÷", mm[0])[0]), "mm")
    att = None
    if pol:
        att = F(" x ".join(pol), "descrizione", _poll(pol[0].split("-")[0]), '"')
    return "Ø" + "x".join(out), diam, att


def _analizza(cod, descr, riga):
    linea = ((riga or {}).get("linea") or "").lower()
    serie = ((riga or {}).get("serie") or "").lower()
    t = normalizza(FIX.get(cod, descr))
    at = {}
    amb = AMB_LOC
    # --- gamma -> in fondo --------------------------------------------------------------------------------------------------
    gamma = None
    for g, nome_g in GAMME:
        m = re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(g), t)
        if m:
            gamma = nome_g
            t = " ".join((t[:m.start()] + " " + t[m.end():]).split())
            break
    # --- PN / DN / SDR / MOP (prima delle misure in fondo: «Pn16 140», «Dn 150») ----------------------------------------------
    t = re.sub(r"\bsdr ?(\d+(?:[.,]\d)?)\b", lambda x: "SDR" + x.group(1).replace(".", ","), t)
    t = re.sub(r"\bpn ?(\d+)(?:[-/](\d+))?\b", lambda x: "PN" + x.group(1) + ("/" + x.group(2) if x.group(2) else ""), t)
    t = re.sub(r"\bmop ?(\d+)\b", r"MOP \1 bar", t)
    t = re.sub(r"\bdn ?(\d+)-(\d(?:\.\d/\d)?)$", r'DN\1 \2"', t)                 # saracinesche «Dn25-1» = DN25, filetto 1"
    t = re.sub(r"\bdn ?(\d+(?:[x/-]\d{2,})*)(?![\d/.])", r"DN\1", t)
    t = re.sub(r"\bd(\d{2,3}(?:-\d{2,3})?)\b", r"Ø\1", t)                       # guarnizioni «D140», «D250-280»
    t = re.sub(r'^(.*?) (\d[\d.,/x÷-]*"?) ((?:PN|DN)\S+)$', r"\1 \3 \2", t)     # «Giunto Neo 155-172 Pn16», «Filet.1.1/2 Pn16»
    conf = None
    m = re.search(r"\s*\(confezione da (\d+) pezzi\)$", t)                      # girello «(2 Pz.)»
    if m:
        conf, t = int(m.group(1)), t[:m.start()]
    t = re.sub(r"\bfilettato ([mf])\b(?![\w.])", lambda x: "filettato " + ("maschio" if x.group(1) == "m" else "femmina"), t)
    # --- misure in fondo ----------------------------------------------------------------------------------------------------
    misura = diam = att = None
    m = RX_MIS.search(t)
    if m and re.search(r"\d", m.group(1)) and (not re.fullmatch(r"\d", m.group(1)) or
                                                re.search(r"(?:filettat[oa]|femmina|maschio|\bpp)\s*$", t[:m.start()])):
        if not re.search(r"\b(?:DN|PN|SDR|MOP)$", t[:m.start()].rstrip()):
            misura, diam, att = _misura(m.group(1))
            t = t[:m.start()].rstrip(" -")
    # flangia antisfilamento «50/63» = DN50 per tubo Ø63 (il sito: DN 50, d 63)
    m = re.match(r"^(flangia ghisa antisfilamento) Ø(\d+(?:÷\d+)?)÷(\d+)$", t + (" " + misura if misura else ""))
    if m:
        t, misura = m.group(1) + " DN" + m.group(2).replace("÷", "/"), "Ø" + m.group(3)
        diam = F(m.group(3) + " mm", "descrizione", float(m.group(3)), "mm")
    # --- nome -----------------------------------------------------------------------------------------------------------------
    t = re.sub(r"^(?:ti|t)\b", "tee", t)
    t = re.sub(r"^y\b", "raccordo a Y", t)
    t = re.sub(r"\b(gomito|curva|tee)( a)? (90|45|22,5|11|30|60|180)\b(?!°)", lambda x: "%s %s°" % (x.group(1), x.group(3)), t)
    t = re.sub(r"\bpe/pe ef\b", "PE/PE a elettrofusione", t)
    t = re.sub(r"\bef pe/", "a elettrofusione PE/", t)
    t = re.sub(r"\bpe/(acciaio|ottone|ghisa|rame|pa|pe)\b", lambda x: "PE/" + x.group(1), t)
    t = re.sub(r"\bacc/ghisa\b", "per acciaio/ghisa", t)
    t = re.sub(r"\bpp/acciaio\b", "in PP/acciaio", t)
    t = re.sub(r"\bpe ef\b", "in polietilene a elettrofusione", t)
    t = re.sub(r"\bef\b", "a elettrofusione", t)
    t = re.sub(r"\bpe100\b", "in PE100", t)
    attrezzo = re.match(r"(?:schiacciatubi|raschiatore|tagliatubi|allineatore|saldatrice|smussatore|chiave|tool|scatola|"
                        r"detergente|rullo|asta|coppia adattatori)\b", t)
    if attrezzo:
        t = re.sub(r"(?<!/)\bpe\b(?!/)", "per tubi in PE", t)
    t = re.sub(r"(?<!in )(?<!/)\bpe\b(?!/)", "in polietilene", t)
    t = re.sub(r"(?<!in )(?<!/)\bpp\b(?!/)", "in polipropilene", t)
    t = re.sub(r"(?<!in )(?<!/)\bghisa\b", "in ghisa", t)
    t = re.sub(r"\bin ghisa ni\b", "in ghisa NI", t)
    # «Gomito Pp Der.fil. Femmina», «Ti Deriv.pp Fil.femm.» -> «… con derivazione filettata femmina»
    t = re.sub(r"\bderivazione (in PP )?filettato (maschio|femmina)\b", r"\1con derivazione filettata \2", t)
    t = re.sub(r"\bderivazione filettato\b", "con derivazione filettata", t)
    t = re.sub(r"\bderivazione (in polipropilene )?filettato (maschio|femmina)\b", r"\1con derivazione filettata \2", t)
    t = re.sub(r"\b(collare|staffa|presa)( in polipropilene| in polietilene a elettrofusione)? derivazione\b", r"\1\2 di derivazione", t)
    t = re.sub(r"\b(nbr|epdm|pom|hv|qtv|ras|rtc\d+|plas\d*|s[12])\b", lambda x: x.group(1).upper(), t)
    t = re.sub(r"\bo-ring\b", "O-ring", t)
    t = re.sub(r"\b(\d)b\b", lambda x: x.group(1) + "B", t)                    # staffe «2b/4b/6b»: non spiegato
    t = re.sub(r"\bot\. ?m\b", "OT.M", t)
    nome = t
    if misura:
        nome += " " + misura
    if gamma:
        nome += ", " + gamma
        at["tipo_base"] = F(gamma, "descrizione")
    if conf:
        nome += ", confezione da %d pezzi" % conf
        at["confezione"] = F("confezione da %d pezzi" % conf, "descrizione", float(conf), "pz")
    nome = re.sub(r"\s{2,}", " ", nome).strip()
    nome = nome[:1].upper() + nome[1:]
    # --- attributi ------------------------------------------------------------------------------------------------------------
    if diam:
        at["diametro"] = diam
    else:
        m = re.search(r"Ø(\d{2,3})(?:-(\d{2,3}))?(?![\d\"])", nome)            # guarnizioni «Ø250-280 DN250»
        if m:
            at["diametro"] = F(m.group(1) + ("-" + m.group(2) if m.group(2) else "") + " mm", "descrizione", float(m.group(1)), "mm")
    if att:
        at["attacco"] = att
    for rx, v in ([] if attrezzo else MATERIALI):
        if re.search(rx, t, re.I):
            if v:
                at["materiale"] = F(v, "descrizione")
            break
    m = re.search(r"\bSDR(\d+(?:,\d)?)\b", nome)
    if m:
        at["sdr"] = F("SDR " + m.group(1), "descrizione", numero(m.group(1)), "SDR")
    m = re.search(r"\bPN(\d+)(?:[-/](\d+))?\b", nome)
    if m:
        at["pn"] = F("PN" + m.group(1) + ("/" + m.group(2) if m.group(2) else ""), "descrizione", float(m.group(2) or m.group(1)), "PN")
    m = re.search(r"\bDN(\d+)((?:[x-]\d+)*)\b", nome)
    if m:
        at["dn"] = F("DN" + m.group(1) + m.group(2), "descrizione", float(m.group(1)), "DN")
    m = re.search(r"\bMOP (\d+)\b", nome)
    if m:
        at["pressione"] = F("MOP %s bar" % m.group(1), "descrizione", float(m.group(1)), "bar")
    mf = re.findall(r"\b(maschio|femmina)\b", nome)
    if mf:
        at["maschio_femmina"] = F("/".join(mf), "descrizione")
    m = re.search(r"\bgas/acqua\b", nome)
    if m:
        at["fluidi"] = F("gas/acqua", "descrizione")
    if "elettrofusione" in nome.lower():
        at["tipo_raccordo"] = F("a elettrofusione", "descrizione")
    elif "testa/testa" in serie and not re.match(r"(?i)flangia|guarnizione", nome):
        at["tipo_raccordo"] = F("testa/testa", "descrizione")
    elif "compressione" in linea and "sezione c" not in serie and re.match(r"(?i)(?:manicotto|raccordo|gomito|tee|fine linea|plotto|adattatore|set di riduzione|"
                                               r"biforcazione|placca)", nome) and "filettato" not in nome.lower():
        at["tipo_raccordo"] = F("a compressione", "descrizione")
    # --- ambiguita' del catalogo ----------------------------------------------------------------------------------------------
    m = re.search(r"\b([246])B\b", nome)
    if m:
        amb.append("«%sB» delle prese a staffa non spiegato (bulloni?): lasciato nel nome" % m.group(1))
    if re.search(r"\bHV\b", nome):
        amb.append("«HV» non spiegato (anche il sito scrive solo «HV»): lasciato nel nome")
    if re.search(r"\bOT\.M\b", nome):
        amb.append("«Ot.m» non spiegato (il sito: «OTT.METALLO»: otturatore metallico o in ottone?): lasciato nel nome")
    if re.search(r"\bNI\b", nome):
        amb.append("«Ni» della lente non spiegato (nichelata?): lasciato nel nome")
    m = re.search(r"\b(0-(?:12|24))\b", nome)
    if m:
        amb.append("«%s» del gomito orientabile senza unita' (gradi?): lasciato nel nome" % m.group(1))
    nome, at = fonti.integra(cod, nome, at, amb)
    for k in ("tipo_base",):
        if k in at and at[k]["origine"] == "descrizione" and at[k]["valore"].lower() not in nome.lower():
            raise ValueError("%s: %s «%s» non e' nel nome «%s»" % (cod, k, at[k]["valore"], nome))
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
