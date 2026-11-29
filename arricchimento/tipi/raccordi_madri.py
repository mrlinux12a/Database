# -*- coding: utf-8 -*-
"""Le altre famiglie di RACCORDI divise in tipi (2026-11-27): Tee, Manicotto, Riduzione, Raccordo diritto, Tappo,
Bocchettone, Nipplo, Raccordo adattatore (7.871 articoli). Stesse regole delle curve (raccordi.py: impianto, giunzione,
indecisi in tutti i tipi); qui solo i falsi amici e i tipi per FUNZIONE di ogni famiglia. Proposta e numeri in
proposte_tipi/raccordi.md.

Falsi amici mandati nella loro famiglia (non sono tipi della madre):
  * Manicotto «M8/M10…» (Raccorderie Metalliche articolo 220) = «Manicotto per barra filettata» (come Fischer);
  * Manicotto in gomma Tirinnanzi della Serie cassette WC / «Guarnizioni per termoidraulica» = «Manicotto per WC» (Bampi),
    in giallo, ANCHE «Manicotto per scarico»;
  * Tappo con catena per pilette (Tirinnanzi) = «Tappo per piletta» (Lira, Ghidini);
  * Tappo per profilo (Raccorderie Metalliche articolo 209) = «Tappo di copertura» (Fischer), in giallo.
Tipi per FUNZIONE (sicuri li', ANCHE nel tipo della giunzione scritta): Tappo di prova / collaudo, Tappo per collettore,
Tappo per radiatore, Tappo copriforo; Nipplo per radiatore.
"""
import re

from .raccordi import Madre, SCAR, FIL


def _manicotto(a):
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    if re.search(r"^manicotto m\d+\b|manicotto per barra", n1):
        return "Manicotto per barra filettata", False, ()
    if cat == "Giuseppe Tirinnanzi" and re.search(r"^manicotto gomma", n1):
        return "Manicotto per WC", True, (SCAR,)
    if cat == "Geberit" and re.search(r"ø(?:90|110)\b|polietilene|disassato", n1):   # ricambi/accessori per lo scarico del WC
        return SCAR, True, ()
    return None


def _riduzione(a):
    n1 = a["n1"]
    if a["cat"] == "Giuseppe Tirinnanzi":
        if re.search(r"^riduzione (?:in )?gomma|^riduzione conica pvc", n1):  # 90 x 110 mm, coni in PVC morbido: allaccio WC / scarico
            return SCAR, True, ()
        if re.search(r"materiale plastico|moplen", n1):     # riduzioni filettate in plastica 1.1/4"-2": di sifone?
            return FIL, True, (SCAR,)
    return None


def _tappo(a):
    n1, ls = a["n1"], a["ls"]
    if re.search(r"tappi con catena|per pilette", ls) or re.search(r"\bcatena\b|per piletta", n1):
        return "Tappo per piletta", False, ()
    if re.search(r"per profilo", n1):
        return "Tappo di copertura", True, ()
    if re.search(r"^tappo di testa", n1):                 # «Tappo di testa con Robocal e scarico»: del collettore, non scarico
        return "Tappo per collettore", False, ()
    return None


R = {"data": "2026-11-27", "proposta": "proposte_tipi/raccordi.md"}
MADRI = [
    Madre("Tee", **R),
    Madre("Manicotto", prima=_manicotto, **R),
    Madre("Riduzione", femminile=True, prima=_riduzione, **R),
    Madre("Raccordo diritto", **R),
    Madre("Tappo", prima=_tappo, **R, funzioni=[
        ("Tappo di prova / collaudo impianti", r"prova impiant|collaudo|supertappo|\btest\b", None),
        ("Tappo per collettore", r"collettor|attacco base \d+|tappo di testa|per r58\d", None),
        ("Tappo per radiatore", r"radiator", None),
        ("Tappo copriforo", r"copriforo", None)]),
    Madre("Bocchettone", **R),
    Madre("Nipplo", **R, funzioni=[("Nipplo per radiatore", r"radiator", None)]),
    Madre("Raccordo adattatore", **R),
]
