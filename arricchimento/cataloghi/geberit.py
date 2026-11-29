# -*- coding: utf-8 -*-
"""Catalogo "Geberit" (Geberit Marketing e Distribuzione SA / Geberit Italia; anche i marchi del gruppo Pozzi-Ginori e
Keramag). 3.229 articoli in 17 Linee: moduli d'installazione Duofix / Combifix, cassette di risciacquo da incasso (Sigma,
Omega) ed esterne (AP...), placche e comandi per WC e orinatoi (Sigma01...Sigma80, Omega20/60, Kappa, Tipo01/10/40/50),
AquaClean (vasi bidet, sedili, accessori), sifoni e colonne vasca, multistrato FlowFit / ML / PushFit, scarico Silent-PP e
PE (PE-HD a saldare, Pluvia), attrezzi (saldatrici PE, pressatrici FlowFit e Mapress), accessori (sedili, mobili e
accessori bagno Acanto / Icon / Selnova / One) e 992 RICAMBI.

Il codice fornitore e' il NUMERO D'ARTICOLO Geberit («115.882.11.1»; Mapress «90925»; Pozzi-Ginori «33762000»): i dati del
sito si collegano codice per codice (geberit_fonti.py, pagine catalog.geberit.it).

Come si legge la descrizione (regole su testo minuscolo):
  * Ricambi in MAIUSCOLO: la descrizione e' fatta di due righe da 40 caratteri unite con uno spazio in piu' al 41°
    («...PER MOBILE LA VABO...», «CASS ETTA», «S OLLEVAMENTO»): la parola spezzata si riunisce se la parola intera c'e' nel
    catalogo (o e' nell'elenco PAROLE); dopo un punto o una virgola lo spazio resta. La seconda riga e' spesso troncata
    («SABBIA LUCI», «SOLO PER ESPOSIZI»): il troncamento resta e si scrive l'ambiguita'. Abbreviazioni sciolte solo dove
    sicure (ABBREV): Cass. = cassetta, Est. = esterna, Inc. = incasso, Bco = bianco, X = per, C/ = con, S/ = senza...
    Le parole rovinate da un «sostituisci pp con polipropilene» («Dopolipropileneio», «Tropolipropileneopieno»,
    «Supolipropilenelementare») tornano «doppio», «troppopieno», «supplementare».
  * Un numero d'articolo in testa uguale al codice si toglie; un altro numero in testa («110.620 FERMACAMPANA») e' il
    prodotto a cui va il ricambio -> «..., per art. 110.620» (compatibilita').
  * La GAMMA in testa (Sigma20 Round, Omega60 Square, Tipo40, Duofix Sigma12, Combifix, AquaClean Sela, FlowFit, Silent-PP,
    Pluvia, Monolith, Acanto, Icon, Selnova, AP123, Tipo383...) -> `tipo_base` in fondo al nomeV1 («Placca di comando 2
    tasti, bianco opaco, Sigma20 Round»). «Geberit» e' il marchio: tolto.
  * Finitura / colore: le parole di finitura dopo il nome («Bianco Opaco/cromato/bianco Opaco», «Cromo Lucido», «Inox
    Spazzolato», «Vetro Sabbia», «Lava») -> `finitura`; un colore da solo -> `colore`.
  * Materiali scritti (ABS, PVC, PPSU, polipropilene, PE-HD, polietilene, EPDM, bronzo, SiBr, acciaio zincato, inox,
    rame stagnato, legno) -> `materiale`, se non vengono dopo «per» o «con» (sono di un'altra parte).
  * Misure: «Ø40x1.1/4"», «Ø25-3/4"m» (FlowFit: tubo x filetto), «Ø32-1"-32», «Ø110x90x90mm», «D52MM», «D.90» -> diametro +
    attacco; i campi degli attrezzi «Ø16-40mm» -> «Ø16÷40 mm»; «L.28cm» -> lunghezza, «H.82cm» -> altezza, «200x60cm» ->
    dimensioni, «In Rotolo 50m» -> confezione, «In Barre 5m» -> lunghezza «barra da 5 m», «Isolato 13mm» -> coibentazione,
    «6/3lt» -> volume d'acqua, «12v», «230v/12v/50hz» -> tensione / frequenza, «Pn10» -> PN, «Dn15» -> DN, «0,4l/s» ->
    portata, «M10» -> attacco. Le misure senza unita' («L.200», «H.97», «L.17») prendono l'unita' SOLO se il sito da'
    per quell'articolo lo stesso numero (geberit_fonti), altrimenti restano nel nome con la frase di ambiguita'.
  * «Sigma 12 cm», «Omega 12 cm», «(rete) 12 cm» = profondita' della cassetta da incasso (cosi' la chiama Geberit) ->
    scritto «profondità 12 cm» (nessun attributo).

Ambiguita' (AMBIGUE, frasi scritte da analizza + regole comuni): descrizioni troncate (ultima parola tronca dei ricambi a 70
caratteri e delle altre a 60), «l.200», «l.17», «h.82» senza unita' che il sito non conferma, lettera «m» dopo il pollice
nelle curve FlowFit «filettato femmina ... 1/2"m» (presa la parola, attacco senza M/F), Ø del catalogo diverso da quello del
sito per lo stesso numero d'articolo (raccordi e tubi: valore del sito non usato), misure in cm dei mobili e degli accessori
che il sito non conferma.
"""
import re

from ..comuni import F, it, numero
from . import geberit_fonti as fonti

VUOLE_RIGA = True
AMBIGUE = {}
AMB_LOC = []

VOC = set()          # parole del catalogo (prepara): per riunire le parole spezzate al 40° carattere
PAROLE = set("""apertura compensazione plastico pneumatici saltarello superficie allacciamento cassetta""".split())


CONTA = {}


def prepara(righe):
    for _cod, d in righe:
        for w in re.findall(r"[a-zà-ù]+", (d or "").lower()):
            VOC.add(w)
            CONTA[w] = CONTA.get(w, 0) + 1


def _tronca(d):
    """Ultima parola tronca di una descrizione piena (40 + 40 caratteri dei ricambi, 60 delle altre)."""
    maiusc = not re.search(r"[a-zà-ù]", d)
    if not (len(d) >= 69 if maiusc else len(d) in (59, 60)):   # ricambi tagliati a 70 caratteri, gli altri a 60
        return None
    d = d.rstrip()
    m = re.search(r"([A-Za-zÀ-ù]+)$", d)
    if not m:
        return None
    w = m.group(1).lower()
    if re.search(r"\d\s?(?:mm|cm|m|l|v)$", d.lower()):
        return None                                     # finisce con una misura: «... Ø110mm», «... 50 cm»
    if len(w) <= 2 and w not in ("e", "a", "di", "da", "in", "wc", "up", "mm", "cm", "m", "pz", "lt"):
        return m.group(1)
    if CONTA.get(w, 0) <= 1 and any(v != w and v.startswith(w) for v in VOC):
        return m.group(1)
    return None


