# -*- coding: utf-8 -*-
"""Famiglia madre «Defangatore» divisa in TIPI (2026-12-07; scelte in proposte_tipi/defangatore.md).

Prima c'era un solo tipo con 127 articoli di 5 cataloghi (Caleffi 61, Euroacque 40, Watts 15, Sentinel 7, Aquatechnik 2):
defangatori sottocaldaia / salvaspazio (Caleffi Dirtmag Slim e XS, Euroacque Hippo / GTS / Compact, Sentinel Vortex
sottocaldaia), defangatori filettati da 3/4" a 2" (Caleffi Dirtcal / Dirtmag 5453 / 5457 / 5462 / 5463, Euroacque HR / HX,
Watts WSS / WCS, Sentinel Vortex300-700), defangatori flangiati DN50-DN300 per centrale termica (Caleffi 5465 / 5466, Watts
WBS, Euroacque D/Big Mag e Thermomix Mag), defangatori-degasatori (Caleffi 5464) e accessori / ricambi. Vicino c'erano i
Caleffi 5461 «Degasatore-defangatore con magneti» (famiglia sua, 5) e i Caleffi 546 «Disaeratore-defangatore Discaldirt»
(12, in «Disaeratore»): stesso prodotto combinato, entrano nel tipo combinato (i Discaldirt ANCHE in «Disaeratore»).

Criterio (2026-12-07): ETIM EC010260 «Air-/dirt separator for central heating/cooling system» (tipo di separatore aria /
impurita' / combinato, capacita', attacco come caratteristiche); Caleffi divide in defangatori per impianti, sottocaldaia,
combinati defangatore-degasatore; Euroacque «mini defangatori» / «professionali»; Watts compatti / filettati / flangiati.
-> prima il combinato, gli accessori, poi la POSA / grandezza scritta: sottocaldaia (salvaspazio, slim, mini, compatto,
attacco a squadra), flangiato / DN (centrale termica), filettato. Magnete, materiale, filtro, coibentazione restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita'.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Defangatore"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/defangatore.md"

SOTTO, FIL, FLA, COMB, ACC, NO = "SOTTO", "FIL", "FLA", "COMB", "ACC", "NO"
NOMI = {SOTTO: "Defangatore sottocaldaia / salvaspazio",
        FIL: "Defangatore filettato per impianti",
        FLA: "Defangatore per centrale termica (DN50 e oltre)",
        COMB: "Defangatore-degasatore (combinato)",
        ACC: "Accessorio e ricambio per defangatore",
        NO: "Defangatore (da precisare)"}
TIPI = list(NOMI.values())


def dividi(art):
    a = prepara(art)
    n1 = a["n1"]
    if re.search(r"degasatore|disaeratore", n1):
        r = COMB, False, (("Disaeratore",) if n1.startswith("disaeratore") else ())
    elif re.search(r"^(?:accessorio|magnete di ricambio|tee dirtmag|kit filtro defangatore)", n1):
        r = ACC, False, ()
    elif re.search(r"sottocaldaia|salvaspazio|\bslim\b|ultracompatto|^mini defangatore|attacco a squadra", n1):
        r = SOTTO, False, ()
    elif n1.startswith("caleffi xs"):                                  # XS = grandezza; «sottocaldaia» non scritto
        r = SOTTO, True, (FIL,)
    elif re.search(r"\bdn\d", n1) or "centr.termica" in a["ls"]:      # Aquatechnik Fusio-Technik Ø90 / Ø125 mm in PP-R
        r = FLA, False, ()
    elif re.search(r"ø\d", n1):
        r = FIL, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
