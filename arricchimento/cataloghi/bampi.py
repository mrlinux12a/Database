# -*- coding: utf-8 -*-
"""Catalogo "Bampi" (Bampi SpA: sistemi di scarico e risciacquo WC). 556 articoli, tre Linee del CSV:
  * 001 Bamplast PP-TECH (266): tubi e raccordi di scarico in polipropilene, ognuno con la sua SIGLA in testa
    (Htb Curva, Htea Braga, Htem/Htdm Tubo a 1/2 bicchieri, Htr Aumento, Htrr Bicchiere ridotto, Htre Ispezione, Htsb Curva WC,
    Htsw Curva tecnica, Htu Manicotto scorrevole…);
  * 025 Accessori scarico (117): anelli, morsetti in gomma, raccordi di transizione PVC/PP, tappi, sifoni, curve WC,
    attrezzi, collari Polo-clip, valvole antiriflusso, guaine Fonodbam/Fonoecodbam, sistemi tagliafuoco (manicotti, banda,
    sacchetti);
  * 030 Risciacquo WC (173): cassette esterne e da incasso, telai, placche, galleggianti e valvole Bampimec, ricambi.

Come si legge la descrizione
  Bamplast (regole): «Htb Curva 87°30' Bamplast Pp-tech Ø110mm»  ->  «Curva 87°30' Ø110 mm, Bamplast PP-tech HTB»
      la sigla e' il MODELLO (come «modello SV» di Watts / «figura 130R» di Georg Fischer) -> tipo_base «Bamplast PP-tech HTB»
      in fondo al nomeV1 (tolto dal nomeV2); l'angolo resta nel nome (nessun attributo «angolo»);
      Ø senza «mm» (Ø110x40, Ø110 L.1000) = mm: la pagina del sito elenca i diametri del sistema «32, 40, 50, 75, 90, 110, 125,
      160 mm»; «L.1000» = mm: il sito parla del «tubo Ø 110 mm da 1 bicchiere della lunghezza di 1 metro» (TEM111000);
      Ø doppio/triplo (braghe, riduzioni, curve tecniche) -> diametro «110 x 40 mm» (num = il primo);
      «Con Attacco / Derivazione Destro Ø40» -> attacco «Ø40 mm» (il lato resta nel nome).
  Accessori scarico (regole per gruppo, `_accessori`) e Risciacquo WC (tabella NOMI codice per codice: descrizioni corte con
      il modello in testa, «Wc» in testa, ricambi «Per Andromeda/crux»): il modello (Bsilent, Multy, Siry, Vela, Ti, Flow,
      Queen, Wave, Pulsar, Push One…) -> tipo_base in fondo al nomeV1; «Per <modello>» di un ricambio -> compatibilita'.
  Abbreviazioni: Pehd = PE-HD, Pneo (lasciato: pneumatica? nome di gamma?), Cannotto = canotto, 2tasti = 2 tasti, lt = l.
Dati di famiglia dalle pagine HTML di bampi.it in `bampi_fonti.py` (origine `sito`; nessuna pagina ha i codici del catalogo).
Lasciati nel nome (AMBIGUE): misure senza unita' (H.50 dei manicotti tagliafuoco, H.230, L.180, L.72/L.96 delle viti, Ø50/32
dei tubi di cacciata e dei morsetti, 63x30x3 delle guarnizioni), «Pneo», «laterale e inferiore» delle Multy, «Hted Braga
Scagno», «67°» di BBO090067 (le sorelle «67°30'»), REI 180 (catalogo) / EI 180 (sito).
"""
import re

from ..comuni import F, it, numero
from . import bampi_fonti as fonti

VUOLE_RIGA = True
AMBIGUE = {}


def _amb(cod, frase):
    AMBIGUE.setdefault(cod, []).append(frase)


def _mm(t, origine="descrizione"):
    v = numero(t)
    return F("%s mm" % it(v), origine, v, "mm")


def _diam(gruppo):
    """«110x40x40» -> F('110 x 40 x 40 mm', num 110)"""
    parti = [p for p in re.split(r"\s*x\s*", gruppo) if p]
    return F(" x ".join(parti) + " mm", "descrizione", numero(parti[0]), "mm")


# ============================================================ 001 Bamplast PP-tech
TIPI = [   # (testo della descrizione in minuscolo, nome)
    (r"riduzione eccentrico", "Riduzione eccentrica"), (r"curva wc", "Curva WC"), (r"\bun bicchiere\b", "a 1 bicchiere"),
    (r"\b2 bicchieri\b", "a 2 bicchieri"), (r"con tappo vite", "con tappo a vite"),
]


def _bamplast(cod, d):
    m = re.match(r"(Ht\w*)\s+(.*)$", d)
    sigla, s = m.group(1).upper(), m.group(2)
    s = re.sub(r"(?i)bamplast\s+pp-tech|bamplast", " ", s).replace("ø", " Ø")
    s = " ".join(s.split())
    at = {}
    # Ø principale (il primo), eventuale attacco/derivazione laterale
    lato = re.search(r"(?i)\bcon (attacco|derivazione) (destro/sinistro|destro|sinistro) Ø(\d+)(mm)?", s)
    if lato:
        s = s.replace(lato.group(0), " ")
    md = re.search(r"Ø(\d+(?:x\d+)*)(mm)?", s)
    ml = re.search(r"\bL\.(\d+)\b", s)
    tipo = s[:md.start()] if md else s
    resto = s[md.end():] if md else ""
    if ml:
        resto = resto.replace(ml.group(0), " ")
        tipo = tipo.replace(ml.group(0), " ")
    tipo = " ".join((tipo + " " + resto).split()).lower()
    for a, b in TIPI:
        tipo = re.sub(a, b, tipo)
    # «a 1 bicchiere» subito dopo «Tubo»
    mb = re.search(r"\s*(a [12] bicchier[ei])", tipo)
    if mb and tipo.startswith("tubo"):
        tipo = "tubo " + mb.group(1) + tipo.replace(mb.group(0), "")[4:]
    tipo = tipo.replace("wc", "WC")
    parti = []
    if md:
        at["diametro"] = _diam(md.group(1))
        nome = tipo.split(" con ")[0] + " Ø%s mm" % md.group(1)
        coda = (" con " + tipo.split(" con ", 1)[1]) if " con " in tipo else ""
        if coda:
            parti.append(coda.strip())
    else:
        nome, coda = tipo, ""
    if ml:
        at["lunghezza"] = _mm(ml.group(1))
        parti.insert(0, "lunghezza %s mm" % ml.group(1))
    if lato:
        lati = {"destro": "destro", "sinistro": "sinistro", "destro/sinistro": "destro/sinistro"}[lato.group(2).lower()]
        parti.append("con %s %s Ø%s mm" % (lato.group(1).lower(), lati, lato.group(3)))
        at["attacco"] = F("Ø%s mm" % lato.group(3), "descrizione", float(lato.group(3)), "mm")
    if re.search(r"curva 67°(?!30)", nome.lower()):
        _amb(cod, "«67°» mentre le curve sorelle HTB scrivono «67°30'»: lasciato com'e' nel nome")
    if "scagno" in nome.lower():
        _amb(cod, "«Braga scagno»: parola non spiegata (scagno = sgabello? forma della braga?), lasciata nel nome")
    if md and not md.group(2):
        pass   # unita' mm dalla pagina del sito (diametri del sistema in mm): non e' un'ambiguita'
    at["tipo_base"] = F("Bamplast PP-tech " + sigla, "descrizione")
    nome = nome[:1].upper() + nome[1:]
    nome = ", ".join([nome] + parti) + ", Bamplast PP-tech " + sigla
    fonti.integra("bamplast", at)
    return nome, at


