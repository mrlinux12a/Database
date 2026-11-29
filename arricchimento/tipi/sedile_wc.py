# -*- coding: utf-8 -*-
"""Famiglia madre «Sedile WC» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/sedile_wc.md).

Prima c'era un solo tipo con 336 articoli di 4 cataloghi (Ercos - Ponsi 285, Geberit 46, Tirinnanzi 3, Tece 2): sedili Ponsi
Platinum / Gold / Gold Plus / Silver / Smart / Top «per» un modello di vaso (Ideal Standard Tesi, Dolomite Clodia, Pozzi
Ginori Easy…) o con il codice di compatibilita' (IS01, CE09, PG41, TER1…), sedili universali, sedili per comunita' (aperti,
anticontatto, per diversamente abili, con coperchio grande), sedili Geberit per le serie di vasi (Selnova, Acanto, Geberit
ONE, Colibri', Fantasia, Easy.02, Bambini…) e per i WC bidet AquaClean (Sela, Tuma, Alba, 4000, 8000), sedili TECEone /
TECEneo, tre sedili generici Tirinnanzi.

Criterio (ricerca del 2026-11-27): ETIM ha una classe sola, EC011196 «Toilet seat» (gruppo «Sanitary components and
accessories»; sinonimi Baby toilet seat, Closet seat, WC-seat), con le caratteristiche «With cover lid», «Suitable for shower
toilet», «Interrupted seat ring (non contact)» (sedile aperto), «Elevated» / «Raised seat» (rialzato), «Delaying hinge»
(soft close), «Removable for cleaning purposes» (sgancio rapido), materiale, colore, forma, misure. Ponsi (ercos.it, Linea
«040 Sedili» del CSV) divide «Compatibilita' per Casa Ceramica», «Sedili dedicati», «Sedili universali», «Sedili comunita' e
rialzati»; Geberit mette i sedili con la serie del vaso e quelli AquaClean tra gli «Elementi aggiuntivi» del WC bidet.
-> per USO e per come si monta: dedicato a un modello di vaso, universale, per comunita' / disabili, per bambini, per WC bidet;
soft close, sgancio rapido, coperchio, forma, materiale, colore restano filtri (ETIM: caratteristiche).

Si guarda SOLO cio' che e' scritto: nomeV1, Serie del CSV (Ponsi), tipo_base (gamma), compatibilita' (Ponsi «per …», sito
Geberit «Vasi sospesi (Geberit Selnova …)»).
  * Per WC bidet: «AquaClean» nel nome / tipo_base / compatibilita' (catalog.geberit.it: sedili degli «Elementi completi
    Geberit AquaClean»), «Easybidet» (Tirinnanzi); il «Sedile con doccetta» Ponsi (Serie comunita') resta per comunita',
    anche WC bidet in giallo.
  * Per bambini: «Bambini» (tipo_base / compatibilita' Geberit «Vasi … per bambini»); anche dedicato (sono per i vasi
    Geberit Bambini).
  * Per comunita' / disabili: Serie Ponsi «Comunita' e rialzati», «aperto», «anticontatto», «diversamente abili»,
    «disabili», «rialzat»; anche dedicato quando scrive «per <modello>», anche universale quando scrive «universale».
  * Universale: «universale» nel nome o Serie Ponsi «Sedili universali» (anche quelli con «per Keramag Flow 300/Pg/Fast»:
    in giallo, anche dedicato).
  * Dedicato: Serie Ponsi «Compatibilita' per Casa Ceramica» e «Sedili dedicati», «per <modello>» con la compatibilita',
    «tipo <modello>»; Geberit con la serie del vaso (tipo_base o compatibilita' «Vasi …», o il nome della serie in testa:
    Q3, 500, Join «per 04360…»: il «500 sedile termoindurente» senza compatibilita' in giallo); TECEneo / TECEone (anche WC
    bidet in giallo: il TECEone e' un WC bidet); la «Cover per sedile vaso, Geberit One» in giallo.
  * Da precisare: sedili generici senza vaso, uso o «universale» scritto (Tirinnanzi «Sedile copriwater bianco con cerniere»,
    «Sedile water 441 x 369 mm»).
"""
import re

from .raccordi import prepara, traduci

MADRE = "Sedile WC"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/sedile_wc.md"

DED, UNI, COM, BAMB, BID, NO = "DED", "UNI", "COM", "BAMB", "BID", "NO"
NOMI = {DED: "Sedile WC dedicato (per un modello di vaso)",
        UNI: "Sedile WC universale",
        COM: "Sedile WC per comunità / disabili",
        BAMB: "Sedile WC per bambini",
        BID: "Sedile per WC bidet",
        NO: "Sedile WC (da precisare)"}
TIPI = list(NOMI.values())

GAMME_GEBERIT = r"selnova|acanto|geberit one|colibr|fantasia|easy|ydra|icon|renova|sela|tuma|alba|q3|\b500\b|join"


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    tutto = n1 + " | " + tb + " | " + comp
    dedicato = bool(re.search(r"\bper (?!vaso a terra|vaso sospeso|diversamente|disabili)\S", n1) and comp) or \
        bool(re.search(r"^sedile (?:sospeso )?tipo\b", n1))
    universale = "universal" in n1 or "sedili universali" in ls
    if re.search(r"aquaclean|easybidet", tutto):
        r = BID, False, ()
    elif cat == "Geberit" and re.search(r"^cover per sedile", n1):    # la copertura del sedile Geberit ONE (parte del sedile)
        r = DED, True, ()
    elif "bambini" in tutto:
        r = BAMB, False, (DED,)
    elif "comunit" in ls or re.search(r"\baperto\b|anticontatto|diversamente abili|disabili|rialzat|con doccetta", n1):
        anche = ((DED,) if dedicato else ()) + ((UNI,) if universale else ()) + ((BID,) if "doccetta" in n1 else ())
        r = COM, False, anche
    elif "sedili universali" in ls or universale:
        r = (UNI, True, (DED,)) if (dedicato and "universal" not in comp) else (UNI, False, ())
    elif re.search(r"compatibilit. per casa ceramica|sedili dedicati", ls) or dedicato:
        r = DED, False, ()
    elif re.search(r"teceneo|teceone", tb):
        r = DED, False, (BID,)
    elif cat == "Geberit" and (re.search(r"\bvasi\b", comp) or re.search(GAMME_GEBERIT, n1 + " | " + tb)):
        r = (DED, True, ()) if re.search(r"^500 sedile", n1) and not comp else (DED, False, ())
    else:
        r = NO, False, ()
    return traduci(r, NOMI)
