# -*- coding: utf-8 -*-
"""Famiglia madre «Collettore» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/collettore.md).

Prima c'era un solo tipo con 816 articoli di 8 cataloghi (Giacomini 387, Caleffi 292, Aquatechnik 43, Tece 32, Air Control
20, Teco 19, Geberit 15, Watts 8): collettori di distribuzione per radiatori e pannelli radianti (semplici, in barra,
componibili, premontati con valvole / detentori / flussimetri), collettori di centrale termica e portastrumenti, collettori
per impianti idrosanitari (acqua calda / fredda), collettori gas, collettori VMC; accanto, la famiglia «Collettore /
derivazione per gas refrigerante» (13, Tecnogas / Tecnosystemi).

Criterio (ricerca del 2026-11-27): ETIM ha una classe sola per i collettori dell'acqua, «Manifold for hydronic circuits»
(EC010292, gruppo «Distribution systems and components»: sinonimi manifold for underfloor heating, distributor for surface
heating, heat distributor for snow melting systems) e tiene come CARATTERISTICHE il materiale, le valvole sul primario,
«Expandable» (componibile), il numero di gruppi, la misura di portata (flussimetro), il bilanciamento, la cassetta («With
casing»). I cataloghi dividono per IMPIANTO e per COSTRUZIONE: Caleffi «Componenti per centrali termiche», «Collettori e
cassette di ispezione», «Collettori con valvole di intercettazione / preregolazione», «Collettori di distribuzione»,
«Collettori distribuzione impianti a pannelli», «Collettori per impianti idrosanitari», «Componenti impianti geotermici»;
Giacomini «Collettori premontati», «Collettori componibili e modulari», «Altri collettori in barra», «Ricambi»; Teco
«Sistema distribuzione sottotraccia K2» (gas) e «Sistema modulare K4 / K-Bloc» (acqua).
-> prima l'IMPIANTO quando e' scritto (canali dell'aria / VMC, gas, gas refrigerante, centrale termica, pannelli radianti /
circuiti geotermici, impianti idrosanitari), poi per i collettori di distribuzione dell'acqua che non dicono l'impianto la
COSTRUZIONE come nei capitoli dei cataloghi (con valvole / premontato, semplice / in barra, componibile / modulare); materiale,
numero di derivazioni, flussimetro, coibentazione restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (fluidi, compatibilita').
  * Tece TECEflex / TECElogo «Collettore a 2 / 3 vie Ø16x3/4"» e Geberit «Collettore 2 / 3 partenze … SiBr»: i fluidi (dal
    sito) sono «acqua potabile» E «riscaldamento» (anche gas, aria compressa): tipo di costruzione, anche idrosanitari.
    Geberit Compact / FlowFit con fluidi «acqua potabile» e basta: idrosanitari.
  * Teco K-Bloc CK2 / CK3 (Linea «Indice Acqua», sito: norme KTW-BWGL di acqua potabile, ma «sanitario» non e' scritto come
    nei K4): idrosanitari in giallo.
  * Aquatechnik Fusio-Technik «collettore distribuzione SDR … Ø125 mm … uscite» (Serie «Kit centrale termica, collettori e
    pezzi speciali»): centrale termica in giallo, anche semplice / in barra.
  * Aquatechnik Safety-Plus «collettore a croce / a sorpasso / di derivazione Ø20x16x20»: pezzi di distribuzione che il
    catalogo chiama collettore: semplice / in barra in giallo; «Jolly in cassetta»: con valvole / premontato in giallo.
  * Caleffi Serie «Collettori e cassette di ispezione» senza parole di valvole («Collettore coibentato interasse … derivazioni»,
    «Collettore 3/4X3 1/2M-13»): semplice / in barra in giallo («semplice» non e' scritto).
  * Geberit «Ricambio corpo valvola collettore Compact», «Raccordo doppio per collettore Compact»: idrosanitari in giallo
    (pezzi dell'unita' collettore Compact per acqua potabile); le placche e le manopole Compact vanno in «Placca» e
    «Maniglia» (regole di famiglie_comuni.py).
"""
import re

from .raccordi import prepara, traduci

MADRE = "Collettore"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/collettore.md"