# ============================================================ 025 Accessori scarico (gruppi regolari)
def _accessori(cod, d, riga):
    """-> (nome, extra, famiglia delle fonti) o None"""
    s = " ".join(d.split())
    l = s.lower()
    serie = (riga or {}).get("serie") or ""
    m = re.match(r"(?i)anello in gomma Ø(\d+)mm per raccordo polipropilene-ht-100$", s)
    if m:
        return ("Anello in gomma Ø%s mm per raccordi in polipropilene HT 100" % m.group(1),
                {"mat": "gomma", "comp": "raccordi in polipropilene HT 100"}, None)
    m = re.match(r"(?i)morsetto gomma Ø(\d+) per tubo Ø(\d+)÷(\d+)mm$", s)
    if m:
        return ("Morsetto in gomma Ø%s per tubo Ø%s÷%s mm" % m.groups(),
                {"mat": "gomma", "comp": "tubo Ø%s÷%s mm" % m.group(2, 3),
                 "amb": ["«Ø%s» del morsetto senza unita' (il tubo e' scritto in mm): lasciato nel nome, nessun Ø" % m.group(1)]},
                None)
    m = re.match(r"(?i)curva di transizione (\d+°(?:30')?) pvc/polipropilene Ø(\d+x\d+)mm$", s)
    if m:
        return ("Curva di transizione %s PVC/polipropilene Ø%s mm" % m.groups(), {"mat": "PVC/polipropilene"}, None)
    m = re.match(r"(?i)raccordo transizione (corto |lungo )?pvc/polipropilene ht 100 Ø(\d+x\d+)mm$", s)
    if m:
        return ("Raccordo di transizione %sPVC/polipropilene HT 100 Ø%s mm" % ((m.group(1) or "").lower(), m.group(2)),
                {"mat": "PVC/polipropilene HT 100"}, None)
    m = re.match(r"(?i)htm tappo polipropilene ht 100 Ø(\d+)mm$", s)
    if m:
        return ("Tappo in polipropilene HT 100 Ø%s mm, HTM" % m.group(1), {"mat": "polipropilene HT 100", "tb": "HTM"}, None)
    m = re.match(r"(?i)sifone firenze polipropilene ht 100 Ø(\d+)mm con ispezione$", s)
    if m:
        return ("Sifone Firenze in polipropilene HT 100 Ø%s mm con ispezione" % m.group(1),
                {"mat": "polipropilene HT 100"}, None)
    m = re.match(r"(?i)sifone orizzontale (\d+° )?per turca polipropilene ht 100 Ø(\d+)mm$", s)
    if m:
        return ("Sifone orizzontale %sper turca in polipropilene HT 100 Ø%s mm" % (m.group(1) or "", m.group(2)),
                {"mat": "polipropilene HT 100"}, None)
    m = re.match(r"(?i)valvola antiriflusso dn(\d+) abs$", s)
    if m:
        return "Valvola antiriflusso in ABS DN%s" % m.group(1), {"mat": "ABS"}, "valvola_antiriflusso"
    m = re.match(r"(?i)manicotto spegnifiamma rei 180 Ø(\d+) h\.50$", s)
    if m:
        # Ø: i 14 diametri sono quelli che la pagina del sito elenca in mm; H.50 senza unita'
        return ("Manicotto spegnifiamma REI 180 Ø%s mm H.50" % m.group(1),
                {"amb": ["«REI 180» nel catalogo, «EI 180 (EN 1366-3)» sul sito: lasciato nel nome, la normativa e' quella "
                         "del sito",
                         "«H.50» senza unita' (altezza in mm?): lasciato nel nome"]}, "manicotto_tagliafuoco")
    m = re.match(r"(?i)sacchetto (km-fpb )?l\.(\d+)xlargh\.(\d+)xsp\.(\d+)mm$", s)
    if m:
        tb = {"tb": "KM-FPB"} if m.group(1) else {}
        return ("Sacchetto tagliafuoco %s x %s x %s mm" % m.group(2, 3, 4), dict(tb, dim=m.group(2, 3, 4)),
                "sacchetto_tagliafuoco")
    m = re.match(r"(?i)rosone dn(\d+)$", s)
    if m:
        return "Rosone DN%s" % m.group(1), {}, None
    m = re.match(r"(?i)tagliatubo per tubo plastica dn(\d+)$", s)
    if m:
        return "Tagliatubo per tubo in plastica DN%s" % m.group(1), {"comp": "tubo in plastica DN%s" % m.group(1)}, None
    m = re.match(r"(?i)guaina isolante 5mm per tubi dn ([\d/]+)( rotolo)?$", s)
    if m:
        x = {"comp": "tubi DN%s" % m.group(1), "sp": 5, "tb": "Fonodbam",
             "amb": ["«5mm» senza dire che misura e': preso come spessore, come il nastro della stessa Serie «Sp.5mm»"]}
        if m.group(2):
            x["conf"] = "in rotolo"
        return ("Guaina isolante spessore 5 mm per tubi DN%s%s, Fonodbam" % (m.group(1), ", in rotolo" if m.group(2) else ""),
                x, "fonodbam_guaina")
    return None


