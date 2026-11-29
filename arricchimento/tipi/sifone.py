# -*- coding: utf-8 -*-
"""Famiglia madre «Sifone» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/sifone.md).

Prima c'era un solo tipo con 358 articoli di 12 cataloghi (Ghidini 124, Geberit 75, Lira 71, Tirinnanzi 30, Tece 18,
Tecnosystemi 14, Bampi 9, Ercos 7, Tecnogas 5, Piana 3, Caleffi 1, Watts 1): sifoni per lavabo / bidet (a bottiglia, a S,
tubolari, salvaspazio, di design), per lavello (Spazio Lira, a 1-2-3 vie Ghidini), per lavatrice (a incasso, esterni), per
vasca e piatto doccia, per orinatoio, a pavimento e chiusure antiodore per pozzetti (TECEdrainline / drainpoint S), sifoni
della rete di scarico (Firenze, per turca, pluviale, PE di Geberit), sifoni per lo scarico della condensa dei climatizzatori e
del gruppo di sicurezza (Caleffi 319, Watts SIF), e ricambi Geberit (corpi sifone, tubi ad immersione, vaschette, flange).

Criterio (ricerca del 2026-11-27): ETIM ha una classe per i sifoni degli apparecchi, EC010195 «P, S, beaker siphon» (gruppo
«Inlet and outlet fittings»; sinonimi bidet trap, sink trap, washer trap, cup siphon, P-trap, S-trap), con le caratteristiche
«Shape» (Cup / P / S / P/S-siphon), materiale, superficie, colore, «Type of odour seal» (Water / Mechanical / Membrane),
misure, «With extra hose socket connection» (attacco lavatrice), «With drain plug»: la FORMA e l'attacco lavatrice restano
caratteristiche. Gli scarichi a pavimento hanno una classe loro (EC010284 «Floor drain», «With siphon»). I produttori dividono
per APPARECCHIO: Geberit (catalog.geberit.it, «Allacciamenti apparecchi»: sifoni per lavabo, per bidet, per lavello, per
lavatrice, per piatti doccia, per vasche, per orinatoi), Lira (Linee «Sifoni Spazio per lavelli», «Spazio Bagno per lavabo»,
«per lavabi e bidet», «per lavabo disabili»), Ghidini (sifoni per lavabo/bidet, lavello, lavatrice, vasca, doccia).
-> per APPARECCHIO / IMPIANTO; forma (bottiglia, S, tubolare, salvaspazio), 1/2/3 vie, attacco lavatrice, piletta, materiale,
finitura restano filtri. Un tipo per le parti di ricambio (corpi, tubi ad immersione, vaschette, flange) e uno «da precisare».

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, compatibilita' (dal sito: Ghidini «lavello», «lavabo/bidet»…;
Geberit «Orinatoi …»).
  * Lavabo / bidet: «lavab», «bidet», «per colonna», «Monolith» lavabo, Linee Lira «Spazio Bagno», «lavabi e bidet»,
    «lavabo disabili», Serie Ercos «Complementi Lavabi»; le forme a bottiglia / a S / tubolari / salvaspazio / «crea spazio» /
    «visual» senza l'apparecchio scritto in giallo (sono le forme dei sifoni da lavabo, ETIM «beaker / S-siphon», ma
    l'apparecchio non e' scritto).
  * Lavello: «lavell», «bacin», «vasche», Linee Lira «per lavelli» e «Spazio NT» (senza compatibilita': giallo); l'«attacco
    lavatrice» di un sifone da lavello e' una caratteristica (ETIM): resta nel lavello; un sifone a tubo «con attacco
    lavatrice» senza apparecchio scritto: lavello in giallo, anche lavatrice.
  * Lavatrice / lavastoviglie: «lavatric», «lavastovigl», «asciugatric» (non «attacco lavatrice»); gli «scarichi sifonati»
    Tirinnanzi per lavatrice (erano in «Raccordo per lavatrice e lavastoviglie», restano anche li').
  * Vasca / doccia: «doccia», «vasca» (Lira: la «vasca» e' quella del lavello), «vasche Solid Surface».
  * Orinatoio: «orinat», «orinale», «urinal», compatibilita' Geberit «Orinatoi».
  * A pavimento / antiodore per pozzetto: «sifone a pavimento», «pozzett», «canalina», membrane e tappi antiodore TECE
    (ETIM «Type of odour seal: Membrane / Mechanical»); il «Filtro e sifone per canalina doccia» Ghidini in giallo.
  * Rete di scarico: Firenze, turca, piovana / pluviale, sifoni PE di Geberit (Linea «105 PE»).
  * Condensa / impianto: «condensa», Linee «Scarico condensa» / «Sifoni antiodore split» (Tecnogas, Tecnosystemi), «gruppo
    (di) sicurezza» (Caleffi 319, Watts SIF); il «Terminale antiscarafaggio» Tecnosystemi in giallo.
  * Parti: «corpo sifone», «tubo (ad) immersione», «vaschetta», «anello di centraggio», «flangia … per sifone», «ricambio
    cestello», «sifone interno per art.», «parti incasso», «gancio di rimozione».
  * Falso amico: il «Sifone con comando catenella» Tirinnanzi (Linea «Ricambi cassette») e' il sifone di scarico di una
    cassetta WC (la «batteria») -> «Valvola di scarico WC», in giallo.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Sifone"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/sifone.md"

LAV, CUC, LVT, DOC, ORI, PAV, RETE, COND, PARTE, NO = ("LAV", "CUC", "LVT", "DOC", "ORI", "PAV", "RETE", "COND", "PARTE",
                                                       "NO")
NOMI = {LAV: "Sifone per lavabo / bidet",
        CUC: "Sifone per lavello",
        LVT: "Sifone per lavatrice / lavastoviglie",
        DOC: "Sifone per vasca / doccia",
        ORI: "Sifone per orinatoio",
        PAV: "Sifone a pavimento / antiodore per pozzetto",
        RETE: "Sifone per WC alla turca e rete di scarico (Firenze, pluviale)",
        COND: "Sifone per scarico condensa / di impianto",
        PARTE: "Parte di ricambio per sifone",
        NO: "Sifone (da precisare)"}
TIPI = list(NOMI.values())

VALVOLA_WC = "Valvola di scarico WC"
RACC_LAVATRICE = "Raccordo per lavatrice e lavastoviglie"

ORDINE = (LAV, CUC, LVT, DOC)


def _apparecchi(a, comp):
    """Apparecchi scritti (nome, compatibilita', Linea/Serie), in ordine."""
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    testo = n1 + " | " + comp
    trovati = []
    if re.search(r"lavab|bidet|\bper colonna\b|monolith", testo) or \
            re.search(r"spazio bagno|lavabi e bidet|lavabo disabili|complementi lavabi", ls):
        trovati.append(LAV)
    if re.search(r"lavell|bacin|\bvasche\b(?! solid)|due vasche|una vasca", testo) or "per lavelli" in ls:
        trovati.append(CUC)
    if re.search(r"(?<!attacco )lavatric|lavastovigl|asciugatric", testo):
        trovati.append(LVT)
    vasca_lira = cat == "Lira SPA" and "vasca" in testo                   # Lira: «vasca» = vasca del lavello
    if re.search(r"\bdocc|\bvasca\b|vasche solid", testo) and not vasca_lira:
        trovati.append(DOC)
    if vasca_lira and LAV not in trovati:
        trovati.append(CUC)
    return [t for t in ORDINE if t in trovati]


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if re.search(r"^sifone con comando catenella", n1) or "ricambi cassette" in ls:
        r = VALVOLA_WC, True, ()
    elif re.search(r"^(?:corpo sifone|tubo (?:ad )?immersione|vaschetta|anello di centraggio|flangia|kit flangia|"
                   r"ricambio cestello|sifone interno|parti incasso|gancio di rimozione)", n1):
        r = PARTE, False, ()
    elif re.search(r"^terminale antiscarafaggio", n1):
        r = COND, True, ()
    elif re.search(r"condensa|gruppo (?:di )?sicurezza", n1) or \
            re.search(r"scarico condensa|antiodore split", ls):
        r = COND, False, ()
    elif re.search(r"orinat|orinale|urinal", n1) or "orinatoi" in comp:
        r = ORI, False, ()
    elif re.search(r"^filtro e sifone", n1):
        r = PAV, True, ()
    elif re.search(r"^sifone a pavimento|pozzett|canalina|membrana cattura odori|tappo antiodor|tecedrain", n1):
        r = PAV, False, ()
    elif re.search(r"firenze|turca|piovana|pluvial", n1) or (cat == "Geberit" and re.search(r"\b105 pe\b", ls)):
        r = RETE, False, ()
    elif re.search(r"^scarico sifonato", n1):                      # Tirinnanzi: stavano in «Raccordo per lavatrice…»
        r = (LVT, False, (RACC_LAVATRICE,)) if re.search(r"lavatric", n1) else (LVT, True, (RACC_LAVATRICE,))
    elif re.search(r"due bacinelle", n1):                         # Geberit Ø1.1/2"x40: «lavello» non e' scritto
        r = CUC, True, ()
    else:
        app = _apparecchi(a, comp)
        if cat == "Lira SPA" and "vasca doppia" in n1 and "lavabo disabili" in ls:
            r = LAV, True, (CUC,)                                  # Linea «per lavabo disabili», «soluzione per vasca doppia»
        elif len(app) == 1:
            r = app[0], False, ()
        elif app:
            r = app[0], True, tuple(app[1:])
        elif re.search(r"attacco lavatrice", n1):
            r = CUC, True, (LVT,)
        elif cat == "Lira SPA" and "spazio nt" in ls:
            r = CUC, True, ()
        elif re.search(r"bottiglia|^sifone (?:a |lavabo )?\"?s\"?\b|tubolare|salvaspazio|crea spazio|visual|\btondo\b|"
                       r"\bquadrato\b|tappo (?:laterale|posteriore)", n1):
            r = LAV, True, ()
        else:
            r = NO, False, ()
    return traduci(r, NOMI)
