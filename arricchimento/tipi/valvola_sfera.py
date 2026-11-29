# -*- coding: utf-8 -*-
"""Famiglia madre «Valvola a sfera» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/valvola_sfera.md).

Prima c'era un solo tipo con 1.415 articoli di 12 cataloghi (Effebi 913): valvole in ottone filettate, valvole per gas,
motorizzate, a 3 vie, per collettore, rubinetti con portagomma, valvole in PP-R, in PE, a pressare, per i condizionatori.

Criterio (ricerca del 2026-11-27): ETIM ha una classe «Ball valve» (EC011343) e una classe a parte «Gas valve» (EC011015,
che ha «Ball valve» tra i sinonimi e la marcatura EN 331); i «rubinetti di riempimento e scarico» sono un'altra classe
(EC010071). Nella classe «Ball valve» sono CARATTERISTICHE: giunzione («Connection 1/2»: filetto, press, compressione,
saldare, flangia, PE, wafer…), forma («Model»: diritta / a squadra), comando (leva, farfalla, motore…), «Full bore», «With
drain valve», «With non-return valve», «With filter», «With thermometer»; non c'e' il numero di vie. I cataloghi dei
produttori dividono per fluido (Effebi: Linee «Valvole sfera ottone», «Valvole sfera gas», «Rubinetti sfera acqua»;
Giacomini: «Valvole acqua x idrocarburi/gas», «Valvole per gas pericolosi», «Valvole specifiche per acqua sanitaria»,
«Rubinetti acqua») e per gamma.
-> prima l'IMPIANTO (gas, impianti frigoriferi), poi i tipi per FUNZIONE che sono un prodotto diverso (motorizzata / per
attuatore, a 3 vie, per collettore, per contatore, rubinetto di erogazione con portagomma), poi per le altre la GIUNZIONE
(regole di raccordi.py). Con ritegno / filtro / scarico / termometro, a squadra, passaggio totale, lucchettabile, prolunga,
test restano nel nome (come in ETIM sono caratteristiche, non classi).

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (tipo_raccordo, materiale, tipo_base, fluidi).
  * gas: Linea/Serie «valvole sfera gas» (Effebi), «indice gas» (Teco), «gas pericolosi» (Giacomini), «accessori per gas»
    (Tirinnanzi); fluidi con «gas» (non «gas inerti» delle FlowFit Geberit); «EN 331», «per gas» nel nome. La Serie
    Giacomini «Valvole acqua x idrocarburi/gas» NON e' gas: la pagina R250D dice «per impianti idraulici e idrocarburi
    liquidi» (giacomini_fonti.py).
  * le valvole in PE100 Plasson «gas/acqua»: tipo PE (la giunzione), ANCHE per gas.
  * un tipo per funzione e' sicuro li' e ANCHE (giallo) nel tipo della giunzione quando e' scritta e non e' filettata
    (ANCHE_FILETTATA = False; con True anche nella filettata, come il gomito a muro delle curve).
  * motorizzata a 3 vie: motorizzata, ANCHE a 3 vie; per gas e per contatore: gas, ANCHE per contatore.
  * «incasso» -> ANCHE «Valvola da incasso» (come i rubinetti a sfera da incasso Teco); «per intercettazione vasi
    espansione» (Caleffi 5580) -> ANCHE «Valvola di intercettazione per vaso di espansione» (Watts 296).
  * rubinetti a sfera con portagomma per l'acqua -> ANCHE «Rubinetto di erogazione» (come il Giacomini R620); le valvole
    con portagomma per il gas (Venus «UNI 7141») restano nel gas: il portagomma e' per il tubo dell'apparecchio a gas.
  * Fusio-Technik «valvola sfera lega Ø1"Mx1"M»: filettata (la Linea dice PP-R, ma il nome non dice «a saldare»).
  * Teco «Valvola Fastec tee»: a innesto rapido, ANCHE a 3 vie in giallo (a T, ma non si sa se devia).
  * da altre famiglie (regole in famiglie_comuni.py): «Valvola di zona a sfera» e «Valvola a sfera deviatrice» Caleffi con
    «motorizzata» o la tensione scritta restano nella loro famiglia e stanno ANCHE qui (motorizzata, e a 3 vie se a 3 vie).
"""
import re

from .raccordi import prepara, giunzione, traduci, frigo, FILETTO, PRESS, FIL, COMP, SALD, PE, PPR, INN, FLAN, NO, FRIGO

MADRE = "Valvola a sfera"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/valvola_sfera.md"
ANCHE_FILETTATA = False

