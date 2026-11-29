# -*- coding: utf-8 -*-
"""Famiglia madre «Curva / Gomito» divisa in TIPI (2026-11-26, primo esempio del metodo «famiglia -> tipi»).

Prima c'era un solo tipo «Curva / Gomito» con 2.809 articoli di 20 cataloghi (raccordi a pressare, ghisa filettata, scarichi,
canali dell'aria, canne fumarie, rame per condizionatori...). La proposta e le fonti sono in proposte_tipi/curva_gomito.md;
le regole comuni a tutti i raccordi (impianto, giunzione, indecisi) in raccordi.py.

Solo delle curve:
  * nomi dei tipi scritti come si dice («Curva di scarico», «Gomito per canna fumaria», «Curva flangiata»);
  * «Curva tecnica per WC» (curva per allacciare il vaso), prima dello scarico;
  * «Gomito a muro / con placca di fissaggio»: tipo per FUNZIONE, sicuro li' e ANCHE nel tipo della sua giunzione scritta;
  * casi singoli: «Raccordo curvo DN160 isolante» Giacomini KEPP-A (canale VMC? in giallo anche «da precisare»), curve WC /
    di scarico regolabili Tirinnanzi (Linea «Guarnizioni per termoidraulica»: in tutti e due), «Curva a "s" in PVC» Geberit
    (da precisare + scarico), curva in rame Bampi «per Andromeda/Crux» (ricambio della cassetta WC: da precisare).
Falsi amici lasciati fuori (famiglie loro): Curva per canalina, Curva di rivestimento, Presa acqua / curvetta di raccordo,
Curvetta sottolavabo, Tubo di cacciata, Portagomma 90°, Attacco caldaia, Attacco rapido. La «Curva giratubo» Giacomini va
in «Supporto curva 90°» (regola in famiglie_comuni.py: e' una guida per curvare il tubo).
"""
import re

from .raccordi import (Madre, PRESS, FIL, COMP, SALD, PE, PPR, INN, FLAN, NO, SCAR, COND, FRIGO, ARIA, FUMI)

T_WC = "Curva tecnica per WC"
NOMI = {PRESS: "Curva / gomito a pressare", FIL: "Curva / gomito filettato",
        COMP: "Curva / gomito a compressione / meccanico", SALD: "Curva / gomito a saldare o brasare (acciaio, rame)",
        PE: "Curva / gomito in PE a elettrofusione / testa a testa", PPR: "Curva / gomito in PP-R a saldare (polifusione)",
        INN: "Curva / gomito a innesto rapido", FLAN: "Curva flangiata", NO: "Curva / gomito (giunzione da precisare)",
        SCAR: "Curva di scarico", COND: "Curva per scarico condensa", FRIGO: "Curva / gomito per impianti frigoriferi",
        ARIA: "Curva per canali dell'aria / VMC", FUMI: "Gomito per canna fumaria"}
MURO = (r"con flangia|flangiato|placca|alette di fissaggio|applique|terminal[ei] a parete|terminale curvo a parete|"
        r"con staffa|staffa con terminali|allacciamento 90° premontato|\bincasso\b|unità di fissaggio")


def _prima(a):
    n1, ls = a["n1"], a["ls"]
    if re.search(r"\bkepp-a\b|^raccordo curvo dn\d+ isolante", n1):    # DN160 isolante come i canali VMC: non e' scritto
        return ARIA, True, (NO,)
    if "guarnizioni per termoidraulica" in ls:           # curve WC / di scarico Tirinnanzi: le «regolabili» sono indecise
        if re.search(r"\bwc\b|traslazion", n1):
            return (T_WC, True, (SCAR,)) if "regolabil" in n1 else (T_WC, False, ())
        return SCAR, True, (T_WC,)
    if re.search(r"\bwc\b|vaso sospeso|a cigno|traslazion|aquaclean|curva tecnica", n1) and \
            not re.search(r"per sifone|flowfit", n1):
        return T_WC, False, ()
    if re.search(r"^curva a \"s\" in pvc", n1):
        return NO, True, (SCAR,)
    if re.search(r"per andromeda", n1):                  # ricambio rame per cassetta WC Bampi: giunzione non scritta
        return NO, True, ()
    return None


M = Madre("Curva / Gomito", tipi=NOMI, prima=_prima, altri=(T_WC,), data="2026-11-26",
          proposta="proposte_tipi/curva_gomito.md",
          funzioni=[("Gomito a muro / con placca di fissaggio", MURO,
                     r"unità di fissaggio|kit raccordo 90° gas incasso|cassetta incasso")])
MADRE, TIPI, dividi, DATA, PROPOSTA = M.MADRE, M.TIPI, M.dividi, M.DATA, M.PROPOSTA
