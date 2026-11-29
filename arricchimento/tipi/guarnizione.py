# -*- coding: utf-8 -*-
"""Famiglia madre «Guarnizione» divisa in TIPI (2026-11-27; proposta e scelte in proposte_tipi/guarnizione.md).

Prima c'era un solo tipo con 889 articoli di 19 cataloghi (Tirinnanzi 512, Geberit 85, Raccorderie Metalliche 53, Ghidini 43,
Effebi 37, Plasson 25, Eurotis 19, Oter 19, Bampi 18, GBD 18, Tecnogas 18, Neoperl 11, Lira 9, Tecnosystemi 7, Tece 6,
Caleffi 3, Piana 3, Teco 2, K-Flex 1): guarnizioni per flange, per raccordi e bocchettoni, per radiatori, per le sedi dei
rubinetti, per sifoni e pilette, per cassette WC, per canne fumarie, ricambi di valvole industriali, assortimenti; accanto,
la famiglia «O-ring» (112 articoli di 14 cataloghi).

Criterio (ricerca del 2026-11-27): ETIM tiene le guarnizioni nel gruppo «Seals» (EG015910) e le divide per FORMA / USO:
guarnizioni per flange («Rubber flange gasket (DIN)» EC010676, «Graphite flange gasket (DIN)» EC010704, «Fibre flange
gasket» EC004637: il materiale fa la classe solo per le flange), O-ring («Rubber O-ring seal» EC010584) e guarnizioni piane
(«Equipment seal» EC001181, sinonimi fibre washer, copper ring, PTFE ring, sealing washer). Materiale, durezza Shore, Ø
interno / esterno, spessore, PN, marchi gas / acqua sono CARATTERISTICHE. Il catalogo Tirinnanzi (512 articoli) divide per
USO: «Guarnizioni per sedi rubinetto», «per sanitari» (= per raccordi), «per bocchettoni ghisa», «per flange», «per
termosifoni», «sottorubinetto / sottopiletta», «per batterie e cassette WC», «giunti per scarichi WC», «membrane per
scaldabagno».
-> per l'IMPIANTO / la parte a cui va (flange, raccordi e bocchettoni, impianti frigoriferi, radiatori, rubinetteria, valvole
e apparecchi, scarichi, cassette WC, canna fumaria, canaline e canali), con l'O-ring come tipo suo (la famiglia «O-ring» che
c'era) e gli assortimenti a parte; materiale, gas / acqua, misure restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (compatibilita' compresa, anche quella dal sito).
  * Plasson 911A / 911G «Guarnizione … con anima in acciaio PN10-40 / MOP 5 bar … DN»: guarnizioni da flangia (PN e DN, Ø
    interno ed esterno sul sito), ma ne' il catalogo ne' la pagina plasson.it scrivono «flangia»: per flange in giallo.
  * Raccorderie Metalliche 115 (Serie «Sistemi di raccordi a pressare / Attrezzature O-ring rondella»): guarnizioni piane
    Ø24x14 … Ø79,5x69 senza uso scritto: per raccordi in giallo. 950/A, 950/C della Serie «Tappi e accessori per radiatori»:
    radiatori (dalla Serie); 951 «per raccordi sanitari»: raccordi.
  * Tirinnanzi: la Serie dice l'uso. «Guarnizioni per sanitari» = per raccordi (quasi tutti scrivono «per raccordi»: chi non lo
    scrive in giallo); «Sottorubinetto / sottopiletta»: sottopiletta, sottolavabo, sifoide, Gattinara, vasca -> scarichi,
    sottorubinetto -> rubinetteria, chi non lo dice in giallo in tutti e due; i dischetti «per galleggianti» / «per rubinetto
    galleggiante» (Serie «Sedi rubinetto») -> rubinetteria, anche cassette WC; «raccordi cassoni» (Serie «Batterie e cassette
    WC») -> cassette WC in giallo, anche raccordi.
  * Effebi «per Titan/Argos, Gemini, Moon, Monoblock, Antares, Artemis/Thesis»: ricambi di valvole industriali -> valvole; SGB
    senza compatibilita' (stessa Serie) in giallo; «per Tof Push» -> raccordi, «Guaritof» in giallo.
  * Geberit (ricambi in MAIUSCOLO, spesso «Guarnizione» e basta): conta la compatibilita' scritta dal sito («Cassette esterne
    AP128», «Sifoni doccia d90», «Manicotti ad innesto Geberit PE»…); senza compatibilita' e senza uso nel nome -> da
    precisare. «per flangia» delle Linee PE -> per flange, anche scarichi.
  * K-Flex «Guarnizione isolante in PE … rotolo»: per canali in giallo (il sito dice solo «PE espanso … adesivizzato»).
  * O-ring: tutti i «… O-ring …» (anche Ghidini «Guarnizione O-ring per art. …», anche scarichi). «Anello / bussola per
    raccordo a compressione» (anelli di serraggio in ottone / POM) e «Rosetta» (rondelle metalliche) NON sono guarnizioni.
"""
import re

