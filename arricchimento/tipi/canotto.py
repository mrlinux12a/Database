# -*- coding: utf-8 -*-
"""Famiglia madre «Canotto per scarico» divisa in TIPI (2026-12-07; scelte in proposte_tipi/canotto.md).

Prima c'era un solo tipo con 231 articoli di 5 cataloghi (Tirinnanzi 103, Piana 63, Ghidini 60, Geberit 4, Lira 1): i tubi
che vanno dal sifone al muro / allo scarico (Ø24-40 mm, ottone cromato / grezzo / dorato, rame, ABS, polipropilene), diritti
(lisci, con battente, con cartella, con flangia, con ghiera, rigati, nervati), curvi (a squadra, curve a 90° / a pipa / 45°,
a «S», eccentrici, a gomito), telescopici (Piana), flessibili (Pipeflex, Bellow, tubi pieghevoli in rame), per lo scarico
della lavatrice, e i pezzi per unirli (giunzioni, bicchieri, «Ti per canotti» Tirinnanzi).

Criterio (ricerca del 2026-12-07): nessuna classe ETIM trovata per il canotto (le ricerche danno solo sifoni completi); i
cataloghi dividono per FORMA del tubo: Piana Serie «Canotti» (liscio, con cartella, con ghiera, rigato, curvo, eccentrico,
telescopico), Tirinnanzi Serie «Canotti e curve in ottone cromato» (canotti, curve a 90° / a pipa, giunzioni, bicchieri) e
«Raccordi flessibili di scarico Easyflex», Ghidini tubi diritti / a squadra / flessibili Pipeflex.
-> per FORMA / FUNZIONE: diritto, curvo / eccentrico, telescopico, flessibile, per scarico lavatrice, giunzioni e raccordi;
materiale, finitura, Ø, lunghezza, battente / cartella / ghiera / rosone restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV.
"""
import re

from .raccordi import prepara, traduci, LAVATRICE

MADRE = "Canotto per scarico"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/canotto.md"

DIR, CURVO, TELE, FLEX, LAV, GIUNZ, NO = "DIR", "CURVO", "TELE", "FLEX", "LAV", "GIUNZ", "NO"
NOMI = {DIR: "Canotto diritto (liscio, con battente, cartella o ghiera)",
        CURVO: "Canotto curvo / a squadra / eccentrico",
        TELE: "Canotto telescopico",
        FLEX: "Canotto flessibile / pieghevole",
        LAV: "Canotto per scarico lavatrice / lavastoviglie",
        GIUNZ: "Giunzione / raccordo per canotti",
        NO: "Canotto per scarico (da precisare)"}
TIPI = list(NOMI.values())
MANICOTTO, RIDUZIONE, TEE, WC = "Manicotto per scarico", "Riduzione per scarico", "Tee per scarico", "Canotto per WC"


def dividi(art):
    a = prepara(art)
    n1, ls = a["n1"], a["ls"]
    if re.search(r"lavatrice|lavastoviglie", n1):
        r = LAV, False, (LAVATRICE,)
    elif re.search(r"^bicchiere ridotto", n1):
        r = GIUNZ, False, (RIDUZIONE,)
    elif re.search(r"^ti per canotti", n1):
        r = GIUNZ, False, (TEE,)
    elif re.search(r"^giunzione .*per canotti", n1):
        r = GIUNZ, False, (MANICOTTO,)
    elif re.search(r"^giunzione|^bicchiere", n1):
        r = GIUNZ, False, ()                                     # giunzioni delle curve, con fissaggio a muro; bicchieri
    elif re.search(r"telescopic", n1):
        r = TELE, False, ()
    elif re.search(r"pipeflex|flessibil|pieghevol|bellow", n1) or "easyflex" in ls:
        r = FLEX, False, ()
    elif re.search(r"^curva|squadra|a gomito|\bcurv[oa]\b|eccentric|a \"s\"|\bpipa\b|\d\d°", n1):
        r = CURVO, False, ()
    elif re.search(r"morsetto wc", n1):
        r = DIR, True, (WC,)                                     # Tirinnanzi «confez. con morsetto WC»: per il WC?
    elif re.search(r"^(?:canotto|kit canotti|cannotto|tubo)\b", n1):
        r = DIR, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
