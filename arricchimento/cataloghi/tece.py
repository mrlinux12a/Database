# -*- coding: utf-8 -*-
"""Catalogo "Tece" (TECE Italia srl; TECE GmbH, Emsdetten). 1.293 articoli in 4 Linee: sistemi sanitari (moduli e cassette
d'incasso TECEprofil/TECEbox/TECEbase, placche WC e orinatoio TECEsquare, TECEloop, TECEnow, TECEsolid, TECEvelvet,
TECEplanus, TECEfilo, TECEflushpoint, TECElux, WC bidet TECEone/TECEneo), drenaggi (canalette TECEdrainline, profili
TECEdrainprofile, pozzetti TECEdrainpoint S), tubi di distribuzione (multistrato TECEflex a pressare e TECElogo a innesto,
radiante TECEfloor con pannelli, collettori e regolazione, attrezzi) e ricambi.

Come si legge la descrizione (regole su testo minuscolo):
  * Comincia con la GAMMA («Tecesquare Ii Metallo -», «Tecedrainline "basic" -», «Tecelogo-push», «Teceflex», «Tecefloor»)
    -> `tipo_base` scritto come lo scrive TECE (TECEsquare II Metallo, TECEdrainline basic, TECElogo-push) e messo in fondo
    al nomeV1. «Tece» da solo e' il marchio: tolto. «Tece Ricambio X» -> «Ricambio X». Le descrizioni in MAIUSCOLO e
    troncate («TECEFLEX RACC. GOMITO 90 FEMM. 25X3/4F - BRONZO», «TECERICAMBI ...») sono riscritte in `FIX` con il solo
    testo del catalogo.
  * Le parti dopo le virgole che sono solo parole di finitura («Cristallo Bianco», «Tasti Cromati Lucidi», «Acciaio
    Spazzolato (con Trattamento Antimpronta)», «Gold Optic Lucido», «Legno Di Rovere») -> `finitura` cosi' come sono scritte
    (piu' parti unite con la virgola: v2 le toglie una per una); un colore da solo («Bianco», «Nero», «Rosso», «Blu») ->
    `colore`. «Acciaio Inox Spazzolato» -> materiale acciaio inox + finitura spazzolato. «Ottone/Bronzo Metallizzato» sono
    finiture, non materiali.
  * «Dim. 16», «Dim. 16 X 1/2" Fi», «Dim. 20 X 1/2" Filetto Femmina X 20» = Ø del tubo in mm (il sito: «tubi ... dal 16 al
    63 mm»; il catalogo stesso scrive «Diametro 16 Mm» = «Dim. 16» e «Dim. 16-32 Mm») e pollici -> «Ø16x1/2"F»,
    `diametro` «16 x 20 mm», `attacco` «1/2" F» (Fi/Fe = filetto interno/esterno = F/M). Tubi «Dim. 16 X 2,2» -> diametro
    16 mm + spessore 2,2 mm. Campi «Dim. 14-25» degli attrezzi -> diametro «14÷25 mm».
  * Materiali: «Bronzo Al Silicio», «Bronzo/bronzo Al Silicio», «Ottone Standard», «Ottone Dr», «Ppsu», «Pe-xc/al/pe-rt»,
    «In Acciaio Inox», «In Plastica», «Pp» (-> polipropilene, scritto per intero nel nome), «Pe», «In Materiale Pe-hd»,
    «Epdm», «Eps 150», «Xps». Un «in X» dopo «con ...» o dopo «per cassette/collettori/canaletta/pozzetti/tubi» e' di
    un'altra parte: niente materiale.
  * Misure: «Altezza Di Montaggio 1120 Mm» / «820-980 Mm» -> altezza; «700 Mm» in fondo a canalette, profili, griglie e
    cover dei drenaggi -> lunghezza (nominale, come il sito); «Lung. 300 Mm», «Lunghezza 23 Mm», «(l = 49 Mm)» -> lunghezza;
    «Rotolo 100 M» -> confezione; «Barra 5 M» -> lunghezza «barra da 5 m»; «75 M» / «200 M» dei tubi -> lunghezza;
    «Isolamento 6 Mm» -> coibentazione «spessore isolante 6 mm»; «8 Cm» delle cassette Octa = profondita' d'installazione
    (sito) -> scritto «profondità 8 cm» (nessun attributo). «Dn 50» -> DN50; «0,5 Lt/s» -> portata; «12 V», «Batteria Da
    6 V» -> tensione; «7-28 °c» -> campo_regolazione; «(dal 2021)», «(2003-2020)», «(fino A 2020)» -> validita_ricambio.
  * Normative scritte: «Din 18040-1», «Din 4726», «En 1717», «Ei 120».

Ambiguita' (AMBIGUE, vedi in fondo): portate dei pozzetti in contraddizione con il sito, piedini «139-187 mm» (sito 139-182),
«H107,5»/«H112» senza unita', «Interm.» dei raccordi TECEflex in maiuscolo, «2x/3x» dei collettori universali, «4 x 1"»
(quanti attacchi?), «Dim. 16 (15 x 1,5 mm)» dei tubi a strappo, canotto «Al», lama «Dim. 12», Klimaboden «10,5 x 1,25 mm».

Dati dal sito (origine `sito`, fonte = pagina): tece_fonti.py, per gamma e tipo di pezzo (il sito non ha i codici).
"""
import re

from ..comuni import F, it, numero
from . import tece_fonti as fonti

VUOLE_RIGA = True

