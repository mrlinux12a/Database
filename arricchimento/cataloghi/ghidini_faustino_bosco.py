# -*- coding: utf-8 -*-
"""Catalogo "Ghidini Faustino Bosco" (bozza: regole di lettura della descrizione)."""
import re

from ..comuni import F, it, numero

VUOLE_RIGA = True

# --- scioglimento delle abbreviazioni (testo minuscolo, in ordine) -----------------------------------------------------
SCIOGLI = [
    (r"\s+", " "),
    (r"\bacciao\b", "acciaio"),
    (r"\bconcord\.(?=t/)", "concord "),
    (r"\bsif\.\s*in tubo\b", "sifone tubolare"),          # «Sif.in Tubo»: «560 Tubolare», «Sifone a tubo» sul sito
    (r"\bispez\.\s*", "ispezione "),
    (r"\bx eccent\.", "per tubo eccentrico"),
    (r"\breg\.\s*12\b", "regolabile 12 cm"),             # «Reg.12»: «regolabile cm. 12» sulle pagine 529N/539N/549N
    (r"\b(guarnizion[ei](?: pvc| fasit)?) bicchiere\b", r"\1 per bicchiere"),
    (r"\bbicchiere art\.", "per bicchiere art."),
    (r"\bc/viti art\.", "con viti per art."),        # «m/concord.t/25», «Sif.bott.t/25», «Col.vas.t/rig.»
    (r"\ba/l\.\s*", "attacco lavatrice "),
    (r"\bsif\.\s*s\s+", "sifone a S "),
    (r"\blavatr\./", "lavatrice/"),
    (r"\bc/or\.", "con or"),
    (r"\bpilettone sif\.\s*", "pilettone sifonato "),
    (r"\bpil\.\s*sif\.\s*", "piletta sifonata "),
    (r"\bpil\.\s*doccia\s+sif\.\s*snod\.\s*", "piletta per doccia con sifone snodato "),
    (r"\bpil\.\s*doccia\s+sif\.\s*mod\.\s*", "piletta per doccia sifonata modello "),
    (r'\bsif\.\s*"tipo"', 'sifone modello Tipo'),
    (r"\bsif\.?\s*s\s+m/", "sifone a S modello "),
    (r"\bsif\.\s*a\s+s\b", "sifone a S"),
    (r"\bsif\.\s*bott\.\s*", "sifone a bottiglia "),
    (r"\bsif\.\s*lav\.\s*col\.\s*", "sifone a colonna per lavabo "),
    (r"\bsif\.\s*lav\.\s*", "sifone per lavabo "),
    (r"\bsif\.\s*inc\.\s*", "sifone a incasso per "),
    (r"\bsif\.\s*snod\.\s*", "sifone snodato "),
    (r"\bsif\.\s*", "sifone "),
    (r"\bpil\.\s*sif\.\s*", "piletta sifonata "),
    (r"\bpil\.\s*simp\.\s*", "piletta Simplex "),
    (r"\bpil\.\s*pav\.\s*", "piletta a pavimento "),
    (r"\bpozz\.\s*pav\.\s*", "pozzetto a pavimento "),
    (r"\bpozzetto pav\.\s*", "pozzetto a pavimento "),
    (r"\bpil\.\s*|\bpil\b", "piletta "),
    (r"\bcol\.\s*vas\.\s*", "colonna vasca "),
    (r"\bcol\.\s*vasca\b", "colonna vasca"),
    (r"\bracc\.\s*", "raccordo "),
    (r"\bguarn(?:iz)?\.\s*|\bguarn\b", "guarnizione "),
    (r"\bros\.\s*(?=\d)", "rosone "),
    (r"\br/(?=836)", "rosone "),
    (r"\bt/(\d+)\s*cm\.?", r"tubo \1 cm"),
    (r"\bt/(\d+)(?!\d)", r"tubo \1 cm"),
    (r"\bt/p\.\s*", "troppopieno "),
    (r"\bt/pieno\b", "troppopieno"),
    (r"\bt/ott(?:one)?\.?", "tubo in ottone"),
    (r"\bt/pp\b", "tubo in PP"),
    (r"\bt/fles\.\s*", "tubo flessibile "),
    (r"\bt/rig\.\s*", "tubo rigido "),
    (r"\btap\.\s*", "tappo "),
    (r"\bm/(?=\w)", "modello "),
    (r"\bmod\.\s*|\bmod\b", "modello "),
    (r"\bc/d\s+s/curva\b", "con dado senza curva"),
    (r"\bs/d\.?\s*(?:e|s/)\s*c(?:od)?\.?(?=\s|$)", "senza dado e codolo"),
    (r"\bs/d\s+s/c\b", "senza dado e codolo"),
    (r"\bctp\b", "con troppopieno"),
    (r"\bstp\b", "senza troppopieno"),
    (r"\bc/", "con "),
    (r"\bs/", "senza "),
    (r"\b1\s*v\.\s*", "1 via "),
    (r"\b2\s*v\.\s*", "2 vie "),
    (r"\ba/l\.\s*", "attacco lavatrice "),
    (r"\ba/lav\.\s*", "attacco lavatrice "),
    (r"\batt\.\s*lav(?:at)?\.?\s*", "attacco lavatrice "),
    (r"\batt\.\s*lavat\b", "attacco lavatrice"),
    (r"\blavatr\.\s*", "lavatrice "),
    (r"\bper lav\.\s*", "per lavello "),
    (r"\bper sif\.\s*(pp|ottone)\b", r"per sifone in \1"),
    (r"\bcomp\.\s*(?:x|per)\s*", "completo per "),
    (r"\buniv\.\s*", "universale "),
    (r"\bper lav/inox\b", "per lavello inox"),
    (r"\bpil\.\s*lav\./bidet\b", "piletta per lavabo/bidet"),
    (r"\blav\./bidet\b|\blav/bid\b", "lavabo/bidet"),
    (r"\blav/bidet\b", "lavabo/bidet"),
    (r"\blavabo\b", "lavabo"),
    (r"\busc\.\s*snod\.\s*", "uscita snodata "),
    (r"\busc\.\s*", "uscita "),
    (r"\bsnod\.\s*", "snodato "),
    (r"\brac\.\s*fil\.\s*", "raccordo filettato "),
    (r"\bg/piana\b", "guarnizione piana"),
    (r"\bg/quadra\b", "griglia quadra"),
    (r"\bg/m\b", "ghiera maggiorata"),
    (r"\bghiera magg\.", "ghiera maggiorata"),
    (r"\bscar\.\s*libero\b|\bsc\.\s*libero\b|\bscar/libero\b", "scarico libero"),
    (r"\bscar\.\s*aut\.\s*", "scarico automatico "),
    (r"\bscar\.\s*dir\.\s*", "scarico diritto "),
    (r"\bscar\.\s*cur\.\s*", "scarico curvo "),
    (r"\bdirit\.\s*", "diritto "),
    (r"\bcurvo d\.", "curvo d."),
    (r"\bfil\.\s*", "filettato "),
    (r"\bfilet\.\s*", "filettato "),
    (r"\bentr\.\s*", "entrate "),
    (r"\bbicch\.\s*|\bbic\.\s*", "bicchiere "),
    (r"\bcest\.\s*", "cestello "),
    (r"\bcod\.\s*$", "codolo"),
    (r"\bcod/dir\.", "codolo diritto"),
    (r"\bcod/(abs|pehd)\b", r"codolo in \1"),
    (r"\bmanic\.\s*", "manicotto "),
    (r"\bmecc\.\s*x\b", "meccanismo per"),
    (r"\bmecc\.\s*", "meccanismo "),
    (r"\bott\.\s*cromato\b", "ottone cromato"),
    (r"\bott\.\s*crom(?:\.|\b)\s*|\bott\.\s*cr\.\s*|\bot\.\s*crom(?:\.|\b)\s*|\bot\.\s*cr\.\s*", "ottone cromato "),
    (r"\bcrom\.\s*|\bcr\.\s*", "cromato "),
    (r"\bacc\.\s*cromato\b", "acciaio cromato"),
    (r"\bacc\.\s*cr\.\s*", "acciaio cromato "),
    (r"\bott\.\s*|\bot\.\s*", "ottone "),
    (r"\bott/rame\b", "ottone/rame"),
    (r"\bpoliprop\.\s*", "polipropilene "),
    (r"\bplast\.\s*", "plastica "),
    (r"\bp\.p\.", "PP"),
    (r"\bpp\.\s*", "PP "),
    (r"\bpehd\.\s*", "PEHD "),
    (r"\binox\.\s*", "inox "),
    (r"\bguarnizione\.\s*", "guarnizione "),
    (r"\bdist\.\s*", "distanziale "),
    (r"\bfem\.\s*", "femmina "),
    (r"\bmas\.\s*", "maschio "),
    (r"\bmas/femm\b", "maschio/femmina"),
    (r"\bmaschio/masch\b", "maschio/maschio"),
    (r"\bf\.\s*(?=\d)", "F "),
    (r"\bm\.\s*(?=\d)", "M "),
    (r"\bcm\.\s*", "cm "),
    (r"\bmm\.\s*", "mm "),
    (r"\bh\.\s*mm\.?\s*(\d+(?:[.,]\d+)?)", r"altezza \1 mm"),
    (r"\bh\.\s*(\d+(?:[.,]\d+)?)\s*mm\.?", r"altezza \1 mm"),
    (r"\bd\.\s*(\d)", r"Ø\1"),
    (r"\bd\s+(\d)", r"Ø\1"),
    (r"\bart\.\s*", "art. "),
    (r"\bx\s+art\.", "per art."),
    (r"\bx\s+(?=\d{3})", "per art. "),
    (r"\bper (?=\d{3}\b)", "per art. "),
    (r"\bx\s+(?=tappi|sifone|bicchiere|pil|eccent|serie)", "per "),
    (r"\breg\.\s*(\d+)", r"regolabile \1"),
    (r"\bopac?\b|\bop\.?(?=\s|$)", "opaco"),
    (r"\bspazio\b", "Spazio"),
    (r"\bin & out\b", "In & Out"),
    (r'"in & out"', '"In & Out"'),
    # accordi e piccole correzioni
    (r"\b(curva|flangia|griglia|ghiera|guarnizione|prolunga|riduzione|colonna) filettato\b", r"\1 filettata"),
    (r"\b(curva|flangia|griglia|ghiera|guarnizione|prolunga|riduzione|colonna)( \w+)? cromato\b", r"\1\2 cromata"),
    (r"\bros\.\s*", "rosone "),
    (r"\babs cr\b", "ABS cromato"),
    (r"\balta mm (\d+)", r"altezza \1 mm"),
    (r"\bsifone a s\b", "sifone a S"),
    (r"\bsifone s fuso\b", "sifone a S fuso"),
    (r"^(\s*)(sifone|piletta|pilettone)( a bottiglia| a S| a colonna| sifonata)? (lavabo/bidet|lavabo|bidet|vasca|doccia|"
     r"lavello)\b", r"\1\2\3 per \4"),
    (r"\bmm (\d+(?:x\d+)?)", r"\1 mm"),
    (r"\b(guarnizion[ei](?: pvc| fasit)?) bicchiere\b", r"\1 per bicchiere"),
    (r"\bsifone tubolare acciaio cromato\b", "sifone tubolare in acciaio cromato"),
    (r"\bcm (\d+)[.,](\d+) x (\d+)", r"\1,\2 x \3 cm"),
    (r"\broson\b", "rosone"),
    (r"\bcass\.\s*(?=\d)", "cassetta "),
]
_SCIOGLI = [(re.compile(a, re.I), b) for a, b in SCIOGLI]


