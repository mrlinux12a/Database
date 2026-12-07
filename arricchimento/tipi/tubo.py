# -*- coding: utf-8 -*-
"""Famiglia madre «Tubo» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/tubo.md).

Prima c'era un solo tipo con 1.354 articoli di 18 cataloghi: canne fumarie (GBD), canali dell'aria (Air Control), tubi di
scarico (Bampi, Geberit), tubi per lo scarico della condensa e in rame per i condizionatori (Tecnosystemi, Tecnogas),
multistrato (Geberit, Giacomini, Tece, Aquatechnik), PE-X / PE-RT (Giacomini, Tece), PP-R (Aquatechnik, Giacomini), inox,
acciaio zincato e cupronichel a pressare (Raccorderie Metalliche), CSST (Eurotis), preisolati per il solare (K-Flex), e molti
pezzi che non sono tubi da impianto (canotti dei sifoni Ghidini, tubi di cacciata, tronchetti filettati, ricambi Geberit).

Criterio (ricerca del 2026-11-27): ETIM tiene i tubi nel gruppo «Pipes» (EG015530) e li divide per MATERIALE: «Plastic pipe,
smooth» (EC010882: PE, PP, PP-R, PE-X, PVC; anche scarico e fognatura, sono tra i sinonimi), «Multi-layered pipe, smooth»
(EC010225), «Steel pipe» (EC011386), «Stainless steel pipe» (EC010950), «Copper pipe» (EC011533), «Cast-iron pipe»
(EC011303), «Pre-insulated plastic pipe» (EC011704, anche «tube system for solar appliance»); le canne fumarie
(«Single-walled flue gas pipe» EC011299, «Concentric flue gas/air supply pipe» EC010899) e i canali dell'aria («Round air
duct» EC011444) sono in un altro gruppo. Diametro, spessore, SDR, isolamento, colore, pressione restano caratteristiche.
-> prima l'IMPIANTO (canna fumaria, canali dell'aria, scarico, scarico condensa, impianti frigoriferi, solare termico,
gas), poi per le tubazioni dell'acqua il MATERIALE / sistema (multistrato, PE-X / PE-RT, PP-R, inox, acciaio, rame, CSST).
Un tubo di impianto con il materiale scritto sta ANCHE nel tipo del materiale (gas multistrato, rame per condizionatori,
Twin Solar in acciaio inox corrugato).

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (materiale, tipo_base, fluidi).
  * Aquatechnik Multi-Calor (anche Isoline / Isoline-Plus, che il catalogo scrive «Multi-Calor Isoline tubo»): multistrato.
    Il catalogo non lo scrive; la pagina HTML del catalogo Aquatechnik su pinaxo.com (Safety / Safety-Plus, pagina 8,
    «Materiali di base») dice «multilayer multi-calor and multi-eco pipes» con lo strato intermedio in alluminio, e la
    pagina 16 da' la EN ISO 21003 (sistemi multistrato) ai Multi-Calor in guaina corrugata (aquatechnik_fonti.py).
  * Aquatechnik Multi-Gas: «per gas» (gamma e Linea «Tubo Multi-Gas»); il materiale non e' scritto ne' sulle pagine lette:
    nessun «anche» nel multistrato.
  * Raccorderie Metalliche Steelpres «zincato»: acciaio al carbonio (gamma steelPRES, tubi UNI EN 10305-3); Marinepres
    «cupronichel»: con il rame.
  * Falsi amici (vanno nella loro famiglia, che c'e' gia'): canotti e tubi dei sifoni (Ghidini, Geberit, Lira) -> «Canotto per
    scarico» come i «Tubo squadra / a gomito» di Piana; tubi di cacciata (Bampi, Tirinnanzi, Geberit Ø44) -> «Tubo di
    cacciata»; tubi ad immersione dei sifoni Geberit -> «Sifone»; flessibili Geberit -> «Flessibile»; tubi di carica R410A
    Tecnosystemi -> «Tubo flessibile per vuoto e carico» (dove sono gia' quelli R407C); tubo pneumatico e tubo di protezione
    dei comandi pneumatici -> «Pulsante di scarico WC» (come Tirinnanzi «Tubo per pulsanti pneumatici»); troppopieno della
    cassetta Geberit Tipo290 -> «Valvola di scarico WC» (come i «Tubo troppopieno» Tirinnanzi); rotoli di tubo in rame
    cromato Piana e tubi di collegamento cromati Giacomini R194 / R541N -> «Tubetto di collegamento» (come «Tubetto in
    rotoli» Tirinnanzi); «Tubo filettato» Effebi Tof Link 283 / B3531A -> «Vite prolungata / tronchetto»; Fischer «Tubo
    filettato G 1/2" 2 m» -> «Barra filettata».
"""
import re

