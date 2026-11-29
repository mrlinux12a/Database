# -*- coding: utf-8 -*-
"""Famiglia madre «Placca di comando WC» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/placca_wc.md).

Prima c'era un solo tipo con 431 articoli di 4 cataloghi (Geberit 220, Tirinnanzi 77, Tece 104, Bampi 31): placche Sigma /
Omega / Kappa / Twinline e dispositivi elettronici Sigma10 / Sigma80 di Geberit (anche ricambi e placche «solo per
esposizione»), placche TECEsquare / TECEsolid / TECEloop / TECEnow / TECEvelvet / TECElux Mini, placche Bampi (Flow, TI,
Queen, Vega, Wave, Tess, Trix, Blind, controplacche Andromeda/Crux), placche di ricambio Tirinnanzi per cassette di molte
marche (Pucci, Catis, Dora, Diamante, Rios, Stir Blitz, Valsir...: placche esterne e interne). Accanto, la famiglia «Placca
cieca / di protezione per cassetta WC» (32, Geberit) che diventa un tipo della madre.

Criterio (ricerca del 2026-11-27): ETIM ha una classe sola, EC010063 «Actuator plate for flushing system» (gruppo «Sanitary
components and accessories»; sinonimi cover plate, front panel, operation panel, toilet flush plate), con le caratteristiche
«Type of actuation» (Electronic / Mechanical / Pneumatic), «Operation» (Blind plate/service hatch, Contactless, One button,
Two button), materiale, colore, forma del tasto, antivandalo, misure. Geberit (catalog.geberit.it, capitolo «Placche di
comando e comandi per WC») divide «Placche di comando» (per cassette Sigma / Omega / Twinline / 300T), «Comandi per WC con
azionamento elettronico del risciacquo» (Sigma10, Sigma80), «Comandi per WC con azionamento pneumatico del risciacquo»;
TECE (tece.com): «tutte le placche di azionamento WC TECE, sia meccaniche che elettroniche», l'azionamento pneumatico e' il
TECEflushpoint (pulsante, non placca).
-> per l'AZIONAMENTO (come ETIM e Geberit): a tasti, elettronica / senza contatto, pneumatica; la placca cieca (un valore di
«Operation» in ETIM) e' un tipo; 1 / 2 tasti, start/stop, forma, materiale, finitura, compatibilita' restano filtri. Due tipi
per i pezzi che i cataloghi chiamano placca ma non si usano come le altre: la placca interna / controplacca (Tirinnanzi,
Bampi: la parte dietro la placca esterna, con le leve) e le placche da esposizione di Geberit.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (tipo_base, compatibilita' dal sito).
  * «a tasti» = placca da premere senza «elettronic»/«pneumatic» scritto: il meccanismo (meccanico o altro) non e' scritto
    per Geberit e Tirinnanzi e non si deduce.
  * Elettronica: «elettronic», «senza contatto», «infrarossi», «no touch», «via radio» nel nomeV1; Sigma80 dal tipo_base
    (catalog.geberit.it mette Sigma80 tra i «Comandi per WC con azionamento elettronico del risciacquo», «senza contatto»).
    La placca Sigma10 «con stop» che il sito da' anche per i comandi elettronici HyTronic: a tasti in giallo, anche elettronica.
  * Pneumatica: «pneumatic» nel nomeV1 (Geberit Tipo70, Bampi Trix).
  * Cieca: «cieca», «placca (di) protezione», «protezione cantiere», «placca di copertura», Bampi Blind (bampi.it
    «blind-placca-di-copertura»); in giallo le protezioni da cantiere, della batteria, per il dispositivo antiristagno, i
    compensatori; quella «per orinatoi» in giallo anche in «Placca di comando orinatoio»; «Placca ispezione Diamante» in
    giallo, anche a tasti.
  * Interna / controplacca: «placca interna», «controplacca», «sottoplacca» (le controplacche Tirinnanzi che stavano in
    «Cornice / telaio per placca WC» restano anche li'); «Placca con leve WC» Bampi e «Kit placca porta meccanica» in giallo,
    anche a tasti; il «Gruppo placche int.+esterna» Jomo a tasti, anche interna.
  * Esposizione: «expo», «esposizi», «mockup» nel nomeV1 (Geberit); i nomi tronchi «solo,», «solo per,», « s,», «sb ex» in
    giallo, anche a tasti.
  * TECEloop: la pulsantiera e' la placca coi tasti (a tasti); la «Cover di rivestimento per pulsantiera» in giallo; i
    «Ricambio pulsanti» TECEsquare in giallo, anche «Pulsante di scarico WC»; il «Vetro Sigma700 a telaio portaplacca» in
    giallo, anche «Cornice / telaio per placca WC»; la «Placca anticondensa» Tirinnanzi (che cosa sia non e' scritto) in giallo.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Placca di comando WC"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/placca_wc.md"

TASTI, ELE, PNEU, CIECA, INT, EXPO, NO = "TASTI", "ELE", "PNEU", "CIECA", "INT", "EXPO", "NO"
NOMI = {TASTI: "Placca di comando WC a tasti",
        ELE: "Placca di comando WC elettronica / senza contatto",
        PNEU: "Placca di comando WC pneumatica",
        CIECA: "Placca cieca / di protezione per cassetta WC",            # famiglia che c'era (Geberit)
        INT: "Placca interna / controplacca per cassetta WC",
        EXPO: "Placca di comando WC da esposizione",
        NO: "Placca di comando WC (da precisare)"}
TIPI = list(NOMI.values())

ORINATOIO = "Placca di comando orinatoio"
CORNICE = "Cornice / telaio per placca WC"
PULSANTE = "Pulsante di scarico WC"

R_ELE = r"elettronic|senza contatto|infrarossi|no touch|via radio"


def dividi(art):
    a = prepara(art)
    n1, tb = a["n1"], a["tb"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    if re.search(r"\bexpo\b|esposizi|mockup", n1):
        r = EXPO, False, ()
    elif re.search(r"\bsolo(?: per)?,|\bsolo per e,| s, sigma| sb ex\b", n1):         # «solo per esposizione» troncato
        r = EXPO, True, (TASTI,)
    elif re.search(r"per orinato", n1):
        r = CIECA, True, (ORINATOIO,)
    elif re.search(r"^placca ispezione", n1):
        r = CIECA, True, (TASTI,)
    elif re.search(r"^protezione|^compensatori protezione|antiristagno", n1):
        r = CIECA, True, ()
    elif re.search(r"\bcieca\b|^placca (?:di )?protezione|^placca protezione|^placca di copertura", n1) or tb == "blind":
        r = CIECA, False, ()
    elif re.search(r"^(?:controplacca|sottoplacca)\b", n1):
        r = INT, False, (CORNICE,) if art.get("catalogo") == "Giuseppe Tirinnanzi" else ()
    elif re.search(r"^placca interna\b", n1):
        r = INT, False, ()
    elif re.search(r"^placca con leve\b|^kit placca porta meccanica", n1):
        r = INT, True, (TASTI,)
    elif re.search(R_ELE, n1) or tb.startswith("sigma80"):
        r = ELE, False, ()
    elif re.search(r"pneumatic", n1):
        r = PNEU, False, ()
    elif re.search(r"^gruppo placche int", n1):
        r = TASTI, False, (INT,)
    elif re.search(r"^ricambio pulsanti", n1):
        r = TASTI, True, (PULSANTE,)
    elif re.search(r"^vetro sigma700", n1):
        r = TASTI, True, (CORNICE,)
    elif re.search(r"^cover di rivestimento per pulsantiera|^placca anticondensa", n1):
        r = TASTI, True, ()
    elif re.search(r"azionamento elettronico", comp):          # placca manuale data anche per i comandi elettronici
        r = TASTI, True, (ELE,)
    elif re.search(r"^(?:placca|nuova placca|gruppo placca|kappa50 placca|pulsantiera di comando|lastra)", n1):
        r = TASTI, False, ()
    else:
        r = NO, False, ()
    return traduci(r, NOMI)
