# -*- coding: utf-8 -*-
"""Famiglia madre «Collare di fissaggio» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/collare_fissaggio.md).

Prima c'era un solo tipo con 1.124 articoli di 10 cataloghi (Oter 364, Raccorderie Metalliche 342, Fischer 227, Geberit 71,
Air Control 32, GBD 32, Tecnogas 25, Tirinnanzi 21, Tecnosystemi 7, Bampi 3): collari per tubi in acciaio e rame con e senza
guarnizione, collari per tubi in PE / PVC e per lo scarico, collari a parete delle canne fumarie, collari dei canali
dell'aria, collari per tubi isolati dei condizionatori, collari sprinkler, punti fissi, collari in nylon / rame per tubi
rame, collari per profilato.

Criterio (ricerca del 2026-11-27): ETIM tiene i collari nel gruppo «Mounting material for ducts and pipes» (EG020077) e li
divide per COSTRUZIONE: «Two-part bracket square» (EC003158, sinonimi pipe clamp / pipe bracket / screw clamp), «One-piece
bracket» (EC011409), «Cold-bridge-free bracket» (EC010220, collari per tubi isolati), «Pipe pendulum suspension»
(EC010276); le clip in plastica sono «Tube clamp» (EC000368, sinonimo pipe clip). Materiale, protezione (zincato, inox),
attacco (M8/M10, 1/2"), chiusura sono CARATTERISTICHE; la guarnizione e' una caratteristica anche qui (attributo
`guarnizione`: EPDM, gomma, PVC, silicone). I cataloghi dividono per uso (Oter: «Collari per tubi ferro e rame», «per tubi
in polietilene», «in acciaio inox», «per tubi fumo», «sprinkler», «refrigerazione»; Raccorderie Metalliche: «Collari ferro /
gomma / inox / nylon / rame»; Fischer: «Collari per tubi», «Fissaggi per condotte di ventilazione», «Punti fissi di
scorrimento»).
-> prima l'IMPIANTO / la FUNZIONE (canna fumaria, canali dell'aria, punto fisso, tubi isolati / frigoriferi, sprinkler, tubi
di scarico e in PE / PVC, profilato, tubi rame in nylon / rame), poi tutti gli altri in un tipo «per tubi (standard)»:
guarnizione, leggero / pesante, materiale, attacco restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (materiale, tipo_base).
  * Raccorderie Metalliche: la Serie «Collari pesanti gommati polietil.» ha collari pesanti in pollici (363/G, 272/01): la
    parola «polietil» della Serie non basta per il tipo «in PE»; conta il nome («per tubo polietilene / PE»).
  * Raccorderie Metalliche 272/01 «FM-UL»: le approvazioni FM / UL sono quelle degli impianti sprinkler, ma «sprinkler» non
    e' scritto: sprinkler in giallo, anche standard.
  * Fischer KFT: «KFT 64,0 per tubazioni frigorifere»; le sorelle KFT 42,4 e 114,3 (stessa sigla) in giallo.
  * Geberit: i collari, braccialetti e coppelle delle Linee «105 PE» e «090 Silent-PP» e i «per fissaggio, Pluvia» sono di
    tubi di scarico; i braccialetti di ricambio dei moduli Combifix / Duofix (compatibilita' dal sito) in giallo.
  * Bampi Polo-clip «per tubi Ø125-160» e Tecnogas «Collare di fissaggio Ø20» della Serie «Accessori scarico condensa»: scarico
    in giallo (il catalogo non scrive «scarico»).
  * un tipo per funzione (punto fisso) sta ANCHE nel tipo dell'impianto quando e' scritto (Geberit PE / Pluvia: anche scarico).
"""
import re

from .raccordi import prepara, traduci

MADRE = "Collare di fissaggio"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/collare_fissaggio.md"

FUMI, ARIA, FISSO, ISOL, SPRINK, SCAR, PROF, RAME, STD = "FUMI", "ARIA", "FISSO", "ISOL", "SPRINK", "SCAR", "PROF", "RAME", "STD"
NOMI = {FUMI: "Collare di fissaggio per canna fumaria / tubi fumo",
        ARIA: "Collare di fissaggio per canali dell'aria / VMC",
        FISSO: "Collare di fissaggio per punto fisso / scorrevole",
        ISOL: "Collare di fissaggio per tubi isolati / impianti frigoriferi",
        SPRINK: "Collare di fissaggio per impianti sprinkler",
        SCAR: "Collare di fissaggio per tubi di scarico e in PE / PVC",
        PROF: "Collare di fissaggio per profilato (ad incastro)",
        RAME: "Collare di fissaggio per tubi rame (in nylon o in rame)",
        STD: "Collare di fissaggio per tubi (standard)"}
TIPI = list(NOMI.values())


def e_scarico(a):
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    if re.search(r"\bper tub[oi] (?:pe|pe/pvc|polietilene|pvc|pluviali)\b|\bpluvia\b|silent-pp", n1):
        return True, False
    if cat == "Oter" and "collari  per tubi in polietilene" in ls.replace("collari per", "collari  per"):
        return True, False
    if cat == "Geberit" and re.search(r"^105 pe /|^090 silent-pp /", ls):
        return True, False
    if cat == "Geberit" and re.search(r"^braccial", n1):                       # ricambi dei moduli WC Combifix / Duofix
        return True, True
    if re.search(r"polo-clip", n1) or "scarico condensa" in ls:
        return True, True
    return False, False


def dividi(art):
    a = prepara(art)
    n1, ls, cat, mat, tb = a["n1"], a["ls"], a["cat"], a["mat"], a["tb"]
    scar, scar_inc = e_scarico(a)
    if cat == "GBD SPA" or re.search(r"tubi fumo", n1):
        return NOMI[FUMI], False, ()
    if re.search(r"aeraulic|ventilazi", ls) or re.search(r"\bvmc\b|air-flow|climatizzazione", n1):
        return NOMI[ARIA], False, ()
    if re.search(r"punto fisso|punti fissi", n1 + " " + ls) or re.search(r"^ffp-?c\b", tb):
        return traduci((FISSO, False, (SCAR,) if scar and not scar_inc else ()), NOMI)
    if re.search(r"refrigerazion|frigorifer|raffreddamento|\bisolato\b.*\bper tub[oi] rame", n1):
        return NOMI[ISOL], False, ()
    if re.search(r"^kft\b", tb):                                               # sorelle del KFT «per tubazioni frigorifere»
        return NOMI[ISOL], True, ()
    if re.search(r"sprinkler", n1):
        return NOMI[SPRINK], False, ()
    if re.search(r"\bfm-ul\b", n1):
        return traduci((SPRINK, True, (STD,)), NOMI)
    if scar:
        return NOMI[SCAR], scar_inc, ()
    if re.search(r"per profilato", n1):
        return NOMI[PROF], False, ()
    if re.search(r"ad incastro", n1):                                          # Fischer FCI: «per profilato» non scritto
        return NOMI[PROF], True, ()
    if re.search(r"\bper tub[oi] rame\b|\bin rame\b|\bnylon\b|\brame/cromo\b", n1) or re.search(r"^(?:nylon|rame)", mat):
        return NOMI[RAME], False, ()
    return NOMI[STD], False, ()
