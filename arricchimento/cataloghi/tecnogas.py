# -*- coding: utf-8 -*-
"""Catalogo "Tecnogas" (Tecnogas S.r.l., Albignasego PD). 1.090 articoli della Linea «005 Condizionamento»: tubi e raccordi
Fastpipe, staffe e supporti per unita' esterne, attrezzature per vuoto e carico (pompe per vuoto, gruppi manometrici, tubi di
carica SAE, stazioni di recupero, bilance), utensili (tagliatubi, cartellatrici/flangiatubo, allargatubi, curvatubi, molle),
raccorderia in rame a saldare e in ottone a cartella (SAE), bombole, cercafughe e rivelatori, lavaggio e igienizzazione,
strumenti di misura, canaline Eva/Sonia/Venere/Art-Eco/Afrika e accessori, scarico condensa, canali Air-Flow per VMC,
barriere d'aria Tecnobreeze e VMC puntuale (Assolo, Spectre, Aire).

Come si legge la descrizione. Le descrizioni sono in Title Case, molto abbreviate e spesso TRONCATE a 50 o 80 caratteri
(«…Per Ambie», «…Compatib», «C/elettrov», «Con Elet»): le regole sciolgono le abbreviazioni frequenti (`ABBREV`: c/ s/ p/
= con/senza/per, X = per davanti a una parola, U.e./U.i. = unita' esterna/interna, Mod. = modello, Diam./D./D= = Ø, Racc.
= raccordo (ma «Racc.condensa» = raccogli condensa), Fless./Flex = flessibile, Sald.rame = a saldare in rame, Lt/Kg/Mt/Mm
davanti o dietro al numero, Ap/hp e Bp/lp = alta/bassa pressione, gr = ° (90gr) o g (Gr.100), «¦» e il doppio spazio dopo
45/90/180 = «°» perso) e i gruppi regolari (`_famiglie`: raccordi in rame «Curva A Saldare Rame 45 Ff 1.1/8» ->
«Curva 45° femmina/femmina Ø1.1/8" a saldare in rame», raccordi in ottone, bocchettoni, guarnizioni, accessori delle
canaline, molle, testine). Tutto cio' che e' troncato, fuori schema o con abbreviazioni rare ha il nome scritto a mano in
`NOMI` (codice -> nomeV1, con eventuali extra e frasi di ambiguita'); una parte tagliata non si ricostruisce (frase TRONCA),
salvo i casi ovvi («Fastpip» = Fastpipe, «Atmosfer», «Spettr») o sciolti con il sito (riga della variante: «Con Elettro» =
con elettrovalvola, «Corr. Inn. Dist.a Cm.100» = tubo corrugato con un innesto ogni metro, scatole da incasso).
  * Pollici: «1/4"», «1"1/8», «1".3/8», «1.1/8» -> «Ø1.1/8"»; una frazione e' un pollice solo con denominatore 2-64 e
    numeratore minore («20/25», «16/18» restano Ø in mm). Lati con lettera «1/4"f. x 5/16"m.» -> «Ø1/4"Fx5/16"M»
    (maschio_femmina per lato), «f.g.» = femmina girevole -> F + «girevole», «Sae/Npt/Acme» -> filettatura.
    Raccordi a saldare, tubi (Fastpipe, rame), curvatubi, molle, testine, valvole a sfera, matrici: il pollice e' il Ø del
    TUBO -> diametro (num in mm); raccordi filettati, rubinetti, bocchettoni, guarnizioni, tubi di carica -> attacco.
  * Gas refrigeranti «R290 - R600 - R1234yf» -> «per gas R290, R600, R1234yf» -> fluidi; R134a/R600a/R1234yf in minuscolo.
  * Misure: «L.800 x H.400 x P.420» senza unita' restano nel nome finche' il sito non dice gli stessi numeri in mm
    (tecnogas_fonti); «L.2000», «L = 3 M», «2mt» -> lunghezza; «Rotolo/Matassa 50 M» -> confezione «rotolo da 50 m».
    Canaline: le sezioni «125x75» sono in mm come «DIMENSIONI DISPONIBILI … mm» del sito; le «riduzioni derivazione 125x80»
    no (non e' una sezione di canalina: AMBIGUE).
  * Modelli/gamme in fondo dopo la virgola -> tipo_base («, modello DS PRO-2», «, Tecnobreeze Hot Wind», «, Fastpipe V2.0»,
    «, modello Eva»); «per <modello / cod. 11513 / pompa vuoto DS PRO>» -> compatibilita'. Il marchio «Tecnogas/T.gas/Tgl»
    davanti al nome si toglie.
  * Materiale solo PRIMA di «per …» («Cursori antivibranti per staffe in poliammide»: la poliammide e' delle staffe).
  * kg delle staffe e degli antivibranti = carico, NON peso (nessun attributo); «Portata Kg.100» delle bilance idem.
Dati del sito www.tecnogas.net (pagine HTML, collegamento codice per codice con lo sku): vedi tecnogas_fonti.py.
Contraddizioni catalogo/sito (misure non inserite, AMBIGUE): bacinelle 11835/11836/11836R, Slot-In 12229, antivibranti
11214, supporto 12203 (avorio / bianco: colore non inserito), canalina 11763 (bianca / «avorio RAL 9001» sul sito).
"""
import re

from ..comuni import F, it, numero
from . import tecnogas_fonti as fonti

VUOLE_RIGA = True

KIT_R = "«Kit R / Ra / Rac» troncato: letto come «kit raccordo» come la sorella 12423 («Kit Raccordo V2.0 … Mod. Elica Per Fastpipe»)"
TRONCA = "Descrizione troncata («%s»): la parte tagliata non e' nel nome"
SITO_DIVERSO = "Misure «%s» nel catalogo, «%s» sul sito: misure non inserite, lasciate nel nome"
BASE = ("«P=… X …» delle basi antivibranti senza sito: P (profondita'? lunghezza?) e il secondo numero (scanalatura, come le "
        "basi Light del sito?) non spiegati: nessun attributo, lasciati nel nome")
