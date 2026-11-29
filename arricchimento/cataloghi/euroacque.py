# -*- coding: utf-8 -*-
"""Catalogo "Euroacque" (Euroacque S.r.l.: trattamento acque). 527 articoli: filtri (autopulenti Lindo, HF, Rotos, Gigant,
Cyclon, contenitori in plastica e cartucce), dosatori di polifosfati e pompette dosatrici, addolcitori, anticalcari magnetici
ed elettrofisici, kit salvacaldaia, defangatori magnetici e neutralizzatori di condensa, prodotti chimici (protettivi,
defanganti, disincrostanti, sanitizzanti), pompe dosatrici, debatterizzatori UV, osmosi e refrigeratori, test kit.

Le descrizioni sono in Title Case, piene di abbreviazioni (Add.ind.aut., Cont.pl.vuoto, Debat., Dos. Polif., Cart.microf.pp,
Liq. Antic., Ant.mod., Prot. Mod.) e di pollici scritti in piu' modi (1"1/4, 1  1/4, 11/2, 3/4-10): per questo il nomeV1 e'
scritto CODICE PER CODICE nella tabella NOMI (come Lira SPA e Bampi), solo con il testo della descrizione (abbreviazioni
sciolte, refusi corretti, ordine «tipo di prodotto … , gamma»), e gli attributi si leggono dal nome con poche regole:
  «Ø3/4"», «Ø1.1/4"F»          -> attacco (+ maschio/femmina); il «Ø» si scrive SOLO davanti agli attacchi: le misure delle
                                 cartucce («10"», «20"», «9 3/4"») e dei filtri a cui va un ricambio restano senza «Ø»
  DN65                          -> dn          · «3 vie»  -> vie       · «7 bar» -> pressione   · «90 °C» -> temperatura
  «6 W»                         -> potenza     · «5 l/min», «4 l/h» -> portata (num in m³/h)    · nero/bianco -> colore
  extra della tabella: tb = gamma/modello (tipo_base, in fondo al nomeV1 e tolta dal nomeV2), mat = materiale, fin =
  finitura, comp = compatibilita' (scritta «per …» nel nome), conf = confezione (testo uguale a quello del nome), noc = il
  colore e' di un pezzo del kit (non dell'articolo), amb = frasi di ambiguita' dell'articolo.
Abbreviazioni sciolte: Ott. ottone · Mod. modello (tolto: il modello va in fondo come gamma) · Cart. cartuccia · Cand.
candela · Ric. ricambio · Cont.pl.vuoto contenitore in plastica vuoto · F.pl. filtro in plastica · F.a./Fa filo avvolto (pagina
«Cartucce filtranti – Filo avvolto (FA)» del sito) · C.at./Cat carbone attivo (CAT) · Microf. Pp microfibra di polipropilene
(pagina «Microfibra PP») · Sed. sedimenti · Debat. debatterizzatore · Add. addolcitore · ind. industriale · aut. automatico ·
Autod./Autodis. autodisinfettante (pagine AF/7000, AF/Digit, Ekosoft: «autodisinfettanti») · Vol. volumetrico · Dos.
dosatore · Polif. polifosfati · Pompa Dos. pompa dosatrice · Liq. Antic. liquido anticongelante (pagina Artica: «ARTICA SG,
Liquido anticongelante … specifico per pannelli solari», stessa frase del catalogo) · Deossig. deossigenante · Antincr.
antincrostante · Disincr./Disinc. disincrostante · Imp. impianti · Tratt. trattamento · Liq. liquido · Ns. nostro ·
«Std 60m» standard 60 micron (pagina «Nylon lavabile»: «Filtrazione standard 60 micron») · Um/Microns micron · Lt/Lt. l ·
Kg. kg · Gr. g · gg giorno · «Imp/lt» impulsi/l · «Valvova» valvola · «Microfiltraione» microfiltrazione · «Phosfati» fosfati.
Lasciati come sono (AMBIGUE): «Ant.mod.» e «Prot. Mod.» davanti ai prodotti Euroclear XS (antincrostante? protettivo?
prodotto?), «Dis.» dei filtri FC/EL e FC/CL, «Std. 100m» della cartuccia in maglia inox (il sito dice standard 60 micron),
le misure senza unita' («40x30x22 H», «H 250», «3-5» della graniglia), «12x2 1/2» del prefiltro, «6 Lt-bar» della VMF 6/7,
«Solo» del by-pass FBX3010, «1" Dn80» dei Thermomix Mag, i pollici scritti senza simbolo (presi come le sorelle).
Le classi di pericolo (UN 1760, sodio nitrito, 8, III) restano nel nome tra parentesi, come sono scritte.
Dati del sito euroacque.it (pagine HTML di famiglia, nessun PDF): `euroacque_fonti.py`.
"""
import re

from ..comuni import F, it, numero
from . import euroacque_fonti

POLL = "Pollici scritti senza simbolo («%s»): presi come pollici, come le sorelle che scrivono il simbolo"
ANT = ("«%s» davanti al nome non e' sciolto (antincrostante? protettivo? prodotto?): tolto, il tipo e' preso dalla frase dopo il "
       "trattino («%s»)")

