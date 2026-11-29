# -*- coding: utf-8 -*-
"""Catalogo "Giuseppe Tirinnanzi" (Giuseppe Tirinnanzi S.p.A., Legnano MI, marchio GTL). 3.314 articoli di ricambi e minuteria
idrotermosanitaria, in sei Linee: 001 guarnizioni (per sedi rubinetto, raccordi, bocchettoni, flange, radiatori, pilette,
batterie e cassette WC, O-ring, morsetti e giunti per WC, membrane per scaldabagno); 010 complementi per impianti
igienico-sanitari (canotti, rosoni, tappi e catenelle, pilette e sifoni, aeratori, rompigetto, doccette e flessibili,
scarichi e tubi per lavatrice, rubinetti); 020 fissaggi (cerniere per sedili WC, fascette, collari, mensole); 030 raccorderia
e valvolame (raccordi in ottone, eccentrici, canne, rubinetti a galleggiante e sfere, valvole e resistenze per scaldabagno,
raccordi per cassoni, attacchini pieghevoli); 040 articoli tecnici e ricambi per rubinetti (cartucce ceramiche, vitoni,
maniglie, sigillanti, nastri, profili per box doccia); 050 ricambi per cassette WC di molte marche (Pucci, Catis, Oliveira,
Valsir, ITS, Jomo, Ramo, Cimm, Dal…).

Come si legge la descrizione (tutto su testo minuscolo, poi le maiuscole giuste):
  * Il nome del prodotto e' quasi sempre al PLURALE («Guarnizioni», «Canotti Cromati», «Tappi Neri»): si porta al singolare la
    prima parola e gli aggettivi che la seguono (tabelle `TESTA`, `AGG`): «Canotto cromato», «Tappo nero». «Coppie X»,
    «Serie X», «Scatole di assortimento X» restano «Coppia di X», «Serie di X», «Scatola di assortimento X» (X al plurale).
  * Abbreviazioni sciolte con `ABBREV` (Guar./Guarn./Guarniz./Grz. = guarnizioni, Racc. = raccordi, Riduz./Rid. = riduzioni,
    Rub./Rubin. = rubinetti, Gall./Gallegg. = galleggiante, Fless./Flex = flessibili, Ott./Ot./O. = ottone, Cr./Crom. =
    cromato, Luc. = lucido, Nik./Nichel. = nichelato, G.nera = gomma nera, C/ = con, S/ = senza, P/ = per, T.p./Tp =
    troppopieno, P.r. = passo rapido, Br./Broc. = broccia, Univ. = universale, Pes. = pesante, Ecc./Eccentr. = eccentrico,
    Esag. = esagonale, Sps./Spess. = spessore, Fil. = filetto, Conf.te 10 Pz. = confezione da 10 pezzi…). Dove la sigla puo'
    voler dire due cose resta com'e' (frase di ambiguita').
  * Pollici: «1"1/4», «11/4», «1 "», «1/2» (senza «"») -> «1.1/4"», «1/2"»; i lati di un attacco con le lettere «Mf 1/2"»,
    «Ff 3/4"x3/4"», «F 1/2"», «1/2"f», «M3/4"xf1"» -> attacco + maschio_femmina (in parole, solo se ogni lato ha la lettera).
    «Mm 1/2"» (senza punto, davanti a un pollice o a un filetto) = maschio/maschio, NON millimetri. Filetti fini «F22/1»,
    «M24/1», «22x1», «Mf 18/1x18/1» -> «M22x1» (unita' «M», come Neoperl/Piana). I filetti dei vitoni «24/19», «21/19» e
    simili restano nel nome (diametro/passo: nessun attributo).
  * «D.26», «D.mm.58», «Diam. Mm.26», «Diametro Mm.110» -> «Ø26»; «D.est. Mm.45» -> «Ø esterno 45 mm»; «Mm.150» -> «150 mm»,
    «Cm.12» -> «12 cm», «Mm.63 X 35 X 17 H» -> «63 x 35 x 17 mm»; «Sps. Mm.2», «Spess. Mm.3» -> «spessore 2 mm»; «Lunghezza
    Cm.47», «Lung. Cm.30» -> «lunghezza 47 cm». Misure senza unita' («D.26x250», «32x200», «Dn 100», «50x15x3»): Ø dove c'e'
    «D.», il resto resta nel nome (AMBIGUE) salvo conferma della pagina del sito (vedi tirinnanzi_fonti).
  * Materiale (ottone, rame, gomma, para, cuoio, fibra, silicone, PTFE, EPDM, NBR, SBR, PVC, ABS, polipropilene, polietilene,
    PEHD, nylon, acciaio inox, acciaio, ferro, zama, piombo, alluminio, plastica, gommatela, cartoncino, grafite, sughero…):
    solo se e' dell'articolo (non quello scritto dopo «per», «con», «dado», «maniglia»…). Finitura: cromato, lucido,
    nichelato, dorato, bronzato, ottonato, ramato, zincato, sabbiato nichelato, naturale, grezzo (ottone «nudo»/«grezzo»).
    Colore: bianco, nero, rosso, grigio, blu, giallo, trasparente, champagne…
  * Normative scritte («Uni En 549», «Uni 9264», «Din 3535», «Uni 7141», «Uni-cig 7140», «Dvgw», «Imq», «Uni-en 751/2») ->
    normativa; «Pn 10/16», «Dn 100» -> PN/DN; «1200 W» -> potenza; «4 L/min», «10 Lit/min», «Eco 6 Lt.» -> portata;
    «10 Atm.» (valvole per scaldabagno) -> taratura 10 bar? NO: atm non e' bar, resta nel nome (AMBIGUE).

Dati dal sito (origine `sito`, fonte = pagina prodotto): `giuseppe_tirinnanzi_fonti.py` collega il codice fornitore al
«cod.» dell'elenco di www.tirinnanzi.com (lo stesso codice): EAN 13, pezzi per confezione, misure della scheda.
"""
import re

from ..comuni import F, it, numero

VUOLE_RIGA = True

# --- descrizioni riscritte a mano (solo testo della descrizione, abbreviazioni sciolte) --------------------------------
FIX = {
    "794300PB": "Piombi D.12 per contatori, confezione da 1 kg",                       # «1 Kg Piombi D.12 P/contatori»
    "798003OO75": "Grasso al litio 75 ml",                                              # «Ml.75 Grasso Al Litio»
    "798211OO250": "Pasta Locher Paste 2000 Gr.250 conforme Uni-en 751/2",              # «Gr.250 Locher Paste 2000 Conf. Norme Uni-en 751/2»
    "6812TUPT": "Tubo trasparente Mm.5x8 per pulsanti pneumatici, rotolo da 500 cm",    # «Cm.500 Tubo Trasparente Mm.5x8 P/pulsanti Pneu»
    "798204OO": "Scatola Gr.450 Viky Super",                                            # «Scat. Gr.450 Viky Super»
    "798205OO": "Pasta sigillante \"kolmat Sfc\" barattolo Gr.450",
    "798207OO500": "Pasta sigillante \"racifill\" barattolo Gr.500",
    "795700OO": "Disincrostante anticalcare barattolo Gr.600 netti",
    "798001OO": "Grasso al silicone barattolo Gr.70 netti",
    "798000OO": "Grasso barattolo Gr.50",
    "798500OO250": "Pasta saldante \"saldol\" scatola Gr.200",                          # «Scatole Gr.200 Pasta Saldante "saldol"»
    "798500OO100": "Pasta saldante \"saldol\" scatola Gr.75",
    "771100OO100": "Concretekit confezione Gr.100",                                     # «Conf. Concretekit Gr.100»
    "770900OO": "Aquakit confezione Gr.57",                                             # «Confez. Gr.57 "aquakit"»
    "798101OO": "Stucco per sanitari profilato Mm.15, confezione da 150 cm",            # «Confez. Cm.150 Profilato Mm.15 Stucco P/sanitaria»
    "799800OO": "Collante PVC per scarichi confezione Gr.125 netti",
    "796202PC": "Nastro segnaletico blu per acqua, rotolo da 200 m",                    # «Rotoli Da Ml.200 Nastri Segnaletici Blu P/acqua»
    "796201PC": "Nastro segnaletico giallo per gas, rotolo da 200 m",
    "794500OO": "Garza fibravetro rotolo larghezza Cm.15x15000 lunghezza",              # «Rotoli Garza Fibravetro Largh. Cm.15x15000 Lung.»
    "793900PF1/2X12": "Nastro PTFE \"Professional Teflon Tape\" larghezza 1/2\", spessore 0,2 mm, rotolo da 15 m",
    "793900PF3/4X15": "Nastro PTFE \"Professional Teflon Tape\" larghezza 3/4\", spessore 0,2 mm, rotolo da 15 m",
    "7939TWPF3/4X15": "Nastro PTFE \"Professional\" larghezza 3/4\", spessore 0,2 mm, rotolo da 15 m",
    "793700PF1/2X12": "Nastro PTFE \"rosa\" per vapore larghezza 1/2\", spessore 0,1 mm",
    "793700PF3/4X12": "Nastro PTFE \"rosa\" per vapore larghezza 3/4\", spessore 0,1 mm",
    "OL021212": "O-ring Ø37,4x4, confezione da 5 pezzi",                                # «Confez. 5 Pz. Or D37.4x4»
    "MAMO008N": "Pistoni Mamoli Serie 4m",
    "OL601103": "Estensori fissa placca ex 601103 - new OL037104",
    "1084IDGS": "Assortimento O-ring Ideal Standard",                                   # «Assort. O Ring Ideal-st.»
    "1084GRGS": "Assortimento O-ring \"grohe\"",
    "100204TX24X6X5": "Guarnizioni gomma Tenax Da Mm. 24 X 6 X 5",
    "425100CR032X300": "Canotti cromati in ABS Diam. Mm. 32x300",                       # «Canotti Cromati In Abs Diametri Mm. 32x300»
    "V0866112": "Blocco centrale 2004/2007",
    "205300PR": "Camera d'aria per pulsanti",                                           # «Camera D Aria P/pulsanti»
    "175200PB12": "Paracolpi Sedili Wc \"f\" Mm.47x17x12h - 31 Inter.",                 # «Mm.47x17x12hx31 Inter.»
    "420": "",
}
FIX.pop("420")