LIGHT = "«%s» sciolto con il sito (SUPPORTO A PAVIMENTO Mod. LIGHT TECNO-BLOCK … SCANALATURA …): lunghezza e scanalatura"
BAC = "«C/bac.» letto «con bacinella» (non scritto per intero)"
RIDUZ = "«%s» della riduzione: da una canalina all'altra? Non e' una misura di canalina: nessun attributo, lasciato nel nome"
BARR = "Tipo non scritto nel catalogo («Tecnobreeze Frozen Wind»): «barriera d'aria» dalla categoria del sito (Barriere d'aria)"
SCAT = "Tipo non scritto nel catalogo: «scatola da incasso» dal sito (titolo della pagina «%s / Scatola da incasso…»)"
ADATT = "«%s» senza Ø: Ø in mm come il sito («RACCORDO ADATTATORE %s»)"
TUBOFLEX = "«Tubo» senza «flessibile»: tubo flessibile per vuoto e carico come il sito («TUBO FLESSIBILE … CON RUBINETTO A 45°»)"
MM_SORELLE = "«%s» senza unita': preso in mm come le sorelle che scrivono «L.1500mm» (11441), da controllare"
# nomi scritti a mano (descrizioni troncate / illeggibili / fuori schema): nomeV1 finale, solo testo del catalogo con le
# abbreviazioni sciolte; valore = "nome" oppure ("nome", {extra}): mat/col/fin/tb/comp/fluidi = attributo scritto cosi',
# no = attributi da non prendere, amb = frasi di ambiguita' dell'articolo
NOMI = {
    # --- nomi sciolti con il sito (riga della variante / titolo della pagina) ----------------------------------------------
    "11296": ("Scatola da incasso per predisposizione, Climabox Top", {"amb": [SCAT % "ClimaxBox"]}),
    "11198": ("Scatola da incasso reversibile per predisposizione, Freebox", {"amb": [SCAT % "Freebox"]}),
    "11295": ("Scatola da incasso per predisposizione con galleggiante, Geniusbox", {"amb": [SCAT % "GeniusBox"]}),
    "11200": ("Scatola da incasso per predisposizione, Mini Compact", {"amb": [SCAT % "Compact e Mini Compact"]}),
    "11297": ("Scatola da incasso per predisposizione blu, Simplebox", {"amb": [SCAT % "SimpleBox"]}),
    "11201": "Scatola da incasso per predisposizione condizionatori, modello Compact",
    "52018": ("Tubo corrugato Ø16/18 con un innesto ogni metro, rotolo da 50 m",
              {"amb": ["«Corr. Inn. … Dist.a Cm.100» sciolto con il sito («TUBO IN PP CORRUGATO … con 1 innesto ogni metro»)"]}),
    "52019": ("Tubo corrugato Ø18/20 con un innesto ogni metro, rotolo da 50 m",
              {"amb": ["«Corr. Inn. … Dist.a Cm.100» sciolto con il sito («TUBO IN PP CORRUGATO … con 1 innesto ogni metro»)",
                       "Il sito elenca il 52019 come «Ø 17-20 mm» nelle caratteristiche e «Ø 18-20 mm» nella riga: preso Ø18/20 del catalogo"]}),
    "11845": ("Raccordo adattatore in PVC bianco Ø32", {"amb": [ADATT % ("32", "BIANCO - Ø 32 mm")]}),
    "11843": ("Raccordo adattatore in PVC blu Ø20", {"amb": [ADATT % ("20", "BLU - Ø 20 mm")]}),
    "11841": ("Raccordo adattatore in PVC giallo Ø16", {"amb": [ADATT % ("16", "GIALLO - Ø 16 mm")]}),
    "11842": ("Raccordo adattatore in PVC rosso Ø18", {"amb": [ADATT % ("18", "ROSSO - Ø 18 mm")]}),
    "11844": ("Raccordo adattatore in PVC verde Ø25", {"amb": [ADATT % ("25", "VERDE - Ø 25 mm")]}),
    # --- 001 FastPipe accessori -----------------------------------------------------------------------------------------------
    "11962": 'Coppia matrici Ø1/4" per crimpatrice modello MDEC109-50',
    "11963": 'Coppia matrici Ø3/8" per crimpatrice modello MDEC145-50',
    "11965": 'Coppia matrici Ø5/8" per crimpatrice modello MDEC202-50',
    "17801": 'Starter kit AIO 1/4" + 3/8" con crimpatrice a batteria, Fastpipe',
    "17800": 'Starter kit AIO 1/4" + 3/8" con crimpatrice manuale, Fastpipe',
    "12432": ('Kit raccordo diritto maschio Ø1/2" SAE in ottone per Fastpipe, modello Elica V2.0', {"amb": [TRONCA % "Per Fastpip"]}),
    "12430": ('Kit raccordo diritto maschio Ø1/4" SAE in ottone per Fastpipe, modello Elica V2.0', {"amb": [TRONCA % "Per Fastpip"]}),
    "12431": ('Kit raccordo diritto maschio Ø3/8" SAE in ottone per Fastpipe, modello Elica V2.0', {"amb": [TRONCA % "Per Fastpip"]}),
    "12433": ('Kit raccordo diritto maschio Ø5/8" SAE in ottone per Fastpipe, modello Elica V2.0', {"amb": [TRONCA % "Per Fastpip"]}),
    "12423": 'Kit raccordo Ø5/8" SAE per Fastpipe, modello Elica V2.0',
    "12420": ('Kit raccordo Ø1/4" SAE, modello Elica V2.0', {"amb": [KIT_R]}),
    "12421": ('Kit raccordo Ø3/8" SAE, modello Elica V2.0', {"amb": [KIT_R]}),
    "12422": ('Kit raccordo Ø1/2" SAE, modello Elica V2.0', {"amb": [KIT_R]}),
    "11419": "Olio per cartelle spray, 100 ml",
    "11977": 'Supporto curva 90° in materiale plastico per tubo Ø5/8" Fastpipe',
    "11036": 'Tappo in plastica Ø1/2" per dado Fastpipe, confezione da 10 pezzi',
    "11034": 'Tappo in plastica Ø1/4" per dado Fastpipe, confezione da 10 pezzi',
    "11035": 'Tappo in plastica Ø3/8" per dado Fastpipe, confezione da 10 pezzi',
    "11033": 'Tappo in plastica Ø5/8" per dado Fastpipe, confezione da 10 pezzi',
    "12402": 'Utensile 1/2" per avvitamento raccordi Fastpipe, in acciaio inox',
    "12400": ('Utensile 1/4" per avvitamento raccordi Fastpipe', {"amb": [TRONCA % "Fastpipe -"]}),
    "12403": 'Utensile 5/8" per avvitamento raccordi Fastpipe, in acciaio inox',
    # --- 005 FastPipe tubazioni ------------------------------------------------------------------------------------------------
    "11072V2": ('Kit 2 tubi Ø1/4"-1/2", Fastpipe V2.0', {"amb": ["Descrizione troncata dopo «L =»: lunghezza non scritta"]}),
    "11071V2": ('Kit 2 tubi Ø1/4"-3/8", Fastpipe V2.0', {"amb": ["Descrizione troncata dopo «L =»: lunghezza non scritta"]}),
    "11079V2": 'Kit 2 tubi Ø3/8"-5/8", lunghezza 6 m, Fastpipe V2.0',
    "12163": 'Tubo Ø5/8" senza isolamento, matassa da 50 m, Fastpipe V2.0-2019',
    "13062": 'Tubo Ø1/2" con isolamento UV-Pro, rotolo da 50 m, Fastpipe V2.0',
    "13060": 'Tubo Ø1/4" con isolamento UV-Pro, rotolo da 50 m, Fastpipe V2.0',
    "12170": 'Tubo twin Ø1/4"-3/8" con isolamento UV-Pro, spessore isolante 6 mm, rotolo da 50 m, Fastpipe V2.0',
    "11063": 'Tubo Ø5/8" con isolamento, spessore isolante 6 mm, rotolo da 50 m, Fastpipe V2.0',
    "13063": 'Tubo Ø5/8" con isolamento UV-Pro, rotolo da 50 m, Fastpipe V2.0',
    "11060": ('Tubo Ø1/4" con isolamento, spessore isolante 6 mm, matassa da 50 m',
              {"amb": ["«Mat» letto come «matassa» (come la 12163 «Matassa Da 50mt.»)"]}),
    "11061": ('Tubo Ø3/8" con isolamento, spessore isolante 6 mm, matassa da 50 m',
              {"amb": ["«Mat» letto come «matassa» (come la 12163 «Matassa Da 50mt.»)"]}),
    "11042": 'Tubo Ø1/2" raccordato, lunghezza 3 m, Fastpipe V2.0',
    "11040": 'Tubo Ø1/4" raccordato, lunghezza 3 m, Fastpipe V2.0',
    "11041": 'Tubo Ø3/8" raccordato, lunghezza 3 m, Fastpipe V2.0',
    "11052": 'Tubo Ø1/2" raccordato, lunghezza 6 m, Fastpipe V2.0',
    "11050": 'Tubo Ø1/4" raccordato, lunghezza 6 m, Fastpipe V2.0',
    "11059": 'Tubo Ø3/8" raccordato, lunghezza 10 m, Fastpipe V2.0',
    "11051": 'Tubo Ø3/8" raccordato, lunghezza 6 m, Fastpipe V2.0',
    "11058": 'Tubo Ø5/8" raccordato, lunghezza 6 m, Fastpipe V2.0',
    # --- 010 Staffe ------------------------------------------------------------------------------------------------------------
    "11836R": "Bacinella raccogli condensa 940x420 con resistenza",
    "11835R": "Bacinella raccogli condensa universale con resistenza elettrica 795x395x30",
    "11090": "Coppia staffe H.400 x P.420 premontata senza traversa",
    "11211": "Coppia staffe H.400 x P.590 saldate in acciaio verniciato",
    "11213": "Coppia staffe saldate 750x500 in acciaio verniciato",
    "11119": "Coppia staffe 160 kg, modello Maxi Type",
    "11116": "Mensola per condizionatore con traversa 800x390x400, modello Eco-Type",
    "11105": "Fermo macchina per staffe, confezione da 4 pezzi",
    "11106": "Cursori antivibranti per staffe in poliammide 11102/11103, kit da 4 pezzi",
    "17420": "Antivibranti 40x40 max 100 kg, kit da 4 pezzi, Kublock Green",
    "17421": "Antivibranti 40x40 max 200 kg, kit da 4 pezzi, Kublock Yellow",
    "17426": ("Antivibranti 40x46 max 55 kg blue/green, kit da 4 pezzi, Helilock", {"no": ["colore"]}),
    "17430": ("Antivibranti 70 Sh 40x56 H.10 mm completi di viteria, kit da 4 pezzi",
              {"amb": ["«70sh» (durezza Shore?) non spiegato: lasciato nel nome"]}),
    "11215": "Kit antivibrante per mensola 40x20, confezione da 4 pezzi",
    "11222": "Kit antivibrante per mensola 40x40, confezione da 4 pezzi",
    "11102": "Kit coppia staffe componibile H.450 x P.450 mm in poliammide, modello 2.0",
    "11103": "Kit coppia staffe componibile H.450 x P.520 mm in poliammide, modello 2.0",
    "11117": ("Staffa a tetto per unità esterna L.800x480 in acciaio inox", {"mat": "acciaio inox"}),
    "11101": ("Staffa a tetto per unità esterna L.800x480 zincata", {"fin": "zincata"}),
    "11086": "Staffa con barra L.800 x H.370 x P.450 con livella, modello Newbracket",
    "11093": "Staffa con barra L.800 x H.400 x P.420 con livella, modello Newbracket",
    "11084": "Staffa con barra L.800 x H.400 x P.450, modello Star-Plastic Top",
    "11118": "Staffa con bolla 160 kg P.52 cm, modello Midi Type",
    "11100": "Staffa nera con barra L.800 x H.400 x P.420 con livella, modello Newbracket",
    "11089": "Staffa nera con barra L.800 x H.400 x P.420 con livella (francese), modello Newbracket",
    "11099": "Staffa nera con barra L.800 x H.400 x P.450 con livella (francese), modello Newbracket",
    "11085": "Staffa con bolla 150 kg P.42 cm, modello Newbracket",
    "11111/S": "Staffa 160 kg smontata P.45 cm, modello Star-Plus",
    "11081": "Staffe senza traversa 400x450 mm, modello Star-Plastic",
    "11111": ("Staffa per unità esterna 150 kg smontata P.45 cm, modello Star Inox", {"mat": "acciaio inox"}),
    # --- 020 Attrezzature vuoto / carico ---------------------------------------------------------------------------------------
    "100011": 'Attacco rapido angolato Ø5/16"F SAE',
    "100013": 'Raccordo attacco rapido angolato Ø1/4"F SAE',
    "100010": 'Raccordo attacco rapido diritto Ø5/16"F',
    "100012": 'Raccordo attacco rapido diritto Ø1/4"F SAE',
    "11442": 'Kit 3 fruste Ø5/16"x5/16" SAE, lunghezza 1,5 m',
    "17160": "Switch 7 A per stazioni di recupero cod. 11712-15-18",
    "17202": ("Adattatore per batteria Milwaukee per pompa vuoto", {"comp": "batteria Milwaukee", "amb": [TRONCA % "Pompa Vuot"]}),
    "17205": ("Adattatore per batteria Bosch per pompa vuoto", {"comp": "batteria Bosch"}),
    "17206": ("Adattatore per batteria Panasonic per pompa vuoto", {"comp": "batteria Panasonic"}),
    "17203": ("Adattatore per batteria Worx per pompa vuoto", {"comp": "batteria Worx"}),
    "17204": ("Adattatore per batteria Makita per pompa vuoto", {"comp": "batteria Makita"}),
    "11390": 'Adattatore in ottone Ø3/8"Mx1/4"F SAE con guarnizione',
    "11484": "Bilancia elettronica 50 kg, modello VES 50A",
    "11490": ("Bilancia elettronica programmabile portata 100 kg, risoluzione da 5, modello Mary 100",
              {"amb": ["«Risoluzione Da 5» troncata: unita' non scritta, lasciata nel nome"]}),
    "17101": "Condensatore di spunto 100 µF per pompe vuoto cod. 11161-63-65-67-70",
    "17132": "Condensatore di spunto 6 µF per pompe vuoto cod. 11175",
    "11312": "Depressori per tubi flessibili, confezione da 10 pezzi",
    "11437": "Kit manometri digitale universale, modello Digit-Vacuum",
    "11485": 'Elettrovalvola per pompa Ø1/4"Mx3/8"M SAE NPT',
    "11569": "Filtro per recuperatore Promax modello RG5410A",
    "11457": 'Flessibile capillare attacco Ø1/4" SAE per carico gas',
    "11899": "Gomma di protezione blu per manometri Ø80",
    "11872": "Gruppo manometrico 1 via alta pressione per gas R290, R600, R1234yf",
    "11873": "Gruppo manometrico 1 via bassa pressione per gas R290, R600, R1234yf",
    "11871": "Gruppo manometrico 1 via bassa pressione per gas R32, R410A",
    "11435": "Gruppo manometrico 4 vie per gas TR422B (R22)",
    "11431": "Gruppo manometrico 4 vie per gas R290, R600, R1234yf",
    "11433": "Gruppo manometrico 4 vie per gas R410A, R32",
    "11434": "Gruppo manometrico 4 vie per gas TR422B (R22), R407C, R410A",
    "11430": ("Gruppo manometrico 4 vie per gas R22, R407C", {"amb": [TRONCA % "R22 - R407c -"]}),
    "11305A": 'Guarnizione in PTFE flex Ø5/16" SAE, confezione da 10 pezzi',
    "11306A": 'Guarnizione verde per tubi di carica Ø5/16" SAE, confezione da 10 pezzi',
    "11310": 'Guarnizione Ø1/4" SAE, confezione da 10 pezzi',
    "11307A": 'Guarnizione in PTFE bianca Ø1/4", confezione da 10 pezzi',
    "11311": 'Guarnizione Ø3/8" SAE, confezione da 10 pezzi',
    "11307": ('Guarnizione in PTFE Ø5/16" per rubinetti 11631-11632', {"comp": "rubinetti 11631-11632"}),
    "11305": 'Guarnizione in PTFE Ø1/4" SAE, confezione da 10 pezzi',
    "11306": ("Guarnizioni verdi per fruste, confezione da 10 pezzi", {"col": "verde"}),
    "17110": "Interruttore on/off 10 A per pompe serie DS-MS e recuperatore 11715",
    "12125": "Jolly kit completo per installazione",
    "11669": "Kit 3 pezzi tubo flessibile",
    "11441": 'Kit 3 tubi di carica Ø1/4"x1/4" SAE senza rubinetto, lunghezza 1500 mm',
    "11668": ('Kit 3 tubi di carica (2 senza rubinetto Ø1/4"x5/16", 1 con rubinetto Ø1/4"x1/4") SAE, lunghezza 1500 mm, '
              'blu, rosso, giallo', {"amb": ["«B/r/y» letto come blu/rosso/giallo (blue/red/yellow): colori dei 3 tubi"]}),
    "11532": "Kit completo di gruppo manometrico 4 vie e flessibili per gas R290, R600, R1234yf",
    "11706": "Kit manifold digitale a 2 vie con vacuometro integrato + 2 sonde, modello Digipress Ultra",
    "11530": "Kit manometri 4 vie completo per gas R410A, R32",
    "11531": "Kit manometrico completo per gas R22, R407, R410",
    "12109": "Kit vuoto/carico con trolley carrellato, modello Mini Professional",
    "12103": "Kit vuoto/carico con trolley, modello Professional",
    "17162": "LED di ricambio per stazioni di recupero cod. 11712",
    "17161": "LED di ricambio per stazioni di recupero cod. 11718",
    "11637": ("Manometro alta pressione per gruppo manometrico 11435", {"amb": [TRONCA % "(tr422b-r407"]}),
    "11639": "Manometro alta pressione a bagno d'olio per gruppo manometrico 11438 (TR422B-R407C-R410A-R32)",
    "11471": "Manometro alta pressione di ricambio per gruppo manometrico 11430 (TR422B-R407C-R134a)",
    "11878": "Manometro alta pressione per gruppo manometrico 1 via (R600-R290-R1234yf)",
    "11638": "Manometro bassa pressione a bagno d'olio per gruppo manometrico 11438 (TR422B-R407C-R410A-R32)",
    "11470": "Manometro bassa pressione di ricambio per gruppo manometrico 11430 (TR422B-R407C-R134a)",
    "11896": "Manometro bassa pressione per gruppo manometrico 1 via (R410A-R32)",
    "11636": "Manometro bassa pressione per gruppo manometrico 11435 (TR422B-R407C-R410A-R32)",
    "11869": "Manometro bassa pressione per gruppo manometrico 11431 (R600-R290-R1234yf)",
    "11476": "Manometro di ricambio alta pressione per gas R410A, R32",
    "11475": "Manometro di ricambio bassa pressione per gas R410A, R32",
    "11641": "Manometro wireless 2 vie con sonde pressione/temperatura",
    "11421": "Olio estere per compressori viscosità 68, 1 l",
    "11428": "Olio estere per pompa vuoto, 1 l",
    "11426": "Olio minerale per compressori viscosità 68, 1 l",
    "11427": "Olio minerale per pompa viscosità 46, 0,5 l",
    "100015": "O-ring di ricambio tenuta filetto per raccordi 100010/11/12/13",
    "100014": "O-ring di ricambio tenuta perno per raccordi 100010/11/12/13",
    "11420": "Pompa bistadio per vuoto con vacuometro, modello RL2",
    "11175": "Pompa bistadio professionale, modello TGAS-AS-215",
    "11558": 'Pompa carica olio a pistone con attacco Ø1/4" SAE',
    "11186": "Pompa per vuoto a batteria 58 l/min, modello DS PRO-1 Li",
    "11180": ("Pompa per vuoto 170 l/min con elettrovalvola, modello DS PRO-2", {"amb": ["«Con Elettro» troncato: letto «con elettrovalvola» come le sorelle «C/elettrov»"]}),
    "11182": ("Pompa per vuoto 226 l/min con elettrovalvola, modello DS PRO-3", {"amb": ["«Con Elet» troncato: letto «con elettrovalvola» come le sorelle «C/elettrov»"]}),
    "11161": ("Pompa per vuoto 42 l/min senza elettrovalvola, modello TGAS-MS-1", {"amb": ["«Senza Elet» troncato: letto «senza elettrovalvola»"]}),
    "11163": ("Pompa per vuoto 70 l/min senza elettrovalvola, modello TGAS-MS-2", {"amb": ["«Senza Elet» troncato: letto «senza elettrovalvola»"]}),
    "11178": ("Pompa per vuoto 114 l/min con elettrovalvola, modello DS PRO-1", {"amb": ["«Con Elettro» troncato: letto «con elettrovalvola» come le sorelle «C/elettrov»"]}),
    "11184": ("Pompa per vuoto 282 l/min con elettrovalvola, modello DS PRO-4", {"amb": ["«Con Elettro» troncato: letto «con elettrovalvola» come le sorelle «C/elettrov»"]}),
    "11188": ("Pompa per vuoto 417 l/min con elettrovalvola, modello DS PRO MAX-8", {"amb": ["«C.ele» letto «con elettrovalvola» come le sorelle «C/elettrov»"]}),
    "11190": ("Pompa per vuoto 170 l/min per gas R290, modello DS PRO EX-2", {"amb": ["«170l» troncato: preso come 170 l/min (portata), come le altre pompe"]}),
    "11165": "Pompa per vuoto 42 l/min con elettrovalvola, modello TGAS-DS1",
    "11167": "Pompa per vuoto 70 l/min con elettrovalvola, modello TGAS-DS2",
    "11169": "Pompa per vuoto 128 l/min con elettrovalvola, modello TGAS-DS3",
    "11170": "Pompa per vuoto 226 l/min con elettrovalvola, modello TGAS-DS4",
    "17133": "Pulsante on/off per recuperatore 11712",
    "11389": 'Raccordo 90° Ø1/4"Fx1/8"F girevole NPT',
    "11391": 'Raccordo prolunga maschio/femmina Ø1/4" SAE',
    "11392": 'Raccordo prolunga 45° maschio/femmina Ø1/4" SAE',
    "11715": "Recuperatore, modello New VRR-12-AOS",
    "11718": "Recuperatore per gas R32, modello TGAS-REC-12 Compact",
    "11712": "Recuperatore, modello TGAS-REC-24 Compact",
    "11380": 'Riduzione in ottone Ø1/4"Mx5/16"F girevole',
    "11479": "Rubinetto 3 vie per montaggio vacuometro su pompa RL2/4/8",
    "11460": 'Rubinetto Ø1/4"F SAE girevole per uscita a 45°',
    "11630": 'Rubinetto premivalvola Ø1/4" SAE',
    "11632": 'Rubinetto premivalvola Ø5/16" SAE',
    "11401": "Sistema elettronico vuoto e carico condizionatori, modello Idea.X.13",
    "11711": "Stazione di recupero per gas refrigeranti completa di separatore, modello REC-24 Pro",
    "11713": "Stazione di recupero per gas refrigeranti completa di separatore, modello REC-36 Pro",
    "11709": ("Stazione di recupero per gas refrigeranti", {"amb": [TRONCA % "Compatib"]}),
    "11708": ("Stazione di recupero per gas refrigeranti e per gas combustibili, versione ATEX", {"amb": [TRONCA % ", C"]}),
    "11681": "Stazione di recupero, modello TGAS-REC-24/S",
    "11477": "Vacuometro elettronico, modello Supco VG64",
    "11453": 'Supporto per bombola Ø1/4" SAE',
    "11455": 'Supporto per bombola Ø5/16" SAE',
    "17104": ("Tappo carter carico olio con valvola di sovrapressione per pompa vuoto",
              {"amb": [TRONCA % "Cod. 1117" + " (codice della pompa tagliato)"]}),
    "12106": "Trolley porta strumentazione completo di riempimenti, modello Mini Professional",
    "11663": ('Tubo flessibile blu Ø1/4"x1/4" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11492": ('Tubo flessibile blu Ø1/4"x1/4" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11495": ('Tubo flessibile blu Ø1/4"x5/16" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11665": ('Tubo flessibile blu Ø5/16"x1/4" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11667": ('Tubo flessibile blu Ø5/16"x5/16" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11498": ('Tubo flessibile blu Ø5/16"x5/16" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11662": ('Tubo flessibile rosso Ø1/4"x1/4" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11491": ('Tubo flessibile rosso Ø1/4"x1/4" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11494": ('Tubo flessibile rosso Ø1/4"x5/16" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11666": ('Tubo flessibile rosso Ø5/16"x5/16" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11497": ('Tubo flessibile rosso Ø5/16"x5/16" con rubinetto, lunghezza 3 m', {"amb": [TUBOFLEX]}),
    "11664": ('Tubo flessibile rosso Ø5/16"x1/4" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11450": ('Tubo flessibile giallo per vuoto Ø1/4"x1/4" con rubinetto, lunghezza 1,5 m', {"amb": [TUBOFLEX]}),
    "11458": ('Tubo flessibile blu Ø1/4"x1/4" SAE, lunghezza 1500 mm', {"amb": [MM_SORELLE % "L. 1500"]}),
    "11449": 'Tubo flessibile blu per gas Ø1/4"x5/16" SAE',
    "11499": ('Tubo flessibile giallo Ø5/16"x5/16" SAE, lunghezza 1500 mm', {"amb": [MM_SORELLE % "L.1500"]}),
    "11459": ('Tubo flessibile rosso Ø1/4"x1/4" SAE senza rubinetto, lunghezza 1500 mm', {"amb": [MM_SORELLE % "L. 1500"]}),
    "11444": 'Tubo flessibile rosso per gas Ø1/4"x5/16" SAE',
    "11452": ('Tubo flessibile giallo per vuoto Ø1/4"x1/4", lunghezza 3000 mm', {"amb": [MM_SORELLE % "L.3000"]}),
    "11443": 'Tubo flessibile blu Ø1/4"x1/4" SAE per vuoto e carico',
    "11447": 'Tubo flessibile blu per gas R410 Ø1/4"x5/16" SAE',
    "11448": 'Tubo flessibile blu per gas R410 Ø5/16"x5/16" SAE',
    "11445": 'Tubo flessibile rosso Ø1/4"x5/16" SAE per vuoto/carico',
    "11446": 'Tubo flessibile rosso per gas R410 Ø5/16"x5/16" SAE',
    "11440": ('Tubo flessibile per gas R22, R407C, R404A, R134a Ø1/4"',
              {"amb": ["«Flex. R.» non sciolto (rosso? come le sorelle «Tubo Flex Rosso»): nessun colore"]}),
    "11474": "Vacuometro attacco radiale senza valvola di sicurezza",
    "11473": 'Vacuometro Ø80 con attacco posteriore centrale Ø1/8" NPT',
    "11480": 'Vacuometro di ricambio Ø50 attacco posteriore Ø1/8"',
    "11642": "Vacuometro smart wireless a 2 vie, modello SI-RV3",
    "12108": "Valigetta/sgabello in PP con piano mobile",
    "11704": "Ventilatore ATEX per assistenza gas infiammabili",
    "11486": "Bilancia elettronica 100 kg, modello VES-100A",
    "11654": ("Cercafughe elettronico per gas R290, R600a, idroazoto, modello TG-410", {"fluidi": "gas R290, R600a, idroazoto"}),
    # --- 025 Accessori completamento tecnico, ricambi -------------------------------------------------------------------------
    "50905": "Benda in PVC bianca, altezza 100 mm, lunghezza 25 m",
    "50907": "Benda in PVC blu, altezza 100 mm, lunghezza 25 m",
    "50906": "Benda in PVC rossa, altezza 100 mm, lunghezza 25 m",
    "11810": "Cappottina per unità esterna L.800 x P.265 x H.540",
    "11811": "Cappottina per unità esterna L.860 x P.330 x H.610",
    "11812": "Cappottina per unità esterna L.950 x P.330 x H.610",
    "11813": "Cappottina per unità esterna L.950 x P.380 x H.750",
    "11816": "Deflettore per split L.1100 x P.330",
    "50974": "Fascia adesiva anticondensa bianca",
    "50975": "Fascia adesiva anticondensa nera",
    "17441": "Gabbia di protezione taglia M L.1050 x P.650 x H.950 mm, modello Arrow",
    "17440": "Gabbia di protezione taglia S L.900 x P.450 x H.680 mm, modello Arrow",
    "17447": "Gabbia di protezione taglia L L.1150 x P.650 x H.1200 mm, modello Circle",
    "17445": "Gabbia di protezione taglia S L.900 x P.450 x H.680 mm, modello Circle",
    "17450": "Gabbia di protezione taglia S L.900 x P.450 x H.680 mm, modello Jungle",
    "17412": "Gabbia di protezione taglia L L.1150 x P.650 x H.1200 mm, modello Linea",
    "17411": "Gabbia di protezione taglia M L.1050 x P.650 x H.950 mm, modello Linea",
    "17410": "Gabbia di protezione taglia S L.900 x P.450 x H.680 mm, modello Linea",
    "17416": "Gabbia di protezione taglia M L.1050 x P.650 x H.950 mm, modello Webby",
    "17415": ("Gabbia di protezione taglia S L.900 x P.680 x H.450 mm, modello Webby",
              {"amb": ["Misure «L.900xp.680xh450mm»: profondita' e altezza scambiate rispetto alle sorelle taglia S "
                       "(«L.900xp.450xh680mm»): lasciate come scritte"]}),
    "12724": "Kit antistrappo Ø63, lunghezza 410 mm, avorio, per attraversamento muro",
    "50979": ("Nastro in alluminio H.50, lunghezza 50 m, spessore 50 µm, con supporto",
              {"amb": ["«H.50» senza unita' (mm?): lasciato nel nome", TRONCA % "Supporto"]}),
    "R00844": ("Nastro in alluminio H.50, lunghezza 50 m, spessore 50 µm, con supporto adesivato (30 µm alluminio + 2…",
               {"amb": ["«H.50» senza unita' (mm?): lasciato nel nome", TRONCA % "(30mcr Alluminio+ 2"]}),
    "50977": "Profilo adesivo coprifuga grigio, altezza 20 mm, lunghezza 20 m",
    "50976": "Profilo coprifuga bianco, altezza 20 mm, lunghezza 20 m",
    "11819": ('Protezione rubinetti 1/4"-3/8"-1/2" liquido', {"amb": ["«Liquido» in fondo non spiegato (lato liquido?): lasciato nel nome"]}),
    "11195": "Scatola di appoggio per predisposizioni esterne motocondensanti",
    "11194": "Scatola per predisposizione per esterno in metallo 200 x 600 x 80 mm",
    "11814": ("Deflettore per split trasparente, lunghezza 900 mm",
              {"amb": ["«900mm» senza nome della misura: lunghezza come il sito («900 x 300 x 3 mm (LxHxP) - SKU 11814»)"]}),
    "11643": "Telecomando universale per unità interna split",
    # --- 030 Accessori scarico condensa ------------------------------------------------------------------------------------------
    "17850": "Cassetta di scarico orizzontale con sifone a secco per predisposizione sistemi idronici",
    "11242": "Cassetta di scarico orizzontale per predisposizione sistemi idronici",
    "11823": "Giunto a T per tubo spiralato Ø16/18",
    "11822": "Giunto a T per tubo spiralato Ø18/20",
    "11818": "Giunto a Y per tubo spiralato Ø18/20",
    "11817": "Giunto a Y per tubo spiralato Ø16/18",
    "11828": "Giunto spostato per tubo spiralato Ø16/18",
    "11912": "Raccordo per scarico condensa ad espansione, kit da 5 pezzi",
    "11915": "Valvola di non ritorno Ø6 mm per tubo 11908, kit da 5 pezzi",
    "11925": "Kit fissaggio pompa serie Flow Easy Fix MF2",
    "11294": "Kit galleggiante per Simplebox e Climabox",
    "11829": ("Kit mini sifone con cassetta d'ispezione attacco Ø20", {"amb": [TRONCA % "Att. D.20m"]}),
    "11909": "Kit raccordi per collegamento (2+2+2 pezzi)",
    "62022": ("Manicotto di giunzione Ø20/25 da flessibile a rigido", {"amb": ["«Da Flex Rig.» letto «da flessibile a rigido»"]}),
    "11864": "Manicotto di giunzione maschio Ø16 mm",
    "11865": "Manicotto di giunzione maschio Ø20 mm",
    "62021": ("Manicotto di giunzione rigido-flessibile Ø20", {"amb": ["«20» senza Ø: preso come Ø20 come le sorelle (D20)"]}),
    "11820": "Manicotto di riparazione per tubo Ø20 flessibile-flessibile",
    "11946": "Minipompa completa di accessori, modello Ecoline",
    "11944": "Minipompa scarico condensa, modello Tecno Slim",
    "11945": "Minipompa, modello Tecnowater PC-12A",
    "11931": "Pompa scarico condensa, modello Nuvola Mini",
    "11940": "Pompa scarico condensa 12 l/h, modello Tecnowater PC-12B",
    "11942": "Pompa scarico condensa 36 l/h, modello Tecnowater PC-36B",
    "11838": "Pipetta scarico condensa Ø19 per unità esterna",
    "11839": "Pipetta scarico condensa Ø32 per unità esterna",
    "11905": "Pompa per scarico condensa, modello Sauermann SI-30",
    "11932": ("Pompa per scarico condensa nebulizzata in atmosfera", {"amb": [TRONCA % "In Atmosfer"]}),
    "11930": ("Pompa scarico condensa da interni, modello Flowita P.", {"amb": [TRONCA % "Flowita P."]}),
    "11947": "Pompa scarico condensa orizzontale/verticale, modello Flowatch Vision",
    "11923": "Pompa scarico condensa, modello Mini Flowatch 2",
    "11862": "Raccordo 3 vie centrale per tubo spiralato Ø16",
    "11863": "Raccordo centrale a 3 vie Ø20 mm",
    "11849": "Raccordo universale a 3 vie Ø16-18-20 mm",
    "11469": 'Rubinetto a sfera per tubi di carica Ø5/16"Fx5/16"M SAE girevole',
    "11866": "Raccordo 90° per tubo spiralato Ø16",
    "11856": "Raccordo a T per tubo spiralato Ø18",
    "11857": "Raccordo a T per tubo spiralato Ø20",
    "11855": "Raccordo a T per tubo spiralato Ø16",
    "11859": "Raccordo a Y per tubo spiralato Ø16",
    "11861": "Raccordo a Y per tubo spiralato Ø20",
    "11853": "Raccordo diritto per tubo spiralato Ø20",
    "11851": "Raccordo diritto per tubo spiralato Ø16",
    "11847": ("Raccordo rigido-flessibile Ø20x25 femmina/maschio", {"amb": ["«20 F. X 25 M.»: Ø20 femmina, Ø25 maschio"]}),
    "11848": ("Raccordo rigido-flessibile Ø20x32 femmina/maschio", {"amb": ["«20 F. X32 M.»: Ø20 femmina, Ø32 maschio"]}),
    "11846": ("Raccordo rigido-flessibile Ø24x20 femmina/maschio", {"amb": ["«24 F. X 20 M.»: Ø24 femmina, Ø20 maschio"]}),
    "11824": ("Raccordo rigido-flessibile 16x20", {"amb": ["«16x20» senza Ø ne' unita': nessun attributo, lasciato nel nome"]}),
    "62020": "Riduzione tubo rigido Ø20/25",
    "62026": "Riduzione tubo rigido Ø25/32",
    "11958": "Tubo Cristal trasparente Ø6x9 per scarico condensa, rotolo da 200 m",
    "11955": ("Tubo Cristal trasparente Ø6x9 per scarico condensa, rotolo da 25 m", {"amb": [TRONCA % "Conden"]}),
    "11956": "Tubo Cristal trasparente Ø6x9 per scarico condensa, rotolo da 50 m",
    "11902": "Pompa scarico condensa, modello Sauermann SI2750",
    "11831": "Sifone orizzontale/verticale attacco Ø22÷32 mm",
    "11850": "Sifone a secco ispezionabile attacchi Ø20 mm (solo sifone)",
    "11833": "Sifone verticale con attacchi Ø20-26-32 (solo sifone)",
    "62014": "Curva 45° femmina/femmina Ø32",
    "62011": "Curva 90° femmina/femmina Ø32",
    "62008": "Manicotto femmina/femmina Ø32",
    "62017": "Raccordo a T femmina/femmina Ø32",
    "62024": "Colla per PVC rigido in tubetto, Tangit",
    "11916": "Pompa peristaltica, modello PE 5200",
    "11957": "Tubo Ø6x9 trasparente per scarico condensa, rotolo da 100 m",
    "11908": "Tubo Ø6x9 trasparente per scarico condensa, rotolo da 5 m",
    "52009": "Tubo flessibile scarico condensa Ø16/18, rotolo da 50 m",
    "52010": "Tubo flessibile scarico condensa Ø18/20, rotolo da 50 m",
    "52008": ("Tubo in PP biestruso a doppio strato 16/18/20, rotolo da 50 m",
              {"amb": ["«16/18/20» senza Ø ne' unita' (diametri del tubo?): lasciato nel nome"]}),
    "52016": "Tubo in PVC bianco Ø18, rotolo da 25 m",
    "52015": "Tubo in PVC bianco Ø16, rotolo da 25 m",
    "52017": "Tubo in PVC bianco Ø20, rotolo da 25 m",
    "11934": "Tubo Rilsan trasparente Ø6x4 per scarico condensa, rotolo da 10 m",
    "11933": "Tubo Rilsan trasparente Ø6x4 per scarico condensa, rotolo da 50 m",
    "62003": "Tubo scarico condensa rigido Ø20, lunghezza 2 m",
    "62004": "Tubo scarico condensa rigido Ø25, lunghezza 2 m",
    "62005": "Tubo scarico condensa rigido Ø32, lunghezza 2 m",
    # --- 040 Attrezzature utensili ---------------------------------------------------------------------------------------------
    "11556": 'Allargatubi in valigetta Ø3/8"-1/2"-5/8"',
    "30451": "Cannello Map/Pro con regolatore di fiamma per bombola propilene",
    "11513": 'Cartellatrice a batteria per tubi da Ø1/4" a Ø3/4"',
    "11554": 'Chiave a cricco angolare 1/4"x3/8" e 3/16"x5/16"',
    "11519": "Chiave dinamometrica Maxi 10÷110 Nm, composta da 7 chiavi + asta",
    "30832": "Cuprex con pennello, 100 g",
    "11535": 'Curvatubi manuale a cricco per tubi da Ø3/8" a Ø7/8"',
    "11545": 'Curvatubi a pinza per Ø1/4"-5/16"-3/8"',
    "11534": ("Curvatubo manuale a cricco per tubo rame condizionamento", {"amb": ["«Cond.» letto «condizionamento» (tubo rame per condizionamento)"]}),
    "30460": "Dissipatore di calore per saldature, Chill Gel, 100 ml",
    "11524": 'Estrattore per valvole di servizio Ø1/4"-5/16" SAE',
    "11514": 'Punzone allargatubo Ø1/4"÷5/8", kit da 5 pezzi',
    "11557": ('Kit allargatubi in valigetta Ø3/8"-1/2"-5/8"', {"amb": ["«5/82» letto come 5/8 (refuso)"]}),
    "14152": "Kit completo estrattori e accessori",
    "11512": "Kit flangiatubo e sbavatubo, modello Fla-Top 45",
    "11509": ("Kit flangiatubo 45 a frizione completo di chiave a cricco, sbavatubo, tagliatubo, valigetta", {"amb": [TRONCA % "Valige"]}),
    "11508": "Kit flangiatubo con frizione, modello Big 45",
    "30450": "Kit saldatura Map/Pro: bombola con cannello a fiamma regolabile",
    "30457": "Bombole gas Map/Pro da 400 g, scatola da 12 bombole",
    "11544": 'Kit sonde piegatubi Ø1/4"-3/8"-1/2"',
    "11543": "Kit sonde piegatubi",
    "11501": "Mini tagliatubo per tubi Ø3÷16 mm",
    "11422": "Olio per cartelle spray, 200 ml",
    "OX2800": "Bombola di ossigeno 1 l caricata a 110 bar, modello OX2800",
    "11559": 'Pinza allargatubi manuale per tubi da Ø3/8" a Ø7/8"',
    "17174": 'Pinza di serraggio Ø1/2" per flangiatubo cod. 11513',
    "17173": 'Pinza di serraggio Ø3/8" per flangiatubo',
    "17175": 'Pinza di serraggio Ø5/8" per flangiatubo cod. 11513',
    "17172": 'Pinza di serraggio Ø1/4" per flangiatubo cod. 11513',
    "11414": 'Pinza foratubi con presa di pressione per tubi Ø4÷8 mm (1/8"-5/16")',
    "11413": 'Pinza schiaccia tubi per tubi da Ø1/8" a Ø3/8"',
    "11529": 'Punzone allargatubo in acciaio per Ø1/4"-5/16"-3/8"-1/2"-5/8"',
    "11505": "Rotella di ricambio per mini tagliatubi, confezione da 5 pezzi",
    "11507": "Rotella di ricambio per tagliatubo professionale da 7 a 41 mm, confezione da 5 pezzi",
    "11506": "Rotella di ricambio per tagliatubo professionale da 3 a 28 mm, confezione da 5 pezzi",
    "11516": 'Set 3 molle curvatubo esterne Ø3/8"-1/2"-5/8"',
    "11503": ('Tagliatubo per tubi Ø7÷41 mm e Ø1/4"÷1.5/8", modello L-Classic', {"amb": ["«Da1/4 A 15/8» letto 1/4\"÷1.5/8\""]}),
    "11412": ('Tagliatubo per tubi Ø1/4"÷2.1/8" (Ø6÷54 mm), modello L-Ultra', {"amb": ["«1/421/8 Mm (6  54 Mm)»: segno «÷» perso, letto 1/4\"÷2.1/8\" (6÷54 mm)"]}),
    "11411": ('Tagliatubo per tubi Ø1/8"÷1.1/4" (Ø4÷32 mm), modello M-Ultra', {"amb": ["«1/811/4 Mm (4  32 Mm)»: segno «÷» perso, letto 1/8\"÷1.1/4\" (4÷32 mm)"]}),
    "11410": ('Tagliatubo per tubi Ø1/8"÷3/4" (Ø3÷19 mm), modello S-Ultra', {"amb": ["«1/83/4mm (3  19 Mm)»: segno «÷» perso, letto 1/8\"÷3/4\" (3÷19 mm)"]}),
    "11410R": "Rotella per tagliatubo S-Ultra, confezione da 5 pezzi",
    "11522": "Chiave a forcella D.19",
    "11515": "Set 6 molle curvatubo esterne",
    "11502": 'Tagliatubo professional per tubi Ø1/8"÷1.1/8"',
    "11547": "Toglibava a stilo per tubo in rame",
    # --- 045 Sigillanti, additivi, rivelatori di perdite ---------------------------------------------------------------------
    "11432": "Adattatore per Revopro con valvola di non ritorno",
    "11259": "Bombola di idroazoto 1 l, 110 bar, Azogen",
    "11284": "Bombola di idroazoto 2,42 l, 110 bar, Azogen",
    "11226": "Bombola azoto 5 l ricaricabile piena",
    "11227": "Bombola azoto 1 l, 110 bar",
    "11248": "Bombola di azoto 2,42 l, 110 bar",
    "50320": "Cercafughe spray, Gas Control",
    "11496": "Cartuccia rivitalizzante multigas da 30 ml per Revopro",
    "11493": "Cartuccia turafalle multigas da 30 ml per Revopro",
    "11652": ("Cercafughe elettronico per gas refrigeranti", {"amb": [TRONCA % "Refrigerantimod. T"]}),
    "11655": "Cercafughe elettronico universale completo di lampada UV",
    "11627": "Premi spillo per tubo 11624 per kit azoto, confezione da 10 pezzi",
    "TR1170ALH3S": "Cool-Shot, 6 ml",
    "11721": "Detergente per traccianti fluorescenti, bombola da 400 ml",
    "TR116601": "Benda turafalle esterno per metalli per sistemi HVACR, External",
    "TR1163ALH3S": "Extreme Ultra, 6 ml",
    "554460": "Gas controller per barra DIN 1 zona, serie GA-300",
    "554461": "Gas controller per barra DIN 2 zone, serie GA-300",
    "11658N": "Cercafughe elettronico universale, modello HLD-200",
    "TR1068A24H3": "HVAC&R Brilliant, pack da 12 x 7,5 ml con adattatori",
    "11621": "Kit Air Test prova impianti azoto",
    "11429": "Pistola per iniezione chimica, Revopro",
    "554085": ("Rivelatore domestico per gas refrigeranti, applicazione multi centr…, serie H-300", {"amb": [TRONCA % "Multi Centr"]}),
    "554086": ("Rivelatore domestico per gas refrigeranti, applicazione multi centr…, serie H-300", {"amb": [TRONCA % "Multi Centr"]}),
    "554081": ("Rivelatore domestico per gas refrigeranti, applicazione puntuale, serie H-300", {"amb": [TRONCA % "Puntuale -1"]}),
    "554080": ("Rivelatore domestico per gas refrigeranti, serie H-300", {"amb": [TRONCA % "Per Gasrefrigera"]}),
    "504175": ("Rivelatore gas analogico per CH4, certificato ATEX, serie GS-220", {"fluidi": "CH4"}),
    "504179": ("Rivelatore gas analogico per R290, certificato ATEX, serie GS-220", {"fluidi": "R290"}),
    "11659": ("Sensore di ricambio per cercafughe elettronico", {"amb": [TRONCA % "Elettronico 116"]}),
    "TR1133A12H3": "Siringa singola Trace Brilliant da 7,5 ml con adattatori",
    "TR1068A12H3": "Siringa singola HVAC&R Brilliant da 7,5 ml con adattatori",
    "11564": "Kit minilampada raggi UV12",
    "11624": "Tubo giallo collegamento kit azoto 11621",
    # --- 055 Bombole gas refrigerante -------------------------------------------------------------------------------------------
    "11461": 'Adattatore per bombola 1 kg R600a Ø7/16"Fx1/4"M SAE',
    "11698": "Bombola ricaricabile vuota 12,5 l con doppio rubinetto",
    "11687": 'Bombola ricaricabile vuota 7 l Ø1/4" SAE',
    "11300": 'Raccordo Ø1/4" per bombole',
    "11309": ('Raccordo 21,8 x 1 1/4 sinistro x Ø1/4"M SAE',
              {"amb": ["«21,8 X 1 1/4 Sx»: filetto della bombola non sciolto (W21,8 x 1/14\" sinistro?): lasciato nel nome"]}),
    "11308": ('Raccordo 21,8 x 1 1/4 sinistro x Ø5/16"M SAE',
              {"amb": ["«21,8 X 1 1/4 Sx»: filetto della bombola non sciolto (W21,8 x 1/14\" sinistro?): lasciato nel nome"]}),
    "11635": 'Rubinetto Ø1/2"Fx5/16"M ACME sinistro SAE',
    "11634": 'Rubinetto Ø1/2"Fx1/4"M ACME sinistro SAE',
    "11737": "Smart tester per impianti frigoriferi, per gas R410A, R32",
    "11678": "Bombola vuota rossa per gas R32 12,5 l",
    # --- 060 Lavaggio, igienizzazione impianti ----------------------------------------------------------------------------------
    "12001": ("Becher da 1 l per dosaggio prodotti Proclean", {"no": ["compatibilita"]}),
    "11727": "Trattamento purificante schiumogeno per split, bombola da 100 ml",
    "11729": "Trattamento purificante schiumogeno per split, bombola da 400 ml",
    "11593": "Detergente pressurizzato, bombola monouso da 5 kg",
    "11619": ("Sanificante spray Blu Ocean, bombola da 150 ml", {"no": ["colore"]}),
    "11618": "Sanificante spray Fresh, bombola da 150 ml",
    "11617": "Sanificante spray Spearmint, bombola da 150 ml",
    "11620": "Sanificante spray Vaniglia, bombola da 150 ml",
    "11615": "Sanificante-igienizzante spray in bombola",
    "12024": "Igienizzante spray alcool 80%, bombola da 400 ml, Cleansi",
    "11606": "Detergente per batterie e filtri, 5 l",
    "12015": "Detergente pronto all'uso, flacone da 750 ml con spray, Easy Alcool",
    "12061": ("Detergente spray ecologico per condensatori ed evaporatori, 1 l, Easy Blue", {"amb": [TRONCA % "Evaporatori. Pro"]}),
    "12064": ("Detergente spray ad ampio spettro, 1 l, Easy Green", {"amb": [TRONCA % "Ampio Spettr"]}),
    "12067": ("Detergente spray non aggressivo ad attivazione rapida, 1 l, Easy Pink", {"amb": [TRONCA % "Per Conde"]}),
    "12012": ("Compresse effervescenti igienizzanti da 3,35 g, confezione da 1 kg, Easyclortabs", {"amb": [TRONCA % "A B"]}),
    "12028": "Liquido detergente, sgrassante, igienizzante, inodore, tanica da 5 l, Easygard",
    "12003": ("Liquido detergente igienizzante profumato, flacone da 500 ml, Easysept", {"amb": [TRONCA % "Profumato Ad"]}),
    "12008": ("Flacone da 600 ml per Medisept, con pompa spray per diluizione", {"comp": "Medisept", "no": ["confezione"]}),
    "12048": "Igienizzante mani con dispenser, flacone da 500 ml, Handy Gel",
    "12051": "Igienizzante mani in tanica per refill, tanica da 5 l, Handy Gel",
    "12057": "Idropulitrice elettrica 230 V 50/60 Hz, modello Stormy 4X",
    "12060": "Idropulitrice a batteria 18 V, modello Jet Pack",
    "12058": ("Idropulitrice elettrica 230 V 5÷10 bar 4 l/min, serbatoio 16 litri, modello Jet Pack", {"amb": [TRONCA % "Serbatoio Con"]}),
    "AB1068K01": "Pulitore profumato spray per climatizzatori, 1 l, Jab",
    "AB1068P01": ("Pulitore profumato per climatizzatori, 5 l, Jab", {"amb": [TRONCA % "Climatizzatori E"]}),
    "11590": "Kit lavaggio impianti AC a ciclo continuo",
    "11605": "Liquido detergente per unità interne ed esterne pronto uso con spruzzatore, 1 l",
    "11602": "Liquido per lavaggio tubazioni refrigeranti, tanica da 10 l, K5200",
    "11601": "Liquido per lavaggio tubazioni refrigeranti, tanica da 5 l",
    "11596": "Manichetta flessibile per by-pass per tubazioni gas refrigerante",
    "12005": "Disinfettante PMC, tanica da 5 l, Medisept",
    "12071": "Mini bobina carta, Proclean Defendo",
    "12080": "Nylon protettivo con nastro adesivo per pulizia clima, lunghezza 20 m, altezza 1,80 m",
    "12032": ("Generatore di ozono regolabile max 6 g/h per aria o acqua, Ozzy 6", {"amb": [TRONCA % "Con Amperome"]}),
    "12030": "Rilevatore di ozono portatile, Ozzy O3 Ozone Detector",
    "17241": "Pistola porta ugelli per idropulitrici Jet Pack",
    "11599": "Pistola per lavaggio tubazioni impianti di condizionamento",
    "12046": ("Cover con telaio per climatizzatore a cassetta, Proclean", {"amb": ["«Climatizzatore A Cassetto» letto «a cassetta» (refuso)"]}),
    "12042": "Kit lavaggio impianti clima, Proclean Wash",
    "17240": "Prolunga per idropulitrici Jet Pack",
    "11723": "Nebulizzatore ultrasonico + 24 flaconi Atom Liquid da 250 ml, Purezone Machine",
    "11728": "Purificante schiumogeno, bombola da 200 ml",
    "11597": "Regolatore azoto per kit lavaggio, pressione max 10 bar",
    "AB1067K01": "Pulitore alcalino delicato spray per condensatori, 1 l, Restore",
    "AB1067P01": "Pulitore alcalino delicato per condensatori, 5 l, Restore",
    "11616": "Sanificante in pastiglie, confezione da 33 pezzi",
    "12027": "Detergente disinfettante biocida, 1 l, Septogard",
    "12043": "Idropulitrice elettrica compatta, modello Stormy",
    "12045": "Cover universale per split a parete",
    "11598": "Tubo per collegamento kit lavaggio, lunghezza 600 mm",
    "17243": "Ugello a spillo per idropulitrici Jet Pack",
    "17242": "Ugello orientabile per idropulitrici Jet Pack",
    # --- 065 Raccorderia ------------------------------------------------------------------------------------------------------
    "11329": ('Raccordo a saldare ODS Ø1/4" con attacco Ø1/4"M SAE, in ottone', {"att": ('1/4"', 0.25)}),
    "11349": ('Raccordo a saldare ODS Ø1/2" con attacco Ø1/2"M SAE, in ottone', {"att": ('1/2"', 0.5)}),
    "11339": ('Raccordo a saldare ODS Ø3/8" con attacco Ø3/8"M SAE, in ottone', {"att": ('3/8"', 0.375)}),
    "11359": ('Raccordo a saldare ODS Ø5/8" con attacco Ø5/8"M SAE, in ottone', {"att": ('5/8"', 0.625)}),
    "11356": 'Bocchettone rinforzato Ø1/2" con foro Ø12,70 mm',
    "11357": 'Bocchettone rinforzato Ø5/8" con foro Ø15,88 mm',
    "11325": 'Cappuccio in rame per bocchettone Ø1/4", confezione da 10 pezzi',
    "11328": 'Cappuccio in rame per bocchettone Ø5/8", confezione da 10 pezzi',
    "11525": "Valvoline di ricambio, confezione da 10 pezzi",
    "50763": 'Curva 45° femmina/femmina Ø1" a saldare in rame',
    "11750": "Derivazione in rame per collettore 4 attacchi",
    "11752": "Derivazione in rame per collettore 8 attacchi",
    "11986": ('Filtro disidratatore Ø1/2" SAE maschio/maschio, modello 084', {"amb": [TRONCA % "Disidratatore A Se"]}),
    "11985": 'Filtro disidratatore Ø3/8" SAE maschio/maschio, modello 083',
    "11982": ('Filtro disidratatore a setaccio molecolare bidirezionale D.30 x Sp.0,9, attacco Ø1/4"M SAE',
              {"amb": [TRONCA % "Bidirezional"]}),
    "11983": 'Filtro disidratatore bidirezionale Ø1/4" SAE maschio/maschio',
    "11313": 'Guarnizione in rame autocentrante per bocchettone Ø1/4", confezione da 10 pezzi',
    "11314": 'Guarnizione in rame autocentrante per bocchettone Ø3/8", confezione da 10 pezzi',
    "11995": 'Indicatore di liquido/umidità Ø1/4" SAE maschio/femmina',
    "11996": 'Indicatore di liquido/umidità Ø3/8" SAE maschio/femmina',
    "11395": ('Kit colletto facile per tubo rame Ø1/2" Sp.0,8/1,00', {"amb": ["«Sp0,8/1,00» senza unita' (spessore del tubo in mm?): lasciato nel nome"]}),
    "11393": ('Kit colletto facile per tubo rame Ø1/4" Sp.0,8/1,00', {"amb": ["«Sp0,8/1,00» senza unita' (spessore del tubo in mm?): lasciato nel nome"]}),
    "11358": 'Prolunga tubo in rame ODS Ø3/8" con attacco Ø3/8"M SAE, lunghezza 25 cm',
    "11363": 'Prolunga tubo in rame ODS Ø1/2" con attacco Ø1/2"M SAE, lunghezza 25 cm',
    "11348": 'Prolunga tubo in rame ODS Ø1/4" SAE, lunghezza 25 cm',
    "11364": 'Prolunga tubo in rame ODS Ø5/8" con attacco Ø5/8"M SAE, lunghezza 25 cm',
    "11302": ('Raccordo Ø1/4"x1/4" NPT per pompa', {"amb": ["«1/4\" Npt-1/4\"»: NPT solo il primo lato? Filetto del secondo lato non scritto"]}),
    "11301": ('Raccordo Ø1/4"x3/8" NPT per pompa', {"amb": ["«1/4\" Npt-3/8\"»: NPT solo il primo lato? Filetto del secondo lato non scritto"]}),
    "11383": 'Raccordo lineare autoflangiante Ø1/2"x1/2" + 2 dadi',
    "11382": 'Raccordo lineare autoflangiante Ø3/8"x3/8" + 2 dadi',
    "11381": 'Raccordo autoflangiante Ø1/4"x1/4" + 2 dadi',
    "11360": 'Raccordo diritto maschio/femmina Ø1/4" SAE in ottone',
    "50926": "Sigillafiletti, 30 ml",
    "50956": "Sigillafiletti, 250 ml",
    "11749C": 'Tappo cappuccio Ø1/4" SAE per valvola di carica',
    "11751": "Derivazione a Y gas/liquido coibentata",
    "11746": "Collettore in rame a 6 attacchi",
    "11745": "Collettore in rame isolato a 4 attacchi",
    "11747": "Collettore in rame isolato a 8 attacchi",
    "11319": "Valigetta completa di raccordi a stringere e autoflangianti",
    "11749": 'Valvolina di carica Ø1/4" SAE con tubo, lunghezza 100 mm',
    # --- 070 Strumenti di misura temperatura e umidita' -------------------------------------------------------------------------
    "11581": "Datalogger termoigrometro tascabile di alta precisione, modello UT330TH",
    "11573": "Termometro digitale con sonda, modello DT15C/10",
    "11584": "Fonometro elettronico, modello Extech 407732",
    "11517": "Mini termoanemometro con sonda a distanza, modello UT361",
    "11587": "Multimetro digitale, modello DM383",
    "11589": "Multimetro digitale a pinza, modello PCI-315",
    "90029": "Prolunga supplementare, lunghezza 1 m, per telecamera modello Easy-Explorer",
    "11582": "Termoanemometro con sonda, modello SI-VV3",
    "11575": "Sonda a contatto per superficie per termometro DT15C, modello ATT57",
    "11578": "Sonda per tubo a pinza, modello TP300",
    "11574": "Sonda aria per termometro DT15C, modello ATT56",
    "11577": "Termometro per refrigerazione, condizionamento e riscaldamento, modello SDT25",
    "90028": ("Telecamera a colori con sistema wireless completa di accessori e valigetta", {"amb": [TRONCA % "Valigetta Mod."]}),
    "11562": "Termoigrometro digitale a clips Bluetooth, modello 52234",
    "11583": "Termoigrometro digitale con sonda a distanza, modello HT-305",
    "11580": "Termoigrometro elettronico, modello PCI-86",
    "R00476": "Termometro a infrarossi con puntatore laser",
    "11560": "Termometro digitale, modello SDT9",
    "11572": "Termometro digitale portatile, modello WT-2",
    "11571": "Termometro digitale tascabile con sonda, modello DT10K",
    # --- 035 Supporti e protezioni ------------------------------------------------------------------------------------------
    "11835": ("Bacinella condensa 790x390x30", {"amb": [SITO_DIVERSO % ("790x390x30", "BACINELLA 795x395x30 mm")]}),
    "11836": ("Bacinella condensa 945x425x40", {"amb": [SITO_DIVERSO % ("945x425x40", "BACINELLA 945x425x30 mm")]}),
    "11836R": ("Bacinella raccogli condensa con resistenza 940x420",
               {"amb": [SITO_DIVERSO % ("940x420", "BACINELLA CON RESISTENZA 945x425x30 mm")]}),
    "11835R": "Bacinella raccogli condensa universale con resistenza elettrica 795x395x30 mm",
    "11836SP": "Bacinella raccogli condensa universale 945x425x30 mm per supporto a pavimento",
    "11837": "Bacinella raccogli condensa per unità esterna L.850 x P.390 mm",
    "11834": "Bacinella raccogli condensa in lamiera elettrozincata L.850 x P.390 mm",
    "12114": ("Base a pavimento antivibrante in SBR P.1000 x 11", {"amb": [BASE]}),
    "12119": ("Base a pavimento antivibrante in SBR P.1000 mm x 20 mm", {"amb": [BASE]}),
    "12116": ("Base a pavimento antivibrante in SBR P.250 mm x 20 mm", {"amb": [BASE]}),
    "12123": ("Base a pavimento antivibrante in SBR P.250 mm per strutture portanti", {"amb": [BASE]}),
    "12112": ("Base a pavimento antivibrante in SBR P.450 mm x 11 mm", {"amb": [BASE]}),
    "12117": ("Base a pavimento antivibrante in SBR P.450 mm x 20 mm", {"amb": [BASE]}),
    "12124": ("Base a pavimento antivibrante in SBR P.450 mm per strutture portanti", {"amb": [BASE]}),
    "12118": ("Base a pavimento antivibrante in SBR P.600 mm x 20 mm", {"amb": [BASE]}),
    "12126": ("Base a pavimento antivibrante in SBR P.600 mm per strutture portanti", {"amb": [BASE]}),
    "12113": ("Base a pavimento antivibrante in SBR P.600 mm x 11", {"amb": [BASE]}),
    "12121": ("Mini base a pavimento antivibrante in SBR P.250 mm x 20 mm", {"amb": [BASE]}),
    "12120": ("Mini base a pavimento antivibrante in SBR P.410 mm x 11 mm", {"amb": [BASE]}),
    "12138": ("Base a pavimento Light antivibrante in SBR con scanalatura 20 mm, lunghezza 1000 mm", {"amb": [LIGHT % "P=1000mm X 20mm"]}),
    "12130": ("Base a pavimento Light antivibrante in SBR con scanalatura 11 mm, lunghezza 450 mm", {"amb": [LIGHT % "P=450mm X 11mm"]}),
    "12131": ("Base a pavimento Light antivibrante in SBR con scanalatura 11 mm, lunghezza 600 mm", {"amb": [LIGHT % "P=600mm X 11mm"]}),
    "12137": ("Base a pavimento Light antivibrante in SBR con scanalatura 20 mm, lunghezza 600 mm", {"amb": [LIGHT % "P=600mm X 20mm"]}),
    "12132": ("Base a pavimento Light antivibrante in SBR con scanalatura 11 mm, lunghezza 1000 mm", {"amb": [LIGHT % "1000x11"]}),
    "12133": ("Base a pavimento Small antivibrante in SBR L.450 x P.110 x H.90 mm x 11 mm",
              {"amb": ["«X 11mm» dopo le misure non spiegato (scanalatura 11 mm come le Light del sito?): lasciato nel nome"]}),
    "12134": ("Base a pavimento Small antivibrante in SBR L.600 x P.110 x H.90 mm x 11 mm",
              {"amb": ["«X 11mm» dopo le misure non spiegato (scanalatura 11 mm come le Light del sito?): lasciato nel nome"]}),
    "12128": ("Base di spessoramento antivibrante in SBR P.1000, altezza 110 mm", {"amb": [BASE]}),
    "12127": ("Base di spessoramento antivibrante in SBR P.600, altezza 110 mm", {"amb": [BASE]}),
    "11216": ("Base per unità esterna a pavimento, lunghezza 350 mm", {"amb": ["«350 Mm» senza nome della misura: lunghezza come il sito («350x80x90 mm»)"]}),
    "11217": ("Base per unità esterna a pavimento, lunghezza 450 mm", {"amb": ["«450 Mm» senza nome della misura: lunghezza come il sito («450x80x90 mm»)"]}),
    "11246": "Chiave di regolazione per cono a pavimento",
    "12203": ("Supporto con snodo e perno per motocondensante, confezione da 4 pezzi",
              {"amb": ["Colore: «Avorio» nel catalogo, «BIANCO» sul sito: colore non inserito (tolto dal nome)"]}),
    "12204": "Supporto nero con snodo e perno per motocondensante, confezione da 4 pezzi",
    "11245/B": "Cono antivibrante regolabile bianco per unità esterna a pavimento",
    "11245": "Cono antivibrante regolabile per unità esterna a pavimento",
    "11218": "Coppia di supporti a pavimento, lunghezza 1000 mm",
    "11264": "Coppia supporti a pavimento in PVC morbido L.1000",
    "11261": "Coppia supporti a pavimento in PVC coestruso, lunghezza 350 mm, completi di tappi e viti in plastica",
    "11243": "Coppia supporti a pavimento preformati a caldo",
    "12232": ("Staffe inox per fissaggio a pavimento, kit da 8 pezzi", {"mat": "acciaio inox", "amb": [TRONCA % "A Pav"]}),
    "11221": "Antivibranti a pavimento 40x40 mm, kit da 4 pezzi",
    "11214": ("Antivibranti a pavimento 48x20, kit da 4 pezzi", {"amb": [SITO_DIVERSO % ("48x20", "48 > 40x20 mm")]}),
    "12360": "Kit fissaggio 90° per profilo 41x41 mm per sistemi portanti",
    "12362": ("Kit fissaggio M10 per accessori su profilati 41x41 mm", {"att": ("M10", 10, "M")}),
    "12361": ("Kit fissaggio M8 per accessori su profilati 41x41 mm", {"att": ("M8", 8, "M")}),
    "12231": "Kit prolunghe, altezza 130 mm, per sistema Slot-In",
    "12358": "Kit staffa regolabile per profilo 41x41 mm per sistemi portanti",
    "12253": ("Sistema modulare L.2000 x P.1200 mm, altezza regolabile 270÷360 mm, per unità esterne", {"amb": [TRONCA % "X Unita"]}),
    "12268": ("Sistema modulare a U H.500 x L.750 mm con supporti in SBR", {"no": ["materiale"]}),
    "12252": ("Sistema modulare L.1000 x P.1200 mm, altezza regolabile 270÷360 mm, con bacinella", {"amb": [BAC]}),
    "12251": ("Sistema modulare L.1000 x P.1200 mm, altezza regolabile 270÷360 mm, per unità esterne", {"amb": [TRONCA % "Per Uni"]}),
    "12241": ("Sistema modulare L.1000 x P.1200 x H.500 mm con bacinella per unità esterne, antiscivolo", {"amb": [BAC]}),
    "12240": "Sistema modulare L.1000 x P.1200 x H.500 mm per unità esterne",
    "12254": ("Sistema modulare L.2000 x P.1200 mm, altezza regolabile 270÷360 mm, con bacinella per unità esterne, piedini regolabili",
              {"amb": [BAC, TRONCA % "Piedini Re"]}),
    "12245": ("Sistema modulare L.2000 x P.1200 x H.500 mm con bacinella per unità esterne, antiscivolo", {"amb": [BAC]}),
    "12244": "Sistema modulare L.2000 x P.1200 x H.500 mm per unità esterne, antiscivolo",
    "12255": "Sistema modulare L.3000 x P.1200 mm, altezza regolabile 270÷360 mm, per unità esterne, piedini regolabili",
    "12230": "Sistema Slot-In 790x548x158 mm standard senza vaschetta",
    "12229": ("Sistema Slot-In 790x584x158 standard senza vaschetta",
              {"amb": [SITO_DIVERSO % ("790x584x158", "SISTEMA SLOT-IN … 945x584x158 mm")]}),
    "12357": "Staffa di collegamento per profilo 41x41 mm per sistemi portanti",
    "11080": "Staffe versione metallo",
    "11082": ("Supporto a cavalletto con basi in plastica regolabile in altezza per condizionatori, in acciaio zincato",
              {"fin": "zincato", "mat": "acciaio"}),
    "11260": "Supporto a pavimento in PVC morbido L.350, confezione da 2 pezzi",
    "11262": "Supporto a pavimento in PVC morbido L.450, confezione da 2 pezzi",
    "12220": ("Supporto 300x300 mm in polipropilene per strutture", {"amb": [TRONCA % "Perstruttur"]}),
    "11249": "Supporto a base tonda regolabile per motocondensante, confezione da 2 pezzi",
    "11244": "Supporto a cono per unità esterna",
    "12139": "Supporto a pavimento single 100x100 mm, Tecno-Block",
    "12206": "Supporto antivibrante regolabile bianco con snodo 150 kg",
    "12207": "Supporto antivibrante regolabile nero con snodo 150 kg H.20",
    "12200": "Supporto antivibrante regolabile bianco 150 kg",
    "12209": "Supporto avorio regolabile con snodo e perno per motocondensante",
    "11247/B": "Supporto bianco a base quadra fisso per motocondensante, confezione da 4 pezzi",
    "11247": "Supporto nero a base quadra fisso per motocondensante, confezione da 4 pezzi",
    "12223": "Supporto 300x300 mm completo di tappeto antiscivolo",
    "12201": "Supporto nero con snodo e vite per unità esterna",
    "12210": ("Supporto nero regolabile con snodo + perno per motocondensante, confezione da 4 pezzi",
              {"amb": ["«Motocondensantzine» in fondo: parola rovinata, letta «motocondensante»"]}),
    "12356": "Tappo di chiusura 41x41 mm per profilo in acciaio per sistemi portanti",
    "12221": "Tappeto antivibrante con supporto 300x300 mm",
    "11266": "Tappo per supporto a pavimento in PVC morbido",
    "11263": "Coppia supporti a pavimento in PVC, lunghezza 450 mm",
    # --- 075 Canaline -------------------------------------------------------------------------------------------------------
    "12513": "Canalina bianca 107x77 mm, lunghezza 2000 mm, modello Venere",
    "12510": "Canalina bianca 60x57 mm, lunghezza 2000 mm, modello Venere",
    "11763": ("Canalina bianca 110x75 mm, lunghezza 2000 mm, modello Art-Eco",
              {"amb": ["Il sito la chiama «Canalina Avorio con pellicola protettiva» (RAL 9001), il catalogo «Canalina Bianca»: colore del sito non usato"]}),
    "11761": "Canalina bianca 60x45 mm, lunghezza 2000 mm, modello Art-Eco",
    "11762": "Canalina bianca 80x60 mm, lunghezza 2000 mm, modello Art-Eco",
    "12763P": "Canalina bianca con pellicola 125x75 mm, lunghezza 2000 mm, modello Eva",
    "12760P": "Canalina bianca con pellicola 35x30 mm, lunghezza 2000 mm",
    "12761P": "Canalina bianca con pellicola 65x50 mm, lunghezza 2000 mm, modello Eva",
    "12311P": "Canalina bianca con pellicola 65x50 mm, lunghezza 2000 mm, modello Sonia",
    "12854": "Canalina marrone 125x75 mm, lunghezza 2000 mm, modello Afrika",
    "12850": "Canalina marrone con pellicola 65x50 mm, lunghezza 2000 mm, modello Afrika",
    "12852": "Canalina marrone con pellicola 90x65 mm, lunghezza 2000 mm, modello Afrika",
    "12763": "Canalina bianca 125x75 mm, lunghezza 2 m, modello Eva",
    "12761": "Canalina bianca 65x50 mm, lunghezza 2 m, modello Eva",
    "12764P": "Canalina bianca con pellicola 80x60 mm, lunghezza 2 m, modello Eva",
    "12764": "Canalina bianca 80x60 mm, lunghezza 2 m, modello Eva",
    "12762": "Canalina bianca 90x65 mm, lunghezza 2 m, modello Eva",
    "12315": "Canalina bianca 125x75 mm, lunghezza 2 m, modello Sonia",
    "12760": "Canalina bianca 35x30 mm, lunghezza 2 m, modello Sonia",
    "12311": "Canalina bianca 65x50 mm, lunghezza 2 m, modello Sonia",
    "12313": "Canalina bianca 90x65 mm, lunghezza 2 m, modello Sonia",
    "12312": "Canalina bianca 80x60 mm, lunghezza 2 m, modello Sonia",
    "11882": "Fascette di cablaggio in nylon naturale 200x3,6 mm, confezione da 100 pezzi",
    "11883": "Fascette di cablaggio in nylon naturale 290x3,6 mm, confezione da 100 pezzi",
    "11881": "Fascette di cablaggio in nylon nere 290x3,6 mm, confezione da 100 pezzi",
    "12894": "Curva regolabile da 45° a 135° 65x50 mm marrone",
    "12540": "Raccordo a T per canalina 60x57 mm, modello Venere",
    "12580": "Riduzione da canalina 77x67 mm a 60x57 mm, modello Venere",
    "12814": ("Riduzione derivazione per canalina 125x80", {"amb": [RIDUZ % "125x80"]}),
    "12808": ("Riduzione derivazione per canalina 125x90", {"amb": [RIDUZ % "125x90"]}),
    "12911": ("Riduzione derivazione per canalina 125x90 marrone", {"amb": [RIDUZ % "125x90"]}),
    "12812": ("Riduzione derivazione per canalina 80x65", {"amb": [RIDUZ % "80x65"]}),
    "12807": ("Riduzione derivazione per canalina 90x65", {"amb": [RIDUZ % "90x65"]}),
    "11808": ("Riduzione derivazione per canalina 110x80, modello Art-Eco", {"amb": [RIDUZ % "110x80"]}),
    "11767": "Supporto di bloccaggio canalina 80x60 mm, modello Art-Eco",
    "11768": "Supporto di bloccaggio canalina 110x75 mm, modello Art-Eco",
    "11886": "Tassello a vite L.58 per vite truciolare 4,5÷5 mm, per cappotto",
    # --- 080 Air-Flow per VMC ------------------------------------------------------------------------------------------------
    "12629": "Adattatore rettangolare/circolare 55x110 mm Ø100 mm per VMC, Air-Flow",
    "12612": "Canale circolare Ø100 mm, lunghezza 1200 mm, per VMC, Air-Flow",
    "12611": "Canale circolare Ø100 mm, lunghezza 2000 mm, per VMC, Air-Flow",
    "12614": "Canale circolare Ø125 mm, lunghezza 1200 mm, per VMC, Air-Flow",
    "12613": "Canale circolare Ø125 mm, lunghezza 2000 mm, per VMC, Air-Flow",
    "12602": "Canale piatto rettangolare 55x110 mm per VMC, Air-Flow",
    "12601": "Canale piatto rettangolare 55x110 mm, lunghezza 2000 mm, per VMC, Air-Flow",
    "12604": "Canale piatto rettangolare 55x220 mm, lunghezza 1200 mm, per VMC, Air-Flow",
    "12603": "Canale piatto rettangolare 55x220 mm, lunghezza 2000 mm, per VMC, Air-Flow",
    "12686": "Collare rettangolare 55x110 mm per VMC, Air-Flow",
    "12687": "Collare rettangolare 55x220 mm per VMC, Air-Flow",
    "12625": "Giunto circolare Ø100 mm per VMC, Air-Flow",
    "12626": "Giunto circolare Ø125 mm per VMC, Air-Flow",
    "12621": "Giunto rettangolare 55x110 mm per VMC, Air-Flow",
    "12622": "Giunto rettangolare 55x220 mm per VMC, Air-Flow",
    "12647": "Gomito 45° rettangolare/orizzontale 55x110 mm per VMC, Air-Flow",
    "12634": "Gomito 90° rettangolare/circolare per VMC, Air-Flow",
    "12650": "Gomito 90° circolare Ø125 mm per VMC, Air-Flow",
    "12635": "Gomito 90° rettangolare/circolare 55x220 mm Ø125 mm per VMC, Air-Flow",
    "12645": "Gomito 90° rettangolare/orizzontale 55x220 mm per VMC, Air-Flow",
    "12640": ("Gomito 90° rettangolare/verticale 55x220 mm per VMC, Air-Flow", {"amb": ["«vericale» letto «verticale» (refuso, anche sul sito)"]}),
    "12639": "Gomito 90° rettangolare/verticale 55x110 mm per VMC, Air-Flow",
    "12692": "Manicotto flessibile circolare Ø125 mm, lunghezza 500 mm, per VMC, Air-Flow",
    "12696": "Manicotto flessibile rettangolare 55x110 mm, lunghezza 500 mm, per VMC, Air-Flow",
    "12697": "Manicotto flessibile rettangolare 55x220 mm, lunghezza 500 mm, per VMC, Air-Flow",
    "12668": "Raccordo a T circolare Ø100 mm per VMC, Air-Flow",
    "12669": "Raccordo a T circolare Ø125 mm per VMC, Air-Flow",
    "12673": "Raccordo a T rettangolare 55x110 mm per VMC, Air-Flow",
    "12674": "Raccordo a T rettangolare 55x220 mm per VMC, Air-Flow",
    "12678": ("Raccordo a T rettangolare con riduzione 2x55x220-1x55x110 per VMC, Air-Flow",
              {"amb": ["«2x55x220-1x55x110» senza unita' (due lati 55x220 e uno 55x110 mm, come il sito): lasciato nel nome"]}),
    "12663": "Raccordo a T rettangolare/circolare 55x110 mm Ø100 mm per VMC, Air-Flow",
    "11952": 'Supporto curva 90° per tubo Ø1/2"-5/8" Fastpipe',
    "11951": 'Supporto curva 90° per tubo Ø1/4"-3/8" Fastpipe',
    "12655": "Tappo terminale rettangolare 55x220 mm per VMC, Air-Flow",
    "12705": "Valvola di non ritorno Ø100 per VMC, Air-Flow",
    # --- 085 Barriere d'aria e VMC puntuale -----------------------------------------------------------------------------------
    "14282": ("Barriera d'aria 230 V, lunghezza 1200 mm, Tecnobreeze Frozen Wind", {"amb": [BARR, TRONCA % "230vper Ambie"]}),
    "14283": ("Barriera d'aria 230 V, lunghezza 1500 mm, Tecnobreeze Frozen Wind", {"amb": [BARR, TRONCA % "230vper Ambie"]}),
    "14281": ("Barriera d'aria 230 V, lunghezza 900 mm, Tecnobreeze Frozen Wind", {"amb": [BARR, TRONCA % "230v Per Ambien"]}),
    "14239": "Barriera d'aria L.1800, Tecnobreeze Hot Wind",
    "14204": ("Barriera d'aria, Tecnobreeze Natural Wind", {"amb": [TRONCA % "L.180" + ": lunghezza non inserita"]}),
    "14212": "Barriera d'aria L.1200, Tecnobreeze Fashion Wind",
    "14242": ("Barriera d'aria, Tecnobreeze Stealth Wind", {"amb": [TRONCA % "L120" + ": lunghezza non inserita"]}),
    "14232": ("Barriera d'aria L.1200 220 V, Tecnobreeze Hot Wind", {"amb": [TRONCA % "L.1200- 220"]}),
    "14211": "Barriera d'aria L.900, Tecnobreeze Fashion Wind",
    "14243": "Barriera d'aria L.1500, Tecnobreeze Stealth Wind",
    "14214": ("Barriera d'aria, Tecnobreeze", {"amb": [TRONCA % "L.180" + ": lunghezza non inserita"]}),
    "14221": "Barriera d'aria 230 V, lunghezza 1200 mm, Tecnobreeze Soft Wind",
    "14213": "Barriera d'aria 230 V, lunghezza 1500 mm, solo aria, con telecomando, Tecnobreeze Fashion Wind",
    "14238": "Barriera d'aria 380 V, L.1500, Tecnobreeze Hot Wind",
    "14233": "Barriera d'aria 220 V, L.1500, Tecnobreeze Hot Wind",
    "14236": "Barriera d'aria 380 V, L.900, Tecnobreeze Hot Wind",
    "14231": "Barriera d'aria 220 V, L.900, Tecnobreeze Hot Wind",
    "14202": "Barriera d'aria 230 V, lunghezza 1200 mm, solo aria, con telecomando, Tecnobreeze Natural Wind",
    "14203": "Barriera d'aria 230 V, lunghezza 1500 mm, solo aria, con telecomando, Tecnobreeze Natural Wind",
    "14201": "Barriera d'aria 230 V, lunghezza 900 mm, solo aria, con telecomando, Tecnobreeze Natural Wind",
    "14222": "Barriera d'aria 230 V, lunghezza 1500 mm, Tecnobreeze Soft Wind",
    "14241": "Barriera d'aria 230 V, lunghezza 900 mm, con telecomando, Tecnobreeze Stealth Wind",
    "14441": "VMC puntuale Ø200 con telecomando, Aire 2.0",
    "14426": ("Kit smorzatore acustico 160, Noise Damper", {"amb": ["«160» senza Ø ne' unita' (il sito dice «Ø 160 mm»): lasciato nel nome"]}),
    "14300": "Sistema VMC on-off 3 velocità, Assolo 91-1.0",
    "14391": ("Sistema VMC Ø160 con telecomando, Assolo TE-22 1.0", {"amb": [TRONCA % "Con Teleco"]}),
    "14387": ("Sistema VMC Ø100 master, Assolo TE-22 2.0", {"amb": [TRONCA % "Master Con"]}),
    "14394": ("Sistema VMC Ø160 master, Assolo TE-22 2.0", {"amb": [TRONCA % "Master Con"]}),
    "14431": "Sistema VMC puntuale con telecomando, Aire 2.0",
    "14432": "Sistema VMC wireless Ø160 con telecomando, Aire 3.0",
    "14403": "Sistema VMC Ø100 unità dipendente (slave), Spectre 2.0",
    "14404": "Sistema VMC wireless Ø100 unità dipendente (slave), Spectre 3.0",
    "14402": "Sistema VMC wireless Ø100 con telecomando, Spectre 3.0",
    "14422": "Sistema VMC wireless Ø160 con telecomando, Spectre 3.0",
    "14401": "Sistema VMC puntuale, Spectre",
    "14306": "Telecomando 2.0 per sistema VMC Assolo cod. 14302",
    "14399": "Telecomando per sistema VMC Assolo 9.1 e Assolo TE Base",
    "14386": "VMC puntuale Ø100 con telecomando, Assolo TE-22 1.0",
    "14421": "VMC puntuale con telecomando, Spectre 2.0",
}
# descrizioni riscritte prima delle regole (stesse parole del catalogo, ricomposte)
FIX = {}

ABBREV = [   # (regex sul testo minuscolo, sostituzione) nell'ordine
    (r"\bc/", "con "), (r"\bs/(?!m\b)", "senza "), (r"\bp/", "per "),
    (r"\bper ?u\.e\.l", "per unità esterna L."), (r"\bu\.e\.l", "unità esterna L."),
    (r"\bu\.e\.\s*", "unità esterna "), (r"\bu\.i\.\s*", "unità interna "),
    (r"\bmod\.\s*", "modello "), (r"\bmdo\.\s*", "modello "), (r"\bmod (?=ds\b)", "modello "),
    (r"\bdiam\.\s*", "Ø"), (r"\bd\.\s*foro\s*", "Ø foro "), (r"\bd\.\s*(?=\d)", "Ø"), (r"\bd\s?=\s*", "Ø"),
    (r"\bdiametro\s+(?=\d)", "Ø"), (r"(?<![\w.])d(?=\d)", "Ø"),
    (r"\bsald\.\s*rame\b", "a saldare in rame"), (r"\ba saldare rame\b", "a saldare in rame"),
    (r"\bracc\.\s*", "raccordo "), (r"\bracc\b", "raccordo"), (r"\bfless\.\s*", "flessibile "), (r"\bflex\.\s*", "flessibile "),
    (r"\brub\.\s*", "rubinetto "), (r"\btrasp\.\s*", "trasparente "), (r"\bb\.ca\b", "bianca"), (r"\bb\.co\b", "bianco"),
    (r"\bbca\b", "bianca"), (r"\bpredisp\.\s*", "predisposizione "), (r"\bvalig\.\s*", "valigetta "),
    (r"\bcolleg\.\s*", "collegamento "), (r"\bregolab\.\s*", "regolabile "), (r"\bregol\.\s*", "regolabile "),
    (r"\buniv\.\s*", "universale "), (r"\bisol\.\s*", "isolamento "), (r"\bcollet\.\s*", "collettore "),
    (r"\bsupp\.\s*", "supporto "), (r"\bantivibr\.\s*", "antivibrante "), (r"\bantivib\.\s*", "antivibrante "),
    (r"\bantiv\.\s*", "antivibrante "), (r"\bpav\.\s*", "pavimento "), (r"\bric\.\s*", "ricambio "),
    (r"\brettang(?:\.|\b)\s*", "rettangolare "), (r"\bcircol\.\s*", "circolare "), (r"\borizz?\.\s*", "orizzontale "),
    (r"\bispez\.\s*", "ispezione "), (r"\bsif\.\s*", "sifone "), (r"\bguarn\.\s*", "guarnizione "),
    (r"\bdeterg\.\s*", "detergente "), (r"\btubaz\.\s*", "tubazioni "), (r"\bscar\.\s*", "scarico "),
    (r"\bbomb\.\s*", "bombola "), (r"\bdigit\.\s*", "digitale "), (r"\bplast\.\s*", "plastica "),
    (r"\bacc\.\s*vernic\.", "acciaio verniciato"), (r"\ballum\.\s*", "alluminio "), (r"\belettrov\.?(?=\s|$)", "elettrovalvola"),
    (r"\bgr\.\s*manom\.\s*", "gruppo manometrico "), (r"\bgruppo man\.\s*", "gruppo manometrico "), (r"\bmis\.\s*", "misure "),
    (r"\btg\.\s*", "taglia "), (r"\bvisc\.\s*", "viscosità "), (r"\bnat\.\s*", "naturale "), (r"\bfil\.\s*", "filetto "),
    (r"\batt\.\s*rapido\b", "attacco rapido"), (r"\batt\.\s*", "attacco "), (r"\bat\.\s*(?=\d)", "attacco "),
    (r"\bp\.\s?zi\b", "pz"), (r"\bpz\.", "pz"), (r"\bcf\.\s*", "conf. "),
    (r"\bt\.\s?gas\b\s*", "tecnogas "), (r"\btecnigas\b", "tecnogas"), (r"\btgl\b\s*", "tecnogas "),
    (r"\bap/hp\b", "alta pressione"), (r"\bbp/lp\b", "bassa pressione"),
    (r"(\d)\s*gr\b\.?", r"\1°"), (r"¦", "°"),
    (r"\blt\.?\s*(?=\d)", "@LT@"), (r"(\d)\s*(?:lt|l)/(min|m|h)\b", r"\1 l/@\2@"), (r"(\d)\s*(?:lt|l)\b\.?", r"\1 l"),
    (r"\bkg\.?\s*(?=\d)", "@KG@"), (r"(\d)\s*kg\b\.?", r"\1 kg"), (r"\bmt\.?\s*(?=\d)", "@MT@"), (r"(\d)\s*mt\b\.?", r"\1 m"),
    (r"(\d)\s*mm\b\.?", r"\1 mm"), (r"\bmm\.?\s*(?=\d)", "@MM@"), (r"(\d)\s*cm\b\.?", r"\1 cm"), (r"\bcm\.?\s*(?=\d)", "@CM@"),
    (r"(\d)\s*ml\b", r"\1 ml"), (r"\bml\s*(?=\d)", "@ML@"), (r"(\d)\s*m(?=\s|$|,)", r"\1 m"),
    (r"(\d)\s*v(?=\s|$|,)", r"\1 V"), (r"(\d)\s*amp\b", r"\1 A"), (r"(\d)\s*bar\b", r"\1 bar"),
    (r"\bx\s+(?=(?:unità|u\.|tubo|tubi|mensola|gas|bombola|collegamento|montaggio|valvola|pulizia|liquido|batterie|by-pass|"
     r"installazione|pompa|pvc|profilo|accessori|cono|predisposizione|lavaggio|iniezione|vuoto|revopro|raccord|mini|t/tubo|"
     r"split|staffe|rubinetto|predisp|canalina|vmc)\b)", "per "), (r"\bblocc\.\s*", "bloccaggio "),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]


def _unita(t):
    """«@LT@5» -> «5 l», «@KG@100» -> «100 kg» ..."""
    for seg, u in (("@LT@", "l"), ("@KG@", "kg"), ("@MT@", "m"), ("@MM@", "mm"), ("@CM@", "cm"), ("@ML@", "ml")):
        t = re.sub(re.escape(seg) + r"(\d+(?:[.,]\d+)?)", r"\1 " + u, t)
    return re.sub(r"l/@(min|m)@", "l/min", t).replace("l/@h@", "l/h")


def normalizza(descr):
    t = re.sub(r"\b(45|90|135|180)\s{2,}", r"\1° ", descr)         # «°» perso nel catalogo: resta un doppio spazio
    t = " ".join(t.split())
    t = t.replace("''", "").replace("'tecnobreeze", "tecnobreeze")
    t = re.sub(r'(?<![\d/])"', "", t)                                 # virgolette intorno alle parole (non i pollici)
    t = t.lower()
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = _unita(t)
    # pollici: 1"1/8 -> 1.1/8", 1".3/8 -> 1.3/8", 3/8 -> 3/8"
    t = re.sub(r'(\d)"\s?\.?(\d/\d)', r'\1.\2"', t)
    t = re.sub(r'(?<![A-Za-wyz0-9./"])(\d\.\d/\d{1,2})(?!["\d])', r'\1"', t)        # anche dopo «x»: «3/8x1/4»
    t = re.sub(r'(?<![A-Za-wyz0-9./"])(\d{1,2})/(\d{1,2})(?![\d"/])',
               lambda m: m.group(0) + ('"' if int(m.group(2)) in (2, 4, 8, 16, 32, 64) and int(m.group(1)) < int(m.group(2))
                                       else ""), t)
    t = re.sub(r"\b([lhp])\s?[.=]\s?(?=\d)", lambda m: m.group(1).upper() + ".", t)     # «h.400», «p=1000» -> «H.400», «P.1000»
    t = re.sub(r"\s{2,}", " ", t).strip()
    return t


# ---------------------------------------------------------------------------------------------------------------------
# maiuscole
PROPRI = {
    "fastpipe": "Fastpipe", "venere": "Venere", "eva": "Eva", "sonia": "Sonia", "afrika": "Afrika", "art-eco": "Art-Eco",
    "tecnobreeze": "Tecnobreeze", "newbracket": "Newbracket", "star-plastic": "Star-Plastic", "star-plus": "Star-Plus",
    "kublock": "Kublock", "helilock": "Helilock", "climabox": "Climabox", "geniusbox": "Geniusbox", "simplebox": "Simplebox",
    "freebox": "Freebox", "flowatch": "Flowatch", "tecnowater": "Tecnowater", "nuvola": "Nuvola", "sauermann": "Sauermann",
    "tangit": "Tangit", "revopro": "Revopro", "azogen": "Azogen", "proclean": "Proclean", "medisept": "Medisept",
    "supco": "Supco", "extech": "Extech", "milwaukee": "Milwaukee", "bosch": "Bosch", "makita": "Makita",
    "panasonic": "Panasonic", "worx": "Worx", "assolo": "Assolo", "spectre": "Spectre", "aire": "Aire", "air-flow": "Air-Flow",
    "jab": "Jab", "ozzy": "Ozzy", "purezone": "Purezone", "stormy": "Stormy", "cuprex": "Cuprex", "tecnogas": "Tecnogas",
    "elica": "Elica", "digipress": "Digipress", "promax": "Promax", "mary": "Mary", "rilsan": "Rilsan", "cristal": "Cristal",
    "ecoline": "Ecoline", "flowita": "Flowita", "easy": "Easy", "cleansi": "Cleansi", "septogard": "Septogard",
    "easysept": "Easysept", "easygard": "Easygard", "easyclortabs": "Easyclortabs", "restore": "Restore", "defendo": "Defendo",
    "arrow": "Arrow", "circle": "Circle", "jungle": "Jungle", "linea": "Linea", "webby": "Webby", "milano": "Milano",
    "supergrip": "Supergrip", "chill": "Chill", "gel": "Gel", "brilliant": "Brilliant", "trace": "Trace", "external": "External",
    "extreme": "Extreme", "ultra": "Ultra", "handy": "Handy", "compact": "Compact", "professional": "Professional",
    "digit-vacuum": "Digit-Vacuum", "fla-top": "Fla-Top", "tecno-block": "Tecno-Block", "slot-in": "Slot-In",
}
SIGLE = {"sae", "npt", "ods", "acme", "pvc", "pp", "ptfe", "sbr", "uv", "vmc", "atex", "led", "din", "hvacr", "hvac&r",
         "ac", "ch4", "rr", "uv-pro", "ap", "bp", "hp", "lp", "sx", "dx", "ms", "ds", "pmc", "o3"}


GAS_NOMI = {"r134a": "R134a", "r600a": "R600a", "r1234yf": "R1234yf", "r1234ze": "R1234ze"}   # le altre sigle tutte maiuscole
FRASI_MAIUSCOLE = [(r"\bDS pro\b", "DS PRO"), (r"\bPRO-1 ?li\b", "PRO-1 Li"), (r"\bPRO-1LI\b", "PRO-1 Li"), (r"\bpro max\b", "PRO MAX"),
                   (r"\bpro (EX|MAX)-", r"PRO \1-"), (r"\ba T\b", "a T"), (r"\ba t\b", "a T"), (r"\ba y\b", "a Y"),
                   (r"\bwc\b", "WC"), (r"\bjet pack\b", "Jet Pack")]


def maiuscole(t):
    out = []
    for w in t.split(" "):
        core = w.strip(",.;:()")
        low = core.lower()
        if low in PROPRI:
            nw = w.replace(core, PROPRI[low])
        elif low in SIGLE:
            nw = w.replace(core, core.upper())
        elif re.fullmatch(r"t?r\d{2,4}[a-z]{0,2}", low):                     # gas refrigeranti R410A, R1234yf, TR422B
            nw = w.replace(core, GAS_NOMI.get(low, low.upper()))
        elif re.fullmatch(r"[\d.,]+(?:x[\d.,]+)+(?:mm|cm)?|[lhpd]\.?[\d.,]+(?:x[lhp]?\.?[\d.,]+)*(?:mm)?", low):
            nw = w                                                             # misure «790x390x30», «l.850xp390»
        elif re.search(r"\d", core) and re.search(r"[a-z]", low) and not re.search(r'(?:mm|cm|ml|kg|°|"|l/min|l/h|bar)$|^ø|^\d+[,.]?\d*[a-z]$', low):
            nw = w.replace(core, core.upper())                                 # modelli (lettere + cifre)
        else:
            nw = w
        out.append(nw)
    s = " ".join(out)
    for a, b in FRASI_MAIUSCOLE:
        s = re.sub(a, b, s)
    return s[:1].upper() + s[1:]


# ---------------------------------------------------------------------------------------------------------------------
def _poll(t):
    """'3/4"' -> 0.75, '1.1/4"' -> 1.25, '1"' -> 1.0"""
    t = t.rstrip('"')
    intero, fraz = (t.split(".", 1) if "." in t else ("", t))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


AMB_LOC = []
X_LOC = {}          # extra dell'articolo in corso (dalla tabella NOMI)
P = r'\d(?:\.\d)?/\d{1,2}"|\d"'                                          # un pollice: 1/4"  1.1/8"  1"
MFP = {"m": "maschio", "f": "femmina"}


def _mf(sigla):
    """'ff' -> 'femmina/femmina', 'mf' -> 'maschio/femmina', 'mmm' -> 'maschio/maschio/maschio'"""
    return "/".join(MFP[c] for c in sigla)


def _lati(t):
    """pollici con lettera per lato: «1/4"f. x 5/16"m.» -> «Ø1/4"Fx5/16"M»; «f.g.» = femmina girevole -> F + «girevole»"""
    lato = r'(%s)(?:\s?(sae|npt))?(?:\s?(f\.?\s?g\.|[mf](?![a-z])\.?))?' % P     # lo spazio solo con la sigla dopo
    rx = re.compile(r"(?<![\w./Ø])%s(?:\s?x\s?%s)+" % (lato, lato))

    def sost(m):
        parti = re.findall(lato, m.group(0))
        filetti = [p[1].upper() for p in parti if p[1]]
        girevole = any(p[2].replace(" ", "").startswith("f.g") for p in parti if p[2])
        s = "Ø" + "x".join(p[0] + (p[2][:1].upper() if p[2] else "") for p in parti)
        return s + ("".join(" " + f for f in dict.fromkeys(filetti))) + (" girevole" if girevole else "")
    return rx.sub(sost, t)


def _famiglie(t, cod, serie):
    """riscritture per i gruppi regolari (testo minuscolo, dopo normalizza)"""
    t = re.sub(r"^tecnogas\s+", "", t)                                 # marchio davanti al nome
    t = re.sub(r"^(raccordo|curva|rubinetto)( prolunga)? (45|90|180)(?![°\d])", r"\1\2 \3°", t)
    t = _lati(t)
    # --- raccordi in rame a saldare (Serie Raccorderia) ---------------------------------------------------------------
    m = re.match(r'^curva a saldare in rame (45|90)°? (ff|mf) (%s)$' % P, t)
    if m:
        return 'curva %s° %s Ø%s a saldare in rame' % (m.group(1), _mf(m.group(2)), m.group(3))
    m = re.match(r'^manicotto a saldare in rame (ff) (%s)$' % P, t)
    if m:
        return 'manicotto %s Ø%s a saldare in rame' % (_mf(m.group(1)), m.group(2))
    m = re.match(r'^raccordo rame a t saldare (fff) (%s)$' % P, t)
    if m:
        return 'raccordo a T %s Ø%s a saldare in rame' % (_mf(m.group(1)), m.group(2))
    m = re.match(r'^riduzione rame (ff|mf) Ø?(%s)x(%s) a saldare$' % (P, P), t)
    if m:
        return 'riduzione %s Ø%sx%s a saldare in rame' % (_mf(m.group(1)), m.group(2), m.group(3))
    # --- raccordi in PVC per lo scarico condensa ------------------------------------------------------------------------
    m = re.match(r"^(curva (?:45|90)°|manicotto|raccordo a t) (ff) Ø(\d+)$", t)
    if m:
        return "%s %s Ø%s" % (m.group(1).replace("a t", "a T"), _mf(m.group(2)), m.group(3))
    # --- raccordi in ottone (cartella) -------------------------------------------------------------------------------------
    m = re.match(r'^raccordo (diritto |90° )?ottone (mf) (%s)$' % P, t)
    if m:
        return 'raccordo %s%s Ø%s in ottone' % (m.group(1) or "", _mf(m.group(2)), m.group(3))
    m = re.match(r'^raccordo (diritto |90° )?ottone (Ø\S+)$', t)
    if m:
        return 'raccordo %s%s in ottone' % (m.group(1) or "", m.group(2))
    m = re.match(r'^raccordo mf (%s) sae diritto in ottone$' % P, t)
    if m:
        return 'raccordo diritto maschio/femmina Ø%s SAE in ottone' % m.group(1)
    m = re.match(r'^raccordo inversione rame mf (%s) 180$' % P, t)
    if m:
        return 'raccordo di inversione 180° maschio/femmina Ø%s in rame' % m.group(1)
    m = re.match(r'^tee in ottone (%s) sae m\.m\.m\.$' % P, t)
    if m:
        return 'tee maschio/maschio/maschio Ø%s SAE in ottone' % m.group(1)
    m = re.match(r'^tappo in ottone (%s) sae m\.$' % P, t)
    if m:
        return 'tappo maschio Ø%s SAE in ottone' % m.group(1)
    m = re.match(r'^bocchettone (?:da )?(%s)( cieco)?$' % P, t)
    if m:
        return 'bocchettone%s Ø%s' % (m.group(2) or "", m.group(1))
    m = re.match(r'^bocchettone ridotto da (%s) x (%s)$' % (P, P), t)
    if m:
        return 'bocchettone ridotto Ø%sx%s' % (m.group(1), m.group(2))
    m = re.match(r'^bocchettone girevole doppio (%s) sae\.?$' % P, t)
    if m:
        return 'bocchettone girevole doppio Ø%s SAE' % m.group(1)
    m = re.match(r'^guarnizione in rame (%s) conf\.\s?(\d+) pz\.?$' % P, t)
    if m:
        return 'guarnizione in rame Ø%s, confezione da %s pezzi' % (m.group(1), m.group(2))
    m = re.match(r'^valvola a sfera (%s) \((\d+,\d+) mm\)$' % P, t)
    if m:                                     # «Valvola A Sfera 1/2" (12,7mm)»: il mm va nel valore del Ø, non nel nome
        X_LOC["diam"] = ('%s (%s mm)' % (m.group(1), m.group(2)), numero(m.group(2)))
        return 'valvola a sfera Ø%s' % m.group(1)
    # --- canaline e accessori -----------------------------------------------------------------------------------------
    m = re.search(r"^(.*?) (\d+)x(\d+)\s?(marrone)?(?: modello\s?\.?\s?(art-eco|venere|eva|sonia|afrika)| (art-eco))?$", t)
    if m and serie.startswith("075") and not t.startswith(("canalina", "eva ", "sonia ")):
        mod = m.group(5) or m.group(6)
        return "%s %sx%s mm%s%s" % (m.group(1), m.group(2), m.group(3), (" " + m.group(4)) if m.group(4) else "",
                                    (", modello " + mod) if mod else "")
    # --- collari per tubi -------------------------------------------------------------------------------------------------
    m = re.match(r"^collare fissaggio (\d+)x(\d+) mm per tubi raffreddamento$", t)
    if m:
        return "collare di fissaggio %sx%s mm per tubi di raffreddamento" % (m.group(1), m.group(2))
    # --- tubi molle e testine (misura del tubo) ------------------------------------------------------------------------------
    m = re.match(r'^molla curvatubo L\.(\d+) (%s)$' % P, t)
    if m:
        return 'molla curvatubo per tubo Ø%s, lunghezza %s mm' % (m.group(2), m.group(1))
    m = re.match(r'^testina (%s) per kit allargatubi cod\. (.*)$' % P, t)
    if m:
        return 'testina Ø%s per kit allargatubi cod. %s' % (m.group(1), m.group(2))
    m = re.match(r'^curvatubo a pinza per Ø(%s)$' % P, t)
    if m:
        return 'curvatubo a pinza per tubo Ø%s' % m.group(1)
    t = re.sub(r"\bL\.(\d+(?:,\d+)?) (mm|cm|m)\b(?!\s?x)", r"lunghezza \1 \2", t)      # «L.1000 mm» da solo
    return t


# tipi in cui il pollice e' la misura del TUBO (Ø esterno), non un attacco filettato
TUBO = re.compile(r"(?i)\ba saldare\b|^(?:molla|testina|curvatubo|curvatubi|curva-tubi|pinza di serraggio|coppia matrici|tubo\b|"
                  r"rotolo|matassa|kit 2 tubi|valvola a sfera|allargatubi|kit allargatubi|punzone|kit sonde|set \d molle|"
                  r"tagliatubo|supporto curva|cartellatrice|pinza|kit colletto)")
COLORI = [(r"\bbianc[oa]\b", "bianco"), (r"\bner[oa]\b", "nero"), (r"\bgrigi[oa]\b", "grigio"), (r"\bblu\b", "blu"),
          (r"\bross[oa]\b", "rosso"), (r"\bgiall[oa]\b", "giallo"), (r"\bverd[ei]\b", "verde"), (r"\bavorio\b", "avorio"),
          (r"\bmarrone\b", "marrone"), (r"\btrasparente\b", "trasparente")]
MATERIALI = [(r"\bin acciaio inox\b|\bacciaio inox\b", "acciaio inox"), (r"\bin acciaio\b", "acciaio"), (r"\bin ottone\b", "ottone"),
             (r"\bin rame\b", "rame"), (r"\bin alluminio\b", "alluminio"), (r"\bin PVC\b", "PVC"), (r"\bin poliammide\b", "poliammide"),
             (r"\bin polipropilene\b", "polipropilene"), (r"\bin SBR\b", "SBR"), (r"\bin poliestere\b", "poliestere"),
             (r"\bin PTFE\b", "PTFE"), (r"\bin nylon\b", "nylon"), (r"\bin lamiera elettrozincata\b", "lamiera elettrozincata"),
             (r"\bin materiale plastico\b", "materiale plastico"), (r"\bin plastica\b", "plastica"), (r"\bin metallo\b", "metallo")]
GAS = r"(?:T?R\d{2,4}[A-Za-z]{0,2})"


def _num_poll_mm(p):
    return round(_poll(p) * 25.4, 2)


def _attributi(nome, cod, serie, amb):
    at = {}
    tubo = bool(TUBO.search(nome)) and not re.search(r"(?i)rubinetto|\bSAE\b|\bNPT\b|flessibil|di carica|fruste", nome)
    # --- pollici (gruppi Ø) ----------------------------------------------------------------------------------------------
    gruppi = re.findall(r'Ø((?:%s)[MF]?(?:[x÷-](?:%s)[MF]?)*)' % (P, P), nome)
    if gruppi:
        pp = [x for g in gruppi for x in re.findall(r'(%s)([MF]?)' % P, g)]
        testo = " x ".join(dict.fromkeys(p for p, _ in pp)) if len(gruppi) == 1 else " - ".join(
            dict.fromkeys(g.replace("M", "").replace("F", "").replace("x", " x ") for g in gruppi))
        if len(gruppi) == 1 and re.search(r"[÷-]", gruppi[0]):
            testo = re.sub(r"\s?([÷-])\s?", r" \1 ", gruppi[0]).replace(" - ", ", ").replace(" ÷ ", "÷")
        if tubo:
            at["diametro"] = F(testo, "descrizione", _num_poll_mm(pp[0][0]), "mm")
        else:
            at["attacco"] = F(testo, "descrizione", _poll(pp[0][0]), '"')
        lettere = [l for _, l in pp]
        if all(lettere) and len(gruppi) == 1:
            at["maschio_femmina"] = F("/".join({"M": "maschio", "F": "femmina"}[l] for l in lettere), "descrizione")
    m = re.search(r"\b((?:maschio|femmina)(?:/(?:maschio|femmina))*)\b", nome)
    if m and "maschio_femmina" not in at:
        at["maschio_femmina"] = F(m.group(1), "descrizione")
    fil = [f for f in ("SAE", "NPT", "ACME") if re.search(r"\b%s\b" % f, nome)]
    if fil:
        at["filettatura"] = F(", ".join(fil), "descrizione")
    # --- Ø in mm ---------------------------------------------------------------------------------------------------------
    m = re.search(r"Ø(\d+(?:,\d+)?)((?:[x/÷-]\d+(?:,\d+)?)*)(?:\s?mm)?(?![\d\"/]|[.,]\d)", nome)
    if m and "diametro" not in at:
        tutti = [m.group(1)] + re.findall(r"\d+(?:,\d+)?", m.group(2))
        sep = " x " if "x" in m.group(2) else ("/" if "/" in m.group(2) else ("÷" if "÷" in m.group(2) else "-"))
        at["diametro"] = F(sep.join(tutti) + " mm", "descrizione", numero(m.group(1)), "mm")
    # --- dimensioni, lunghezza, altezza -------------------------------------------------------------------------------
    m = re.search(r"\b((?:[LHP]\.)?\d+(?:,\d+)?(?:\s?x\s?(?:[LHP]\.)?\d+(?:,\d+)?)+)\s?(mm|cm)\b", nome)
    if m:
        at["dimensioni"] = F(re.sub(r"\s?x\s?", " x ", m.group(1)) + " " + m.group(2), "descrizione")
    m = re.search(r"\blunghezza (\d+(?:,\d+)?) (mm|cm|m)\b", nome)
    if m:
        n = numero(m.group(1)) * {"mm": 1, "cm": 10, "m": 1000}[m.group(2)]
        at["lunghezza"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione", n, "mm")
    m = re.search(r"\baltezza (\d+(?:,\d+)?) (mm|cm|m)\b", nome)
    if m:
        n = numero(m.group(1)) * {"mm": 1, "cm": 10, "m": 1000}[m.group(2)]
        at["altezza"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione", n, "mm")
    # --- elettrico, pressione, portata -----------------------------------------------------------------------------------
    m = re.search(r"\b(\d+(?:/\d+)?) V\b", nome)
    if m:
        at["tensione"] = F(m.group(1) + " V", "descrizione", float(m.group(1).split("/")[0]), "V")
    m = re.search(r"\b(\d+(?:/\d+)?) Hz\b", nome)
    if m:
        at["frequenza"] = F(m.group(1) + " Hz", "descrizione", float(m.group(1).split("/")[0]), "Hz")
    m = re.search(r"\b(\d+(?:,\d+)?) (W|kW)\b", nome)
    if m:
        at["potenza"] = F(m.group(1) + " " + m.group(2), "descrizione", numero(m.group(1)), m.group(2))
    m = re.search(r"\b(\d+(?:,\d+)?(?:÷\d+(?:,\d+)?)?) Nm\b", nome)
    if m:
        at["coppia"] = F(m.group(1) + " Nm", "descrizione", numero(m.group(1).split("÷")[-1]), "Nm")
    m = re.search(r"\baltezza regolabile (\d+÷\d+) mm\b", nome)
    if m:
        at["campo_regolazione"] = F(m.group(1) + " mm", "descrizione", float(m.group(1).split("÷")[1]), "mm")
    m = re.search(r"\b(\d+) attacchi\b", nome)
    if m:
        at["n_derivazioni"] = F(m.group(1), "descrizione", float(m.group(1)))
    m = re.search(r"\b(\d+(?:,\d+)?) A\b", nome)
    if m:
        at["corrente"] = F(m.group(1) + " A", "descrizione", numero(m.group(1)), "A")
    m = re.search(r"\b(\d+(?:,\d+)?(?:÷\d+(?:,\d+)?)?) bar\b", nome)
    if m:
        at["pressione"] = F(m.group(1) + " bar", "descrizione", numero(m.group(1).split("÷")[-1]), "bar")
    m = re.search(r"\b(\d+(?:,\d+)?) (l/min|l/h)\b", nome)
    if m:
        v = numero(m.group(1))
        at["portata"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione",
                          round(v * (0.06 if m.group(2) == "l/min" else 0.001), 4), "m³/h")
    # --- gas -------------------------------------------------------------------------------------------------------------
    g1 = r"%s(?: \(%s\))?" % (GAS, GAS)
    m = re.search(r"\bper gas (%s(?:(?:, | e )%s)*)" % (g1, g1), nome)
    if m:
        at["fluidi"] = F("gas " + m.group(1), "descrizione")
    m = re.search(r"\b(\d) vie\b|\b(1) via\b", nome)
    if m:
        n = m.group(1) or m.group(2)
        at["vie"] = F(n, "descrizione", float(n))
    # --- materiale (solo prima di «per …»: «cursori per staffe in poliammide» e' il materiale delle staffe), colore ---
    prima = re.split(r"\sper\s", nome)[0]
    for rx, mat in MATERIALI:
        if re.search(rx, prima):
            at["materiale"] = F(mat, "descrizione")
            break
    colori = [c for rx, c in COLORI if re.search(rx, nome, re.I)]
    if colori:
        at["colore"] = F(", ".join(colori), "descrizione")
    m = re.search(r"\bverniciat[oa]\b", nome)
    if m:
        at["finitura"] = F(m.group(0), "descrizione")
    # --- confezione ------------------------------------------------------------------------------------------------------
    m = re.search(r"\b(confezione|kit|set) da (\d+) pezzi\b", nome)
    if m:
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(2)), "pz")
    m = re.search(r"\b(rotolo|matassa|flacone|tanica|bombola|bomboletta|confezione|latta|tubetto|cartuccia|siringa|scatola|"
                  r"barattolo|sacchetto|pack) da (\d+(?:,\d+)?) (m|l|ml|kg|g)\b", nome)
    if m and "confezione" not in at:
        at["confezione"] = F(m.group(0), "descrizione", numero(m.group(2)), m.group(3))
    m = re.search(r"(?<!\d),\s*(\d+(?:,\d+)?) (ml|l|kg|g)(?=,|$)", nome)                # «Olio per cartelle spray, 100 ml»
    if m and "confezione" not in at:
        at["confezione"] = F(m.group(1) + " " + m.group(2), "descrizione", numero(m.group(1)), m.group(2))
    m = re.search(r"^Bombola\b.*?\b(\d+(?:,\d+)?) l\b", nome)                              # bombole: capacita'
    if m:
        at["volume_acqua"] = F(m.group(1) + " l", "descrizione", numero(m.group(1)), "l")
    # --- gamma / modello (in fondo dopo la virgola), compatibilita' («per …» con un modello o un codice) ----------------
    m = re.search(r",\s*((?:modello|serie) [^,]+|%s[^,]*)$" % GAMME, nome)
    if m:
        at["tipo_base"] = F(m.group(1), "descrizione")
    for x in re.finditer(r"\bper ([^,]+)", nome):
        if re.match(r"gas\b|CH4\b|%s\b" % GAS, x.group(1)):
            continue                                                          # «per gas R410A»: fluidi, non compatibilita'
        if re.search(r"\bcod\.|%s|\b[A-Z]{2,}[\w-]*\d|\b\d[\w/-]*[A-Z]{2,}|\b\d{5}\b|gruppo manometrico|\bserie [A-Z]{2,}" % GAMME, x.group(1)):
            at["compatibilita"] = F(x.group(1).strip(), "descrizione")
    m = re.search(r"\bscatola da (\d+) bombole\b", nome)
    if m:
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(1)), "pz")
    m = re.search(r"\bspessore isolante (\d+(?:,\d+)?) mm\b", nome)
    if m:
        at["coibentazione"] = F(m.group(0), "descrizione", numero(m.group(1)), "mm")
    if re.search(r"\ba saldare in rame\b", nome):
        at["tipo_raccordo"] = F("a saldare", "descrizione")
    if "diam" in X_LOC:
        at["diametro"] = F(X_LOC["diam"][0], "descrizione", X_LOC["diam"][1], "mm")
    if "att" in X_LOC:
        at["attacco"] = F(X_LOC["att"][0], "descrizione", X_LOC["att"][1], '"')
    return at


# gamme e modelli scritti senza «modello» (nomi propri del catalogo)
GAMME = (r"(?:Fastpipe(?: V2\.0)?|Tecnobreeze [A-Z][a-z]+ Wind|Kublock [A-Z][a-z]+|Helilock|Newbracket|Star-Plastic(?: Top)?|"
         r"Revopro|Jet Pack|Simplebox|Climabox|Geniusbox|Freebox|Flowatch[\w ]*|Nuvola(?: Mini)?|Proclean[\w ]*|Medisept|"
         r"Assolo[\w .-]*|Spectre[\w .-]*|Aire[\w .-]*|Air-Flow|Venere|Art-Eco|Eva|Sonia|Afrika|DS PRO[\w -]*|Azogen|Jab|"
         r"Restore|Septogard|Handy Gel|Cleansi|Easy(?:gard|sept|clortabs| Alcool| Blue| Green| Pink)|Ozzy[\w ]*|"
         r"Purezone Machine|K5200|Gas Control|External|Extreme Ultra|Tangit|Fla-Top 45)")


def _analizza(cod, descr, riga):
    amb = AMB_LOC
    serie = ((riga or {}).get("serie") or "").lower()
    x = X_LOC
    x.clear()
    if cod in NOMI:
        nome = NOMI[cod]
        if isinstance(nome, tuple):
            nome, extra = nome
            x.update(extra)
    else:
        t = normalizza(FIX.get(cod, descr))
        t = _famiglie(t, cod, serie)
        nome = maiuscole(t)
    at = _attributi(nome, cod, serie, amb)
    for k, chiave in (("mat", "materiale"), ("col", "colore"), ("tb", "tipo_base"), ("comp", "compatibilita"),
                      ("fluidi", "fluidi"), ("fin", "finitura")):
        if k in x:
            at[chiave] = F(x[k], "descrizione")
    for k in x.get("no", ()):
        at.pop(k, None)
    amb.extend(x.get("amb", ()))
    for k in ("tipo_base", "compatibilita", "confezione"):          # ogni testo che v2 deve togliere deve essere nel nome
        if k in at and at[k]["valore"].lower() not in nome.lower():
            raise ValueError("%s: %s «%s» non e' nel nome «%s»" % (cod, k, at[k]["valore"], nome))
    nome, at = fonti.integra(cod, nome, at, amb)
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza(cod, descr, riga)
    regole = [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
