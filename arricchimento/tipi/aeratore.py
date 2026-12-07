# -*- coding: utf-8 -*-
"""Famiglia madre «Aeratore» divisa in TIPI (2026-12-07; scelte in proposte_tipi/aeratore.md).

Prima c'era un solo tipo con 165 articoli di 5 cataloghi (Neoperl 90, Tirinnanzi 59, Piana 13, Ercos 2, Effebi 1):
aeratori a vite M16-M28 maschio / femmina, aeratori nascosti Caché (M16,5 / M18,5 / M21,5 / M24 STD, Coin Slot),
rettangolari, a snodo, a portata limitata (PCA, Econom, «portata limitata / costante», ECO 6 litri), Clinic per le
strutture sanitarie, rompigetto e frangigetto, assortimenti. Accanto c'erano «Cartuccia per aeratore» (18) e «Snodo per
aeratore» (6): diventano tipi della madre con il loro nome.

Criterio (2026-12-07): ETIM non ha una classe per l'aeratore (e' la caratteristica «With aerator» del rubinetto,
EC011375); Neoperl divide gli aeratori in «Threaded aerators» (CACHÉ = nascosti, anche Coin Slot), «Aerators with housings»
(Perlator / Honeycomb, Clinic) e «Special designs» (rettangolari); i cataloghi italiani tengono a parte rompigetto,
snodi, cartucce interne (Tirinnanzi «Aereatori ed accessori» / «Rompigetto», Piana «Aeratori e rompigetto» /
«Risparmio acqua»).
-> prima la FUNZIONE scritta (risparmio d'acqua, strutture sanitarie: ANCHE la forma se non e' quella a vite), poi la
FORMA (a vite, nascosto, a snodo, rettangolare); filetto, maschio / femmina, finitura, colore, getto (laminare, spray)
restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Aeratore"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/aeratore.md"

VITE, CACHE, SNODO, RETT, RISP, CLINIC, ROMPI, ASSORT, CART, SNODO_P, NO = (
    "VITE", "CACHE", "SNODO", "RETT", "RISP", "CLINIC", "ROMPI", "ASSORT", "CART", "SNODO_P", "NO")
NOMI = {VITE: "Aeratore a vite (standard, M16-M28)",
        CACHE: "Aeratore nascosto (Caché / Coin Slot)",
        SNODO: "Aeratore orientabile / a snodo",
        RETT: "Aeratore rettangolare",
        RISP: "Aeratore a risparmio d'acqua / portata limitata",
        CLINIC: "Aeratore per strutture sanitarie (Clinic)",
        ROMPI: "Rompigetto universale (a fascetta)",
        ASSORT: "Assortimento di aeratori",
        CART: "Cartuccia per aeratore",
        SNODO_P: "Snodo per aeratore",
        NO: "Aeratore (da precisare)"}
TIPI = list(NOMI.values())
CANNUCCIA = "Cannuccia flessibile"


def _forma(n1):
    """-> (forma, incerto, anche) dalla forma scritta."""
    if re.search(r"snodo|nodo sferico", n1):
        return SNODO, False, ()
    if re.search(r"\bcache\b|caché", n1):
        return CACHE, False, ()
    if re.search(r"coin.slot", n1):
        return CACHE, False, ()                                  # Neoperl: CACHÉ Coin Slot (si monta con una moneta)
    if re.search(r"rettangolar", n1):
        return RETT, False, ()
    return VITE, False, ()


def dividi(art):
    a = prepara(art)
    n1, ls = a["n1"], a["ls"]
    if re.search(r"^(?:cartuccia|interno per aeratore|filtro aeratori)", n1):
        r = CART, False, ()
    elif re.search(r"^(?:snodo|attacco rapido a snodo)", n1):
        r = SNODO_P, False, ()
    elif re.search(r"^(?:assortimento|scatola aeratori)", n1):
        r = ASSORT, False, ()
    elif re.search(r"spiralato|con flessibile", n1):
        r = CANNUCCIA, False, ()                                  # aeratore su cannuccia flessibile / a molla
    elif re.search(r"^rompigetto \d+ cm\b", n1):
        r = CANNUCCIA, True, ()                                   # Tirinnanzi «Rompigetto 15 cm … con aeratore»
    elif re.search(r"rompigetto regolabile con fascett", n1):
        r = ROMPI, False, ()
    elif re.search(r"rubinetto artistico", n1):
        r = NO, True, ()
    else:
        forma = _forma(n1)
        if re.search(r"\bclinic\b", n1):
            r = CLINIC, False, tuple(x for x in (forma[0],) if x != VITE)
        elif re.search(r"\bpca\b|portata (?:limitata|costante)|\beco \d|\becono?m\b|max [\d,]+ l/min", n1) \
                or "risparmio acqua" in ls:
            r = RISP, False, tuple(x for x in (forma[0],) if x != VITE)
        elif re.search(r"^rompigetto", n1):
            r = forma[0], True, ()                                # rompigetto filettato con aeratore: e' un aeratore?
        elif forma[0] == VITE and re.search(r"con raccordo", n1):
            r = VITE, True, ()                                    # Piana «Aeratore con raccordo Ø3/4" femmina»
        else:
            r = forma
    return traduci(r, NOMI)
