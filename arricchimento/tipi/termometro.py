# -*- coding: utf-8 -*-
"""Famiglia madre «Termometro» divisa in TIPI (2026-12-06; proposta e scelte in proposte_tipi/termometro.md).

Prima c'era un solo tipo con 159 articoli di 5 cataloghi (Watts 121, Caleffi 23, Tecnosystemi 8, Tecnogas 7, Tece 2):
termometri Watts bimetallici a quadrante (TB 40/63/80/100, TB…/VE, TB ABS…/ORT, TBX, TBR radiali, TBC), a contatto (TCF,
TCM), per fumi (TB 63/FUMI), industriali a immersione (TID, TIS) e in vetro (TV), le molle clips dei termometri a contatto;
Caleffi 687 / 688 / 692 / 693 e i termometri di ricambio di gruppi di rilancio, solari, miscelatori, collettori; i set
TECEfloor per collettori; gli strumenti digitali portatili (infrarossi, a sonda) di Tecnogas e Tecnosystemi. Entra come tipo
la famiglia «Termoigrometro» (5 strumenti digitali di Tecnogas e Tecnosystemi): il nome resta. I termomanometri restano nel
tipo «Termomanometro» della madre «Manometro» e stanno ANCHE nei termometri per impianti (come prima stavano ANCHE in
«Termometro»).

Criterio (ricerca del 2026-12-06): ETIM non ha una classe trovata per i termometri a quadrante (il viewer da' EC011173
«Contact thermostat», che e' un termostato); la norma dei termometri a quadrante e' EN 13190 (classe di precisione come
caratteristica). Watts divide i termometri per COSTRUZIONE / USO (watts.eu/it «pressure-gauges-and-thermometers /
thermometers»): bimetallici per impianti di riscaldamento (TB-63: «ad attacco posteriore … per impianti di riscaldamento
completo di pozzetto»), a contatto per tubazioni (TCF-63: «a contatto sulla superficie posteriore»), per fumi (TB-63 FUMI:
«per impianti termici, canne fumarie, forni … 0-500 °C»), industriali a immersione (TID, TIS: «ad immersione di tipo
industriale … per impianti termici non aggressivi») e in vetro (TV: «per impianti termici, gas e liquidi non viscosi»).
Tecnogas e Tecnosystemi tengono termometri e termoigrometri digitali tra gli strumenti di misura del condizionamento.
-> per COSTRUZIONE / USO: per impianti termici (a quadrante, con attacco o pozzetto), a contatto, per fumi, industriale a
immersione / in vetro, digitale / portatile, Termoigrometro, accessori; scala, diametro della cassa, attacco radiale /
posteriore, lunghezza del gambo, classe restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base (il modello Watts con la categoria del sito).
"""
import re

from .raccordi import prepara, traduci

MADRE = "Termometro"
DATA = "2026-12-06"
PROPOSTA = "proposte_tipi/termometro.md"

IMP, CONT, FUMI, IND, DIG, TIG, ACC, NO = "IMP", "CONT", "FUMI", "IND", "DIG", "TIG", "ACC", "NO"
NOMI = {IMP: "Termometro per impianti termici (a quadrante)",
        CONT: "Termometro a contatto (per tubazioni)",
        FUMI: "Termometro per fumi (alte temperature)",
        IND: "Termometro industriale a immersione / in vetro",
        DIG: "Termometro digitale / portatile",
        TIG: "Termoigrometro",
        ACC: "Accessorio per termometri",
        NO: "Termometro (tipo da precisare)"}
TIPI = list(NOMI.values())
TERMOMANOMETRO = "Termomanometro"         # tipo della madre «Manometro»


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    serie = (art.get("serie") or "").lower()
    if re.search(r"^(?:datalogger )?termoigrometro\b", n1):
        r = TIG, False, ()
    elif re.search(r"^termomanometro\b", n1) or "termomanometri" in serie or re.search(r"^modello tirm\b", tb):
        # arrivano qui come «anche» dalla madre Manometro: anche termometri per impianti
        r = TERMOMANOMETRO, False, (IMP,)
    elif re.search(r"^(?:accessorio termometro|molla)\b", n1):
        r = ACC, False, ()
    elif re.search(r"\b(?:digitale|infrarossi|elettronico|doppia sonda|puntale|con sonda)\b", n1) or \
            cat in ("Tecnogas", "Tecnosystemi"):
        r = DIG, False, ()
    elif re.search(r"/fumi\b", tb):
        r = FUMI, False, ()
    elif re.search(r"\bcontatto\b", n1) or re.search(r"^modello tc[fm]\b", tb):
        r = CONT, False, ()
    elif re.search(r"^modello (?:tid|tis|tv)\b", tb):
        r = IND, False, ()
    elif re.search(r"\bin custodia\b", n1):
        # Caleffi 692 «in custodia con pozzetto»: come gli industriali Watts in custodia? Anche per impianti (giallo)
        r = IND, True, (IMP,)
    elif re.search(r"^manometro\b", n1):
        # Watts TB-ABS 51 scritti «Manometro» con la scala in °C (Serie «Termometri»): li manda qui la madre Manometro
        r = IMP, True, ()
    elif re.search(r"\ba bulbo\b", n1):
        r = IMP, True, ()                 # Caleffi 693 «a bulbo»: forse a capillare a distanza
    elif cat in ("Watts", "Caleffi", "Tece") or re.search(r"posteriore|radiale|pozzetto|capillare", n1):
        r = IMP, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