def _riunisci(d):
    """Ricambi in maiuscolo: riga 1 (40 caratteri) + spazio + riga 2."""
    if re.search(r"[a-zà-ù]", d) or len(d) <= 41 or d[40] != " ":
        return d
    a, b = d[:40], d[41:]
    if not a or not b or a[-1] == " " or b[0] == " ":
        return a + " " + b if not (a.endswith(" ") or b.startswith(" ")) else a + b
    if a[-1] in ".,;:)":
        return a + " " + b
    wa = re.search(r"[A-ZÀ-Ù]+$", a)
    wb = re.match(r"[A-ZÀ-Ù]+", b)
    if wa and wb:
        j = (wa.group(0) + wb.group(0)).lower()
        if j in VOC or j in PAROLE:
            return a + b
        return a + " " + b
    return a + b                      # «UP32» + «0», «D50» + «MM», «45» + «CM», «CLEANLINE» + «20»


FIX = {   # descrizioni rovinate, riscritte con il solo testo del catalogo (chiave: descrizione con gli spazi normalizzati)
    "FLESSIBILE COMPLETO SIGMA708CM": "FLESSIBILE COMPLETO SIGMA70 8CM",
    "ICON RIPIANO VETRO PER MOBILE COLONNA 321CM": "ICON RIPIANO VETRO PER MOBILE COLONNA 32 1CM",
    "SET VITI RICAMBIO XFLANGIA SIFONE D90": "SET VITI RICAMBIO X FLANGIA SIFONE D90",
}

