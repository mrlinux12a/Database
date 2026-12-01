# -*- coding: utf-8 -*-
"""Famiglia madre «Collare di derivazione» divisa in TIPI (2026-11-30; proposta e scelte in proposte_tipi/collare_derivazione.md).

Prima c'era un solo tipo con 302 articoli di 4 cataloghi (Plasson 277, Effebi 15, Tirinnanzi 7, Raccorderie Metalliche 3):
collari e selle di presa a elettrofusione in PE (a tronchetto, presa in carico, HV, con valvola, di transizione, sella grande
diametro, per pallone otturatore, presa manometrica), prese a staffa in polipropilene (2B / 4B / 6B, con rinforzo inox,
Plassaddle, Plassaddle Tapper), collari di presa in ghisa per tubi PE-PVC, collari di derivazione per tubi in acciaio / ghisa,
ghigliottine e adattatori per la presa in carico, i collari Tof/C di Effebi (ghisa, per tubo PE), i collari Tirinnanzi e il
collare di presa Inoxpres 171/P di Raccorderie Metalliche.

Criterio (ricerca del 2026-11-30): ETIM ha una classe sola per la presa sul tubo, EC011014 «Broaching saddle» (cosi' i
distributori classificano le selle a elettrofusione GF e Pipelife), con giunzione, materiale, misure come caratteristiche.
Plasson (www.plasson.it) divide per SISTEMA: «compressione / prese a staffa» (PP, meccaniche), «elettrofusione / collari e
selle», «ghisa / collari ghisa» con due pagine diverse: «26148. Collare di presa tubi PE-PVC» e «26148M. Collare derivaz. tubi
acc-ghisa»; ghigliottina e adattatore sono «26148A. Adattatore con ghigliottina» (accessori della presa in carico).
-> prima che cosa e' (accessorio della presa in carico), poi la giunzione e il TUBO su cui si monta: elettrofusione (tubi PE),
meccanico su tubi PE / PVC, su tubi metallici (acciaio / ghisa / inox); materiale del collare (PP, ghisa, PE), rinforzo inox,
numero di bulloni (2B/4B/6B), misure, valvola restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_raccordo, tipo_base.
  * Accessorio per presa in carico: «Ghigliottina per presa in carico», «Adattatore ghigliottina in carico» (Plasson 26148A).
  * A elettrofusione: tipo_raccordo / nome «a elettrofusione» o Linea Plasson «Ef-Elettrofusione» (presa manometrica, «Collari
    presa 60-1»: quest'ultimo in giallo, il nome non dice altro); il «Collare per pallone otturatore» anche accessorio (giallo:
    serve a otturare il tubo, non a derivare).
  * Per tubi metallici: «per acciaio/ghisa» (Plasson 26148M), «per tubo acciaio / ferro / ghisa», gamma a pressare in metallo
    (Raccorderie Metalliche «Inoxpres 171/P»: il collare va sul tubo inox del sistema).
  * Meccanico su tubi PE / PVC: prese a staffa / staffe in polipropilene e Plassaddle (Linea Plasson «Pp-Compressione»),
    «per tubo polietilene / PE / PVC» (Effebi Tof/C), «Collare di presa in ghisa» di Plasson (la pagina 26148. dice «tubi
    PE-PVC»); le «Presa a staffa 16 bar Ø interno 50/63/75 mm» Tirinnanzi in giallo (il tubo non e' scritto).
  * Da precisare: i «Collare derivazione 72-80 mm presa laterale» Tirinnanzi (il tubo non e' scritto: misure che vanno sia a
    tubi PE sia in acciaio), anche meccanico PE / PVC e metallico in giallo.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Collare di derivazione"
DATA = "2026-11-30"
PROPOSTA = "proposte_tipi/collare_derivazione.md"

EF, MEC, MET, ACC, NO = "EF", "MEC", "MET", "ACC", "NO"
NOMI = {EF: "Collare di derivazione a elettrofusione (tubi PE)",
        MEC: "Collare di derivazione / presa a staffa meccanica (tubi PE / PVC)",
        MET: "Collare di derivazione per tubi metallici (acciaio / ghisa / inox)",
        ACC: "Accessorio per presa in carico (ghigliottina, adattatore)",
        NO: "Collare di derivazione (tubo da precisare)"}
TIPI = list(NOMI.values())


def dividi(art):
    a = prepara(art)
    n1, ls, tr, tb, cat = a["n1"], a["ls"], a["tr"], a["tb"], a["cat"]
    if re.search(r"^(?:adattatore )?ghigliottina\b", n1):
        r = ACC, False, ()
    elif "elettrofusione" in tr or "elettrofusione" in n1 or "elettrofusione" in ls:
        if "pallone otturatore" in n1:
            r = EF, False, (ACC,)
        else:
            r = EF, bool(re.search(r"^collari presa \d", n1)), ()
    elif re.search(r"\bper (?:tub[oi] )?(?:acciaio|ferro|ghisa|acc\.?/ghisa)|metallic", n1) or \
            re.search(r"^(?:inoxpres|steelpres|marinepres|aespres)\b", tb):
        r = MET, False, ()
    elif re.search(r"\bstaffa\b.*polipropilene|plassaddle|\bper tub[oi] (?:pe|polietilene|pvc)\b|\bper polietilene\b", n1) or \
            "pp-compressione" in ls or (cat == "Plasson" and re.search(r"^collare di presa in ghisa\b", n1)):
        r = MEC, False, ()
    elif re.search(r"^presa a staffa\b", n1):
        r = MEC, True, ()
    else:
        r = NO, bool(re.search(r"^collare (?:di )?derivazione\b", n1)), \
            ((MEC, MET) if re.search(r"^collare (?:di )?derivazione\b", n1) else ())
    return traduci(r, NOMI)
