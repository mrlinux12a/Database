# -*- coding: utf-8 -*-
"""Famiglia madre «Prolunga» divisa in TIPI (2026-12-07; scelte in proposte_tipi/prolunga.md).

Prima c'era un solo tipo con 244 articoli di 10 cataloghi (Effebi 128, Piana 44, Tirinnanzi 41, Raccorderie Metalliche 16,
Tecnogas 7, Giacomini 4, Aquatechnik 1, Caleffi 1, Geberit 1, Tece 1): prolunghe filettate maschio/femmina in bronzo e
ottone Tof Link (B3242A, 528/529/530, anche «ridotte» e «pesanti»), raccorderia gialla e cromata Piana, prolunghe e
distanziatori Tirinnanzi, prolunghe inox RM articolo 529; prolunghe per retrogruppo (Piana, Tirinnanzi: con calotta, dado
girevole, presa laterale, forate / non forate); prolunghe con dado prigioniero Giacomini R176P e la prolunga Caleffi serie 936
per i raccordi dei radiatori; prolunghe SAE e tubi ODS Tecnogas; pochi pezzi d'altro (Geberit prolunga 1" dei sifoni a
incasso, la prolunga per idropulitrici Jet Pack, l'«espansione prolunga sotto traccia» TECElogo). Le prolunghe che sono un
altro prodotto stavano gia' nelle loro famiglie (Prolunga per scarico, per vitone, stelo / leva per valvola, per miscelatore
da incasso, per galleggiante, telescopica): restano li'.

Criterio (ricerca del 2026-12-07): ETIM tiene le prolunghe filettate tra i raccordi filettati con 2 attacchi (EC003024
«Fitting with 2 connections», forma «prolunga» come caratteristica); i cataloghi le hanno nei capitoli dei RACCORDI (Effebi
«Raccordi ottone e bronzo / Tof Link», Piana «Raccorderia gialla / cromata», RM «Raccordi a saldare e filettati in inox»)
oppure con l'apparecchio a cui vanno: Piana «Prolunghe retrogruppo ed eccentrici» (gruppi da incasso), Giacomini
«Componenti per radiatori» (R176P), Caleffi «Valvole e accessori corpi scaldanti» (936), Tecnogas «Raccorderia» e
«Attrezzature vuoto / carico» del condizionamento.
-> per USO: filettata (maschio / femmina, la raccorderia), per retrogruppo / gruppo da incasso, per valvole e raccordi di
radiatori, per impianti frigoriferi (SAE); «ridotta», «pesante», materiale, finitura, misura, lunghezza restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, compatibilita', tipo_base.
"""
import re

from .raccordi import prepara, traduci, LAVATRICE

MADRE = "Prolunga"
DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/prolunga.md"

FIL, RETRO, RAD, FRIGO, NO = "FIL", "RETRO", "RAD", "FRIGO", "NO"
NOMI = {FIL: "Prolunga filettata (maschio / femmina)",
        RETRO: "Prolunga per retrogruppo / gruppo da incasso",
        RAD: "Prolunga per valvole e raccordi di radiatori",
        FRIGO: "Prolunga per impianti frigoriferi (SAE)",
        NO: "Prolunga (da precisare)"}
TIPI = list(NOMI.values())
SCARICO = "Prolunga per scarico"                     # famiglie che c'erano: i falsi amici vanno li'
IDROPULITRICE = "Accessorio per idropulitrice"
TUBETTO = "Tubetto di collegamento"


def dividi(art):
    a = prepara(art)
    n1, ls, tb, cat = a["n1"], a["ls"], a["tb"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if re.search(r"idropulitric", n1):
        r = IDROPULITRICE, False, ()                              # Tecnogas Jet Pack
    elif re.search(r"scarico lavatrice", n1):
        r = SCARICO, False, (LAVATRICE,)                          # Tirinnanzi «con attacco per scarico lavatrice»
    elif re.search(r"\bsifon", comp) or re.search(r"canotti e curve", ls):
        r = SCARICO, False, ()                                    # Geberit 57114516, Tirinnanzi «Prolunga da 32 x 250 mm»
    elif re.search(r"\bsae\b|\bods\b", n1) or (cat == "Tecnogas" and "condizionamento" in ls):
        r = FRIGO, False, ()
    elif re.search(r"retrogrupp|per gruppi|forata|senza foro|dado girevole|presa laterale", n1):
        r = RETRO, False, ()
    elif re.search(r"dado prigioniero|collegamento raccordo", n1) or re.search(r"corpi scaldanti|x rad/", ls):
        r = RAD, False, ()
    elif re.search(r"sotto traccia", n1):
        r = NO, True, ()                                          # TECElogo: che cosa prolunga non e' scritto
    elif re.search(r"^prolunga rame cromato", n1):
        r = FIL, True, (TUBETTO,)                                 # Tirinnanzi «Ø3/8" x 10x300»: tubetto in rame?
    elif re.search(r"^distanziatore", n1):
        r = FIL, True, ()                                         # Tirinnanzi «Distanziatore Ø1/2" x 6 cromato»
    elif re.search(r"\d/\d+\"|ø\d\"|\bmaschio|\bfemmina|filettat|tof link|articolo|safety-plus", n1):
        r = FIL, False, ()
    else:
        r = NO, True, ()
    return traduci(r, NOMI)