ABBREV = [   # (regex sul testo minuscolo, sostituzione), nell'ordine
    (r"(?<=[a-z])polipropilene(?=[a-z])", "pp"), (r"(?<=[a-z])polipropilene\b", "pp"),
    (r"″|''", '"'), (r"\bb\.co\b", "bco"), (r"\bp\.p\.", "pp"), (r"\bcr\.s\.", "cromo satinato"),
    (r"(?<=[a-z])\.(?=[a-z])", ". "),                    # «cass.est.bco» -> «cass. est. bco»
    (r"\bc/(?=\w)", "con "), (r"\bs/(?=\w)", "senza "), (r"\bp/(?=\w)", "per "), (r"\bc/\s", "con "),
    (r"(?<![\w\"./])x(?=[a-z]{3})", "per "),              # «XCOM.PNEUM», «XFLANGIA»
    (r"(?<![\d\"]) x (?=[a-z])", " per "), (r"(?<=\d) x (?=per\b)", " "), (r" x (?=[a-zà-ù]{3,})", " per "),
    (r"\bcartonegesso\b", "cartongesso"), (r"\ballaciamento\b", "allacciamento"), (r"\badattore\b", "adattatore"),
    (r"\brisciaquo\b", "risciacquo"), (r"\bportagliglia\b", "portagriglia"), (r"\bimpemeabilizzazione\b", "impermeabilizzazione"),
    (r"\bsatianto\b", "satinato"), (r"\bantipronta\b", "antimpronta"), (r"\banelòlo\b", "anello"), (r"\baquacelan\b", "aquaclean"),
    (r"\bacquaclean\b", "aquaclean"), (r"\bedpm", "epdm"), (r"\bcodulo\b", "codolo"), (r"\bpileta\b", "piletta"),
    (r"\bdopp\b", "doppio"), (r"\btropp\s?opieno\b", "troppopieno"), (r"\btroppopieno\b", "troppopieno"),
    (r"\bsupp\s?elementare\b", "supplementare"), (r"\bsuppelementare\b", "supplementare"), (r"\bdoppio\b", "doppio"),
    (r"\bflessibilevalvola\b", "flessibile valvola"), (r"\bintercettazionecompact\b", "intercettazione compact"),
    (r"\bincassoø", "incasso ø"), (r"\belettronicainox\b", "elettronica inox"), (r"\bmultintercettazione\b", "multintercettazione"),
    (r"\bcassettaup(\d)", r"cassetta up\1"), (r"\bcassetta(\d)", r"cassetta \1"), (r"\bpersigma", "per sigma"),
    (r"\bperc", "per c"), (r"\bpervaso\b", "per vaso"), (r"\bdoppiotasto\b", "doppio tasto"), (r"\bdadattamento\b", "di adattamento"),
    (r"\bdispezione\b", "d'ispezione"), (r"\bdinstallazione\b", "d'installazione"), (r"\bsospeso\b", "sospeso"),
    (r"\bpneumatic\b", "pneumatico"), (r"\btyp(?:e)?(\d{3})\b", r"tipo\1"), (r"\bl22nero\b", "l22 nero"),
    (r"\bshuko\b", "schuko"), (r"\bpulizia\b", "pulizia"), (r"\bmonolith(\d)", r"monolith \1"),
    (r"\blavabocromo\b", "lavabo cromo"), (r"\bantivandalicoper\b", "antivandalico per"), (r"\binstalazione\b", "installazione"),
    (r"\bgalleg\b(?!\.)", "galleggiante"), (r"(\d)(bianco|nero|cromo|cromato)\b", r"\1 \2"), (r"\bgeberut\b\s?", ""),
    (r"\bgeberit(?=[a-z])", ""), (r"(\d)m\+", r"\1 m + "), (r"\bp\. access\.", "per accessori"), (r"\belem\. ", "elemento "), (r"\bci ?(\d+) ?mm\b", r"chiusura idraulica \1 mm"),
    (r"\bumidita'", "umidità"), (r"\bdensita'", "densità"), (r"\bunita'", "unità"), (r"\bquantit\b", "quantità"),
    (r"\bprofondita\b", "profondità"),
    (r"\b(\d+)(allacciament[oi]|pulsanti|bacin[oi]|bicchier[ei]|pezz[oi]|pz|traverse|viti|tasti|cassetti)\b", r"\1 \2"),
    (r"\b(\d+)\s?pz\b\.?", r"\1 pz"), (r"\bpz\.", "pz"),
    # abbreviazioni con il punto (solo quelle sicure)
    (r"\bcass\.\s?", "cassetta "), (r"\bcas\.\s?", "cassetta "), (r"\best\.\s?", "esterna "), (r"\binc\.\s?", "incasso "),
    (r"\bguarniz\.\s?", "guarnizione "), (r"\bguarn\.\s?", "guarnizione "), (r"\bgua\.\s?", "guarnizione "),
    (r"\bscar\.\s?", "scarico "), (r"\bsif\.\s?", "sifone "), (r"\bsifon\.\s?", "sifone "), (r"\bispez\.\s?", "ispezione "),
    (r"\bpneumat\.\s?", "pneumatico "), (r"\bpneum\.\s?", "pneumatico "), (r"\bsat\.\s?", "satinato "),
    (r"\bdocc\.\s?", "doccia "), (r"\bgallegg?\.\s?", "galleggiante "), (r"\bcompl\.\s?", "completo "), (r"\bcomp\.\s?", "completo "),
    (r"\bcpl\b", "completo"), (r"\bspazz\.\s?", "spazzolato "), (r"\bspazz\b", "spazzolato"), (r"\bfissagg?\.\s?", "fissaggio "),
    (r"\bfiss\.\s?", "fissaggio "), (r"\brub\.\s?", "rubinetto "), (r"\bammortiz\.\s?", "ammortizzato "), (r"\bamm\.\s?", "ammortizzato "),
    (r"\bsosp\.\s?", "sospeso "), (r"\blungh\.\s?", "lunghezza "), (r"\bcol\.\s?", "colonna "), (r"\bdisposit\.\s?", "dispositivo "),
    (r"\bdisp\.\s?", "dispositivo "), (r"\bsollevam\.\s?", "sollevamento "), (r"\bdi sollev\.\s?", "di sollevamento "),
    (r"\bsollev\.\s?", "sollevatore "),
    (r"\bsoll\.\s?", "sollevatore "), (r"\bprotez\.\s?", "protezione "), (r"\bprot\.\s?", "protezione "),
    (r"\briv\.\s?", "rivestimento "), (r"\bbatt\.\s?", "batteria "), (r"\brisc\.\s?", "riscaldamento "),
    (r"\belettr\.\s?", "elettronico "), (r"\belett\.\s?", "elettronico "), (r"\borin\.\s?", "orinatoio "),
    (r"\bmontag\.\s?", "montaggio "), (r"\bidr\.\s?", "idraulico "), (r"\bricamb\.\s?", "ricambio "), (r"\bricam\.\s?", "ricambio "),
    (r"\ballacciam\.\s?", "allacciamento "), (r"\ballacc\.\s?", "allacciamento "), (r"\ballac\.\s?", "allacciamento "),
    (r"\bpost\.\s?", "posteriore "), (r"\bcentr\.\s?", "centrale "), (r"\btel\.\s?", "telaio "),
    (r"\bimmers\.\s?", "immersione "), (r"\bimmer\.\s?", "immersione "), (r"\bimm\.\s?", "immersione "),
    (r"\bcopert\.\s?", "copertura "), (r"\bfilett\.\s?", "filettato "), (r"\bsed\.\s?", "sedile "), (r"\bpuls\.\s?", "pulsante "),
    (r"\bsupp\.\s?", "supporto "), (r"\bsupp\b", "supporto"), (r"\bcan\.\s?", "canaletta "), (r"\bconness\.\s?", "connessione "),
    (r"\bacquacl?\.\s?", "aquaclean "), (r"\bcont\.\s?", "contenitore "), (r"\bfunz\.\s?", "funzionale "),
    (r"\brotazi?\.\s?", "rotazione "), (r"\borient\.\s?", "orientabile "), (r"\bazion\.\s?", "azionamento "),
    (r"\bcopripil\.\s?", "copripiletta "), (r"\bapavim\.\s?", "a pavimento "), (r"\bpavim\.\s?", "pavimento "),
    (r"\bpav\.\s?", "pavimento "), (r"\bdeterg\.\s?", "detergente "), (r"\bpuliz\.\s?", "pulizia "), (r"\bsing\.\s?", "singolo "),
    (r"\bacc\.\s?", "acciaio "), (r"\bpiastr\.\s?", "piastra "), (r"\binst\.\s?", "installazione "), (r"\bmanop\.\s?", "manopola "),
    (r"\bcrom\.\s?", "cromato "), (r"\bcr\.\s?", "cromato "), (r"\bcasset\.\s?", "cassetto "), (r"\bpil\.\s?", "piletta "),
    (r"\bmonobl\.\s?", "monoblocco "), (r"\bcompletam\.\s?", "completamento "), (r"\bdistanz\.\s?", "distanziale "),
    (r"\bvasch\.\s?", "vaschetta "), (r"\bpers\.\s?", "personalizzabile "), (r"\binter\.\s?", "intercettazione "),
    (r"\bcoll\.\s?", "collettore "), (r"\bpz\b", "pz"), (r"\bkit\.\s?", "kit "),
    (r"\bcom\.\s?(?=pneum)", "comando "), (r"\bpneum\b", "pneumatico"), (r"\berog\.\s?", "erogazione "),
    (r"\bsifonevasca\b", "sifone vasca"), (r"(?<=[a-z])tipo\s?(\d)", r" tipo\1"), (r"\ba3 poli\b", "a 3 poli"),
    (r"\bgeberit\b(?! one)\s?", ""),
    (r"\b(?:x|per) (?:art\.\s?)?(?=\d{3}\.\d{3}|\d{6}\b)", "per art. "),
    (r"\bcavo l\.?\s?(\d+(?:,\d+)?)\s?m\b", r"cavo \1 m"), (r"\bl\.(\d+) (\d)cm\b", r"l.\1,\2cm"),   # «L.13 5cm»
    (r"(?<=\d)(cm|mm)\b", r" \1"),
    (r"(?<!\w)(sigma|omega|incasso|\(rete\)|rete|\(batteria\)) (8|12|15|12/15) cm\b", r"\1, profondità \2 cm"),   # cassette da 12 cm
    (r"\bguarnizone\b", "guarnizione"), (r"\bpressioneacqua\b", "pressione acqua"),
    (r"\bcromospazzolat[ao]\b", "cromo spazzolato"), (r"\bcromosatinat[ao]\b", "cromo satinato"),
    (r"\bmod\.\s?(?=\d{4}\))", "modello "),
    # colori abbreviati
    (r"\b(?:bco|bnco|bnc|bc|bianc)\b", "bianco"), (r"(?<=/)cr(?=/)", "cromato"), (r"\bcr\b(?=/)", "cromato"),
    (r"\ball\.\s?(?=spazzolato|nero)", "alluminio "), (r"\ball\. spazz", "alluminio spazzolato"),
    (r"\bop\b(?=/|$)", "opaco"),
    # unita'
    (r"(\d)\s?lt/sec\b", r"\1 l/s"), (r"(\d)\s?lt/s\b", r"\1 l/s"), (r":\s", ", "), (r"(\d)\s?l/sec\b", r"\1 l/s"), (r"(\d)\s?lt?\b(?![/.])", r"\1 l"),
    (r"\bshuko\b", "schuko"), (r"\s+", " "),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

GAMME = [   # (regex all'inizio del testo minuscolo, gamma come la scrive Geberit; None = solo il marchio, tolto)
    (r"geberit one\b", "Geberit One"), (r"(?:geberit|geb)(?:\s+|-|\.(?=\s|[a-z]))", None),
    (r"sigma(\d\d)(?: (round|square))?\b", lambda m: "Sigma%s%s" % (m.group(1), (" " + m.group(2).title()) if m.group(2) else "")),
    (r"omega(\d\d)(?: (round|square))?\b", lambda m: "Omega%s%s" % (m.group(1), (" " + m.group(2).title()) if m.group(2) else "")),
    (r"tipo ?(\d\d\d?)(?: (round|square))?\b", lambda m: "Tipo%s%s" % (m.group(1), (" " + m.group(2).title()) if m.group(2) else "")),
    (r"kappa(\d+)\b", lambda m: "Kappa%s" % m.group(1)), (r"twinline(\d+)\b", lambda m: "Twinline%s" % m.group(1)),
    (r"duofix(?: (90))?(?: (omega|sigma ?\d+))?\b",
     lambda m: "Duofix" + (" " + m.group(1) if m.group(1) else "") + (" " + m.group(2).replace(" ", "").title() if m.group(2) else "")),
    (r"combifix(?: (90|italia))?(?: (omega|sigma ?\d+))?\b",
     lambda m: "Combifix" + (" " + m.group(1).title() if m.group(1) else "") + (" " + m.group(2).replace(" ", "").title() if m.group(2) else "")),
    (r"aquaclean (4000|8000\+?|alba / sela|alba|mera/sela|mera/tuma|sela/tuma|mera(?: classic| comfort)?|sela(?: square| 2019)?|"
     r"tuma(?: classic| comfort)?)\b", lambda m: "AquaClean " + m.group(1).title().replace(" / ", "/")),
    (r"aquaclean\b", "AquaClean"), (r"duofresh\b", "DuoFresh"),
    (r"sigma ?(8|12)\b", lambda m: "Sigma%s" % m.group(1)), (r"omega ?(12)\b", "Omega12"), (r"sigma\b", "Sigma"), (r"omega\b", "Omega"),
    (r"ap ?(\d{3})\b", lambda m: "AP%s" % m.group(1)),
    (r"flowfit\b", "FlowFit"), (r"pushfit\b", "PushFit"), (r"mepla/pushfit\b", "Mepla/PushFit"), (r"mapress\b", "Mapress"),
    (r"ml therm\b", "ML Therm"), (r"ml\b", "ML"), (r"silent[ -]pp\b", "Silent-PP"), (r"silent[ -]db20\b", "Silent-db20"),
    (r"pluvia\b", "Pluvia"), (r"monolith(?: plus)?\b", lambda m: m.group(0).title()), (r"acanto/icon/one\b", "Acanto/Icon/One"),
    (r"acanto\b", "Acanto"), (r"icon\b", "Icon"), (r"selnova(?: (square|compact|comfort))?\b", lambda m: m.group(0).title()),
    (r"smyle(?: square)?\b", lambda m: m.group(0).title()), (r"option(?: plus)?\b", lambda m: m.group(0).title()),
    (r"colibr[iì]'?\b", "Colibrì"), (r"bambini\b", "Bambini"), (r"fantasia\b", "Fantasia"), (r"publica(?: iseo)?\b", lambda m: m.group(0).title()),
    (r"renna\b", "Renna"), (r"preda/narva\b", "Preda/Narva"), (r"preda\b", "Preda"), (r"piave/brenta\b", "Piave/Brenta"),
    (r"piave\b", "Piave"), (r"brenta\b", "Brenta"), (r"easy ?\.?02/500/quinta/egg\b", "Easy.02/500/Quinta/Egg"),
    (r"easy ?\.?02/quinta\b", "Easy.02/Quinta"), (r"ydra\b", "Ydra"), (r"egg\b", "Egg"), (r"sestra\b", "Sestra"),
    (r"setaplano\b", "Setaplano"), (r"raggio\b", "Raggio"), (r"compact\b", "Compact"), (r"duplex compact\b", "Duplex Compact"), (r"mambo\b", "Mambo"),
    (r"blagnac\b", "Blagnac"), (r"hytronic\b", "Hytronic"), (r"kss ?(160|200)\b", lambda m: "KSS %s" % m.group(1)),
    (r"esg (?:3|light)\b", lambda m: m.group(0).upper().replace("LIGHT", "Light")), (r"isol flex\b", "Isol Flex"),
    (r"gebomastic\b", "Gebomastic"), (r"xeno ?2\b", "Xeno2"),
]
_GAMME = [(re.compile(a), b) for a, b in GAMME]

MATERIALI = [   # (testo minuscolo nel nome, valore, testo da scrivere nel nome)
    ("acciaio inox", "acciaio inox", "acciaio inox"), ("acciaio zincato", "acciaio zincato", "acciaio zincato"),
    ("acciaio carbonio", "acciaio al carbonio", None), ("rame stagnato", "rame stagnato", None),
    ("polipropilene", "polipropilene", None), ("polietilene", "polietilene", None), ("pe-hd", "PE-HD", "PE-HD"),
    ("pehd", "PE-HD", "PE-HD"), ("pvc", "PVC", "PVC"), ("abs", "ABS", "ABS"), ("ppsu", "PPSU", "PPSU"), ("epdm", "EPDM", "EPDM"),
    ("sibr", "SiBr", "SiBr"), ("cuzn21s", "CuZn21Si", None), ("bronzo", "bronzo", None), ("ottone", "ottone", None),
    ("legno", "legno", None), ("acciaio", "acciaio", None), ("inox", "acciaio inox", "acciaio inox"), ("cartongesso", "cartongesso", None),
    ("ceramica", "ceramica", None), ("vetrochina", "vetrochina", None), ("rame", "rame", None), ("gomma", "gomma", None),
    ("plastica", "plastica", None), ("pp", "polipropilene", "polipropilene"), ("pa 6", "PA 6", "PA 6"),
]
_MAT = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(a) for a, _b, _c in MATERIALI))
MAT_D = {a: (b, c) for a, b, c in MATERIALI}
# parole di finitura/colore (anche nei gruppi con «/»)
FIN = set("""bianco bianca nero nera grigio verde blu rosso arancio oro cromato cromata cromo lucido lucida satinato satinata opaco
opaca spazzolato spazzolata inox acciaio vetro sabbia lava ardesia noce rovere champagne vetrochina ceramico antimpronta
alluminio pietra naturale chiaro bronzo ottone e visone pergamon manhattan cemento ceramica zincato nichelato metallizzato
anodizzato effetto foresta oceano azzurro""".split())
NON_SOLO = {"e", "acciaio", "inox", "alluminio", "vetro", "ceramica", "ceramico", "pietra", "naturale", "chiaro", "bronzo",
            "ottone", "nichelato"}
