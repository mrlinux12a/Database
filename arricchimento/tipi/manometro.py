# -*- coding: utf-8 -*-
"""Famiglia madre «Manometro» divisa in TIPI (2026-11-30; proposta e scelte in proposte_tipi/manometro.md).

Prima c'era un solo tipo con 246 articoli di 5 cataloghi (Watts 205, Caleffi 23, Tecnogas 14, DAB Pumps 3, Tecnosystemi 1):
manometri Watts (M1 / M3A in ABS, M1 in acciaio, /R per centrale termica, MG in inox a glicerina, MX1 in inox, MP1 per gas,
MC1 campione), Caleffi 557 ISPESL, idrometri 689 INAIL, 8461 per gas, 5560 prova vasi e ricambi di gruppi solari / pompe di
calore, manometri di ricambio per gruppi manometrici frigoriferi Tecnogas, manometri digitali wireless, gli accessori (staffa
Watts, gomma di protezione Tecnogas). Entrano come tipi due famiglie che sono strumenti della stessa classe: «Termomanometro»
(Caleffi 503, Watts TIM; anche i Watts TIRM scritti «Manometro» con la scala in bar e in °C, Serie «Termomanometri») e
«Vacuometro» (Tecnogas, Tecnosystemi: ETIM mette il vacuometro tra i sinonimi della stessa classe). I nomi restano.

Criterio (ricerca del 2026-11-30): ETIM ha una classe sola, EC011170 «Bourdon tube pressure gauge» (sinonimi: manometro,
vacuometro), con classe di precisione, unita' di pressione, «liquid-damped» (a bagno di liquido), scala come caratteristiche.
Watts divide i manometri per USO: «per centrale termica» (i modelli /R: M1-ABS 50/63/80/R, M1-ABS 63/R+FE, M1 80/R,
M3A-ABS 50/R), «a secco per applicazioni industriali» (M1-ABS 63, M3A-ABS 63/80, MX1), «a bagno di glicerina per applicazioni
industriali» (MG1/MG3A/MG3B-INOX), «per gas» (MP1), accessori; MC1 e' lo strumento campione per le tarature. Tecnogas e
Tecnosystemi tengono manometri e vacuometri con le attrezzature per il vuoto e la carica dei climatizzatori.
-> per IMPIANTO / USO: centrale termica, uso generale e industriale, a glicerina (industriale), gas (mbar), impianti
frigoriferi, campione / di controllo; scala, diametro, attacco radiale / posteriore, classe, INAIL, materiale restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base (il modello Watts, con la categoria del sito).
"""
import re

from .raccordi import prepara, traduci

MADRE = "Manometro"
DATA = "2026-11-30"
PROPOSTA = "proposte_tipi/manometro.md"

RISC, GEN, GLIC, GAS, PREC, FRIGO, TM, VAC, ACC, NO = "RISC", "GEN", "GLIC", "GAS", "PREC", "FRIGO", "TM", "VAC", "ACC", "NO"
NOMI = {RISC: "Manometro per riscaldamento e centrale termica",
        GEN: "Manometro per uso generale e industriale",
        GLIC: "Manometro a bagno di glicerina (applicazioni industriali)",
        GAS: "Manometro per gas (basse pressioni)",
        PREC: "Manometro campione / di controllo",
        FRIGO: "Manometro per impianti frigoriferi e condizionamento",
        TM: "Termomanometro",
        VAC: "Vacuometro",
        ACC: "Accessorio per manometri",
        NO: "Manometro (uso da precisare)"}
TIPI = list(NOMI.values())
TERMOMETRO = "Termometro"                 # famiglia che c'e' gia' (non e' un tipo della madre)

BAR = re.compile(r"\d\s*(?:bar|m c\.a\.)\b")
GRADI = re.compile(r"°\s*c\b|\d\s*°")


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    serie = (art.get("serie") or "").lower()          # la Linea Watts «Manometri e Termometri» c'e' per tutti
    if re.search(r"^vacuometro\b", n1):
        r = VAC, False, ()
    elif re.search(r"^(?:gomma di protezione|staffa per montaggio)\b", n1):
        r = ACC, False, ()
    elif re.search(r"^termomanometro\b", n1) or "termomanometri" in serie or (BAR.search(n1) and GRADI.search(n1)):
        r = TM, False, (TERMOMETRO,)
    elif "termometri" in serie or (GRADI.search(n1) and not BAR.search(n1)):
        # Watts TB-ABS 51 scritti «Manometro» con la scala in °C e la Serie «Termometri»: termometri? (giallo)
        r = TERMOMETRO, True, ()
    elif cat in ("Tecnogas", "Tecnosystemi") or "vuoto/carico" in ls or \
            re.search(r"gruppo manometrico|recuperator|\br(?:22|32|134a|290|407c|410a|600|1234yf)\b", n1):
        r = FRIGO, False, ()
    elif re.search(r"\bmbar\b", n1) or re.search(r"^modello mp1\b", tb) or re.search(r"sicurezza gas", ls):
        r = GAS, False, ()
    elif re.search(r"classe di precisione|prova vasi", n1) or re.search(r"^modello mc1\b", tb):
        r = PREC, False, ()
    elif re.search(r"^modello mg\d", tb):
        r = GLIC, False, ()
    elif re.search(r"^modello mxg\d", tb):
        # Watts MXG1: la pagina «MX-MXG» (manometri tutto inox a secco o a bagno di glicerina) e' tra quelli a secco, la
        # scheda MXG1 dice a bagno di glicerina: glicerina, anche uso generale (giallo)
        r = GLIC, True, (GEN,)
    elif re.search(r"\b(?:inail|ispesl)\b|^idrometro\b", n1) or re.search(r"/r\b", tb) or \
            re.search(r"central[ei] termic|impianti solari|impianti pdc|dispositivi sicurez", ls):
        r = RISC, False, ()
    elif re.search(r"^modello md1\b", tb):
        r = GEN, True, ()                 # Watts MD1 «1+5 bar»: modello non trovato sul sito
    elif re.search(r"^modello (?:m1|m3a|m3f|mx1)\b", tb) or cat == "DAB Pumps" or "riduttori di pressione" in ls:
        r = GEN, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