# ============================================================ tabella codice per codice (025 irregolari e 030)
# extra: tb = modello/gamma (tipo_base), mat = materiale, col = colore, fin = finitura, comp = compatibilita', conf = confezione,
#        att = attacco, mf = maschio/femmina, fam = famiglia di bampi_fonti, amb = frasi di ambiguita' dell'articolo
ANDRO = "Andromeda/Crux"
PNEO = "«Pneo» non spiegato (pneumatica? nome della serie?): lasciato nel nome"
NOMI = [
    # --- 025 Accessori scarico, articoli singoli ---------------------------------------------------------------------
    ("BCURV4012", 'Raccordo curvo in polietilene Ø40x1.1/2" con girello in ottone', {"mat": "polietilene", "att": '1.1/2"', "d40": 1}),
    ("BCURV4014", 'Raccordo curvo in polietilene Ø40x1.1/4" con girello in ottone', {"mat": "polietilene", "att": '1.1/4"', "d40": 1}),
    ("BRACC4012", 'Raccordo diritto in polietilene Ø40x1.1/2" con girello in ottone', {"mat": "polietilene", "att": '1.1/2"', "d40": 1}),
    ("BRACC4014", 'Raccordo diritto in polietilene Ø40x1.1/4" con girello in ottone', {"mat": "polietilene", "att": '1.1/4"', "d40": 1}),
    ("BCURWC11", "Curva WC a cigno in polipropilene HT 100 Ø110", {"mat": "polipropilene HT 100"}),
    ("BCURWC90", "Curva WC a cigno in polipropilene HT 100 Ø90", {"mat": "polipropilene HT 100"}),
    ("BCURRI11", "Curva WC a cigno filo parete DN90/100/110 con staffa di fissaggio", {}),
    ("SBPRGU11", "Guarnizione Ø125 mm per curva WC in polipropilene HT 100", {"comp": "curva WC in polipropilene HT 100"}),
    ("SBPRGU90", "Guarnizione Ø90 mm per curva WC in polipropilene HT 100", {"comp": "curva WC in polipropilene HT 100"}),
    ("BSEC0110", "Manicotto per WC orientabile in polipropilene Ø110, lunghezza 253 mm, HL204", {"mat": "polipropilene", "tb": "HL204"}),
    ("BSEC0090", "Manicotto per WC orientabile in polipropilene Ø90, lunghezza 255 mm, HL204", {"mat": "polipropilene", "tb": "HL204"}),
    ("BSK110235", "Manicotto per WC in polipropilene HT 100 Ø110, lunghezza 235 mm, HTSK", {"mat": "polipropilene HT 100", "tb": "HTSK"}),
    ("BSK110400", "Manicotto per WC in polipropilene HT 100 Ø110, lunghezza 400 mm, HTSK", {"mat": "polipropilene HT 100", "tb": "HTSK"}),
    ("BSK090090", "Manicotto per WC in polipropilene HT 100 Ø90, lunghezza 310 mm, HTSK", {"mat": "polipropilene HT 100", "tb": "HTSK"}),
    ("LUBRP250", "Lubrificante in tubetto di plastica per polipropilene HT 100, 250 g", {"comp": "polipropilene HT 100", "peso": 250}),
    ("SU030405", "Collare in plastica per tubi Ø32-40-50, Polo-clip 1830", {"mat": "plastica", "tb": "Polo-clip 1830", "comp": "tubi Ø32-40-50"}),
    ("SU075110", "Collare in plastica per tubi Ø75-110, Polo-clip 1835", {"mat": "plastica", "tb": "Polo-clip 1835", "comp": "tubi Ø75-110"}),
    ("SU135160", "Collare in plastica per tubi Ø125-160, Polo-clip 1839", {"mat": "plastica", "tb": "Polo-clip 1839", "comp": "tubi Ø125-160"}),
    ("SM030405", "Smussatore per tubi in polipropilene HT 100 Ø32/40/50 (tipo A)", {"comp": "tubi in polipropilene HT 100 Ø32/40/50"}),
    ("SM032160", "Smussatore per tubi in polipropilene HT 100 Ø32/160 (tipo B)", {"comp": "tubi in polipropilene HT 100 Ø32/160"}),
    ("BSW0TAPP0", "Tappo di protezione per HTS/HTSW/HTSWPR/HTDSW", {"comp": "HTS/HTSW/HTSWPR/HTDSW"}),
    ("NG0TAPPO", "Tappo riparafori", {}),
    ("BVAPI160", "Piattello in acciaio inox per valvola DN160", {"mat": "acciaio inox", "comp": "valvola DN160"}),
    ("FONONA70", "Nastro isolante spessore 5 mm, in rotolo, Fonodbam", {"sp": 5, "conf": "in rotolo", "tb": "Fonodbam"}),
    ("FOECLA10", "Lastra stratificata 1000 x 3000 mm, Fonoecodbam", {"tb": "Fonoecodbam", "fam": "fonecodbam_lastra",
     "amb": ["«Fedb» letto come Fonoecodbam (Serie «015 Fonoecodbam» del CSV)"]}),
    ("FOECNA30", "Nastro stratificato 50 x 3000 mm, Fonoecodbam", {"tb": "Fonoecodbam",
     "amb": ["«Fedb» letto come Fonoecodbam (Serie «015 Fonoecodbam» del CSV)"]}),
    ("UO0BANDA", "Banda termoespandente 3000 x 100 mm", {"fam": "banda_tagliafuoco",
     "amb": ["«L.3000xlargh.100mm» scritto come dimensioni «3000 x 100 mm» (lunghezza x larghezza)"]}),
    # --- 030 Cassette incasso ed esterne, telai, placche -------------------------------------------------------------
    ("CBLANKA0", "Cassetta WC esterna alta con catenella 7 l, Blanka", {"tb": "Blanka"}),
    ("CPLBLIND9", "Placca in acciaio spazzolato, Blind", {"tb": "Blind", "mat": "acciaio", "fin": "spazzolato", "fam": "placca_blind_acciaio"}),
    ("CPLBLIND1", "Placca di copertura in ABS bianca, Blind", {"tb": "Blind", "mat": "ABS", "col": "bianco", "fam": "placca_blind_abs"}),
    ("CBSILEN24", "Cassetta WC da incasso 4/2 l, Bsilent", {"tb": "Bsilent", "fam": "bsilent"}),
    ("CBSILENT2", "Cassetta WC da incasso 6/3 l, Bsilent", {"tb": "Bsilent", "fam": "bsilent"}),
    ("CTCOBIDE", "Telaio per bidet sospeso verniciato, Comby", {"tb": "Comby", "fin": "verniciato"}),
    ("CTCOBSIL2", "Cassetta WC da incasso e telaio, Comby Bsilent", {"tb": "Comby Bsilent", "fam": "telaio_comby_wc"}),
    ("CTCOBISNI", "Cassetta WC da incasso e telaio con tubo Snif 6/3 l, Comby Bsilent", {"tb": "Comby Bsilent", "fam": "telaio_comby_wc"}),
    ("CRIAND01+", "Controplacca con leve L.228 x H.125, per " + ANDRO, {"comp": ANDRO,
     "amb": ["«L.228 x H.125» senza unita': lasciato nel nome"]}),
    ("CRIAND01", "Controplacca con leve L.249 x H.125, per " + ANDRO, {"comp": ANDRO,
     "amb": ["«L.249 x H.125» senza unita': lasciato nel nome"]}),
    ("CPLAFLOW1", "Placca meccanica 2 tasti 245 x 165 mm in ABS bianca, Flow", {"tb": "Flow", "mat": "ABS", "col": "bianco", "fam": "placca_flow"}),
    ("CPLAFLOW2", "Placca meccanica 2 tasti 245 x 165 mm in ABS cromata, Flow", {"tb": "Flow", "mat": "ABS", "fin": "cromato", "fam": "placca_flow"}),
    ("CPLAFLOW3", "Placca meccanica 2 tasti 245 x 165 mm in ABS satinata, Flow", {"tb": "Flow", "mat": "ABS", "fin": "satinato", "fam": "placca_flow"}),
    ("CPLFLBIST", "Placca WC meccanica bianca soft touch, Flow", {"tb": "Flow", "col": "bianco", "fin": "soft touch"}),
    ("CPLFLNEST", "Placca WC meccanica nera soft touch, Flow", {"tb": "Flow", "col": "nero", "fin": "soft touch"}),
    ("CTHE24ANP", "Cassetta WC e telaio per WC sospeso 4/2 l, Heavy Andromeda Plus", {"tb": "Heavy Andromeda Plus", "fam": "telaio_heavy_wc"}),
    ("CTHEANPL", "Cassetta WC e telaio per WC sospeso 6/3 l, Heavy Andromeda Plus", {"tb": "Heavy Andromeda Plus", "fam": "telaio_heavy_wc"}),
    ("CTHE24BSI", "Cassetta WC e telaio per WC sospeso 2/4 l, Heavy Bsilent", {"tb": "Heavy Bsilent", "fam": "telaio_heavy_wc"}),
    ("CTPOHELA", "Telaio per lavabo sospeso verniciato, Heavy", {"tb": "Heavy", "fin": "verniciato"}),
    ("CPLACC1T", "Placca 1 tasto in ABS bianco, Iota", {"tb": "Iota", "mat": "ABS", "col": "bianco"}),
    ("CLUNA000", "Cassetta WC esterna meccanica 1 tasto 7 l bianca, Luna", {"tb": "Luna", "col": "bianco", "fam": "luna"}),
    ("CMULTYAL", "Cassetta WC esterna alta con catenella 7 l, Multy", {"tb": "Multy", "fam": "multy_alta"}),
    ("CMULTY02", "Cassetta WC esterna meccanica 2 tasti 7/3 l bianca, Multy", {"tb": "Multy", "col": "bianco", "fam": "multy"}),
    ("CMULTYIN", "Cassetta WC esterna meccanica 2 tasti bianca, laterale e inferiore, Multy", {"tb": "Multy", "col": "bianco", "fam": "multy", "lat": 1}),
    ("CMULTYMO", "Cassetta WC esterna monoblocco meccanica 2 tasti 7/3 l bianca, Multy", {"tb": "Multy", "col": "bianco", "fam": "multy_monoblocco"}),
    ("CMULTYMIN", "Cassetta WC esterna monoblocco meccanica 2 tasti, laterale e inferiore, bianca, Multy", {"tb": "Multy", "col": "bianco", "fam": "multy_monoblocco", "lat": 1}),
    ("CMULTYPN", "Cassetta WC esterna pneumatica 1 tasto 7 l bianca, Multy", {"tb": "Multy", "col": "bianco", "fam": "multy"}),
    ("CPLACCPN+", "Placca cieca WC in ABS bianca Pneo", {"mat": "ABS", "col": "bianco", "amb": [PNEO]}),
    ("CRISIL05", "Placca con leve WC, per Bsilent", {"comp": "Bsilent"}),
    ("CPLQUEEN6", "Placca meccanica 2 tasti in ABS oro, Queen", {"tb": "Queen", "mat": "ABS", "fin": "oro", "fam": "placca_queen"}),
    ("CPLQUEEN8", "Placca meccanica 2 tasti in ABS rame, Queen", {"tb": "Queen", "mat": "ABS", "fin": "rame", "fam": "placca_queen"}),
    ("CPLQUEEN3", "Placca meccanica 2 tasti in ABS satinata, Queen", {"tb": "Queen", "mat": "ABS", "fin": "satinato", "fam": "placca_queen"}),
    ("CSIRY001", "Cassetta WC esterna meccanica 1 tasto senza rubinetto 7 l bianca, Siry", {"tb": "Siry", "col": "bianco", "fam": "siry"}),
    ("CSIRY002", "Cassetta WC esterna meccanica 2 tasti senza rubinetto 7/3 l bianca, Siry", {"tb": "Siry", "col": "bianco", "fam": "siry"}),
    ("CPLATESS9", "Placca elettronica a infrarossi in acciaio spazzolato, Tess", {"tb": "Tess", "mat": "acciaio", "fin": "spazzolato", "fam": "placca_tess"}),
    ("CPLATIBIA", "Placca meccanica 2 tasti in ABS bianco lucido, TI", {"tb": "TI", "mat": "ABS", "col": "bianco", "fin": "lucido", "fam": "placca_ti"}),
    ("CPLATIC01", "Placca meccanica 2 tasti in ABS bianco lucido/cromato lucido, TI", {"tb": "TI", "mat": "ABS", "col": "bianco", "fin": "lucido/cromato lucido", "fam": "placca_ti"}),
    ("CPLATIS02", "Placca meccanica 2 tasti in ABS bianco lucido/cromato satinato, TI", {"tb": "TI", "mat": "ABS", "col": "bianco", "fin": "lucido/cromato satinato", "fam": "placca_ti"}),
    ("CPLATICRO", "Placca meccanica 2 tasti in ABS cromato lucido, TI", {"tb": "TI", "mat": "ABS", "fin": "cromato lucido", "fam": "placca_ti"}),
    ("CPLATISAT", "Placca meccanica 2 tasti in ABS cromato satinato, TI", {"tb": "TI", "mat": "ABS", "fin": "cromato satinato", "fam": "placca_ti"}),
    ("CPLATIC13", "Placca meccanica 2 tasti in ABS nero opaco/cromato lucido, TI", {"tb": "TI", "mat": "ABS", "col": "nero", "fin": "opaco/cromato lucido", "fam": "placca_ti"}),
    ("CPLATIC25", "Placca meccanica 2 tasti materico White Stripes/cromato lucido, TI", {"tb": "TI", "fin": "materico White Stripes/cromato lucido", "fam": "placca_ti"}),
    ("CPLTINEST", "Placca WC meccanica nera soft touch, TI", {"tb": "TI", "col": "nero", "fin": "soft touch"}),
    ("CPLATRIX1", "Placca pneumatica 2 tasti in vetro bianco, Trix", {"tb": "Trix", "mat": "vetro", "col": "bianco", "fam": "placca_trix"}),
    ("CPLAC2TN", "Placca meccanica 2 tasti in ABS bianca, Vega", {"tb": "Vega", "mat": "ABS", "col": "bianco"}),
    ("CPLAC2TNC", "Placca meccanica 2 tasti in ABS cromo lucido, Vega", {"tb": "Vega", "mat": "ABS", "fin": "cromo lucido"}),
    ("CPLAC2TNS", "Placca meccanica 2 tasti in ABS satinata, Vega", {"tb": "Vega", "mat": "ABS", "fin": "satinato"}),
    ("CVELAPUL", "Cassetta WC esterna meccanica/pneumatica 2 tasti, Vela", {"tb": "Vela", "fam": "vela"}),
    ("CPLAWAVE1", "Placca elettronica no touch in vetro bianco, Wave", {"tb": "Wave", "mat": "vetro", "col": "bianco", "fam": "placca_wave"}),
    ("CPLAWAVE5", "Placca elettronica no touch in vetro nero, Wave", {"tb": "Wave", "mat": "vetro", "col": "nero", "fam": "placca_wave"}),
    ("CUNIQUA", "Cassetta WC da incasso 6/3 l, Uniqua", {"tb": "Uniqua", "fam": "uniqua"}),
    ("CMOHEBIDE", "Modulo bidet, Heavy", {"tb": "Heavy"}),
    ("CTBSILW24", "Cassetta WC da incasso con telaio 4/2 l, WFM Bsilent", {"tb": "WFM Bsilent", "fam": "telaio_wfm"}),
    ("CTBSILWFM", "Cassetta WC da incasso con telaio 6/3 l, WFM Bsilent", {"tb": "WFM Bsilent", "fam": "telaio_wfm"}),
    ("CPLACC2T", "Placca 2 tasti in ABS bianca, Zeta", {"tb": "Zeta", "mat": "ABS", "col": "bianco"}),
    # --- 030 Bampimec: galleggianti, valvole, pulsanti -----------------------------------------------------------------
    ("CMAGIK00", 'Galleggiante magnetico universale con codolo Ø3/8" in plastica/ottone, Magik', {"tb": "Magik", "mat": "plastica/ottone", "att": '3/8"'}),
    ("CMAGNCER", 'Galleggiante magnetico universale con codolo Ø3/8" in plastica/ottone, Magnetic', {"tb": "Magnetic", "mat": "plastica/ottone", "att": '3/8"'}),
    ("CBIBOX00", "Galleggiante a pistone per cassette esterne in plastica, Bibox", {"tb": "Bibox",
     "amb": ["«in plastica»: materiale del galleggiante o delle cassette a cui va (come «per cassette esterne in "
             "plastica/ceramica» del Dualfill)? Nessun materiale"]}),
    ("CDUALFILL", "Galleggiante a contropressione 2 in 1 per cassette esterne in plastica/ceramica, Dualfill", {"tb": "Dualfill",
     "amb": ["«in plastica/ceramica»: materiale delle cassette a cui va, non del galleggiante: nessun materiale"]}),
    ("CDUALVALV", "Valvola pneumatica 2 tasti, Dualvalv", {"tb": "Dualvalv"}),
    ("CDUALVAFI", "Batteria pneumatica con galleggiante 2 tasti, Dualvalv-All", {"tb": "Dualvalv-All"}),
    ("CPUADATTA", "Kit adattatore pulsante", {}),
    ("CPULSAR2", "Valvola e pulsante Push Dual cromato, Pulsar Dual", {"tb": "Pulsar Dual", "fin": "cromato"}),
    ("CPULSAR1", "Valvola WC pneumatica in ABS cromato, Pulsar One", {"tb": "Pulsar One", "mat": "ABS", "fin": "cromato"}),
    ("CPUDUALBI", "Pulsante pneumatico in ABS bianco, Push Dual", {"tb": "Push Dual", "mat": "ABS", "col": "bianco"}),
    ("CPUDUALCR", "Pulsante pneumatico in ABS cromo, Push Dual", {"tb": "Push Dual", "mat": "ABS", "fin": "cromo"}),
    # --- 030 Accessori e ricambi -------------------------------------------------------------------------------------
    ("CRIAND14", 'Curva in rame Ø3/8"x3/8", per ' + ANDRO, {"comp": ANDRO, "mat": "rame", "att": '3/8" x 3/8"'}),
    ("CGEBEFLEX", 'Flessibile Ø3/8"Fx3/8"F, lunghezza 300 mm', {"att": '3/8" F x 3/8" F', "mf": "femmina/femmina"}),
    ("CRIAND20", 'Rubinetto di arresto Ø1/2"Mx3/8", per ' + ANDRO, {"comp": ANDRO, "att": '1/2" M x 3/8"'}),
    ("CRUBVELA", 'Rubinetto di arresto Ø3/8"x1/2", per Vela', {"comp": "Vela", "att": '3/8" x 1/2"'}),
    ("CALIMEN6", "Alimentatore di rete per placche Wave/Tess", {"comp": "placche Wave/Tess"}),
    ("CVALVPNAN", "Valvola Pneo, per Andromeda", {"comp": "Andromeda", "amb": [PNEO]}),
    ("CPACCBAT", "Batteria per placca Wave", {"comp": "placca Wave"}),
    ("CBINSCLIN", "Kit predisposizione a scomparsa, Bclean Inside", {"tb": "Bclean Inside"}),
    ("CBCLINSID", "Kit predisposizione a vista, Bclean Side", {"tb": "Bclean Side"}),
    ("CRISIL04", "Blocco centrale WC, per Bsilent", {"comp": "Bsilent"}),
    ("CSNIFUMID", "Modulo umidità estate/inverno per Snif, C-FR2", {"tb": "C-FR2", "comp": "Snif"}),
    ("CRIAND15", "Canotto DN45, lunghezza 240 mm, bianco", {"col": "bianco"}),
    ("CRICRAPRO", "Canotto prolungato", {}),
    ("CRICANOB", "Canotto telescopico DN40, lunghezza 240 mm, bianco", {"col": "bianco"}),
    ("CRICRUX2+", "Canotto telescopico eccentrico DN45, lunghezza 200 mm, bianco", {"col": "bianco"}),
    ("CCARBATT", "Carica batteria per placca Wave", {"comp": "placca Wave"}),
    ("CRIMUL03", "Castello completo di leve, per Multy", {"comp": "Multy"}),
    ("CRISIR03", "Castello completo di leve, per Siry", {"comp": "Siry"}),
    ("CRIVEL08", "Castello completo di leve, per Vela", {"comp": "Vela"}),
    ("CRIAND25", "Cestello valvola, per Andromeda Plus", {"comp": "Andromeda Plus"}),
    ("CRICESTEL", "Cestello valvola per cassette esterne", {}),
    ("CRIMUL01", "Coperchio completo, per Multy", {"comp": "Multy"}),
    ("CRISIR01", "Coperchio completo, per Siry", {"comp": "Siry"}),
    ("CRIVEL01", "Coperchio completo, per Vela", {"comp": "Vela"}),
    ("CRIBLAN1", "Coperchio WC, per Blanka", {"comp": "Blanka"}),
    ("CTCURV90", "Curva tecnica WC in PE-HD Ø90 H.230", {"mat": "PE-HD", "amb": ["«Ø90 H.230» senza unita': lasciato nel nome"]}),
    ("CRIAND18+", "Distanziali con dado, per " + ANDRO, {"comp": ANDRO}),
    ("CRISIL02", "Flessibile WC, per Bsilent", {"comp": "Bsilent"}),
    ("CKITPNPE", "Pulsante a pedale pneumatico esterno in acciaio cromato, Foot Ext", {"tb": "Foot Ext", "mat": "acciaio", "fin": "cromato"}),
    ("CKITPNPI", "Pulsante a pedale pneumatico da incasso in acciaio cromato, Foot Inc", {"tb": "Foot Inc", "mat": "acciaio", "fin": "cromato"}),
    ("CRIKGUVM", "Guarnizione cassetta/WC", {}),
    ("CRILUNA5", "Guarnizione conica Ø50, per Multy", {"comp": "Multy"}),
    ("CRILUNA3", "Guarnizione in EPDM 63x30x3, per Multy", {"comp": "Multy", "mat": "EPDM"}),
    ("CRIPULGUA", "Guarnizione 52x28x3, per Pulsar", {"comp": "Pulsar"}),
    ("CRIAND22", "Guarnizione tubo di cacciata Ø45, per " + ANDRO, {"comp": ANDRO}),
    ("CRISIL13", "Guarnizione tubo WC, per Bsilent", {"comp": "Bsilent"}),
    ("CRIGUDUVA", "Guarnizione valvola, per Dual Valve", {"comp": "Dual Valve"}),
    ("CRISIL12", "Guarnizione valvola WC, per Bsilent", {"comp": "Bsilent"}),
    ("CRIPULKBO", "Kit di bloccaggio in ottone, per Pulsar", {"comp": "Pulsar", "mat": "ottone"}),
    ("CRIPULKBP", "Kit di bloccaggio in plastica, per Pulsar", {"comp": "Pulsar", "mat": "plastica"}),
    ("CRIKFIVM", "Kit fissaggio valvola Monobloc", {"amb": ["«Monobloc»: nome della valvola o valvola per monoblocco? Lasciato nel nome"]}),
    ("CPLAPROL", "Kit prolunga lunghezza 17 cm, per Andromeda", {"comp": "Andromeda"}),
    ("CSETMUAP", "Kit trasformazione alta posizione, per Multy", {"comp": "Multy"}),
    ("CSETINPN+", "Kit trasformazione pneumatica, per Bsilent", {"comp": "Bsilent"}),
    ("CTUBMA32", "Kit tubi di cacciata scomponibile Ø50/32 H.100 x L.255", {"amb": [
        "«Ø50/32 H.100 x L.255» senza unita': lasciato nel nome",
        "«H.100» mentre il kit Ø50/40 (CTUBMA40) scrive «H.1000»: non si sa quale e' giusto"]}),
    ("CTUBMA40", "Kit tubi di cacciata scomponibile Ø50/40 H.1000 x L.255", {"amb": ["«Ø50/40 H.1000 x L.255» senza unita': lasciato nel nome"]}),
    ("CSETMUPN", "Kit valvola pneumatica, per Multy", {"comp": "Multy"}),
    ("CSETSIPN", "Kit valvola pneumatica, per Siry", {"comp": "Siry"}),
    ("CRIAND10+", "Kit valvola pneumatica, per Vela", {"comp": "Vela"}),
    ("CRIVEL02", "Leva, per Vela", {"comp": "Vela"}),
    ("CRIBLAN2", "Leva WC, per Blanka", {"comp": "Blanka"}),
    ("CTMANI90", "Manicotto WC in PE-HD Ø90 L.180", {"mat": "PE-HD", "amb": ["«Ø90 L.180» senza unita': lasciato nel nome"]}),
    ("CMATERWC", "Materassino disaccoppiante WC", {}),
    ("CRIMEDUFI", "Membrana, per Dualfill", {"comp": "Dualfill"}),
    ("CMAGNMEM", "Membrana, per Magnetic", {"comp": "Magnetic"}),
    ("CRIMO5032", "Morsetto di riduzione WC Ø50/32", {}),
    ("CRIGIO05", "Morsetto WC Ø60x40", {}),
    ("CRISIL14", "O-ring bocchettone WC, per Bsilent", {"comp": "Bsilent"}),
    ("CRIAND21", "Piletta per valvola meccanica, per " + ANDRO, {"comp": ANDRO}),
    ("CRIAND17", "Piletta per valvola Pneo, per " + ANDRO, {"comp": ANDRO, "amb": [PNEO]}),
    ("CRISIL09", "Piletta valvola WC, per Bsilent", {"comp": "Bsilent"}),
    ("CMAGNPRO", "Prolunga, per Magnetic", {"comp": "Magnetic"}),
    ("CRIPUDUVA", "Pulsante cromato, per Dual Valve", {"comp": "Dual Valve", "fin": "cromato"}),
    ("CKITPNCR", "Pulsante pneumatico da incasso/esterno in ABS cromato", {"mat": "ABS", "fin": "cromato"}),
    ("CPUONINBI", "Pulsante da incasso bianco, Push Inc", {"tb": "Push Inc", "col": "bianco"}),
    ("CPUONINME", "Pulsante da incasso in acciaio spazzolato, Push Metal", {"tb": "Push Metal", "mat": "acciaio", "fin": "spazzolato"}),
    ("CPUONTOBI", "Pulsante pneumatico in ABS bianco, Push Total One", {"tb": "Push Total One", "mat": "ABS", "col": "bianco"}),
    ("CPUONTOCR", "Pulsante pneumatico in ABS cromato, Push Total One", {"tb": "Push Total One", "mat": "ABS", "fin": "cromato"}),
    ("CPUDUTOBI", "Pulsante pneumatico bianco, Push Total", {"tb": "Push Total", "col": "bianco",
     "amb": ["Nome diverso: «Push Total» nel catalogo, «PUSH TOTAL DUAL» sulla pagina Vela di bampi.it (stesso codice "
             "CPUDUTOBI): lasciato il nome del catalogo"]}),
    ("CRIAND23", "Riduttore di flusso, per Andromeda", {"comp": "Andromeda"}),
    ("CBSILRID", "Riduttore di flusso, per Bsilent", {"comp": "Bsilent"}),
    ("CPULSARID", "Riduttore di flusso WC, per Pulsar", {"comp": "Pulsar"}),
    ("CSERVOMOT", "Servomotore WC per placche Wave/Tess", {"comp": "placche Wave/Tess"}),
    ("SICACCUNI", "Tubo di cacciata alto Ø26/32 H.1700", {"amb": ["«Ø26/32 H.1700» senza unita': lasciato nel nome"]}),
    ("CTUBAL15", "Tubo di cacciata alto Ø32 H.1860, 15 pz", {"conf": "15 pz", "amb": ["«Ø32 H.1860» senza unita': lasciato nel nome"]}),
    ("CRIPNEO1", "Tubo di cacciata WC Ø50/44 H.620 x L.335", {"amb": ["«Ø50/44 H.620 x L.335» senza unita': lasciato nel nome"]}),
    ("CRIVEL06", "Tubo di cacciata WC Ø50x32 H.1000 x L.200", {"amb": ["«Ø50x32 H.1000 x L.200» senza unita': lasciato nel nome"]}),
    ("CRIGIO09", "Tubo di cacciata WC Ø50x32 H.310 x L.200", {"amb": ["«Ø50x32 H.310 x L.200» senza unita': lasciato nel nome"]}),
    ("CRIGIO08", "Tubo di cacciata WC Ø50x40 H.310 x L.200", {"amb": ["«Ø50x40 H.310 x L.200» senza unita': lasciato nel nome"]}),
    ("CSNIFKIT", "Tubo di collegamento per aspiratore Snif", {"comp": "aspiratore Snif"}),
    ("CRITVPNE", "Tubo pneumatico lunghezza 210 cm", {}),
    ("CTBIVAPL", "Telaio con dima per bidet/WC sospeso, Unico Plus", {"tb": "Unico Plus"}),
    ("CTBIVAEC", "Telaio per WC sospeso, Unico", {"tb": "Unico"}),
    ("CRIAND02", "Valvola doppio scarico meccanica, per " + ANDRO, {"comp": ANDRO}),
    ("CRIMUL02", "Valvola doppio scarico meccanica, per Multy", {"comp": "Multy"}),
    ("CRISIR02", "Valvola doppio scarico meccanica, per Siry", {"comp": "Siry"}),
    ("CRIVEL04", "Valvola doppio scarico meccanica, per Vela", {"comp": "Vela"}),
    ("CRIBLAN5", "Valvola singolo scarico meccanica, per Blanka", {"comp": "Blanka"}),
    ("CRISIL08", "Valvola WC, per Bsilent", {"comp": "Bsilent"}),
    ("CPULSAVEL", "Valvola WC, per Vela, Pulsar", {"tb": "Pulsar", "comp": "Vela",
     "amb": ["«Valvola Wc Vela Pulsar»: letto come valvola Pulsar per la cassetta Vela"]}),
    ("CRISIL10", "Viti di comando WC, per Bsilent", {"comp": "Bsilent"}),
    ("CRIAND12", "Viti L.72, per " + ANDRO, {"comp": ANDRO, "amb": ["«L.72» senza unita': lasciato nel nome"]}),
    ("CRIAND19", "Viti L.96, per " + ANDRO, {"comp": ANDRO, "amb": ["«L.96» senza unita': lasciato nel nome"]}),
    ("CSNIFUMTI", "Aspiratore WC con umidostato, Snif", {"tb": "Snif",
     "amb": ["«Wc Aspiratore Snif Umidostato»: letto come aspiratore Snif con umidostato"]}),
    ("CSKATCAMP", "Campana WC, Skat", {"tb": "Skat"}),
    ("CRISIR101", "Coperchio WC, per Siry1", {"comp": "Siry1"}),
    ("CRIMULMON", "Kit fissaggio monoblocco WC, per Multy", {"comp": "Multy"}),
    ("CRIVELEBO", "Leva WC montaggio su bordo, Riviera", {"tb": "Riviera"}),
    ("CRIVELEFO", "Leva WC montaggio su foro, Riviera", {"tb": "Riviera"}),
    ("CRIPUPRDV", "Pulsante WC prolungato, per Dualvalv", {"comp": "Dualvalv"}),
    ("CPUONESBI", "Pulsante WC esterno bianco, Push One", {"tb": "Push One", "col": "bianco"}),
    ("CPUONECR", "Pulsante WC cromato, Push One", {"tb": "Push One", "fin": "cromato"}),
    ("CPUONEGR", "Pulsante WC giallo e rosso, Push One", {"tb": "Push One", "col": "giallo e rosso"}),
    ("CRISIL01", "Rubinetto di arresto WC, per Bsilent", {"comp": "Bsilent"}),
    ("CSNIFSTD", "Scatola e aspiratore WC, Snif Standard", {"tb": "Snif Standard"}),
    ("CSNIFTIME", "Scatola e aspiratore WC, Snif Timer", {"tb": "Snif Timer"}),
    ("CRIVIERA", "Valvola WC, Riviera", {"tb": "Riviera"}),
]
_NOMI = {c: (n, x) for c, n, x in NOMI}
assert len(_NOMI) == len(NOMI), "codici ripetuti in NOMI"

POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'


def _da_extra(nome, x, at):
    """Attributi letti dal nome (solo misure con l'unita' scritta) + quelli dichiarati negli extra."""
    m = re.search(r"Ø(\d+(?:x\d+)*) mm", nome)
    if m:
        at["diametro"] = _diam(m.group(1))
    if x.get("d40"):
        at["diametro"] = F("40 mm", "descrizione", 40.0, "mm")
        x.setdefault("amb", []).append("«Ø40» senza unita' (tubo di scarico): preso in mm come i Ø dei tubi Bamplast")
    m = re.search(r"\bDN(\d+)\b(?![/\d])", nome)
    if m and m.group(0) not in x.get("comp", ""):     # «per tubi DN50», «per valvola DN160»: DN dell'altro pezzo
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
    m = re.search(r"\blunghezza (\d+) (mm|cm)\b", nome)
    if m:
        v = float(m.group(1)) * (10 if m.group(2) == "cm" else 1)
        at["lunghezza"] = F("%s %s" % (m.group(1), m.group(2)), "descrizione", v, "mm")
    m = re.search(r"\b(\d+) x (\d+)(?: x (\d+))? mm\b", nome)
    if m and "dim" not in x:
        at["dimensioni"] = F(" x ".join(g for g in m.groups() if g) + " mm", "descrizione", float(m.group(1)), "mm")
    if "dim" in x:
        at["dimensioni"] = F(" x ".join(x["dim"]) + " mm", "descrizione", float(x["dim"][0]), "mm")
    m = re.search(r"\b(\d+)(?:/(\d+))? l\b", nome)
    if m:
        # «6/3 l» = scarico totale/parziale: num = il maggiore («2/4 l» di CTHE24BSI e' scritto al contrario)
        at["volume_acqua"] = F(m.group(0), "descrizione", max(float(g) for g in m.groups() if g), "l")
    if "sp" in x:
        at["spessore"] = F("%s mm" % x["sp"], "descrizione", float(x["sp"]), "mm")
    if "peso" in x:
        at["peso"] = F("%d g" % x["peso"], "descrizione", x["peso"] / 1000.0, "kg")
    if "att" in x:
        at["attacco"] = F(x["att"], "descrizione", None, '"')
    if "mf" in x:
        at["maschio_femmina"] = F(x["mf"], "descrizione")
    for k, chiave in (("mat", "materiale"), ("col", "colore"), ("fin", "finitura"), ("comp", "compatibilita"),
                      ("tb", "tipo_base"), ("conf", "confezione")):
        if k in x:
            at[chiave] = F(x[k], "descrizione")
    if x.get("lat"):
        _amb_x = "«laterale e inferiore»: non si sa se e' l'alimentazione o lo scarico: lasciato nel nome"
        x.setdefault("amb", [])
        if _amb_x not in x["amb"]:
            x["amb"].append(_amb_x)
    return at


