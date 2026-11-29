# -*- coding: utf-8 -*-
"""Catalogo "Fischer" (Fischer Italia SRL: tasselli, ancoranti chimici e metallici, barre filettate, dadi e rosette, collari
per tubi, profili e accessori di staffaggio SaMontec, fissaggi per sanitari e radiatori, schiume, siliconi e sigillanti,
adesivi, punte, inserti e dischi). 1.292 articoli. I valori vengono dal TESTO della descrizione (origine `descrizione`),
da due colonne del CSV (Serie: colore delle fascette, attacco SDS delle punte; stessa origine: e' testo del catalogo) e
dalle pagine del produttore in `fischer_fonti.py` (origine `sito`).

Come si legge la descrizione: quasi sempre «<SIGLA DEL MODELLO> <misura> <varianti> [<tipo di prodotto>]», in Title Case:
  Sx Plus 6x30 S K Tassello/vite   Fbn Ii 10/10 (10x85)   Frs 25-30 M8/m10   Snf 310-bi Silicone Neutro
  * la SIGLA (SX Plus, FBN II, FRS, SNF…) -> tipo_base (gamma Fischer), nel nome dopo il tipo, tolta dal nomeV2;
  * il TIPO di prodotto, quando non e' scritto, viene dalla tabella MODELLI: e' il tipo che il catalogo stesso scrive per
    gli articoli fratelli della stessa sigla o la Serie/Linea del CSV («Fbn Ii» sta nella Linea «Ancoranti metallici» ->
    «Ancorante»; «Sxrl» nella Linea «Fissaggi prolungati» -> «Tassello prolungato»; «Frsk» nella Serie «Collari per tubi»
    -> «Collare»). Sigle di cui il catalogo non dice il tipo (WB, WD, Klima Klik, FHS Clix, FAF, PFAF…) restano senza tipo;
  * i testi in tedesco e inglese sono tradotti (Abdeckkappe = tappo di copertura, Auslegerkonsole = mensola a sbalzo,
    Sattelflansch = flangia a sella, Schienenverbinder = connettore per profili, Beam Clamp = morsetto per trave,
    Heavy-duty Anchor = ancorante per carichi pesanti, Plug/screw = tassello con vite, Transparent = trasparente…).
Valori letti dalla descrizione:
  6x30, (10x85), 4,8x280, 115x1,6x22,23   dimensioni in mm (solo per le sigle in cui «AxB» e' la misura del pezzo: tasselli,
                                          viti, ancoranti, fascette, dischi, rosette; NON per profili, mensole e piastre,
                                          dove «41/41», «2x2», «17-200» sono altro)
  M10, M8/m10                             attacco (filetto metrico); «M10x110» delle barre/viti/ancoranti -> attacco M10 +
                                          lunghezza 110 mm
  25-30, 15 - 19 (collari, fissacavi)     diametro del tubo/cavo «Ø25-30 mm» (intervallo di serraggio); D16, D 12 -> Ø16, Ø12
  1/2", 1-1/2", 1 1/2" (collari)          diametro del tubo in pollici; negli altri pezzi (tubo filettato, manicotti GRD,
                                          flange e collari CPE «1" gas») -> attacco
  Inox A2 / A4-70 / A2                    materiale «acciaio inox A2…»; Acciaio / Acc., Ghisa, Nylon, Ottone, Legno, Metallo
                                          -> materiale (non quando sono di un componente: «con dado ottone», «viti inox»,
                                          «vite ramata», «radiatori in alluminio», e non nei dischi «Inox» = per tagliare inox)
  Gvz, Zinc., Zincato -> finitura «zincato»; Hdg, Zincata a caldo -> «zincato a caldo»; Z/b -> «zincato bianco»; Cromato
  Cl.4.8, 8.8, 5.8 (barre, occhioli)      restano nel nome («classe 8.8»): non c'e' un attributo per la classe di resistenza
  Cl.b2 (schiume)                         reazione_fuoco «B2»
  310-bi, 280-tr, Ne, Bi                  colore dei siliconi/sigillanti/adesivi: bi bianco, tr trasparente, gr grigio,
                                          ne nero, tm testa di moro (scritto per esteso in due descrizioni). «av», «al», «ra»,
                                          «ro» non sono sicuri: restano nel nome in maiuscolo
  (10 Pz), Set 2 Pezzi, Barattolo 200pz, (conf.10 -> confezione «10 pz»; Rotolo 25 Mt. -> «rotolo da 25 m»
  2m, - 6 M, L=2m, 30 Mt.                 lunghezza in metri (profili, tubo filettato, guaine)
  1200° (sigillante refrattario SR)       temperatura; gli altri «°» sono angoli (90°, 45°, 135°) e restano nel nome
  Sds Plus / Sds Max (descrizione o Serie) -> attacco «SDS Plus» / «SDS Max» delle punte e degli scalpelli
  Serie «Fascette Bn Bianche» / «Fascette Ubn Nera» -> colore bianco / nero (Bn 3,6x150 «Transparent» contraddice la Serie:
                                          nessun colore, segnalato)
Casi lasciati nel nome (ambigui): le misure dei modelli scritte «10/10», «12/20 K», «45/35/15», «10/100/160» (Ø/spessore
  fissabile, Ø/lunghezza utile/totale… lo dicono solo le schede: vedi `fischer_fonti.py`), «390 S», «300 T», «310», «750»
  (ml della cartuccia/bombola, l'unita' non e' scritta), «(100)» dei tasselli N, «L=1000» della bussola FIS H (senza unita'),
  le lettere di variante (S, K, R, P, Us, Tx, Bm, Sp, Dv, Zp, Zl, Zc, Fus, T…), «Collare in rame» / «Coll.rame» (in rame o
  per tubi di rame?), i pollici senza virgolette («Frsn 21-23 M8/m10 1/2», «Frsm 2 1/2 M10/m12»), «Fbs 40x40 10/5» (40x40 e'
  quasi certamente 4x40: nessuna dimensione), gli angoli, «(600x1barat», «Wis 2 Mm/5 M», «Fwi-sb-kit 2.0 3 M».
Correzioni: «Frsm 1 1/2" M0/m12» -> M10/M12 (tutte le sorelle FRSM sono M10/M12); «Kdd 4 Ancora In Acciao» -> acciaio;
  «Canitlever» -> cantilever; «Refrigaration» -> refrigeration; i riferimenti a codici vecchi («- Ex Cod. 501466») tolti.
"""
import re

from ..comuni import F, it, numero
from . import fischer_fonti

VUOLE_RIGA = True

# --- descrizioni riscritte (refusi, maiuscole, forme isolate) ----------------------------------------------------------------
RISCRITTE = {
    'Frsm 1 1/2" M0/m12': 'Frsm 1 1/2" M10/m12',
    "CHIODI P/BANDELLE TESSUTO 18": "Chiodo Per Bandelle In Tessuto 18",
    "Sx Plus 6x30 Sc Barattolo 200p": "Sx Plus 6x30 Sc Barattolo 200pz",
    "Bussola Ret.d12 L=1000": "Bussola A Rete D12 L=1000",
    "Bussola Ret.d16 L=1000": "Bussola A Rete D16 L=1000",
    "G M8 Barra M8x3000 Cl.4.6 Z/b": "Barra Filettata G M8x3000 Cl.4.6 Z/b",
    "Rd 1/2/m10 Manicotto Riduz. Do": 'Rd 1/2"/m10 Manicotto Riduz. Do',
    "Faz Ii 12/10 E Tassello": "Tassello Faz Ii 12/10 E",              # «E» e' una lettera di variante, non «e»
}