# descrizioni in maiuscolo / troncate / con l'ordine rovesciato, riscritte con il solo testo del catalogo (chiave = descrizione
# con gli spazi normalizzati)
FIX = {
    "TELAIO PER PLACCA PIASTRELLABILE": "Tece Telaio Per Placca Piastrellabile",
    "TECELUX MODULO WC 200 PLUS": "Tecelux 200 Plus - Modulo Wc",
    "PLACCA 2 TASTI BIANCA TECEBASE": "Tecebase - Placca 2 Tasti, Bianca",
    "Cassetta Base Wc Pav.tecebox 8cm H107,5": "Tecebox - Cassetta Base Per Wc A Pavimento, 8 Cm, H107,5",
    "Modulo Wc Sosp.tecebox 8cm H107,5": "Tecebox - Modulo Wc Sospeso, 8 Cm, H107,5",
    "Modulo Wc Tecebase 8cm Cartongesso H112": "Tecebase - Modulo Wc Per Cartongesso, 8 Cm, H112",
    "Tecebox Azionamento Pneumatico A Pedale X Octa 8cm": "Tecebox Azionamento Pneumatico A Pedale Per Octa, 8 Cm",
    "TECEBOX PULSANTE PNEUMATICO ESTERNO BIAN CO": "Tecebox Pulsante Pneumatico Esterno, Bianco",
    "TECEFLEX RACC. GOMITO INTERM. 45 50X50MM - BRONZO": "Teceflex Gomito Interm. 45° Dim. 50 X 50, Bronzo",
    "TECEFLEX RACC. GOMITO 90 FEMM. 25X3/4F - BRONZO": 'Teceflex Gomito 90° Femmina Dim. 25 X 3/4" Fi, Bronzo',
    "TECEFLEX RACC. TEE 90 RID. INTERM. 63X32 X63 - BRONZO": 'Teceflex Raccordo A "t" Ridotto Interm. Dim. 63 X 32 X 63, Bronzo',
    "TECEFLEX VALV. INCASS. C/MANOPOLA 16X16M M - OTT. DR": "Teceflex Valvola Ad Incasso Con Manopola, 16 X 16 Mm, Ottone Dr",
    "TECEDRAINLINE SET ANTINCENDIO FIRE-STOP X POZZ.VERT.":
        'Tecedrainline - Set Antincendio Fire-stop Per Pozzetto "verticale"',
    "TECEFLEX TAGLIATUBO 14/40MM": "Teceflex Tagliatubi, Dim. 14-40 Mm",
    "TECEFLOOR COLLETTORE IN PLASTICA C/CONTA L. - 10 VI": "Tecefloor Collettore In Plastica Con Contalitri, 10 Vie",
    "TECERICAMBI DRAINPOINT GUARNIZIONE X POR TAGR. 110MM": "Tecedrainpoint S Ricambio Guarnizione Per Portagriglia 110 Mm",
    "TECERICAMBI DRAINPOINT SIFONE A MEMBRANA X POZZ. DN100": "Tecedrainpoint S Ricambio Sifone A Membrana Per Pozzetto Dn 100",
    "TECERICAMBI FLEX GANASCE 14/16MM X COD.7 20050": "Teceflex Ricambio Ganasce, Dim. 14/16 Mm, Per Art. 720050",
    "TECERICAMBI PROFIL SUPPORTO X TUBO DI SC ARICO DN50": "Teceprofil Ricambio Supporto Per Tubo Di Scarico Dn 50",
    "TECEBOX VALIGETTA RICAMBI X CASSETTA 13C M": "Tecebox Valigetta Ricambi Per Cassetta 13 Cm",
    "Tecesquare In Cristallo Pulsanti Bianco Lucido , Ricambio": "Tecesquare Ricambio Pulsanti In Cristallo, Bianco Lucido",
    "Tecesquare Pulsanti Di Scarico Cromato Lucido, Ricambio": "Tecesquare Ricambio Pulsanti Di Scarico, Cromato Lucido",
    "Tecesolid Telaio Di Fissaggio, Ricambio": "Tecesolid Ricambio Telaio Di Fissaggio",
    "Tecefloor Testina Dilatatrice 17 X 2 Adatta Per Pinza Dilatarice Raz-v":
        "Tecefloor Testina Dilatatrice, Dim. 17 X 2, Per Pinza Dilatatrice Raz-v",
    "Tecefloor Testina Dilatatrice 20 X 2 Adatta Per Pinza Dilatatrice Raz-v":
        "Tecefloor Testina Dilatatrice, Dim. 20 X 2, Per Pinza Dilatatrice Raz-v",
    "Tecefloor Testina Dilatatrice 25 X 2,5 Adatta Per Attrezzo Dilatatore Raz-v":
        "Tecefloor Testina Dilatatrice, Dim. 25 X 2,5, Per Attrezzo Dilatatore Raz-v",
    "Teceflex Forcella A Pressare Razfaz 14/16 - 20 Mm Anteriore": "Teceflex Forcella A Pressare Razfaz, Dim. 14/16-20 Mm, Anteriore",
    "Teceflex Forcella A Pressare Razfaz 25-32 Anteriore": "Teceflex Forcella A Pressare Razfaz, Dim. 25-32, Anteriore",
    'Tecefloor Eurocono Raccordo A "y" 3/4" - 2 X 3/4" Fe': 'Tecefloor Raccordo A Y Eurocono, Dim. 3/4" X 3/4" Fe X 3/4" Fe',
    'Teceflex Adattatore Eurocono Da 3/4" Dim. 16 Con Giunto A Pressare Flex In Ottone Standard':
        'Teceflex Adattatore Eurocono 3/4" Dim. 16 Con Giunto A Pressare Flex, Ottone Standard',
    'Teceflex Adattatore Eurocono 3/4" Dim. 20 Con Attacco A Pressare Flex In Ottone Standard':
        'Teceflex Adattatore Eurocono 3/4" Dim. 20 Con Attacco A Pressare Flex, Ottone Standard',
    "Tece Cappuccio Ugello Doccetta (3 X) \"standard\" 75°, Bianco": 'Tece Cappuccio Ugello Doccetta "standard" 75°, Bianco (3 Pz)',
    "Teceneo Set Senza Funzione Bidet, Teceneo/one Sedile/coperchio Slim":
        "Teceneo Set Senza Funzione Bidet, Sedile/coperchio Slim Per Teceneo/one",
    "Teceprofil Set Piastre In Acciaio Per Sostegno Maniglioni - A": "Teceprofil Set Piastre In Acciaio Per Sostegno Maniglioni (A)",
    "Teceprofil Set Piastre In Acciaio Per Sostegno Maniglioni - B": "Teceprofil Set Piastre In Acciaio Per Sostegno Maniglioni (B)",
}