def analizza(cod, descr, riga=None):
    AMBIGUE.pop(cod, None)
    d = " ".join(descr.split())
    if re.match(r"(?i)ht\w*\s.*bamplast", d):
        return _bamplast(cod, d)
    if cod in _NOMI:
        nome, x = _NOMI[cod]
        x = dict(x, amb=list(x.get("amb", [])))
        at = _da_extra(nome, x, {})
        if x.get("fam"):
            fonti.integra(x["fam"], at)
        for f in x["amb"]:
            _amb(cod, f)
        return nome, at
    r = _accessori(cod, d, riga)
    if r:
        nome, x, fam = r
        x = dict(x, amb=list(x.get("amb", [])))
        at = _da_extra(nome, x, {})
        if fam:
            fonti.integra(fam, at)
        for f in x["amb"]:
            _amb(cod, f)
        return nome, at
    _amb(cod, "Descrizione non riconosciuta dalle regole del modulo: nome lasciato com'e', nessun attributo")
    return d[:1].upper() + d[1:].lower(), {}


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _ambg  # noqa: E402

_analizza_base = analizza


def analizza(cod, descr, riga=None):  # noqa: F811
    nome, at = _analizza_base(cod, descr, riga)
    proprie = list(AMBIGUE.get(cod, []))
    regole = [(lambda c, n, a, f=f: True, f) for f in proprie]
    _ambg.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