from .raccordi import prepara, traduci

MADRE = "Guarnizione"
DATA = "2026-11-27"
PROPOSTA = "proposte_tipi/guarnizione.md"

FLANGE, RACC, FRIGO, RAD, RUB, VALV = "FLANGE", "RACC", "FRIGO", "RAD", "RUB", "VALV"
SCAR, WC, FUMI, CANAL, ORING, ASS, NO = "SCAR", "WC", "FUMI", "CANAL", "ORING", "ASS", "NO"
NOMI = {FLANGE: "Guarnizione per flange",
        RACC: "Guarnizione per raccordi e bocchettoni",
        FRIGO: "Guarnizione per impianti frigoriferi",
        RAD: "Guarnizione per radiatori",
        RUB: "Guarnizione per rubinetteria (sedi, vitoni, aeratori)",
        VALV: "Guarnizione per valvole e apparecchi",
        SCAR: "Guarnizione per scarichi (sifoni, pilette, tubi)",
        WC: "Guarnizione per cassette e scarico WC",
        FUMI: "Guarnizione per canna fumaria",
        CANAL: "Guarnizione per canaline e canali dell'aria",
        ORING: "O-ring",
        ASS: "Assortimento di guarnizioni / giuntura in fogli",
        NO: "Guarnizione (da precisare)"}
TIPI = list(NOMI.values())

R_WC = (r"cassett|\bwc\b|batteri|campana|bacinell|pulsant|unifill|monolith|curve tecniche|curva (?:di scarico|wc)|"
        r"tub[oi] (?:di )?cacciata|valvola di scarico|flush")
R_SCAR = (r"sifon|pilett|scaric|troppopieno|saltarello|bicchiere|canott|lavell|ispezione|sottolavabo|sottopiletta|sifoide|"
          r"gattinara|\bvasca\b|basket|griglia|manicott|lamellare|a labbro|pluvia|cestell|riduzione|portagriglia|innest|"
          r"bidet|orinatoio")
R_RAD = r"radiator|termosifon"
R_FLANGE = r"\bper flang|\bpn ?\d+(?:/\d+)?\b.*\bdn ?\d+|\bdn ?\d+.*\bpn ?\d+"
R_VALV = r"valvol|pomp[ae]\b|riduttor|scaldabagno|resistenz|saracinesc|cinque fori"
R_RUB = r"rubinett|vitone|vitoni|aerator|cartuccia interna|monoforo|tenax|scodellino|dischetto|galleggiant|\bsedi\b"
R_RACC = (r"raccord|bocchetton|\bdad[oi]\b|contator|tof push|guaritof|carico lavatrice|tappo prova|collarino|"
          r"flessibili e rubinetti")

C_WC = r"cassett|batteri|campana|unifill|allacciamento per wc|curve tecniche|flush bends"
C_SCAR = r"sifon|pilett|scarichi a pavimento|manicott|braghe|minuterie|pluvi|ventilazione|raccordo filettato geberit pe"


def _assortimento(n1):
    if re.search(r"^(?:scatola|cofanetto|assortimento|giuntura|gommatela)\b", n1):  # non «per raccordi … in giuntura Redsoflex»
        rub = re.search(r"rubinett|vitoni|scodellino|galleggiant|canne lavello", n1)
        return ASS, False, (RUB,) if rub else ()
    return None


def _per_parole(n1, comp=""):
    """-> (codice, incerto, anche) dalle parole del nome (e della compatibilita'), altrimenti None."""
    if re.search(r"pluvia", n1 + " " + comp):
        return SCAR, False, ()
    if re.search(R_WC, n1):
        return WC, False, ()
    if re.search(R_SCAR, n1):
        inc = bool(re.search(r"innest", n1)) and not re.search(r"scaric|manicott|canott", n1)    # «d'innesto 40/32 mm»
        inc = inc or (bool(re.search(r"lamellare|cestell", n1)) and not re.search(r"silent", n1))
        wc = re.search(C_WC, comp) and "orinatoio" not in comp
        return SCAR, inc, (WC,) if wc else ()
    if re.search(R_RAD, n1):
        return RAD, False, ()
    if re.search(R_FLANGE, n1):
        return FLANGE, False, ()
    if re.search(R_VALV, n1):
        return VALV, False, ()
    if re.search(R_RUB, n1):
        return RUB, False, (WC,) if "galleggiant" in n1 else ()
    if re.search(R_RACC, n1):
        return RACC, "tappo prova" in n1, ()
    if re.search(C_WC, comp):
        return WC, False, ()
    if re.search(C_SCAR, comp):
        return SCAR, False, ()
    return None


