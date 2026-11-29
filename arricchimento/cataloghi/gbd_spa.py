# -*- coding: utf-8 -*-
"""Catalogo "GBD SPA" (G.B.D. S.p.A., Villa Guardia CO). 998 articoli di canne fumarie e canali da fumo:
monoparete inox PL (anche bianco B/PL, color rame CRM/PL, nero per pellet N/PL), doppia parete inox nero N/CA, tubazione
flessibile inox FO, monoparete rigido in PP PR, tubazione flessibile PP PF (anche «Easy»), coassiali PP-inox PC e
PP-acciaio/alluminio CB, monoparete in acciaio porcellanato nero SP e LS, e i loro accessori.

Come e' fatta la descrizione: 40 caratteri (prima riga) + un pezzo di una seconda riga di 40 caratteri, che quasi sempre e'
la CODA TRONCATA di un testo piu' lungo («Pl 100 Cappa Antivento A Botte          100», «… Ispezione Con Tappo   Op D.100»,
«… Piastra Di Esalazione/ventilaz.  Ilazione»). La seconda riga si usa solo se e' un testo intero in `CODA` (es. «X Pellet
Nero Opaco», «C/smalto Porc. Nero Opaco», «Eccentrico», «Immergas»); le altre si buttano (avanzi senza senso: «Gna»,
«Oparete», «Ero D.100», «6l/ti»). Se una coda buttata scrive un diametro «D.xx» diverso dal Ø dell'articolo: frase di
ambiguita'.

Prima riga: SIGLA della serie + Ø (+ altri numeri del codice) + tipo di prodotto abbreviato.
  * sigla -> `tipo_base` «serie PL», «serie CRM/PL», «serie N/CA»... in fondo al nomeV1 (= serie del sito «Uniplus PL»,
    «Plasterm PR»...; vedi gbd_spa_fonti.py). «S/…» (S/PL RING, S/TAPPO) = ricambio della serie scritta dopo.
  * Ø = ultimo numero della sigla («Pl 100», «Plt 45 130», «Pf 10-60», «Pc 60/100» = coassiale interno/esterno): il sito
    elenca i diametri delle serie in mm (Ø 60…350, «Ø n 60 / Ø e 100»). Confrontato con il numero finale del codice
    (PLG 45-100): se diversi, frase di ambiguita'.
  * «Diritto 450 Mm Utili» -> «Elemento diritto 450 mm utili», lunghezza «450 mm (utile)»; «Rotolo 25 M» -> confezione «rotolo
    da 25 m» + lunghezza; «"taglio Al Mt"» -> «al metro»; «L=330 Mm» -> lunghezza; «Regolabile 70-370 Mm» -> lunghezza
    «70÷370 mm»; staffe «Regolab. 30-55 Mm» e regolatori di tiraggio «10-35 Pa» -> campo_regolazione.
  * Riduzioni/aumenti «120m-100f» -> «Ø120M-100F» (diametro «120 x 100 mm», maschio/femmina). «110ml-120f», «160lm-180f»:
    «ml»/«lm» non spiegato -> lasciato nel nome, niente maschio/femmina (AMBIGUE).
  * Elementi a T «Ridotto 80 Mm» -> «ridotto a Ø80» (diametro «100 mm (derivazione 80 mm)»).
  * gomiti e T «A 87», «45gr» -> «a 87°» (nessun attributo angolo: resta nel nome).
  * «Inox» -> materiale acciaio inox; «Pp» -> polipropilene; «Ppe» -> PPe (come scrive il sito: «Parete interna PPe»);
    «Acciaio»/«Acc.» -> acciaio; «Epdm», «Silicone», «Gomma», «Lana minerale», «Feltro di vetro», «Alluminio».
    Se la descrizione non dice il materiale, per gli ELEMENTI della canna lo dice la serie: PL/B/PL/CRM/PL/N/PL/N/CA/FO =
    acciaio inox (Serie del CSV «… Inox»), PR/PF = polipropilene («… PP»), SP/LS = acciaio («… Acciaio»); PC e CB dal sito.
  * «C/smalto Porc.» -> finitura smalto porcellanato; «Nero Opaco», «Bco/Bianco», «Nera» -> colore.
  * Abbreviazioni sciolte: Elem. = elemento, Dir. = diritto, Monop./Mon./Monp. = monoparete, C/ = con, X = per, Copp. =
    coppella, Lana Miner. = lana minerale, Regol./Regolab./Reg. = regolabile, Termin./Term. = terminale, Orizz. = orizzontale,
    Vert. = verticale, Scar. Cond. = scarico condensa, Eccen./Eccent. = eccentrico, Ispez. = ispezione (nei gomiti
    «ispezionabile»), Sport. = sportello, Rid. = ridotto, Riduz. = riduzione, Aum./Aumen. = aumento, Sez. = sezione, Conc. =
    concentrico, Manic. = manicotto, Fem/Masc/Msc = femmina/maschio, Racc. = raccordo, Adatt./Adattat. = adattatore, Cald. =
    caldaia, Coas./Coass. = coassiale, Part. = partenza, Att./Attac. = attacco, Antiven. = antivento, Mod. C = modello C,
    Bco = bianco, Acc. = acciaio, Porc. = porcellanato, Dp = doppia parete, Coib. Aria = con camera d'aria (sito), Int.lisc.
    = interno liscio, Fles./Fless. = flessibile, Tubaz. = tubazione, Rot. = rotolo, Bicchier. = bicchierata, Supp. = supporto,
    Ades. Allum. = adesivo in alluminio, Espans. = espansione, Circ. = circolare, Press. = pressione, Ventilaz. =
    ventilazione, Aspir. = aspirazione, Rett. = rettangolare, Verice = vernice, Col. = colore, Guarniz. = guarnizione.
  * «Rr» in fondo a molte descrizioni (quasi tutte le CRM/PL) non e' spiegato da catalogo ne' sito: lasciato nel nome come
    «RR» (AMBIGUE).
Descrizioni scritte in modo diverso (prefisso non standard, troncamenti): `FIX` (solo testo della descrizione).
"""
import re