from .raccordi import prepara, traduci, e_fumi, frigo

MADRE = "Tubo"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/tubo.md"

FUMI, ARIA, SCAR, COND, FRIGO, SOL, GAS = "FUMI", "ARIA", "SCAR", "COND", "FRIGO", "SOL", "GAS"
MULTI, PEX, PPR, CSST, INOX, ACC, RAME, NO = "MULTI", "PEX", "PPR", "CSST", "INOX", "ACC", "RAME", "NO"
NOMI = {FUMI: "Tubo per canna fumaria", ARIA: "Tubo per canali dell'aria / VMC", SCAR: "Tubo per scarico",
        COND: "Tubo per scarico condensa", FRIGO: "Tubo per impianti frigoriferi",
        SOL: "Tubo preisolato per solare termico", GAS: "Tubo per gas",
        MULTI: "Tubo multistrato", PEX: "Tubo in PE-X / PE-RT", PPR: "Tubo in PP-R (polifusione)",
        CSST: "Tubo corrugato in acciaio inox (CSST)", INOX: "Tubo in acciaio inox",
        ACC: "Tubo in acciaio al carbonio / zincato", RAME: "Tubo in rame / cupronichel",
        NO: "Tubo (da precisare)"}
TIPI = list(NOMI.values())

# famiglie che ci sono gia' (falsi amici)
CANOTTO, CACCIATA, SIFONE, FLESS = "Canotto per scarico", "Tubo di cacciata", "Sifone", "Flessibile"
CARICA, PULSANTE, VALV_WC = "Tubo flessibile per vuoto e carico", "Pulsante di scarico WC", "Valvola di scarico WC"
TUBETTO, TRONCHETTO, BARRA = "Tubetto di collegamento", "Vite prolungata / tronchetto", "Barra filettata"
LAVATRICE = "Raccordo per lavatrice e lavastoviglie"


def _falsi_amici(a):
    """-> (famiglia, incerto, anche) per i pezzi che non sono tubi da impianto, altrimenti None."""
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    if re.search(r"^tub[oi] (?:di )?cacciata\b", n1):                                  # Bampi «Tubo di cacciata WC / alto»
        return CACCIATA, False, ()
    if cat == "Giuseppe Tirinnanzi" and re.search(r"^tubo (?:bianco|cromato|esterno per turca|telescopico)", n1):
        return CACCIATA, False, ()                                                    # regola Tirinnanzi di famiglie_comuni
    if cat == "Geberit" and re.search(r"^tubo pvc con manicotto ø44\b", n1):         # Ø44 = curve «per cassetta» Geberit
        return CACCIATA, True, ()
    if cat == "Ghidini Faustino Bosco" and re.search(r"scarico cassetta", n1):
        return CACCIATA, True, (CANOTTO,)
    if re.search(r"^tubo flessibile singolo\b.*\bper gas r\d", n1):                   # tubi di carica Toolsplit R410A, R32
        return CARICA, False, ()
    if re.search(r"^tubo pneumatico\b", n1) or (cat == "Geberit" and re.search(r"^tubo di protezione$", n1)):
        return PULSANTE, True, ()
    if cat == "Geberit" and re.search(r"^tubo del troppopieno\b", n1):
        return VALV_WC, True, ()
    if cat == "Geberit" and re.search(r"^tubo (?:ad )?immersione\b", n1):           # ricambi dei sifoni (Tauchrohr)
        return SIFONE, False, ()            # «Sifone» divisa il 2026-11-27: tipo «Parte di ricambio per sifone» (sicuro)
    if cat == "Geberit" and re.search(r"^tubo (?:flessibile corazzato|flex dn\d+)", n1):
        return FLESS, False, ()
    if cat == "Geberit" and re.search(r"^tubo (?:d'uscita|ingresso)\b", n1):         # tubo d'uscita / d'ingresso del sifone
        return CANOTTO, False, ()                     # «Canotto per scarico» divisa il 2026-12-07: il tipo lo da' canotto.py
    if cat == "Ghidini Faustino Bosco":                                               # tubi dei sifoni Ø26-50
        flex = bool(re.search(r"^pipeflex\b|flessibile", n1))
        lav = (LAVATRICE,) if "lavatrice" in n1 else ()
        return CANOTTO, False, lav                    # flessibili e lavatrice: tipo loro in canotto.py (2026-12-07)
    if cat == "Lira SPA" and re.search(r"^tubo in ottone\b", n1):                     # Ricambi e griglie: tubo Ø40?
        return CANOTTO, True, ()
    if cat == "Piana" and re.search(r"^rotolo tubo in rame\b", n1):                  # come «Tubetto in rotoli» Tirinnanzi
        return TUBETTO, False, (RAME,)
    if cat == "Giacomini" and re.search(r"modello r(?:194|541n)\b", n1):             # tubi cromati per valvole radiatore
        return TUBETTO, True, ((RAME,) if "rame" in n1 + " " + a["mat"] else ())
    if re.search(r"^tubo filettato\b", n1):
        if cat == "Effebi":                                                           # Tof Link 283 lunghezza 40 mm, B3531A
            return TRONCHETTO, True, ()
        if cat == "Fischer":                                                          # «G 1/2" 2 m»: come «Barra filettata G»
            return BARRA, True, ()
    return None