COLORE_SOLO = {"bianco": "bianco", "bianca": "bianco", "nero": "nero", "nera": "nero", "grigio": "grigio", "verde": "verde",
               "blu": "blu", "rosso": "rosso", "arancio": "arancio"}

ATTREZZO = re.compile(r"^(?:ricambio )?(?:calibratore|dispositivo raccolta|ganasc|kit ganasc|set ganasc|valigi|pressatrice|"
                      r"fresa|specchio per saldare|raschiator|set raschiator|saldatrice|sega|lama|tagliatubi|forbic|srotolatore|"
                      r"powertest|spelatubi|utensile|coppia ganasce|componenti per saldatrice|matrice|controforma|molla|"
                      r"cilindri|valigetta|piegatubi|set lame|supporto per specchio|universal|media|esg)")
FITTING = re.compile(r"^(?:raccordo|curva|gomito|tee|t |adattatore|bocchettone|giunto|riduzione|tappo|manicotto|braga|"
                     r"colletto|coperchietto|ispezione|anello riduzione|curva tecnica)")

INCH = r'\d+(?:\.\d/\d|/\d)?"'
TOK = r'(?:%s(?:f|m|rp|g)?|\d+(?:,\d+)?)' % INCH
GRUPPO = re.compile(r'ø\s?(%s(?:\s?[x\-/]\s?%s)*)(\s?mm\b)?' % (TOK, TOK))
_TOKSEP = re.compile(r'(%s)(\s?[x\-/]\s?)?' % TOK)