from ..comuni import F, it, numero
from . import gbd_spa_fonti

VUOLE_RIGA = True

# descrizioni riscritte (solo testo della descrizione; la sigla e il Ø restano come scritti)
FIX = {
    "S/SIL 60": "@SIGLA=FO@ Silicone alta temperatura FO050, 60 ml",                # «Fo050 Silicone Alta Temperatura Da 60 Ml»
    "CBPV-060/100": "@SIGLA=CB@ @D=60/100@ Attacco multi caldaia in polipropilene, acciaio/alluminio, bianco e azzurro",   # «Cbpv 060/100 Att. Multi Cald. Pp  Bco/azzurro Acciaio/alluminio»
    "S/PR RING-160EPDM": "@SIGLA=PR@ @D=160@ Guarnizione in EPDM ricambio",          # «S/pr Ring-160 Epdm Guarnizione D.160»
    "S/PR RING-100EPDM": "@SIGLA=PR@ @D=100@ Guarnizione ricambio in EPDM",          # «S/prring100epdm Guarniz.ricambio D.100»
    "S/SONDA": "@SIGLA=@ Sonda per PL - CA",                                         # «S/sonda X Pl - Ca» (+ coda «Umo»)
    "PLNAS": "@SIGLA=PL@ Nastro adesivo in alluminio H.50xL.50 PL80",               # «Plnas Pl80 Nastro Ades. Allum. H.50xL.50»
    "PLCOP -HI": "@SIGLA=PL@ Materasso FVAT+alu 1100gr spessore 25 mm",             # «Plcop-hi Materasso Fvat+alu 1100gr Sp.25mm.»
    "PLRT/60": "@SIGLA=PL@ Sportello ispezione da murare inox 60",                   # «Plrt/60 Sportello Ispezione Da Murare   Inox»
    "PLS 25-150": "@SIGLA=PL@ @D=150@ Elemento diritto 200 con ganci monoparete",    # «Pls 25 150 Elem.dir. 200 C/ganci Mon. D1»
    "PCAD 80-125": "@SIGLA=PC@ Adattatore caldaia da Ø80/125 a Ø80/130",           # «Pc 80/130 Adatt. Caldaia 80/125-80/130 A 80/130»
    "PCAD 60-100": "@SIGLA=PC@ Adattatore caldaia da 60/105 a 80/130",            # «Pcad 60 100 Adattat. Cald. Da 60/105    A 80/130»
    "PF50-050": "@SIGLA=PF@ @D=50@ Tubazione flessibile bicchierata rotolo 50 m 120°c",   # «Pf 50tubaz. Flex Bicchier. Rotolo 50 M  120°c»
    "FOAW60-050": "@SIGLA=FO@ @D=50@ Kit rigido DN60 M/flex D50 per condensazione",  # «Foaw60 050 Kit Rig. Dn60 M/flex D50     X Condensazione»
    "FOACW60-050": "@SIGLA=FO@ @D=50@ Kit flex/rigido 60F per condensazione",        # «Foacw60 050 Kit Flex/rig.60f X Cond. D50»
    "PFEASYKIT-050": "@SIGLA=PF@ @D=50@ Kit adattatore Easy rigido-flex-rigido",     # «Pfeasykit 050 Kit Adatt. Ea Rig-klex-rigo»
    "PRRT1-060": "@SIGLA=PR@ @D=60@ Rosone di copertura in gomma",                   # «Prrt1 060 Prs Rosone Di Copertura In Gom»
    "PFSC  -18/20": "@SIGLA=PF@ Tubazione flessibile 50 m Ø18/20 mm",               # «Pfsc 18/20 Tubaz. Flex 50m D.18/20mm»
    "N/PLR-080": "@SIGLA=N/PL@ @D=80@ Elemento regolabile 70-730mm RR monoparete inox per pellet nero opaco",
    "PL  15- 80": "@SIGLA=PL@ @D=80@ Diritto 100mm utili inox monoparete",           # «Pl 80 Diritto 100mm Utili Inox  Monopare» + «te»
}

