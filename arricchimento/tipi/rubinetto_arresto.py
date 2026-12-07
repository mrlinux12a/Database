# -*- coding: utf-8 -*-
"""Famiglia madre «Rubinetto di arresto» divisa in TIPI (2026-12-07; scelte in proposte_tipi/rubinetto_arresto.md).

Prima c'era un solo tipo con 142 articoli di 9 cataloghi (Piana 84, Aquatechnik 31, Tirinnanzi 11, Geberit 7, Bampi 3,
Tece 2, Effebi, Giacomini, Neoperl 1): rubinetti sottolavabo e squadrette (Piana, Tirinnanzi, Effebi Star), combinati
sottolavabo + lavatrice (Piana), rubinetti e completi per cassetta WC (Piana, Bampi, ricambi Geberit), rubinetti di arresto
per tubazioni (Aquatechnik Safety-Plus e Fusio-Technik, Giacomini H173B, Neoperl gas). Vicino c'erano due famiglie dello
stesso prodotto, che diventano TIPI con il loro nome: «Rubinetto per lavatrice» (22) e «Valvola da incasso» (56: Teco 164 /
Ultra / K4 / K2, Effebi Incas, TECEflex / TECElogo, Tirinnanzi).

Criterio (2026-12-07): ETIM ha una classe sola per il rubinetto di arresto dell'acqua (EC010058 «Shut down valve (tap
water)», sinonimi stop valve / shut-off valve; l'angolo dello stelo e' una caratteristica); Piana e Tirinnanzi dividono per
USO: «Rubinetti sottolavabo», «Rubinetti sottolavabo e per lavatrice», «Rubinetti e completi per cassetta WC», «Squadrette e
rubinetti sottolavabo". -> per USO / posa scritta (sottolavabo, lavatrice, cassetta WC, incasso), poi le tubazioni. Sfera /
vitone, filtro, snodo, calotta, maniglia, maschio / femmina restano filtri. «Rubinetto di intercettazione» (Caleffi
automatici per vasi d'espansione, ricambi Geberit delle cassette da incasso) resta fuori: e' mescolata, si guarda a parte.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita'.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Rubinetto di arresto"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/rubinetto_arresto.md"

SOTTO, COMB, LAV, WC, INC, TUBI, NO = "SOTTO", "COMB", "LAV", "WC", "INC", "TUBI", "NO"
NOMI = {SOTTO: "Rubinetto di arresto sottolavabo / squadretta",
        COMB: "Rubinetto di arresto combinato sottolavabo e lavatrice",
        LAV: "Rubinetto per lavatrice",
        WC: "Rubinetto di arresto per cassetta WC / orinatoio",
        INC: "Valvola da incasso",
        TUBI: "Rubinetto di arresto per tubazioni",
        NO: "Rubinetto di arresto (da precisare)"}
TIPI = list(NOMI.values())


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if re.search(r"combinato per sottolavabo e lavatrice|sottolavabo .*attacco lavatrice", n1):
        r = COMB, False, (LAV,)
    elif re.search(r"lavatrice", n1):
        r = LAV, False, ()
    elif re.search(r"cassetta|cass est|orinatoio|\bwc\b", n1) or re.search(r"cassett|orinatoio", comp) or \
            "risciacquo wc" in ls:
        r = WC, False, ()
    elif re.search(r"incasso|\bincas\b|kit stelo/sfera", n1) or "incas" in ls or \
            re.search(r"sistema modulare|sottotraccia k2|rubinetti a sfera (?:164|ultra)", ls):
        r = INC, False, ()
    elif re.search(r"sottolavabo|squadrett|a squadra|snodo|calotta", n1) or "sottolavabo" in ls:
        r = SOTTO, False, ()
    elif re.search(r"valvol[ae] (?:angolari|ad angolo)", n1):           # TECEone: l'uso non e' scritto
        r = SOTTO, True, ()
    elif re.search(r"ø\d+(?:x\d+)? mm|ø\d+/\d\b|per gas|per contatori|monoblocco arresto|ø\d+ polipropilene", n1):
        r = TUBI, False, ()
    elif cat == "Geberit":                                               # ricambi «Rubinetto d'arresto», «per art. 110400/700»
        r = NO, True, (WC,)
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