CASE = [   # maiuscole del nome (sul testo minuscolo), nell'ordine
    (r"\bwc\b", "WC"), (r"\bgt[a-z]{1,4}\b", lambda m: m.group(0).upper()), (r"\br(\d)\b", r"R\1"), (r"\bad(\d)", r"AD\1"),
    (r"\bpe-hd\b", "PE-HD"), (r"\bpvc\b", "PVC"), (r"\babs\b", "ABS"), (r"\bppsu\b", "PPSU"), (r"\bepdm\b", "EPDM"),
    (r"\bsibr\b", "SiBr"), (r"\bpe\b", "PE"), (r"\bpp\b", "PP"), (r"\bpp-hts\b", "PP-HTS"), (r"\bbtw\b", "BTW"), (r"\bdn ?(\d)", r"DN\1"),
    (r"\bdnv ?(\d)", r"DNV\1"), (r"\bpn ?(\d)", r"PN\1"), (r"\bup ?(\d{3})\b", r"UP\1"), (r"\bap ?(\d{3})\b", r"AP\1"),
    (r"\bhs ?(\d\d)\b", r"HS\1"), (r"\bm(\d+)\b", r"M\1"), (r"\bm(\d+)x(\d+)\b", r"M\1x\2"), (r"\bm(\d+)/m(\d+)\b", r"M\1/M\2"),
    (r"(\d) ?v\b", r"\1 V"), (r"(\d) ?vac\b", r"\1 V AC"), (r"(\d) ?vdc\b", r"\1 V DC"), (r"(\d) ?hz\b", r"\1 Hz"),
    (r"(\d) ?ah\b", r"\1 Ah"), (r"(\d) ?kn\b", r"\1 kN"), (r"\bkss ?(\d+)", r"KSS \1"), (r"\besg\b", "ESG"),
    (r"\baco ?(\d{3}) ?plus\b", r"ACO \1 Plus"), (r"\baco ?(\d{3})\b", r"ACO \1"), (r"\beco ?(\d{3})\b", r"ECO \1"),
    (r"\befp ?(\d{3})\b", r"EFP \1"), (r"\bcp ?(\d{3}g?)\b", lambda m: "CP" + m.group(1).upper()), (r"\bmfp ?(\d)\b", r"MFP\1"),
    (r"\bafp ?(\d+)\b", r"AFP\1"), (r"\bzb ?(\d+a?)\b", lambda m: "ZB " + m.group(1).upper()), (r"\beco3\b", "ECO3"),
    (r"\baco3\b", "ACO3"), (r"\beco ?301\b", "ECO 301"), (r"\bt(\d{2,3})\b", r"T\1"), (r"\bsp(\d\d)\b", r"SP\1"),
    (r"\bxl\b", "XL"), (r"\b2xl\b", "2XL"), (r"\bcp\b", "CP"), (r"\bkd\b", "KD"), (r"\bled\b", "LED"), (r"\busb\b", "USB"),
    (r"\bip(\d\d)\b", r"IP\1"), (r"\bciir\b", "CIIR"), (r"\bpa 6\b", "PA 6"), (r"\bcuzn21s\b", "CuZn21Si"), (r"\br(\d/\d)", r"R\1"),
    (r"\bg(\d)", r"G\1"), (r"\brp(\d)", r"Rp\1"), (r"\bdb\b", "dB"), (r"\bkpa\b", "kPa"), (r"ø", "Ø"),
    (r'"(f|m)\b', lambda m: '"' + m.group(1).upper()), (r'"rp\b', '"Rp'), (r'"g\b', '"G'),
    (r"\bflowfit\b", "FlowFit"), (r"\bpushfit\b", "PushFit"), (r"\bmepla\b", "Mepla"), (r"\bmapress\b", "Mapress"),
    (r"\bsigma ?(\d+)\b", r"Sigma\1"), (r"\bsigma\b", "Sigma"), (r"\bomega ?(\d+)\b(?! ?cm)", r"Omega\1"), (r"\bomega\b", "Omega"),
    (r"\bkappa(?: ?(\d+))?\b", lambda m: "Kappa" + (m.group(1) or "")),
    (r"\btwinline(?: ?(\d+))?\b", lambda m: "Twinline" + (m.group(1) or "")), (r"\btipo ?(\d+)\b", r"Tipo\1"),
    (r"\bduofix\b", "Duofix"), (r"\bcombifix\b", "Combifix"), (r"\baquaclean\b", "AquaClean"), (r"\bduofresh\b", "DuoFresh"),
    (r"\bmonolith\b", "Monolith"), (r"\bcleanline(?: ?(\d+))?\b", lambda m: "CleanLine" + (m.group(1) or "")), (r"\bcleanwall\b", "CleanWall"),
    (r"\bsilent[ -]pp\b", "Silent-PP"), (r"\bsilent[ -]db ?20\b", "Silent-db20"), (r"\bpluvia\b", "Pluvia"),
    (r"\bunica\b", "Unica"), (r"\bvarino\b", "Varino"), (r"\bsela\b", "Sela"), (r"\bmera\b", "Mera"), (r"\btuma\b", "Tuma"),
    (r"\balba\b", "Alba"), (r"\bicon\b", "Icon"), (r"\bacanto\b", "Acanto"), (r"\bselnova\b", "Selnova"), (r"\bpreda\b", "Preda"),
    (r"\bnarva\b", "Narva"), (r"\bpiave\b", "Piave"), (r"\bbrenta\b", "Brenta"), (r"\btwico\b", "Twico"), (r"\bclou\b", "Clou"),
    (r"\bpushcontrol\b", "PushControl"), (r"\bturboflush\b", "TurboFlush"), (r"\bbottomturn\b", "BottomTurn"),
    (r"\bsovent\b", "Sovent"), (r"\bsetaplano\b", "Setaplano"), (r"\bsestra\b", "Sestra"), (r"\bresin stone\b", "Resin Stone"),
    (r"\bcompact\b", "Compact"), (r"\bml therm\b", "ML Therm"), (r"\bml\b", "ML"), (r"\bgeberit one\b", "Geberit One"),
    (r"\bkroon oil\(r\)", "Kroon Oil®"), (r"\bpowertest\b", "Powertest"), (r"\bschuko\b", "Schuko"), (r"\bhytronic\b", "Hytronic"),
    (r"\bxeno ?2\b", "Xeno2"), (r"\beasy\.?02\b", "Easy.02"), (r"\bquinta\b", "Quinta"), (r"\begg\b", "Egg"), (r"\bydra\b", "Ydra"),
    (r"\bcolibr[iì]'?", "Colibrì"), (r"\bart\. ", "art. "), (r"\bmonoblocco\b", "monoblocco"), (r"\bgebomastic\b", "Gebomastic"),
    (r"\bisol flex\b", "Isol Flex"), (r"\bpush-pull\b", "push-pull"), (r"\bsmyle\b", "Smyle"), (r"\boption\b", "Option"),
    (r"\bdesign-fine\b", "design-fine"), (r"\bt117\b", "T117"), (r"\bt11\b", "T11"), (r"\bmambo\b", "Mambo"),
    (r"\bblagnac\b", "Blagnac"), (r"\brenna\b", "Renna"), (r"\bpublica\b", "Publica"), (r"\biseo\b", "Iseo"),
    (r"(?<=(?:[Mm]era|[Tt]uma|[Ss]ela) )(comfort|classic|square)\b", lambda m: m.group(1).title()),
]
_CASE = [(re.compile(a), b) for a, b in CASE]