# seconda riga: solo testi interi (chiave = coda in minuscolo) -> testo da aggiungere
CODA = {
    "x pellet nero opaco": "x pellet nero opaco", "inox x pellet nero opaco": "inox x pellet nero opaco",
    "monop. inox x pellet nero opaco": "monop. inox x pellet nero opaco", "inox nero opaco": "inox nero opaco",
    "nero opaco": "nero opaco", "coib. aria nero opaco": "coib. aria nero opaco",
    "dp inox coib. aria nero opaco": "dp inox coib. aria nero opaco",
    "acc. c/smalto porc. nero opaco": "acc. c/smalto porc. nero opaco", "acc. porc. nero opaco": "acc. porc. nero opaco",
    "acciaio c/smalto porc. nero opaco": "acciaio c/smalto porc. nero opaco",
    "c/smalto porc. nero opaco": "c/smalto porc. nero opaco", "porc. nero opaco": "porc. nero opaco",
    "porcellanato nero opaco": "porcellanato nero opaco",                # «… Acciaio C/smal» + «porcellanato Nero Opaco»
    "monop. acc. porc. nero opaco": "monop. acc. porc. nero opaco",
    "acciaio c/smalto porc. nero op.": "acciaio c/smalto porc. nero opaco",
    "130f-120m monop. acc. porc. nero op.": "130f-120m monop. acc. porc. nero opaco",
    "uscita fem. monop. inox nero opaco": "uscita fem. monop. inox nero opaco",
    "cieco c/ispez. monp. inox nero opaco": "cieco c/ispez. monp. inox nero opaco",
    "eccentrico": "eccentrico", "concentrico": "concentrico", "concentrica": "concentrica",
    "2 pareti": "2 pareti", "immergas": "immergas", "bosch": "bosch", "c/fascia": "c/fascia", "o c/fascia": "c/fascia",
    "bco/azzurro acciaio/alluminio": "bco/azzurro acciaio/alluminio",
    "x condensazione": "x condensazione", "x presa aria": "x presa aria", "x tratto continuo": "x tratto continuo",
    "x tratto bicchierato": "x tratto bicchierato",
    "rigido": "rigido", "rigido bianco": "rigido bianco", "rigido pp": "rigido pp", "monoparete pp rigido": "monoparete pp rigido",
    "monop. rigido pp": "monop. rigido pp", "pp rigido": "pp rigido", "pp rigido bianco": "pp rigido bianco",
    "ppe 120°c": "ppe 120°c", "120°c": "120°c", "- 120°c": "- 120°c", "ppe d.100": "ppe", "ppe d.125": "ppe",
    "ppe d.160": "ppe", "al mt\"": "al mt\"", "a 80/130": "a 80/130", "bco": "bco", "inox bco": "inox bco",
    "x pellet": "x pellet",
    # il materiale scritto nella seconda riga (anche in coda a un pezzo troncato: «Ono-inox», «nop.inox» = «…Monop. Inox»)
    "inox": "inox", "monop. inox": "monop. inox", "mono inox": "monoparete inox", "inox crm": "inox", "inox monop. crm": "inox",
    "monop. inox crm": "monop. inox", "inox d.180": "inox", "o-inox": "inox", "ono-inox": "inox", "nop.inox": "inox",
    "p.inox": "inox", "f inox": "inox",
}

SIGLE = {"crm/pl": "CRM/PL", "b/pl": "B/PL", "n/pl": "N/PL", "n/ca": "N/CA", "pl": "PL", "pr": "PR", "pf": "PF", "fo": "FO",
         "pc": "PC", "cb": "CB", "sp": "SP", "ls": "LS"}
TOK_SIGLA = re.compile(r"(?:crm/|b/|n/|s/)?(?:pl|pr|pf|fo|pc|cb|sp|ls|ca)[a-z]{0,6}\d*[a-z]{0,4}(?:-\d*)?(?:/\d+|/[a-z])?"
                       r"|(?:crm|s)/tappo|n/ver")
TOK_NUM = re.compile(r"-?\d+(?:[/-]\d+)?-?|-")

