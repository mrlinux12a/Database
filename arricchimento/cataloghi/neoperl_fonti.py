# -*- coding: utf-8 -*-
"""Dati di FAMIGLIA per il catalogo Neoperl (Neoperl Italia = ex Parigi Industry, Monza), letti (due volte) su pagine HTML:

  * catalogo dei flessibili NEOPERL «HOSES for kitchen & bath plumbing and technical applications» (79.7011.10000, novembre
    2019) sfogliabile su bertani.pinaxo.com (ospitato da un distributore -> origine `web`):
      p.11 «FLEXCORE DN8»: «EN 13618, ASME A112.18.6, AS/NZS 3499»; «stainless steel braiding», «PE-RT polyethylene raised
           temperature»; «Max. operating temperature 70°C»; «Max. working pressure 10 bar».
           Vale per i Flexcore con codice CX87… (i rivenditori li chiamano «Flexcore … DN 8», es. CX8747105001); NON per i
           «Flexcore Flessibile Dn10» (39060…), i Flexcore Green (DN13…DN50) e i Flexcore con attacchi «mok/tmok» (X58…).
      p.22 «CHROMALUX® SUPREME»: «EN 1113, ASME A112.18.1»; «Operating temperature -5/+60°C»; «Max. working pressure 3 bar».
  * schede aziendali di NPI Italia / Parigi Industry su expoclima.net (origine `web`):
      Supergas: «IN COMPLIANCE WITH EN 14800»; «corrugated extremely flexible internal hose in stainless steel AISI 316L, covered
           with an external braiding of stainless steel AISI 304».
      SIM-G: «Made in compliance with UNI 11353» (nel paragrafo del SIM-G, non del TAM).
      TAM: «Extensible metal hose with a stainless steel bellow»; «For connection between water network and wall boilers»
           (il catalogo lo mette nella Linea «Gas»: contraddizione -> nessun fluido, vedi AMBIGUE in neoperl.py).
      Parigas GD: «Stainless steel in the bellow and in the fittings»; «Flanges according to UNI 2223 PN 16» (solo FL-FL).
      ST / NW (bruciatori a gasolio): «galvanized steel braiding and fittings».
      Lavinox: treccia in acciaio inox, «nickel plated brass fittings», DN 10.
      AVC-I: «AVC-I (stainless braiding)» (pressione «between 4 and 15 bar according to the diameter»: non usata).
  * neoperl.com/it/it/oem/prodotti/regolatori-flusso/risparmio-idrico (origine `sito`): PCW-01 / PCW-02 «fino a un massimo di
    65 °C» (pressione: due versioni, standard 1-10 bar e bassa pressione 0,25-4 bar, non si sa quale -> non usata).
Non usati: «EN 61770» della pagina Lavinox/Mixinox/Nylonflex (non si capisce a quale dei tre si riferisce), dati degli aeratori
(le pagine neoperl.com non danno misure ne' materiali), temperature massime «90 °C» (picco, non esercizio).
"""
from ..comuni import F

PINAXO = "https://bertani.pinaxo.com/public/a6fb586f26e92b0866d720ca669ebb78/neoperl-hoses/%d"
EXPO = "https://expoclima.net/en/"
U_SUPERGAS = EXPO + "supergas-sicurgas-gs-standard-e-gs-strong-hoses-for-domestic-plants"
U_TAM = EXPO + "tam-simg-for-wall-boilers"
U_PARIGAS = EXPO + "parigas-gd-rc-gas-hoses-for-industrial-and-domestic-plants"
U_ST = "https://www.expoclima.net/en/st-nw-vt-saepar-hoses-for-gasoil-burners"
U_LAVINOX = "https://www.expoclima.net/en/lavinox-mixinox-nylonflex-for-electrical-household-appliances"
U_AVC = ("https://www.expoclima.net/en/antivibration-hoses-avcavfavt-iplatinox-slp-connection-between-water-network-and-pumps-"
         "boilers-surge-tanks-and-purification-plants")
U_PCW = "https://www.neoperl.com/it/it/oem/prodotti/regolatori-flusso/risparmio-idrico"


def _w(v, fonte, num=None, unita=None, origine="web"):
    return F(v, origine, num, unita, fonte)


# (condizione(cod, gamma, nome minuscolo), {chiave: valore})
FATTI = [
    (lambda c, g, n: g == "Flexcore" and c.startswith("CX87"), {
        "normativa": _w("EN 13618, ASME A112.18.6, AS/NZS 3499", PINAXO % 11),
        "materiale": _w("treccia in acciaio inox, tubo interno in PE-RT", PINAXO % 11),
        "temperatura": _w("70 °C", PINAXO % 11, 70.0, "°C"),
        "pressione": _w("10 bar", PINAXO % 11, 10.0, "bar"),
        "dn": _w("DN8", PINAXO % 11, 8.0, "DN")}),
    (lambda c, g, n: g == "Chromalux Supreme", {
        "normativa": _w("EN 1113, ASME A112.18.1", PINAXO % 22),
        "temperatura": _w("-5÷60 °C", PINAXO % 22, 60.0, "°C"),
        "pressione": _w("3 bar", PINAXO % 22, 3.0, "bar")}),
    (lambda c, g, n: g == "Supergas", {
        "normativa": _w("EN 14800", U_SUPERGAS),
        "materiale": _w("acciaio inox AISI 316L, treccia in acciaio inox AISI 304", U_SUPERGAS)}),
    (lambda c, g, n: g == "SIM-G", {"normativa": _w("UNI 11353", U_TAM)}),
    (lambda c, g, n: g == "TAM", {"materiale": _w("acciaio inox (soffietto)", U_TAM)}),
    (lambda c, g, n: g == "Parigas GD", {"materiale": _w("acciaio inox (soffietto e raccordi)", U_PARIGAS)}),
    (lambda c, g, n: g == "Parigas GD" and "fl-fl" in n, {
        "normativa": _w("flange UNI 2223", U_PARIGAS), "pn": _w("PN16", U_PARIGAS, 16.0, "PN")}),
    (lambda c, g, n: g.startswith("ST "), {"materiale": _w("treccia e raccordi in acciaio zincato", U_ST)}),
    (lambda c, g, n: g == "Lavinox", {
        "materiale": _w("treccia in acciaio inox, raccordi in ottone nichelato", U_LAVINOX),
        "dn": _w("DN10", U_LAVINOX, 10.0, "DN")}),
    (lambda c, g, n: g.startswith("AVC-I"), {"materiale": _w("treccia in acciaio inox", U_AVC)}),
    (lambda c, g, n: g in ("PCW-01", "PCW-02"), {"temperatura": _w("max 65 °C", U_PCW, 65.0, "°C", "sito")}),
]


def integra(cod, gamma, nome, at):
    """Aggiunge i fatti di famiglia che la descrizione non ha (mai sopra un valore della descrizione)."""
    for cond, fatti in FATTI:
        if cond(cod, gamma or "", nome.lower()):
            for k, v in fatti.items():
                at.setdefault(k, v)
    return at