def _maiuscole(s):
    for rx, b in _CASE:
        s = rx.sub(b, s)
    return s


def _poll(p):
    p = re.sub(r'"(?:f|m|rp|g)?$', "", p)
    if "." in p:
        a, b = p.split(".")
        n, d = b.split("/")
        return float(a) + float(n) / float(d)
    if "/" in p:
        n, d = p.split("/")
        return float(n) / float(d)
    return float(p)


def _tok_nome(x):
    m = re.fullmatch(r'(%s)(f|m|rp|g)?' % INCH, x)
    if m:
        return m.group(1) + {"f": "F", "m": "M", "rp": "Rp", "g": "G", None: ""}[m.group(2)]
    return x


def _tok_att(x):
    m = re.fullmatch(r'(%s)(f|m|rp|g)?' % INCH, x)
    return m.group(1) + {"f": " F", "m": " M", "rp": " Rp", "g": " G", None: ""}[m.group(2)]


def _misure(t, tipo, linea, at, amb):
    """«ø40x1.1/4"», «ø25-3/4"m», «ø16-40mm» -> «Ø40x1.1/4"», «Ø25x3/4"M», «Ø16÷40 mm» + diametro / attacco."""
    attrezzo = bool(ATTREZZO.match(tipo)) or linea.startswith("260")
    fitting = bool(FITTING.match(tipo)) or linea.startswith(("030", "035"))
    out, pos = [], 0
    for m in GRUPPO.finditer(t):
        grezzo = m.group(1)
        toks, seps = [], []
        for k in _TOKSEP.finditer(grezzo):
            toks.append(k.group(1))
            if k.group(2):
                seps.append(k.group(2).strip())
        inch = [x for x in toks if '"' in x]
        mm = [x for x in toks if '"' not in x]
        con_mm = bool(m.group(2))
        nome = None
        if not inch and len(toks) >= 2 and (attrezzo or not fitting) and all(s == "-" for s in seps) and len(toks) == 2 \
                and numero(toks[1]) > numero(toks[0]):
            v = "%s÷%s" % (toks[0], toks[1])                                  # campo degli attrezzi / degli accessori
            at.setdefault("diametro", F(v + " mm", "descrizione", numero(toks[0]), "mm"))
            nome = "Ø%s mm" % v
        elif not inch and len(toks) >= 2 and all(s == "/" for s in seps) and (attrezzo or len(toks) > 2):
            v = "/".join(toks)                                               # elenco di diametri «Ø16/20/25/32/40»
            at.setdefault("diametro", F(v + " mm", "descrizione", numero(toks[0]), "mm"))
            nome = "Ø%s mm" % v
        elif not inch and attrezzo and len(toks) >= 3 and all(s == "-" for s in seps):
            v = "/".join(toks)                                               # «Ø15-18-22-28-35» delle ganasce
            at.setdefault("diametro", F(v + " mm", "descrizione", numero(toks[0]), "mm"))
            nome = "Ø%s mm" % v
        else:
            if mm and "diametro" not in at:
                sep_mm = " x " if not seps or any(s != "/" for s in seps) else "/"
                at["diametro"] = F(sep_mm.join(mm) + " mm", "descrizione", numero(mm[0]), "mm")
            if inch and "attacco" not in at:
                lettere = [re.search(r'"(f|m)$', x) for x in inch]
                mf = {"f": "femmina", "m": "maschio"}
                parole = set(re.findall(r"\b(maschio|femmina)\b", t))
                contro = [x for x in lettere if x and parole and mf[x.group(1)] not in parole]
                if contro:
                    amb.append("«%s» con «%s» nel nome: la lettera non e' coerente con la parola, presa la parola (attacco "
                               "senza M/F)" % (m.group(0).strip().replace("ø", "Ø"), " ".join(sorted(parole))))
                    at["attacco"] = F(" x ".join(re.sub(r'"(?:f|m)$', '"', x) for x in inch), "descrizione", _poll(inch[0]), '"')
                else:
                    at["attacco"] = F(" x ".join(_tok_att(x) for x in inch), "descrizione", _poll(inch[0]), '"')
                    if all(lettere) and "maschio_femmina" not in at:
                        at["maschio_femmina"] = F(" / ".join(mf[x.group(1)] for x in lettere), "descrizione")
            nome = "Ø" + _tok_nome(toks[0])
            for s, x in zip(seps, toks[1:]):
                nome += ("/" if s == "/" else "x") + _tok_nome(x)
            nome += " mm" if con_mm and not inch else ""
        out.append(t[pos:m.start()])
        out.append(nome)
        pos = m.end()
    out.append(t[pos:])
    return "".join(out)


NON_TIPO = re.compile(r"(?:solo per|sospeso|sospesa|cromat|bianc|ner[oa]\b|wc/bidet|con |per |e |/|\d)")


def _gamma(t):
    """Gamma in testa -> (resto, [gamme]). Se dopo la gamma non c'e' il tipo di prodotto («AquaClean Mera Classic cromato
    solo per esposizione») la gamma resta nel nome: e' il nome del prodotto."""
    gamme, inizio = [], t
    while True:
        for rx, g in _GAMME:
            m = rx.match(t)
            if m and m.end() < len(t) and (t[m.end() - 1] in " -." or t[m.end()] in " -,"):
                if g is not None:
                    gamme.append(g(m) if callable(g) else g)
                t = t[m.end():].lstrip(" -,")
                break
        else:
            break
    if gamme and NON_TIPO.match(t):
        senza = inizio
        for rx, g in _GAMME:
            m = rx.match(senza)
            if m and g is None:
                senza = senza[m.end():].lstrip(" -,")
        return senza, []
    return t, gamme


def _finitura(t, at):
    """Ultimo gruppo di parole di finitura (anche «bianco opaco/cromato/bianco opaco»): finitura o colore."""
    parole = list(re.finditer(r"[^\s,]+", t))
    best = None
    i = 0
    while i < len(parole):
        j = i
        while j < len(parole) and all(p in FIN for p in parole[j].group(0).split("/") if p):
            j += 1
        if j > i:
            gruppo = [p.group(0) for p in parole[i:j]]
            while gruppo and gruppo[0] in NON_SOLO and gruppo[0] not in ("acciaio", "inox", "vetro", "alluminio", "pietra"):
                gruppo.pop(0)
                i += 1
            while gruppo and gruppo[-1] == "e":
                gruppo.pop()
                j -= 1
            placca = re.match(r"(?:placca|tast[oi]|cornice|telaio)\b", t) and gruppo in (["ottone"], ["bronzo"])
            if gruppo and (placca or not all(w in NON_SOLO for x in gruppo for w in x.split("/"))):
                best = (parole[i].start(), parole[j - 1].end(), " ".join(gruppo))   # «placca ottone»: finitura
            i = j
        else:
            i += 1
    if not best:
        return t, None
    a, b, testo = best
    parti = testo.split(" ")
    tolte = []
    while parti and parti[0] in ("acciaio", "inox"):        # «acciaio inox spazzolato»: materiale + finitura «spazzolato»
        tolte.append(parti.pop(0))
    if tolte:
        mat = "acciaio inox" if "inox" in tolte else "acciaio"
        at.setdefault("materiale", F(mat, "descrizione"))
        if tolte == ["inox"]:
            t = t[:a] + "acciaio " + t[a:]
            b += 8
    if not parti:
        return t, None
    inizio = a
    a = b - len(" ".join(parti))
    testo = " ".join(parti)
    if testo in COLORE_SOLO:
        at.setdefault("colore", F(COLORE_SOLO[testo], "descrizione"))
        at["colore"]["valore"] = testo
    else:
        at.setdefault("finitura", F(testo, "descrizione"))
    if b == len(t) and inizio > 0 and t[inizio - 1] != "," and t[:inizio].strip() \
            and not re.search(r"\b(?:e|con|per|in)\s*$", t[:inizio]):
        t = t[:inizio].rstrip() + ", " + t[inizio:]
        return t, (inizio + 1, len(t))
    return t, (inizio, b)