ABBREV = [
    # prima: spazi mancanti («Part.vert.coass.bco», «80mmuscita»), «acciaio inox» scritto per intero
    (r"(?<=[a-z])\.(?=[a-z])", ". "), (r"(\d)mm(?=[a-z])", r"\1 mm "), (r"\bacciaio inox\b", "inox"), (r"\bnox\b", "inox"),
    (r"\bpart\.\s*vert\.\s*", "partenza verticale "), (r"\bantiven\.\s*|\bantiven\b", "antivento "),
    (r"\belem\.\s*dir\.\s*", "elemento diritto "), (r"\belem\.\s*dritto\b", "elemento diritto"), (r"\belem\.\s*reg\.", "elemento regolabile"),
    (r"\belem\.\s*t\b", "elemento a t"), (r"\belem\.\s*", "elemento "), (r"\bdir\.\s*", "diritto "), (r"^diritto\b", "elemento diritto"),
    (r"^dritto\b", "elemento diritto"),
    (r"\b(\d\d(?:,\d)?)\s?gr\b\.?", r"\1°"),                       # angoli «87gr», «45gr.» (non «1100gr» del materasso)
    (r"\bc/\s*s?(?:mal(?:to)?)?\s*porcellanato\b", ", smalto porcellanato"), (r"\bc/smalporcellanato\b", ", smalto porcellanato"),
    (r"\bc/sporcellanato\b", ", smalto porcellanato"),
    (r"\bc/smalto porc\.", ", smalto porcellanato"), (r"\bporc\.", ", smalto porcellanato"),
    (r"\bmonop\.\s*", "monoparete "), (r"\bmonop\b", "monoparete"), (r"\bmonp\.\s*", "monoparete "), (r"\bmon\.\s*", "monoparete "),
    (r"\bmomo\b", "monoparete"), (r"\bmono\b", "monoparete"), (r"\brig\.\s*", "rigido "),
    (r"\bc/isp(?:ez)?\.?(?=\s|$)", "con ispezione "), (r"\bc/tappo\b", "con tappo"), (r"\bc/sport\.", "con sportello"),
    (r"\bc/porta\b", "con porta"), (r"\bc/termometro\b", "con termometro"), (r"\bc/supporto\b", "con supporto"),
    (r"\bc/basam\.", "con basamento"), (r"\bc/ganci\b", "con ganci"), (r"\bc/valvola\b", "con valvola"),
    (r"\bc/innesto\b", "con innesto"), (r"\bc/scar(?:ico|\.)\s*cond(?:en)?\.", "con scarico condensa"), (r"\bc/fascia\b", "con fascia"),
    (r"\bc/", "con "),
    (r"\bx\b", "per"),
    (r"\bper cond(?:ens|en)?\.(?=\s|$|d)", "per condensazione "),
    (r"\bcopp\.\s*", "coppella "), (r"\blana\s*min(?:er)?\.\s*", "lana minerale "),
    (r"\bregolat\.\s*di\s*tirag\.\s*", "regolatore di tiraggio "),
    (r"\bregolab\.", "regolabile"), (r"\bregol\.", "regolabile"), (r"\breg\.", "regolabile"),
    (r"\btermin\.\s*", "terminale "), (r"\bterm\.\s*", "terminale "), (r"\borizz\.", "orizzontale"), (r"\boriz\.", "orizzontale"),
    (r"\bvert\.", "verticale"), (r"\bscar\.\s*cond\.", "scarico condensa"), (r"\bscar\.", "scarico"),
    (r"\bconden\.\s*", "condensa "), (r"\bcond\.\s*", "condensa "),
    (r"\beccent\.", "eccentrico"), (r"\beccen\.", "eccentrico"),
    (r"\b(gomito .*?)ispez(?:ion)?\.", r"\1ispezionabile"), (r"\bispez\.\s*", "ispezione "),
    (r"\bsport\.", "sportello"), (r"\brid\.\s*", "ridotto "), (r"\briduz\.\s*", "riduzione "), (r"\baumen\.\s*", "aumento "),
    (r"\baum\.\s*", "aumento "), (r"\bsez\.\s*", "sezione "), (r"\bconc\.\s*", "concentrico "), (r"\bmanic\.\s*", "manicotto "),
    (r"\bfem-fem\b", "femmina-femmina"), (r"\bmasc-msc\b", "maschio-maschio"), (r"\bmasc-fem\b", "maschio-femmina"),
    (r"\bfem\.", "femmina"), (r"\bracc\.\s*", "raccordo "), (r"\badattat\.\s*", "adattatore "), (r"\badatt\.\s*", "adattatore "),
    (r"\bcald\.\s*", "caldaia "), (r"\bcoas\.\s*", "coassiale "), (r"\bcoass\.\s*", "coassiale "),
    (r"\battac\.\s*", "attacco "), (r"\batt\.\s*", "attacco "),
    (r"\bmod\.\s*c\b", "modello C"), (r"\bbco\b", "bianco"), (r"\bacc\.\s*", "acciaio "),
    (r"\bacciao\b", "acciaio"), (r"\bnero op\.", "nero opaco"), (r"\bcoib\.\s*aria\b", "con camera d'aria"),
    (r"\bdp\b", "doppia parete"), (r"\bint\.\s*lisc\.\s*", "interno liscio "), (r"\bfless?\.\s*", "flessibile "),
    (r"\btubaz\.\s*", "tubazione "), (r"\brot\.\s*", "rotolo "), (r"\bbicchier\.\s*", "bicchierata "), (r"\bsupp\.\s*", "supporto "),
    (r"\bades\.\s*", "adesivo "), (r"\ballum\.\s*", "in alluminio "), (r"\bespans\.\s*", "espansione "), (r"\besp\.\s*", "espansione "),
    (r"\bcirc(?:ol)?\.\s*", "circolare "), (r"\bpress\.\s*", "pressione "), (r"\bventil(?:az?)?\.?(?=\s|$)", "ventilazione"),
    (r"\bventila$", "ventilazione"), (r"/ventilaz\.", " o ventilazione"), (r"\baspir(?:az?)?\.\s*", "aspirazione "),
    (r"/scar\.", "/scarico"), (r"\brett\.", "rettangolare"), (r"\bsommita'", "sommità"), (r"\bverice\b", "vernice"),
    (r"\bcol\.\s*", "colore "), (r"\bguarniz\.\s*", "guarnizione "), (r"\bpalstica\b", "plastica"), (r"\banticond\.", "anticondensa"),
    (r"\bdesign\b", "design "), (r"\bispezione\s*design\b", "ispezione design"), (r"\bmulti caldaia\b", "multi caldaia"),
    (r"\bflex/rig\.", "flex/rigido"), (r"\btappo circolare cieco\b", "tappo circolare cieco"), (r"\bt\.?\s*(\d{3})-g(\d+)", r"T\1-G\2"),
    (r"\bmin\.\s*t(\d{3})", r"minerale T\1"),
    # nomi uguali scritti in modi diversi, avanzi di troncamento
    (r"\bfascia sicurezza\b", "fascia di sicurezza"), (r"\bgriglia scarico\b", "griglia di scarico"),
    (r"\bantivento botte\b", "antivento a botte"), (r"\bmanicotto femmina femmina\b", "manicotto femmina-femmina"),
    (r"\btubazione flex\b", "tubazione flessibile"), (r"\btubo flex/\s*inox\b", "tubo flessibile inox"),
    (r"\bflex-\s+rigido\b", "flex-rigido"), (r"\+\s*ganci\b", "con ganci"), (r"\s*\+\s*grigli$", " con griglie"),
    (r"\baspirazione /", "aspirazione/"), (r"\bino$", "inox"),
    (r"\bmaschio-femmina\.", "maschio-femmina"), (r"\bp (?=per tratto)", ""), (r"\s+in$", ""), (r"\bcrm\b\.?", ""),
    (r"\bd\. ?(?=\d)", "d."), (r"\b(?:con )?innesto m\b", "con innesto M"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

# elementi della canna (per il materiale della serie e i dati del sito)
ELEMENTI = re.compile(r"^(?:elemento|gomito|riduzione|aumento|ispezione|prelievo fumi|scarico condensa|terminale|cappa|"
                      r"manicotto|raccordo|adattatore|tubazione|tubo|tappo (?:cieco|circolare cieco)|giunzione|kit|partenza|"
                      r"attacco|passaggio muro|piastra terminale)\b")
FEMM = {"riduzione", "cappa", "ispezione", "tubazione", "fascia", "staffa", "piastra", "griglia", "rete", "coppella",
        "guarnizione", "giunzione", "partenza", "vernice"}


def _sigla_e_corpo(d1, serie_csv):
    """'pl 100 gomito a 45' -> ('PL', ['100'], 'gomito a 45')"""
    t = " ".join(d1.lower().split())
    m = re.match(r"@sigla=([^@]*)@\s*", t)
    if m:                                                   # da FIX
        sig = m.group(1).upper().replace("PF EASY", "PF Easy")
        t = t[m.end():]
        num = []
        m = re.match(r"@d=([\d/]+)@\s*", t)
        if m:
            num = [m.group(1)]
            t = t[m.end():]
        return sig, num, t
    tok = t.split()
    sig, num = None, []
    i = 0
    while i < len(tok) and i < 4:
        w = tok[i]
        if TOK_SIGLA.fullmatch(w) and not re.fullmatch(r"prelievo|piastra|plastica|pressione|cappa|sportello|forbici|parafoglie", w):
            if sig is None and w != "n/ver":
                s = w[2:] if w.startswith("s/") else w
                s = "crm/pl" if s == "crm/tappo" else s
                for k in ("crm/pl", "b/pl", "n/pl", "n/ca", "pl", "pr", "pf", "fo", "pc", "cb", "sp", "ls"):
                    if s.startswith(k):
                        sig = SIGLE[k]
                        break
            num += re.findall(r"\d+(?:/\d+)?", re.sub(r"^(?:crm/|b/|n/|s/)?[a-z/]+", "", w))[-1:] if re.search(r"\d", w) else []
            i += 1
        elif TOK_NUM.fullmatch(w):
            num += re.findall(r"\d+(?:/\d+)?", w)
            i += 1
        else:
            break
    num = ["/".join(str(int(p)) for p in x.split("/")) for x in num]      # «080» -> «80», «060/100» -> «60/100»
    corpo = " ".join(tok[i:])
    if sig is None:                                          # «GOMITO A 45  MONOP. D.110»: serie del CSV
        sig = None
    if sig == "PF" and "easy" in corpo:
        sig = "PF Easy"
    return sig, num, corpo


def _codice_d(cod):
    m = re.search(r"-\s*0*(\d+(?:/\d+)?)\s*(?:EPDM|EP)?$", cod.strip())
    return m.group(1) if m else None


def analizza(cod, descr, riga=None):
    at, amb = {}, []
    serie_csv = ((riga or {}).get("serie") or "")
    if cod in FIX:
        d1, d2 = FIX[cod], ""
    else:
        d1, d2 = descr[:40], descr[40:].strip()
    coda = CODA.get(d2.lower())
    sig, num, t = _sigla_e_corpo(d1, serie_csv)
    if coda and coda not in t.lower():
        t = t + " " + coda
    elif d2:
        for x in re.findall(r"(?i)\bd\.?\s?(\d+)\b", d2):
            if num and x != num[-1].split("/")[-1] and x != num[-1]:
                amb.append("La seconda riga troncata della descrizione («%s») scrive D.%s, l'articolo e' Ø%s: tenuto Ø%s"
                           % (d2, x, num[-1], num[-1]))
    t = " ".join(t.split())
    t = re.sub(r"\s+d\.?$", "", t)                        # «… A Pressione D» + seconda riga «.80»
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = " ".join(t.split())

    # --- Ø -------------------------------------------------------------------------------------------------------------
    d = num[-1] if num else None
    m = re.search(r"\b(?:d\.?|diam\.\s?)(\d+(?:[/-]\d+)?)(?:\s?mm)?\b", t)
    if m and "-" in m.group(1):                                # «Parafoglie Inox X D.80-100»: campo di diametri
        t = t[:m.start()] + "ø" + m.group(1) + t[m.end():]
    elif m:
        if d is None or m.group(1) == d:
            d = d or m.group(1)
            t = (t[:m.start()] + t[m.end():]).strip()
        elif "-" in m.group(1) or "/" in m.group(1):
            pass
    if d and "-" in d:
        d = d.split("-")[-1]
    if d:
        t = re.sub(r"\s+%s$" % re.escape(d), "", t)              # «B/pl 130 Diritto 200 Mm Utili 130»: il Ø ripetuto in fondo
    cd = _codice_d(cod)
    if d and cd and cd != d and "/" not in d and cod not in FIX and not re.match(r"P[CB]AD|PRTR|PRAU|PRRI|PLAU|PLAE|PLRI|LSRI", cod):
        amb.append("Il codice finisce con %s, la descrizione scrive Ø%s: tenuto Ø%s" % (cd, d, d))

    # --- riduzioni e aumenti ---------------------------------------------------------------------------------------------
    m = re.search(r"\b(\d+)\s?(m|ml|lm|f)[ -]+(\d+)\s?(m|ml|lm|f)\b", t)
    diam_val = None
    ma = re.search(r"\bdiam\.\s?(\d+)-(\d+)\b", t)
    if ma and t.startswith("aumento"):                        # «Aum.diam.100-120»
        diam_val = ("%s x %s mm" % ma.groups(), float(d or ma.group(2)))
        t = t[:ma.start()] + "Ø%s-%s" % ma.groups() + t[ma.end():]
        d = None
    if m and re.search(r"\b(?:riduzione|aumento)\b", t):
        a, sa, b, sb = m.groups()
        ok = sa in ("m", "f") and sb in ("m", "f")
        gr = "Ø%s%s-%s%s" % (a, sa.upper(), b, sb.upper())
        t = t[:m.start()] + gr + t[m.end():]
        diam_val = ("%s x %s mm" % (a, b), float(d or a))
        if ok:
            at["maschio_femmina"] = F("%s/%s" % ({"m": "maschio", "f": "femmina"}[sa], {"m": "maschio", "f": "femmina"}[sb]),
                                      "descrizione")
        else:
            amb.append("«%s%s» del lato %s: sigla non spiegata (maschio liscio?), lasciata nel nome; maschio/femmina non inserito"
                       % (a, sa, a))
        d = None
    m = re.search(r"\bridott[oa] (?:a )?(\d+)(?:\s?mm)?(?:-\d+)?\b", t)
    if m and d:
        diam_val = ("%s mm (derivazione %s mm)" % (d, m.group(1)), float(d))
        t = t[:m.start()] + "ridotto Ø%s" % m.group(1) + t[m.end():]

    # --- lunghezze, rotoli, campi di regolazione --------------------------------------------------------------------------
    t = re.sub(r"\b(\d+)\s?mm\s+ut\.(?=\s|$)", r"\1 mm utili", t)
    m = re.search(r"\b(\d+)\s?mm\s+utili\b", t)
    if m:
        at["lunghezza"] = F("%s mm (utile)" % m.group(1), "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + "%s mm utili" % m.group(1) + t[m.end():]
    m = re.search(r"\b(?:elemento )?diritto (\d+) utili\b", t)
    if m and "lunghezza" not in at:
        amb.append("«%s utili» senza unita': preso in mm come le sorelle («Diritto … Mm Utili»)" % m.group(1))
        at["lunghezza"] = F("%s mm (utile)" % m.group(1), "descrizione", float(m.group(1)), "mm")
        t = t.replace("%s utili" % m.group(1), "%s mm utili" % m.group(1))
    m = re.search(r"\bdiritto (\d+)\s?mm\b(?! utili)", t)
    if m and "lunghezza" not in at:
        at["lunghezza"] = F("%s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
    m = re.search(r"\bl\s?[=.]\s?(\d+)(\s?mm)?\b", t)
    if m:
        if not m.group(2):
            amb.append("«L.%s» senza unita': preso in mm come le sorelle («L=330 Mm»)" % m.group(1))
        at["lunghezza"] = F("%s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + "lunghezza %s mm" % m.group(1) + t[m.end():]
    m = re.search(r"\b(\d+)\s?cm\b", t)
    if m:
        at["lunghezza"] = F("%s cm" % m.group(1), "descrizione", float(m.group(1)) * 10, "mm")
        t = t[:m.start()] + "lunghezza %s cm" % m.group(1) + t[m.end():]
    m = re.search(r"\bregolabile (\d+)-(\d+)\s?mm\b", t)
    if m:
        a, b = m.groups()
        if t.startswith("elemento"):
            if a == "70" and b == "730":
                amb.append("«70-730 mm» dell'elemento regolabile: le sorelle scrivono 70-370 mm (refuso?): nessuna lunghezza, "
                           "lasciato nel nome")
                t = t[:m.start()] + "regolabile %s÷%s mm" % (a, b) + t[m.end():]
            else:
                at["lunghezza"] = F("%s÷%s mm" % (a, b), "descrizione", float(a), "mm")
                t = t[:m.start()] + "regolabile lunghezza %s÷%s mm" % (a, b) + t[m.end():]
        else:
            at["campo_regolazione"] = F("%s÷%s mm" % (a, b), "descrizione", float(a), "mm")
            t = t[:m.start()] + "regolabile %s÷%s mm" % (a, b) + t[m.end():]
    m = re.search(r"\b(\d+)-(\d+)\s?pa\b", t)
    if m:
        at["campo_regolazione"] = F("%s÷%s Pa" % m.groups(), "descrizione", float(m.group(1)), "Pa")
        t = t[:m.start()] + "%s÷%s Pa" % m.groups() + t[m.end():]
    m = re.search(r"\brotolo (?:da )?(\d+)\s?mt?\b", t) or re.search(r"\b(\d+)\s?m\s?rotolo\b", t)
    if m:
        n = m.group(1)
        at["confezione"] = F("rotolo da %s m" % n, "descrizione", float(n), "m")
        at["lunghezza"] = F("%s m" % n, "descrizione", float(n) * 1000, "mm")
        t = t[:m.start()].rstrip() + ", rotolo da %s m" % n + t[m.end():]
    m = re.search(r"\bdispenser (\d+)\s?m\b", t)
    if m:
        n = m.group(1)
        at["confezione"] = F("rotolo da %s m" % n, "descrizione", float(n), "m")
        at["lunghezza"] = F("%s m" % n, "descrizione", float(n) * 1000, "mm")
        t = t[:m.start()] + "in dispenser, rotolo da %s m" % n + t[m.end():]
    if re.search(r"\"?taglio al mt\"?", t):
        t = re.sub(r"\s*\"?taglio al mt\"?", ", al metro", t)
        at["confezione"] = F("al metro", "descrizione")
    m = re.search(r"\b(\d+)\s?m\b(?!\w)", t)
    if m and "lunghezza" not in at and re.search(r"\btub", t):
        at["lunghezza"] = F("%s m" % m.group(1), "descrizione", float(m.group(1)) * 1000, "mm")
        t = t[:m.start()] + "lunghezza %s m" % m.group(1) + t[m.end():]
    m = re.search(r"\bspessore (\d+) mm\b", t)
    if m:
        at["spessore"] = F("%s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
    m = re.search(r"\b(\d+) ml\b", t)
    if m:
        at["confezione"] = F("%s ml" % m.group(1), "descrizione", float(m.group(1)), "ml")
    m = re.search(r"(?:^|\s|-)(\d+)\s?°c\b", t)
    if m:
        at["temperatura"] = F("%s °C" % m.group(1), "descrizione", float(m.group(1)), "°C")
        t = re.sub(r"\s*-?\s*(\d+)\s?°c\b", r" \1 °C", t)

    # --- angoli ----------------------------------------------------------------------------------------------------------
    t = re.sub(r"\bgomito (?:a )?(\d+(?:,\d+)?)°?(?=\s|$)", r"gomito a \1°", t)
    t = re.sub(r"\belemento a t (\d+)°?(?=\s|$)", r"elemento a T \1°", t)
    t = re.sub(r"\belemento a t\b", "elemento a T", t)

    # --- materiale, finitura, colore ---------------------------------------------------------------------------------------
    mat = None
    for rx, v, scritto in [(r"\binox\b", "acciaio inox", "in acciaio inox"), (r"\bppe\b", "PPe", "in PPe"),
                           (r"\bpp\b", "polipropilene", "in polipropilene"), (r"\bpolipropilene\b", "polipropilene", None),
                           (r"\bacciaio\b", "acciaio", "in acciaio"),
                           (r"\bepdm\b", "EPDM", "in EPDM"), (r"(?<=guarnizione )in silicone\b|\bsiliconica\b", "silicone", None),
                           (r"\bin gomma\b", "gomma", None), (r"\blana minerale\b", "lana minerale", None),
                           (r"\bfeltro di vetro\b", "feltro di vetro", None), (r"\bin feltro\b", "feltro", None),
                           (r"\bin alluminio\b", "alluminio", None)]:
        if re.search(rx, t):
            if mat is None:
                mat = v
                if scritto:
                    t = re.sub(r"(?:\bin )?" + rx, scritto, t, count=1)
            elif v != mat and not (mat == "PPe" and v == "polipropilene"):
                if {mat, v} == {"acciaio inox", "acciaio"}:
                    continue
                if {mat, v} <= {"polipropilene", "acciaio inox", "PPe", "acciaio", "alluminio"} and re.search(r"/", t):
                    continue
    t = re.sub(r"\bguarnizione siliconica\b", "guarnizione in silicone", t)
    if re.search(r"\bpolipropilene, acciaio/alluminio\b", t):
        mat = "polipropilene, acciaio/alluminio"             # CBPV: «Pp … Acciaio/alluminio»
    elif re.search(r"/(?:inox|alluminio)\b|\bacciaio/alluminio\b", t):
        mat = None                                           # due materiali (parete interna / esterna): dal sito
    if mat:
        at["materiale"] = F(mat, "descrizione")
    if re.search(r"\bsmalto porcellanato\b", t):
        at["finitura"] = F("smalto porcellanato", "descrizione")
    m = re.search(r"\b(nero opaco|nero|nera|bianco|bianca)\b", t)
    if m:
        at["colore"] = F({"nera": "nero", "bianca": "bianco"}.get(m.group(1), m.group(1)), "descrizione")

    # --- compatibilita' (caldaie) ---------------------------------------------------------------------------------------
    for marca, scritto in (("immergas", "Immergas"), ("junkers bosch", "Junkers Bosch"), ("vaillant", "Vaillant")):
        if re.search(r"\b%s\b" % marca, t):
            at["compatibilita"] = F(scritto, "descrizione")
            t = re.sub(r"\s*\b%s\b" % marca, "", t).strip() + ", per " + scritto
    m = re.search(r"\bper ø?(\d+)-(\d+)\b", t)
    if m and "parafoglie" in t:
        diam_val = ("%s÷%s mm" % m.groups(), float(m.group(1)))
        t = t[:m.start()] + "per Ø%s-%s" % m.groups() + t[m.end():]
        d = None

    # --- RR e altre sigle -------------------------------------------------------------------------------------------------
    rr = bool(re.search(r"\brr\b|\brr(?=[a-z])", t)) or (d2.strip().lower() == "rr")
    t = re.sub(r"\s*\brr\b", "", t)
    t = re.sub(r"\bpellet\b", "pellet", t)

    # --- nome -----------------------------------------------------------------------------------------------------------
    elemento = bool(ELEMENTI.match(t))
    if d and not re.search(r"ø", t):
        if "/" in d:
            a, b = d.split("/")
            diam_val = diam_val or ("%s/%s mm" % (a, b), float(a))
        else:
            diam_val = diam_val or ("%s mm" % d, float(d))
        pos = [p for p in (t.find(", "), t.find(" ridotto Ø")) if p > 0]
        t = (t[:min(pos)] + " Ø" + d + t[min(pos):]) if pos else (t + " Ø" + d)   # prima di «, rotolo…» e di «ridotto Ø80»
    elif d and not diam_val:
        diam_val = ("%s mm" % d, float(d))
    if diam_val:
        at["diametro"] = F(diam_val[0], "descrizione", diam_val[1], "mm")
    elif re.search(r"ø\d", t, re.I) and cod not in ("PCAD 60-100",):
        m = re.search(r"ø(\d+)(?:/(\d+))?", t, re.I)
        at["diametro"] = F(m.group(0)[1:] + " mm", "descrizione", float(m.group(1)), "mm")
    if cod == "PCAD 80-125":
        at["diametro"] = F("80/125 x 80/130 mm", "descrizione", 80.0, "mm")
    if cod == "PCAD 60-100":
        amb.append("Adattatore «Pcad 60 100 … Da 60/105 A 80/130»: il codice e la sigla dicono 60/100, la descrizione 60/105: "
                   "nessun diametro inserito, lasciato nel nome")
    if sig and not (riga or {}).get("serie", "").lower().split(" ", 1)[-1].startswith(sig.split()[0].lower()):
        pass
    if sig:
        at["tipo_base"] = F("serie " + sig, "descrizione")
    if elemento and "materiale" not in at and sig:
        s = serie_csv.lower()
        if sig in ("PL", "B/PL", "CRM/PL", "N/PL", "N/CA", "FO") and "inox" in s:
            at["materiale"] = F("acciaio inox", "descrizione")
        elif sig in ("PR", "PF", "PF Easy") and s.rstrip().endswith("pp"):
            at["materiale"] = F("polipropilene", "descrizione")
        elif sig in ("SP", "LS") and "acciaio" in s:
            at["materiale"] = F("acciaio", "descrizione")
    no_colore = at.get("materiale", {}).get("valore") in ("gomma", "silicone", "EPDM") or t.startswith("vernice")
    if sig:
        gbd_spa_fonti.integra(sig, elemento, at, amb, accessorio_colore=not no_colore)

    t = re.sub(r"\ba t\b", "a T", t)
    t = re.sub(r"\bh=", "H=", t)
    t = re.sub(r"\b(flex/rigido|rigido/flex) ([fm])\.", lambda x: x.group(1) + " " + x.group(2).upper() + ".", t)
    t = re.sub(r"\b(\d+)([mf])\b(?=/flex| per cond)", lambda x: x.group(1) + x.group(2).upper(), t)
    t = re.sub(r"\b(\d+)(ml|lm)-(\d+)f\b", lambda x: "%s%s-%sF" % (x.group(1), x.group(2).upper(), x.group(3)), t)
    t = re.sub(r"\bm/flex\b", "M/flex", t)
    t = re.sub(r"\b(\d+°) m\. ", r"\1 M. ", t)
    t = re.sub(r"\bflexomega\b", "Flexomega", t)
    t = re.sub(r"\bmodello c\b", "modello C", t)
    t = re.sub(r"\beasy\b", "Easy", t)
    t = re.sub(r"\bdn(\d+)", r"DN\1", t)
    t = re.sub(r"\bh\.(\d+)xl\.(\d+)", r"H.\1xL.\2", t)
    t = re.sub(r"\bfvat\+alu\b", "FVAT+alu", t)
    t = re.sub(r"\b(fo050|pl80)\b", lambda x: x.group(1).upper(), t)
    t = re.sub(r"\b(pl|ca)\b", lambda x: x.group(1).upper(), t)
    t = re.sub(r"\b(t\d{3}-g\d+)\b", lambda x: x.group(1).upper(), t, flags=re.I)
    t = t.replace("ø", "Ø")
    t = re.sub(r"\s*,(?!\d)\s*", ", ", t)
    t = re.sub(r"\s{2,}", " ", t).strip(" ,-")
    nome = t[:1].upper() + t[1:]
    if sig:
        nome += ", serie " + sig
    if rr:
        nome += ", RR"
        amb.append("«Rr» in fondo alla descrizione non e' spiegato (ne' catalogo ne' sito): lasciato nel nome come «RR»")
    AMB_LOC[:] = amb
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMB_LOC = []        # frasi trovate da analizza per l'articolo in corso
AMBIGUI = [
    (r"\b(T\d{3}-G\d+)", "«%s» della coppella/feltro non spiegato (classe di temperatura e spessore?): lasciato nel nome"),
    (r"\b(1100gr)\b", "«%s» del materasso: peso o grammatura? Nessun attributo, lasciato nel nome"),
    (r"\b(FVAT\+alu)", "«%s» del materasso: sigla non spiegata, lasciata nel nome"),
    (r"\b(H=\d+)", "«%s» senza unita': nessun attributo, lasciato nel nome"),
    (r"\b(FO050)\b", "«Fo050» davanti al silicone: sigla non spiegata (serie FO Ø50?), lasciata nel nome"),
    (r"\b(PL80)\b", "«Pl80» del nastro: sigla non spiegata (per la serie PL Ø80?), lasciata nel nome"),
    (r"\bda murare in acciaio inox (60)\b", "«%s» dello sportello da murare senza unita' (dimensione?): lasciato nel nome"),
    (r"\b(diritto 200 con ganci)\b", "«200» dell'elemento diritto con ganci senza unita' (mm utili come le sorelle?): nessuna "
                                     "lunghezza, lasciato nel nome"),
    (r"\b(attacchi 20/32)\b", "«%s» del sifone senza unita' (Ø in mm?): lasciato nel nome"),
    (r"\bseparatore dei condensati (20 ?mm)\b", "«%s» del separatore: misura di che cosa? Nessun attributo, lasciato nel nome"),
    (r"\b(sonda per PL - CA)\b", "Sonda «per PL - CA»: compatibilita' con le serie PL e CA non certa (sigla «S/»), lasciata nel nome"),
    (r"\b(DN60 M/flex D50)\b", "«%s» del kit: DN60 maschio del lato rigido e Ø50 del flessibile? Lasciato nel nome"),
    (r"\b(collare\+coppella supporti)", "«%s»: nome diverso dalle sorelle «Supporto light con piastre» (codice PLMR): "
                                        "lasciato com'e'"),
    (r"\d° (M\.) ", "«M.» dopo l'angolo dell'elemento a T non spiegato (maschio?): lasciato nel nome"),
    (r"\b((?:flex/rigido|rigido/flex) [FM]\.)", "«%s»: la lettera finale (femmina/maschio?) non e' spiegata, lasciata nel nome"),
    (r"\b(\d+[MF](?=/flex| per cond))", "«%s» del kit: Ø del lato rigido maschio/femmina? Lasciato nel nome"),
    (r"\b(di diametro (?:in polipropilene )?60M)\b", "Riduzione «60m» troncata (le sorelle scrivono «60m-50f»): lasciata nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