def sciogli(descr):
    t = " " + descr.strip() + " "
    for rx, sost in _SCIOGLI:
        t = rx.sub(sost, t)
    return " ".join(t.split())


# --- maiuscole: sigle dei materiali, modelli (gamma) -------------------------------------------------------------------
SIGLE = {"pp": "PP", "pehd": "PEHD", "abs": "ABS", "pvc": "PVC", "or": "O-ring", "inox": "inox"}
MODELLI = [   # (parola minuscola nel testo, nome del modello) - in ordine: «sofia quadro» prima di «sofia»
    ("sofia quadro", "Sofia Quadro"), ("sofia", "Sofia"), ("concord", "Concord"), ("ghidini", "Ghidini"),
    ("melania", "Melania"), ("brigitte", "Brigitte"), ("serena", "Serena"), ("golf", "Golf"), ("globo", "Globo"),
    ("continental", "Continental"), ("universal", "Universal"), ("euro", "Euro"), ("polo", "Polo"), ("cobra", "Cobra"),
    ("lyon", "Lyon"), ("astra", "Astra"), ("sole", "Sole"), ("mundial", "Mundial"), ("star", "Star"),
    ("molecola", "Molecola"), ("francese", "Francese"),("gattinara", "Gattinara"),
    ("slimmy", "Slimmy"), ("lillo", "Lillo"), ("pipeflex", "Pipeflex"), ("tipo", "Tipo"), ("2000", "2000"),
    ("rapido", "Rapido"),
]