def e_aria(a):
    """Canali dell'aria: Linea «Distribuzione aeraulica» / ventilazione, «per VMC» (non e_aria di raccordi.py: la sua
    «tubo corrugato» prenderebbe i tubi corrugati Multi-Calor / Multi-Gas e quelli della condensa)."""
    return bool(re.search(r"aeraulic|ventilazion", a["ls"]) or re.search(r"\bvmc\b|air-flow", a["n1"]))


def e_condensa(a):
    return bool(re.search(r"scarico condensa|pompe con serbatoio|pompe condens", a["ls"]) or re.search(r"condensa", a["n1"]))


def e_scarico(a):
    n1, ls, fl, cat = a["n1"], a["ls"], a["fl"], a["cat"]
    return bool(re.search(r"bamplast|silent-pp|^105 pe /", ls) or "reflue" in fl or
                re.search(r"tubo di scarico|scarico di ricambio", n1))


def e_gas(a):
    fl = a["fl"].replace("gas inerti", "")
    return bool(re.search(r"\bgas\b", fl) or re.search(r"multi-gas|eurogas|\bper (?:gas|metano|gpl)\b|uni-cig", a["n1"] + " " + a["tb"])
                or re.search(r"\bgas\b", a["ls"]) and a["cat"] in ("Eurotis", "Aquatechnik"))


def materiale(a):
    """-> codice del tipo per materiale / sistema, oppure NO."""
    n1, mat, tb, ls = a["n1"], a["mat"], a["tb"], a["ls"]
    t = n1 + " " + mat
    if re.search(r"multistrato|multi-calor|/al/|-al-", t + " " + tb):
        return MULTI
    if re.search(r"\bcsst\b|^giunto corrugato\b", n1):
        return CSST
    if re.search(r"pp-r\b|pp-rct|polipropilene random", t) or re.search(r"fusio-technik|giacogreen", ls + " " + tb):
        return PPR
    if re.search(r"pe-?x|pe-rt", t):
        return PEX
    if mat.startswith("acciaio inox") or re.search(r"^inoxpres", tb):
        return INOX
    if re.search(r"^steelpres", tb) or re.search(r"\bacciaio\b", mat):
        return ACC
    if re.search(r"\brame\b|cupronichel", t):
        return RAME
    return NO


def dividi(art):
    a = prepara(art)
    n1, cat = a["n1"], a["cat"]
    r = _falsi_amici(a)
    if r:
        return traduci(r, NOMI)
    m = materiale(a)
    if e_fumi(a):
        return NOMI[FUMI], False, ()
    if e_aria(a):
        return NOMI[ARIA], False, ()
    if e_condensa(a):
        return NOMI[COND], False, ()
    if re.search(r"^tubo flessibile singolo\b", n1) and "toolsplit" in a["ls"]:
        return CARICA, False, ()
    if frigo(a):
        return traduci((FRIGO, False, (RAME,) if m == RAME else ()), NOMI)
    if re.search(r"solar", n1 + " " + a["ls"]):                                     # K-Flex Twin Solar, Tecnosystemi Showgas
        inox_corr = bool(re.search(r"anulare flessibile in acciaio inox", a["mat"]))
        return traduci((SOL, bool(re.search(r"^kit\b", n1)), (CSST,) if inox_corr else ()), NOMI)
    if e_gas(a):
        anche = (m,) if m in (MULTI, CSST) else ()                  # gas in multistrato / CSST: anche nel materiale
        if re.search(r"\bacqua\b", a["fl"]) and anche:              # «per acqua e gas» (giunto corrugato Eurotis)
            return traduci((m, True, (GAS,)), NOMI)
        return traduci((GAS, False, anche), NOMI)
    if e_scarico(a):
        return NOMI[SCAR], cat == "Tece", ()                                          # Tece: ricambi del modulo WC
    if m == CSST:
        return NOMI[CSST], bool(re.search(r"^giunto corrugato\b", n1)), ()
    return NOMI[m], False, ()