# --- espansioni (testo minuscolo; in ordine) ---------------------------------------------------------------------------------
ESPANSIONI = [
    (r"\s*-?\s*\bex\.?\s*cod\b.*$", ""), (r"\s*-?\s*\bex\.?\s*\d{4,}.*$", ""), (r"\s*-\s*ex\s+co$", ""),
    (r"\s+ex$", ""),
    (r"\bthermax m(\d+)-(\d+)/(\d+)", r"thermax M\1-\2/\3"),      # «M16-12/170»: ambiguo, resta com'e' (maiuscolo)
    (r"\bthermax ii\s+m12-m10 kilma\b", "thermax ii M12-M10 klima"), (r"\bm10/12\b", "m10/m12"),
    (r"\bcollare pesan$", "collare pesante"), (r"\bcircol\. x cpe\b", "circolare per cpe"),
    (r"\brettang\. x cpe\b", "rettangolare per cpe"), (r"\bcircolare x cpe\b", "circolare per cpe"),
    (r"(\d)\.(\d)x", r"\1,\2x"),                                 # Ubn 4.8x350 -> 4,8x350
    (r"\bg(\d+)/1000\b", r"g m\1x1000"),                        # G10/1000 Cl. 4.8 Hdg (= G M10x1000)
    (r"\)(?=inox)", ") "), (r"(\d)inox\b", r"\1 inox"), (r"\(\s*(\d[\d,]*\s*x\s*[\d,]+(?:\s*x\s*[\d,]+)?)\s*\)", r" \1 "),
    (r"\bguaina per cpe (\d+x\d+)/(\d+) mt\.", r"guaina per cpe \1, \2 m"),
    (r"\bfrsl v\b", "frs-l v"), (r"\bstst(?=\d)", "stst "), (r"\bfca(?=\d)", "fca "), (r"\bpsfq(?=\d)", "psfq "),
    (r"\bslm(?=\d)", "slm "), (r"\btf(?=\d)", "tf "), (r"\bkpm(?=\d)", "kpm "), (r"\bnp(?=\d)", "np "),
    (r"\bfastgrip(?=\d)", "fastgrip "), (r"\bsds plusii pointerv (\d)", r"sds plus ii pointer v \1"),
    (r"\bsds plus ii pointer v(\d)", r"sds plus ii pointer v \1"), (r"\bsds plus ii p v\b", "sds plus ii pointer v"),
    (r"\bfrsm (\d+)\"m", r'frsm \1" m'), (r"\bfasl1\b", "fasl 1"), (r"\bfasm([12])\b", r"fasm \1"),
    # pollici: «1-1/2"» «1 1/2"» -> «1.1/2"»
    (r'\b(\d) ?-(\d/\d)"', r'\1.\2"'), (r'\b(\d) (\d/\d)"', r'\1.\2"'), (r'(\d)"gas\b', r'\1" gas'),
    (r"\bflangia (1/2|1) gas\b", r'flangia \1" gas'),
    # tedesco / inglese
    (r"\bheavy-duty anchor\b", "ancorante per carichi pesanti"), (r"\bplug/screw\b", "tassello con vite"),
    (r"\babdeckkappe\b", "tappo di copertura"), (r"\bauslegerkonsole?\b", "mensola a sbalzo"),
    (r"\bsattelflansch quer\b", "flangia a sella trasversale"), (r"\bsattelflansch\b", "flangia a sella"),
    (r"\bschienenverbinder\b", "connettore per profili"), (r"\bschienengummi\b", "gomma per profili"),
    (r"\bvariabler schienenfuss\b", "piede variabile per profili"), (r"\bverbindungselem\b", "elemento di collegamento"),
    (r"\bhohlraumduebel\b", "tassello per cavità"), (r"\bbeam clamp\b", "morsetto per trave"),
    (r"\bheavy duty pipe c(?:lam|lamp)?\b", "per carichi pesanti"), (r"\bmassive clamp\b", "pesante"),
    (r"\bpipe clamp\b", ""), (r"\brefrigaration pipe cl\b", "per tubazioni frigorifere"),
    (r"\blarge can[it]+lever arm\b", "large"), (r"\bcantilever arm\b", ""), (r"\btransparent\b", "trasparente"),
    (r"\bteflon black\b", "teflon nero"), (r"\bbit holder w 1\b", "portainserti W 1"), (r"\bprofi bit\b", ""),
    (r"\bseism\.rod bracing\b", "controvento sismico per barra"), (r"\bdispenser\b", "pistola"),
    (r"\bm-flach\b", "piatto"), (r"\bm-spitz\b", "a punta"), (r"\bm-spat\b", "a spatola"), (r"\buniversal\b", "universale"),
    (r"\brefillpack\b", "ricarica"), (r"\becoricarica\b", "ricarica"),
    # abbreviazioni e troncamenti
    (r"\bbarra fil\.? gx\b", "barra filettata gx"), (r"\bbarra fil(?:e)?\b\.?", "barra filettata"),
    (r"\bdado esag\.\s*medio\b", "dado esagonale medio"), (r"\bdado esag\.\s*mu\b", "dado esagonale mu"),
    (r"\bdado esag(?:on)?\.", "dado esagonale"), (r"\btass\.\s*per\s*cartong\.", "tassello per cartongesso"),
    (r"\btass\.\s*metal\.", "tassello metallico"), (r"\bx cartongesso\b", "per cartongesso"),
    (r"\btassello/gancio(?:co)?\b(?: pi\.)?", "tassello con gancio"), (r"\btassello/vite?\b", "tassello con vite"),
    (r"\btassello/cancano\b", "tassello con cancano"), (r"\btassello/chiodo\b", "tassello a chiodo"),
    (r"\btassello rete-?\d*\b", "tassello a rete"), (r"\bc/gancio\b", "con gancio"), (r"\bc/vite\b", "con vite"),
    (r"\bc/vite t\b", "con vite"), (r"\bc/dado ot\.", "con dado in ottone"), (r"\bc/distanziale e ganci\b", "con distanziale e gancio"),
    (r"\bc/guar silicone\b", "con guarnizione in silicone"), (r"\bcollare c/guarniz\.s\b", "collare con guarnizione in silicone"),
    (r"\bdistanziale e occhiol\b", "con distanziale e occhiolo"), (r"\bcon distanziale e vit\b", "con distanziale e vite"),
    (r"\bvite doppio fi\b", "con vite a doppio filetto"), (r"\bvite ramata m\b", "con vite ramata"),
    (r"\bcon vite te\b", "con vite a testa esagonale"), (r"(?<!con )\bvite tsp\b", "con vite TSP"), (r"(?<!con )\bvite tc\b", "con vite TC"),
    (r"\bgancio (?=m\d)", "con gancio "), (r"\bbarra (?=m\d)", "con barra "), (r"\bocchiolo chiuso\b", "con occhiolo chiuso"),
    (r"\bvite(?: metrica)? t\.e\.", "vite a testa esagonale"), (r"\bvite a testa e[gs]agona-", "vite a testa esagonale"),
    (r"\bvite doppia filet+\.?(?=\s|$)", "vite a doppia filettatura"), (r"\s*\(conf\.?$", ""), (r"\bvite x calcestruzzo\b", "vite per calcestruzzo"),
    (r"\bvite cgs\b", "vite per cartongesso"), (r"\bvite con riduzione\b", "vite con riduzione"),
    (r"\bmanicotto riduz\.?\s*(?:doppi|do|dop|\.dop)\b", "manicotto di riduzione doppio"), (r"\bmanicotto riduz\.?", "manicotto di riduzione"),
    (r"\bmanicotto di ridu-", "manicotto di riduzione"), (r"\bmanicotto di collegam\.(?: f)?", "manicotto di collegamento"),
    (r"\bspina filettata cl\.(?: 4)?$", "spina filettata"), (r"\btirante ad occhiolo\b", "tirante a occhiolo"),
    (r"\bcollarextubi p\b", "collare per tubi"), (r"\bcollare tubi p\b", "collare per tubi"), (r"\bcollare x tubi\b", "collare per tubi"),
    (r"\bcollare x impianti c(?:l|li)\b", "collare per impianti di climatizzazione"), (r"\bcollare x impianti di\b", "collare per impianti"),
    (r"\bcollare a \"u\"|collare \"u\"", "collare a U"), (r"\bcoll\.rame\b", "collare in rame"), (r"\(conf\.(\d+)p?z?\)?", r"(\1 pz)"),
    (r"\(conf da (\d+)pz\)", r"(\1 pz)"), (r"\bfascetta cabl\. \(bus\b", "fascetta per cablaggio"), (r"\bfascetta cablaggio\b", "fascetta per cablaggio"),
    (r"\bfissacavo autoesting\b", "fissacavo autoestinguente"), (r"\bfissacavi chiuso\b", "fissacavo chiuso"),
    (r"\bchiodi p/bandelle\b", "chiodo per bandelle"), (r"\bin barattolo \(600x1barat\b", "in barattolo (600x1)"),
    (r"\bbandella rotolo (\d+) mt\.", r"bandella, rotolo da \1 m"), (r"\b(\d+) mt\.", r"\1 m"),
    (r"\bstaffa per vasi d espa(?:ns)?\b", "staffa per vasi d'espansione"), (r"\bstaffa per raccordi sani\b", "staffa per raccordi sanitari"),
    (r"\b-traversa diritta x sani\b", " traversa diritta per sanitari"), (r"\b-traversa curva r=43 xs\b", " traversa curva R=43 per sanitari"),
    (r"\bmensole lavabo\b", "mensole per lavabo"), (r"\btelaio per carton(?:ge|g)?\b", "telaio per cartongesso"),
    (r"\btelaio per$", ""), (r"\bmembrana antirumore per sanita\b", "membrana antirumore per sanitari"),
    (r"\bmensole per radiat\w*", "mensole per radiatori"), (r"\bfiss\. per radiatori\b", "fissaggio per radiatori"),
    (r"\brad\. (alluminio|tubolari) su cart\.", r"per radiatori \1 su cartongesso"), (r"\brad\. (alluminio|tubolari) su muratura\b", r"per radiatori \1 su muratura"),
    (r"\bgiravite a mano\b", "giravite a mano"), (r"\bpistola a batter\b", "pistola a batteria"),
    (r"\bschiuma poliuretanica fu\b", "schiuma poliuretanica fuoco"), (r"\bschiuma poliuretanica f$", "schiuma poliuretanica fuoco"),
    (r"\bschiuma poliuretanic?$", "schiuma poliuretanica"), (r"\bschiuma poliuretan$", "schiuma poliuretanica"),
    (r"\bschiuma poliur\. p$", "schiuma poliuretanica"), (r"\bschiuma x pistol$", "schiuma per pistola"),
    (r"\bsilicone neutro xse$", "silicone neutro per serramenti"), (r"\bsilicone n\. x serr\.", "silicone neutro per serramenti"),
    (r"\bneutro ser\.testa mo$", "silicone neutro per serramenti testa di moro"), (r"\bsilicone neutro ser$", "silicone neutro per serramenti"),
    (r"\bsilicone basso modu$", "silicone basso modulo"), (r"\bsilicone basso$", "silicone basso modulo"),
    (r"\bneutro edilizia tes$", "silicone neutro per edilizia testa di moro"), (r"\bsil neutro policarb$", "silicone neutro per policarbonato"),
    (r"\bsilic sanit neutro$", "silicone neutro per sanitari"), (r"\bsil\.sanitari neutro$", "silicone neutro per sanitari"),
    (r"\bsil\.\s?acetico sanitar$", "silicone acetico per sanitari"), (r"\bsil\.\s?acetico multiu(?:s)?$", "silicone acetico multiuso"),
    (r"\bsilicone acetico mu$", "silicone acetico multiuso"), (r"\bsilicone neutro sp$", "silicone neutro per specchi"),
    (r"\bsigil\.\s?acrilico ruv$", "sigillante acrilico ruvido"), (r"\bsigil\.acrilico lisci$", "sigillante acrilico liscio"),
    (r"\bsigillante refrat$", "sigillante refrattario"), (r"\bsig\.bituminoso\b", "sigillante bituminoso"),
    (r"\bad\. sig\.", "adesivo sigillante"), (r"\bsigillante adesivo\b", "adesivo sigillante"),
    (r"\bschiuma serramento elastica\b", "schiuma elastica per serramenti"),
    (r"\bugello erogatore per pistola i$", "ugello erogatore per pistola"), (r"\bntjh - ", "ntjh "),
    (r"\bstaffa per rinforzo sism$", "staffa per rinforzo sismico"), (r"\bstaffa ad angolo variabil$", "staffa ad angolo variabile"),
    (r"\bstaffaggio profilo ad ang$", "staffaggio per profilo ad angolo"), (r"\bcoperchio per profi-", "coperchio per profilo"),
    (r"\btappo profilo strut$", "tappo per profilo"), (r"\bdado rettangolare\b", "dado rettangolare"),
    (r"\bmensola fus profilo 41 doppio\b", "mensola per profilo FUS 41 doppio"), (r"\bprofilo con asole\b", "profilo con asole"),
    (r"\bset hss-g \((\d+)-(\d+) ?mm\) (\d+) pezzi\b", r"set punte hss-g \1-\2 mm (\3 pz)"),
    (r"\bstaffa vb hdg zincata a caldo\b", "staffa vb zincata a caldo"), (r"\bsistema di fissaggio kit\b", "sistema di fissaggio kit"),
(r"\bkit ricambi per sze\b", "kit ricambi per SZE"),
    (r"\bin kit da$", "in kit"), (r"\bin kit da (\d+) p(?:z)?$", r"(\1 pz)"),
    (r"\bmorsetto pm(cu|u)\b", r"morsetto pm\1"), (r"\bcartuccia chimica\b", "in cartuccia"),
    (r"\bpompetta pulizia fori\b", "pompetta per pulizia fori"), (r"\bpunta calcestruzzo areato\b", "punta per calcestruzzo aerato"),
    (r"\bset (\d+) pezzi\b", r"(\1 pz)"), (r"\bset (\d+) pz\.?", r"(\1 pz)"), (r"\(\s*(\d+)\s*pz\.?\s*\)", r"(\1 pz)"),
    (r"\b(barattolo|vaschetta|ricarica)\s+(\d+)\s*pz\b", r"\1 (\2 pz)"), (r"\b(barattolo|vaschetta|ricarica)\s+(\d+)p\b", r"\1 (\2 pz)"),
    (r"\b(\d+)pz\b", r"(\1 pz)"), (r"\((\d+)\s*pz\)\s*\)", r"(\1 pz)"), (r"\(\((\d+) pz\)", r"(\1 pz)"),
    (r"\bvite\.$", "vite"), (r"\bchiuso\.$", "chiuso"), (r"\bancora in acciao\b", "ancora in acciaio"),
    (r"\bancora acciaio\b", "ancora in acciaio"), (r"\btassello acc\.", "tassello in acciaio"), (r"\bbandella acciaio\b", "bandella in acciaio"),
    (r"\btassello ottone\b", "tassello in ottone"), (r"\btassello nylon\b", "tassello in nylon"),
    (r"\bfissatubo a fascetta\b", "fissatubo a fascetta"), (r"\bcl\.\s?b2\b", "classe B2"), (r"\bcl\.\s?(\d\.\d)\b", r"classe \1"),
    (r"\bcl\.$", ""), (r"\bgvz\b", "zincato"), (r"\bzinc\.", "zincato"), (r"\bz/b\b", "zincato bianco"),
    (r"\bhdg\b", "zincato a caldo"), (r"\bzincata a caldo\b", "zincato a caldo"),
    (r"\bstaffa vb zincato a caldo zincato a caldo\b", "staffa vb zincato a caldo"),
    (r"\bmetallo\b", "metallo"), (r"\bin acciaio inossidabile\b", "in acciaio inox"),
    (r"\s{2,}", " "),
]
_ESP = [(re.compile(a), b) for a, b in ESPANSIONI]

