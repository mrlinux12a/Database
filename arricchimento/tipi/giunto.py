# -*- coding: utf-8 -*-
"""Famiglia madre «Giunto» divisa in TIPI (2026-12-07; scelte in proposte_tipi/giunto.md).

Prima c'era un solo tipo con 180 articoli di 11 cataloghi (Plasson 78, Aquatechnik 48, Geberit 14, Tecnosystemi 14,
Raccorderie Metalliche 7, Tecnogas 5, Air Control 4, Teco 4, Giacomini 3, Tirinnanzi 2, Lira 1), molto mescolato: i giunti
universali Plasson (in ghisa, per tubi di materiali diversi: semplici, antisfilamento, flangiati, Neo) e tanti RACCORDI che il
catalogo chiama «giunto»: adattatori PP-R / filetto Aquatechnik Fusio-Technik, giunti tubo-tubo e scorrevoli FlowFit Geberit
(manicotti), doppie cartelle e raccordi a saldare per impianti frigoriferi Tecnosystemi, manicotti per lo scarico della
condensa, giunti per canali VMC (Air Control, Tecnogas Air-Flow), adattatori a pressare / a saldare Steelpres 375 RM, i
giunti per canotti Tirinnanzi, il «giunto doppio» FxF Lira. Accanto c'erano le famiglie «Giunto estensibile» (Neoperl TAM,
Parigas GD, Watts / Caleffi 841), «Giunto antivibrante» (ZKT / ZKB, serie 842, antivibranti a saldare) e «Giunto per
canalina» (Tecnosystemi, Tecnogas): diventano tipi della madre con il loro nome.

Criterio (2026-12-07): ETIM separa «Pipe coupling, universal» / giunti di riparazione (EC000484 e simili, con
antisfilamento e flangia come caratteristiche), compensatori ed antivibranti; i raccordi chiamati «giunto» sono manicotti e
adattatori (EC003024 «Fitting with 2 connections»). Plasson divide «Giunti universali», «Giunti universali antisfilamento»,
«Giunti universali flangiati».
-> la madre tiene solo i GIUNTI (universale, universale flangiato, estensibile, antivibrante, di dilatazione, per
canalina); i raccordi vanno nelle madri dei raccordi (Manicotto, Raccordo adattatore, Raccordo diritto, Curva / Gomito),
che scelgono la giunzione.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Giunto"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/giunto.md"

UNIV, UNIV_FL, ESTENS, ANTIV, DILAT, CANAL, NO = "UNIV", "UNIV_FL", "ESTENS", "ANTIV", "DILAT", "CANAL", "NO"
NOMI = {UNIV: "Giunto universale / antisfilamento (per tubi di vario materiale)",
        UNIV_FL: "Giunto universale flangiato",
        ESTENS: "Giunto estensibile",
        ANTIV: "Giunto antivibrante",
        DILAT: "Giunto di dilatazione / frazionamento",
        CANAL: "Giunto per canalina",
        NO: "Giunto (da precisare)"}
TIPI = list(NOMI.values())
# madri e famiglie che ci sono gia' (falsi amici: raccordi chiamati «giunto»)
MANIC, ADATT, DIRITTO, CURVA = "Manicotto", "Raccordo adattatore", "Raccordo diritto", "Curva / Gomito"
CANOTTI, MANIC_SCAR, CONNETTORE = "Giunzione / raccordo per canotti", "Manicotto per scarico", "Connettore per profilati"


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    if cat == "Plasson":
        if "flangiat" in n1:
            r = UNIV_FL, False, ()
        elif re.search(r"^dentini", n1):
            r = UNIV, True, (UNIV_FL,)                            # accessorio dei giunti antisfilamento
        else:
            r = UNIV, False, ()
    elif re.search(r"antivibrant|modello zk[tb]\b|serie 842", n1):
        r = ANTIV, False, ()
    elif re.search(r"estensibil|\btam\b|parigas|serie 841|telescopic", n1):
        r = ESTENS, False, ()
    elif re.search(r"canalina", n1) or (cat in ("Tecnosystemi", "Tecnogas") and
                                        re.search(r"^(?:giunto (?:flessibile|coperchio) \d+x\d+ mm|manicotto (?:di giunzione|"
                                                  r"flessibile|rotazione|di rotazione))", n1)):
        r = CANAL, False, ()
    elif re.search(r"dilatazion|frazionament", n1):
        r = DILAT, False, ()
    elif re.search(r"per canotti", n1):
        r = CANOTTI, False, (MANIC_SCAR,)                         # Tirinnanzi «Giunto bianco con ghiere … per canotti Ø40»
    elif re.search(r"profilo (?:primario|secondario)", n1):
        r = CONNETTORE, True, ()                                  # Giacomini: giunti dei profili del soffitto in cartongesso
    elif re.search(r"^(?:fusio-technik|safety-plus) .*curvo", n1):
        r = CURVA, False, ()
    elif re.search(r"^(?:fusio-technik|safety-plus)\b|steelpres 375", n1):
        r = ADATT, False, ()                                      # PP-R / filetto, multistrato / filetto, pressare / saldare
    elif re.search(r"doppia cartella|a saldare maschio/femmina", n1):
        r = DIRITTO, False, ()                                    # Tecnosystemi Toolsplit: rame / SAE per impianti frigoriferi
    elif cat == "Tecnosystemi" and "scarico cond" in ls:
        r = "Manicotto per scarico condensa", False, ()
    elif cat == "Geberit" and "flowfit" in n1:
        r = "Manicotto a pressare", False, ()                     # FlowFit: giunto tubo-tubo / scorrevole / di riparazione
    elif re.search(r"\bvmc\b|tubo rigido|spiralato", n1) or re.search(r"aeraulic", ls):
        r = MANIC, False, ()                                      # canali VMC, tubo spiralato della condensa
    elif re.search(r"^giunto doppio", n1):
        r = MANIC, False, ()                                      # Lira «Giunto doppio Ø1.1/2"Fx1.1/2"F»
    else:
        r = NO, True, ()                                          # Teco K4CC «Giunto di collegamento lunghezza 80 mm»
    return traduci(r, NOMI)
