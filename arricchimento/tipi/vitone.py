# -*- coding: utf-8 -*-
"""Famiglia madre «Vitone» divisa in TIPI (2026-12-07; scelte in proposte_tipi/vitone.md).

Prima c'era un solo tipo con 181 articoli di 6 cataloghi (Tirinnanzi 136, Caleffi 21, Aquatechnik 12, Giacomini 8, Effebi
2, Ercos 2): vitoni di ricambio per rubinetti e miscelatori di molte marche (ceramici 90° / 180° destri e sinistri, a
guarnizione con broccia e filetto, «tipo Ponsi / Mamoli / Bandini»), vitoni per rubinetti da incasso e di arresto
(Tirinnanzi «incasso 18x19», Aquatechnik Safety-Plus e Fusio-Technik, Effebi Incas, Giacomini H173), vitoni dei passi
rapidi (flussometri WC), vitoni delle valvole per radiatori e d'impianto (Caleffi 338 / 421 / 455 / 230 / 3872, valvole di
zona 676-678, bilanciamento 7008; Giacomini P12A) e dei collettori (Caleffi 662 / 663 / 668 / 671, flussometri, Plurimod;
Giacomini P12ADB / P12HDB).

Criterio (2026-12-07): ETIM tiene il vitone tra le parti di ricambio della rubinetteria / delle valvole, senza classi per
uso; i cataloghi lo mettono con il prodotto a cui va: Tirinnanzi «Articoli tecnici e ricambi per rubinetti» (vitoni
ceramici e tradizionali, passi rapidi, incasso), Caleffi «Valvole e accessori corpi scaldanti» / «Collettori di
distribuzione» / «Valvole di zona», Giacomini «Componenti per radiatori / Accessori e ricambi».
-> per il PRODOTTO a cui va; nei rubinetti sanitari il vitone CERAMICO (scritto) ha un tipo suo (e' quello che si cerca);
broccia, filetto, asta, destro / sinistro, marca del rubinetto restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita'.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Vitone"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/vitone.md"

CERAM, RUB, INCASSO, PASSO, VALV, COLL, NO = "CERAM", "RUB", "INCASSO", "PASSO", "VALV", "COLL", "NO"
NOMI = {CERAM: "Vitone ceramico per rubinetteria",
        RUB: "Vitone per rubinetteria (a guarnizione / non scritto)",
        INCASSO: "Vitone per rubinetto da incasso / di arresto",
        PASSO: "Vitone per passo rapido (flussometro WC)",
        VALV: "Vitone per valvole di radiatori e d'impianto",
        COLL: "Vitone per collettori",
        NO: "Vitone (da precisare)"}
TIPI = list(NOMI.values())


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    t = n1 + " | " + comp
    if re.search(r"collettor|flussometro|plurimod|high flow|low flow", t) or "collettori" in ls:
        r = COLL, False, ()
    elif re.search(r"radiator|termostat|preregolazion|dinamich|monotubo|bilanciament|serie 3872|chiave vitone|"
                   r"per 67[678]", t) or re.search(r"corpi scaldanti|val\.zona|x rad/", ls):
        r = VALV, False, ()
    elif re.search(r"passo rapido|flussostat", n1):
        r = PASSO, False, ()
    elif re.search(r"incasso|incas\b|safety-plus|fusio-technik|\bh173\b", n1):
        r = INCASSO, False, ()
    elif re.search(r"ceramic", n1):
        r = CERAM, False, ()
    elif re.search(r"scaldabagno|rubinetto artistico", n1):
        r = RUB, True, ()                                         # Tirinnanzi: Serie scaldabagno / gas
    elif re.search(r"^(?:cassetta vitoni|kit vitone universale)", n1):
        r = RUB, True, (CERAM,)                                   # assortimenti: quali vitoni non e' scritto
    elif re.search(r"^(?:vitone|valvolina|coppia di vitoni)", n1) or "ricambi per rubinetti" in ls or cat == "Ercos - Ponsi":
        r = RUB, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