# --- tipi di prodotto scritti nella descrizione (in testa o in coda alla sigla); il piu' lungo vince ---------------------------
TIPI_SCRITTI = [
    "ancorante a battere", "ancorante per carichi pesanti", "tassello a rete", "tassello a calza", "tassello a chiodo",
    "tassello per cartongesso", "tassello metallico", "tassello per cavità", "tassello", "ancora", "percussore",
    "barra filettata", "tubo filettato", "bussola a rete", "dado esagonale medio", "dado esagonale",
    "dado a martello", "dado rettangolare", "rosetta", "occhiolo", "cancano", "pompetta per pulizia fori",
    "punta per calcestruzzo aerato", "pistola a batteria", "pistola", "manicotto di riduzione doppio", "manicotto di riduzione",
    "manicotto filettato", "manicotto di collegamento", "vite a testa esagonale", "vite a doppia filettatura",
    "vite per calcestruzzo", "vite per cartongesso", "vite flangiata", "vite con riduzione", "pinza per hm", "fissatubo chiuso",
    "fissatubo a fascetta", "fissatubo", "fissacavo autoestinguente", "fissacavo chiuso", "fissacavo", "gaffetta",
    "fascetta per cablaggio", "chiodo a percussione", "chiodo per bandelle in tessuto", "nastro preforato", "pinza pieganastro",
    "piastrina di fissaggio", "bandella perforata", "bandella in acciaio", "bandella in tessuto", "bandella", "tappo di copertura",
    "tappo per profilo", "tappo", "staffa per vasi d'espansione", "staffa per raccordi sanitari", "traversa diritta per sanitari",
    "traversa curva", "mensole per lavabo", "telaio per cartongesso", "membrana antirumore per sanitari", "mensole per radiatori",
    "fissaggio per radiatori", "collare pesante", "collare ad incastro", "collare a u", "collare per tubi",
    "collare per impianti di climatizzazione", "collare per impianti", "collare",
    "giravite a mano", "flangia a sella trasversale", "flangia a sella", "flangia", "connettore per profili", "connettore",
    "gomma per profili", "piede variabile per profili", "elemento di collegamento", "morsetto per trave", "morsetto",
    "mensola a sbalzo", "mensola per profilo", "profilo con asole", "profilo", "piastra di base", "spina filettata",
    "tirante a occhiolo", "coperchio per profilo", "staffa per rinforzo sismico", "staffa ad angolo variabile",
    "staffaggio per profilo ad angolo", "staffa", "controvento sismico per barra", "schiuma poliuretanica fuoco",
    "schiuma poliuretanica", "schiuma per pistola", "schiuma elastica per serramenti", "silicone neutro per serramenti",
    "silicone neutro per edilizia", "silicone neutro per policarbonato", "silicone neutro per sanitari", "silicone neutro per specchi",
    "silicone neutro", "silicone basso modulo", "silicone acetico per sanitari", "silicone acetico multiuso", "silicone acetico",
    "sigillante acrilico ruvido", "sigillante acrilico liscio", "sigillante refrattario", "sigillante bituminoso",
    "adesivo sigillante", "adesivo istantaneo", "adesivo di montaggio", "adesivo", "stucco riempitivo", "salviette multiuso",
    "spatole silicone", "beccucci per silicone", "beccucci schiuma", "ugello erogatore per pistola", "cemento espresso",
    "fresa per thermax", "fresa", "reggimensola", "set punte", "portainserti", "guaina per cpe", "kit ricambi", "kit",
    "sistema di fissaggio kit", "busta", "membrana", "telaio", "disco isolante",
]
TIPI_SCRITTI.sort(key=len, reverse=True)
_RX_TIPO = re.compile(r"(?<![\w'])(%s)(?![\w])" % "|".join(re.escape(t) for t in TIPI_SCRITTI))