# (codice fornitore, nomeV1, extra)
NOMI = [
    # --- accessori e ricambi (Serie vuota) ------------------------------------------------------------------------------
    ("5680GM5V", "Rubinetto in ottone a 5 vie, Elegant5", {"tb": "Elegant5", "mat": "ottone"}),
    ("ACQUAP01", 'Valvola extra flusso Ø1" con manometro', {}),
    ("ACQUAP14", 'Valvola extra flusso Ø1.1/4" con manometro', {"amb": [POLL % "1  1/4"]}),
    ("ALGAMAG7", "Magnete di ricambio per D/Big Mag", {"comp": "D/Big Mag"}),
    ("AVVIAGAS", "Avviamento frigogasatori domestici", {}),
    ("BOCCH02", 'Kit 2 bocchettoni in PVC per Gigant 2"', {"mat": "PVC", "comp": 'Gigant 2"'}),
    ("BYPFL002", "By-pass di esclusione impianti per serie AF - AF/Digit", {"comp": "serie AF - AF/Digit"}),
    ("CADD000L", "Cartuccia per kit River Kit/River/Add/L", {"comp": "kit River Kit/River/Add/L"}),
    ("CDEM000L", "Cartuccia per kit River Kit/River/Demi/L", {"comp": "kit River Kit/River/Demi/L"}),
    ("CFP00721", 'Contenitore in plastica vuoto 1017 Ø3/4" 10", 3 pezzi (vaso, ghiera, testa)',
     {"mat": "plastica", "amb": [POLL % "3/4-10"]}),
    ("CFP00800", "Cartucce filtranti (mineralizzanti per scarico condense caldaie)", {}),
    ("CFP0A750", "Cartuccia con rigenerante ad alta solubilità", {}),
    ("CFP0N737", "Chiave per filtro in plastica 1021/N", {"comp": "filtro in plastica 1021/N"}),
    ("CFP0P716", 'Cartuccia in nylon NRL Plus 1052 9 3/4" x 1"1/4-1"1/2 (Plus), standard 60 micron', {"mat": "nylon"}),
    ("CFPSTAF2", "Staffa per filtro economico", {}),
    ("CH000001", "Chiave per apertura filtri", {}),
    ("CH000002", "Chiave di apertura per filtri/dosatori Nanohot/Nanohotmag/Nanobrass/Nanobrassmag/D/Blu/Nanofa",
     {"comp": "filtri/dosatori Nanohot/Nanohotmag/Nanobrass/Nanobrassmag/D/Blu/Nanofa"}),
    ("CRIST001", "Cristalli di ricambio, confezione da 1 kg", {"conf": ("confezione da 1 kg", 1, "kg")}),
    ("CRIST025", "Cristalli di ricambio, confezione da 25 kg", {"conf": ("confezione da 25 kg", 25, "kg")}),
    ("CRISTSFS", "Cristalli di ricambio, barattolo con 7 ricariche per «Solo» (0,5 kg), Euro/Siliphos",
     {"tb": "Euro/Siliphos", "conf": ("barattolo con 7 ricariche", 7, "pz"),
      "amb": ["«(0,5 kg)»: peso di ogni ricarica o del barattolo? Nessun peso, lasciato nel nome"]}),
    ("E2521705", "Rubinetto collo di cigno per Spring/River", {"comp": "Spring/River"}),
    ("EUCARLI2", 'Filtro in line a carbone 2.1/2" x 12" Ø1/4"', {}),
    ("EURM100G", "Membrana per osmosi 100 GPD", {}),
    ("EURM250G", "Kit 2 membrane per osmosi 250 GPD", {}),
    ("EUROL403", "Lampada per 403", {"comp": "403"}),
    ("EUROL405", "Lampada per 405", {"comp": "405"}),
    ("EUROL412", "Lampada per 412", {"comp": "412"}),
    ("EUROLINV", 'Lancia d\'iniezione Ø1/2" pulibile, Iniett/PVL', {"tb": "Iniett/PVL"}),
    ("EUROS450", 'Debatterizzatore Euros LCD 450/75 Ø1"', {"tb": "Euros LCD"}),
    ("EUROSTK2", "Staffa per fissaggio frontale pompa serie K", {"comp": "pompa serie K"}),
    ("EUSCMB11", "Filtro a baionetta sedimenti + carboni, post 2011", {}),
    ("EUSEDLI2", "Prefiltro in line sedimenti 12x2 1/2", {"amb": ["«12x2 1/2» senza unita' (12\" x 2.1/2\" come il filtro "
                                                               "EUCARLI2?): nessun attributo, lasciato nel nome"]}),
    ("EUSEFLSD", "Sensore di flusso con LED + staffa di fissaggio", {}),
    ("FBX3010", "By-pass di esclusione impianto Solo, Mini", {"tb": "Mini", "amb": [
        "«Solo»: il dosatore Solo o «solo per il modello Mini»? Lasciato nel nome, nessuna compatibilita'"]}),
    ("FLAND50", "Kit flange in PVC per Gigant DN50", {"mat": "PVC", "comp": "Gigant"}),
    ("FLAND80", "Kit flange in PVC per Gigant DN80", {"mat": "PVC", "comp": "Gigant"}),
    ("KITANALISI", "Kit analisi pH, conduttivimetro, durezza, ferro, cloro totale, manganese, ammoniaca, nitrati, nitriti, "
                   "XS Total Bio, fosfati, Euro Oxy", {}),
    ("NEUTRO1K", "Ricarica per Minineutro", {"comp": "Minineutro"}),
    ("NEUTRO2K", "Multiricarica per Minineutro", {"comp": "Minineutro"}),
    ("NEUTRO5K", "Kit ricambio per Neutral Compact", {"comp": "Neutral Compact"}),
    ("NEUTRORI", "Kit ricambio per Neutral Box Man", {"comp": "Neutral Box Man"}),
    ("NEV18008", "Bombola CO2 usa e getta 600 g", {}),
    ("NEVI8040", "Bombola CO2 ricaricabile da 4 kg in acciaio", {"mat": "acciaio"}),
    ("NEVI8042", "Bombola ricaricabile da 2000 cc", {}),
    ("PDMP0609", "Euro MP 6/9 autospurgo", {"amb": ["Tipo di prodotto non scritto («Euro MP 6/9 Autospurgo»: pompa dosatrice "
                                                    "come la KMS 15/3 «autospurgo»?): nome lasciato com'e'"]}),
    ("PDRC0027", "Kit collegamento 2 pompe 1 contatore", {}),
    ("PRODCLO2", 'Produttore di cloro (da 125 a 325 l), attacchi tubo PE Ø1/2"', {}),
    ("PRODCLOR", 'Produttore di cloro (fino al DA/CG/100), attacchi tubo PE Ø3/8"', {}),
    ("RARGENTM", "Filtro sottolavello (argento) 5 l/min, River/Argento/M", {"tb": "River/Argento/M"}),
    ("RARTESTAP", 'Testa "S" ST/MR Neu. att. 10 mm, box 6', {"amb": [
        "«Testa \"S\" St/mr Neu.att.10mm Box6»: sigle non spiegate (ST/MR, Neu., att.): nome lasciato com'e', nessun attributo"],
        "nodim": True}),
    ("RESINOVA", "Prodotto per lavaggio resine, confezione da 10 l (UN 1789, acido cloridrico, 8, II)",
     {"conf": ("confezione da 10 l", 10, "l")}),
    ("RUBER002", "Rubinetto optional in ottone cromato a 1 via", {"mat": "ottone", "fin": "cromato"}),
    ("SARCIN10", 'By-pass di miscelazione Ø1" + kit durezza Eco, By-pass AF7VT', {"tb": "By-pass AF7VT"}),
    ("SARCIN2M", 'By-pass di miscelazione per serie industriale Ø1.1/4" Mix + kit °fr Eco', {}),
    ("SARCIN4", 'Saracinesca multifunzione Ø2" completa', {}),
    ("TIMERWA1", "Timerwash automatismo variabile con elettrovalvola", {}),
    ("TIMERWADP", "Timerwash D/Pressur", {}),
    ("TIMERWAS2", "Timerwash con elettrovalvola", {}),
    # --- 001 Filtri -------------------------------------------------------------------------------------------------------
    ("CAND0012", "Candela per Nanofiltro/A - Nano/Brass/S", {"comp": "Nanofiltro/A - Nano/Brass/S"}),
    ("CANDC0H12", "Cartuccia Compact Evo - T3 By-pass", {}),
    ("CANDINHF", "Cartuccia HF ruotabile 60 micron", {}),
    ("CANFAI06", 'Candele di ricambio per filtri FC/RI inox, FC/EL 2" - FC/DB 1"1/2', {"comp": 'filtri FC/RI inox'}),
    ("CARB0016", "Carboni attivi vegetali di ricambio", {}),
    ("CART892P", 'Cartuccia di post filtrazione 20", ricambio per Goodrain / microfibra 20" - 10 micron', {}),
    ("CARTPP01", 'Cartuccia a microfibra in polipropilene, PP/1 10", 1 micron', {"mat": "polipropilene"}),
    ("CARTPP05", 'Cartuccia a microfibra in polipropilene, PP/5 10", 5 micron', {"mat": "polipropilene"}),
    ("CARTPP10", 'Cartuccia filtrante a microfibra in polipropilene, PP/10 9 3/4", 10 micron', {"mat": "polipropilene"}),
    ("CARTPP16", 'Cartuccia a microfibra in polipropilene 10", 50 micron', {"mat": "polipropilene"}),
    ("CARTPP1P", 'Cartuccia a microfibra in polipropilene 20", 1 micron', {"mat": "polipropilene"}),
    ("CARTPP26", 'Cartuccia a microfibra in polipropilene 20", 50 micron', {"mat": "polipropilene"}),
    ("CARTPP2P", 'Cartuccia a microfibra in polipropilene 20", 5 micron', {"mat": "polipropilene"}),
    ("CFP00712", 'Candele di ricambio a filo avvolto (FA) 1057 5"', {}),
    ("CFP00713", 'Candela a filo avvolto (FA) 1056 10", 50 micron', {}),
    ("CFP00715", 'Candela in nylon NRL 1200 5"', {"mat": "nylon"}),
    ("CFP00716", 'Candela in nylon NRL 1052 10"', {"mat": "nylon"}),
    ("CFP00717", 'Candela a filo avvolto (FA) 1086 7"', {}),
    ("CFP00718", 'Candela a carbone attivo (CAT) 1300 10"', {}),
    ("CFP0071B", 'Cartuccia a filo avvolto (FA) 2056 20" - 3/4-1, 50m', {"amb": [
        "«50m»: 50 micron come la candela FA 1056 «50 Micron»? Lasciato nel nome"]}),
    ("CFP00720", 'Candela in nylon NRL 1090 7"', {"mat": "nylon"}),
    ("CFP00722", 'Contenitore in plastica vuoto 1018 Ø1" 10", 3 pezzi', {"mat": "plastica", "amb": [POLL % "1\"-10"]}),
    ("CFP00725N", 'Contenitore in plastica vuoto 1002 Ø1/2" 5", 3 pezzi, attacco a squadra, New',
     {"mat": "plastica", "amb": [POLL % "1/2\"-5"]}),
    ("CFP00726", 'Contenitore in plastica vuoto 1033 Ø1" 7", 3 pezzi', {"mat": "plastica"}),
    ("CFP00729", 'Contenitore in plastica vuoto 1029 Ø3/4" 7", 3 pezzi', {"mat": "plastica", "amb": [POLL % "3/4\"-7"]}),
    ("CFP0072B", 'Candela in nylon NRL 2052 20" x 3/4-1', {"mat": "nylon"}),
    ("CFP0072D", 'Candela in nylon NRL 2052 Plus 20" x 1"1/4 - 1"1/2, Plus', {"mat": "nylon"}),
    ("CFP00739N", 'Chiave per filtro in plastica 1020 5" Mini - New', {"comp": 'filtro in plastica 1020 5" Mini'}),
    ("CFP00746", 'Cartuccia filtrante inox 10"', {"mat": "inox"}),
    ("CFP00818", 'Candela a carbone attivo (CAT) 2600 20"', {}),
    ("CFP00821", 'Contenitore in plastica vuoto 2017 Ø3/4" 20", 3 pezzi', {"mat": "plastica", "amb": [POLL % "3/4\"-20"]}),
    ("CFP00822", 'Contenitore in plastica vuoto Ø1" 20", 3 pezzi', {"mat": "plastica", "amb": [POLL % "1  -20"]}),
    ("CFP00CRI", 'Cartucce anticalcare Crystal 10"', {"tb": "Crystal"}),
    ("CFP01110", 'Contenitore in plastica vuoto 2010 Ø1.1/4" 10", 3 pezzi', {"mat": "plastica"}),
    ("CFP11202", 'Contenitore vuoto 2020 Plus Ø1.1/4" 20", 3 pezzi', {}),
    ("CFP11203", 'Contenitore vuoto 2022 Plus Ø1.1/2" 20", 3 pezzi', {}),
    ("CFP51000", 'Contenitore vuoto Ø1/2" 5", 3 pezzi, 3 vie', {}),
    ("CFPAR712", 'Cartuccia filtrante antimicrobica 5" argento Mini', {"noc": True}),
    ("CFPAR713", 'Cartuccia filtrante antimicrobica 10" argento', {"noc": True}),
    ("CFPAR71B", 'Cartuccia filtrante antimicrobica 20" argento', {"noc": True}),
    ("CFPBK718", "Cartucce filtranti Carbon Block 1300", {"tb": "Carbon Block"}),
    ("CFPBK818", "Cartucce filtranti Carbon Block 2600", {"tb": "Carbon Block"}),
    ("CFPDEM10", 'Cartucce filtro d\'acqua a resine Demin 1500 Min 10"', {"tb": "Demin"}),
    ("CFPIN719", 'Cartuccia in maglia inox 1200 Inox/NL 5"', {}),
    ("CFPIN746", 'Cartuccia in maglia inox 1085 Inox/NL 10", standard 100m', {"amb": [
        "«Std. 100m»: 100 micron? La pagina «Cartucce filtranti – Maglia inox» del sito dice «Filtrazione standard 60 micron»: "
        "lasciato nel nome, nessun valore"]}),
    ("CHIAU030", "Chiarificatore automatico Chiar 30", {"tb": "Chiar"}),
    ("CHIAU050", "Chiarificatore automatico Chiar 50", {"tb": "Chiar"}),
    ("CHIAU100", "Chiarificatore automatico Chiar 100", {"tb": "Chiar"}),
    ("CHIAU150", "Chiarificatore automatico Chiar 150", {"tb": "Chiar"}),
    ("CLICK002G", "Vaso dosatore Click", {"tb": "Click"}),
    ("CYCL0000", 'Filtro a sabbia idrociclone Ø1", Cyclon', {"tb": "Cyclon"}),
    ("CYCL0001", 'Filtro a sabbia idrociclone Ø1.1/2", Cyclon', {"tb": "Cyclon"}),
    ("CYCL0002", 'Filtro a sabbia idrociclone con serbatoio Ø2", Cyclon', {"tb": "Cyclon"}),
    ("CYCL0003", 'Filtro a sabbia idrociclone con serbatoio Ø3", Cyclon', {"tb": "Cyclon"}),
    ("CYCL000A", 'Filtro a sabbia idrociclone Ø3/4", Cyclon', {"tb": "Cyclon"}),
    ("CYCL00F4", "Filtro a sabbia idrociclone con serbatoio DN100, Cyclon", {"tb": "Cyclon"}),
    ("DEARS2GFH", "Dearsenificatore automatico Dears GFH 40", {"tb": "Dears GFH"}),
    ("DEARS3GFH", "Dearsenificatore automatico Dears GFH 50", {"tb": "Dears GFH"}),
    ("DEARS4GFH", "Dearsenificatore automatico Dears GFH 80", {"tb": "Dears GFH"}),
    ("DEARS5GFH", "Dearsenificatore automatico Dears GFH 100", {"tb": "Dears GFH"}),
    ("DECAU020", "Decloratore automatico Declor 20", {"tb": "Declor"}),
    ("DECAU030", "Decloratore automatico Declor 30", {"tb": "Declor"}),
    ("DECAU050", "Decloratore automatico Declor 50", {"tb": "Declor"}),
    ("DECAU080", "Decloratore automatico Declor 80", {"tb": "Declor"}),
    ("DECAU150", "Decloratore automatico Declor 150", {"tb": "Declor"}),
    ("DEFA001P", "Vaso defangatore GTS/Click Mini", {}),
    ("DEFAU030P", "Deferrizzatore automatico Def Piro 30", {"tb": "Def Piro"}),
    ("DEFAU050P", "Deferrizzatore automatico Def Piro 50", {"tb": "Def Piro"}),
    ("DEFAU080P", "Deferrizzatore automatico Def Piro 80", {"tb": "Def Piro"}),
    ("DEFAU150P", "Deferrizzatore automatico Def Piro 150", {"tb": "Def Piro"}),
    ("DX251150", 'Contenitore vuoto Duplex 10" Ø3/4"', {"tb": "Duplex"}),
    ("DX251151", 'Contenitore vuoto Duplex 10" Ø1"', {"tb": "Duplex"}),
    ("ECO0000A", 'Filtro Ecofiltro Ø3/4"', {"tb": "Ecofiltro"}),
    ("ECO0000B", 'Filtro Ecofiltro Ø1"', {"tb": "Ecofiltro"}),
    ("FCBLAX10", 'Filtro Dis. inox Ø2" con cartuccia inox, FC/EL', {"tb": "FC/EL", "amb": [
        "«Dis.» non sciolto (dissabbiatore?): lasciato nel nome; nessun materiale (inox sia il filtro sia la cartuccia?)"]}),
    ("FCBLAXX8", 'Filtro Dis. inox Ø1" con cartuccia inox, FC/CL', {"tb": "FC/CL", "amb": [
        "«Dis.» non sciolto (dissabbiatore?): lasciato nel nome; nessun materiale (inox sia il filtro sia la cartuccia?)"]}),
    ("FIL1603C", "Vaso filtro HF", {}),
    ("FIL1604B", "Vaso dosatore HD", {}),
    ("GIGANT02", 'Filtro autopulente a elica Ø2", Gigant', {"tb": "Gigant"}),
    ("GIGANT03", 'Filtro autopulente a elica Ø3", Gigant', {"tb": "Gigant"}),
    ("GIGANT65", "Filtro autopulente a elica DN65, Gigant", {"tb": "Gigant"}),
    ("GIGCAR02", 'Cartuccia inox per filtro Gigant 2" - DN65, 100 micron', {"nodn": True, "mat": "inox", "comp": 'filtro Gigant 2" - DN65'}),
    ("GIGCAR03", 'Cartuccia inox per filtro Gigant 3", 100 micron', {"mat": "inox", "comp": 'filtro Gigant 3"'}),
    ("GIGCAR03-200", 'Cartuccia Gigant 3", 200 micron', {}),
    ("GIGCAR03-500", 'Cartuccia Gigant 3", 500 micron', {}),
    ("GR000001", 'Kit trattamento acque piovane 10", Goodrain', {"tb": "Goodrain"}),
    ("GRQU0035", "Graniglia di quarzo 3-5", {"amb": ["«3-5» senza unita' (granulometria in mm?): lasciato nel nome"]}),
    ("HF000001", 'Filtro ruotabile autopulente semiautomatico Ø1", HF', {"tb": "HF"}),
    ("HF000014", 'Filtro ruotabile autopulente semiautomatico Ø1.1/4", HF', {"tb": "HF"}),
    ("HF000034", 'Filtro ruotabile autopulente semiautomatico Ø3/4", HF', {"tb": "HF"}),
    ("LINDO001", 'Candela inox di ricambio per filtro Lindo/A 3/4"', {"mat": "inox", "comp": 'filtro Lindo/A 3/4"'}),
    ("LINDO002", 'Candela inox di ricambio per filtro Lindo/B 1"', {"mat": "inox", "comp": 'filtro Lindo/B 1"'}),
    ("LINDO004", 'Cartucce di ricambio Lindo 1"1/4 - 1"1/2 (pre 2013)', {}),
    ("LINDO00A", 'Filtro a turbina Ø3/4", Lindo/A', {"tb": "Lindo/A"}),
    ("LINDO00B", 'Filtro a turbina Ø1", Lindo/B', {"tb": "Lindo/B"}),
    ("LINDONU4", 'Cartuccia inox per Lindo/DN 1"1/2 e Lindo/CN 1"1/4 (post 2014)',
     {"mat": "inox", "comp": 'Lindo/DN 1"1/2 e Lindo/CN 1"1/4'}),
    ("LINDONU5", 'Cartuccia inox per Lindo/EN 2"', {"mat": "inox", "comp": 'Lindo/EN 2"'}),
    ("LINDONU6", "Cartuccia inox per Lindo DN65/80", {"mat": "inox", "comp": "Lindo DN65/80"}),
    ("LINDONUC", 'Filtro a turbina Ø1.1/4", Lindo/CN', {"tb": "Lindo/CN"}),
    ("LINDONUD", 'Filtro a turbina Ø1.1/2", Lindo/DN', {"tb": "Lindo/DN"}),
    ("LINDONUE", 'Filtro a turbina Ø2", Lindo/EN', {"tb": "Lindo/EN"}),
    ("LINDONUF", "Filtro a turbina DN65, Lindo", {"tb": "Lindo"}),
    ("LINDONUG", "Filtro a turbina DN80, Lindo", {"tb": "Lindo"}),
    ("LINDONUH", "Filtro a turbina DN100, Lindo", {"tb": "Lindo"}),
    ("NANOBS34", 'Filtro in ottone per sanitario Ø3/4"-1", 100 micron, Nano/Brass/S', {"tb": "Nano/Brass/S", "mat": "ottone", "att": ('3/4" - 1"', 0.75)}),
    ("NANOFA12", 'Mini filtro autopulente con scarico Ø1/2", Nanofiltro', {"tb": "Nanofiltro"}),
    ("NANOFA34", 'Mini filtro autopulente con scarico Ø3/4", Nanofiltro', {"tb": "Nanofiltro"}),
    ("RESCA025", "Resina cationica per addolcitori, Eurores/CA", {"tb": "Eurores/CA"}),
    ("RESCFA25", "Resina cationica calcio-ferro, Eurores/CFA", {"tb": "Eurores/CFA"}),
    ("RESDEM25", "Resine a letto misto per demi, Eurores/Demi", {"tb": "Eurores/Demi"}),
    ("ROT00001", 'Candela di ricambio per Rotos 3/4" 1" + cappellotti e OR', {"comp": 'Rotos 3/4" 1"'}),
    ("ROT0000A", 'Filtro Rotos Ø3/4"', {"tb": "Rotos"}),
    ("ROT0000B", 'Filtro Rotos Ø1"', {"tb": "Rotos"}),
    ("TIMERWAB", "Valvola di scarico automatica con timer integrato", {}),
    ("WF000HOT", "Vaso per Nanofiltro Hot 90 °C - Nanoevo Mag - T4 By-pass", {}),
    ("WF000NT2", 'Vaso per filtri Nano/Filtro 1/2" - 3/4" aperto', {}),
    ("WF00IHOTN", "Vaso per RS", {"comp": "RS"}),
    ("WF00NTD", "Vaso dosatore D2/D3 tipo nuovo chiuso", {}),
    ("WF00SHOP", "Vaso Compact Evo - T3 By-pass", {}),
    ("WRFE0003", 'Vaso filtro in plastica 3 pezzi 10" (pre 2023)', {"mat": "plastica"}),
    ("WVC000T1", 'Vaso condizionatore / FC/RI 1/2" (pre 2015) senza sede 1/2"', {}),
    ("WVF000T3", 'Vaso filtro Lindo 1" con sede O-ring', {}),
    ("WVF000T5", "Vaso di ricambio FC/RI/Q", {}),
    ("WVF00NT1", "Vaso filtri Rotos/Ecofiltro", {}),
    ("WVLINDTC", "Vaso di ricambio per Lindo/C/D (versione 2013) 1.1/4-1.1/2", {"comp": "Lindo/C/D"}),
    ("WWDDB001", 'Vaso per dosatore D/Blu - Cond/A V. 2015 - 1/2"', {}),
    ("WWDV0001", "Vaso per DX - DT - DH - DL By-pass", {"comp": "DX - DT - DH - DL By-pass"}),
    ("YDRONET3C", "Cartuccia in rete lavabile 50 micron, Ydronet3 Cart FPT", {"tb": "Ydronet3 Cart FPT"}),
    # --- 001 Kit salvacaldaia -------------------------------------------------------------------------------------------
    ("KITBR003", "Kit Breccia", {}),
    ("KITCOBRA", "Kit composto da filtro defangatore magnetico Hippo nero e pompa dosatrice Cobra/R (inclusa prima ricarica)",
     {"noc": True}),
    ("KITDS002", "Kit defangatore + dosatore bianco", {}),
    ("KITDUOV1", "Kit salvacaldaia composto da defangatore Hippo bianco + dosatore Click", {"noc": True}),
    ("KITDUOV2", "Kit salvacaldaia composto da dosatore Slim e defangatore Hippo", {}),
    ("KITDUPFL1", "Kit No Scarico Flash", {}),
    ("KITDUPLHR", "Kit salvacaldaia composto da filtro defangatore HR e protettivo XS Flash Duplex", {}),
    ("KITSALV1", "Kit salvacaldaia: defangatore filtro + dosatore + neutralizzatore", {}),
    ("KITSALV2", "Kit salvacaldaia: defangatore filtro multi-installazione + dosatore + neutralizzatore", {}),
    ("KITSALV4", "Kit salvacaldaia: defangatore filtro + dosatore + filmante universale", {}),
    ("KITSALXS", "Kit salvacaldaia: defangatore filtro multi-installazione + dosatore + filmante universale", {}),
    ("KITSOLO2", "Kit Solo", {}),
    ("KITTH150", "Kit 2 prodotti Lava & Proteggi per impianti ad alta e bassa temperatura fino a 150 l", {}),
    ("KITTITAN", "Kit salvacaldaia composto da defangatore Hippo Stop ottone e dosatore Slim", {}),
    # --- 010 Condizionanti impianti termici --------------------------------------------------------------------------------
    ("ARTICP10", "Liquido anticongelante biocida battericida per pompe di calore (da diluire), confezione da 10 kg, Artica Pump",
     {"tb": "Artica Pump", "conf": ("confezione da 10 kg", 10, "kg")}),
    ("ARTICSG2", "Liquido anticongelante specifico per pannelli solari SG 92HFL, confezione da 10 kg (pronto us",
     {"conf": ("confezione da 10 kg", 10, "kg"), "amb": [
         "Descrizione troncata «(pronto us»: lasciata cosi'; la pagina Artica del sito chiama «Artica SG» il liquido per "
         "pannelli solari da diluire e «Artica-20» quello pronto all'uso: nessuna gamma"]}),
    ("ECODX500", "2 in uno protettivo + defangante & no scarico, sacchetto da 500 ml 100% riciclabile",
     {"conf": ("sacchetto da 500 ml", 0.5, "l")}),
    ("ECOES500", "Defangante/risanante rapido, sacchetto da 500 ml 100% riciclabile",
     {"conf": ("sacchetto da 500 ml", 0.5, "l")}),
    ("ECOTB500", "Protettivo filmante universale, sacchetto da 500 ml 100% riciclabile",
     {"conf": ("sacchetto da 500 ml", 0.5, "l")}),
    ("ECSXD001", "Detergente/decapante, confezione da 1 l, Euroclear XS/Dec Bio",
     {"tb": "Euroclear XS/Dec Bio", "conf": ("confezione da 1 l", 1, "l")}),
    ("ECXS2025", "Protettivo, confezione da 25 l (UN 1760, sodio nitrito, 8, III), Euroclear XS2",
     {"tb": "Euroclear XS2", "conf": ("confezione da 25 l", 25, "l")}),
    ("ECXS2112", "Protettivo, confezione da 1 l (UN 1760, sodio nitrito, 8, III), Euroclear XS2",
     {"tb": "Euroclear XS2", "conf": ("confezione da 1 l", 1, "l")}),
    ("ECXS2200", "Protettivo, confezione da 10 l (UN 1760, sodio nitrito, 8, III), Euroclear XS2",
     {"tb": "Euroclear XS2", "conf": ("confezione da 10 l", 10, "l")}),
    ("ECXSBX01", "Sanitizzante biocida universale, confezione da 1 l, Euroclear XS/Biox",
     {"tb": "Euroclear XS/Biox", "conf": ("confezione da 1 l", 1, "l")}),
    ("ECXSBX05", "Sanitizzante biocida universale, confezione da 5 l, Euroclear XS/Biox",
     {"tb": "Euroclear XS/Biox", "conf": ("confezione da 5 l", 5, "l")}),
    ("ECXSD010", "Detergente/decapante, confezione da 10 l, XS/Dec Bio",
     {"tb": "XS/Dec Bio", "conf": ("confezione da 10 l", 10, "l"), "amb": [ANT % ("Prot. Mod.", "Detergente/decapante")]}),
    ("ECXSD025", "Detergente/decapante, confezione da 25 l, XS/Dec Bio",
     {"tb": "XS/Dec Bio", "conf": ("confezione da 25 l", 25, "l"), "amb": [ANT % ("Prot. Mod.", "Detergente/decapante")]}),
    ("ECXST001", "Protettivo universale filmante bio, confezione da 1 l, Euroclear XS Total Bio",
     {"tb": "Euroclear XS Total Bio", "conf": ("confezione da 1 l", 1, "l"),
      "amb": [ANT % ("Ant.mod.", "Protettivo univ. filmante bio")]}),
    ("ECXST010", "Protettivo universale filmante bio, confezione da 10 l, Euroclear XS Total Bio",
     {"tb": "Euroclear XS Total Bio", "conf": ("confezione da 10 l", 10, "l"),
      "amb": [ANT % ("Ant.mod.", "Protettivo univ. filmante bio")]}),
    ("ECXSTB25", "Protettivo universale filmante bio, confezione da 25 l, Euroclear XS Total Bio",
     {"tb": "Euroclear XS Total Bio", "conf": ("confezione da 25 l", 25, "l"),
      "amb": [ANT % ("Ant.mod.", "Protettivo univ. filmante bio")]}),
    ("EST0135", "Autosigillante per perdite fino a 35 l/giorno, confezione da 1 l, Eurostop SP35",
     {"tb": "Eurostop SP35", "conf": ("confezione da 1 l", 1, "l")}),
    ("EST0435", "Autosigillante per perdite fino a 400 l/giorno, confezione da 1 l, Eurostop SP400",
     {"tb": "Eurostop SP400", "conf": ("confezione da 1 l", 1, "l")}),
    ("EUROPR25", "Defangante-risanante non acido per impianti vecchi, confezione da 25 l, XS Fanghi",
     {"tb": "XS Fanghi", "conf": ("confezione da 25 l", 25, "l")}),
    ("EUROPRIO", "Defangante-risanante non acido per impianti vecchi, confezione da 10 l, XS Fanghi",
     {"tb": "XS Fanghi", "conf": ("confezione da 10 l", 10, "l")}),
    ("EUROPRO1", "Defangante-risanante non acido per impianti vecchi, confezione da 1 l, XS Fanghi",
     {"tb": "XS Fanghi", "conf": ("confezione da 1 l", 1, "l")}),
    ("EUROSP01", "Defangante-risanante, confezione da 1 l, Eurospeed", {"tb": "Eurospeed", "conf": ("confezione da 1 l", 1, "l")}),
    ("EUROSP10", "Defangante-risanante, confezione da 10 l, Eurospeed",
     {"tb": "Eurospeed", "conf": ("confezione da 10 l", 10, "l")}),
    ("EUROSP25", "Defangante-risanante, confezione da 25 l, Eurospeed",
     {"tb": "Eurospeed", "conf": ("confezione da 25 l", 25, "l")}),
    ("EUROSS10", "Detergente, confezione da 10 l, Eurospeed Solar",
     {"tb": "Eurospeed Solar", "conf": ("confezione da 10 l", 10, "l")}),
    ("EUROSS25", "Detergente, confezione da 25 l, Eurospeed Solar",
     {"tb": "Eurospeed Solar", "conf": ("confezione da 25 l", 25, "l")}),
    ("FLASHDX3", "Filmante + risanante rapido, bomboletta spray con adattatore da 300 ml (BOV), (UN 1950, aerosol, 2, N/A), "
                 "Duplex Flash", {"tb": "Duplex Flash", "conf": ("bomboletta spray con adattatore da 300 ml (BOV)", 0.3, "l")}),
    ("FLASHES3", "Defangante + risanante rapido, bomboletta spray con adattatore da 300 ml (BOV), (UN 1950, aerosol, 2, N/A), "
                 "Eurospeed Flash", {"tb": "Eurospeed Flash", "conf": ("bomboletta spray con adattatore da 300 ml (BOV)", 0.3, "l")}),
    ("FLASHTB3", "Protettivo filmante universale, bomboletta spray con adattatore da 300 ml (BOV), (UN 1950, aerosol, 2, N/A), "
                 "Total Bio Flash", {"tb": "Total Bio Flash", "conf": ("bomboletta spray con adattatore da 300 ml (BOV)", 0.3, "l")}),
    ("XSDULP01", "Risanante e filmante, confezione da 1 l, XS Duplex", {"tb": "XS Duplex", "conf": ("confezione da 1 l", 1, "l")}),
    ("XSDULP10", "Risanante e filmante, confezione da 10 l, XS Duplex",
     {"tb": "XS Duplex", "conf": ("confezione da 10 l", 10, "l")}),
    ("XSDULP25", "Risanante e filmante, confezione da 25 l, XS Duplex",
     {"tb": "XS Duplex", "conf": ("confezione da 25 l", 25, "l")}),
    ("XSHP0001", "Protettivo speciale per pompe di calore, confezione da 1 l, XS HP",
     {"tb": "XS HP", "conf": ("confezione da 1 l", 1, "l")}),
    ("XSHP0010", "Protettivo speciale per pompe di calore, confezione da 10 l, XS HP",
     {"tb": "XS HP", "conf": ("confezione da 10 l", 10, "l")}),
    ("XSHP0025", "Protettivo speciale per pompe di calore, confezione da 25 l, XS HP",
     {"tb": "XS HP", "conf": ("confezione da 25 l", 25, "l")}),
    # --- 010 Dosatori -----------------------------------------------------------------------------------------------------
    ("BIOPHOSJ", "Assieme di dosatore con filtro, Biophos Junior Alarm", {"tb": "Biophos Junior Alarm"}),
    ("CARTSOLO", "Cartucce di ricambio Solo (coppia)", {}),
    ("CLICK001", "Dosatore con by-pass automatico, Click Bypass", {"tb": "Click Bypass"}),
    ("COBRA00D", "Mini pompa dosatrice con sistema rapido di ricarica prodotto, Cobra/D", {"tb": "Cobra/D"}),
    ("COBRA00R", "Mini pompa dosatrice con sistema rapido di ricarica prodotto, Cobra/R", {"tb": "Cobra/R"}),
    ("COBRA00S", "Mini pompa dosatrice con sistema rapido di ricarica prodotto, Cobra/S", {"tb": "Cobra/S"}),
    ("COBRA34R", 'Mini pompa dosatrice con sistema rapido di ricarica prodotto Ø3/4", Cobra/R', {"tb": "Cobra/R"}),
    ("CONDB002", 'Condizionatore a cristalli Ø3/4", Cond/B', {"tb": "Cond/B"}),
    ("CONDC004", 'Condizionatore a cristalli Ø1", Cond/C', {"tb": "Cond/C"}),
    ("CONDPL3V", 'Dosatore di polifosfati a cristalli in plastica a 3 vie Ø1/2", Cond/PL 3V',
     {"tb": "Cond/PL 3V", "mat": "plastica"}),
    ("CONDSIL1", 'Dosatore di silicofosfati a sfere 3 vie Ø1/2"', {}),
    ("D000000H", 'Dosatore By-pass Ø1/2", DH', {"tb": "DH"}),
    ("D000000T", 'Dosatore By-pass Ø1/2" con codolo, DT', {"tb": "DT"}),
    ("D000000X", 'Dosatore By-pass Ø1/2", DX', {"tb": "DX"}),
    ("D2000002", 'Dosatore Ø3/4", D2', {"tb": "D2"}),
    ("D3000003", 'Dosatore Ø1", D3', {"tb": "D3"}),
    ("DBLUB00D", 'Dosatore By-pass Ø1/2" per spazi limitati, D/Blu/D', {"tb": "D/Blu/D"}),
    ("DBLUB00R", 'Dosatore By-pass Ø1/2" ruotabile 90° con codoli, D/Blu/R', {"tb": "D/Blu/R"}),
    ("DBLUB00S", 'Dosatore Ø1/2" ruotabile 90° con codoli, D/Blu/S', {"tb": "D/Blu/S"}),
    ("DOSELLA0", "Dosella - il salvalavatrice", {}),
    ("ESIL1801", "Eurosil 18/1 Dos, confezione da 1 kg", {"tb": "Eurosil 18/1 Dos", "conf": ("confezione da 1 kg", 1, "kg")}),
    ("ESILRA04", "Ricariche Eurosil-Rapid da 250 g, scatola da 4", {"tb": "Eurosil-Rapid", "conf": ("scatola da 4", 4, "pz")}),
    ("HD000001", 'Dosatore HD ruotabile Ø1", HD', {"tb": "HD"}),
    ("HD000014", 'Dosatore HD ruotabile Ø1.1/4", HD', {"tb": "HD"}),
    ("HD000034", 'Dosatore HD ruotabile Ø3/4", HD', {"tb": "HD"}),
    ("POLPHORA", "Polifosrapid, scatola da 5 pezzi", {"tb": "Polifosrapid", "conf": ("scatola da 5 pezzi", 5, "pz")}),
    ("POLPHORAO", "Polifosrapid blister (modello vecchio)", {"tb": "Polifosrapid"}),
    ("POLVRIBU", "Polifosfato in bustine monodose da 80 g cad., confezione da 12 bustine", {"conf": ("confezione da 12 bustine", 12, "pz")}),
    ("POLVRIC4", "Polvere di ricambio per dosatori, confezione da 1 kg", {"conf": ("confezione da 1 kg", 1, "kg")}),
    ("POLVRICA", "Polvere di ricambio, confezione da 25 kg", {"conf": ("confezione da 25 kg", 25, "kg")}),
    ("SLIM0001", "Dosatore By-pass, Slim", {"tb": "Slim"}),
    ("SMART00D", 'Pompetta idrodinamica Ø1/2", Smart/D', {"tb": "Smart/D"}),
    ("SMART00R", 'Pompetta idrodinamica Ø1/2", Smart/R', {"tb": "Smart/R"}),
    ("SMART00S", 'Mini pompa dosatrice idromeccanica Ø1/2", Smart/S Evo', {"tb": "Smart/S Evo"}),
    ("SOLODOS1", "Dosatore + filtro a squadra con by-pass", {}),
    ("SOLODOSE", "Dosatore + filtro a squadra con by-pass senza valvola di non ritorno", {}),
    ("YDRONETC", "Cartuccia di silicofosfato alimentare, Ydronetcart", {"tb": "Ydronetcart"}),
    ("YDRONETD", "Apparecchio per dosaggio fosfati, Ydronetdos", {"tb": "Ydronetdos"}),
    # --- 020 Condizionanti per impianti idrici -----------------------------------------------------------------------------
    ("ALGOL110L", "Algol 110L per controllo legionella, confezione da 25 kg (UN 1760, 8, III)",
     {"conf": ("confezione da 25 kg", 25, "kg")}),
    ("ESIL0525", "Anticorrosivo antincrostante, confezione da 25 kg, Eurosil 5/25",
     {"tb": "Eurosil 5/25", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EUAGSU18", "Euro Oxy 18 AG, confezione da 25 kg", {"tb": "Euro Oxy 18 AG", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EURO0045", "Deossigenante, confezione da 25 kg, Euro 45", {"tb": "Euro 45", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EURO0050", "Deossigenante, confezione da 25 kg, Euro 50", {"tb": "Euro 50", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EURO0080", "Antincrostante, confezione da 25 kg, Euro 80", {"tb": "Euro 80", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EUROAGSU", "Euro Oxy 50 AG Super, confezione da 25 kg",
     {"tb": "Euro Oxy 50 AG Super", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("EUROSILISAN", "Inibitore al silicato in tanica da 25 kg, Eurosilisan TSI 150",
     {"tb": "Eurosilisan TSI 150", "conf": ("tanica da 25 kg", 25, "kg")}),
    ("EUROUMID", "Trattamento disinfettante anticorrosivo per impianti di umidificazione post climatico, Euroumidis",
     {"tb": "Euroumidis"}),   # «Tratt.disinf.antico»: la pagina Euro Umidis dice «trattamento sanificante anticorrosivo»
    ("FOSFISAN", "Anticorrosivo, confezione da 25 kg, Euro Fosfisan",
     {"tb": "Euro Fosfisan", "conf": ("confezione da 25 kg", 25, "kg")}),
    ("IPOCLLA1", "Ipoclorito liquido alimentare, confezione da 12 kg (UN 1791, sodio ipoclorito, 8, III)",
     {"conf": ("confezione da 12 kg", 12, "kg")}),
    ("IPOCLLAL", "Ipoclorito liquido alimentare, confezione da 25 kg (UN 1791, sodio ipoclorito, 8, III)",
     {"conf": ("confezione da 25 kg", 25, "kg")}),
    ("KITOXYST", "Test kit a strisce reattive per Euro Oxy", {"comp": "Euro Oxy"}),
    ("METADECL", "Declorante in polvere, confezione da 25 kg, Euro Declor",
     {"tb": "Euro Declor", "conf": ("confezione da 25 kg", 25, "kg")}),
    # --- 020 Pompe dosatrici / antilegionella / debatterizzatori UV --------------------------------------------------------
    ("CONTO101", 'Contatore Ø1/2" 1 impulso/l', {}),
    ("CONTO102", 'Contatore Ø3/4" 1 impulso/l', {}),
    ("CONTO103", 'Contatore Ø1" 1 impulso/l', {}),
    ("CONTO104", 'Contatore Ø1.1/4" 1 impulso/l', {}),
    ("CONTO105", 'Contatore Ø1.1/2" 1 impulso/l', {}),
    ("CONTO106", 'Contatore Ø2" 1 impulso/l', {}),
    ("CONTO107", "Contatore DN65 1 impulso/100 l", {}),
    ("CONTO108", "Contatore DN80 1 impulso/100 l", {}),
    ("CONTO109", "Contatore DN100 1 impulso/100 l", {}),
    ("EUKM1503", "Pompa dosatrice 15/3 autospurgo, KMS", {"tb": "KMS"}),
    ("EULANAS6", "Lancia di aspirazione per taniche con tappo", {}),
    ("EULANASP", "Lancia di aspirazione per serbatoi", {}),
    ("EULOTUSB", "Generatore automatico Euro/Lotus/B", {"tb": "Euro/Lotus/B"}),
    ("EUROKMS88", "Pompa dosatrice 8/8 standard, KMS", {"tb": "KMS"}),
    ("EUROS4A2", 'Debatterizzatore Eco Euros AL 412/45 Ø1"', {"tb": "Euros AL"}),
    ("EUROS4A3", 'Debatterizzatore Eco Euros AL 403/10 Ø1/2"', {"tb": "Euros AL"}),
    ("EUROS4A5", 'Debatterizzatore Eco Euros AL 405/19 Ø3/4"', {"tb": "Euros AL"}),
    ("EUROS4L2", 'Debatterizzatore Euros LCD 412/45 Ø1"', {"tb": "Euros LCD"}),
    ("EUROS4L5", 'Debatterizzatore Euros LCD 405/19 Ø3/4"', {"tb": "Euros LCD"}),
    ("EUROS550", "Debatterizzatore Euros LCD 550/100", {"tb": "Euros LCD"}),
    ("EUROS802", "Debatterizzatore Euros LCD 80/2", {"tb": "Euros LCD"}),
    ("EUROS803", "Debatterizzatore Euros LCD 80/3/R", {"tb": "Euros LCD"}),
    ("LEGPANBX", "Pannello assemblato Euro/Leg/Pan Biox/B", {"tb": "Euro/Leg/Pan Biox/B"}),
    ("LEGPANCL", "Euro/Leg/Hot Cloro/PLA", {"amb": [
        "Tipo di prodotto non scritto («Euro Leg/hot Cloro/pla»): nome lasciato com'e'"]}),
    ("LEGPANPE", "Pannello compact antilegionella 2xKMSA 2xSEFL 2xSTK (nostro pannello)", {}),
    ("LEGPANPT", "Pannello assemblato Euro/Leg/Sanit/PLA/TEL", {"tb": "Euro/Leg/Sanit/PLA/TEL"}),
    ("PDPA4VMF", "Pompa dosatrice 4/7 4 l/h 7 bar autospurgo, Euro VMF", {"tb": "Euro VMF"}),
    ("PDPPOVMF", "Pompa dosatrice 10/10, Euro VMF", {"tb": "Euro VMF"}),
    ("PDPR6VMF", "Pompa dosatrice 6/7 6 l-bar versione Pro, Euro VMF", {"tb": "Euro VMF", "amb": [
        "«6 Lt-bar»: portata 6 l/h e 7 bar come la VMF 4/7 «4lt./h 7 Bar»? Lasciato nel nome, nessun valore"]}),
    ("SAFETK120", "Serbatoio di sicurezza Safety Tank 120", {"tb": "Safety Tank"}),
    ("SAFETK250", "Serbatoio di sicurezza Safety Tank 250", {"tb": "Safety Tank"}),
    ("SAFETK30", "Serbatoio di sicurezza Safety Tank 30 (taniche 25 kg)", {"tb": "Safety Tank"}),
    ("SAFETK85", "Serbatoio di sicurezza Safety Tank 85", {"tb": "Safety Tank"}),
    ("SERPD075", "Serbatoio da 75 l", {}),
    ("SERPD120", "Serbatoio PD verticale 120", {"tb": "PD"}),
    ("SERPD250", "Serbatoio PD verticale 220", {"tb": "PD", "amb": [
        "Codice SERPD250 ma descrizione «Pd/verticale/220» (la pagina PD del sito parla dei modelli 120 e 250): lasciato "
        "«220» come nella descrizione, nessun valore"]}),
    ("TORWTC00", "Pannello assemblato per torri evaporative Euro/Tor/WTC", {"tb": "Euro/Tor/WTC"}),
    # --- 030 Addolcitori ----------------------------------------------------------------------------------------------------
    ("ADTROL1M", "Addolcitore carrellato manuale + mix, Trolley 11", {"tb": "Trolley 11"}),
    ("AF7VT054", "Addolcitore autodisinfettante volumetrico AF/7000/VT 54", {"tb": "AF/7000/VT"}),
    ("AF7VT080", "Addolcitore autodisinfettante volumetrico AF/7000/VT 80", {"tb": "AF/7000/VT"}),
    ("AF7VT100", "Addolcitore autodisinfettante volumetrico AF/7000/VT 100", {"tb": "AF/7000/VT"}),
    ("AF7VT150", "Addolcitore autodisinfettante volumetrico AF/7000/VT 150", {"tb": "AF/7000/VT"}),
    ("AF7VT200", "Addolcitore autodisinfettante volumetrico AF/7000/VT 200", {"tb": "AF/7000/VT"}),
]
_DACG = [("DACG0080", "", "80"), ("DACG0100", "", "100"), ("DACG0150", "", "150"), ("DACG0200", "", "200"),
         ("DACG0250", "", "250"), ("DACGV080", "V", "80"), ("DACGV100", "V", "100"), ("DACGV150", "V", "150"),
         ("DACGV200", "V", "200"), ("DACGV250", "V", "250")]
for _c, _v, _n in _DACG:
    _tipo = "volume + tempo" if _v else "cronometrico"
    NOMI.append((_c, 'Addolcitore industriale automatico %s DA/CG%s %s Ø1.1/2"' % (_tipo, " V" if _v else "", _n),
                 {"tb": "DA/CG", "amb": [POLL % "11/2"]}))
for _c, _v, _n in [("DAI00150", "", "150"), ("DAI00200", "", "200"), ("DAI00250", "", "250"), ("DAI00300", "", "300"),
                   ("DAI00350", "", "350"), ("DAI00500", "", "500"), ("DAI0V150", "V", "150"), ("DAI0V200", "V", "200"),
                   ("DAI0V250", "V", "250"), ("DAI0V300", "V", "300"), ("DAI0V350", "V", "350"), ("DAI0V500", "V", "500")]:
    _tipo = "volume + tempo" if _v else "cronometrico"
    NOMI.append((_c, 'Addolcitore industriale automatico %s DA/I%s %s Ø2"' % (_tipo, " V" if _v else "", _n),
                 {"tb": "DA/I", "amb": [POLL % "2"]}))
NOMI += [
    ("DIGSV017", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 17", {"tb": "AF/Digit/V"}),
    ("DIGSV026", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 26", {"tb": "AF/Digit/V"}),
    ("DIGSV035", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 35", {"tb": "AF/Digit/V"}),
    ("DIGSV054", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 54", {"tb": "AF/Digit/V"}),
    ("DIGSV080", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 80", {"tb": "AF/Digit/V"}),
    ("DIGSV100", "Addolcitore volumetrico autodisinfettante doppio corpo AF/Digit/V 100", {"tb": "AF/Digit/V"}),
    ("DIGSVM09", "Addolcitore volumetrico autodisinfettante cabinato AF/Digit/V/M 09", {"tb": "AF/Digit/V/M"}),
    ("DIGSVM17", "Addolcitore volumetrico autodisinfettante cabinato AF/Digit/V/M 17", {"tb": "AF/Digit/V/M"}),
    ("DIGSVM26", "Addolcitore volumetrico autodisinfettante cabinato AF/Digit/V/M 26", {"tb": "AF/Digit/V/M"}),
    ("DIGSVM35", "Addolcitore volumetrico autodisinfettante cabinato AF/Digit/V/M 35", {"tb": "AF/Digit/V/M"}),
    ("DUALFLOB", "Addolcitore volumetrico senza alimentazione elettrica doppia colonna «salvaspazio»", {}),
    ("DVF90026", "Addolcitore doppia colonna tempo + volume DVAF/", {"amb": [
        "Descrizione troncata «Dvaf/»: lasciata cosi'"]}),
    ("ESOFT017", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 20", {"tb": "Ekosoft"}),
    ("ESOFT026", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 30", {"tb": "Ekosoft"}),
    ("ESOFT040", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 40", {"tb": "Ekosoft"}),
    ("ESOFT060", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 60", {"tb": "Ekosoft"}),
    ("ESOFT080", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 80", {"tb": "Ekosoft"}),
    ("ESOFT100", "Addolcitore volumetrico autodisinfettante doppio corpo Ekosoft 100", {"tb": "Ekosoft"}),
    ("ESOFTM09", "Addolcitore volumetrico cabinato autodisinfettante Ekosoft M10", {"tb": "Ekosoft"}),
    ("ESOFTM15", "Addolcitore volumetrico cabinato autodisinfettante Ekosoft M15", {"tb": "Ekosoft"}),
    ("ESOFTM17", "Addolcitore volumetrico cabinato autodisinfettante Ekosoft M20", {"tb": "Ekosoft"}),
    ("ESOFTM26", "Addolcitore volumetrico cabinato autodisinfettante Ekosoft M30", {"tb": "Ekosoft"}),
    ("EUROC4MV", "Mini addolcitore volumetrico Mini/V/4", {"tb": "Mini/V/4"}),
    ("KITADMAX", "Kit addolcimento a cartuccia per carico impianti, Kit/Add/Maxi", {"tb": "Kit/Add/Maxi"}),
    ("KITDEMAX", "Kit addolcimento a cartuccia per carico impianti, Kit/Demi/Maxi", {"tb": "Kit/Demi/Maxi"}),
    ("KITRADDL", "Kit River addolcimento, Kit/River/Add/L", {"tb": "Kit/River/Add/L"}),
    ("KITRDEML", "Kit River addolcimento, Kit/River/Demi/L", {"tb": "Kit/River/Demi/L"}),
    ("NS000M10", "Addolcitore volume/tempo New Soft Evo M10", {"tb": "New Soft Evo"}),
    ("NS000M15", "Addolcitore volume/tempo New Soft Evo M15", {"tb": "New Soft Evo"}),
    ("NS000M20", "Addolcitore volume/tempo New Soft Evo M20", {"tb": "New Soft Evo"}),
    ("NS000M30", "Addolcitore volume/tempo New Soft Evo M30", {"tb": "New Soft Evo"}),
    ("RDEPUR01", "Rinovadepur in 3 bustine da 140 g", {"tb": "Rinovadepur", "conf": ("3 bustine", 3, "pz")}),
    ("TC00801E", "Test kit durezza (monocomponente)", {}),
    ("VELVEM08", "Addolcitore cabinato volumetrico ecologico Velvet M8", {"tb": "Velvet"}),
    ("VELVEM22", "Addolcitore cabinato volumetrico ecologico Velvet M22", {"tb": "Velvet"}),
    # --- 030 Disincrostanti ---------------------------------------------------------------------------------------------------
    ("EURO0801", "Disincrostante, confezione da 10 kg (UN 1789, acido cloridrico), Euro 801",
     {"tb": "Euro 801", "conf": ("confezione da 10 kg", 10, "kg")}),
    ("EURO0808", "Disincrostante liquido per impianti, confezione da 10 kg (UN 1789, acido cloridrico, 8, II), Euro 808",
     {"tb": "Euro 808", "conf": ("confezione da 10 kg", 10, "kg")}),
    ("EURO0809", "Disincrostante ecologico per circuiti sanitari, confezione da 10 l, Euro 809 San",
     {"tb": "Euro 809 San", "conf": ("confezione da 10 l", 10, "l")}),
    ("EURO1800", "Disincrostante liquido, confezione da 1 kg (UN 3264, acido cloridrico, 8, II), Euro 800 Red",
     {"tb": "Euro 800 Red", "conf": ("confezione da 1 kg", 1, "kg")}),
    ("EURO1809", "Disincrostante ecologico per circuiti sanitari, confezione da 1 l, Euro 809 San",
     {"tb": "Euro 809 San", "conf": ("confezione da 1 l", 1, "l")}),
    ("EURO810A", "Disincrostante per camere di combustione di caldaie a condensazione, Euro 810/A", {"tb": "Euro 810/A"}),
    ("EURO810B", "Post pulizia per camere di combustione di caldaie a condensazione, Euro 810/B", {"tb": "Euro 810/B"}),
    ("NEUTRO00", "Neutro, polvere neutralizzante dell'acidità residua, confezione da 1 kg",
     {"tb": "Neutro", "conf": ("confezione da 1 kg", 1, "kg")}),
    ("XSBOIL05", "Disincrostante risanante per rimuovere residui di calcare e ossidi metallici per scambiatori primari delle "
                 "caldaie tradizionali e a condensazione, tanica da 5 l", {"conf": ("tanica da 5 l", 5, "l")}),
    ("XSBOIL10", "Disincrostante risanante per rimuovere residui di calcare e ossidi metallici per scambiatori primari delle "
                 "caldaie tradizionali e a condensazione, tanica da 10 l", {"conf": ("tanica da 10 l", 10, "l")}),
    # --- 040 Anticalcari magnetici ed elettrofisici -------------------------------------------------------------------------
    ("EUOTT00N", 'Magnetizzatore Ø3/4"-1" New, Euro/T/Ottone', {"tb": "Euro/T/Ottone", "att": ('3/4" - 1"', 0.75)}),
    ("EUOTT112", "Magnetizzatore in ottone, Euro/T", {"tb": "Euro/T", "mat": "ottone"}),
    ("EUOTT200", 'Magnetizzatore in ottone Ø2", Euro/T', {"tb": "Euro/T", "mat": "ottone"}),
    ("EUROBN24", 'Anticalcare multidiametro Ø1/2"-1/2", Ø3/4"-3/4" maschio/femmina, Euro/Brass New',
     {"tb": "Euro/Brass New", "mf": "maschio/femmina"}),
    ("EUROIMP1", 'Anticalcare elettronico Euroimpulse 2000 Ø1"', {"tb": "Euroimpulse", "amb": [
        "Tipo «anticalcare elettronico» preso dalle sorelle Euroimpulse 15000 / 23000 (la descrizione dice solo «Euroimpulse 2000 1\"»)"]}),
    ("EUROIMP2", 'Anticalcare elettronico Euroimpulse 7000 Ø1.1/4"', {"tb": "Euroimpulse", "amb": [
        "Tipo «anticalcare elettronico» preso dalle sorelle Euroimpulse 15000 / 23000 (la descrizione dice solo «Euroimpulse 7000 1\"1/4»)"]}),
    ("EUROIMP3", 'Anticalcare elettronico Euroimpulse 15000 Ø1.1/2"', {"tb": "Euroimpulse"}),
    ("EUROIMP4", 'Anticalcare elettronico Euroimpulse 23000 Ø2"', {"tb": "Euroimpulse"}),
    ("EUROJOL1", 'Magnetizzatore Eurojolly Ø1/2"', {"tb": "Eurojolly", "amb": ["Tipo «magnetizzatore» preso dalla pagina Eurojolly del sito («Speciali magnetizzatori a passaggio totale»): la descrizione dice solo «%s»" % 'Eurojolly 1/2"']}),
    ("EUROJOL3", 'Magnetizzatore Eurojolly Ø1"', {"tb": "Eurojolly", "amb": ["Tipo «magnetizzatore» preso dalla pagina Eurojolly del sito («Speciali magnetizzatori a passaggio totale»): la descrizione dice solo «%s»" % 'Eurojolly 1"']}),
    ("SP3BIG20", 'Sistema trattamento calcare a cartuccia 20" (inclusa) Ø1" con staffa, SP3', {"tb": "SP3"}),
    ("SP3CAR20", 'Cartuccia di ricambio 20" Big per anticalcare SP3', {"comp": "anticalcare SP3"}),
    # --- 040 Attrezzature e test kit analisi ---------------------------------------------------------------------------------
    ("BIOSTR05", "Strisce per analisi ClO2 0-500 ppm", {}),
    ("EHI70031P", "Soluzione per taratura conducibilità, 25 bustine", {"conf": ("25 bustine", 25, "pz")}),
    ("EHI77400P", "Soluzione per taratura pH 4-7.5+5 bustine da 20 ml cad.", {"amb": [
        "«Ph 4-7.5+5 Bustine»: pH 4 e 7, 5+5 bustine? Lasciato nel nome, nessuna confezione"]}),
    ("EHI98103", "Strumento pH", {}),
    ("EHI98303", "Strumento conducibilità", {}),
    ("EUROPR20", "Pompa per disincrostazioni, Euromax20", {"tb": "Euromax20"}),
    ("EURPRTPG", "Pompa lavaggio impianti e disincrostazione, Euromax Flush Trolley", {"tb": "Euromax Flush Trolley"}),
    ("SUPERFLU2", "Pompa di lavaggio speciale per impianti termici e solari, Superfluk", {"tb": "Superfluk"}),
    ("TC000800", "Test kit analisi ferro", {}),
    ("TC000801", "Reagente per analisi calcio test kit durezza", {}),
    ("TC000802", "Test kit analisi ammoniaca", {}),
    ("TC000805", "Titolante durezza 250 cc", {}),
    ("TC000807", "Test kit arsenico portatile", {}),
    ("TC000809", "Test kit cloruri", {}),
    ("TC000EXS", "Test kit analisi nitriti (ECXS 1-2-3)", {}),
    ("TC000PHO", "Test kit analisi fosfati", {}),
    ("TCHYDOSS", "Test kit ossigeno", {}),
    ("TCL00807", "Test kit cloro DPD (libero + combinato)", {}),
    ("TCM00808", "Test kit manganese", {}),
    ("TCXSTOT1", "XS Total Test", {}),
    ("TF000801", "Reagente per analisi nitrati", {}),
    ("XSPOMPMB", "Pompa manuale di caricamento prodotto", {}),
    # --- 050 Ausiliari manutenzione ------------------------------------------------------------------------------------------
    ("EUROAIR0", "Pulitore igienizzante per impianti di aria condizionata, Euroair", {"tb": "Euroair"}),
    ("EURODIS0", "Disotturante per scarichi, confezione da 1 l (UN 1760, acido solforico, 8, III), Eurodis",
     {"tb": "Eurodis", "conf": ("confezione da 1 l", 1, "l")}),
    ("EURODISF", "Disotturante, confezione da 0,5 l (UN 1760, acido solforico, 8, III), Super Flop",
     {"tb": "Super Flop", "conf": ("confezione da 0,5 l", 0.5, "l")}),
    ("EURORAP1", "Eurorapid, confezione da 10 l", {"tb": "Eurorapid", "conf": ("confezione da 10 l", 10, "l")}),
    ("EUROSCH1", "Sanificanti igienizzanti per batterie di condizionamento unità esterna", {}),
    ("EUROXYR1", "Igienizzante in tanica da 10 l, Euroxy Ready AG",
     {"tb": "Euroxy Ready AG", "conf": ("tanica da 10 l", 10, "l")}),
    ("EUROXYSP", "Igienizzante spray 0,750 kg, confezione da 24 pezzi, Euroxy Spray AG",
     {"tb": "Euroxy Spray AG", "conf": ("confezione da 24 pezzi", 24, "pz")}),
    ("STUREX00", "Disotturante gel formulato senza acido solforico, Sturex", {"tb": "Sturex"}),
    ("WCSPLEND", "Disincrostante liquido per cassette WC, confezione da 1 l", {"conf": ("confezione da 1 l", 1, "l")}),
    # --- 050 Microfiltrazione, osmosi, refrigeratori ---------------------------------------------------------------------
    ("CARGENTM", "Cartuccia, capacità circa 24.000 l, Argento/M", {"tb": "Argento/M"}),
    ("CARGENTS", "Cartuccia, capacità circa 15.000 l, Argento/S", {"tb": "Argento/S"}),
    ("EUCARLIN", 'Filtro in line a carbone 2" x 10" Ø1/4"', {}),
    ("EULAMBOX", "Lampada UV 6 W (Osmokit/UV/RO/50)", {}),
    ("EUROCOOL", "Refrigeratore gasatore Euro Cool 150", {"tb": "Euro Cool"}),
    ("EUSCMUS", "Prefiltro sedimenti + carboni", {}),
    ("FRIZZAUN3", "Refrigeratore gasatore con rubinetto a 3 vie, Frizza Under/3V", {"tb": "Frizza Under/3V"}),
    ("FRIZZAUN5", "Refrigeratore gasatore con rubinetto a 5 vie, Frizza Under/5V", {"tb": "Frizza Under/5V"}),
    ("FRIZZAUP1", "Refrigeratore gasatore, Frizza Up", {"tb": "Frizza Up"}),
    ("KARGENT3BL", "Kit filtro + rubinetto 3 vie nero, River/Argento/3 Vie Nero", {"tb": "River/Argento/3 Vie Nero"}),
    ("KARGENT3N", "Kit filtro + rubinetto 3 vie, River/Argento/3 Vie New", {"tb": "River/Argento/3 Vie New"}),
    ("KARGENTE", "Kit filtro + rubinetto, River/Argento", {"tb": "River/Argento"}),
    ("KARGENTS", "Kit filtro + rubinetto a LED, River/Argento/Pro", {"tb": "River/Argento/Pro"}),
    ("KARGNT3SN", "Kit microfiltrazione per acqua da bere 3 vie con doccetta estraibile, River/Argento",
     {"tb": "River/Argento"}),
    ("OSMOMUSA", "Osmosi inversa diretta, Osmo Kit Musa", {"tb": "Osmo Kit Musa"}),
    ("OSMOR150", "Osmokit UV RO 50", {"tb": "Osmokit UV RO 50"}),
    ("RARGENTS", "Filtro sottolavello (argento) 3 l/min, River/Argento/S", {"tb": "River/Argento/S"}),
    ("ROEA0090", "Impianto osmosi industriale Euro RO 90/R", {"tb": "Euro RO"}),
    ("ROEA0150", "Impianto osmosi industriale Euro RO 150/R", {"tb": "Euro RO"}),
    ("ROEA0300", "Impianto osmosi industriale Euro RO 300/R", {"tb": "Euro RO"}),
    ("RUBER001", "Rubinetto 1 via con leva nera", {"noc": True}),
    ("RUBKARG3BL", "Rubinetto 3 vie nero opaco", {}),
    ("RUBKARG3N", "Rubinetto 3 vie New", {}),
    ("RUBKARGE", "Rubinetto 1 via LED con contalitri", {}),
    ("SAFE1740", "Protettivo per osmosi RO per uso potabile, confezione da 20 kg", {"conf": ("confezione da 20 kg", 20, "kg")}),
    ("SAFEOS1", "Antincrostante per sistemi RO, confezione da 25 kg", {"conf": ("confezione da 25 kg", 25, "kg")}),
    ("SPA90004", "Spring/River 30 C con 2 rubinetti (collo di cigno e zampillo) + comando a pedale", {}),
    ("SPA90005", "Spring/River 30 B con 2 rubinetti (collo di cigno e zampillo)", {}),
    # --- 060 Defangatori e neutralizzatori di condensa -------------------------------------------------------------------
    ("CART250", "Cartuccia da 100 micron H 250", {"amb": ["«H 250» senza unita' (altezza in mm?): lasciato nel nome"]}),
    ("CART500", "Cartuccia Big di ricambio per D/Big Mag", {"comp": "D/Big Mag"}),
    ("COMPEVMG", "Mini defangatore, Compact Evo", {"tb": "Compact Evo"}),
    ("DFM00002", 'Defangatore professionale magnetico Ø2", D/Big Mag', {"tb": "D/Big Mag"}),
    ("DFM00112", 'Defangatore professionale magnetico Ø1.1/2", D/Big Mag', {"tb": "D/Big Mag"}),
    ("DFMDN065", "Defangatore professionale magnetico DN65, D/Big Mag", {"tb": "D/Big Mag"}),
    ("DFMDN080", "Defangatore professionale magnetico DN80, D/Big Mag", {"tb": "D/Big Mag"}),
    ("DFMDN100", "Defangatore professionale magnetico DN100, D/Big Mag", {"tb": "D/Big Mag"}),
    ("DFMDN125", "Defangatore professionale magnetico DN125, D/Big Mag", {"tb": "D/Big Mag"}),
    ("DFMDN150", "Defangatore professionale magnetico DN150, D/Big Mag", {"tb": "D/Big Mag"}),
    ("DFMDN200", "Defangatore professionale magnetico DN200, D/Big Mag", {"tb": "D/Big Mag"}),
    ("EUCICH12", 'Filtro continuo Ø1/2", Thermomix/Chiar/12', {"tb": "Thermomix/Chiar/12"}),
    ("EUCICL25", 'Filtro continuo Ø1/2", Thermomix/Chiar/25', {"tb": "Thermomix/Chiar/25"}),
    ("EUCICL50", 'Filtro continuo Ø1/2", Thermomix/Chiar/50', {"tb": "Thermomix/Chiar/50"}),
    ("EUCICLRC", 'Defangatore - caricatore protettivi Ø1", Kit Inst. per Mix', {"tb": "Kit Inst. per Mix"}),
    ("GTSMAG01", 'Mini defangatore filtro magnetico Ø3/4", GTS', {"tb": "GTS"}),
    ("GTSMAGSP", 'Mini defangatore filtro magnetico Ø3/4", GTS Special', {"tb": "GTS Special"}),
    ("HA000001", 'Disaeratore filtro per pompe di calore e caldaie Ø1", Hair', {"tb": "Hair"}),
    ("HA000014", 'Disaeratore filtro per pompe di calore e caldaie Ø1.1/4", Hair', {"tb": "Hair"}),
    ("HA000034", 'Disaeratore filtro per pompe di calore e caldaie Ø3/4", Hair', {"tb": "Hair"}),
    ("HIPPOBL1", "Mini defangatore filtro magnetico salvaspazio nero, Hippo", {"tb": "Hippo"}),
    ("HIPPOBLS", 'Defangatore nero Ø3/4", Hippo Stop', {"tb": "Hippo Stop"}),
    ("HIPPOOTT", 'Defangatore in ottone Ø3/4", Hippo Stop Ottone', {"tb": "Hippo Stop Ottone", "mat": "ottone"}),
    ("HIPPOWH1", "Mini defangatore filtro magnetico salvaspazio bianco, Hippo", {"tb": "Hippo"}),
    ("HIPPOWHS", 'Defangatore bianco Ø3/4", Hippo Stop', {"tb": "Hippo Stop"}),
    ("HR000001", 'Defangatore filtro magnetico per pompe di calore e caldaie Ø1", HR', {"tb": "HR"}),
    ("HR000014", 'Defangatore filtro magnetico per pompe di calore e caldaie Ø1.1/4", HR', {"tb": "HR"}),
    ("HR000034", 'Defangatore filtro magnetico per pompe di calore e caldaie Ø3/4", HR', {"tb": "HR"}),
    ("HX000001", 'Defangatore filtro Ø1", HX', {"tb": "HX"}),
    ("HX000014", 'Defangatore filtro Ø1.1/4", HX', {"tb": "HX"}),
    ("HX000034", 'Defangatore filtro Ø3/4", HX', {"tb": "HX"}),
    ("NANOEVMG", "Defangatore filtro magnetico con attacco a squadra, Nano Evo/Mag", {"tb": "Nano Evo/Mag"}),
    ("NANOFHMG", 'Filtro magnetico per riscaldamento Ø3/4"-1", 500 micron, Nano/Hot/Mag', {"tb": "Nano/Hot/Mag", "att": ('3/4" - 1"', 0.75)}),
    ("NEUTPUMP", "Neutral Box/Pump", {"tb": "Neutral Box/Pump"}),
    ("NEUTROAA", "Neutralizzatore di condensa a vaschetta 40x30x22 H", {"amb": [
        "«40x30x22 H» senza unita' (cm?): nessuna dimensione, lasciato nel nome"]}),
    ("NEWMAN01", "Neutralizzatore di condensa salvaspazio, Minineutro", {"tb": "Minineutro"}),
    ("NEWMAN10", 'Neutralizzatore manuale Neutral 10" Cartman', {"tb": "Neutral"}),
    ("NEWMAN5S", "Neutralizzatore, Neutral Compact", {"tb": "Neutral Compact"}),
    ("RS0000SI", 'Defangatore Ø3/4"F-1"M, RS', {"tb": "RS", "att": ('3/4" F - 1" M', 0.75), "mf": "femmina/maschio"}),
    ("T0000003", "Defangatore filtro magnetico, T3 By-pass", {"tb": "T3 By-pass"}),
    ("T0000004", "Defangatore filtro magnetico, T4 By-pass", {"tb": "T4 By-pass"}),
    ("THCB0001", 'Coibentazione Mix 1"', {"tb": "Mix"}),
    ("THCB0002", 'Coibentazione Mix 2"', {"tb": "Mix"}),
    ("THCB0012", 'Coibentazione Mix 1"1/2', {"tb": "Mix"}),
    ("THCB0014", 'Coibentazione Mix 1"1/4', {"tb": "Mix"}),
    ("THCBD065", "Coibentazione Mix DN65", {"tb": "Mix"}),
    ("THCBD080", "Coibentazione Mix DN80", {"tb": "Mix"}),
    ("THCBD100", "Coibentazione Mix DN100", {"tb": "Mix"}),
    ("THCBD125", "Coibentazione Mix DN125", {"tb": "Mix"}),
    ("THMG0001", 'Defangatore filtro caricatore protettivi Ø1"F, Thermomix Mag', {"tb": "Thermomix Mag"}),
    ("THMG0002", 'Defangatore filtro caricatore protettivi Ø2"F, Thermomix Mag', {"tb": "Thermomix Mag"}),
    ("THMG0012", 'Defangatore filtro caricatore protettivi Ø1.1/2"F, Thermomix Mag', {"tb": "Thermomix Mag"}),
    ("THMG0014", 'Defangatore filtro caricatore protettivi Ø1.1/4"F, Thermomix Mag', {"tb": "Thermomix Mag"}),
    ("THMGD065", "Defangatore filtro caricatore protettivi DN65, Thermomix Mag", {"tb": "Thermomix Mag"}),
    ("THMGD080", 'Defangatore filtro caricatore protettivi 1" DN80, Thermomix Mag', {"tb": "Thermomix Mag", "amb": [
        "«Mag/1\" Dn80»: il «1\"» davanti al DN80 non e' spiegato (attacco di carico?): lasciato nel nome, attacco non inserito"]}),
    ("THMGD100", 'Defangatore filtro caricatore protettivi 1" DN100, Thermomix Mag', {"tb": "Thermomix Mag", "amb": [
        "«Mag/1\" Dn100»: il «1\"» davanti al DN100 non e' spiegato (attacco di carico?): lasciato nel nome, attacco non inserito"]}),
    ("THMGD125", "Defangatore filtro caricatore protettivi DN125, Thermomix Mag", {"tb": "Thermomix Mag"}),
    ("THMGD150", "Defangatore filtro caricatore protettivi DN150, Thermomix Mag", {"tb": "Thermomix Mag"}),
    ("THMGD200", "Defangatore filtro caricatore protettivi DN200, Thermomix Mag", {"tb": "Thermomix Mag"}),
]
_NOMI = {c: (n, x) for c, n, x in NOMI}
assert len(_NOMI) == len(NOMI), "codici ripetuti in NOMI"

POLLICE = r'Ø(\d+(?:\.\d+/\d+|/\d+)?)"([MF])?'
COLORI = [(r"\bbianc[oa]\b", "bianco"), (r"\bner[oa]\b", "nero")]


def _pollici(t):
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def analizza(cod, descr):
    if cod not in _NOMI:                    # articolo nuovo, non ancora nella tabella: descrizione cosi' com'e'
        return " ".join(descr.split()), {}
    nome, x = _NOMI[cod]
    at = {}
    if "att" in x:
        testo, num = x["att"]
        at["attacco"] = F(testo, "descrizione", num, '"')
    else:
        pp = re.findall(POLLICE, nome)
        if pp:
            testo = " - ".join(dict.fromkeys(p + '"' for p, _ in pp))
            at["attacco"] = F(testo, "descrizione", _pollici(pp[0][0]), '"')
            mf = [l for _, l in pp if l]
            if mf and len(mf) == len(pp):
                at["maschio_femmina"] = F("/".join(dict.fromkeys({"M": "maschio", "F": "femmina"}[l] for l in mf)),
                                          "descrizione")
    if "mf" in x:
        at["maschio_femmina"] = F(x["mf"], "descrizione")
    m = re.search(r"\bDN(\d+)\b(?!/)", nome)
    if m and not x.get("nodn"):
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
    m = re.search(r"\b(\d) vie\b", nome)
    if m:
        at["vie"] = F("%s vie" % m.group(1), "descrizione", float(m.group(1)), "vie")
    m = re.search(r"\b(\d+(?:,\d+)?) bar\b", nome)
    if m:
        at["pressione"] = F(m.group(1) + " bar", "descrizione", numero(m.group(1)), "bar")
    m = re.search(r"\b(\d+) °C\b", nome)
    if m:
        at["temperatura"] = F(m.group(1) + " °C", "descrizione", float(m.group(1)), "°C")
    m = re.search(r"\b(\d+) W\b", nome)
    if m:
        at["potenza"] = F(m.group(1) + " W", "descrizione", float(m.group(1)), "W")
    m = re.search(r"\b(\d+(?:,\d+)?) (l/min|l/h)\b", nome)
    if m:
        v = numero(m.group(1))
        at["portata"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione",
                          round(v * (0.06 if m.group(2) == "l/min" else 0.001), 6), "m³/h")
    if not x.get("noc"):
        for rx, col in COLORI:
            if re.search(rx, nome, re.I):
                at["colore"] = F(col, "descrizione")
                break
    if "mat" in x:
        at["materiale"] = F(x["mat"], "descrizione")
    if "fin" in x:
        at["finitura"] = F(x["fin"], "descrizione")
    if "comp" in x:
        at["compatibilita"] = F(x["comp"], "descrizione")
    if "conf" in x:
        t, n, u = x["conf"]
        at["confezione"] = F(t, "descrizione", float(n), u)
    if "tb" in x:
        at["tipo_base"] = F(x["tb"], "descrizione")
    for k, v in at.items():                  # ogni testo usato per togliere dal nome deve esserci davvero
        if k in ("tipo_base", "confezione", "compatibilita") and v["valore"].lower() not in nome.lower():
            raise ValueError("%s: %s «%s» non e' nel nome «%s»" % (cod, k, v["valore"], nome))
    return nome, euroacque_fonti.integra(cod, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
_analizza_base = analizza


def analizza(cod, descr):
    nome, at = _analizza_base(cod, descr)
    if cod not in _NOMI:
        AMBIGUE[cod] = ["Articolo non ancora nella tabella NOMI del modulo: nome = descrizione, nessun attributo"]
        return nome, at
    x = _NOMI[cod][1]
    regole = [(lambda c, n, a, t=t: True, t) for t in x.get("amb", [])]
    regole += [(lambda c, n, a, t=t: True, t) for t in euroacque_fonti.ambiguita(cod)]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