def maiuscole(t):
    t = t.lower()
    t = re.sub(r"\b(pp|pehd|abs|pvc|or)\b", lambda m: SIGLE[m.group(1)], t)
    t = t.replace("in & out", "In & Out").replace("crea spazio", "Crea Spazio")
    for k, v in MODELLI:
        t = re.sub(r"(?<![\w/])%s(?![\w/])" % re.escape(k), v, t)
    t = re.sub(r"\bø", "Ø", t)
    t = re.sub(r"\ba s\b", "a S", t)
    t = re.sub(r"\bsimplex\b", "Simplex", t)
    t = re.sub(r"\bfasit\b", "Fasit", t)                 # materiale delle guarnizioni (nome commerciale)
    return t[:1].upper() + t[1:]


# --- attributi letti dal nome --------------------------------------------------------------------------------------------
MATERIALI = [("PEHD", "PEHD"), ("PP", "polipropilene"), ("polipropilene", "polipropilene"), ("ABS", "ABS"),
             ("PVC", "PVC"), ("ottone/rame", "ottone/rame"), ("ottone", "ottone"), ("acciaio", "acciaio"),
             ("rame", "rame"), ("gomma", "gomma"), ("moplen", "Moplen"), ("plastica", "plastica"), ("inox", "inox")]
