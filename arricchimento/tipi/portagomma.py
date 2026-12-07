# -*- coding: utf-8 -*-
"""Famiglia madre «Portagomma» divisa in TIPI (2026-12-07; scelte in proposte_tipi/portagomma.md).

Prima c'era un solo tipo con 145 articoli di 7 cataloghi (Effebi 70, Tirinnanzi 40, Raccorderie Metalliche 18, Lira 8,
Piana 3, Geberit 2, Ghidini 1) + 21 ANCHE (bocchettoni portagomma e raccordi curvi per pompa Tirinnanzi): portagomma
filettati maschio / femmina (Effebi Tof Link 25-28 «Roma», Tirinnanzi raccordi portagomma, RM articolo 344 / 344L inox),
portagomma per pompe (Effebi Excelsior Tof Link 29/30, Tirinnanzi «per pompe»), portagomma per gas UNI 7141 (metano / GPL),
portagomma di scarico (Lira ricambi Ø25-40 e per lavatrice, Geberit ricambi dei sifoni), portagomma per rubinetti con girello
/ dado girevole (Effebi K002 per Sky / Viva, kit Star, Piana con ghiera, Tirinnanzi).

Criterio (2026-12-07): ETIM tiene i portagomma nel gruppo «Hose couplings» (EG015520), diviso per SISTEMA di accoppiamento
(DSP, Storz, a punta / dairy): non sono i nostri; forma (diritto, 90°, T, 3 vie) e filetto sono caratteristiche. I cataloghi
li mettono con l'IMPIANTO: Tirinnanzi «Rubinetti / raccordi / accessori per gas» e «Complementi per impianti
igienico-sanitari», Lira «Raccordi per lavastoviglie e lavatrici» / «Ricambi», Effebi raccordi Tof Link e ricambi dei
rubinetti. -> prima l'impianto / l'uso scritto (gas, scarico, rubinetto, pompe), poi i filettati.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita'.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Portagomma"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/portagomma.md"

FIL, POMPA, GAS, SCAR, RUB, NO = "FIL", "POMPA", "GAS", "SCAR", "RUB", "NO"
NOMI = {FIL: "Portagomma filettato (maschio / femmina)",
        POMPA: "Portagomma per pompe / tipo Excelsior",
        GAS: "Portagomma per gas (UNI 7141)",
        SCAR: "Portagomma per scarico e lavatrice",
        RUB: "Portagomma per rubinetti (con girello / dado girevole)",
        NO: "Portagomma (da precisare)"}
TIPI = list(NOMI.values())

POLL = r'\d"|ø\d/\d'


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if re.search(r"\buni 7141|\bgpl\b|metano|\bper gas\b", n1) or "per gas" in ls:
        r = GAS, False, ()
    elif re.search(r"excelsior|per pomp", n1):
        r = POMPA, False, ()
    elif cat in ("Lira SPA", "Geberit") or re.search(r"lavatric|lavastovigl|scarico|sifon", n1 + " | " + ls + " | " + comp):
        r = SCAR, False, ()
    elif re.search(r"girello|dado girevole|con ghiera|sede piana|^kit portagomma|\bper (?:sky|viva)\b", n1) or \
            "ricambi" in ls and cat == "Effebi" or "rubinetti" in ls:
        r = RUB, False, ()
    elif cat == "Ghidini Faustino Bosco":                         # «Dado con portagomma in ottone»: Ghidini fa scarichi
        r = SCAR, True, ()
    elif "doppio portagomma" in n1:                               # ABS grigio, Ø17x17 … Ø24x24: giunzione di due tubi
        r = SCAR, True, ()                                        # Linea «Complementi igienico-sanitari» (scarichi)
    elif "complementi x impianti igienico" in ls:                 # Tirinnanzi «Portagomma Ø1" femmina x 16/18/20»
        r = FIL, True, (SCAR,)
    elif re.search(r"\bmaschio\b|\bfemmina\b|\d\"m|\d\"f", n1) or re.search(POLL, n1):
        r = FIL, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