# --- sigle dei modelli -> (tipo quando non e' scritto, opzioni) --------------------------------------------------------------
#   dim   = «AxB(xC)» e' la misura del pezzo in mm          mlen = «M10x110» = filetto x lunghezza
#   rng   = «25-30» e' l'intervallo del Ø del tubo/cavo     pd / pa = i pollici sono il Ø del tubo / un attacco
#   nomat = «inox» non e' il materiale (dischi per inox)    tutti = attacco = tutti i filetti («1/2" / M10»)
ANC_CH, ANC = "Ancorante chimico", "Ancorante"
MODELLI = [
    # ancoranti chimici, accessori
    (r"fis (?:em plus|sb|v plus|v zero|c 700 hp pro\.1|p plus)", ANC_CH, ""), (r"rm ii", ANC_CH, ""),
    (r"t-bond", ANC_CH, ""), (r"fis mr plus", None, ""), (r"fis (?:ac|am|db s pro)", "Pistola", ""),
    (r"ab g", None, ""), (r"pbb", None, ""), (r"buak", None, ""),
    (r"g(?= 1/2\")", "Tubo filettato", "pa"), (r"grd", "Manicotto di riduzione", "tutti"),
    (r"(?:barra filettata )?(?:gx|g)(?= m ?\d)", "Barra filettata", "mlen"), (r"fis a(?= m\d)", "Barra filettata", "mlen"),
    (r"fis(?= m \d)", "Barra filettata", "mlen"), (r"mu(?= m ?\d)", "Dado esagonale", ""), (r"u(?= \d+ x \d+| \d+x\d+| m\d)|um(?= \d)", "Rosetta", "dim"),
    (r"fis hk?(?= \d)", "Tassello a rete", "dim"), (r"sl(?= m\d)", ANC, ""),
    # ancoranti metallici
    (r"faz ii (?:classic|plus)(?: k)?", ANC, "dim"), (r"faz ii", ANC, "dim"), (r"fbs ii", "Vite per calcestruzzo", "dim"),
    (r"fbs(?= \d)", "Vite per calcestruzzo", "dim"), (r"fh ii", "Tassello", ""), (r"fze(?= \d)", "Percussore", ""),
    (r"fbn ii", ANC, "dim"), (r"fa(?= \d+x\d)", "Tassello", "dim"), (r"ea ii", ANC, ""), (r"ems(?= m\d)", ANC, "mlen"),
    (r"ehs(?= m\d)", "Percussore", "mlen"), (r"fna ii", "Tassello", "dim"), (r"ta(?= m\d)", "Tassello", ""),
    (r"slm", "Tassello", ""), (r"gm(?= \d)", "Tassello", ""),
    # fissaggi prolungati e universali
    (r"sxrl", "Tassello prolungato", "dim"), (r"sxr", "Tassello prolungato", "dim"), (r"hybridpower", "Tassello prolungato", "dim"),
    (r"n(?= \d+x\d)", "Tassello a chiodo", "dim"), (r"duopower", "Tassello", "dim"), (r"duoseal", "Tassello", "dim"),
    (r"duotec", "Tassello", ""), (r"duohm", "Tassello", "dim"), (r"duoblade", "Tassello", ""), (r"ux", "Tassello", "dim"),
    (r"sx plus", "Tassello", "dim"), (r"sx", "Tassello", "dim"), (r"fixtainer duopower s", None, ""),
    (r"s(?= \d+\b)", "Tassello", ""), (r"fu(?= \d+x\d)", "Tassello", "dim"), (r"sbs(?= \d)", "Tassello", ""),
    (r"sbn(?= \d)", "Tassello", ""), (r"sb(?= \d+/)", "Tassello", ""), (r"m(?= +\d+ tassello)", "Tassello", ""),
    (r"gb(?= +\d)", "Tassello", ""), (r"ms(?= \d+x\d)", "Tassello", "dim"),
    # lastre e soffitti
    (r"rdm?(?= )", "Manicotto di riduzione", "tutti"), (r"sks", "Vite a testa esagonale", "dim mlen"),
    (r"hm-z", None, ""), (r"hm(?= \d)", "Tassello", "dim"), (r"kd[hdov]?(?= \d)", "Ancora", ""), (r"gks?(?= )", None, ""),
    (r"gkm", None, ""), (r"fps-fpb", None, "dim"), (r"fsn-tpb", None, "dim"), (r"vpc", "Vite", "dim"),
    # materiali elettrici
    (r"scn", "Fissatubo", ""), (r"ft(?= \d)", "Fissatubo", ""), (r"sch", "Fissacavo", "rng"), (r"ff(?= \d)", None, "rng"),
    (r"bsmd", "Gaffetta", ""), (r"u?bn(?= \d)", "Fascetta per cablaggio", "dim"), (r"ed(?= \d)", "Chiodo a percussione", ""),
    (r"np(?= \d)", "Nastro preforato", ""), (r"pn(?= )", None, ""), (r"pt(?= )", None, ""), (r"tza", None, ""),
    (r"lb[vfk](?= \d)", "Bandella", ""), (r"kit quick-fix", None, ""),
    # idrotermosanitari
    (r"wb(?= \d)", None, ""), (r"wds?(?= \d|$)", None, ""), (r"wdc", None, ""), (r"wst", None, ""), (r"pf[ds](?= \d)", None, ""),
    (r"ttp", "Tappo", ""), (r"ve(?= \d)", None, ""), (r"omega", None, ""), (r"lc? plus", None, ""), (r"premium", "Fissaggio", ""),
    (r"ml(?= \d)", None, ""), (r"tcs", "Telaio per cartongesso", ""), (r"klima (?:klik|strong|top)", None, ""),
    (r"thermax ii", "Fissaggio", ""), (r"thermax", "Fissaggio", ""), (r"r[cx](?= )", "Fissaggio", ""), (r"t[cx](?= )", "Fissaggio", ""),
    (r"tf(?= \d)", None, ""), (r"rt(?= )", None, ""), (r"cpt-m", "Collare", "pd"), (r"cpt", "Collare", "pd"),
    (r"sts plus", None, "mlen"), (r"hed", None, ""), (r"cps-v", None, ""), (r"cpe[- ]s?l?", "Collare per tubi", "pa"),
    (r"frs-l v", "Collare", "rng"), (r"cuv", "Collare", ""),
    # isolamento
    (r"dt(?= \d)", None, ""), (r"dipk", None, ""), (r"iso disc", "Disco isolante", ""), (r"fid-v", None, ""), (r"fid ii(?: plus)?", None, ""),
    # schiume, sigillanti, adesivi
    (r"pup? fs", "Schiuma poliuretanica", ""), (r"pup? t(?= )", "Schiuma poliuretanica", ""), (r"pup? mega ?max", "Schiuma poliuretanica", ""),
    (r"pu 1k", "Schiuma poliuretanica", ""), (r"pup m4", None, ""), (r"pupk", None, ""), (r"pupm", None, ""), (r"pur(?= \d)", None, ""),
    (r"pup?(?= \d)", "Schiuma poliuretanica", ""), (r"fastgrip(?: manuale)?", None, ""),
    (r"snf|sbm|snp|sns|sn(?= \d)|sas|sam", "Silicone", ""), (r"sar|sa(?= \d)", "Sigillante acrilico", ""),
    (r"sa (?:flex|rapid color)", None, ""), (r"sat", None, ""), (r"sr(?= )", "Sigillante refrattario", ""), (r"sb(?= 280)", None, ""),
    (r"fiam plus", None, ""), (r"dec", None, ""), (r"kpm", None, ""), (r"ntjh(?: sg20)?", None, ""), (r"sg20", None, ""),
    (r"sal70", None, ""), (r"kd (?:flex ?20|ultra 60|high tack|crystal 40)", None, ""), (r"asp", None, ""), (r"mk$", None, ""),
    # punte, inserti, dischi
    (r"quattric ii", "Punta", ""), (r"sds plus ii pointer v", "Punta", ""), (r"sds plus ii", "Punta", ""),
    (r"sds max iv", "Punta", ""), (r"sds (?:max|plus) i(?= )", "Scalpello", ""), (r"pointer u", "Punta", ""),
    (r"sdx(?= \d)", "Punta", ""), (r"pmn", None, ""), (r"hss-(?:r|co)", "Punta", ""), (r"pv(?= \d)", None, ""),
    (r"fc(?= \d)", None, ""), (r"fml", None, ""), (r"fm(?= )", None, ""), (r"fpb", "Inserto", ""), (r"fbh", None, ""),
    (r"fcd-(?:ces|fhp|fp)", "Disco", "dim nomat"),
    # SaMontec: collari
    (r"etr", "Collare", ""), (r"fci", "Collare", "pd"), (r"fetr-c", "Collare", ""), (r"fgrs", "Collare", "rng"),
    (r"frlh", "Collare", "pd"), (r"frs-l", "Collare", "rng"), (r"frsh", "Collare", "rng"), (r"frsk", "Collare", "rng"),
    (r"frsm", "Collare", "rng pd"), (r"frsn", "Collare", "rng"), (r"frsp(?: c)?", "Collare", "pd"), (r"frs", "Collare", "rng pd"),
    (r"frx", None, "pd"), (r"kft", "Collare", ""), (r"sgs", "Collare", "rng"), (r"fmfsc", "Collare", ""), (r"lgs", None, ""),
    # SaMontec: profili e accessori
    (r"alks?", "Mensola a sbalzo", ""), (r"ak(?= \d)", None, ""), (r"fhs clix(?: l)?", None, "mlen"), (r"fls", None, ""),
    (r"fsm clix(?: [mp])?", None, ""), (r"hk(?= \d)", None, ""), (r"mw(?: clix)?", None, ""), (r"sf(?: clix| l)", None, ""),
    (r"sv(?= )", None, ""), (r"tkr", None, ""), (r"ws(?= \d)", None, ""), (r"ms(?= \d+/\d)", None, ""), (r"fcs ?n?(?= m)", None, "mlen"),
    (r"fcam", "Mensola a sbalzo", ""), (r"fca", "Mensola a sbalzo", ""), (r"fcn clix(?: [smp])?", "Dado", ""), (r"fcn", "Dado", ""),
    (r"faf", None, ""), (r"fff", None, ""), (r"fuf(?: oc)?", None, ""), (r"fus(?= \d)", "Profilo", ""), (r"pfaf", None, ""),
    (r"pfff", None, ""), (r"pfuf(?: oc)?", None, ""), (r"pfcn", None, ""), (r"psfq?", None, ""), (r"puws", None, ""), (r"pvb", None, ""),
    (r"pwk", None, ""), (r"wk(?= \d)", None, ""), (r"vb$", None, ""), (r"zks", None, "mlen"), (r"s-(?:faf|rod|va|vb)", None, ""),
    (r"sae", None, ""), (r"fas[lm](?= \d)", None, ""), (r"ffp-?c", None, ""), (r"ag(?= \d)", None, "dim"), (r"ems(?= 31)", None, ""),
    (r"gp[ls]", None, ""), (r"gs(?= \d)", None, ""), (r"sts t", None, "dim"), (r"stst", None, "dim"), (r"tk ?l", None, ""),
    (r"vm(?= )", None, ""), (r"gwb", None, ""), (r"fec(?= \d)", None, ""), (r"wic", None, ""), (r"wis", None, ""),
    (r"fwi-s(?:b|gy)-kit", None, ""), (r"pfm(?= \d)", None, ""), (r"l-boxx flb", None, ""), (r"cpf", None, "dim"),
    (r"pm(?:cu|u)$", None, ""),
]
_MODELLI = [(re.compile(r"(?:%s)(?![a-z0-9])(?!-[a-z])" % rx), tipo, set(op.split())) for rx, tipo, op in MODELLI]