POLL = {"1": 1.0, '1"1/4': 1.25, '1"1/2': 1.5, '1"': 1.0}


def pollici(t):
    """1"1/2 -> ('1.1/2"', 1.5) ; 1" -> ('1"', 1.0)"""
    m = re.fullmatch(r'(\d+)"\s?(\d+)/(\d+)', t.strip()) or re.fullmatch(r'(\d+)\s?["″”]?\s?(\d+)/(\d+)', t.strip())
    if m:
        a, b, c = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return '%d.%d/%d"' % (a, b, c), a + b / c
    m = re.fullmatch(r'(\d+)\s?["″”]', t.strip())
    if m:
        return '%s"' % m.group(1), float(m.group(1))
    return None


def _pollici_nel_nome(nome):
    """1"1/2 -> Ø1.1/2"  (come scrivono gli altri cataloghi), anche F 1"1/2 M 1"1/4 -> Ø1.1/2"F x 1.1/4"M"""
    def sost(m):
        p = pollici(m.group(2))
        return "Ø" + p[0] + (m.group(1).strip().upper() if m.group(1) else "")
    nome = re.sub(r'\b([FM]\s)?(\d"(?:\s?\d/\d)?)(?!\w)', lambda m: "Ø" + pollici(m.group(2))[0] +
                  (m.group(1).strip() if m.group(1) else ""), nome)
    # «ØF…» non serve: la lettera va dopo il pollice: «F Ø1.1/2"» -> «Ø1.1/2"F»
    nome = re.sub(r'Ø(\d[\d./]*")([FM])', r"Ø\1\2", nome)
    return nome


