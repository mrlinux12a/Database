# -*- coding: utf-8 -*-
"""Famiglia madre «Rosone» divisa in TIPI (2026-11-30; proposta e scelte in proposte_tipi/rosone.md).

Prima c'era un solo tipo con 268 articoli di 16 cataloghi (Tirinnanzi 124, Piana 62, GBD 17, Tecnosystemi 17, Geberit 15,
Air Control 8, Ghidini 5, Giacomini 5, Lira 4, Teco 3, Bampi 2, Tecnogas 2, Aquatechnik, Effebi, Neoperl, Raccorderie
Metalliche): rosoni e piastre a muro per tubi, rubinetti e termosifoni (apribili, a scatola, a campana, foro esagonale /
filettato / ovale), rosoni per canotti, sifoni e scarichi WC, rosoni di copertura delle canne fumarie, rosoni dei canali
dell'aria, rosoni da muro e antistrappo delle canaline del condizionamento, rosoni di ricambio di un prodotto preciso
(cassette Geberit AP, colonne vasca, rubinetto da incasso 164 Teco, rubinetto H173 Giacomini, Sky Effebi, Safety-Plus).

Criterio (ricerca del 2026-11-30): ETIM ha la classe EC011560 «Pipe rosette» (rosone per tubi: diametro esterno del tubo,
numero di tubi, interasse, altezza, colore come caratteristiche) e tiene a parte la piastra a muro EC003099 «Wall plate»;
Tirinnanzi mette i suoi nella Serie «Rosoni per rubinetti / termosifoni / canotti», Piana in «Rosoni e piastre», gli altri
cataloghi con il loro impianto (canne fumarie, canali dell'aria, canaline).
-> prima l'IMPIANTO (canna fumaria, canali dell'aria, canaline del condizionamento, scarichi, adduzione), poi i rosoni che
sono un pezzo di ricambio di un prodotto preciso; forma (apribile, a scatola, a campana, quadro), altezza, foro, materiale,
colore restano filtri (ETIM: caratteristiche).

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie, tipo_base, compatibilita' (Geberit: «Sifoni …», «Cassette …»).
  * Canna fumaria: GBD (rosoni di copertura delle serie). Canali dell'aria: Air Control (tipo_base «Canale …»).
  * Canaline e tubi del condizionamento: «canalina», Excellens / Optima, antistrappo, rosone di finitura / estetico «protezione
    tubi» (Tecnogas, Tecnosystemi).
  * Di ricambio: «per cassetta», «premistoppa», «colonna (scarico) vasca», «sifone vasca», «p. ta maniglia», «Cimm» (marca di
    cassette, vedi CASS_TIR), «per rubinetto H173 / artist», «rosone giunti», «kit rosone», «rosone e leva / maniglia / tappo /
    cappuccio», «ricambio per canotto», e i rosoni Geberit con la compatibilita' di un sifone; anche per scarichi quando sono
    di sifoni / vasche / canotti, anche per adduzione il rosone ½" del rubinetto «artist».
  * Per scarichi e canotti: «canotto», «scarico», «sifone», «WC», «manicotto», «DN…», e i cataloghi di scarichi (Ghidini,
    Lira, Bampi).
  * Per tubi di adduzione, rubinetti e radiatori: misura in POLLICI (Ø3/8", Ø½", Ø1"…: il tubo filettato), «per rubinetti»,
    «sottolavabo», «valvola», «foro universale» (Giacomini R175); in giallo i rosoni con un foro in mm fino a 22 (Ø10…Ø16:
    tubi in rame dei termosifoni e dei rubinetti, nessun canotto di scarico e' cosi' piccolo).
  * Da precisare: foro in mm da 23 in su senza uso scritto (Ø26, Ø32, Ø40, «75 x 26 mm»: canotti di scarico ma anche tubi da
    ¾"-1¼" in acciaio), piastre rettangolari, rosoni universali / doppi / a 2 pezzi senza misura: anche per scarichi e per
    adduzione, in giallo; i «Rosone EPDM bianco Ø60 / Ø80 / Ø100» di Tirinnanzi (Serie guarnizioni) anche per scarichi e
    per canna fumaria, in giallo.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Rosone"
DATA = "2026-11-30"
PROPOSTA = "proposte_tipi/rosone.md"

ADD, SCAR, FUMI, ARIA, CLIMA, RIC, NO = "ADD", "SCAR", "FUMI", "ARIA", "CLIMA", "RIC", "NO"
NOMI = {ADD: "Rosone per tubi di adduzione, rubinetti e radiatori",
        SCAR: "Rosone per scarichi e canotti (sifoni, WC, vasca)",
        FUMI: "Rosone per canna fumaria",
        ARIA: "Rosone per canali dell'aria / VMC",
        CLIMA: "Rosone per canaline e tubi del condizionamento",
        RIC: "Rosone di ricambio (rubinetti, cassette WC, colonne vasca)",
        NO: "Rosone (tubo da precisare)"}
TIPI = list(NOMI.values())

RICAMBIO = (r"per cassetta|premistoppa|colonna (?:scarico )?vasca|sifone vasca|p\. ta maniglia|\bcimm\b|"
            r"per rubinetto (?:arresto )?h\d|per rubinetto artist|rosone giunti|^kit rosone|^rosone e (?:leva|maniglia|tappo|cappuccio)|"
            r"^rosone/prolunga|ricambio per canotto")
SCARICO = r"canott|scaric|sifon|\bwc\b|manicotto|\bdn\s?\d|eccentrico in ottone|tubo eccentrico"
POLLICI = r"ø\d+(?:[.,]\d+/\d+|/\d+)?\"|\b\d(?:/\d)?\""
ADDUZIONE = r"per rubinett|sottolavabo|radiator|termosif|valvola|foro universale"


def foro_mm(n1):
    """Diametro del foro in mm scritto nel nome (non in pollici), o None."""
    m = re.search(r"\b\d+ x (\d+) mm\b", n1)                  # «75 x 26 mm» = esterno x foro
    if m:
        return int(m.group(1))
    m = re.search(r"ø(\d+)÷(\d+)(?!\d)", n1)                   # «Ø12÷18» (Giacomini T175D): il foro piu' grande
    if m:
        return int(m.group(2))
    m = re.search(r"ø(\d+)(?![\d\"/.,÷])", n1) or re.search(r"\bapribile (\d+) mm\b", n1)
    return int(m.group(1)) if m else None


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if cat == "GBD SPA" or re.search(r"canna fumaria", n1):
        r = FUMI, False, ()
    elif cat == "Air Control SRL" or re.search(r"aeraulic|ventilazion", ls) or re.search(r"^canale\b", tb):
        r = ARIA, False, ()
    elif cat in ("Tecnogas", "Tecnosystemi") or re.search(r"canalina|excellens|optima|antistrappo|protezione tubi", n1):
        r = CLIMA, False, ()
    elif re.search(RICAMBIO, n1) or (cat == "Geberit" and re.search(r"sifon|vasca|cassett", comp)):
        anche = ()
        if re.search(r"vasca|sifon|canott", n1 + " " + comp):
            anche = (SCAR,)
        elif "artist" in n1:
            anche = (ADD,)
        r = RIC, False, anche
    elif re.search(SCARICO, n1) or cat in ("Ghidini Faustino Bosco", "Lira SPA", "Bampi"):
        r = SCAR, False, ()
    elif re.search(POLLICI, n1) or re.search(ADDUZIONE, n1):
        r = ADD, False, ()
    else:
        mm = foro_mm(n1)
        if mm is not None and mm <= 22:
            r = ADD, True, ()
        elif re.search(r"^rosone epdm\b", n1):                 # Tirinnanzi, Serie guarnizioni: Ø60/80/100, uso non scritto
            r = NO, True, (SCAR, FUMI)
        else:
            r = NO, True, (SCAR, ADD)
    return traduci(r, NOMI)
