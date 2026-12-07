# -*- coding: utf-8 -*-
"""Famiglia madre «Piletta» divisa in TIPI (2026-12-07; scelte in proposte_tipi/piletta.md).

Prima c'era un solo tipo con 230 articoli di 7 cataloghi (Ghidini 68, Lira 67, Tirinnanzi 49, Ercos 18, Geberit 16, Piana 9,
Tecnosystemi 3): pilette di scarico per lavabo e bidet (click clack, saltarello, scarico libero, In & Out, Simplex), per
lavello (Basket, Salterello, Gattinara, con cestello), per vasca, per doccia (sifonate, sifoidi, per piatto doccia), per
lavatoi (pilettoni), piletta ibrida per orinatoi Geberit, pilette per lo scarico della condensa Tecnosystemi, pilette per
cassoni e ricambi di cassette WC (Tirinnanzi). Accanto c'era la famiglia «Piletta passaparete» (Effebi Tof Link 21/22,
Tirinnanzi «per cassoni»): diventa un tipo della madre con il suo nome.

Criterio (ricerca del 2026-12-07): ETIM non ha trovato una classe per la piletta sola (EC010195 e' il sifone; il meccanismo
click clack / pop-up / scarico libero e il troppopieno sono caratteristiche); Ghidini divide per APPARECCHIO (pilette per
lavabo / bidet, lavello, vasca, doccia, lavatoio), Lira ha le «Pilette universali» per lavello (foro 90, «lavelli inox,
sintetici e ceramica»), Geberit le tiene con il sifone dell'apparecchio (vasca, lavello, doccia, orinatoio).
-> per APPARECCHIO; meccanismo, troppopieno, griglia, materiale, finitura, attacco restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita', tipo_base.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Piletta"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/piletta.md"

LAVABO, LAVELLO, VASCA, DOCCIA, LAVATOIO, ORIN, COND, PASSA, NO = ("LAVABO", "LAVELLO", "VASCA", "DOCCIA", "LAVATOIO", "ORIN",
                                                                  "COND", "PASSA", "NO")
NOMI = {LAVABO: "Piletta per lavabo / bidet",
        LAVELLO: "Piletta per lavello",
        VASCA: "Piletta per vasca",
        DOCCIA: "Piletta per doccia / piatto doccia",
        LAVATOIO: "Piletta per lavatoio (pilettone)",
        ORIN: "Piletta per orinatoio",
        COND: "Piletta per scarico condensa",
        PASSA: "Piletta passaparete",
        NO: "Piletta (da precisare)"}
TIPI = list(NOMI.values())
VALV_WC = "Piletta per valvola di scarico WC"          # famiglia che c'e' gia' (Bampi)


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    t = n1 + " | " + comp
    if re.search(r"condensa", n1) or "scarico cond" in ls:
        r = COND, False, ()
    elif re.search(r"passaparete|cassoni|cilindrica", n1) or "cassoni" in ls:
        r = PASSA, False, ()
    elif re.search(r"monolith|\boli\d", n1) or "ricambi cassette" in ls:
        r = VALV_WC, True, ()                                     # Tirinnanzi: ricambi di cassette (Monolith, OLI74)
    elif re.search(r"orinato", t):
        r = ORIN, False, ()
    elif re.search(r"lavatoi|pilettone", t):
        r = LAVATOIO, False, ()
    elif re.search(r"doccia|sifoide", t):
        r = DOCCIA, False, ()
    elif re.search(r"\bvasc[ah]e?\b", t):
        r = VASCA, False, ()
    elif re.search(r"lavell|cestello|fire-clay|gattinara|basket", t) or (cat == "Lira SPA" and "salterello" in tb):
        r = LAVELLO, False, ()
    elif re.search(r"lavab|bidet|spazio bagno|bagno bass", t) or re.search(r"lavab[oi]", ls):
        r = LAVABO, False, ()
    elif re.search(r"^scarico automatico", n1):
        r = LAVABO, False, ()                                     # Ghidini 576: piletta automatica per lavabo (sito)
    elif re.search(r"\bsimplex\b", n1):
        r = LAVABO, True, ()                                      # Ghidini Simplex Ø65 senza apparecchio: le sorelle sono lavabo/bidet
    elif cat == "Lira SPA" and "pilette universali" in ls:
        r = LAVELLO, True, ()                                     # Lira «Pilette universali» senza apparecchio scritto
    elif re.search(r"click clack|clik-clak|saltarello|scarico libero|in & out|simple rapid|tappo antifurto", n1):
        r = LAVABO, False, ()                                     # meccanismi delle pilette da lavabo / bidet
    elif re.search(r"ø1\"|ø1\.1/4\"", n1) and not re.search(r"ø1\.1/2\"|ø2\"", n1):
        r = LAVABO, True, (NO,)                                   # 1" / 1.1/4" senza apparecchio: quasi sempre lavabo / bidet
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
