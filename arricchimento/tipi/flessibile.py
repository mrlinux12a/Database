# -*- coding: utf-8 -*-
"""Famiglia madre «Flessibile» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/flessibile.md).

Prima c'era un solo tipo con 541 articoli di 9 cataloghi (Neoperl 361, Piana 51, Tirinnanzi 46, Tecnosystemi 40, Geberit 28,
Tece 5, Ercos 4, Teco 4, Bampi 2): flessibili di collegamento per rubinetteria e sanitari (Flexcore, Parinox, Lavinox,
Piana DN10-DN15), tubi doccia, flessibili gas (Supergas, SIM-G, per contatori, per caldaia, per valvole di apparecchi gas),
flessibili per gasolio / bruciatore, flessibili per l'acqua della caldaia, antivibranti, e i flessibili delle cassette WC
(ricambi Geberit, Tece, Bampi, Tirinnanzi); accanto, le famiglie «Tubo flessibile per vuoto e carico» (attrezzatura per
impianti frigoriferi) e «Raccordo flessibile di scarico» (Tirinnanzi: «Flessibile per scarico WC», «Flessibile di scarico»).

Criterio (ricerca del 2026-11-27): ETIM separa i flessibili per USO: «Flexible metal connecting hose» (EC011399, gruppo «Hoses
and hose cabinets»: sinonimi water connection hose, heating hose, oil hose; adatto ad acqua potabile / calda / di
riscaldamento / olio sono caratteristiche), «Shower hose» (EC011535, gruppo «Sanitary showers»), «Corrugated metal hose»
(EC010443, CSST); materiale, treccia, attacchi, lunghezza, estensibile sono CARATTERISTICHE. I cataloghi dividono come
l'impianto: Neoperl «Acqua / Tubi per passaggio acqua», «Tubi doccia», «Gas», «Gasolio»; Piana «Attacchi flessibili per impianti
idrosanitari» e «antivibranti»; Tecnosystemi Showgas «Flessibili, valvole gas e raccordi»; Tirinnanzi «Doccette /
flessibili», «Rubinetti a galleggiante», «Ricambi cassette».
-> per l'USO / IMPIANTO: collegamento dell'acqua (rubinetteria, sanitari), doccia / doccetta, gas, caldaia (acqua), gasolio /
bruciatore, antivibrante, cassetta WC / WC bidet, con le due famiglie di flessibili che c'erano come tipi loro.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (compatibilita' dal sito).
  * Tirinnanzi Serie «Doccette / flessibili / accessori montaggio»: «Flessibile doccia …» -> doccia; «Flessibile cromato
    lunghezza 150 cm … M15x1», «doppia graffatura», «inox estensibile … 150÷200 cm», «Tedeschi con cono»: doccia in giallo
    («doccia» non e' scritto: tubi lunghi cromati con attacchi da doccetta); «monoforo»: collegamento acqua.
  * Tirinnanzi Serie «Rubinetti a galleggiante / galleggianti» («Flessibile acciaio … bicono», «inox tubetto 10 mm»): cassetta
    WC in giallo, anche collegamento acqua (la Serie dice il galleggiante, il nome no).
  * Neoperl «Kitchen-flex»: doccia / doccetta in giallo, anche collegamento acqua (flessibile della doccetta da cucina?).
  * Geberit ricambi: la compatibilita' del sito dice dove vanno (cassette Sigma / Kappa / AP / Unica, rubinetti a galleggiante,
    AquaClean -> cassetta WC / WC bidet; «Rubinetterie per lavabo tipo 60», «Orinatoi Preda, Selva e Tamina» -> collegamento
    acqua; «Sifoni per vasca … erogazione al troppopieno» -> collegamento acqua in giallo). «Doppio tubo aria per tipo70»,
    «Doppio tubo per l'aria»: tubi pneumatici dei comandi a distanza -> «Pulsante di scarico WC» (come i «Tubo pneumatico» della
    madre «Tubo»), in giallo; «Flessibile completo Sigma70 / Tipo70» (placche Sigma70, comandi a distanza tipo 70): cassetta WC
    in giallo, anche «Pulsante di scarico WC».
  * Tecnosystemi «Flessibile estensibile gas per allacciamento caldaia»: gas, anche caldaia; «Flessibile trecciato per
    centraline» (Showgas, Serie «Regolatori ed elettrovalvole»): gas in giallo; «Kit allacciamento caldaie»: caldaia in giallo.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Flessibile"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/flessibile.md"

ACQUA, DOCCIA, GAS, CALD, GASOLIO, ANTIV, WC, CARICA, SCAR, NO = (
    "ACQUA", "DOCCIA", "GAS", "CALD", "GASOLIO", "ANTIV", "WC", "CARICA", "SCAR", "NO")
NOMI = {ACQUA: "Flessibile di collegamento per acqua (rubinetteria, sanitari)",
        DOCCIA: "Flessibile doccia / doccetta",
        GAS: "Flessibile per gas",
        CALD: "Flessibile per allacciamento caldaia",
        GASOLIO: "Flessibile per gasolio / bruciatore",
        ANTIV: "Flessibile antivibrante",
        WC: "Flessibile per cassetta WC / WC bidet",
        CARICA: "Tubo flessibile per vuoto e carico",                    # famiglia che c'era (Tecnogas, Tecnosystemi)
        SCAR: "Raccordo flessibile di scarico",                         # famiglia che c'era (Tirinnanzi)
        NO: "Flessibile (da precisare)"}
TIPI = list(NOMI.values())

PULSANTE = "Pulsante di scarico WC"

C_WC = r"cassett|rubinetti a galleggiante|batterie di scarico|aquaclean|placche di comando|comandi a distanza"
R_WC = r"cassett|galleggiant|\bwc\b|sigma|kappa|unica|ap12\d|up\d{3}|tipo ?383|aquaclean|octa|teceone|valvola di riempimento|bsilent"


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    r = None
    if cat in ("Tecnogas", "Tecnosystemi") and (re.search(r"vuoto|per carico gas|\br\d{2,3}[a-z]?\b", n1) or
                                                "vuoto/carico" in ls):
        r = CARICA, False, ()
    elif re.search(r"scaric", n1) and cat == "Giuseppe Tirinnanzi":
        r = SCAR, False, ()
    elif re.search(r"^doppio tubo (?:aria|per l'aria)", n1):
        r = PULSANTE, True, ()
    elif re.search(r"sigma70|tipo70", n1):
        r = WC, True, (PULSANTE,)
    elif "antivibrant" in n1 or "antivibranti" in ls:
        r = ANTIV, False, ()
    elif "gasolio" in ls or "bruciatore" in n1:
        r = GASOLIO, False, ()
    elif re.search(r"\bgas\b", n1) or re.search(r"/ gas\b|^010 gas", ls):
        r = GAS, False, (CALD,) if "caldaia" in n1 else ()
    elif cat == "Tecnosystemi" and "centraline" in n1:
        r = GAS, True, ()
    elif re.search(r"caldai", n1):
        r = CALD, "kit allacciamento" in n1, ()
    elif "tubi doccia" in ls or "complementi doccia" in ls or re.search(r"\bdoccia\b", n1):
        r = DOCCIA, False, ()
    elif "kitchen-flex" in n1:
        r = DOCCIA, True, (ACQUA,)
    elif cat == "Giuseppe Tirinnanzi" and "ricambi cassette" in ls:
        r = WC, False, ()
    elif cat == "Giuseppe Tirinnanzi" and "rubinetti a galleggiante" in ls:
        r = WC, True, (ACQUA,)
    elif cat == "Giuseppe Tirinnanzi" and re.search(r"galleggiant|unibox|2004/2012", n1):
        r = WC, bool(re.search(r"unibox|2004/2012", n1)), ()
    elif cat == "Giuseppe Tirinnanzi" and "doccette" in ls:
        if "monoforo" in n1:
            r = ACQUA, False, ()
        else:                                       # tubi cromati lunghi, doppia graffatura, estensibili, «Tedeschi» con cono
            r = DOCCIA, True, ()
    elif cat == "Bampi" and "risciacquo wc" in ls:
        r = WC, False, ()
    elif cat in ("Geberit", "Tece"):
        if re.search(r"rubinetterie per lavabo|orinatoi", comp):
            r = ACQUA, False, ()
        elif re.search(r"sifoni per vasca", comp) or re.search(r"corazzato", n1):
            r = ACQUA, True, ()
        elif re.search(C_WC, comp) or re.search(R_WC, n1):
            r = WC, False, ()
        elif re.search(r"rivestimento", n1):        # «Flessibile rivestimento PVC» senza compatibilita': come i Sigma8
            r = WC, True, ()
    elif cat in ("Neoperl", "Piana"):
        r = ACQUA, False, ()
    if r is None:
        r = NO, False, ()
    return traduci(r, NOMI)