def _materiale(t, at, span=None):
    for m in _MAT.finditer(t):
        if span and span[0] <= m.start() < span[1]:
            continue                                   # «nero/ottone» delle placche: e' la finitura
        prima = t[:m.start()]
        if not prima.strip() or re.search(r"\bmontaggio (?:in )?$", prima):
            continue                                   # «Ceramica per set AquaClean Tuma»: e' il prodotto; «montaggio in ceramica»
        k = list(re.finditer(r"\b(?:per|con|x|senza|e)\b", prima))
        in_fondo = (re.fullmatch(r"(?:\s*ø\S*)?(?:\s*(?:mm|cm))?\s*(?:,.*)?", t[m.end():])
                    and not re.search(r"\b(?:in|rivestit[ao])\s*$", prima))
        if k and "ø" not in prima[k[-1].end():].lower() and not in_fondo:
            continue                                   # «con anello acciaio», «per lastre in cartongesso»: di un'altra parte
        if m.group(1) in ("acciaio", "inox") and "finitura" in at and m.group(1) in at["finitura"]["valore"]:
            continue
        if m.group(1) == "inox" and re.search(r"\bacciaio\s*$", prima):
            continue
        val, testo = MAT_D[m.group(1)]
        at.setdefault("materiale", F(val, "descrizione"))
        if testo and testo != m.group(1):
            return t[:m.start()] + testo + t[m.end():]
        return t
    return t