def leggi(nome):
    """Attributi scritti nel nomeV1 (origine descrizione)."""
    at = {}
    n = nome
    # Ø (uscita / tubo): Ø40, Ø40/50
    m = re.search(r"Ø(\d+(?:[.,]\d+)?(?:/\d+)?)(?![\d\"./])", n)
    if m:
        d = m.group(1)
        nota = " (uscita)" if re.search(r"\b(?:uscita(?: snodata)?|sifone(?: snodato)?(?: PEHD)?)\s*$", n[:m.start()]) \
            and re.match(r"(?i)(piletta|pozzetto|sifone)", n) else ""
        at["diametro"] = F(d + " mm" + nota, "descrizione", numero(d.split("/")[0]), "mm")
    # attacco in pollici: Ø1.1/2" · Ø1.1/2"F x Ø1.1/4"M
    pp = re.findall(r'(?:Ø|(?<=[FM]x))(\d+(?:\.\d/\d)?)"([FM])?', n)
    if pp:
        testo = " x ".join(p + '"' + (" " + {"F": "F", "M": "M"}[l] if l else "") for p, l in pp)
        num = float(pp[0][0].split(".")[0]) + (eval(pp[0][0].split(".")[1]) if "." in pp[0][0] else 0)
        at["attacco"] = F(testo.replace(' F', 'F').replace(' M', 'M'), "descrizione", num, '"')
        lettere = [l for _, l in pp if l]
        if lettere:
            at["maschio_femmina"] = F("/".join({"F": "femmina", "M": "maschio"}[l] for l in lettere), "descrizione")
    # vie
    m = re.search(r"\b([123]) (via|vie)\b", n)
    if m:
        at["vie"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione", float(m.group(1)), "vie")
    # tubo di uscita «lunghezza 25 cm»
    m = re.search(r"\blunghezza (\d+(?:,\d+)?) cm\b", n)
    if m:
        v = numero(m.group(1)) * 10
        at["lunghezza"] = F("%s mm" % it(v), "descrizione", v, "mm")
    m = re.search(r"\baltezza (\d+(?:,\d+)?) mm\b", n)
    if m:
        at["altezza"] = F("%s mm" % m.group(1), "descrizione", numero(m.group(1)), "mm")
    # modello -> gamma
    m = re.search(r", (modello [A-Z0-9][\w ]*)$", n)
    if m:
        at["tipo_base"] = F(m.group(1), "descrizione")
    return at


def ristruttura(t):
    """«modello X» in fondo dopo una virgola; «tubo 25 cm» dei sifoni = tubo di uscita (pagine del sito: «TUBO DI USCITA
    cm. 25»)."""
    mod = None
    t = re.sub(r'\b([fm]) (Ø?\d)', lambda m: m.group(1).upper() + " " + m.group(2), t)
    for k, v in MODELLI:
        if re.match(r"(?i)guarnizion", t):         # «Guarnizione per bicchiere modello Concord»: e' la compatibilita'
            break
        m = re.search(r"(?<!per )(?<!serie )(?<!/)(?:\bmodello )?\"?\b%s\b\"?(?![\w/])" % re.escape(v), t)
        if m and v not in ("Pipeflex",):
            mod = v
            t = (t[:m.start()] + t[m.end():]).strip()
            break
    t = _pollici_nel_nome(t)
    t = re.sub(r'(Ø[\d./]+"[FM])\s+Ø', r"\1x", t)           # Ø1.1/2"Fx1.1/4"M (un gruppo solo, come negli altri cataloghi)
    if re.match(r"(?i)sifone", t):
        t = re.sub(r"\btubo (\d+) cm\b", r"tubo di uscita lunghezza \1 cm", t)
        t = re.sub(r"(?<! a) tubo in (ottone|PP)\b", r", tubo di uscita in \1", t)   # non «Sifone a tubo in PP»     # «T/ottone», «T/pp»: sito «TUBO DI USCITA IN …»
        t = re.sub(r"\b(tubo di uscita) (lunghezza \d+ cm) (acciaio cromato)\b", r"\1 in \3 \2", t)
    t = " ".join(t.split())
    if mod:
        t = t.rstrip(" ,") + ", modello " + mod
    t = re.sub(r'\s*""\s*', " ", t)
    t = re.sub(r"\b(?:in )?PP\b", "in polipropilene", t)      # «Pp», «P.p.», «In Pp»: come gli altri cataloghi
    return " ".join(t.split())


# materiale dell'articolo: scritto subito dopo il tipo («Codolo PEHD», «Rosone PP», «Tubo ottone cromato», «Ghiera in
# ABS», «Morsetto per vaso in gomma»), NON quello di una parte («sifone … tubo in PP», «codolo … con dado ottone»,
# «guarnizione per sifone ottone»)
_MAT = r"(PEHD|PP|polipropilene|ABS|PVC|ottone/rame|ottone|acciaio|rame|gomma|moplen|plastica|inox)"
MAT_TESTO = {"PP": "polipropilene", "moplen": "Moplen"}


def materiale(nome):
    if not re.match(r"(?i)(sifone|piletta|pilettone|pozzetto|colonna)", nome):
        resto = re.sub(r"\bcon (?:dado|ghiera|ghiere|viti|2 manicotti|guarnizion\w+|O-ring)\b[^,]*|\bper\b.*", "", nome)
        m = re.search(r"\b(?:in )?" + _MAT + r"\b", resto)
        return MAT_TESTO.get(m.group(1), m.group(1)) if m else None
    testa = re.split(r"\b(?:con|senza|tubo(?! a squadra| liscio| ottone| in| PP| pieghevole| con)|codolo(?! PEHD| diritto)|"
                     r"guarnizione(?! )|piletta(?= )|bicchiere|ghiera(?! )|,|per|attacco)\b", nome)[0]
    if re.match(r"(?i)(sifone|piletta|pilettone|pozzetto|colonna)", nome):
        # sifoni, pilette, pozzetti, colonne: solo «in PEHD», «in plastica», «PP» subito dopo il tipo
        m = re.search(r"\b(?:in )?" + _MAT + r"\b", testa)
        if m and not re.search(r"\b(?:con|tubo|sifone|uscita)\b[^,]*$", testa[:m.start()]):
            return MAT_TESTO.get(m.group(1), m.group(1))
        return None
    m = re.search(r"\b(?:in )?" + _MAT + r"\b", testa)
    return MAT_TESTO.get(m.group(1), m.group(1)) if m else None


COMP = r"\bper ((?:lavabo/bidet|lavabo|bidet|vasca|doccia|lavello inox|lavello|lavatrice/asciugatrice|" \
       r"sifone lavatrice Cobra/Polo|bicchiere modello \w+|tubo eccentrico|lavatrice|piastra inox|canalina doccia|vaso|" \
       r"Slimmy|art\. \d+(?:\s?[-/]\s?\d+)*(?:ssc)?|piletta \d+(?: \d+)?|serie 2000|sifone (?:condensa|lavatrice|lavello|in PP|in ottone)|" \
       r"tappi ispezione|bicchiere, modello \w+|eccentrico))"


# nomi scritti a mano dove le regole non bastano (solo testo della descrizione; abbreviazioni sciolte con la pagina del sito
# dove la riga della tabella le scrive per intero). extra: mf = maschio/femmina, amb = frasi di ambiguita', d40 = Ø senza «D.»
_U4050 = ("«40/50» scritto senza «D.» (es. «Usc.40/50»): preso come Ø40/50 dell'uscita, come le sorelle che scrivono "
          "«Usc.d.40/50» e come il sito («USCITA ORIENTABILE 40/50»)")
_DADO = ("«h 15.5» e' l'altezza del dado in ottone (sito: «CON DADO IN OTTONE H. 15.5 mm.»), non del codolo: nessun attributo, "
         "lasciata nel nome come «dado H 15,5 mm»")
FIX = {
    "422": ("Sifone per lavatrice esterno, modello Rapido", {}),     # «Sif.lav.»: lavatrice (sito «SIFONE LAVATRICE ESTERNO»)
    "2363": ("Attacco doppio per lavatrice/asciugatrice", {}),
    "2364C": ("Raccordo completo per sifone condensa", {}),         # «Comp.»: «RACCORDO COMPLETO» sul sito
    "2364P": ("Raccordo completo per sifone lavatrice", {}),
    "2364S": ("Tappo di ispezione art. 115/120/121", {}),
    "2360A": ("Piastra per sifone lavatrice Cobra/Polo", {}),
    "382": ("Griglia universale con valvola antiriflusso", {}),
    "383": ("Tappo universale con ombrello Ø125", {}),
    "386": ("Ghiera inox con guarnizione e foglio impermeabilizzante", {}),   # «foglio Impe»: «foglio impermeabilizzante EPDM»
    "387": ("Colonna per vasca con scarico automatico, in plastica", {}),
    "387E": ("Colonna per vasca con scarico automatico, in plastica, con erogazione", {}),   # «c/erog»: «CON EROGAZIONE AL TROPPO PIENO»
    "385": ('Colonna per vasca con tubo flessibile, tappo "In & Out" in ottone cromato', {}),
    "385A": ('Colonna per vasca con tubo flessibile, tappo "In & Out" in ABS cromato', {}),
    "385R": ('Colonna per vasca con tubo rigido, tappo "In & Out" in ottone cromato', {}),
    "772112": ('Colonna in ottone/rame per vasca, tappo "In & Out"', {}),
    "388": ("Piletta per vasca in plastica", {}),
    "497114": ('Piletta per lavabo/bidet con troppopieno, tappo "In & Out", rosetta nichelata', {}),   # «R/nich.» (sito)
    "497114STP": ('Piletta per lavabo/bidet senza troppopieno, tappo "In & Out", rosetta nichelata', {}),
    "395112P": ("Sifone per vasca snodato in polipropilene, raccordo filettato Ø40, dado in polipropilene", {}),   # «D/pp» (sito)
    "373": ("Pozzetto a pavimento in PEHD, 3 entrate Ø40, uscita Ø50", {"d": ("50 mm (uscita), entrate 40 mm", 50.0)}),
    "8452040P": ("Tubo in polipropilene con battente, ghiera gall. e rosone", {
        "amb": ["«Gall.» non spiegato (il sito dice solo «CON GHIERA E ROSONE»): lasciato nel nome"]}),
    "1858S1": ("Solo codolo curvo 75 mm", {
        "amb": ["«75 mm» del codolo curvo (sito «mm. 75 x D. 26»): lunghezza? altezza? Nessun attributo, lasciato nel nome"]}),
    "1860112": ("Codolo PEHD Ø40 con dado in ottone H 15,5 mm", {"amb": [_DADO]}),
    "1860114": ("Codolo PEHD Ø40 con dado in ottone H 15,5 mm", {"amb": [_DADO]}),
    "40432": ("Codolo diritto PVC con dado in ottone H 15,5 mm", {"amb": [_DADO]}),
    "6237070S": ("Piletta sifonata per doccia senza dado e codolo H.70", {
        "amb": ["«H.70» senza unita' (anche il sito «D. 70 H. 70»): nessuna altezza, lasciato nel nome"]}),
    "6237080S": ("Piletta sifonata per doccia senza dado e codolo H.70", {
        "amb": ["«H.70» senza unita' (anche il sito «D. 80 H. 70»): nessuna altezza, lasciato nel nome"]}),
    "350": ("Sifone per bidet Ø40, tubo di uscita lunghezza 30 cm, modello Tipo", {}),   # «Cm.30»: «TUBO DI USCITA cm. 30»
    "35032": ("Sifone per lavabo/bidet, uscita Ø32, tubo di uscita lunghezza 30 cm, modello Tipo", {}),
    "3503240EC": ("Sifone per bidet con eccentrico 32/40, modello Tipo", {}),
    "3500": ("Sifone per doccia con piletta, uscita Ø40/50, modello Lyon", {"amb": [_U4050]}),
    "3530": ("Piletta per doccia, uscita Ø40/50, modello Lyon", {"amb": [_U4050]}),
    "36280I": ("Piletta per doccia con sifone PEHD Ø40/50, guarnizione piana", {"amb": [_U4050]}),
    "370115": ("Piletta per doccia, uscita snodata Ø40/50, modello Mundial", {"amb": [_U4050]}),
    "23751": ("Guarnizione spugna per art. 565/570 55 x 33 mm", {}),        # «55x33»: «mm. 55 x 33» sul sito
    "2375114": ("Guarnizione spugna per art. 565/570 62 x 42 mm", {}),
    "8211": ("Prolunga in ottone altezza 50 mm", {}),                         # «Mm.50»: «H. 50 mm.» sul sito
    "821114": ("Prolunga in ottone altezza 50 mm", {}),
    "1857M": ('Raccordo femmina Ø1.1/4" x Ø40 maschio in polipropilene', {"mf": "femmina/maschio"}),
    "495": ("Troppopieno per lavabo in ottone cromato", {}),
    "2365": ("Raccordo lavatrice per sifone lavello in polipropilene", {}),
    "8472032": ("Tubo in ottone con battente e attacco lavatrice", {}),
    "848": ("Raccordo maschio/femmina filettato con attacco lavatrice", {}),
    "580S": ("Raccordo 90° maschio/maschio con 2 ghiere", {"mf": "maschio/maschio"}),
    "2395CAN": ("Filtro e sifone per canalina doccia", {}),
}


def _finitura(nome):
    t = nome if re.match(r"(?i)tappo", nome) else re.sub(r"(?i)\btappo\b[^,]*", "", nome)   # il tappo della colonna/piletta
    for rx, fin in ((r"\bnero opaco\b", "nero opaco"), (r"\bbianco opaco\b", "bianco opaco"),
                    (r"\blucido cromato\b", "lucido cromato"), (r"\bcromat[oa]\b", "cromato")):
        if re.search(rx, t):
            return fin
    return None


def analizza(cod, descr, riga=None):
    amb = []
    if cod in FIX:
        nome, x = FIX[cod]
        amb += x.get("amb", [])
    else:
        nome, x = ristruttura(maiuscole(sciogli(descr))), {}
    at = leggi(nome)
    if "mf" in x:
        at["maschio_femmina"] = F(x["mf"], "descrizione")
    if "d" in x:
        at["diametro"] = F(x["d"][0], "descrizione", x["d"][1], "mm")
    m = re.search(r"\b(\d+(?:,\d+)?) ?x ?(\d+(?:,\d+)?) (mm|cm)\b", nome)
    if m:
        at["dimensioni"] = F("%s x %s %s" % m.groups() + (" (bicchiere)" if "bicchiere" in nome else ""), "descrizione")
    mat = materiale(nome)
    if mat:
        at["materiale"] = F(mat, "descrizione")
    fin = _finitura(nome)
    if fin:
        at["finitura"] = F(fin, "descrizione")
    m = re.search(r"\b(bianc[oa]|ner[oa])\b(?! opaco)", nome)
    if m and "finitura" not in at:
        at["colore"] = F(m.group(1)[:-1] + "o", "descrizione")
    m = re.search(COMP, nome)
    if m:
        at["compatibilita"] = F(m.group(1), "descrizione")
    at = ghidini_faustino_bosco_fonti.integra(cod, nome, at, amb)
    if cod not in ghidini_faustino_bosco_fonti.CODICI:
        amb.append("Codice non trovato nelle tabelle del sito ghidini-sifoni.it: nessun dato del sito")
    _amb.registra(AMBIGUE, cod, nome, at, [(lambda c, n, a, t=t: True, t) for t in amb])
    return nome, at


from .. import ambiguita as _amb  # noqa: E402
from . import ghidini_faustino_bosco_fonti  # noqa: E402

AMBIGUE = {}