GRAFIA = {"plus": "Plus", "zero": "Zero", "classic": "Classic", "clix": "Clix", "duopower": "DuoPower", "duoseal": "DuoSeal",
          "duotec": "DuoTec", "duohm": "DuoHM", "duoblade": "DuoBlade", "hybridpower": "HybridPower", "quattric": "Quattric",
          "thermax": "Thermax", "klima": "Klima", "klik": "Klik", "strong": "Strong", "top": "Top", "premium": "Premium",
          "pointer": "Pointer", "omega": "Omega", "fastgrip": "FastGrip", "mega": "Mega", "max": "Max", "megamax": "Mega Max",
          "flex": "Flex", "ultra": "Ultra", "crystal": "Crystal", "rapid": "Rapid", "color": "Color", "high": "High",
          "tack": "Tack", "t-bond": "T-Bond", "l-boxx": "L-BOXX", "fixtainer": "Fixtainer", "manuale": "manuale", "pro": "Pro",
          "pro.1": "PRO.1", "quick-fix": "Quick-Fix", "kit": "Kit", "ii": "II", "iv": "IV", "i": "I", "oc": "OC"}
MINUSCOLE = {"kit", "set", "m", "mm", "con", "in", "a", "e", "di", "da", "per", "ad", "al", "su", "il", "la", "le", "del", "dei", "un", "lato"}
COLORI_SIGLA = {"bi": "bianco", "tr": "trasparente", "gr": "grigio", "ne": "nero", "tm": "testa di moro"}
COLORI = {"bianco": "bianco", "bianca": "bianco", "nero": "nero", "nera": "nero", "grigio": "grigio", "trasparente": "trasparente",
          "testa di moro": "testa di moro"}