def _analizza(cod, descr, riga):
    amb = []
    at = {}
    linea = (riga or {}).get("linea") or ""
    d = _riunisci(descr or "")
    d = " ".join(d.split())
    d = FIX.get(d, d)
    maiuscolo = not re.search(r"[a-zà-ù]", d)
    t = d.lower()
    # --- numeri d'articolo in testa / in coda ------------------------------------------------------------------------
    t = re.sub(r"^\*\*\s*", "", t)
    m = re.match(r"(?:geberit |geb\.?\s?)?(\d{3}\.\d{3}(?:\.[0-9a-z]{2}(?:\.\d)?)?|\d{5})(/ap\d{3})*\s+", t)
    rif = None
    if m:
        num = m.group(1)
        if cod.lower().startswith(num.replace(".", "") if "." not in cod else num) or cod.lower().startswith(num):
            t = t[m.end():]
        else:
            rif = m.group(0).strip()
            t = t[m.end():]
    t = re.sub(r"\.?\s*" + re.escape(cod.lower()) + r"$", "", t)
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = t.strip(" ,.")
    t, gamme = _gamma(t)
    gamma = " ".join(gamme) if gamme else None
    if gamma:
        at["tipo_base"] = F(gamma, "descrizione")
    tipo = t
    # --- misure ----------------------------------------------------------------------------------------------------------
    t = re.sub(r"(?<![\w.])d\.?\s?(?=\d)", "ø", t)                         # «D52MM», «D.90», «D 1 1/4"»
    t = re.sub(r"øø", "ø", t)
    t = re.sub(r'(?<![\d.,/])(\d) (\d/\d)"?(?=[\s,]|$)', r'\1.\2"', t)      # «1 1/2» -> «1.1/2"»
    t = re.sub(r'(?<=\d)"(?=[a-z]{2,})', '" ', t)
    t = re.sub(r'\bø\s?(\d+(?:\.\d/\d|/\d)?)"?\s?(f|m)\b(?!\w)', r'ø\1"\2', t)
    t = re.sub(r'\b(%s)\s?(f|m)\b' % INCH, r"\1\2", t)
    m = re.search(r"(ø\d+(?:,\d+)?)\s?x\s?l\.\s?(\d+)\s?mm\b", t)             # «Ø125xl.3000mm» (Silent-PP)
    if m:
        at["lunghezza"] = F(m.group(2) + " mm", "descrizione", float(m.group(2)), "mm")
        t = t[:m.start()] + "%s, lunghezza %s mm" % (m.group(1), m.group(2)) + t[m.end():]
    # rotoli e barre (prima di «L.»)
    m = re.search(r"\b(?:in )?(?:rotol[oi]|rot\.)\s?(?:l\s?)?(\d+)\s?m\b", t)
    if m:
        at["confezione"] = F("rotolo da %s m" % m.group(1), "descrizione")
        t = t[:m.start()].rstrip(" ,") + ", rotolo da %s m" % m.group(1) + t[m.end():]
    m = re.search(r"\b(?:in )?barr[ae] (?:l\.)?(\d+(?:,\d+)?)\s?m\b", t)
    if m:
        at["lunghezza"] = F("barra da %s m" % m.group(1), "descrizione", numero(m.group(1)) * 1000, "mm")
        t = t[:m.start()].rstrip(" ,") + ", barra da %s m" % m.group(1) + t[m.end():]
    m = re.search(r"\b(\d+) derivazioni\b", t)
    if m:
        at["n_derivazioni"] = F(m.group(1), "descrizione", float(m.group(1)), None)
    t = _misure(t, tipo, linea, at, amb)
    parole = re.findall(r"\b(maschio|femmina)\b", t)
    if parole and "maschio_femmina" not in at and len(set(parole)) == 1:
        at["maschio_femmina"] = F(parole[0], "descrizione")
    # pollici senza Ø: «Ø3/4"» già fatti; «1/2" f» dei braccialetti; «g 1.1/2"»
    m = re.search(r'(?<![\w/.Ø])(?:g ?)?(%s)(f|m)?(?![\w"])' % INCH, t)
    if m and "attacco" not in at:
        at["attacco"] = F(m.group(1) + ({"f": " F", "m": " M"}.get(m.group(2), "")), "descrizione", _poll(m.group(1)), '"')
    # lunghezze, altezze, dimensioni
    for rx, chiave, parola in [(r"\bl\.?\s?=?\s?(\d+(?:[.,]\d+)?)\s?(mm|cm|m)\b", "lunghezza", "lunghezza"),
                               (r"\bh\.?\s?=?\s?(\d+(?:[.,]\d+)?)\s?(mm|cm|m)\b", "altezza", "altezza")]:
        for m in list(re.finditer(rx, t))[:1]:
            n = numero(m.group(1).replace(".", ",")) if "." in m.group(1) and len(m.group(1).split(".")[1]) <= 2 else numero(m.group(1))
            u = m.group(2)
            at.setdefault(chiave, F("%s %s" % (it(n), u), "descrizione", n * {"mm": 1, "cm": 10, "m": 1000}[u], "mm"))
            t = t[:m.start()] + "%s %s %s" % (parola, it(n), u) + t[m.end():]
    m = re.search(r"\bh\.?\s?(\d+(?:,\d+)?)\s?(?:÷|-)\s?(\d+(?:,\d+)?)\s?(mm|cm)\b", t)
    if m:
        at.setdefault("altezza", F("%s÷%s %s" % (m.group(1), m.group(2), m.group(3)), "descrizione",
                                   numero(m.group(1)) * (10 if m.group(3) == "cm" else 1), "mm"))
        t = t[:m.start()] + "altezza %s÷%s %s" % (m.group(1), m.group(2), m.group(3)) + t[m.end():]
    m = re.search(r"\bb\.?\s?(\d+(?:[.,]\d+)?)\s?(cm|mm)\b", t)
    if m and "dimensioni" not in at:
        v = m.group(1).replace(".", ",")
        at["dimensioni"] = F("larghezza %s %s" % (v, m.group(2)), "descrizione")
        t = t[:m.start()] + "larghezza %s %s" % (v, m.group(2)) + t[m.end():]
    m = re.search(r"\bb\.\s?(\d+)\s?-\s?h\.\s?(\d+)\s?(cm|mm)\b", t)
    if m:
        at["dimensioni"] = F("%s x %s %s" % (m.group(1), m.group(2), m.group(3)), "descrizione")
        t = t[:m.start()] + "%s x %s %s" % (m.group(1), m.group(2), m.group(3)) + t[m.end():]
    m = re.search(r"(?<![\w.,Ø])(\d+(?:,\d+)?)\s?x\s?(\d+(?:,\d+)?)(?:\s?x\s?(\d+(?:,\d+)?))?\s?(mm|cm)\b", t)
    if m and "dimensioni" not in at:
        v = " x ".join(g for g in m.groups()[:3] if g) + " " + m.group(4)
        at["dimensioni"] = F(v, "descrizione")
        t = t[:m.start()] + v + t[m.end():]
    m = re.search(r"\bisolato (\d+)\s?mm\b", t)
    if m:
        at["coibentazione"] = F("spessore isolante %s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + "isolato, spessore isolante %s mm" % m.group(1) + t[m.end():]
    m = re.search(r"\bcavo (\d+(?:,\d+)?) m\b", t)
    if m:
        at["lunghezza_cavo"] = F(m.group(1) + " m", "descrizione", numero(m.group(1)) * 1000, "mm")
    # volume, tensione, frequenza, portata, pressione nominale, DN, filetto metrico
    m = re.search(r"\b(\d+(?:,\d+)?/\d+(?:,\d+)?|\d+(?:,\d+)?) ?l\b(?![/'])", t)
    if m:
        at["volume_acqua"] = F(m.group(1) + " l", "descrizione", numero(m.group(1).split("/")[0]), "l")
        t = t[:m.start()] + m.group(1) + " l" + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?)v/(\d+(?:,\d+)?)v/(\d+)hz\b", t)
    if m:
        at["tensione"] = F("%s/%s V" % (m.group(1), m.group(2)), "descrizione", numero(m.group(1)), "V")
        at["frequenza"] = F("%s Hz" % m.group(3), "descrizione", float(m.group(3)), "Hz")
        t = t[:m.start()] + "%s/%s V, %s Hz" % (m.group(1), m.group(2), m.group(3)) + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?(?:/\d+(?:,\d+)?)?)\s?(v|vac|vdc)\b", t)
    if m and "tensione" not in at:
        suf = {"v": "V", "vac": "V AC", "vdc": "V DC"}[m.group(2)]
        at["tensione"] = F("%s %s" % (m.group(1), suf), "descrizione", numero(m.group(1).split("/")[0]), "V")
        t = t[:m.start()] + "%s %s" % (m.group(1), suf) + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?)\s?hz\b", t)
    if m and "frequenza" not in at:
        at["frequenza"] = F("%s Hz" % m.group(1), "descrizione", numero(m.group(1)), "Hz")
    m = re.search(r"\b(\d+(?:,\d+)?)\s?l/s\b", t)
    if m:
        at["portata"] = F("%s l/s" % m.group(1), "descrizione", numero(m.group(1)) * 3.6, "m³/h")
        t = t[:m.start()] + "%s l/s" % m.group(1) + t[m.end():]
    m = re.search(r"\bpn ?(\d+(?:,\d+)?)\b", t)
    if m:
        at["pn"] = F("PN" + m.group(1), "descrizione", numero(m.group(1)), "PN")
    m = re.search(r"\bdn ?(\d+)\b", t)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
    m = re.search(r"\bm(\d+)(?:/m(\d+))?\b(?!x)", t)
    if m and "attacco" not in at and re.search(r"\b(?:vite|barra filettata|manicotto|dado)\b", t[:m.start()] + " " + tipo):
        at["attacco"] = F("M%s" % m.group(1) + ("/M%s" % m.group(2) if m.group(2) else ""), "descrizione", float(m.group(1)), "M")
    # tipo di giunzione scritto
    if re.search(r"\ba saldare\b|\bda saldare\b", t):
        at["tipo_raccordo"] = F("a saldare", "descrizione")
    # --- finitura, materiale ---------------------------------------------------------------------------------------------
    t, span = _finitura(t, at)
    t = _materiale(t, at, span)
    # --- ricambio per un altro articolo ------------------------------------------------------------------------------------
    if rif:
        t = t + ", per art. " + rif
        at["compatibilita"] = F("art. " + rif, "descrizione")
    m = re.search(r"\bper (?:l')?art\.\s?(\d{3}\.\d{3}(?:\.\w\w\.\d)?)", t)
    if m and "compatibilita" not in at:
        at["compatibilita"] = F("art. " + m.group(1), "descrizione")
    tronca = _tronca(descr or "")
    if tronca:
        amb.append("Descrizione troncata («%s» in fondo, parola tronca): lasciata com'e' nel nome" % tronca)
    # --- nome --------------------------------------------------------------------------------------------------------------
    nome = _maiuscole(t)
    if gamma and not re.search(r"(?<!\w)%s(?!\w)" % re.escape(gamma), nome, re.I):
        nome += ", " + gamma
    nome = re.sub(r"\s{2,}", " ", nome)
    nome = re.sub(r"\s+,", ",", nome)
    nome = re.sub(r",\s*,", ",", nome).strip(" ,")
    nome = nome[:1].upper() + nome[1:]
    for k in ("finitura", "colore", "compatibilita", "tipo_base"):
        if k in at:
            at[k]["valore"] = _come_nel_nome(at[k]["valore"], nome)
    nome, at = fonti.integra(cod, nome, at, amb)
    AMB_LOC.extend(amb)
    return nome, at


def _come_nel_nome(v, nome):
    i = nome.lower().find(v.lower())
    return nome[i:i + len(v)] if i >= 0 else v


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUI = []


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in dict.fromkeys(AMB_LOC)]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