ABBREV = [   # (regex sul testo minuscolo, sostituzione), nell'ordine
    (r"\btecedrainpiont\b", "tecedrainpoint"), (r"\bdilata(?:ri)?ce\b", "dilatatrice"), (r"\bdilatrice\b", "dilatatrice"),
    (r"\bentrale termica\b", "centrale termica"), (r"\bcasetta\b", "cassetta"), (r"\bper per\b", "per"),
    (r"\b(\d+) and (\d+)\b", r"\1 e \2"), (r"\bsoft-pert\b", "soft-pe-rt"), (r"\((\d+) pzi\)", r"(\1 pz)"),
    (r"\((\d+) pezzi\)", r"(\1 pz)"), (r"\bricambi\b(?= copertura)", "ricambio"), (r"\.$", ""), (r",$", ""),
    (r"\bincl\.\s*", "con "), (r"\blt/s\b", "l/s"), (r"\bm2\b", "m²"), (r"°\s?c\b", "°C"),
    (r"(?<![\d\"]) x (?=[a-z])", " per "),                                   # «X Octa», «X Fissare» = per
    (r"\badapter\b", "adattatore"), (r"\bpinze\b", "pinza"),
    (r'\braccordo a "t"', "raccordo a T"), (r'\braccordo a "y"', "raccordo a Y"),
    (r"\bpma 40 63 (\d\d) (fitting|boccola)\b", r"pma 40-63, dim. \1, \2"), (r"\bpma 40 63 (\d\d) mm\b", r"pma 40-63, dim. \1 mm"),
    (r"\b(pma|aws) 40 63\b", r"\1 40-63"),
    (r"\btestina dilatatrice v (\d+) mm\b", r"testina dilatatrice V, dim. \1 mm"),
    (r"\bcoppia forcelle (\d+) mm\b", r"coppia forcelle, dim. \1 mm"),
    (r"\btecnologia doppio scarico\b", "tecnologia a doppio scarico"),
    (r"\bin materiale (pe-hd|plastico)\b", lambda m: "in " + ("plastica" if m.group(1) == "plastico" else m.group(1))),
    (r"\bmateriale plastico\b", "plastica"), (r"\borinatorio\b", "orinatoio"),
    (r"\btubo multistrato (?!in )(pe-[a-z]+/al/pe-rt)", r"tubo multistrato in \1"),
    (r"\b(pe-[a-z]+/al/pe-rt),? preisolato\b", r"\1 preisolato"),
    (r"\bdim\. (\d+) e (\d+)\b", r"dim. \1/\2"),
    (r"\bper (77\d{4}xx)\b", r"per art. \1"), (r"\bpietra naturale (65\d{4})$", r"pietra naturale, per art. \1"),
    (r"\bdim\. (interno|esterno)\b", r"diametro \1"),
    (r"\b(?:dim\.|dimensione|diametro|diametri)\s*(?=\d)", "dim. "),
    (r"\bm (\d+) x (\d+,\d+)\b", r"m\1x\2"), (r"\bm (\d+)\b", r"m\1"), (r"\bf (10)\b", r"f\1"),
    (r"\bdn (\d+)", r"dn\1"), (r"\badatta per\b", "per"),
    (r"\b(\d+) e (\d+) mm\b", r"\1/\2 mm"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

GAMME = [   # (regex all'inizio del testo minuscolo, nome della gamma o None = solo il marchio)
    (r"tecesquare ii metallo\b", "TECEsquare II Metallo"), (r"tecesquare ii cristallo\b", "TECEsquare II Cristallo"),
    (r"tecesquare ii\b", "TECEsquare II"), (r"tecesquare cristallo\b", "TECEsquare Cristallo"),
    (r"tecesquare metallo\b", "TECEsquare Metallo"), (r"tecesquare\b", "TECEsquare"),
    (r"teceloop cristallo\b", "TECEloop Cristallo"), (r"teceloop\b", "TECEloop"),
    (r"tecelux mini\b", "TECElux Mini"), (r"tecelux (\d+(?: plus)?)\b", r"TECElux \1"), (r"tecelux\b", "TECElux"),
    (r"tecevelvet\b", "TECEvelvet"), (r"tecesolid elettronica\b", "TECEsolid Elettronica"), (r"tecesolid\b", "TECEsolid"),
    (r"teceplanus\b", "TECEplanus"), (r"tecenow\b", "TECEnow"), (r"teceflushpoint\b", "TECEflushpoint"),
    (r"tecefilo-solid\b", "TECEfilo-Solid"), (r"tecefilo\b", "TECEfilo"), (r"teceprofil\b", "TECEprofil"),
    (r"tecebase\b", "TECEbase"), (r"tecebox\b", "TECEbox"), (r"teceneo/one\b", "TECEneo/TECEone"), (r"teceneo\b", "TECEneo"),
    (r"teceone\b", "TECEone"), (r"tecedrainprofile\b", "TECEdrainprofile"),
    (r'tecedrainline "(basic|plate ii|plate|steel ii|steel|quadratum|stone)"', r"TECEdrainline \1"),
    (r"tecedrainline\b", "TECEdrainline"), (r'tecedrainpoint s "stone"', "TECEdrainpoint S stone"),
    (r"tecedrainpoint s (\d{2,3})\b", r"TECEdrainpoint S \1"), (r"tecedrainpoint s\b", "TECEdrainpoint S"),
    (r"teceflex\b", "TECEflex"), (r"tecelogo-push\b", "TECElogo-push"), (r"tecelogo\b", "TECElogo"),
    (r"tecefloor\b", "TECEfloor"), (r"tece seal system\b", "Seal System"), (r"tece\b", None),
]
_GAMME = [(re.compile(a), b) for a, b in GAMME]
_GAMMA_RICAMBIO = re.compile(r"^ricambio (tecebox|teceprofil|teceflex|tecelogo-push)\b\s*")

INCH = r'\d+(?:\.\d/\d|/\d)?"'
TOK_MM = r"\d+(?:,\d+)?(?:/\d+(?:,\d+)?)?"
TOK = r'(?:%s(?:f|m|rp)?|%s)' % (INCH, TOK_MM)
GRUPPO = re.compile(r'(?<![\w./,"])(dim\. )?(%s(?: ?x ?%s)*)( ?mm\b)?' % (TOK, TOK))
FITTING = re.compile(r"^(?:ricambio )?(?:curva|gomito|innesto|raccordo|manicotto|terminale|bocchettone|cappucc|tappo|adattatore|"
                     r"giunto|boccola|staffa con terminali|collettore|valvola|dado|unità di fissaggio|tubo|prolunga)")

MAT_CHUNK = {   # parte dopo la virgola che e' solo un materiale -> (valore, testo nel nome)
    "bronzo al silicio": ("bronzo al silicio", None), "bronzo/bronzo al silicio": ("bronzo/bronzo al silicio", None),
    "bronzo": ("bronzo", None), "ottone standard": ("ottone standard", None), "ottone dr": ("ottone DR", None),
    "ppsu": ("PPSU", None), "pp": ("polipropilene", "polipropilene"), "pe": ("polietilene", "polietilene"),
    "rame": ("rame", None), "acciaio inox": ("acciaio inox", None), "plastica": ("plastica", None),
}
MAT_IN = [   # «in X» nella prima parte del nome
    ("acciaio inox", "acciaio inox", None), ("acciaio zincato", "acciaio zincato", None), ("acciaio", "acciaio", None),
    ("plastica", "plastica", None), ("cristallo", "cristallo", None), ("ottone standard", "ottone standard", None),
    ("ottone dr", "ottone DR", None), ("bronzo al silicio", "bronzo al silicio", None), ("pp", "polipropilene", "polipropilene"),
    ("pe-hd", "PE-HD", None), ("polietilene", "polietilene", None), ("legno", "legno", None),
    ("polistirolo", "polistirolo", None), ("fibra di vetro", "fibra di vetro", None), ("ceramica", "ceramica", None),
]
_MAT_IN = re.compile(r"\bin (%s)\b" % "|".join(re.escape(a) for a, _b, _c in MAT_IN))
MAT_IN_D = {a: (b, c) for a, b, c in MAT_IN}
BLOCCO_PER = {"cassette", "cassetta", "collettore", "collettori", "canaletta", "pareti", "parete", "tubi", "tubo",
              "pozzetti", "pozzetto", "radiatori"}

FIN_WORDS = set("""bianco bianca bianchi bianche nero nera neri grigio grigia beige antracite marrone oro cromato cromata cromati
cromo satinato satinata satinati lucido lucida lucidi opaco opaca opachi spazzolato spazzolata spazzolati metallizzato nichel
ottone bronzo grafite gold optic black chrome red caldo effetto sabbia ruggine acciaio inox cristallo legno di rovere marmo
cemento chiaro ardesia blu notte titanio caffè rubino tasti pulsanti con trattamento antimpronta struttura a diamante lineare
pietra metallo antibatterico antibatterici nichelato""".split())
COLORI = {"bianco": "bianco", "bianca": "bianco", "nero": "nero", "nera": "nero", "grigio": "grigio", "rosso": "rosso",
          "blu": "blu", "giallo": "giallo"}

CASE = [   # maiuscole del nome (sul testo minuscolo), nell'ordine
    (r"\bwc\b", "WC"), (r"\bdn(\d)", r"DN\1"), (r"\bsoft-pe-rt\b", "Soft-PE-RT"), (r"\bpe-xc\b", "PE-Xc"),
    (r"\bpe-rt\b", "PE-RT"), (r"/al/", "/Al/"), (r"(\d) v\b", r"\1 V"), (r"\braccordo a y\b", "raccordo a Y"),
    (r", t,", ", T,"), (r"\bpp\b", "PP"), (r"\(([ab])\)", lambda m: "(" + m.group(1).upper() + ")"), (r"\buni e base\b", "Uni e Base"), (r"\bteceneo/one\b", "TECEneo/TECEone"),
    (r"\bpe-hd\b", "PE-HD"), (r"\bppsu\b", "PPSU"), (r"\bepdm\b", "EPDM"), (r"\beps\b", "EPS"), (r"\bxps\b", "XPS"),
    (r"\busb\b", "USB"), (r"\blc\b", "LC"), (r"\bii\b", "II"), (r"\bslq\b", "SLQ"), (r"\b(pma|aws) 40-63\b", lambda m: m.group(1).upper() + " 40-63"),
    (r"\bhpw-l\b", "HPW-L"), (r"\braz-v\b", "RAZ-V"), (r"\brazfaz\b", "RazFaz"),
    (r"\b(sh|rt)-[a-z0-9-]+\b", lambda m: m.group(0).upper()), (r"\bta 2\.0\b", "TA 2.0"), (r"\brs (\d)", r"RS \1"),
    (r"\b(fm|tp) (\d)", lambda m: m.group(1).upper() + " " + m.group(2)), (r"\bdes\b", "DES"), (r"\bwlg\b", "WLG"),
    (r"\bdeo\b", "DEO"), (r"\bbk\b", "BK"), (r"\bbmb\b", "BMB"), (r"\b(\d)s\b", r"\1S"), (r"\bk2\b", "K2"), (r"\bt8\b", "T8"),
    (r"\bu (\d)\b", r"U \1"), (r"\bf10\b", "F10"), (r"\bm(\d+)", r"M\1"), (r"\bseal system\b", "Seal System"),
    (r"\bfire-?stop\b", "FireStop"), (r"\bdrainbase\b", "Drainbase"), (r"\beasy fit\b", "Easy Fit"), (r"\bocta\b", "Octa"),
    (r"\b(cassett[ae]) uni\b", r"\1 Uni"), (r"\bbase (8|320)\b", r"Base \1"),
    (r"\bcompact (\d+)\b", r"Compact \1"), (r"\bcomfort\b", "Comfort"), (r"\bup (\d+)\b", r"UP \1"),
    (r"\bgeronto\b", "Geronto"), (r'"klimaboden"', '"Klimaboden"'), (r"\bspeedy\b", "Speedy"), (r"\beco fix\b", "Eco Fix"),
    (r"\bservomix\b", "Servomix"), (r"\bconstantmix\b", "Constantmix"), (r"\bteco fastec\b", "Teco Fastec"),
    (r"\bdin\b", "DIN"), (r"\ben (\d)", r"EN \1"), (r"\bei (\d)", r"EI \1"), (r"\bsmart home\b", "Smart Home"),
    (r"\biso\b", "ISO"), (r"\bdilatatrice v\b", "dilatatrice V"), (r"\bpvd\b", "PVD"),
    (r"\bkpa\b", "kPa"), (r"\bdb\b", "dB"), (r"\bkn/m²", "kN/m²"), (r"m² k/w", "m² K/W"), (r"\bah\b", "Ah"),
    (r"\br = ", "R = "), (r"\bh(\d)", r"H\1"), (r"\bal\b(?= con o-ring)", "Al"), (r"\bart\. ", "art. "),
    (r"\bo-ring\b", "O-ring"), (r"\btipo raz-v\b", "tipo RAZ-V"), (r"\bkiwa\b", "Kiwa"),
    (r"\btece(square|loop|lux|velvet|solid|planus|now|flushpoint|filo|profil|base|box|neo|one|drainprofile|drainline|"
     r"drainpoint|flex|logo|floor)\b", lambda m: "TECE" + m.group(1)),
    (r"\btece\b", "TECE"), (r"ø", "Ø"), (r'"(f|m|e)\b', lambda m: '"' + m.group(1).upper()), (r'"rp\b', '"Rp'),
    (r"\bg(\d)", r"G\1"), (r"\bplus\b", "Plus"), (r"\bpush\b", "push"), (r"\bdr\b", "DR"), (r"\bmini\b", "Mini"),
]
_CASE = [(re.compile(a), b) for a, b in CASE]

AMB_LOC = []


def _poll(p):
    p = p.rstrip('"').rstrip("fmrp").rstrip('"')
    if "." in p:
        a, b = p.split(".")
        n, d = b.split("/")
        return float(a) + float(n) / float(d)
    if "/" in p:
        n, d = p.split("/")
        return float(n) / float(d)
    return float(p)


def _tok_nome(x):
    m = re.fullmatch(r'(%s)(f|m|rp)?' % INCH, x)
    if m:
        return m.group(1) + {"f": "F", "m": "M", "rp": "Rp", None: ""}[m.group(2)]
    return x


def _tok_attacco(x):
    m = re.fullmatch(r'(%s)(f|m|rp)?' % INCH, x)
    return m.group(1) + {"f": " F", "m": " M", "rp": " Rp", None: ""}[m.group(2)]


def _misure(t, tipo, at, amb):
    """Gruppi «dim. 16 x 1/2"f x 16» -> «Ø16x1/2"Fx16» + diametro / spessore / attacco."""
    fitting = bool(FITTING.match(tipo))
    tubo = tipo.startswith("tubo")
    # campi e liste di diametri: «dim. 14-25», «dim. 16-32 mm», «dim. 16/20», «dim. 12/14/16/17/20», «per tubi 14-17 mm»
    t = re.sub(r"\bper tubi (\d+-\d+) mm\b", r"per tubi dim. \1 mm", t)

    def campo(m):
        v = m.group(1)
        if re.fullmatch(r"\d+-\d+", v):
            v = v.replace("-", "÷")
        if "diametro" not in at:
            at["diametro"] = F(v + " mm", "descrizione", float(re.match(r"\d+", v).group(0)), "mm")
        return "Ø" + v + " mm"
    t = re.sub(r"\bdim\. (\d+(?:/\d+)*-\d+|\d+(?:/\d+){1,4})(?![\d\"])(?: ?mm)?\b", campo, t)
    primo_pollice = None
    out = []
    pos = 0
    for m in GRUPPO.finditer(t):
        toks = re.split(r" ?x ?", m.group(2))
        inch = [x for x in toks if '"' in x]
        dentro_parentesi = t[:m.start()].count("(") > t[:m.start()].count(")")
        if dentro_parentesi or "bussole" in t:
            continue
        if not (m.group(1) or inch or (fitting and len(toks) >= 2)):
            continue
        if not m.group(1) and len(toks) == 2 and re.fullmatch(r"\d", toks[0]) and inch:
            amb.append("«%s» (quanti attacchi e di che misura?): nessun attributo, lasciato nel nome" % m.group(0).strip())
            continue
        mm = [x for x in toks if '"' not in x]
        if not m.group(1) and any(numero(x.split("/")[0]) > 110 for x in mm):
            continue                                       # «540 x 140 x 88 mm» del collettore: dimensioni, non Ø
        if tipo.startswith("cassetta") and inch:
            continue                                       # «per collettore ... da 3/4"»: e' la misura del collettore
        if mm and "diametro" not in at:
            if tubo and len(mm) == 2 and numero(mm[1].split("/")[0]) < numero(mm[0]) / 3:
                at["diametro"] = F(mm[0] + " mm", "descrizione", numero(mm[0]), "mm")
                at["spessore"] = F(mm[1] + " mm", "descrizione", numero(mm[1].split("/")[0]), "mm")
            else:
                at["diametro"] = F(" x ".join(mm) + " mm", "descrizione", numero(mm[0].split("/")[0]), "mm")
        if inch and primo_pollice is None:
            primo_pollice = inch
            dopo = t[m.end():m.end() + 10]
            val = " x ".join(_tok_attacco(x) for x in inch)
            if dopo.startswith(" eurocono") or (tipo.startswith("adattatore eurocono") and len(inch) == 1):
                val += " eurocono"
            at["attacco"] = F(val, "descrizione", _poll(inch[0]), '"')
        nome = "Ø" + "x".join(_tok_nome(x) for x in toks) + (" mm" if m.group(3) and not inch else "")
        out.append(t[pos:m.start()])
        out.append(nome)
        pos = m.end()
    out.append(t[pos:])
    return "".join(out)


def _materiale_in(prima, at):
    """«in X» nella prima parte: e' il materiale dell'articolo se prima non c'e' «con», «e», «per <cassette...>»."""
    for m in _MAT_IN.finditer(prima):
        prefisso = prima[:m.start()]
        if re.search(r"\b(?:con|e|tra)\b", prefisso):
            continue
        per = re.findall(r"\bper (?:il |la |i |le )?(\w+)", prefisso)
        if per and per[-1] in BLOCCO_PER:
            continue
        val, testo = MAT_IN_D[m.group(1)]
        if "materiale" not in at:
            at["materiale"] = F(val, "descrizione")
        if testo:
            return prima[:m.start()] + "in " + testo + prima[m.end():]
        return prima
    return prima


def _analizza(cod, descr, riga):
    amb = []
    at = {}
    d = " ".join(descr.split())
    d = FIX.get(d, d)
    t = d.lower()
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = t.strip(" ,")

    # --- gamma in testa -> tipo_base ----------------------------------------------------------------------------------
    gamma = None
    for rx, g in _GAMME:
        m = rx.match(t)
        if m:
            gamma = m.expand(g).replace(" plus", " Plus") if g else None
            t = t[m.end():]
            break
    t = re.sub(r"^\s*-\s*", "", t).strip()
    m = re.match(r"(dn\d+) - (.+)$", t)                     # «Tecedrainpoint S Dn 50 - Pozzetto ...»
    if m:
        t = m.group(2) + ", " + m.group(1)
    m = _GAMMA_RICAMBIO.match(t)
    if m and not gamma:
        gamma = {"tecebox": "TECEbox", "teceprofil": "TECEprofil", "teceflex": "TECEflex",
                 "tecelogo-push": "TECElogo-push"}[m.group(1)]
        t = "ricambio " + t[m.end():]
    m = re.match(r"(a strappo) (tubo per riscaldamento radiante|pannello isolante a rotolo) ", t)
    if m:
        t = m.group(2) + " " + m.group(1) + " " + t[m.end():]
    if gamma:
        at["tipo_base"] = F(gamma, "descrizione")
    tipo = re.split(r",\s*(?!\d)", t)[0]

    # --- validita' dei ricambi: «(dal 2021)», «(2003-2020)», «(fino a 2020)», «(per profili doccia fino a 06/2023)» -------
    m = re.search(r"\(([^()]*?)(?:,\s*)?((?:per (?:i )?profili doccia )?(?:dal|da|fino al|fino a) (?:\d\d/)?\d{4}|\d{4}-\d{4})\)", t)
    if m:
        at["validita_ricambio"] = F(m.group(2), "descrizione")
        resto = m.group(1).strip(" ,")
        t = t[:m.start()] + ("(%s) " % resto if resto else "") + "(%s)" % m.group(2) + t[m.end():]

    # --- 8 cm delle cassette Octa = profondita' d'installazione (sito); «a strappo» --------------------------------------
    t = re.sub(r"(?:,\s*|\s+)(?:da\s+)?(?:profondità di montaggio\s+)?\b8 ?cm\b", ", profondità 8 cm", t)

    # --- pollici, F/M, gruppi di misure ---------------------------------------------------------------------------------
    t = re.sub(r'(?<![\d.,/])(\d) (\d/\d)"', r'\1.\2"', t)
    t = re.sub(r'\bfi (%s)' % INCH, r"\1f", t)
    t = re.sub(r'\bfe (%s)' % INCH, r"\1m", t)
    t = re.sub(r'(%s) ?fi\b' % INCH, r"\1f", t)
    t = re.sub(r'(%s) ?fe\b' % INCH, r"\1m", t)
    t = re.sub(r'(%s) filetto femmina\b' % INCH, r"\1f", t)
    t = re.sub(r'\brp (%s)' % INCH, r"\1rp", t)
    t = re.sub(r'\bg (%s)' % INCH, r"g\1", t)
    t = re.sub(r'(\d+(?:,\d+)?) mm x (?=%s)' % INCH, r"\1 x ", t)          # «15 mm x 1/2"»
    # tubi a strappo «dim. 16 (15 x 1,5 mm)»: la misura in mm e' quella del tubo
    m = re.search(r"\bdim\. (\d+) \((\d+) x (\d+,\d+) mm\)", t)
    if m:
        at["diametro"] = F(m.group(2) + " mm", "descrizione", float(m.group(2)), "mm")
        at["spessore"] = F(m.group(3) + " mm", "descrizione", numero(m.group(3)), "mm")
        t = t[:m.start()] + "Ø%sx%s mm (dim. %s)" % (m.group(2), m.group(3), m.group(1)) + t[m.end():]
        amb.append("«dim. %s» del tubo SLQ con misura %s x %s mm: la dimensione %s e' quella dei raccordi? Diametro preso "
                   "%s mm (scritto in mm), «dim. %s» lasciata nel nome" % (m.group(1), m.group(2), m.group(3), m.group(1),
                                                                          m.group(2), m.group(1)))
    if re.match(r"lama di taglio\b", tipo) or re.match(r'pannello preformato "klimaboden"', tipo):
        m = re.search(r"\bdim\. ([\d,]+(?: x [\d,]+)?(?: mm)?)", t)
        if m:
            amb.append("«dimensione %s» (misura di che cosa?): nessun attributo, lasciata nel nome" % m.group(1).replace(" x ", "x"))
            t = t.replace("dim. " + m.group(1), "dimensione " + m.group(1).replace(" x ", "x"))
    t = _misure(t, tipo, at, amb)
    m = re.search(r'\bg(%s)(?: ?x ?g(%s))?' % (INCH, INCH), t)
    if m:
        v = "G" + m.group(1) + (" x G" + m.group(2) if m.group(2) else "")
        at.setdefault("attacco", F(v, "descrizione", _poll(m.group(1)), '"'))
        t = t[:m.start()] + v.replace(" x ", " x ").lower() + t[m.end():]
    m = re.search(r"\bm30x1,5\b", t)
    m2 = re.search(r"\bm30\b(?!x)", t)
    if m2 and re.match(r"tubo (?:rinforzato|flessibile)\b", tipo):
        at.setdefault("attacco", F("M30", "descrizione", 30.0, "M"))
    if re.match(r"tubo (?:rinforzato|flessibile)\b", tipo) and "attacco" not in at:
        m = re.search(r'Ø(\d/\d")', t)
        if m:
            at["attacco"] = F(m.group(1), "descrizione", _poll(m.group(1)), '"')

    # --- altezza, lunghezza, spessore, coibentazione, confezione ---------------------------------------------------------
    m = re.search(r"\baltezza di (montaggio|installazione) (\d+)(?:-(\d+))? mm\b", t)
    if m:
        v = m.group(2) + ("÷" + m.group(3) if m.group(3) else "")
        at["altezza"] = F(v + " mm", "descrizione", float(m.group(2)), "mm")
        t = t[:m.start()] + "altezza di %s %s mm" % (m.group(1), v) + t[m.end():]
    for rx, pre in [(r"\blung\. (\d+) mm\b", ""), (r"\buscita lunghezza (\d+) mm\b", "uscita, "),
                    (r"\blunghezza (\d+(?:,\d+)?) (mm|m)\b", ""), (r"\(l = (\d+) mm\)", "")]:
        m = re.search(rx, t)
        if m and "lunghezza" not in at:
            u = m.group(2) if m.lastindex >= 2 else "mm"
            n = numero(m.group(1))
            at["lunghezza"] = F("%s %s" % (m.group(1), u), "descrizione", n * (1000 if u == "m" else 1), "mm")
            nuovo = pre + "lunghezza %s %s" % (m.group(1), u)
            if rx.startswith(r"\(l"):
                nuovo = "(" + nuovo + ")"
            t = t[:m.start()] + nuovo + t[m.end():]
    m = re.search(r"\bbarra (\d+) m\b", t)
    if m:
        at["lunghezza"] = F("barra da %s m" % m.group(1), "descrizione", float(m.group(1)) * 1000, "mm")
        t = t[:m.start()] + "barra da %s m" % m.group(1) + t[m.end():]
    m = re.search(r"\brotolo (?:da )?(\d+) m\b", t)
    if m:
        at["confezione"] = F("rotolo da %s m" % m.group(1), "descrizione", float(m.group(1)), "m")
        t = t[:m.start()] + "rotolo da %s m" % m.group(1) + t[m.end():]
    m = re.search(r"\brotolo, larghezza rotolo (\d+) mm, lunghezza rotolo (\d+,\d+) m\b|"
                  r"\blarghezza rotolo (\d+) mm, lunghezza rotolo (\d+(?:,\d+)?) m\b", t)
    if m:
        lar, lun = m.group(3), m.group(4)
        at["dimensioni"] = F("larghezza %s mm" % lar, "descrizione", float(lar), "mm")
        at["lunghezza"] = F("%s m" % lun, "descrizione", numero(lun) * 1000, "mm")
        t = t[:m.start()] + "rotolo, larghezza %s mm, lunghezza %s m" % (lar, lun) + t[m.end():]
    m = re.search(r"\blarghezza (\d+) mm\b", t)
    if m and "dimensioni" not in at:
        at["dimensioni"] = F("larghezza %s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
    m = re.search(r"(?:,\s*)(\d+) m$|(?:,\s*)(\d+) m(?=,)", t)
    if m and "lunghezza" not in at and "confezione" not in at:
        n = m.group(1) or m.group(2)
        at["lunghezza"] = F("%s m" % n, "descrizione", float(n) * 1000, "mm")
        t = t[:m.start()] + ", lunghezza %s m" % n + t[m.end():]
    m = re.search(r"\bisolamento (?:da )?(\d+) mm\b", t)
    if m:
        at["coibentazione"] = F("spessore isolante %s mm" % m.group(1), "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + "spessore isolante %s mm" % m.group(1) + t[m.end():]
    m = re.search(r"\bda (\d+,\d+) mm\b", t)
    if m and tipo.startswith("pellicola"):
        at["spessore"] = F(m.group(1) + " mm", "descrizione", numero(m.group(1)), "mm")
        t = t[:m.start()] + "spessore %s mm" % m.group(1) + t[m.end():]
    if re.match(r"pannello isolante a rotolo a strappo\b", tipo):
        m = re.search(r",\s*(\d+) mm$", t)
        if m:
            at["spessore"] = F(m.group(1) + " mm", "descrizione", float(m.group(1)), "mm")
    m = re.search(r"\((\d+) pz\)", t)
    if m:
        at["confezione"] = F(m.group(1) + " pz", "descrizione", float(m.group(1)), "pz")
    # lunghezza in fondo ai pezzi dei drenaggi, ai set di collegamento WC e ai collegamenti per radiatori
    m = re.search(r",\s*(\d+) mm$", t)
    if m and "lunghezza" not in at and "dimensioni" not in at:
        n = m.group(1)
        if gamma and gamma.startswith(("TECEdrainline", "TECEdrainprofile")) and re.match(
                r"(?:canaletta|profilo doccia|griglia|inserto piastrellabile|cover)\b", tipo):
            at["lunghezza"] = F(n + " mm", "descrizione", float(n), "mm")
        elif re.match(r"set di collegamento wc\b", tipo):
            at["lunghezza"] = F(n + " mm", "descrizione", float(n), "mm")
        elif re.match(r"gomito per collegamento radiatore\b", tipo):
            at["lunghezza"] = F(n + " mm", "descrizione", float(n), "mm")
            amb.append("«%s mm» del gomito per radiatore senza «lunghezza»: preso come lunghezza come i fratelli TECEflex "
                       "(«Lung. 300 Mm»)" % n)
    m = re.search(r"\b(\d+) x (\d+)(?: x (\d+))? mm\b", t)
    if m and "dimensioni" not in at and (not FITTING.match(tipo) or float(m.group(1)) > 110):
        v = " x ".join(g for g in m.groups() if g) + " mm"
        at["dimensioni"] = F(v, "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + v + t[m.end():]
    m = re.search(r"\b(\d+)-(\d+) mm\b", t)
    if m and re.match(r"piedini di montaggio\b", tipo):
        v = "%s÷%s" % m.groups()
        if gamma == "TECEdrainline" and v not in fonti.PIEDINI_DRAINLINE:
            amb.append("Piedini «%s÷%s mm»: il sito dice 139-182 mm per il pozzetto «maxi» (contraddizione): campo di "
                       "regolazione non inserito, lasciato nel nome" % m.groups())
        else:
            at["campo_regolazione"] = F(v + " mm", "descrizione", float(m.group(1)), "mm")
        t = t[:m.start()] + v + " mm" + t[m.end():]

    # --- elettrico, DN, portata, temperature, normative ----------------------------------------------------------------
    t = re.sub(r"\b(\d+) v/(\d+) v\b", r"\1/\2 v", t)
    m = re.search(r"\b(\d+(?:,\d+)?)(?:/(\d+))? v\b", t)
    if m:
        v = m.group(1) + ("/" + m.group(2) if m.group(2) else "") + " V"
        if cod == "9242352":
            amb.append("«rete da 12 V» (catalogo) e «alimentazione da rete 230 V» (sito TECEplanus orinatoio): tensione non "
                       "inserita, lasciata nel nome")
        else:
            at["tensione"] = F(v, "descrizione", numero(m.group(1)), "V")
    dns = re.findall(r"\bdn(\d+(?:/\d+)?)\b", t)
    if dns:
        at["dn"] = F(" e ".join("DN" + x for x in dict.fromkeys(dns)), "descrizione", float(dns[0].split("/")[0]), "DN")
    m = re.search(r"\b(\d+,\d+) l/s\b", t)
    if m:
        q = numero(m.group(1))
        mp = re.search(r'pozzetto di drenaggio "(\w+)"', t)
        sito = fonti.PORTATA_POZZETTI.get(mp.group(1)) if mp and gamma == "TECEdrainline" else None
        if sito is not None and abs(sito - q) > 1e-6:
            amb.append("Portata «%s l/s» del pozzetto «%s»: il sito dice %s l/s (contraddizione): portata non inserita, "
                       "lasciata nel nome" % (m.group(1), mp.group(1), it(sito)))
        else:
            at["portata"] = F(m.group(1) + " l/s", "descrizione", round(q * 3.6, 3), "m³/h")
    m = re.search(r"\b(\d+)-(\d+) °C\b", t)
    if m:
        v = "%s÷%s °C" % m.groups()
        if re.match(r"(?:set )?termometro\b", tipo):
            amb.append("Scala «%s» del termometro: non c'e' un attributo «campo di misura», lasciata nel nome" % v)
        else:
            at["campo_regolazione"] = F(v, "descrizione", float(m.group(1)), "°C")
        t = t[:m.start()] + v + t[m.end():]
    norme = []
    for m in re.finditer(r"\b(din (?:en )?\d+(?:-\d+)?|en \d{3,5}|ei \d+)\b", t):
        if re.search(r"\bper [^,]*$", t[:m.start()]) and not m.group(1).startswith("ei"):
            continue                                                         # «O-ring per dispositivo ... EN 1717»
        norme.append(m.group(1).upper())
    if norme:
        at["normativa"] = F(", ".join(dict.fromkeys(norme)), "descrizione")
    m = re.search(r"\b(\d+(?:,\d+)?) kg\b", t)
    if m:
        at["peso"] = F(m.group(1) + " kg", "descrizione", numero(m.group(1)), "kg")

    # --- vie, attacchi, circuiti -----------------------------------------------------------------------------------------
    m = re.search(r"\b(?:a )?(\d+) vie\b", t)
    if m and not tipo.startswith("cassetta"):
        at["vie"] = F(m.group(1), "descrizione", float(m.group(1)))
    m = re.search(r"\b(\d+) (attacchi|circuiti di riscaldamento)\b", t)
    if m:
        at["n_derivazioni"] = F(m.group(1), "descrizione", float(m.group(1)))
        t = t[:m.start()] + "%s %s" % (m.group(1), m.group(2).split()[0]) + t[m.end():]
    m = re.search(r"\bcon valvola di chiusura (\d)x\b", t)
    if m:
        amb.append("«%sx» del collettore universale (%s vie come i fratelli scritti per intero?): nessun attributo, lasciato "
                   "nel nome" % (m.group(1), m.group(1)))

    # --- materiali -------------------------------------------------------------------------------------------------------
    parti = re.split(r",\s*(?!\d)", t)
    parti[0] = _materiale_in(parti[0], at)
    for rx, val in [(r"\bpe-xc/al/pe-rt\b", "PE-Xc/Al/PE-RT"), (r"\bpe-rt/al/pe-rt\b", "PE-RT/Al/PE-RT"),
                    (r"\bpe-rt tipo 2\b", "PE-RT tipo 2"), (r"(?<!soft-)\bpe-rt\b", "PE-RT"), (r"\bpe-xc\b", "PE-Xc"),
                    (r"\beps (\d+)\b", None), (r"\beps\b", "EPS"), (r"\bxps\b", "XPS"), (r"\bepdm\b", "EPDM"),
                    (r"\bacciaio inox\b", "acciaio inox")]:
        m = re.search(rx, t if rx.startswith(r"\beps") else parti[0])
        if m and "materiale" not in at:
            prima = parti[0][:m.start()] if m.string is parti[0] else ""
            if re.search(r"\b(?:con|e)\b", prima):
                continue
            at["materiale"] = F(val or "EPS " + m.group(1), "descrizione")
    if re.match(r"(?:gomito|ricambio)? ?(?:per )?collegamento radiatore|gomito collegamento radiatore|gomito per collegamento", tipo) \
            and re.search(r"\brame\b", t) and "materiale" not in at:
        at["materiale"] = F("rame", "descrizione")
    nuove = [parti[0]]
    finiture = []
    for p in parti[1:]:
        q = re.sub(r"\((?:[^()]*?(?:dal|da|fino a|fino al) [\d/]+|\d{4}-\d{4}|\d+ pz)\)", "", p).strip()
        parole = re.findall(r"[a-zàèéìòùø]+", q)
        if q in MAT_CHUNK:
            val, testo = MAT_CHUNK[q]
            if "materiale" not in at:
                at["materiale"] = F(val, "descrizione")
            nuove.append(p.replace(q, testo) if testo else p)
            continue
        m = re.fullmatch(r"(plastica) (bianc[ao]|grigi[oa])", q)
        if m:
            at.setdefault("materiale", F("plastica", "descrizione"))
            at["colore"] = F(COLORI.get(m.group(2), "grigio"), "descrizione")
            nuove.append(p)
            continue
        if len(parole) == 1 and parole[0] in COLORI and q == parole[0]:
            at.setdefault("colore", F(COLORI[parole[0]], "descrizione"))
            nuove.append(p)
            continue
        if parole and all(w in FIN_WORDS for w in parole) and not re.fullmatch(r"(?:con )?trattamento antimpronta", q):
            m = re.match(r"(acciaio inox|acciaio) (.+)$", q)
            if m and not parole[0] in ("tasti", "pulsanti") and "materiale" not in at:
                at.setdefault("materiale", F(m.group(1), "descrizione"))
                finiture.append(m.group(2))
            elif q in ("acciaio inox",):
                at.setdefault("materiale", F("acciaio inox", "descrizione"))
            else:
                finiture.append(q)
        nuove.append(p)
    t = ", ".join(nuove)
    if finiture:   # nell'ordine del catalogo: v2 toglie i pezzi piu' lunghi per primi («nichel metallizzato» prima di «metallizzato»)
        at["finitura"] = F(", ".join(finiture), "descrizione")
    if gamma and "Cristallo" in gamma:
        at.setdefault("materiale", F("cristallo", "descrizione"))
    if tipo.startswith("tubo"):
        m = re.search(r"\b(rosso|blu|giallo)\b", t)
        if m:
            at.setdefault("colore", F(m.group(1), "descrizione"))
        if re.search(r"\bgas\b", t):
            at["fluidi"] = F("gas", "descrizione")
            t = re.sub(r"\bgas\b", "per gas", t, count=1)
    if re.match(r"(?:boccola a pressare|manicotto slq con boccola a pressare)\b", tipo):
        at["tipo_raccordo"] = F("a pressare", "descrizione")
    if re.search(r"\beurocono\b", t):
        at["tipo_raccordo"] = F("eurocono", "descrizione")

    # --- compatibilita' ------------------------------------------------------------------------------------------------
    for rx, val in [(r"\bper (teco fastec)\b", "Teco Fastec"), (r"\bper (cassette uni e base)\b", "cassette Uni e Base"),
                    (r"\bper (cassette octa ii, base 8, base 320 e compact 320)\b",
                     "cassette Octa II, Base 8, Base 320 e Compact 320"),
                    (r"\bper (cassette octa e compact 320)\b", "cassette Octa e Compact 320"),
                    (r"\bper (pinza dilatatrice raz-v)\b", "pinza dilatatrice RAZ-V"),
                    (r"\bper (attrezzo dilatatore raz-v)\b", "attrezzo dilatatore RAZ-V"), (r"\bper (hpw-l)\b", "HPW-L"),
                    (r"\bper (teceneo/one)\b", "TECEneo/TECEone"),
                    (r"\bper (cassett[ae] (?:uni|octa(?: ii)?)(?: e compact 320)?)\b", None),
                    (r"\bper ((?:unità |attrezzi |utensili )?razfaz(?: compact)?)\b", None),
                    (r"\bper (valvola ad incasso)\b", None),
                    (r"\bper (art\. \d+x*)\b", None), (r'\bper (pozzetto "\w+"(?: e "\w+")?)', None)]:
        m = re.search(rx, t)
        if m and "compatibilita" not in at:
            at["compatibilita"] = F(val or m.group(1), "descrizione")
    m = re.search(r"\((tece(?:lux|square|velvet|loop|now|solid)[^()]*)\)$", t)
    if m and re.match(r"kit (?:ii )?per pastiglie", tipo):
        lista = m.group(1)
        t = t[:m.start()].rstrip() + ", per " + lista
        at["compatibilita"] = F(_maiuscole(lista), "descrizione")

    # --- nome ---------------------------------------------------------------------------------------------------------
    nome = _maiuscole(t)
    if gamma and not re.search(r"(?<!\w)%s(?!\w)" % re.escape(gamma), nome):
        nome += ", " + gamma
    nome = re.sub(r"\s{2,}", " ", nome)
    nome = re.sub(r",\s*,", ",", nome).strip(" ,")
    nome = nome[:1].upper() + nome[1:]
    if "compatibilita" in at:
        at["compatibilita"]["valore"] = _cerca_come(at["compatibilita"]["valore"], nome)
    nome, at = fonti.integra(cod, nome, at, gamma, tipo, amb)
    AMB_LOC[:] = amb
    return nome, at


def _maiuscole(s):
    for rx, b in _CASE:
        s = rx.sub(b, s)
    return s


def _cerca_come(v, nome):
    """Il valore come e' scritto nel nome (maiuscole), cosi' v2 lo toglie."""
    i = nome.lower().find(v.lower())
    return nome[i:i + len(v)] if i >= 0 else v


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMBIGUI = [
    (r"\b(H107,5|H112)\b", "«%s» senza unita' (cm? il modulo TECEbox Octa II scrive 1075 mm): nessuna altezza, lasciato nel nome"),
    (r"\b(interm\.)", "«%s» dei raccordi TECEflex scritti in maiuscolo (intermedio?): non spiegato, lasciato nel nome"),
    (r"\bscarico (Al) con O-ring", "«%s» del canotto di scarico (alluminio? preposizione?): nessun materiale, lasciato nel nome"),
    (r"\b(300 kPa)", "«%s» del pannello XPS (resistenza a compressione?): nessun attributo, lasciato nel nome"),
    (r"\b(rotolo 1,5 mm x 50 m)", "«%s» della pellicola (1,5 m di larghezza?): nessun attributo, lasciato nel nome"),
    (r"\b(10/150)\b", "«%s» della fascia perimetrale (spessore/altezza in mm?): nessun attributo, lasciato nel nome"),
    (r"\b(\d+ e \d+ mm)\b", "«%s» della staffa doppia (interassi?): nessun attributo, lasciato nel nome"),
]
_analizza_base = _analizza


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
