# -*- coding: utf-8 -*-
"""Dati di famiglia dal sito del produttore per il catalogo «GBD SPA» (origine `sito`, fonte = indirizzo della pagina).

Sito: www.gbd.it (G.B.D. S.p.A., Villa Guardia CO). Lette 42 pagine HTML con fonti/scrape_gbd.py (pausa 0,7 s; testo in
fonti/gbd_it/pagine.json). Le pagine sono di SERIE («Uniplus PL», «Plasterm PR», «Flexomega FO»...): descrizione,
caratteristiche, designazioni UNI EN 1856-1 / 1856-2 / 14471, diametri e finiture. Nessuna pagina ha i codici del catalogo:
un fatto vale per la serie, cioe' per la sigla scritta all'inizio della descrizione (Pl, Crm/pl, B/pl, N/pl, N/ca, Pr, Pf,
Fo, Pc, Cb, Sp, Ls), e solo per gli ELEMENTI della canna (diritti, gomiti, T, riduzioni, ispezioni, terminali...; vedi
gbd_spa.ELEMENTI), non per gli accessori che il catalogo mette nella stessa serie (coppelle, guarnizioni, silicone, nastri,
vernice, forbici, rosoni in gomma). I PDF (presentazione, misure tecniche, DoP) NON sono stati aperti.

Che cosa si prende (riletto due volte, frasi della pagina tra virgolette):
  * normativa: «Designazioni UNI EN 1856-1» (PL, B/PL, CRM/PL, N/PL, N/CA), «UNI EN 1856-2» (FO, SP, LS), «UNI EN 14471»
    (PR, PF, PFEASY, PC, CB). Le singole designazioni (T200 P1 W V2 ...) non sono un attributo: non usate.
  * temperatura massima dei fumi, solo dove la pagina la scrive come numero: B/PL «T dei fumi ≤ 200 °C», CRM/PL «T max = 120 °C»,
    PR/PF/PFEASY/PC/CB «T fumi max = 120 °C», N/PL e N/CA «T fumi max = 200 °C», SP «T fumi max = 250 °C». PL, FO, LS: la pagina
    da' solo le classi T200...T600 delle designazioni (diverse per uso): nessuna temperatura.
  * colore: CRM/PL «Colore Rame Martellato (CRM/PL)» (pagina PL), B/PL «Colore Bianco RAL 9016», N/PL «colore nero opaco»,
    N/CA «parete esterna inox AISI 304 con finitura nero opaco», CB «esterna acciaio/alluminio Colore Bianco azzurrato».
  * materiale dove il catalogo non lo dice: PC «Parete interna PP 120 °C, esterna acciaio inox 304», CB «Parete interna PPe
    120 °C, esterna acciaio/alluminio».
  * coibentazione: N/CA pagina «Doppia parete camera d'aria».
  * finitura: SP e LS «rivestiti esternamente ed internamente con smalto PORCELLANATO».
Non usati: AISI 316L/Ti di B/PL, N/PL, N/CA (il catalogo dice «inox»: il materiale resta «acciaio inox» come scritto), le
designazioni, «Gamma di colore bianco» del PR (non dice di quali pezzi), i nomi di gamma Uniplus/Plasterm/Woodterm/Flexomega
(non scritti nel catalogo), le pagine delle serie che il catalogo non ha (CA, DP, RA, CG, PA, IM, ID, IH).
"""
from ..comuni import F

U = "https://www.gbd.it/prodotti/"
PAG = {
    "PL": U + "sistemi-in-inox/monoparete/uniplus-pl.html",
    "B/PL": U + "sistemi-in-inox/monoparete/uniplus-b-pl.html",
    "CRM/PL": U + "sistemi-in-inox/monoparete/uniplus-crm-pl.html",
    "N/PL": U + "sistemi-per-legna-e-pellet/pellet-monoparete-inox/woodterm-n-pl.html",
    "N/CA": U + "sistemi-per-legna-e-pellet/doppia-parete-camera-daria/woodterm-n-ca.html",
    "FO": U + "sistemi-in-inox/tubazione-flessibile/flexomega-fo.html",
    "PR": U + "sistemi-in-plastica/monoparete-pp/plasterm-pr.html",
    "PF": U + "sistemi-in-plastica/tubazione-flessibile-pp/plasterm-pf.html",
    "PF Easy": U + "sistemi-in-plastica/tubazione-flessibile-pp/plasterm-pfeasy.html",
    "PC": U + "sistemi-in-plastica/coassiale-pp/plasterm-pc.html",
    "CB": U + "sistemi-in-plastica/coassiale-pp/plasterm-cb.html",
    "SP": U + "sistemi-per-legna-e-pellet/pellet-acciaio-porcellanato/woodterm-sp.html",
    "LS": U + "sistemi-per-legna-e-pellet/legna-acciaio-porcellanato/woodterm-ls.html",
}
NORMA = {"PL": "UNI EN 1856-1", "B/PL": "UNI EN 1856-1", "CRM/PL": "UNI EN 1856-1", "N/PL": "UNI EN 1856-1",
         "N/CA": "UNI EN 1856-1", "FO": "UNI EN 1856-2", "SP": "UNI EN 1856-2", "LS": "UNI EN 1856-2",
         "PR": "UNI EN 14471", "PF": "UNI EN 14471", "PF Easy": "UNI EN 14471", "PC": "UNI EN 14471", "CB": "UNI EN 14471"}
TMAX = {"B/PL": 200, "CRM/PL": 120, "PR": 120, "PF": 120, "PF Easy": 120, "PC": 120, "CB": 120, "N/PL": 200, "N/CA": 200,
        "SP": 250}
COLORE = {"CRM/PL": ("rame martellato", PAG["PL"]), "B/PL": ("bianco RAL 9016", PAG["B/PL"]), "N/PL": ("nero opaco", PAG["N/PL"]),
          "N/CA": ("nero opaco", PAG["N/CA"]), "CB": ("bianco azzurrato", PAG["CB"])}
MATERIALE = {"PC": "polipropilene (interno) / acciaio inox AISI 304 (esterno)",
             "CB": "PPe (interno) / acciaio-alluminio (esterno)"}


def integra(serie, elemento, at, amb, accessorio_colore=True):
    """serie = sigla della serie (chiave di PAG); elemento = True per gli elementi della canna."""
    url = PAG.get(serie)
    if not url:
        return at
    if elemento:
        at["normativa"] = F(NORMA[serie], "sito", fonte=url)
        if serie in TMAX and "temperatura" not in at:
            at["temperatura"] = F("max %d °C (fumi)" % TMAX[serie], "sito", float(TMAX[serie]), "°C", url)
        if serie in MATERIALE and "materiale" not in at:          # se il catalogo lo scrive, vale il catalogo
            at["materiale"] = F(MATERIALE[serie], "sito", fonte=url)
        if serie == "N/CA":
            at["coibentazione"] = F("doppia parete con camera d'aria", "sito", fonte=url)
        if serie in ("SP", "LS") and "finitura" not in at:
            at["finitura"] = F("smalto porcellanato", "sito", fonte=url)
    if serie in COLORE and (elemento or accessorio_colore):
        v, u = COLORE[serie]
        vecchio = at.get("colore", {}).get("valore")
        if vecchio and not v.startswith(vecchio.split()[0]):
            amb.append("Colore: il catalogo dice «%s», la pagina della serie %s «%s»: nessun colore inserito" % (vecchio, serie, v))
            del at["colore"]
        elif not vecchio or len(v) > len(vecchio):
            at["colore"] = F(v, "sito", fonte=u)
    return at