# --- abbreviazioni (regex sul testo minuscolo, sostituzione), nell'ordine ------------------------------------------------
ABBREV = [
    (r"\b0tt\.", "ott."), (r"\bgommtela\b", "gommatela"), (r"\bditributore\b", "distributore"),
    (r"^gtl\s+", ""),
    # teste abbreviate
    (r"^(?:guar\.?ni|guarn\.ni)\b\s*", "guarnizioni "), (r"^(?:guar|guarn|guarniz|grz)\s?\.\s*", "guarnizioni "),
    (r"^membr\.\s*", "membrane "), (r"^(?:rac|racc)\.\s*", "raccordi "), (r"^(?:riduz|rid)\.\s*", "riduzioni "),
    (r"^riduz\s+", "riduzioni "),
    (r"^(?:rub|rubin|rubinet)\s?[.,]\s*(?:gall|galleg|gallegg)\.\s*", "rubinetti a galleggiante "),
    (r"^(?:rub|rubin|rubinet)\s?[.,]\s*galleggiante\b\s*", "rubinetti a galleggiante "),
    (r"^rubinetti a gall\.\s*", "rubinetti a galleggiante "),
    (r"^(?:rub|rubin|rubinet)\s?[.,]\s*", "rubinetti "),
    (r"^(?:fles|fless|flessib|flex)\b\.?\s*", "flessibili "), (r"^cp\.\s*", "coppie "),
    (r"^cop\.\s*(?=cerniere)", "coppie "), (r"^cop\.\s*", "coperchi "),
    (r"^(?:conf|confez)\.\s*", "confezione "), (r"^(?:assort|assortim|assortimen)\.\s*", "assortimento "),
    (r"^distanz\.\s*", "distanziatore "), (r"^estratt\.\s*", "estrattore "), (r"^pil\.\s*estr\.\s*", "piletta estraibile "),
    (r"^pil\.\s*", "piletta "), (r"^placc\.\s*", "placca "), (r"^(?:prol|prolun)\.\s*", "prolunghe "),
    (r"^pulsan\.\s*", "pulsante "), (r"^saltarel\.\s*", "saltarello "), (r"^scar\.\s*", "scarichi "), (r"^scat\.\s*", "scatola "),
    (r"^sigill\.\s*", "sigillante "), (r"^soff\.\s*", "soffione "), (r"^squadr\.\s*", "squadrette "), (r"^valv\.\s*", "valvole "),
    (r"^mecc\.\s*", "meccanismo "), (r"^morset\.\s*", "morsetto "), (r"^inser\.\s*", "inserti "), (r"^pistonc\.\s*", "pistoncino "),
    (r"^resisten\.\s*", "resistenze "), (r"^agg\.to\s*", "aggiornamento "), (r"^gal\.\s*", "galleggiante "),
    (r"^(?:gall|galleg|gallegg)\.\s*", "galleggianti "), (r"^cat\.\s*", "catena "), (r"^cuscin\.\s*", "cuscinetti "),
    (r"^giunz\.\s*", "giunzioni "), (r"^passi rapid\.\s*", "passo rapido "), (r"^tappi-prova\b", "tappi di prova"),
    (r"^supertappi-test\b", "supertappi test"), (r"^mini-centraline\b", "mini centralina"), (r"^mini-rubinetti\b", "mini rubinetto"),
    (r"^mini-rompigetto\b", "mini rompigetto"), (r"^porta-scopini\b", "portascopino"), (r"\bvalv,", "valvola"), (r"^troppo-pieno\b", "troppopieno"),
    (r"^appliques\b", "applique"), (r"^niple\b", "niples"), (r"^nipple\b", "niples"), (r"^o ring\b", "O-ring"),
    (r"^rosone\+boccola\b", "rosone e boccola"), (r"^tasto\+molla\b", "tasto e molla"), (r"^asta\+valvola\b", "asta e valvola"),
    (r"^pulsante\+leva\b", "pulsante e leva"), (r"^stick\b", "stick"),
    # dentro la frase
    (r"\bguarn(?:iz)?\.\s*", "guarnizioni "), (r"\bguar\.\s*", "guarnizioni "), (r"\bcanot\.\s*", "canotti "),
    (r"\bcan\.\s*", "canotti "), (r"\bat\.\s*conico\b", "attacco conico"), (r"\bscar\.\s*", "scarico "),
    (r"\bcat\.\s*", "catena "), (r"\bcol\.\s*", "colore "), (r"\bgiunt\.\s*", "giuntura "), (r"\brossogialla\b", "rosso-gialla"),
    (r"\braccor\.\s*", "raccordi "), (r"\brac\.\s*", "raccordi "), (r"\bassortim\.\s*", "assortimento "),
    (r"\bmag\.\s*", "maggiorato "), (r"\bpilet\.\s*", "piletta "), (r"\bbocch(?:et|ett)?\.\s*", "bocchettoni "),
    (r"(?<=wc)-", " - "), (r"\b(\d+)°\s?sh\b", r"\1 Shore"), (r"\babs cr\b\.?", "ABS @CROM@"),
    (r"\bpil\.\s*", "piletta "), (r"\bsalt\.\s*", "saltarello "), (r"\brettang\.\s*", "rettangolare "),
    (r"\bconfez\.$", "confezionato"), (r"\bcr\.(?=\W)", "@CROM@ "), (r"\bcomp\.\s*", "@COMPL@ "), (r"\bpulsan\.", "pulsante"),
    (r"\bvalv\.?(?=\s|,|$)", "valvola"), (r"\bflessib\.", "flessibile"), (r"\b(\d+)l\b", r"\1 litri"),
    (r"\brub\.\s*", "rubinetto "), (r"\brubin\.\s*", "rubinetto "), (r"\brubinett\.\s*", "rubinetti "), (r"\bfless\.", "flessibile"),
    (r"\bsup\.(?=\s|$|-)", "superiore"), (r"\bestr\.", "estraibile"), (r"\bportagom\.", "portagomma"), (r"\bp\. ?gomma\b", "portagomma"), (r"\bsifon\.", "sifonato"),
    (r"\briduz\.", "riduzione"), (r"\bdir\.", "diritto"), (r"\binfer\.", "inferiore"), (r"\binf\.", "inferiore"),
    (r"\bcom\.(?=\s)", "comando"), (r"\btrasp\.", "trasparente"), (r"\bmecc\.", "meccanica"), (r"\beccent\.", "eccentrico"),
    (r"\blavastov\.", "lavastoviglie"), (r"\bsaltar\.", "saltarello"), (r"\bnich\.", "@NIK@"), (r"\becono?m\.", "economico"),
    (r"\btelef\.", "a telefono"), (r"\bcompattab\.", "compattabile"), (r"\bscorr(?:ev)?\.", "scorrevole"), (r"\brond\.", "rondella"),
    (r"\bcalot\.", "calotta"), (r"\bpolipr\.", "polipropilene"), (r"\brovesc\.", "rovesciata"), (r"\bartist\.", "artistico"),
    (r"\bcompatib\.", "compatibile"), (r"\badatt\.", "adattatore"), (r"\btemp\.", "temperatura"), (r"\bdoc\.", "doccia"),
    (r"\bnorm\.", "normale"), (r"\brinforz\.", "rinforzato"), (r"\bautomat\.", "automatico"), (r"\ballumin\.", "alluminio"),
    (r"\btot\.", "totale"), (r"\bangol\.", "angolo"), (r"\bsinist\.", "sinistri"), (r"\bmisc\.", "miscelatore"),
    (r"\bbrev\.", "brevettato"), (r"\bcollegam\.", "collegamento"), (r"\bsollev\.", "sollevamento"), (r"\bunific\.", "unificata"),
    (r"\bser\.(?=\s)", "serie"), (r"\brisciacquam\.", "risciacquamento"), (r"\bregolaz\.", "regolazione"), (r"\bfis\.$", "fisso"),
    (r"\blitri\.", "litri"), (r"\blavatrice\.", "lavatrice"), (r"\bwc\.", "WC"),
    (r"\bgr\.\s?(\d+)", r"@GR\1@"), (r"\b(\d+)\s?gr\.?(?=\s|$)", r"@GR\1@"), (r"\bcodulo\b", "codolo"), (r"\bcoduli\b", "codoli"), (r"(\d)-(?=[a-z])", r"\1 - "), (r"\bridutt\.\s*", "riduttori "), (r"\bpress\.\s*", "pressione "),
    (r"(?<=\w)-(?=(?:con|per|senza|c/|p/|s/|ad|a)\s)", " "), (r"\b(\d+)\s?sh\b", r"\1 Shore"),
    (r"\bo\s?ring\b", "O-ring"), (r"\bo'ring\b", "O-ring"), (r"\banelli or\b", "anelli O-ring"), (r"\bor-", "O-ring - "),
    (r"\b(\d) or\b", r"\1 O-ring"), (r"\bcon or\b", "con O-ring"), (r"\+oring\b", " e O-ring"), (r"\"or\"", "O-ring"),
    (r"\bmod\.\s*s/12\b", "modello S/12"),
    (r"\bc/bat\.\s*", "con battuta "), (r"\bc/batt\.\s*", "con battuta "),
    (r"\bc/t\.p\.", "con troppopieno"), (r"\bs/t\.p\.", "senza troppopieno"), (r"\bsenza t\.p\.", "senza troppopieno"),
    (r"\bt\.p\.", "troppopieno"), (r"\btroppo[- ]pieno\b", "troppopieno"), (r"\btroppo p\.", "troppopieno"),
    (r"\b(?:ritorno|rit\.)\s*autom\.", "ritorno automatico"),
    (r"\bc/cat\b", "con catena"), (r"\bc/ros\b", "con rosetta"), (r"\bc/roset\.", "con rosetta"), (r"\bc/not\.", "con nottolino"),
    (r"\bs/not\.", "senza nottolino"), (r"\bc/nott\.", "con nottolino"), (r"\bc/girel\.", "con girello"),
    (r"\bc/cal\.\s*gir\.", "con calotta girevole "), (r"\bc/att\.", "con attacco"), (r"\bc/rac\.", "con raccordo"),
    (r"\bc/guarn\.", "con guarnizione"), (r"\bc/guar\.", "con guarnizione"), (r"\bc/placch?\.", "con placchetta"),
    (r"\bc/diff\.", "con diffusore"), (r"\bs/diff\.", "senza diffusore"), (r"\bc/cart\.", "con cartella"),
    (r"\bc/portag\.", "con portagomma"), (r"\bs/pulsan\.", "senza pulsante"), (r"\bc/pulsan\.", "con pulsante"),
    (r"\bs/coper\.", "senza coperchio"), (r"\bs/placca\b", "senza placca"),
    (r"\bc/", "con "), (r"\bs/(?!\d)", "senza "), (r"\bp/", "per "), (r"\bx (?=batterie|gruppi|termosifoni|sedili|impianti)", "per "),
    (r"\bper rub\.\s*", "per rubinetti "), (r"\bper rubin\.\s*", "per rubinetti "), (r"\bper rub\b", "per rubinetti"),
    (r"\bper cass\.\s*", "per cassette "), (r"\bper scar\.\s*", "per scarico "), (r"\bper racc\.\s*", "per raccordi "),
    (r"\bper rac\.\s*", "per raccordi "), (r"\bracc\.\s*(?=contat|gas|da|\d)", "raccordi "), (r"\brac\.(?=contat)", "raccordi "),
    (r"\bper pil\.\s*", "per pilette "), (r"\bper gal\b", "per galleggiante"), (r"\bper batt\b", "per batterie"),
    (r"\bper lav\.\s*", "@LAV@ "), (r"\bsifoni visual lav\.", "sifoni visual per lavabo "),
    (r"\bscar\.\s*lavatr\.", "scarico lavatrice"), (r"\bcarico lav\.", "carico lavatrice"), (r"\bscarico lav\.", "scarico lavatrice"),
    (r"\blavatr\.", "lavatrice"), (r"\blavat\.", "lavatrice"), (r"\blavast\.", "lavastoviglie"), (r"\basciugat\.", "asciugatrice"),
    (r"\blav-bid\b", "lavabo-bidet"), (r"\bvasc-doc\b", "vasca-doccia"), (r"\bvas\.\s*doc\.", "vasca-doccia"),
    (r"\bsottolav\.\s*", "sottolavabo "), (r"\bsottopil(?:et)?\.\s*", "sottopiletta "), (r"\bsottorub\.\s*", "sottorubinetto "),
    (r"\bconf\.te\s*(\d+)\s*pz\.?", r"@CONF\1@"), (r"\bcf\.\s*(\d+)\s*pz\.?", r"@CONF\1@"),
    (r"\bconfez\.\s*(\d+)\s*pz\.?", r"@CONF\1@"), (r"\bconfezionate a (\d+) pz\.?", r"@CONF\1@"),
    (r"\bin confezioni a (\d+) pezzi\b", r"@CONF\1@"), (r"\bin confezione da (\d+) pz\.?", r"@CONF\1@"),
    (r"\bconfezione da (\d+) pezzi\b", r"@CONF\1@"), (r"\bconfez\.ti\b", "confezionati"),
    (r"\bconf\.\s*(\d+)\s*pz\.?", r"@CONF\1@"), (r"\bin scatole da (\d+) pz\.?", r"@SCAT\1@"),
    (r"\b(\d+) pz\.(?=\s|$|-)", r"\1 pezzi"), (r"\b(\d+) pz\b", r"\1 pezzi"), (r"\bpz\.", "pezzi"),
    (r"\bott\.\s*crom?\.\s*", "ottone @CROM@ "), (r"\bot\.\s*crom?\.\s*", "ottone @CROM@ "), (r"\bo\.\s*cr\.\s*", "ottone @CROM@ "),
    (r"\bott\.crom\b", "ottone @CROM@"), (r"\bot\.crom\b", "ottone @CROM@"), (r"\bot\.crm\.\s*", "ottone @CROM@ "),
    (r"\bott\.crm\.\s*", "ottone @CROM@ "), (r"\bott\.\s*cromato\b", "ottone @CROM@"), (r"\bott\.cromato\b", "ottone @CROM@"),
    (r"\bott\.\s*luc\.\s*", "ottone lucido "), (r"\bott\.luc\.\s*", "ottone lucido "), (r"\bot\.\s*luc\.?\s*", "ottone lucido "),
    (r"\bo\.\s*luc\.\s*", "ottone lucido "), (r"\bo\.luc\.\s*", "ottone lucido "), (r"\bott\.lucido\b", "ottone lucido"),
    (r"\bott\.\s*nik\.\s*", "ottone @NIK@ "), (r"\bott\.nik\.", "ottone @NIK@"), (r"\bott\.\s*nikel\.", "ottone @NIK@"),
    (r"\bott\.nikel\.", "ottone @NIK@"), (r"\bott\.\s*nudo\b", "ottone grezzo"), (r"\bot\.nu\.", "ottone grezzo"),
    (r"\bott\.\s*sabbiato nichelato\b", "ottone sabbiato @NIK@"), (r"\bo\.\s*naturale\b", "ottone naturale"),
    (r"\bott\.\s*naturale\b", "ottone naturale"), (r"\b-ott\.\s*naturale\b", " ottone naturale"),
    (r"\bott\.\s*ricop\.\s*", "ottone ricoperto "), (r"\bott\.\s*bronzato\b", "ottone @BRONZ@"), (r"\bott\.bronzato\b", "ottone @BRONZ@"),
    (r"\bott\.\s*dorato\b", "ottone @DOR@"), (r"\bot\.giallo\b", "ottone giallo"), (r"\bott\.\s*", "ottone "), (r"\bot\.\s*", "ottone "),
    (r"\bo\.cr\.", "ottone @CROM@"),
    (r"\bmetallo cromato\b", "metallo @CROM@"), (r"\bmet\.\s*cr\.", "metallo @CROM@"), (r"\bmet\.\s*", "metallo "),
    (r"\bzama crom\.", "zama @CROM@"), (r"\bzama cr\.", "zama @CROM@"), (r"\babs crom?\.", "ABS @CROM@"), (r"\babs cromata\b", "ABS @CROM@"),
    (r"\bpvc nero\b", "PVC nero"), (r"\babs cr\b", "ABS @CROM@"),
    (r"\brame crom?\.", "rame @CROM@"), (r"\brame cromato\b", "rame @CROM@"), (r"\brame otton\.", "rame @OTTON@"),
    (r"\brame cr\.", "rame @CROM@"), (r"\brame ottonato\b", "rame @OTTON@"), (r"\brame dorato\b", "rame @DOR@"),
    (r"\bplastica cromata\b", "plastica @CROM@"), (r"\bplast\.\s*cromata\b", "plastica @CROM@"),
    (r"\bcromo\b(?!\s*lucido)", "@CROM@"), (r"\bcrom\.", "@CROM@"), (r"\bcrm\.", "@CROM@"), (r"\bcr\.(?=\s|$|-)", "@CROM@"),
    (r"\bcr\.(?=d|\d)", "@CROM@ "), (r"\bcrom\b", "@CROM@"), (r"\bcr$", "@CROM@"),
    (r"\bcromat[oaie]\b", "@CROM@"), (r"\bnik\.\s*", "@NIK@ "), (r"\bnikel\.\s*", "@NIK@ "), (r"\bnik\b", "@NIK@"),
    (r"\bnichel\.\s*", "@NIK@ "), (r"\bnichelat[oaie]\b", "@NIK@"), (r"\bnikelat[oaie]\b", "@NIK@"),
    (r"\bdorat[oaie]\b", "@DOR@"), (r"\bbronzat[oaie]\b", "@BRONZ@"), (r"\bottonat[oaie]\b", "@OTTON@"), (r"\bramat[oaie]\b", "@RAM@"),
    (r"\bzincat[oaie]\b", "@ZINC@"), (r"\bzinc\.", "@ZINC@"), (r"\bluc\.", "lucido"), (r"\blucidat[oi]\b", "lucidato"),
    (r"\bg\.\s?nera\b", "gomma nera"), (r"\bg\.\s?bianca\b", "gomma bianca"), (r"\bg\.\s?rossa\b", "gomma rossa"),
    (r"\bmat\.\s*plast(?:\.|ico)\s*", "materiale plastico "), (r"\bmater\.\s*plastico\b", "materiale plastico"),
    (r"\bmateriale plast\.\s*", "materiale plastico "), (r"\bmat\.\s*plastico\b", "materiale plastico"),
    (r"\bplast\.\s*", "plastica "), (r"\bplas\.\s*", "plastica "), (r"\bpolipropil\.\s*", "polipropilene "),
    (r"\bpoliprop\.\s*", "polipropilene "), (r"\bpolitene\b", "polietilene"), (r"\ballum\.\s*", "alluminio "),
    (r"\ball\.\s*(?=\d)", "alluminio "), (r"\bacc\.\s*inox\b", "acciaio inox"), (r"\bacc\.\s*", "acciaio "),
    (r"\bs/amianto\b", "senza amianto"), (r"\basbestosfree\b", "senza amianto"), (r"\basbestosf\b", "senza amianto"),
    (r"\b(?:univ|univer|univers)\.\s*", "universale "), (r"\bpesan\.\s*", "pesante "), (r"\bpes\.\s*", "pesante "),
    (r"\bt/pesante\b", "tipo pesante"), (r"\bmagg\.\s*", "maggiorato "), (r"\becc\.\s*", "eccentrico "),
    (r"\beccentr\.\s*", "eccentrico "), (r"\beccen\.\s*", "eccentrico "), (r"\besag\.\s*", "esagonale "), (r"\besagon\.\s*", "esagonale "),
    (r"\bregol\.\s*", "regolabile "), (r"\bregolab\.\s*", "regolabile "), (r"\borizz(?:on)?\.\s*", "orizzontale "),
    (r"\bvertic\.?\s+", "verticale "), (r"\bvert\.\s*", "verticale "), (r"\btraslat\.\s*", "a traslazione "),
    (r"\btelesc?\.\s*", "telescopico "), (r"\bteles\.\s*", "telescopico "), (r"\bprolung\.\s*", "prolungato "),
    (r"\bsabbiato\b", "sabbiato"), (r"\bsacrific\.\s*", "sacrificale "), (r"\bincas\.\s*", "incasso "), (r"\bincass\.\s*", "incasso "),
    (r"\bgirev\.\s*", "girevole "), (r"\bgir\.\s*", "girevole "), (r"\battac\.\s*", "attacco "), (r"\batt\.\s*(?=conico)", "attacco "),
    (r"\bat\.conico\b", "attacco conico"), (r"\batt\.\s*", "attacco "), (r"\blater?\.\s*", "laterale "), (r"\blat\.$", "laterale"),
    (r"\bscald(?:ab)?\.\s*", "scaldabagno "), (r"\btermosif\.\s*", "termosifoni "), (r"\bradiat\.\s*", "radiatori "),
    (r"\bcasset?\.\s*", "cassetta "), (r"\bcass\.", "cassetta "), (r"\bbatt\.\s*", "batteria "), (r"\bpuls\.\s*", "pulsante "),
    (r"\bpneu\b", "pneumatico"), (r"\bint\.(?=\s|$)", "interna"), (r"\best\.(?=\s|$)", "esterna"), (r"\bester\.\s*", "esterni "),
    (r"\b-dx\b", " destro"), (r"\b-sx\b", " sinistro"), (r"\bdx\b", "destro"), (r"\bsx\b", "sinistro"),
    (r"\brif\.to\s*", "rif. "), (r"\brif\.\s*", "rif. "), (r"\bmod\.\s*", "modello "), (r"\bcompl\.\s*", "@COMPL@ "),
    (r"\bcomplet[ieoa]\b", "@COMPL@"), (r"\btranc\.\s*", "tranciata "), (r"\bsez\.\s*", "sezione "),
    (r"\bbco\b", "bianco"), (r"\bb\.co\b", "bianco"), (r"\bb\.ca\b", "bianca"), (r"\bb\.nca\b", "bianca"), (r"\bbian\.\s*", "bianco "),
    (r"\bbianc\.\s*", "bianco "), (r"\bros\.$", "rossi"), (r"\bdeformab\.", "deformabile"), (r"\bderiv\.?\s", "derivazione "),
    (r"\brip\.\s*", "riparazione "), (r"\bripar\.\s*", "riparazione "), (r"\briparaz\.\s*", "riparazione "),
    (r"\bmanic\.\s*", "manicotto "), (r"\bmanig\.\s*", "maniglia "), (r"\bnott?ol\.\s*", "nottolino "),
    (r"\bsollevam(?:en)?\.\s*", "sollevamento "), (r"\bsoll\.\s*", "sollevamento "), (r"\bgalleggian\.\s*", "galleggiante "),
    (r"\bgallegg\.\s*", "galleggiante "), (r"\bgall\.\s*", "galleggiante "), (r"\bgalleg\.\s*", "galleggiante "),
    (r"\bsopravan\.\s*", "sopravanzo "), (r"\bcentr\.\s*", "centrale "), (r"\btrasform\.\s*", "trasformazione "),
    (r"\btrasfor\.\s*", "trasformazione "), (r"\btrasformaz\.\s*", "trasformazione "), (r"\btrasf\.\s*", "trasformazione "),
    (r"\baggior\.\s*", "aggiornamento "), (r"\bregis\.\s*", "registro "), (r"\bcombin\.\s*", "combinato "),
    (r"\bconcentr\.\s*", "concentrico "), (r"\bsost\.\s*", "sostegno "), (r"\bvaschet\.", "vaschetta"), (r"\bscomp\.\s*", "scomponibile "),
    (r"\bfiss\.\s*", "fissaggio "), (r"\bispez\.\s*", "ispezione "), (r"\bsfer\.\s*", "sferico "), (r"\bpolistirolo\b", "polistirolo"),
    (r"\borig\.\s*", "originale "), (r"\bfungh\.", "funghetti"), (r"\bboccole crom\.", "boccole @CROM@"),
    (r"\bfil\.\s*sup\.\s*", "filetto superiore "), (r"\bfil\.\s*inf\.\s*", "filetto inferiore "), (r"\bfil\.\s*", "filetto "),
    (r"\bfilet\.\s*", "filetto "), (r"\bfilett\.\s*", "filettato "), (r"\bbr\.\s*", "broccia "), (r"\bbroc\.\s*", "broccia "),
    (r"\bbrocc\.\s*", "broccia "), (r"\bpassorap\.\s*", "passo rapido "), (r"\bpass\.\s*rapido\b", "passo rapido"),
    (r"\bp\.r\.(?=\s|$|,)", "passo rapido"), (r"\bpr\.?(?=\s|$)", "passo rapido"), (r"\bpassorapido\b", "passo rapido"),
    (r"\bcapp\.\s*", "cappuccio "), (r"\bcappuc\.\s*", "cappuccio "), (r"\bstam\.\s*", "stampata "), (r"\bprolun\.\s*", "prolunga "),
    (r"\bperpendicol\.\s*", "perpendicolare "), (r"\bcrist\.\s*", "cristallo "), (r"\bantical\.", "anticalcare"),
    (r"\bfunz\.?(?=\s|$|-)", "funzioni"), (r"\bmonof\.\s*", "monoforo "), (r"\bgraf\.\s*", "graffatura "),
    (r"\bmax\.\s*", "max "), (r"\bomolog\.\s*", "omologato "), (r"\bpieg\.\s*", "pieghevole "), (r"\bcontat\.", "contatori"),
    (r"\bcontatori\b", "contatori"), (r"\bricop\.\s*", "ricoperto "), (r"\bspes\.\s*", "spessore "), (r"\bspess\.\s*", "spessore "),
    (r"\bsps\.\s*", "spessore "), (r"\blargh\.\s*", "larghezza "), (r"\blarg\.\s*", "larghezza "), (r"\balt\.\s*", "altezza "),
    (r"\blungh\.\s*", "lunghezza "), (r"\blung\.\s*", "lunghezza "), (r"\blun\.\s*", "lunghezza "), (r"\blunghi\b", "lunghezza"),
    (r"\bdisincrostan\.", "disincrostante"), (r"\brivernic\.", "riverniciare"), (r"\becon\.\s*", "economico "),
    (r"\belett\.\s*", "elettrica "), (r"\bantisvuotam\.", "antisvuotamento"), (r"\bmorbi-", "morbida"), (r"\btec\.\s*", "tecniche "),
    (r"\btec\b", "tecniche"), (r"\bstand\.\s*", "Standard "), (r"\bideal[- ]st\.", "Ideal Standard"), (r"\bid\.\s*stand\.", "Ideal Standard"),
    (r"\bideal stand\b", "Ideal Standard"), (r"\bid-stand\b", "Ideal Standard"), (r"\bf\.lli\b", "Fratelli"),
    (r"\bfais\.$", "Faismilani"), (r"\bfaismil\.", "Faismilani"), (r"\bgatt\.$", "Gattinara"), (r"\bsif\.$", "sifoide"),
    (r"\bvas\.$", "vasca"), (r"\blit\.", "litri"), (r"\blt\.", "litri"), (r"\b(\d+)lt\b", r"\1 litri"), (r"\b(\d+)l\.", r"\1 litri"),
    (r"\blit/min\b", "l/min"), (r"\bl/min\b", "l/min"), (r"\bq\.ta\b", "quantità"), (r"\bcod\.\s*", "cod. "),
    (r"\bper vapore\b", "per vapore"), (r"\bsegnalet\.", "segnaletico"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

# --- singolare della prima parola (plurale -> (singolare, genere)) -------------------------------------------------------
TESTA = {}
for _r in """accessori accessorio m|adattatori adattatore m|aeratori aeratore m|anelli anello m|anodi anodo m|astine astina f|aste asta f|
attacchi attacco m|attacchini attacchino m|barattoli barattolo m|batterie batteria f|bicchieri bicchiere m|biconi bicono m|
bocche bocca f|bocchettoni bocchettone m|borchie borchia f|bracci braccio m|braghe braga f|bulloni bullone m|buste busta f|
bustine bustina f|calotte calotta f|campane campana f|canne canna f|cannucce cannuccia f|canotti canotto m|cappucci cappuccio m|
carrucole carrucola f|cartucce cartuccia f|cestelli cestello m|chiavette chiavetta f|chiavi chiave f|coduli codolo m|
cofanetti cofanetto m|collari collare m|colonnette colonnetta f|coni cono m|controdadi controdado m|coperchi coperchio m|
copiglie copiglia f|curve curva f|curvette curvetta f|cuscinetti cuscinetto m|dadi dado m|decalcificatori decalcificatore m|
deviatori deviatore m|diffusori diffusore m|dischetti dischetto m|dischi disco m|disotturatori disotturatore m|
distanziali distanziale m|distanziatori distanziatore m|distributori distributore m|docce doccia f|doccette doccetta f|
eccentrici eccentrico m|estensori estensore m|estrattori estrattore m|fasce fascia f|fascette fascetta f|filtri filtro m|
finestre finestra f|fissaggi fissaggio m|flessibili flessibile m|forcelle forcella f|frese fresa f|galleggianti galleggiante m|
gambetti gambetto m|gattinare gattinara f|ghiere ghiera f|giunti giunto m|giunzioni giunzione f|gomiti gomito m|griglie griglia f|
grigliette griglietta f|gruppi gruppo m|guarnizioni guarnizione f|imbuti imbuto m|inserti inserto m|lastre lastra f|leve leva f|
limitatori limitatore m|maniglie maniglia f|manigliette maniglietta f|manopole manopola f|manicotti manicotto m|
mazzette mazzetta f|membrane membrana f|mensoloni mensolone m|mensole mensola f|miniaeratori miniaeratore m|molle molla f|
morsetti morsetto m|nastri nastro m|niples nipplo m|pannelli pannello m|passi passo m|pastiglie pastiglia f|pedane pedana f|
perni perno m|pezze pezza f|piastre piastra f|piattelli piattello m|pilette piletta f|piombi piombo m|pipette pipetta f|
pistole pistola f|pistoncini pistoncino m|pistoni pistone m|placche placca f|placchette placchetta f|pomoli pomolo m|
pompe pompa f|prese presa f|profili profilo m|prolunghe prolunga f|pulsanti pulsante m|raccordi raccordo m|ranelle rondella f|
resistenze resistenza f|ribaltabili ribaltabile m|riduzioni riduzione f|rinforzi rinforzo m|rosoni rosone m|rotoli rotolo m|
rubinetti rubinetto m|rullini rullino m|scarichi scarico m|scatole scatola f|scodellini scodellino m|scopini scopino m|
scorrevoli scorrevole m|sedi sede f|sedili sedile m|sfere sfera f|sifoni sifone m|smussatori smussatore m|snodi snodo m|
soffietti soffietto m|soffioni soffione m|sonde sonda f|sportelli sportello m|squadrette squadretta f|staffe staffa f|
sturabagni sturabagno m|sturatori sturatore m|supporti supporto m|tapparelli tapparello m|tappi tappo m|telai telaio m|
termocoppie termocoppia f|termostati termostato m|triangolini triangolino m|tubetti tubetto m|tubi tubo m|valvole valvola f|
valvoline valvolina f|ventose ventosa f|verghette verghetta f|viti vite f|vitoni vitone m|confezioni confezione f|
sturalavandini sturalavandino m|supertappi supertappo m|centraline centralina f|gomme gomma f|inserti inserto m|
codetta codetta f|cuscinetto cuscinetto m|frangigetto frangigetto m|rompigetto rompigetto m|copriforo copriforo m|
paracolpi paracolpi m|portagomma portagomma m|portasapone portasapone m|sturavasi sturavasi m|sturalavabo sturalavabo m|
easyflex easyflex m|fix-ring fix-ring m|alzawater alzawater m|reggitenda reggitenda m|premistoppa premistoppa m|
tubofix tubofix m|pull pull f|seeger seeger m|flap flap m|kit kit m|serie serie f|coppie coppia f|doppi doppio m|
rubinetto rubinetto m|tubo tubo m|valvola valvola f|placca placca f|pulsante pulsante m|leva leva f|gruppo gruppo m|
guarnizione guarnizione f|curva curva f|morsetto morsetto m|blocco blocco m|telaio telaio m|batteria batteria f|
coperchio coperchio m|sportello sportello m|staffa staffa f|supporto supporto m|rosone rosone m|canotto canotto m|
tappo tappo m|asta asta f|sede sede f|piletta piletta f|sfera sfera f|flessibile flessibile m|raccordo raccordo m|
codoli codolo m|codolo codolo m|scarichi scarico m|apribili apribile m|vaschette vaschetta f""".split("|"):
    _p, _s, _g = _r.split()
    TESTA[_p] = (_s, _g)

AGG_INV = set("""girevoli universali pesanti normali apribili semplici verticali orizzontali ovali rettangolari regolabili estensibili
componibili pieghevoli trasparenti flessibili scorrevoli mobili originali speciali compattabili estraibili sifoidi
fonoassorbenti""".split())
AGG = set("""cromati cromate bianchi bianche neri nere rossi rosse grigi grigie dorati dorate bronzati bronzate ottonati ottonate
ramati ramate nichelati nichelate zincati zincate lucidati lucidate nervati snodati snodate prolungati prolungate sagomati sagomate
curvi diritti diritte dritti dritte doppi doppie eccentrici eccentriche conici coniche ridotti ridotte rapidi ciechi gialli
quadri quadre tondi tonde inclinati inclinate colorati colorate piatti piatte piane interni interne esterni esterne forati forate
tranciati tranciate filettati filettate sifonati sifonate cilindriche cilindrici rovesciate rovesciati telescopiche telescopici
economici economiche maggiorati maggiorate magnetici magnetiche ceramici ceramiche termostatiche termostatici deviatrici
calibrate calibrati elastici estraibili fisse fissi compattabili concentrici stampati stampate lisci liscie bombati bombate
sacrificali tubolari blu concave grafitate piatte vulcanizzate certificate omologate sottili spesse morbide alettate
anticalcare universali adesivi adesive disotturatrici""".split()) | AGG_INV
AGG.discard("anticalcare")
STOP = {"per", "con", "senza", "da", "in", "di", "a", "ad", "al", "e", "tipo", "modello"}


def _agg(w, g):
    if w == "blu":
        return w
    if w in AGG_INV or w.endswith("atrici"):     # «disotturatrici», «deviatrici» -> «…trice» (non «eccentrici»)
        return w[:-1] + "e"
    if w.endswith("chi"):
        return w[:-3] + ("co" if g == "m" else "ca")
    if w.endswith("che"):
        return w[:-3] + "ca"
    if w.endswith("ci"):
        return w[:-2] + ("co" if g == "m" else "ca")
    if w.endswith("gi"):
        return w[:-1] + ("o" if g == "m" else "a")
    if w.endswith("gie"):
        return w[:-1] + "a"
    if w in ("doppi", "lisci"):
        return w + "o" if g == "m" else w + "a"
    if w.endswith("i"):
        return w[:-1] + ("o" if g == "m" else "a")
    if w.endswith("e"):
        return w[:-1] + "a"
    return w


def singolare(t):
    """Prima parola (e aggettivi dopo) al singolare; «coppie X» -> «coppia di X», «serie X» -> «serie di X»."""
    parole = t.split(" ")
    if len(parole) > 1 and parole[0] in ("doppi", "doppio") and parole[1] in TESTA:      # «Doppi Racc. 1"» -> «raccordo doppio»
        s, g = TESTA[parole[1]]
        return " ".join([s, "doppio" if g == "m" else "doppia"] + parole[2:]), g
    if not parole or parole[0] not in TESTA:
        return t, "m"
    s, g = TESTA[parole[0]]
    if parole[0] in ("coppie", "serie", "confezioni") or s in ("serie", "coppia", "confezione") and parole[0] in ("coppia", "serie", "confezione"):
        resto = parole[1:]
        if resto and resto[0] not in STOP and not re.match(r"[\d@\"]", resto[0]):
            return s + " di " + " ".join(resto), g
        return " ".join([s] + resto), g
    parole[0] = s
    for i in range(1, len(parole)):
        w = parole[i]
        if w in AGG:
            parole[i] = _agg(w, g)
        elif w in SALTA or w.startswith("@") and w.endswith("@"):
            continue                       # materiale o colore gia' al singolare («Guarn. Pvc Rettangolari»)
        else:
            break
    return " ".join(parole), g


SALTA = set("""pvc abs gomma para silicone nylon ottone rame acciaio inox plastica cuoio fibra ptfe epdm nbr sbr pehd zama
alluminio materiale plastico polipropilene polietilene nera nero bianca bianco rossa rosso grigia grigio lucido naturale
grezzo filtro wc""".split())


# --- pollici e filetti ------------------------------------------------------------------------------------------------
POL = r'(?:\d\.\d/\d+"|\d+/\d+"|[1-6]")'
MET = r"(?:m\d\d(?:[.,]5)?x1(?![\d,./]))"
LATO = r'(?:([mf])\s?)?(%s|%s)(?:\s?([mf])(?![a-z]))?' % (POL, MET)
COPPIA = r"(?:mf|ff|fm|mm|m|f)"
GRUPPO = re.compile(r'(?<![\w.,/"])(?:(%s)\s?(?=[\dm]))?(%s(?:\s?x\s?%s){0,2})(?:\s?x\s?(\d+(?:[.,]\d+)?)(?![\d"/.]))?'
                    r'(?:\s?(mf|ff|fm|mm)(?![a-z.]))?' % (COPPIA, LATO, LATO))
_LATO = re.compile(LATO)
MF = {"m": "maschio", "f": "femmina"}


def _poll(t):
    t = t.rstrip('"')
    intero, fraz = (t.split(".", 1) if "." in t else ("", t))
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


def pollici(t):
    t = re.sub(r'(\d) "', r'\1"', t)
    t = re.sub(r'(\d)"\s?(\d/\d)', r'\1.\2"', t)                                   # 1"1/4 -> 1.1/4"
    t = re.sub(r'(?<![\d./])([12])(1/[24])(?![\d/"])', r'\1.\2"', t)               # 11/4, 21/2 -> 1.1/4", 2.1/2"
    t = re.sub(r'(?<![\d./])([12])\.(1/[24])(?![\d/"])', r'\1.\2"', t)
    t = re.sub(r"\b1/4 giro\b", "@QGIRO@", t)
    t = re.sub(r'(?<![\d./"])(1/8|1/4|3/8|1/2|3/4|5/8)(?![\d/"])', r'\1"', t)       # pollici senza «"»
    t = t.replace('""', '"')
    t = re.sub(r'(?<![\d./"x])([1-4])(?=x\d(?:\.\d)?/\d")', r'\1"', t)              # «2x2.1/2"», «1x1/2"»
    t = re.sub(r'(?<=x)([1-4])(?![\d"./x,])(?=\s|$|m|f)', r'\1"', t) if re.search(r'\d/\d"x[1-4](?![\d"./])', t) else t
    t = t.replace("@QGIRO@", "1/4 di giro")
    # filetti fini «22/1», «16.5/1», «m 24/1», «f22/1», «24x1»
    t = re.sub(r"(?<![\d./])(\d\d(?:[.,]5)?)/1(?![\d/])", r"m\1x1", t)
    t = re.sub(r"\bm\s?m(\d\d(?:[.,]5)?x1)\b", r"m\1", t)
    t = re.sub(r"\b([mf])\s?m(\d\d(?:[.,]5)?x1)\b", r"\1 m\2", t)
    t = re.sub(r"(?<![\w.])([mf])\s(?=\d\d(?:[.,]5)?x1\b)", r"\1 m", t)
    t = re.sub(r"\bfiletto (femmina|maschio) (?=\d\dx1\b)", r"filetto \1 m", t)
    t = re.sub(r"\bm\s(\d\d(?:[.,]5)?x1)\b", r"m\1", t)
    t = re.sub(r'(?<=["\d])\s?x\s?(\d+)\s?cm\b\.?', r" @LCM\1@", t)                    # «Ff 3/8"x1/2"x120cm.»
    t = re.sub(r'(?<=["\d])\s?x\s?cm\.\s?(\d+)-(\d+)', r" lunghezza \1÷\2 cm", t)       # «Ff 1/2"x1/2"xcm.150-200»
    t = re.sub(r"°mm\b", "° mm", t)
    return t


def gruppi(t, at):
    """Riscrive gli attacchi («ff 3/4"x3/4"», «m 1/2"», «1/2"f», «m22x1») in «Ø3/4"x3/4"», «M22x1» e li registra."""
    poll, metr, mfs = [], [], []

    def _g(m):
        pre, corpo = m.group(1), m.group(2)
        coda, post = m.group(len(m.groups()) - 1), m.group(len(m.groups()))
        unita_mm = bool(coda and post == "mm")      # «1"x60 Mm.»: il «mm» e' l'unita' della misura, non maschio/maschio
        if unita_mm:
            post = None
        if pre == "mm" and not re.match(r"\d", corpo) and not corpo.startswith("m"):
            return m.group(0)
        lati = list(_LATO.finditer(corpo))
        lettere = []
        pezzi = []
        for x in lati:
            v = x.group(2)
            if v.startswith("m") and "x1" in v:
                metr.append("M" + v[1:].replace(".", ","))
                pezzi.append("M" + v[1:].replace(".", ","))
            else:
                poll.append(v)
                pezzi.append(v)
            lettere.append(x.group(1) or x.group(3))
        coppia = pre if pre and len(pre) == 2 else (post if post and len(post) == 2 else None)
        mf = None
        if coppia and len(coppia) == len(pezzi) or (coppia and len(pezzi) == 1 and coppia in ("mf", "ff", "mm", "fm")):
            mf = "/".join(MF[c] for c in coppia)
        elif coppia and len(pezzi) == 3 and len(coppia) == 2:
            mf = "/".join(MF[c] for c in coppia)          # «mf 1/2"x1/2"x15»: il terzo e' una misura
        elif pre and len(pre) == 1 and len(pezzi) == 1:
            mf = MF[pre]
        elif all(lettere) and lettere:
            mf = "/".join(MF[c] for c in lettere)
        elif pre and len(pre) == 1 and lettere[0] is None and all(lettere[1:]):
            mf = "/".join([MF[pre]] + [MF[c] for c in lettere[1:]])
        if mf:
            mfs.append(mf)
        r = "x".join(("Ø" + p) if not p.startswith("M") else p for p in pezzi)
        r = r.replace("xØ", "x")
        if unita_mm:
            return (" " if m.start() > 0 else "") + r + ((" " + mf) if mf else "") + " x %s mm" % coda.replace(".", ",")
        if coda:
            r += "@X%s@" % coda.replace(".", ",")
        return (" " if m.start() > 0 else "") + r + ((" " + mf) if mf else "")

    t = GRUPPO.sub(_g, t)
    if poll:
        at["attacco"] = F(" x ".join(dict.fromkeys(poll)) if len(poll) <= 3 else " x ".join(poll[:3]), "descrizione",
                          _poll(poll[0]), '"')
        if metr:
            at["attacco"] = F(" x ".join(list(dict.fromkeys(poll)) + metr), "descrizione", _poll(poll[0]), '"')
    elif metr:
        at["attacco"] = F(" x ".join(metr), "descrizione", numero(metr[0][1:].split("x")[0]), "M")
    if mfs:
        at["maschio_femmina"] = F(mfs[0], "descrizione")
    return t


# --- materiali, finiture, colori ---------------------------------------------------------------------------------------
MATERIALI = [   # (regex, valore) dal piu' specifico
    (r"\bacciaio inox(?: aisi ?304)?\b", "acciaio inox"), (r"\binox aisi ?304\b", "acciaio inox"), (r"\binox\b", "acciaio inox"),
    (r"\bfibra vulcanizzata\b", "fibra vulcanizzata"), (r"\bcuoio rigenerato\b", "cuoio rigenerato"), (r"\bcuoio\b", "cuoio"),
    (r"\bgrafite espansa\b", "grafite espansa"), (r"\bcarbografite\b", "carbografite"), (r"\bgrafite\b", "grafite"),
    (r"\bgommatela\b", "gommatela"), (r"\bgomma\b", "gomma"), (r"\bpara\b", "para"), (r"\bsilicone\b", "silicone"),
    (r"\bptfe\b", "PTFE"), (r"\bepdm\b", "EPDM"), (r"\bnbr\b", "NBR"), (r"\bsbr\b", "SBR"), (r"\bpvc\b", "PVC"), (r"\babs\b", "ABS"),
    (r"\bpolipropilene\b", "polipropilene"), (r"\bpolietilene espanso\b", "polietilene espanso"), (r"\bpolietilene\b", "polietilene"),
    (r"\bpehd\b", "PEHD"), (r"\bnylon\b", "nylon"), (r"\bdelrin\b", "delrin"), (r"\bhostaform\b", "hostaform"),
    (r"\bacciaio\b", "acciaio"), (r"\bferro\b", "ferro"), (r"\bzama\b", "zama"), (r"\bpiombo\b", "piombo"),
    (r"\balluminio\b", "alluminio"), (r"\bmagnesio\b", "magnesio"), (r"\bsughero\b", "sughero"), (r"\bcartoncino\b", "cartoncino"),
    (r"\bfibra\b", "fibra"), (r"\bottone\b", "ottone"), (r"\brame\b", "rame"), (r"\bresina\b", "resina"), (r"\bvinile\b", "vinile"),
    (r"\btessuto\b", "tessuto"), (r"\bpolistirolo\b", "polistirolo"), (r"\bmateriale plastico\b", "materiale plastico"),
    (r"\bplastica\b", "plastica"), (r"\bmoplen\b", "moplen"),
]
_MAT = [(re.compile(a, re.I), b) for a, b in MATERIALI]
# parole dopo le quali il materiale e' di un componente (o del pezzo a cui va), non dell'articolo
COMPONENTE = re.compile(r"\b(?:per|con|dado|dadi|maniglia|maniglie|manicotto|curva|ghiere?|rosone|placca|placchetta|asta|"
                        r"bussola|nottolino|tappo|leva|tubetto|terminale|cappuccio|supporto|parti|gambo|raccordi|calottine|"
                        r"inserto|vite|viti|testina|flessibile|reggisfera|bulloni|bicchiere|sfera|telaio|tenuta|lamina|rete|"
                        r"inserto|e)\s+(?:\w+\s+){0,2}$")
COLORI = [(r"\bbianc[oaih]e?\b|\bbianchi\b|\bbianche\b", "bianco"), (r"\bner[oaie]\b", "nero"), (r"\bross[oaie]\b", "rosso"),
          (r"\bgrigi[oae]?\b", "grigio"), (r"\bblu\b", "blu"), (r"\bgiall[oaie]\b", "giallo"), (r"\btrasparente\b", "trasparente"),
          (r"\barancio\b", "arancio"), (r"\bchampagne\b", "champagne"), (r"\bazzurro\b", "azzurro")]
FINITURE = {"@CROM@": ("cromato", "cromata"), "@NIK@": ("nichelato", "nichelata"), "@DOR@": ("dorato", "dorata"),
            "@BRONZ@": ("bronzato", "bronzata"), "@OTTON@": ("ottonato", "ottonata"), "@RAM@": ("ramato", "ramata"),
            "@ZINC@": ("zincato", "zincata")}

NORME = [(r"\buni[- ]?en ?549\b", "UNI EN 549"), (r"\buni ?9264\b", "UNI 9264"), (r"\bdin ?3535\b", "DIN 3535"),
         (r"\buni ?7141\b", "UNI 7141"), (r"\buni-cig ?7140\b", "UNI-CIG 7140"), (r"\buni[- ]en ?751/2\b", "UNI EN 751-2"),
         (r"\buni ?9001\b", "UNI 9001"), (r"\bimq\b", "IMQ"), (r"\bdvgw(?:-30661)?\b", "DVGW")]

SIGLE = ["WC", "ABS", "PVC", "PTFE", "EPDM", "NBR", "SBR", "PEHD", "GPL", "DIN", "DN", "PN", "IMQ", "DVGW", "AISI",
         "TGS", "POM", "PP", "PPE", "CBM", "ITS", "PE", "IS", "OPC", "OPCS", "OPS", "HWS", "ECO"]


NOMI_PROPRI = """zucchetti paini nobili cisal savil grohe hansa oras vola fantini zazzeri paffoni gessi nicolazzi mariani cristina
sedal fiore teorema dolomite bandini ponsi signorini ariston thermowatt fluidmaster catis pucci ramo cimm dora oliver jomo valsir
kariba biblo geberit cibiemme lira asiem frattini alpi idelco fromac giulini newform keramital endura garda coes hidrobox
unibox kristall tropea winner rios medusa angel medea diamante topazio zaffiro turchese smeraldo ivory rubino giada monolith
pratika noe reno tago colorado nilo marzia rex aquastop superdora schwab rigas faismilani easybidet perlator neostrahl
honeycomb laminar easyflex bellow elbow jitraflex kolmat racifill saldol locher viky aquakit concretekit novara fiat sicilia
trieste marziano collocigno sifurbo jota vetta elettra tremolada clodia mezzoring tenax gummitenax gitiflex klinger sesalit
redsoflex mamoli imb kerox galatron hydroplast hydroclosed hydromignon cice nautilus eura sorriso fidia superduo tropea
gattinara magnum mida slim gtl corallo sara""".split()
_NP = re.compile(r"(?<![\w])(%s)(?![\w])" % "|".join(sorted(set(NOMI_PROPRI), key=len, reverse=True)))


# marche e modelli di cassette WC e rubinetti a cui vanno i ricambi (-> compatibilita'), come li scrive il catalogo
COMPAT_PAROLE = """pucci catis dora aquastop acquastop kariba biblo stir blitz rios angel medusa medea valsir diamante topazio zaffiro
turchese smeraldo ivory rubino giada river tropea winner hidrobox hydrobox unibox garda kristall grohedal slim fidia coes oliver
cimm tago noe reno colorado nilo marzia jomo ramo tremolada elettra mida superdora monolith pratika eura nautilus eterna futura
corallo faismilani schwab fluidmaster geberit grohe mamoli zucchetti paini nobili cisal savil hansa oras vola fantini zazzeri
paffoni gessi nicolazzi mariani cristina teorema stella bandini ponsi signorini ariston thermowatt frattini alpi idelco fromac
giulini newform keramital asiem lira clodia""".split()
COMPAT = re.compile(r'(?<![\w"])"?(?:ideal standard|stir blitz|oli \d+(?: plus)?|' + "|".join(sorted(COMPAT_PAROLE, key=len, reverse=True))
                    + r')"?(?![\w])', re.I)
COMPAT_SCRITTO = {"acquastop": "Aquastop", "hydrobox": "Hidrobox", "stir blitz": "Stir Blitz", "ideal standard": "Ideal Standard"}


def _maiuscole(t):
    """Sigle in maiuscolo, nomi propri (marche, modelli) con l'iniziale maiuscola, modelli lettere+cifre in maiuscolo."""
    t = _NP.sub(lambda m: m.group(1).upper() if m.group(1) in ("gtl", "imb") else m.group(1).capitalize(), t)
    t = re.sub(r"\bideal standard\b", "Ideal Standard", t, flags=re.I)
    t = re.sub(r"\bfasit omnia\b", "Fasit Omnia", t)
    t = re.sub(r"\bstir[- ]blitz\b", "Stir Blitz", t, flags=re.I)
    t = re.sub(r"\boli (\d+)", r"Oli \1", t)
    t = re.sub(r"\braf\b", "RAF", t)
    for s in SIGLE:
        t = re.sub(r"(?<![\w-])%s(?![\w])" % s.lower(), s, t)
    t = re.sub(r"(?<![\w@./\"])([a-z]{1,4}\d[\w/.-]*|\d+[a-z]{1,3}\d*)(?![\w])",
               lambda m: m.group(1).upper() if not re.fullmatch(r"\d+(?:mm|cm|ml|gr|kg|lt|sh|h|k|l|m|x\d+)", m.group(1)) else m.group(1), t)
    return t


def analizza(cod, descr, riga=None):
    at = {}
    amb = []
    t = FIX.get(cod, descr)
    t = " ".join(t.replace(" ", " ").split()).lower()
    t = re.sub(r'(\d) "(?=x|\s|$)', r'\1"', t)
    t = re.sub(r"(?<=[a-z])\.(?=\d)", ". ", t)                 # «ot.luc.11/4x32,5», «esag.3/8"»
    t = re.sub(r"(?<=[a-z])\.(?=(?:mf|ff|fm|mm|m|f)\s?\d)", ". ", t)   # «cr.mf 11/4»
    t = re.sub(r"\bda(?=\d)", "da ", t)
    t = re.sub(r'"w\b', '" W', t)
    t = t.replace('"or"', "o-ring")
    # nomi tra virgolette («"mini 600"», «Mod."hydroclosed St115"»): protetti, se no il «"» finale sembra un pollice
    quote = []

    def _q(m):
        quote.append(m.group(1))
        return "@Q%d@" % (len(quote) - 1)
    t = re.sub(r'(?<!\d)"([a-z][^"]*)"', _q, t)
    t = pollici(t)
    t = re.sub(r"(?<=[a-z])\.(?=[a-z]{3,})", ". ", t)         # «ott.cromato», «canotti.cromati» -> «ott. cromato»
    t = re.sub(r"(?<=\d)x(?=\d(?:\.\d/\d+|/\d+)?\")", " x ", t)  # «40x1.1/4"» (morsetti): il pollice e' un lato a se'
    t = re.sub(r"\bmm\.?\s?(\d+) x (?=\d(?:\.\d/\d+|/\d+)?\")", r"\1 mm x ", t)
    t = re.sub(r"°(?=\S)", "° ", t)
    t = re.sub(r"\bapr(?:ib)?\.\s*", "apribili ", t)
    t = re.sub(r"\bott\. cromato\b", "ott.cromato", t)
    for rx, b in _ABBREV:
        t = rx.sub(b, t)
    t = " ".join(t.split())

    # --- diametri, millimetri, centimetri -------------------------------------------------------------------------
    t = re.sub(r"\bdiam(?:etr[oi]|et)?\.?\s*(?:int\.|interno)\s*", "@D@interno ", t)
    t = re.sub(r"\bd\.\s*est\.\s*", "@D@esterno ", t)
    t = re.sub(r"\bd\.\s*int\.\s*", "@D@interno ", t)
    t = re.sub(r"\bdiam(?:etr[oi]|et)?\.?\s*(?=mm|\d)", "@D@", t)
    t = re.sub(r"(?<![\w.@])d\.?\s?(?=mm\.?\s?\d|\d)", "@D@", t)
    t = re.sub(r"@D@(esterno |interno )?mm\.?\s*(\d)", r"@D@\1\2", t)
    t = re.sub(r"@D@(esterno |interno )?(\d+(?:[.,]\d+)?)", lambda m: "@D@" + (m.group(1) or "") + m.group(2).replace(".", ","), t)
    # mm./cm. davanti ai numeri -> numeri + unita' dopo
    N = r"\d+(?:[.,]\d+)?"
    NS = r"\d+(?:[.,]\d+)?(?:[/-]\d+(?:[.,]\d+)?)*"

    def _unita(m):
        u, corpo = m.group(1), m.group(2)
        corpo = re.sub(r"\s*x\s*", " x ", corpo).replace(".", ",")
        return corpo + " " + u
    t = re.sub(r"\b(mm|cm)\.?\s?(%s(?:\s?x\s?%s){0,2})(?![\d\"/])(?:\s?(?:h|alt\.|altezza|lung\.|lunghezza)\b\.?)?" % (NS, NS),
               _unita, t)
    t = re.sub(r"(\d)\s?mm\.(?=\s|$)", r"\1 mm", t)
    t = re.sub(r"(\d)(mm|cm)\b\.?", r"\1 \2", t)
    t = re.sub(r"\bmt\.\s*(\d+)", r"\1 m", t)
    t = re.sub(r"\b(\d+) mt\.?(?=\s|$)", r"\1 m", t)
    t = re.sub(r"\bml\.\s*(\d+)", r"\1 m", t)

    # --- attacchi ------------------------------------------------------------------------------------------------
    t = gruppi(t, at)
    t = re.sub(r'"(?=[a-wyz]|x[a-z])', '" ', t)
    t = re.sub(r"\b(maschio|femmina)x(?=\d)", r"\1 x ", t)
    t = re.sub(r",\s*attacco (?=Ø)", " ", t)                    # «codolo diritto, att. 1/2"»: resterebbe «, attacco»
    t = " ".join(t.split())

    if re.match(r"nastr[oi]\b", t) and "attacco" in at:      # «larghezza 1/2"» del nastro: non e' un attacco
        del at["attacco"]
        t = re.sub(r"larghezza Ø", "larghezza ", t)

    # --- singolare -----------------------------------------------------------------------------------------------
    t, genere = singolare(t)
    femm = genere == "f"
    if TESTA.get(t.split(" ", 1)[0], ("", ""))[0] or t.split(" ", 1)[0] in {v[0] for v in TESTA.values()}:
        t = re.sub(r"(?<!per )(?<!con )(?<!dadi )\b(estensibili|apribili|bianchi|bianche|cromati|cromate|dorati|dorate|forate|forati|"
                   r"tranciate|omologate|confezionate|completi|complete|sifoidi|pesanti|gialli|rossi|grigliati|artistici|"
                   r"lisci|doppi|universali|ceramici)\b", lambda m: _agg(m.group(1), genere), t)

    # --- confezione ------------------------------------------------------------------------------------------------
    m = re.search(r"@CONF(\d+)@", t)
    if m:
        conf = "confezione da %s pezzi" % m.group(1)
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = (t[:m.start()].rstrip(" -,") + ", " + conf + t[m.end():]).strip()
    m = re.search(r"@SCAT(\d+)@", t)
    if m:
        conf = "scatola da %s pezzi" % m.group(1)
        at["confezione"] = F(conf, "descrizione", float(m.group(1)), "pz")
        t = (t[:m.start()].rstrip(" -,") + ", " + conf + t[m.end():]).strip()
    m = re.match(r"(bustina|busta) (\d+) pezzi (.+)$", t)
    if m:
        conf = "%s da %s pezzi" % (m.group(1), m.group(2))
        resto, g2 = singolare(m.group(3))
        t = resto + ", " + conf
        at["confezione"] = F(conf, "descrizione", float(m.group(2)), "pz")
    m = re.search(r"\bconfezione da (\d+) kg\b", t)       # «Piombo D.12 Per Contatori Conf. Da 1 Kg»
    if m and "confezione" not in at:
        at["confezione"] = F(m.group(0), "descrizione", float(m.group(1)), "kg")

    m = re.search(r"@GR(\d+)@", t)                      # contenuto netto in grammi (paste, grassi, collanti, verghette)
    if m:
        g_ = float(m.group(1))
        at["peso"] = F("%s g" % m.group(1), "descrizione", g_ / 1000, "kg")
        t = t.replace(m.group(0), "%s g" % m.group(1))

    # --- misure con nome --------------------------------------------------------------------------------------------
    m = re.search(r"\bspessore (?:mm\.?\s?)?(%s)(?: (mm))?\b" % N, t)
    if m and (m.group(2) or re.search(r"spessore mm", t)):
        v = numero(m.group(1).replace(".", ","))
        at["spessore"] = F("%s mm" % it(v), "descrizione", v, "mm")
        t = t[:m.start()] + "spessore %s mm" % it(v) + t[m.end():]
    m = re.search(r"\bspessore (\d+) ?micron\b-?", t)     # nastro in alluminio «Spess.30micron»
    if m and "spessore" not in at:
        at["spessore"] = F("%s micron" % m.group(1), "descrizione", float(m.group(1)) / 1000, "mm")
        t = t[:m.start()] + "spessore %s micron " % m.group(1) + t[m.end():]
    m = re.search(r"\blunghezza (?:da )?(%s)(?:\s?[-÷]\s?(%s))? (mm|cm|m)\b" % (N, N), t) or \
        re.search(r"\blunghezza (mm|cm)\.?\s?(%s)" % N, t)
    if m and m.re.pattern.startswith(r"\blunghezza (?:da"):
        a = numero(m.group(1))
        u = m.group(3)
        fatt = {"mm": 1, "cm": 10, "m": 1000}[u]
        val = ("%s÷%s %s" % (it(a), it(numero(m.group(2))), u)) if m.group(2) else "%s %s" % (it(a), u)
        at["lunghezza"] = F(val, "descrizione", a * fatt, "mm")
        t = t[:m.start()] + "lunghezza " + val + t[m.end():]
    m = re.search(r"\b(%s) x (%s)(?: x (%s))? (mm|cm)\b" % (NS, NS, NS), t)
    if m:
        testo = " x ".join(g for g in m.groups()[:3] if g) + " " + m.group(4)
        at["dimensioni"] = F(testo, "descrizione")
        t = t[:m.start()] + testo + t[m.end():]
    # guarnizioni piane per flange/radiatori/bocchettoni/raccordi: «Mm.2» da solo e' lo spessore (le sorelle «Sps. Mm.2»)
    m = re.search(r"(?<!x )(?<![x\d,])\b([1-5](?:,\d)?) mm\b(?!\s?x)", t)
    if m and "spessore" not in at and re.match(r"guarnizione\b.*\b(?:flange|radiatori|radiatore|bocchettoni|raccordi)\b", t):
        v = numero(m.group(1))
        at["spessore"] = F("%s mm" % it(v), "descrizione", v, "mm")
        t = t[:m.start()] + "spessore %s mm" % it(v) + t[m.end():]
    t = re.sub(r"\bda lunghezza\b", "lunghezza", t)
    LUNGHI0 = r"^(?:canotto|tubo|tubetto|flessibile|asta|astina|braccio|catena|pull|canna|prolunga|disotturatore|nastro|rotolo)"
    for m in list(re.finditer(r"@LCM(\d+)@", t)):
        if re.match(LUNGHI0, t) and "lunghezza" not in at:
            at["lunghezza"] = F("%s cm" % m.group(1), "descrizione", float(m.group(1)) * 10, "mm")
            t = t.replace(m.group(0), "lunghezza %s cm" % m.group(1), 1)
        else:
            t = t.replace(m.group(0), "x %s cm" % m.group(1), 1)
    m = re.search(r"(?<![\w,/-])(%s)-(%s) (mm|cm)\b" % (N, N), t)
    if m and "lunghezza" not in at and re.match(r"(?:tubo|flessibile|canna)\b", t):
        a, b, u = numero(m.group(1)), numero(m.group(2)), m.group(3)
        val = "%s÷%s %s" % (it(a), it(b), u)
        at["lunghezza"] = F(val, "descrizione", a * (10 if u == "cm" else 1), "mm")
        t = t[:m.start()] + "lunghezza " + val + t[m.end():]
    m = re.search(r"(?<!x )(?<![x\d,/-])\b(%s) (mm|cm)\b(?!\s?x)" % N, t)
    # la misura sola con unita': lunghezza dei pezzi lunghi (canotti, tubi, flessibili, aste, bracci, catene), altrimenti nel nome
    LUNGHI = r"^(?:canotto|tubo|tubetto|flessibile|asta|astina|braccio|catena|pull|canna|prolunga|disotturatore|nastro|rotolo|" \
             r"scopino|reggitenda|tenda|portasciugamani|bocca|sonda|guaina|profilo)"
    if m and "lunghezza" not in at and re.match(LUNGHI, t) and not re.search(
            r"@D@\s?$|\b(?:foro|filetto|ala|base|collo|perpendicolare|sporgenza ala|spessore)\s$|\b(?:canotti|tubi|asta|aste) (?:da )?$",
            t[:m.start()]):
        v = numero(m.group(1))
        fatt = 10 if m.group(2) == "cm" else 1
        at["lunghezza"] = F("%s %s" % (it(v), m.group(2)), "descrizione", v * fatt, "mm")
        t = t[:m.start()] + "lunghezza %s %s" % (it(v), m.group(2)) + t[m.end():]

    # --- Ø ---------------------------------------------------------------------------------------------------------
    t = re.sub(r"@D@(%s)\s?x\s?(?=\d)" % NS, r"@D@\1x", t)                  # «Ø90 x 90/100/110» -> «Ø90x90/100/110»
    t = re.sub(r"(@D@%sx%s)\s?x\s?(?=\d)" % (NS, NS), r"\1x", t)
    DP = r"\d+(?:[.,]\d+)?(?:[/-]\d+(?:[.,]\d+)?)*"
    t = re.sub(r"@D@([\d.,x/-]+)", lambda m: "@D@" + re.sub(r"(?<=\d)\.(?=\d)", ",", m.group(1)), t)
    m = re.search(r"(@D@[\d,/-]+)x(\d+) larghezza\b", t)          # collari di riparazione «Ø21/25x50 Larg.»
    if m:
        at["dimensioni"] = F("larghezza %s mm" % m.group(2), "descrizione")
        t = t[:m.start()] + m.group(1) + ", larghezza %s mm" % m.group(2) + t[m.end():]
    t = re.sub(r"\bportagomma (\d+(?:,\d+)?) mm\b(?!\s?x)", r"portagomma @D@\1", t)   # «Racc. Portagomma Mm. 10»: Ø del portagomma
    # «Ø26x10h» di piastre e rosoni: la «h» e' l'altezza (il sito: «Diametro foro mm.25, Altezza mm.20»), senza unita'
    t = re.sub(r"(@D@%s)x(\d+(?:,\d+)?)h\b\.?" % DP, r"\1 H.\2", t)
    ds = list(re.finditer(r"@D@(esterno |interno )?(%s(?:x%s){0,2})(?: mm)?(?![\d,])" % (DP, DP), t))
    if ds:
        d0 = ds[0]
        v = numero(re.match(N, d0.group(2)).group(0))
        parti = d0.group(2).split("x")
        comp = re.search(r"\bcon (sfera)(?: [a-z]+)? $", t[:d0.start()])
        if comp and len(parti) == 1:              # «Astina … con sfera saltarello Ø14»: il Ø e' della sfera
            at["diametro"] = F("%s mm (%s)" % (it(v), comp.group(1)), "descrizione", v, "mm")
        elif len(parti) == 3:                     # «Ø90x54x24», «Ø50x32x1000»: le altre misure non dicono che cosa sono
            at["diametro"] = F("%s mm" % it(v), "descrizione", v, "mm")
            amb.append("«Ø%s»: le misure dopo il Ø non dicono che cosa sono: nessun attributo, lasciate nel nome" % d0.group(2))
        elif d0.group(1):
            at["diametro"] = F("%s mm (%s)" % (d0.group(2).replace("x", " x "), d0.group(1).strip()), "descrizione", v, "mm")
        elif len(parti) == 1 and re.fullmatch(r"%s-%s" % (N, N), parti[0]):
            a, b = parti[0].split("-")
            at["diametro"] = F("%s÷%s mm" % (a, b), "descrizione", v, "mm")
        elif len(parti) >= 2 and all(re.fullmatch(N, p) and numero(p) > 3 * v for p in parti[1:]):
            at["diametro"] = F("%s mm" % it(v), "descrizione", v, "mm")       # «Ø26x250» del canotto: il secondo e' la lunghezza?
            amb.append("«Ø%s»: il %s non ha unita' (lunghezza?): nessun attributo, lasciato nel nome" % (d0.group(2), parti[1]))
        else:
            at["diametro"] = F("%s mm" % " x ".join(parti), "descrizione", v, "mm")
    t = re.sub(r"@D@esterno (\d+(?:,\d+)?)(?: mm)?", r"Ø esterno \1 mm", t)
    t = re.sub(r"@D@interno (\d+(?:,\d+)?)(?: mm)?", r"Ø interno \1 mm", t)
    t = re.sub(r"@D@(\d)", r"Ø\1", t)
    t = t.replace("@D@", "Ø")

    # --- DN, PN, potenza, portata, vie, normative --------------------------------------------------------------------
    m = re.search(r"\bdn\s?(\d+)\b", t)
    if m and not re.search(r"\bsedal dn", t):
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        t = t[:m.start()] + "DN" + m.group(1) + t[m.end():]
    m = re.search(r"\bpn\s?(\d+)(?:\s?/\s?(\d+))?\b", t)
    if m:
        val = "PN" + m.group(1) + ("/" + m.group(2) if m.group(2) else "")
        at["pn"] = F(val, "descrizione", float(m.group(2) or m.group(1)), "PN")
        t = t[:m.start()] + val + t[m.end():]
    m = re.search(r"\b(\d+) ?(?:w|watt)\b\.?", t)
    if m:
        at["potenza"] = F("%s W" % m.group(1), "descrizione", float(m.group(1)), "W")
        t = t[:m.start()] + "%s W" % m.group(1) + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?) (?:l/min|litri/min)\b", t)
    if m:
        v = numero(m.group(1))
        at["portata"] = F("%s l/min" % it(v), "descrizione", round(v * 0.06, 4), "m³/h")
        t = t[:m.start()] + "%s l/min" % it(v) + t[m.end():]
    t = re.sub(r"\btre vie\b", "3 vie", t)
    m = re.search(r"\b(\d) vie\b", t)
    if m:
        at["vie"] = F(m.group(1), "descrizione", float(m.group(1)))
    norme = []
    for rx, val in NORME:
        if re.search(rx, t):
            norme.append(val)
            t = re.sub(rx, val, t)
    if norme:
        at["normativa"] = F(", ".join(norme), "descrizione")
    t = re.sub(r"\bnorme\s+(?=UNI|DIN)", "", t)
    t = re.sub(r"\ba (?=UNI|DIN)", "", t)

    # --- materiale, finitura, colore --------------------------------------------------------------------------------
    trovati = []                       # il materiale scritto per primo (non quello del componente dopo)
    for rx, mat in _MAT:
        for m in rx.finditer(t):
            prima = t[:m.start()]
            c = COMPONENTE.search(prima)
            if c and c.start() > 0 and not prima.endswith("in "):
                continue
            if re.search(r"\bper (?:\w+ ){0,1}$", prima):
                continue
            if mat in ("gomma",) and re.search(r"\bgomma spugna|gommaspugna", t):
                continue
            if m.start() == 0:
                continue                   # «Gomma per pulizia vasche», «Piombo per contatori»: e' il prodotto, non il materiale
            trovati.append((m.start(), -len(m.group(0)), mat))
            break
    if trovati:
        at["materiale"] = F(min(trovati)[2], "descrizione")
    fin = None
    for seg, (ms, fs) in FINITURE.items():
        if seg in t:
            fin = fin or ms
    if fin is None:
        if re.search(r"\bottone lucido\b|\blucido\b", t):
            fin = "lucido"
        elif re.search(r"\bottone grezzo\b|\bgrezzo\b", t):
            fin = "grezzo"
        elif re.search(r"\bottone naturale\b", t):
            fin = "naturale"
    if "@NIK@" in t and re.search(r"\bsabbiato @NIK@", t):
        fin = "sabbiato nichelato"
    if fin:
        at["finitura"] = F(fin, "descrizione")
    testa = t.split(" ", 1)[0]
    for seg, (ms, fs) in FINITURE.items():
        # concordanza: dopo un materiale con il materiale (ottone cromato, plastica cromata), se no con il nome dell'articolo
        def _conc(m, ms=ms, fs=fs):
            w = m.group(1)
            if w in ("ottone", "rame", "metallo", "acciaio", "ferro", "alluminio", "ABS", "PVC"):
                return w + " " + ms
            if w in ("plastica", "zama", "resina"):
                return w + " " + fs
            return w + " " + (fs if femm else ms)
        t = re.sub(r"(\S+) " + re.escape(seg), _conc, t)
        t = t.replace(seg, fs if femm else ms)
    for rx, col in COLORI:
        if re.search(rx, t) and not re.search(r"\bcolore variabile\b", t):
            at["colore"] = F(col, "descrizione")
            break

    # --- lavatrice/lavabo ambiguo, quote, nome ----------------------------------------------------------------------
    if "@LAV@" in t:
        t = t.replace("@LAV@", "per lav.")
        amb.append("«per lav.»: lavabo o lavatrice? Lasciato nel nome")
    t = re.sub(r"@Q(\d+)@", lambda m: '"%s"' % " ".join(w[:1].upper() + w[1:] for w in quote[int(m.group(1))].split(" ")), t)
    t = t.replace("@COMPL@", "completa" if femm else "completo")
    # numero dopo l'attacco «Ø1/2"x10»: Ø del tubo per biconi/calotte coniche/guarnizioni coniche, del portagomma; se no ambiguo
    for m in list(re.finditer(r"@X(\d+(?:,\d+)?)@", t)):
        n = m.group(1)
        lungo = re.match(r"(?:flessibile|tubo|tubetto|prolunga|distanziatore|attacco|attacchino|eccentrico|rosone)\b", t)
        if not lungo and re.search(r"\bbicon|conic|ogiva|doppio elastomero|\bcalotta\b|\brondella\b|\branella\b", t) \
                and "diametro" not in at:
            at["diametro"] = F("%s mm (tubo)" % n, "descrizione", numero(n), "mm")
            t = t.replace(m.group(0), "x" + n, 1)
        elif not lungo and re.search(r"\bportagomma\b", t) and "diametro" not in at:
            at["diametro"] = F("%s mm (portagomma)" % n, "descrizione", numero(n), "mm")
            t = t.replace(m.group(0), "x" + n, 1)
        else:
            t = t.replace(m.group(0), " x " + n, 1)
            amb.append("«x %s» dopo l'attacco: misura senza unita' (lunghezza? Ø del tubo?), nessun attributo, lasciata nel nome" % n)
    t = re.sub(r"\s*,(?!\d)\s*", ", ", t)
    t = re.sub(r"\s+-\s*|\s*-\s+", " - ", t)
    t = re.sub(r"\b(mm|cm|H\.\d+(?:,\d+)?)-(?=[a-zà-ù])", r"\1 - ", t)      # «14 mm-due perni», «H.5-perno»
    t = re.sub(r"\s{2,}", " ", t).strip(" ,-")
    t = _maiuscole(t)
    t = re.sub(r"\bo-ring\b", "O-ring", t, flags=re.I)
    nome = t[:1].upper() + t[1:]
    # compatibilita': marca o modello della cassetta / del rubinetto a cui va il ricambio, come e' scritta nel nome
    comp = []
    for m in COMPAT.finditer(nome):
        w = m.group(0).strip('"')
        if w.lower() == "stella" and not re.search(r"rub\w*\W+\"?stella", nome, re.I):
            continue                                         # «Guarnizione "Stella" 16» e' il tipo di guarnizione
        w = COMPAT_SCRITTO.get(w.lower(), " ".join(p[:1].upper() + p[1:] for p in w.split()))
        if w not in comp:
            comp.append(w)
    if comp:
        at["compatibilita"] = F(", ".join(comp), "descrizione")
    try:
        from . import giuseppe_tirinnanzi_fonti as fonti
        nome, at = fonti.integra(cod, nome, at, amb)
    except ImportError:
        pass
    AMB_LOC[:] = amb
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMB_LOC = []
AMBIGUI = [
    (r"\b(\d+ atm)\b", "«%s» della valvola: taratura in atmosfere, nessun attributo (non convertita in bar), lasciata nel nome"),
    (r"(?<![\d/])(\d\d/1[89])(?![\d\"/])", "Filetto «%s» (diametro/passo del vitone o del rubinetto): nessun attributo, "
                                           "lasciato nel nome"),
    (r"^fascetta stringitubo (\d+-\d+)$", "«%s» della fascetta senza Ø ne' unita' (campo di serraggio?): nessun attributo, "
                                          "lasciato nel nome"),
    (r"\b(31 inter\.)", "«%s» (interasse? interno?) senza unita': nessun attributo, lasciato nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr, riga=None):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr, riga)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