ARIA, GAS, FRIGO, CT, RAD, SAN, VALV, SEMP, COMP, NO = "ARIA", "GAS", "FRIGO", "CT", "RAD", "SAN", "VALV", "SEMP", "COMP", "NO"
NOMI = {ARIA: "Collettore per VMC / canali dell'aria",
        GAS: "Collettore per gas",
        FRIGO: "Collettore / derivazione per gas refrigerante",
        CT: "Collettore per centrale termica / portastrumenti",
        RAD: "Collettore per pannelli radianti / circuiti geotermici",
        SAN: "Collettore per impianti idrosanitari",
        VALV: "Collettore con valvole / premontato",
        SEMP: "Collettore semplice / in barra",
        COMP: "Collettore componibile / modulare",
        NO: "Collettore (da precisare)"}
TIPI = list(NOMI.values())

R_COMP = r"componibil|modular|multirapid"
R_VALV = (r"premontat|intercettazion|valvol|detentor|flussometr|flussimetr|misurator|contalitri|indicatore di portata|"
          r"rubinett|preregolazion|volantino|regolazione|high flow|low flow|dynamical|^gruppo collettore|cassetta")
R_SEMP = r"semplice|cieco|barra|lineare|complanare|monoblocco|\bfuso\b|a croce|a sorpasso|di derivazione|partenze|\d vie\b"


def _costruzione(n1, ls=""):
    """-> (codice, incerto) dalla costruzione scritta, altrimenti None."""
    if re.search(R_COMP, n1) or "componibili e modulari" in ls:
        return COMP, False
    if re.search(R_VALV, n1):
        return VALV, False
    if re.search(R_SEMP, n1) or "altri collettori in barra" in ls:
        return SEMP, False
    return None


def dividi(art):
    a = prepara(art)
    n1, ls, cat, fl = a["n1"], a["ls"], a["cat"], a["fl"]
    if re.search(r"\bin rame\b|gas/liquido|derivazione a y", n1) or re.search(r"condizionamento|toolsplit", ls):
        return traduci((FRIGO, False, ()), NOMI)
    if cat == "Air Control SRL" or re.search(r"\bvmc\b|aeraulic", n1 + " " + ls):
        return traduci((ARIA, False, ()), NOMI)
    if re.search(r"\bgas\b", n1) and "refrigerant" not in n1 or "indice gas" in ls or fl.startswith("gas"):
        return traduci((GAS, False, ()), NOMI)
    r = None
    if re.search(r"centrale termica|centr\. term|portastrumenti|circolatori|gruppi rilancio", n1) or \
            re.search(r"componenti per centrali termiche|impianti pdc", ls) or cat == "Watts":
        r = CT, False, ()
    elif re.search(r"fusio-technik collettore distribuzione", n1):
        r = CT, True, (SEMP,)
    elif re.search(r"pannelli|radiant|geotermic|geo\b|tecefloor|circuiti di riscaldamento", n1 + " " + ls) or \
            re.search(r"by-pass .*per 671", n1):
        r = RAD, bool(re.search(r"by-pass .*per 671", n1)), ()
    elif re.search(r"\bsanitari|idrosanitari|calda/fredda|acqua calda|acqua fredda", n1 + " " + ls):   # non «idrotermosanitario»
        r = SAN, False, ()
    elif cat == "Teco" and "k-bloc" in n1:
        r = SAN, True, ()
    elif "acqua potabile" in fl:
        if "riscaldamento" in fl:
            c = _costruzione(n1, ls) or (SEMP, True)
            r = c[0], c[1], (SAN,)
        else:
            r = SAN, False, ()
    elif cat == "Geberit" and re.search(r"compact", n1):
        r = SAN, True, ()
    if r:
        return traduci(r, NOMI)
    # collettori di distribuzione dell'acqua che non dicono l'impianto: costruzione
    if cat == "Aquatechnik" and re.search(r"a croce|a sorpasso|di derivazione", n1):
        return traduci((SEMP, True, ()), NOMI)
    if cat == "Aquatechnik" and "jolly" in n1:
        return traduci((VALV, True, ()), NOMI)
    if cat == "Giacomini" and "collettori premontati" in ls and not re.search(R_COMP, n1):
        return traduci((VALV, not re.search(R_VALV, n1), ()), NOMI)
    c = _costruzione(n1, ls)
    if c:
        return traduci((c[0], c[1], ()), NOMI)
    if cat == "Caleffi" and "collettori e cassette di ispezione" in ls:
        return traduci((SEMP, True, ()), NOMI)
    return traduci((NO, False, ()), NOMI)