def _tirinnanzi(n1, ls):
    if "sedi rubinetto" in ls:
        return RUB, False, (WC,) if "galleggiant" in n1 else ()
    if "guarnizioni per sanitari" in ls:
        if "monoforo" in n1:
            return RUB, False, ()
        return RACC, "raccord" not in n1, ()
    if "bocchettoni ghisa" in ls:
        return RACC, False, ()
    if "guarnizioni per flange" in ls:
        return FLANGE, False, ()
    if "termosifoni" in ls:
        return RAD, False, ()
    if "sottorubinetto/sottopiletta" in ls:
        if re.search(r"rubinetto", n1):
            return RUB, False, ()
        if re.search(r"pilett|sottolavabo|sifoide|gattinara|vasca|scarich|basket|saltarello|lavabo", n1):
            return SCAR, False, ()
        return SCAR, True, (RUB,)
    if "batterie e cassette wc" in ls:
        if "raccordi cassoni" in n1:
            return WC, True, (RACC,)
        return WC, False, ()
    if "scarichi wc" in ls or "ricambi cassette" in ls:
        return WC, False, ()
    if "scaldabagno" in ls:
        return VALV, False, ()
    if "ricambi per rubinetti" in ls:
        return RUB, False, ()
    if "pilette per cassoni" in ls:
        return RACC, False, ()
    if re.search(r"^guarnizione tappi universale\b", n1):                      # tappo per piletta? non e' scritto
        return SCAR, True, ()
    if re.search(r"doppio elastomero sezione conica|filtro piatta", n1):       # le sorelle «… per raccordi»
        return RACC, True, ()
    return None


def dividi(art):
    a = prepara(art)
    n1, ls, cat = a["n1"], a["ls"], a["cat"]
    comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
    r = None
    if re.search(r"o-ring|\banello or\d", n1):
        r = ORING, False, (SCAR,) if cat == "Ghidini Faustino Bosco" else ()
    elif cat == "GBD SPA":
        r = FUMI, False, ()
    elif cat == "K-Flex" and "isolante" in n1:
        r = CANAL, True, ()
    elif cat == "Tecnogas" and "canal." in ls:                                   # «Guarnizione giunto coperchio 80x60 mm»
        r = CANAL, False, ()
    elif re.search(r"condizionamento|toolsplit|frigorifer", ls):
        r = FRIGO, False, ()
    else:
        r = _assortimento(n1)
    if r:
        return traduci(r, NOMI)
    if cat in ("Ghidini Faustino Bosco", "Lira SPA"):
        r = SCAR, False, ()
    elif cat == "Bampi":
        r = (WC, False, ()) if re.search(r"risciacquo wc", ls) or re.search(R_WC, n1) else (SCAR, False, ())
    elif cat == "Giuseppe Tirinnanzi":
        r = _tirinnanzi(n1, ls)
    elif cat == "Effebi":
        if "tof push" in n1:
            r = RACC, False, ()
        elif "guaritof" in n1:
            r = RACC, True, ()
        else:
            r = VALV, not comp, ()                                                  # SGB senza compatibilita'
    elif cat == "Teco":
        r = VALV, False, ()
    elif cat == "Caleffi" and comp:
        r = VALV, False, ()                                                         # 553 gruppo di riempimento, 632 / 647
    elif cat == "Plasson":
        if "saracinesche" in ls:
            r = VALV, False, ()
        elif "anima in acciaio" in n1:
            r = FLANGE, True, ()
    elif cat == "Raccorderie Metalliche":
        if "flange" in ls:
            r = FLANGE, False, ()
        elif "radiatori" in ls:
            r = (RACC, False, ()) if "raccord" in n1 else (RAD, False, ())
        elif "o-ring" in ls:
            r = RACC, True, ()
    elif cat == "Oter":
        r = (RAD, False, ()) if "radiatori" in ls else (FLANGE, False, ()) if "flange" in ls else None
    elif cat == "Eurotis":
        r = RACC, False, ()
    elif cat == "Neoperl":
        r = (RUB, False, ()) if "cartuccia" in n1 else (RACC, False, ())
    elif cat == "Piana":
        if "aerator" in n1:
            r = RUB, False, ()
        elif "canotto" in n1:
            r = SCAR, True, (RUB,)
        else:
            r = RUB, True, ()                                                       # Serie «Erogazione acqua / ricambi»
    elif cat == "Geberit":
        if "per flangia" in n1 and "pluvia" not in n1:
            r = FLANGE, False, (SCAR,)
    elif cat == "Tece" and re.search(r"set conduttore", n1):                     # tubo di scarico del WC?
        r = SCAR, True, (WC,)
    if r is None:
        r = _per_parole(n1, comp)
    if r is None:
        r = NO, False, ()
    return traduci(r, NOMI)