def sigla(testo):
    """«sx plus» -> «SX Plus», «fbn ii» -> «FBN II», «fis em plus» -> «FIS EM Plus»"""
    return " ".join(GRAFIA.get(w, w.upper()) for w in testo.split())


def _parola(w):
    if w in MINUSCOLE or re.fullmatch(r"[à-ù]", w):
        return w
    if re.search(r"\d", w) or (len(w) <= 3 and re.fullmatch(r"[a-z?]+", w)) or re.fullmatch(r"[a-z]{1,4}(?:-[a-z0-9]{1,4})+", w):
        return w.upper()
    return GRAFIA.get(w, w)


def _pollici(t):
    t = t.rstrip('"')
    if "." in t:
        a, b = t.split(".", 1)
        n, d = b.split("/")
        return float(a) + float(n) / float(d)
    if "/" in t:
        n, d = t.split("/")
        return float(n) / float(d)
    return float(t)


def _mm(x):
    return it(numero(x))


def analizza(cod, descr, riga=None):
    riga = riga or {}
    serie = (riga.get("serie") or "").lower()
    d = " ".join(descr.split())
    d = RISCRITTE.get(d, d)
    s = d.lower()
    for rx, b in _ESP:
        s = rx.sub(b, s).strip()
    at = {}

    # --- tipo scritto in testa, poi sigla del modello; altrimenti sigla in testa e tipo scritto dopo -------------------
    tipo, modello, op = None, None, set()
    mt = _RX_TIPO.match(s)
    if mt:
        tipo, s = mt.group(1), s[mt.end():].strip()
    for rx, t, o in _MODELLI:
        mm = rx.match(s)
        if mm:
            modello, op = mm.group(0).strip(), o
            s = s[mm.end():].strip(" -")
            m2 = re.match(r"(?:barra filettata )(.*)", modello)
            if m2:
                modello = m2.group(1)
            if tipo is None:
                ms = next((x for x in _RX_TIPO.finditer(s)
                           if not re.search(r"\b(?:con|e|per|di|a|in)\s+$", s[:x.start()])), None)
                if ms:
                    tipo = ms.group(1)
                    s = (s[:ms.start()] + " " + s[ms.end():]).strip()
                else:
                    tipo = t.lower() if t else None
            break
    if modello:
        at["tipo_base"] = F(sigla(modello))

    specifiche = []          # pezzi che vanno dopo la virgola, gia' formattati

    # --- confezione ----------------------------------------------------------------------------------------------------
    mc = re.search(r"\((\d+) pz\)", s)
    conf = None
    if mc:
        conf = int(mc.group(1))
        at["confezione"] = F("%d pz" % conf, num=float(conf), unita="pz")
        s = (s[:mc.start()] + s[mc.end():]).strip()
    mr = re.search(r"\brotolo da (\d+) m\b", s)
    if mr:
        at["confezione"] = F("rotolo da %s m" % mr.group(1), num=float(mr.group(1)), unita="m")

    # --- lunghezza in metri (profili, tubo filettato, guaina) ----------------------------------------------------------
    if not (modello or "").startswith(("wis", "fwi")) and not mr and "schiuma" not in (tipo or ""):
        ml = re.search(r"(?:^|(?<=[\s-]))(?:l=)?(\d+(?:[.,]\d+)?)\s?m(?![\w/])", s) or re.search(r"\bl=(\d+)m\b", s)
        if ml:
            v = numero(ml.group(1))
            at["lunghezza"] = F("%s m" % it(v), num=v * 1000, unita="mm")
            s = (s[:ml.start()] + " " + s[ml.end():]).strip(" -")
            specifiche.append((3, "lunghezza %s m" % it(v)))

    # --- filetti metrici e lunghezze M10x110 ---------------------------------------------------------------------------
    filetti = []
    if not modello and tipo in ("occhiolo", "cancano"):
        op = {"mlen"}                    # «Occhiolo M10x77», «Cancano M10x93»: filetto x lunghezza
    if "mlen" in op:
        mx = re.search(r"\bm ?(\d+) ?x ?(\d+)\b(?![/\d])", s)
        if mx:
            filetti.append("M" + mx.group(1))
            at["lunghezza"] = F("%s mm" % mx.group(2), num=float(mx.group(2)), unita="mm")
            s = (s[:mx.start()] + " " + s[mx.end():]).strip()
            specifiche.append((3, "lunghezza %s mm" % mx.group(2)))
    for mf in re.finditer(r"(?<![\w/])m ?(\d+)(?: ?/ ?m ?(\d+))?(?![\d/x\w])", s):
        filetti.append("M" + mf.group(1) + ("/M" + mf.group(2) if mf.group(2) else ""))
    s = re.sub(r"(?<![\w/])m ?(\d+)(?: ?/ ?m ?(\d+))?(?![\d/x\w])", " ", s).strip()
    mf2 = re.search(r"(?<=/)m(\d+)\b(?![/x])", s)                 # «12/m8» (FH II), «1/2/m10» (RD)
    if mf2:
        filetti.append("M" + mf2.group(1))
        s = (s[:mf2.start() - 1] + " " + s[mf2.end():]).strip()

    # --- pollici -----------------------------------------------------------------------------------------------------
    pollici = re.findall(r'(?<![\d.])(\d+\.\d/\d"|\d/\d"|\d+")', s)
    if pollici and ("pd" in op or "pa" in op or "tutti" in op or modello is None):
        s = re.sub(r'(?<![\d.])(\d+\.\d/\d"|\d/\d"|\d+")', " ", s).strip()
        if "pd" in op:
            p = pollici[0]
            at["diametro"] = F(p, num=_pollici(p), unita='"')
            specifiche.append((1, "Ø" + p))
        else:
            gas = " gas" if re.search(r"\bgas\b", s) else ""
            s = re.sub(r"\bgas\b", "", s).strip()
            filetti = [p + gas for p in pollici] + filetti
    if filetti:
        att = (" / ".join(filetti)) if ("tutti" in op or len(filetti) > 1) else filetti[0]
        num = float(re.match(r"M(\d+)", filetti[0]).group(1)) if filetti[0].startswith("M") else _pollici(filetti[0].split()[0])
        at["attacco"] = F(att, num=num, unita="M" if filetti[0].startswith("M") else '"')
        specifiche.append((2, att))

    # --- Ø scritti «d16», «d 12», «d15-16», «d 15/16» -------------------------------------------------------------------
    md = re.search(r"\bd ?(\d+)(?:([-/])(\d+))?\b", s)
    if md:
        testo = md.group(1) + (md.group(2) + md.group(3) if md.group(3) else "")
        at["diametro"] = F(testo + " mm", num=float(md.group(1)), unita="mm")
        s = (s[:md.start()] + " " + s[md.end():]).strip()
        specifiche.append((1, "Ø%s mm" % testo))

    # --- intervallo del Ø (collari, fissacavi, fascette): «25-30», «15 - 19», «frs-l v 3/4 25-30 mm» --------------------
    if "rng" in op and "diametro" not in at:
        mg = re.search(r"(?<![\d/.,])(\d+)\s?-\s?(\d+)(?![\d/,.\"])(?:\s?mm\b)?", s)
        if mg and int(mg.group(1)) < int(mg.group(2)):
            at["diametro"] = F("%s-%s mm" % (mg.group(1), mg.group(2)), num=float(mg.group(1)), unita="mm")
            s = (s[:mg.start()] + " " + s[mg.end():]).strip()
            specifiche.append((1, "Ø%s-%s mm" % (mg.group(1), mg.group(2))))

    # --- dimensioni in mm ------------------------------------------------------------------------------------------------
    mdim = None
    if "dim" in op and not re.search(r"\bfbs 40x40\b", d.lower()):
        mdim = re.search(r"(?<![\d/.,])(\d+(?:,\d+)?) ?x ?(\d+(?:,\d+)?)(?: ?x ?(\d+(?:,\d+)?))?(?![\d/,.])(?: ?mm\b)?", s)
    if not mdim:
        mdim = re.search(r"(?<![\d/.,])(\d+(?:,\d+)?) ?x ?(\d+(?:,\d+)?)(?: ?x ?(\d+(?:,\d+)?))? ?mm\b", s)
    if mdim:
        parti = [g for g in mdim.groups() if g]
        at["dimensioni"] = F(" x ".join(_mm(p) for p in parti) + " mm")
        s = (s[:mdim.start()] + " " + s[mdim.end():]).strip()
        specifiche.append((0, "x".join(_mm(p) for p in parti) + " mm"))

    # --- materiale e finitura --------------------------------------------------------------------------------------------
    COMPONENTE = r"(?:vite|viti|dado|radiatori|per|ramata)\s+"
    mi = re.search(r"(?:\binox\s+)?(?<!\w)(?<!hs-)(a[24])(?:-(70|80))?\b", s)
    if mi and "nomat" not in op and not re.search(COMPONENTE + r"(?:inox\s+)?" + re.escape(mi.group(0)) + r"\b", s):
        mat = "acciaio inox " + mi.group(1).upper() + ("-" + mi.group(2) if mi.group(2) else "")
        at["materiale"] = F(mat)
        s = (s[:mi.start()] + " " + s[mi.end():]).strip(" -")
    elif "nomat" in op:
        s = re.sub(r"\binox\b", "per inox", s)
    else:
        for parola, valore in (("inox", "acciaio inox"), ("acciaio", "acciaio"), ("ghisa", "ghisa"), ("nylon", "nylon"),
                               ("ottone", "ottone"), ("legno", "legno"), ("metallo", "metallo")):
            mm2 = re.search(r"(?:\bin\s+)?\b%s\b" % parola, s)
            if mm2 and not re.search(COMPONENTE + r"(?:in\s+)?" + parola + r"\b", s):
                at["materiale"] = F(valore)
                s = (s[:mm2.start()] + " " + s[mm2.end():]).strip()
                break
    fin = None
    for rx, valore in ((r"\bzincato a caldo\b", "zincato a caldo"), (r"\bzincato bianco\b", "zincato bianco"),
                       (r"\bzincat[oa]\b", "zincato"), (r"\bcromato\b", "cromato")):
        mz = re.search(rx, s)
        if mz:
            fin = valore
            s = (s[:mz.start()] + " " + s[mz.end():]).strip()
            break
    if fin:
        at["finitura"] = F(fin)

    # --- classe di reazione al fuoco, temperatura ------------------------------------------------------------------------
    mb = re.search(r"\bclasse b2\b", s, re.I)
    if mb:
        at["reazione_fuoco"] = F("B2")
        s = (s[:mb.start()] + " " + s[mb.end():]).strip()
        specifiche.append((4, "classe B2"))
    mg = re.search(r"\bcon guarnizione in silicone\b", s)
    if mg:
        at["guarnizione"] = F("silicone")
    if (modello or "") == "sr":
        mtp = re.search(r"\b(\d+)°", s)
        if mtp:
            at["temperatura"] = F("%s °C" % mtp.group(1), num=float(mtp.group(1)), unita="°C")
            s = (s[:mtp.start()] + " " + s[mtp.end():]).strip()
            specifiche.append((5, "%s °C" % mtp.group(1)))
    s = re.sub(r"(?<![\w.])([4-8]\.[68])\b(?!\s*mm)", r"classe \1", s) if tipo in ("barra filettata", "occhiolo") else s
    s = re.sub(r"\bclasse classe\b", "classe", s)
    mcl = re.search(r"\bclasse (\d\.\d)\b", s)
    if mcl:
        specifiche.append((4, "classe " + mcl.group(1)))
        s = (s[:mcl.start()] + " " + s[mcl.end():]).strip()

    # --- colore ----------------------------------------------------------------------------------------------------------
    colore = None
    mcs = re.search(r"\b(310|280)\s?-\s?(bi|tr|gr|ne|tm)\b", s) or re.search(r"(?<![\w-])(bi|ne)\b(?=\s|$)", s)
    if mcs and (modello or tipo):
        colore = COLORI_SIGLA[mcs.groups()[-1]]
        s = (s[:mcs.end() - len(mcs.groups()[-1])].rstrip(" -") + " " + s[mcs.end():]).strip()
    for parola in sorted(COLORI, key=len, reverse=True):
        mw = re.search(r"\b%s\b" % parola, s)
        if mw:
            if colore and colore != COLORI[parola] and not (colore == "testa di moro"):
                colore = "?"
            elif not colore:
                colore = COLORI[parola]
            s = (s[:mw.start()] + " " + s[mw.end():]).strip()
    if colore is None and "fascette bn bianche" in serie:
        colore = "bianco"
    elif colore is None and "fascette ubn nera" in serie:
        colore = "nero"
    elif colore == "trasparente" and "fascette bn bianche" in serie:
        colore = "?"                       # «Bn 3,6 X 150 Transparent» nella Serie «Fascette Bn Bianche»: contraddizione
        s += " trasparente"
    if colore and colore != "?":
        at["colore"] = F(colore)
        specifiche.append((6, colore))

    # --- attacco SDS ------------------------------------------------------------------------------------------------------
    msds = re.search(r"\bsds[ -](plus|max)\b", (modello or "") + " " + serie)
    if msds:
        at["attacco"] = F("SDS " + msds.group(1).capitalize())

    # --- nome -------------------------------------------------------------------------------------------------------------
    s = re.sub(r"\s{2,}", " ", s).strip(" ,-")
    resto = " ".join(_parola(w) for w in s.split())
    resto = re.sub(r"\b([A-Z]{2,})-([a-z]{1,3})\b", lambda m: m.group(1) + "-" + m.group(2).upper(), resto)
    resto = re.sub(r"(\d)X(\d)", r"\1x\2", resto).replace("( )", "").replace("()", "")
    pezzi = []
    if tipo:
        pezzi.append(re.sub(r"\b(cpe|hm|sze|vb|thermax)\b", lambda m: GRAFIA.get(m.group(1), m.group(1).upper()), tipo))
    if modello:
        pezzi.append(sigla(modello))
    if resto:
        pezzi.append(resto)
    nome = " ".join(pezzi)
    if "materiale" in at:
        mcon = re.search(r" con ", nome)
        pezzo = " in " + at["materiale"]["valore"]
        nome = (nome[:mcon.start()] + pezzo + nome[mcon.start():]) if mcon else nome + pezzo
    if specifiche:
        nome += ", " + ", ".join(t for _, t in sorted(specifiche, key=lambda x: x[0]))
    if fin:
        nome += ", " + fin
    if conf:
        nome += " (%d pz)" % conf
    if "attacco" in at and at["attacco"]["valore"].startswith("SDS") and "sds" not in nome.lower():
        nome += ", attacco " + at["attacco"]["valore"]
    nome = re.sub(r"\s{2,}", " ", nome).strip(" ,")
    nome = re.sub(r"\s+,", ",", nome)
    nome = nome[:1].upper() + nome[1:]
    at = fischer_fonti.integra(cod, d, at)
    if tipo == "punta" and at.get("diametro", {}).get("origine") == "sito":
        # la scheda dice che «10/150/215» = Ø / lunghezza di lavoro / lunghezza totale (fischer_fonti.py)
        mp = re.search(r"\s*(\d+)/(\d+)/(\d+)", nome)
        if mp:
            extra = ", Ø%s mm, lunghezza di lavoro %s mm, lunghezza %s mm" % mp.groups()
            nome = nome[:mp.start()] + nome[mp.end():]
            nome = re.sub(r"(, attacco SDS \w+)?$", lambda m: extra + (m.group(0) or ""), nome, count=1)
    return nome, at


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
_LUNGHEZZE = {"549922": "160 / 165", "549929": "260 / 265", "549927": "310 / 315"}
AMBIGUI = [
    (r"(?<![\w/.])(\d{1,3}/\d{1,3}(?:/\d{1,3})?)(?![\w/\"])", "«%s»: misure del modello (Ø / spessore fissabile / lunghezza…: "
                                                              "lo dicono solo le schede) o pollici senza virgolette: lasciato nel nome"),
    (r"\b(390 S|300 T|310|750)\b(?! ?mm)", "«%s»: millilitri della cartuccia/bombola? L'unita' non e' scritta: lasciato nel nome"),
    (r"(\(\d+\))(?! pz)", "«%s»: numero senza unita' (confezione? misura?): lasciato nel nome"),
    (r"^tassello\b.*?\b(\d+ V)\b", "«%s» del tassello: V e' la lettera della variante del modello, non volt: lasciata nel nome"),
    (r"^collare in rame\b","«Collare in rame»: in rame o per tubi di rame? Nessun materiale"),
    (r"\b(L=\d+)\b", "«%s» senza unita': nessuna lunghezza, lasciato nel nome"),
    (r"\bFBS (40x40)\b", "«%s»: quasi certamente 4x40 (refuso): nessuna dimensione"),
    (r"^fascetta per cablaggio BN trasparente\b", "Colore: la descrizione dice «Transparent», la Serie «Fascette Bn Bianche»: "
                                                  "nessun colore"),
    (lambda c, n, at: _LUNGHEZZE.get(c.lstrip("0")),
     "Lunghezza totale: catalogo e sito non coincidono (%s mm): non inserita, resta nel nome il numero del catalogo"),
]
_analizza_base = analizza


def analizza(cod, descr, *riga):
    nome, at = _analizza_base(cod, descr, *riga)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI)
    return nome, at