GAS, MOTOR, V3, COLL, CONT, ROB = "GAS", "MOTOR", "V3", "COLL", "CONT", "ROB"
NOMI = {GAS: "Valvola a sfera per gas", FRIGO: "Valvola a sfera per impianti frigoriferi",
        MOTOR: "Valvola a sfera motorizzata / per attuatore", V3: "Valvola a sfera a 3 vie",
        COLL: "Valvola a sfera per collettore", CONT: "Valvola a sfera per contatore",
        ROB: "Rubinetto a sfera di erogazione / portagomma",
        FIL: "Valvola a sfera filettata", PRESS: "Valvola a sfera a pressare",
        COMP: "Valvola a sfera a compressione / meccanica", SALD: "Valvola a sfera a saldare o brasare (acciaio, rame)",
        PE: "Valvola a sfera in PE a elettrofusione / testa a testa",
        PPR: "Valvola a sfera in PP-R a saldare (polifusione)", INN: "Valvola a sfera a innesto rapido",
        FLAN: "Valvola a sfera flangiata", NO: "Valvola a sfera (giunzione da precisare)"}
TIPI = list(NOMI.values())
EROGAZIONE = "Rubinetto di erogazione"
INCASSO = "Valvola da incasso"
VASO = "Valvola di intercettazione per vaso di espansione"


def e_gas(a):
    fl = a["fl"].replace("gas inerti", "")
    return bool(re.search(r"valvole sfera gas|indice gas|gas pericolosi|accessori per gas", a["ls"]) or
                re.search(r"\bgas\b", fl) or re.search(r"en 331|\bper gas\b|test gas", a["n1"]))


def e_3vie(a, vie):
    return vie == "3" or bool(re.search(r"\b3 vie\b|tre vie|foratura a [lt]\b|\ba [lt]\b|deviatric", a["n1"]))


def _giunzione(a):
    """La giunzione delle valvole: quella dei raccordi, con i casi delle valvole."""
    n1, ls, tb, mat = a["n1"], a["ls"], a["tb"], a["mat"]
    if re.search(r"flangiat|flange mobili|\bwafer\b", n1):
        return FLAN, False, ()
    if re.search(r"\bpress\b", tb):                       # Effebi «Press Isol T» (Ø54 mm): gamma a pressare
        return PRESS, False, ()
    if "fusio-technik" in ls and not re.search(r"a saldare|pp-r|\bpp\b|polipropilene", n1 + " " + mat) \
            and re.search(FILETTO, n1):                   # «valvola sfera lega Ø1"Mx1"M»: filettata
        return FIL, False, ()
    return giunzione(a)


def dividi(art):
    a = prepara(art)
    vie = ((art.get("attr") or {}).get("vie") or "").strip()
    n1, ls = a["n1"], a["ls"]
    g = _giunzione(a)
    anche = []
    if re.search(r"\bincasso\b", n1):
        anche.append(INCASSO)
    if re.search(r"vas[oi] (?:di )?espansion|per vasi\b", n1):
        anche.append(VASO)

    def con_giunzione(tipo, inc=False, altri=()):
        """tipo per impianto/funzione: ANCHE nella giunzione scritta (non filettata, salvo ANCHE_FILETTATA)."""
        x = list(altri)
        if g[0] not in (NO,) and (g[0] != FIL or ANCHE_FILETTATA):
            x += [g[0]] + list(g[2])
        return traduci((tipo, inc, tuple(x + anche)), NOMI)

    f = frigo(a)
    if f:
        return traduci((FRIGO, f[0], tuple(anche)), NOMI)
    if re.search(r"motorizzat|attuatore|\b\d+ v\b", n1):    # «230 V» scritto: valvole a sfera deviatrici Caleffi 6445
        return con_giunzione(MOTOR, altri=(V3,) if e_3vie(a, vie) else ())
    if e_gas(a):
        if g[0] == PE:                                      # PE100 Plasson «gas/acqua»: la rete in PE, anche gas
            return traduci((PE, g[1], (GAS,) + tuple(anche)), NOMI)
        if re.search(r"^rubinetto", n1):                    # Tirinnanzi «Rubinetto idranti / portagomma» nella Serie «per gas»
            return traduci((GAS, True, (ROB,) + tuple(anche)), NOMI)
        return traduci((GAS, False, ((CONT,) if re.search(r"contator", n1 + " " + ls) else ()) + tuple(anche)), NOMI)
    if re.search(r"fastec tee", n1):                       # Teco T4/T4E: valvola a T, a innesto; a 3 vie? non e' scritto
        return traduci((INN, False, (V3,) + tuple(anche)), NOMI)
    if e_3vie(a, vie):
        return con_giunzione(V3)
    if re.search(r"collettor", n1 + " " + ls):
        return con_giunzione(COLL)
    if re.search(r"contator", n1 + " " + ls):
        return con_giunzione(CONT)
    if (re.search(r"^rubinetto", n1) and not re.search(r"^rubinetto d'intercettazione|taglio a cacciavite", n1)) or \
            "portagomma" in n1 or "rubinetti sfera acqua" in ls:
        sicuro = bool(re.search(r"portagomma|rubinetti sfera acqua", n1 + " " + ls))
        return con_giunzione(ROB, inc=not sicuro, altri=(EROGAZIONE,) if n1.startswith("rubinetto") else ())
    return traduci((g[0], g[1], tuple(g[2]) + tuple(anche)), NOMI)
