# -*- coding: utf-8 -*-
"""Famiglia madre «Tubo isolante» divisa in TIPI (2026-11-30; proposta e scelte in proposte_tipi/tubo_isolante.md).

Prima c'era un solo tipo con 265 articoli di 5 cataloghi (K-Flex 248, Tecnosystemi 7, Bampi 4, Geberit 4, Air Control 2):
tubi isolanti elastomerici K-Flex ST (in barre, in rotolo ST Plus), ST/SK adesivizzati, Solar HT (alta temperatura, per il
solare termico), l'isolante per tubo rame di Tecnosystemi (Linea Smart Clima), le guaine fonoisolanti per tubi di scarico
(Bampi Fonodbam, Geberit «guaina isolante disaccoppiante») e due guaine isolanti Air Control (Distribuzione aeraulica).
Entrano come tipi due famiglie che sono isolamento di tubi: «Isolante spessore» (12 isolanti in lana di vetro per canali
Air Control: il nome della famiglia era un resto del nomeV2) e «Coppella isolante» (GBD: coppelle in feltro / lana minerale
e materasso per canne fumarie; il nome resta, come «O-ring» in «Guarnizione»).

Criterio (ricerca del 2026-11-30): ETIM ha una classe sola, EC010258 «Pipe insulation» (cosi' i distributori classificano i
tubi Armaflex AF / XG / Ultima), con «isolamento termico» / «isolamento acustico», «autoadesivo», tipo di prodotto (tubo,
coppella…), materiale, spessore, diametro come caratteristiche. K-Flex divide per gamma e uso (ST per riscaldamento /
raffrescamento, Solar HT per alte temperature e solare, ST/SK adesivi), Bampi e Geberit mettono le guaine con gli scarichi,
GBD le coppelle con le canne fumarie, Air Control l'isolante con i canali.
-> per IMPIANTO / USO: termico per riscaldamento e raffrescamento, alte temperature / solare, tubi rame del condizionamento,
acustico per tubi di scarico, canali dell'aria, canna fumaria (coppella); adesivo, spessore, diametro, in rotolo / barre,
materiale restano filtri (ETIM: caratteristiche).

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base.
  * Alte temperature / solare: «Solar HT» (tipo_base, Linea K-Flex «Solar HT»).
  * Termico: K-Flex ST, ST/SK, ST Plus (tipo_base «K-Flex ST…»), «tubo isolante in gomma».
  * Condizionamento: «isolante per tubo rame», Linea «Smart Clima».
  * Acustico per scarichi: «Fonodbam», «disaccoppiante», Linea / Serie di scarico.
  * Canali dell'aria: Linea «Distribuzione aeraulica» (Air Control), «per VMC».
  * Coppella (canna fumaria): «coppella», «materasso», GBD.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Tubo isolante"
DATA = "2026-11-30"
PROPOSTA = "proposte_tipi/tubo_isolante.md"

TERM, SOL, CLIMA, ACUS, ARIA, COPP, NO = "TERM", "SOL", "CLIMA", "ACUS", "ARIA", "COPP", "NO"
NOMI = {TERM: "Tubo isolante termico (riscaldamento / raffrescamento)",
        SOL: "Tubo isolante per alte temperature (solare termico)",
        CLIMA: "Isolante per tubi rame del condizionamento",
        ACUS: "Guaina isolante acustica per tubi di scarico",
        ARIA: "Isolante per canali dell'aria / VMC",
        COPP: "Coppella isolante",
        NO: "Tubo isolante (uso da precisare)"}
TIPI = list(NOMI.values())


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    if cat == "GBD SPA" or re.search(r"^(?:coppella|materasso)\b", n1):
        r = COPP, False, ()
    elif "solar ht" in tb or "solar ht" in ls:
        r = SOL, False, ()
    elif re.search(r"aeraulic|ventilazion", ls) or re.search(r"\bvmc\b", n1):
        r = ARIA, False, ()
    elif "smart clima" in ls or re.search(r"per tub[oi] (?:in )?rame", n1):
        r = CLIMA, False, ()
    elif re.search(r"fonodbam|disaccoppiante", n1 + " " + tb) or re.search(r"scaric", ls):
        r = ACUS, False, ()
    elif re.search(r"^k-flex st\b", tb) or "k-flex st" in ls:
        r = TERM, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
