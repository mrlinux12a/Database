# -*- coding: utf-8 -*-
"""Catalogo "Ercos - Ponsi" (Ercos S.p.a., Rodengo Saiano BS; Ponsi = marchio dei sedili WC). 1.017 articoli di arredo bagno:
sedili WC (universali, compatibili con le serie ceramiche di Ideal Standard, Pozzi Ginori, Dolomite, Cesame..., comunita' e
rialzati) e loro ricambi (cerniere, gommini, viti); piatti doccia (Stone, RocQ, Runa, Solilux) e griglie; box doccia (Gold,
Gold Plus, Rex); miscelatori (Stilox, Viktor, Versilia, Italia R, Ecostyle, Convivio, Cucina), corpi incasso, colonne, aste,
soffioni, bracci, doccette, prese acqua, kit doccia; lavabi (Musa, Olimpia, Cuba, Malibu, Moon, Planet), sanitari (Kite,
Sail, Surf, Wave), mobili (Vito, Teo, Smile), specchi, vasche, accessori bagno, pilette e sifoni, ricambi.

Come si legge la descrizione (regole su testo minuscolo):
  * La descrizione comincia quasi sempre con la LINEA (Platinum, Gold Plus, Silver, Smart, Top per i sedili; Stilox, Viktor,
    Versilia, Italia R...; Stone, Rocq, Runa per i piatti; Kite, Surf, Wave per i sanitari; Vito, Teo, Smile per i mobili)
    -> `tipo_base`, messa in fondo al nomeV1 (come la serie di Caleffi). «Round»/«Square»/«Round T» sono le linee di
    colonne, aste, bracci e kit doccia (sito: «Colonna doccia Round T»). Due linee insieme («Square Stilox») restano insieme.
  * La FINITURA e' in fondo («Bianco Europa», «Champagne», «Visone», «Nero Opaco», «Grafite Opaco», «Cromato», «Inox
    Spazzolato», «Rovere Chiaro», «Gold», «Bronze», «Gun Metal») -> `finitura` cosi' com'e' scritta (il sito la chiama
    Finitura). «Inox Spazzolato» -> materiale acciaio inox + finitura spazzolato; prima della finitura il MATERIALE quando e'
    scritto (Ceramica, Marmoresina, Acrilico, Ottone, Abs, Acciaio Inox, Polipropilene, «composito di marmo»).
  * Sedili: «Sedile <Marca> <Modello>» = sedile per quel vaso -> `compatibilita` «Ideal Standard Tesi» (nome «Sedile per
    Ideal Standard Tesi»). «Sedile Tipo Odeon» (forma simile) resta nel nome. Le sigle «Is01», «Pg41», «Ce09», «Do14»...
    dei sedili Gold non sono spiegate: restano nel nome in maiuscolo (AMBIGUE).
  * Misure: «70x160» dei piatti doccia e «L.600» dei mobili non hanno unita' -> l'unita' si prende SOLO se la pagina del
    sito per quel codice da' la stessa misura (piatti «PxL: 700x1600mm» = 70x160 cm; vedi ercos_ponsi_fonti.py); se no
    restano nel nome (AMBIGUE, regole comuni). «Ø250» dei soffioni = mm come le sorelle «Ø250mm». «1500mm» del flessibile,
    «L.335mm» dei bracci -> lunghezza; «Sp.2mm» -> spessore; «250ml» -> volume_acqua (come Sentinel).
  * Miscelatori: «1 Via», «2 Vie», «2/3 Vie» -> vie; «Con/Senza Scarico» -> scarico; «Incasso», «Esterno», «A Parete», «Da
    Terra» -> installazione; «Ø1/2"», «Ø1.1/4"» -> attacco.
  * Abbreviazioni e refusi sciolti: Mix = miscelatore, Lav. = lavabo, S/ = senza, C/ = con, Inc. = incasso, Doc. =
    doccia, Uni./Univ. = universale, Term./Termost. = termostatico, Set est. = parte esterna (come le sorelle scritte per
    intero), Col.tel.trm. = colonna doccia telescopica con miscelatore termostatico, Sof.d.225 = soffione Ø225, Soff. Inc.soff.
    = soffione incasso a soffitto, Pia Doc = piatto doccia, Ret/Quad = rettangolare/quadrato, B.co = bianco, Gra. = grafite
    (codice BPMARF... come le Stone grafite), Monocmando/Monocoando, Miscelaore/Miscaelatore, Incaso, Troppio, Inos, Univesale,
    Gerevole, Cappucino, Soffetto, Broze. «Trmf» dei sedili Surf/Wave = termoindurente (sito: «Sedile Slim termoindurente»).
    Descrizioni troncate o in maiuscolo: `FIX` (solo testo della descrizione).

Dati dal sito (origine `sito`, fonte = pagina): ercos_ponsi_fonti.py, codice per codice (ogni pagina prodotto di
www.ercos.it ha le varianti con il loro codice = codice fornitore).
"""
import re

from ..comuni import F, it, numero
from . import ercos_ponsi_fonti as fonti

# descrizioni abbreviate / troncate / in maiuscolo, riscritte con il solo testo del catalogo (chiave = descrizione)
FIX = {
    "Mix Bidet Stilox Bronze S/scarico": "Stilox Miscelatore Bidet Senza Scarico Bronze",
    "Set Est.inc.doc.2 Vie Stilox Bronze": "Stilox Parte Esterna Incasso Doccia 2 Vie Bronze",
    "Mix Lav. Stilox Bronze S/scarico": "Stilox Miscelatore Lavabo Senza Scarico Bronze",
    "Mix Lav. Alto Stilox Bronze S/scarico": "Stilox Miscelatore Lavabo Alto Senza Scarico Bronze",
    "Mix Lav. Alto Stilox Gun Metal S/scarico": "Stilox Miscelatore Lavabo Alto Senza Scarico Gun Metal",
    "Mix Lav. Stilox Bocca Girevole Gun Metal": "Stilox Miscelatore Lavabo Bocca Girevole Gun Metal",
    "Mix Bidet Stilox Gold S/scarico": "Stilox Miscelatore Bidet Senza Scarico Gold",
    "Set Est.inc.doc.2 Vie Stilox Gold": "Stilox Parte Esterna Incasso Doccia 2 Vie Gold",
    "Set.est.lav.par. 225mm 2pia R.+lev Gold": "Parte Esterna Lavabo A Parete Bocca 225mm 2 Piastre R. E Leva Gold",
    "Set.est.lav.par. 180mm 2pia R.+lev Inox": "Parte Esterna Lavabo A Parete Bocca 180mm 2 Piastre R. E Leva Inox",
    "Mix Term.inc.doc.2/3vie Stilox Inox": "Stilox Miscelatore Termostatico Incasso Doccia 2/3 Vie Inox",
    "Corpo Inc.doc. Uni. 2vie S/box Bronze": "Corpo Incasso Doccia Universale 2 Vie Senza Box Bronze",
    "Corpo Inc.doc. Uni. 2vie C/box Gold": "Corpo Incasso Doccia Universale 2 Vie Con Box Gold",
    "Corpo Inc. Lavabo Univ. S/box Gold": "Corpo Incasso Lavabo Universale Senza Box Gold",
    "Incasso Termost. C/box Inox": "Incasso Termostatico Con Box Inox",
    "Col.tel.trm.roundt Sof.d.225 Gold": "Round T Colonna Doccia Telescopica Con Miscelatore Termostatico Soffione Ø225 Gold",
    "Col.tel.trm.roundt Sof.d.225 Inox": "Round T Colonna Doccia Telescopica Con Miscelatore Termostatico Soffione Ø225 Inox",
    "Soff. Inc.soff. 340x340 Stilox Inox": "Stilox Soffione Incasso A Soffitto 340x340 Inox",
    "Stilox/sbalzo Soffione Ultrapiatto 2mm Pioggia/cascata Inox Spazzolato":
        "Stilox Soffione A Sbalzo Ultrapiatto Sp.2mm Effetto Pioggia/cascata Inox Spazzolato",
    "Kit Doccia Stilox Broze": "Stilox Kit Doccia Bronze",
    "Kit Doccia Stilox Gold": "Stilox Kit Doccia Gold",
    "LATO SCORR. X ANGOLO 680 GOLD PLUS": "Gold Plus Lato Scorrevole Per Angolo L.680",
    "Pia Doc Rocq Tagl. Ret 80x180 Cemento": "Rocq Piatto Doccia Rettangolare 80x180 Tagliato Cemento",
    "Pia Doc Stone Ret 90x110  Gra. Tagliato": "Stone Piatto Doccia Rettangolare 90x110 Tagliato Grafite",
    # le altre «Pia Doc Stone Ret 100x120 B.co Tagliato» con le regole di ABBREV
    "PIATTO DOCCIA RUNA V 700X1600 B.CO": "Runa Piatto Doccia Verticale 700x1600 Bianco",
    "GRIGLIA COPRIPIL AVORIO PIAT DOCC STONE": "Griglia Copripiletta Per Piatto Doccia Stone Avorio",
    "Griglia Pia. Doccia Stone Inox Bronze": "Griglia Per Piatto Doccia Stone Inox Bronze",
    "Griglia Pia. Doccia Stone Inox Gold": "Griglia Per Piatto Doccia Stone Inox Gold",
    "Griglia Copripiletta Piatto Doccia Stone": "Griglia Copripiletta Per Piatto Doccia Stone",
    "Portarotolo S/coperchio Gold": "Porta Rotolo Senza Coperchio Gold",
    "Btscakvr02 Piletta Tonda Nera Opaca": "Piletta Tonda Nero Opaco",
    "Sed Slim Surf Terra E Sospeso Trmf Bianco": "Surf Sedile Slim Per Vaso A Terra E Sospeso Termoindurente Bianco",
    "Sedile Slim Wave Terra E Sospeso Trmf Bianco": "Wave Sedile Slim Per Vaso A Terra E Sospeso Termoindurente Bianco",
    "Sedile Kite Slim Soft Close Nero Opaco": "Kite Sedile Slim Soft Close Nero Opaco",
    "Sedile Kite Slim Soft Close Bn Lucido": "Kite Sedile Slim Soft Close Bianco Lucido",
    "Sedile Kite Slim Soft Close Bianco Opaco": "Kite Sedile Slim Soft Close Bianco Opaco",
    "Sedile Sail Soft Close Bianco Lucido": "Sail Sedile Soft Close Bianco Lucido",
    "Sedile Termop. Gold Universale Cerniere Espansione": "Gold Sedile Universale Termop. Cerniere Espansione",
    "Platinum Dolomite Sedile Mia Bianco Europa": "Platinum Sedile Dolomite Mia Bianco Europa",
    "Platinum Dolomite Sedile Sweet Life Bianco Europa": "Platinum Sedile Dolomite Sweet Life Bianco Europa",
    "Platinum Dolomite Sedile Gemma Bianco Europa": "Platinum Sedile Dolomite Gemma Bianco Europa",
    "Platinum Dolomite Sedile Gemma 2 Bianco Europa": "Platinum Sedile Dolomite Gemma 2 Bianco Europa",
    "Elemento Termostatica Per Tutti Miscelatori Nn Quadrato": "Elemento Termostatico Per Tutti I Miscelatori Non Quadrati",
    "Cartuccia Per Incasso Esternodoccia/lavabo/vasca": "Cartuccia Per Incasso Esterno Doccia/lavabo/vasca",
    "Gold Gommini Con Perno Doppio H.6": "Gold Gommini Con Perno Doppio H.6",
    "Cucina Miscelatore Monocomando Lavello Con Doccetta Abs 2 Getti Cromato":
        "Cucina Miscelatore Monocomando Lavello Con Doccetta In Abs 2 Getti Cromato",
    "Presa D'acqua Round Cromato 2vie Con Deviatore Esterno L108": "Round Presa D'acqua 2 Vie Con Deviatore Esterno L108 Cromato",
    "Saliscendi Per Colonne Bncolcr Cromato": "Saliscendi Per Colonne BNCOLCR Cromato",
    "Kit Anticalcare 250ml Per Box Doccia": "Kit Anticalcare Per Box Doccia 250ml",
}

# linee all'inizio della descrizione (la piu' lunga per prima)
LINEE = ["Gold Plus", "Silver Plus", "Round T", "Italia R", "Square Stilox", "Platinum", "Gold", "Silver", "Smart", "Top",
         "Round", "Square", "Stilox", "Versilia", "Viktor", "Ecostyle", "Convivio", "Cucina", "Kite", "Sail", "Surf", "Wave",
         "Musa", "Cuba", "Malibu", "Moon", "Olimpia", "Planet", "Smile", "Vito", "Teo", "Rocq", "Runa", "Stone", "Solilux",
         "Rex", "Ibiza", "Rodi", "Lumina", "Beta"]
_LINEA = re.compile(r"^(%s)\b\s*" % "|".join(re.escape(x.lower()) for x in LINEE))
NOME_LINEA = {x.lower(): x for x in LINEE}
NOME_LINEA["rocq"] = "RocQ"                       # sito: «RocQ»

# finiture in fondo alla descrizione (testo minuscolo -> testo del nome); la piu' lunga per prima
FINITURE = [
    ("cristallo trasparente/alluminio anodizzato", "cristallo trasparente/alluminio anodizzato"),
    ("cristallo trasparente/alluminio brillantato", "cristallo trasparente/alluminio brillantato"),
    ("cristallo trasparente/nero opaco brillantato", "cristallo trasparente/nero opaco brillantato"),
    ("trasparente/alluminio anodizzato", "trasparente/alluminio anodizzato"),
    ("alluminio satinato/abs", None),            # canalina: materiali, vedi sotto
    ("inox spazzolato", "spazzolato"), ("inox", None),
    ("bianco ideal standard", "bianco Ideal Standard"), ("bianco europa", "bianco Europa"), ("europa", "bianco Europa?"),
    ("bianco lucido", "bianco lucido"), ("bianco opaco", "bianco opaco"), ("bianco frassinato", "bianco frassinato"),
    ("bianco frassino", "bianco frassino"), ("nero opaco", "nero opaco"), ("nera opaca", "nero opaco"),
    ("grafite opaco", "grafite opaco"), ("sabbia opaco", "sabbia opaco"), ("avorio opaco", "avorio opaco"),
    ("cenere opaco", "cenere opaco"), ("grigio opaco", "grigio opaco"), ("grigio antracite", "grigio antracite"),
    ("grigio cemento", "grigio cemento"), ("grigio nuvola", "grigio nuvola"), ("cappuccino opaco", "cappuccino opaco"),
    ("basalto opaco", "basalto opaco"), ("rovere chiaro", "rovere chiaro"), ("cromato-bianco", "cromato-bianco"),
    ("gun metal", "gun metal"), ("champagne", "champagne"), ("visone", "visone"), ("whisky", "whisky"),
    ("grafite", "grafite"), ("sabbia", "sabbia"), ("avorio", "avorio"), ("cemento", "cemento"), ("cappuccino", "cappuccino"),
    ("rovere", "rovere"), ("olmo", "olmo"), ("bianco", "bianco"), ("bianca", "bianco"), ("nero", "nero"),
    ("cromato", "cromato"), ("cromata", "cromato"), ("cromo", "cromato"), ("bronze", "bronze"), ("gold", "gold"),
]
_FIN = re.compile(r"\b(%s)$" % "|".join(re.escape(a) for a, _b in FINITURE))
FIN = dict(FINITURE)

MATERIALI = [   # (regex in fondo al testo prima della finitura, valore, testo nel nome)
    (r"(?:in )?composito di marmo", "composito di marmo", "in composito di marmo"),
    (r"(?:in )?acciaio inox", "acciaio inox", "in acciaio inox"),
    (r"(?:in )?acciaio", "acciaio", "in acciaio"),
    (r"(?:in )?ceramica", "ceramica", "in ceramica"),
    (r"(?:in )?marmoresina", "marmoresina", "in marmoresina"),
    (r"(?:in )?acrilico", "acrilico", "in acrilico"),
    (r"(?:in )?ottone", "ottone", "in ottone"),
    (r"(?:in )?abs", "ABS", "in ABS"),
    (r"(?:in )?polipropilene", "polipropilene", "in polipropilene"),
]

ABBREV = [   # (regex sul testo minuscolo, sostituzione), nell'ordine
    (r"\bmonocmando\b|\bmonocoando\b", "monocomando"),
    (r"\bmiscelaore\b|\bmiscaelatore\b", "miscelatore"),
    (r"\bincaso\b", "incasso"), (r"\btroppio\b", "troppo"), (r"\binos\b", "inox"), (r"\bunivesale\b", "universale"),
    (r"\bgerevole\b", "girevole"), (r"\bcappucino\b", "cappuccino"), (r"\bsoffetto\b", "soffietto"),
    (r"\bclick-clack\b", "click clack"), (r"\bwalk in\b", "walk-in"),
    (r"\b(\d)(vie|ante)\b", r"\1 \2"), (r"\bl\.(\d+x\d+)\b", r"\1"),     # «Box Semitondo L.800x800»
    (r"\bs/scarico\b", "senza scarico"), (r"\bs/coperchio\b", "senza coperchio"), (r"\bc/box\b", "con box"),
    (r"\bs/box\b", "senza box"),
    (r"^pia doc (stone|rocq) (ret|quad) (\d+x\d+) b\.co tagliato$", r"\1 piatto doccia @\2@ \3 tagliato bianco"),
    (r"@ret@", "rettangolare"), (r"@quad@", "quadrato"),
    (r"\bbcktelbide0001\b", "BCKTELBIDE0001"),
]
_ABBREV = [(re.compile(a), b) for a, b in ABBREV]

MARCHE = ["Ideal Standard", "Pozzi Ginori", "Dolomite", "Cesame", "Catalano", "Duravit", "Flaminia", "Galassia", "Globo",
          "G.s.i.", "Hydra", "Keramag", "Laufen", "Roca", "Scala", "Senesi", "Hatria", "Vavid", "Villeroy", "Kerasan",
          "Astra", "Cesabo"]
_MARCA = re.compile(r"^sedile (?:con coperchio/coda )?(%s) " % "|".join(re.escape(m.lower()) for m in MARCHE))
MARCA = {m.lower(): m for m in MARCHE}
MARCA["g.s.i."] = "GSI"

POL = r'\d\.\d/\d"|\d/\d"'
STOP_SEDILE = r"(?:universale|tipo|soft|slim|con |coestruso|cerniera|aperto|ter\d|[a-z]{2}\d|[a-z]{3}\d|anticontatto|11200|per vaso)"
MINUSCOLE = {"duo", "new", "pie"}


def _modello(testo):
    """Modello del vaso come lo scrive il produttore: parole con l'iniziale maiuscola, sigle con cifre in maiuscolo."""
    out = []
    for w in testo.split():
        parti = []
        for p in w.split("/"):
            if re.search(r"\d", p) and re.search(r"[a-z]", p) or p in ("t.v.", "t.n."):
                parti.append(p.upper())
            else:
                parti.append("-".join(q[:1].upper() + q[1:] for q in p.split("-")))
        out.append("/".join(parti))
    r = " ".join(out).replace("D-code", "D-Code").replace("- ", "-")
    return r


def _misura_num(x):
    return numero(x)


def analizza(cod, descr):
    at = {}
    amb = []
    t = FIX.get(" ".join(descr.split()) if " ".join(descr.split()) in FIX else descr, descr)
    t = FIX.get(descr, t)
    t = " ".join(t.split()).lower()
    for rx, b in _ABBREV:
        t = rx.sub(b, t)

    # --- linea in testa -> tipo_base (in fondo al nome) ---------------------------------------------------------------
    linea = None
    m = _LINEA.match(t)
    if m:
        linea = NOME_LINEA[m.group(1)]
        t = t[m.end():]
        if linea == "Square" and t.startswith("stilox "):
            linea, t = "Square Stilox", t[len("stilox "):]
    m = re.search(r"\s+stilox\b", t)
    if m and not linea:
        linea = "Stilox"
        t = t[:m.start()] + t[m.end():]
    if linea:
        at["tipo_base"] = F(linea, "descrizione")

    # --- finitura e materiale in fondo --------------------------------------------------------------------------------
    finitura = None
    materiale = None
    coda = []
    m = _FIN.search(t)
    if m:
        chiave = m.group(1)
        t = t[:m.start()].rstrip()
        if chiave == "alluminio satinato/abs":
            materiale = ("alluminio satinato/ABS", "alluminio satinato/ABS")
        elif chiave in ("inox spazzolato", "inox"):
            t = re.sub(r"\s*(?:in )?acciaio$", "", t)
            materiale = ("acciaio inox", "in acciaio inox")
            if chiave == "inox spazzolato":
                finitura = "spazzolato"
        else:
            finitura = FIN[chiave]
            if finitura.endswith("?"):            # «Smart Sedile Kerasan Universale Europa»: «Europa» senza «bianco»
                finitura = None
                coda.append("Europa")
                amb.append("«Europa» senza «bianco» (bianco Europa come i sedili fratelli?): nessuna finitura, lasciato nel nome")
            if finitura in ("gold", "bronze", "gun metal") and re.search(r"(?:\s|^)inox$", t):
                t = t[:-4].rstrip()
                materiale = ("acciaio inox", "in acciaio inox")
    if not materiale:
        for rx, val, testo in MATERIALI:
            m = re.search(r"(?:^|\s)%s$" % rx, t)
            if m:
                materiale = (val, testo)
                t = t[:m.start()].rstrip()
                break
    if not materiale:
        for rx, val, testo in [(r"\b(?:in )?polipropilene\b", "polipropilene", "in polipropilene"),
                               (r"\b(?:in )?inox\b", "acciaio inox", "in acciaio inox"),
                               (r"\b(?:in )?ottone\b", "ottone", "in ottone"), (r"\b(?:in )?abs\b", "ABS", "in ABS")]:
            m = re.search(rx, t)
            if m:
                if re.search(r"\b(?:con )?doccetta\b", t[:m.start()]) and not t.startswith("doccetta"):
                    # «Gruppo saliscendi con doccetta … in ABS», «Miscelatore … con doccetta in ABS»: e' la doccetta
                    t = t[:m.start()] + testo + t[m.end():]
                    break
                materiale = (val, testo)
                t = t[:m.start()] + testo + t[m.end():]
                break
    if materiale and t.startswith("kit doccia") and materiale[0] in ("ABS", "ottone"):
        # «Kit Doccia Quadro Con Presa Acqua E Flessibile 1500mm Abs»: il sito dice «doccetta flat in ABS / in metallo»
        amb.append("«%s» del kit doccia: e' il materiale della doccetta (sito), non del kit: nessun attributo, lasciato "
                   "nel nome" % materiale[1].replace("in ", ""))
        t = t + " " + materiale[1]
        materiale = None
    if materiale:
        at["materiale"] = F(materiale[0], "descrizione")
    if finitura:
        at["finitura"] = F(finitura, "descrizione")

    # --- sedili: marca e modello del vaso -> compatibilita ----------------------------------------------------------
    m = _MARCA.match(t + " ")
    if m:
        resto = t[m.end():] if len(t) >= m.end() else ""
        sosp = re.search(r"(?:^|\s+)sospeso$", resto)
        if sosp:
            resto = resto[:sosp.start()]
        comp = (MARCA[m.group(1)] + " " + _modello(resto)).strip()
        at["compatibilita"] = F(comp, "descrizione")
        t = ("sedile " + ("sospeso " if sosp else "") +
             ("con coperchio/coda " if "coperchio/coda" in t[:m.end()] else "") + "per @COMP@")
    else:
        m = re.match(r"sedile ((?:coestruso )?con coperchio )?(?:per )?([a-z][a-z0-9 /.-]*?)( sospeso)?$", t)
        if m and not re.match(STOP_SEDILE, m.group(2)) and "per diversamente" not in t:
            at["compatibilita"] = F(_modello(m.group(2)), "descrizione")
            t = "sedile " + ("sospeso " if m.group(3) else "") + (m.group(1) or "") + "per @COMP@"
        m = re.match(r"sedile tipo (.+)$", t)
        if m:
            t = "sedile tipo " + _modello(m.group(1))
    # ricambi dei sedili per un modello di vaso: «Cerniera a tubetto per Conca», «Kit viti fissaggio sedile per Pozzi Ginori 500»
    m = re.match(r"(cerniera\b.*?|kit viti fissaggio sedile) per (conca|aretusa|rio|diagonal|esedra rialzato|pozzi ginori 500|"
                 r"11200)$", t)
    if m:
        mod = "Pozzi Ginori 500" if m.group(2) == "pozzi ginori 500" else _modello(m.group(2))
        at["compatibilita"] = F(mod, "descrizione")
        t = m.group(1) + " per @COMP@"
    m = re.match(r"cerniera tipo (esedra)\b", t)
    if m:
        t = "cerniera tipo Esedra" + t[m.end():]
    if not finitura:
        m = re.search(r"\s+cromat[oa]\b", t)
        if m:
            finitura = "cromato"
            at["finitura"] = F(finitura, "descrizione")
            t = t[:m.start()] + t[m.end():]
    # griglie, pilette e ricambi «per piatto doccia Stone», «per piatti doccia BPM/BPP/BPW»
    m = re.search(r"\bper piatto doccia (stone|runa)$", t)
    if m:
        at["compatibilita"] = F("piatto doccia " + m.group(1).capitalize(), "descrizione")
        t = t[:m.start()] + "per @COMP@"
    t = re.sub(r"\bpiatto doccia (stone|runa)\b", lambda x: "piatto doccia " + x.group(1).capitalize(), t)
    # installazione dei sanitari e dei lavabi
    if re.match(r"(?:vaso|bidet|lavabo)\b", t):
        m = re.search(r"\b(a terra|terra|sospeso|appoggio)\b", t)
        if m:
            val = {"terra": "a terra", "appoggio": "da appoggio"}.get(m.group(1), m.group(1))
            at["installazione"] = F(val, "descrizione")
            t = t[:m.start()] + val + t[m.end():]

    # --- misure -------------------------------------------------------------------------------------------------------
    t = re.sub(r"\bø\s?(\d)", r"ø\1", t)
    m = re.search(r'ø(%s)' % POL, t)
    if m:
        p = m.group(1)
        at["attacco"] = F(p, "descrizione", _poll(p), '"')
        t = t.replace(m.group(0), "@D@" + p)
        t = t.replace("attacco @D@", "@D@")
    m = re.search(r"\bø(\d+)(mm)?(?:x(\d+)mm)?\b", t)
    if m and "attacco" not in at:
        if m.group(3):                                   # «Ø225x300mm» del soffione: due misure, nessun attributo
            amb.append("«Ø%sx%smm» del soffione: Ø e che cosa? Nessun attributo, lasciato nel nome" % (m.group(1), m.group(3)))
        else:
            n = float(m.group(1))
            parte = ""
            if re.search(r"\bcon foro ø", t[:m.end()]):
                parte = " (foro)"
            elif "cartuccia" in t[:m.start()]:
                parte = " (cartuccia)"
            elif "soffione" in t[:m.start()]:
                parte = " (soffione)" if not t.startswith("soffione") else ""
            at["diametro"] = F("%s mm%s" % (m.group(1), parte), "descrizione", n, "mm")
            t = t[:m.start()] + "@D@%s@MM@" % m.group(1) + t[m.end():]
    # lunghezze con unita'
    m = re.search(r"\b(?:l\.\s?)?(\d+)\s?mm\b(?!\s*x)", t)
    if m and not re.search(r"\d\s?x\s?$", t[:m.start()]):
        n = float(m.group(1))
        prima = t[:m.start()]
        if re.search(r"\bsp\.\s?$", prima):
            at["spessore"] = F("%s mm" % m.group(1), "descrizione", n, "mm")
            t = prima[:-3].rstrip() + " spessore %s mm" % m.group(1) + t[m.end():]
        elif re.search(r"\bultrapiatto\s+$", prima):
            at["spessore"] = F("%s mm" % m.group(1), "descrizione", n, "mm")
            t = prima + "spessore %s mm" % m.group(1) + t[m.end():]
        elif re.search(r"\bbocca\s+$", prima) or "bocca" in prima[-12:]:
            at["lunghezza"] = F("%s mm (bocca)" % m.group(1), "descrizione", n, "mm")
            t = prima + "%s mm" % m.group(1) + t[m.end():]
        else:
            at["lunghezza"] = F("%s mm" % m.group(1), "descrizione", n, "mm")
            t = prima + "%s mm" % m.group(1) + t[m.end():]
    m = re.search(r"\b(\d+)\s?ml\b", t)
    if m:
        at["volume_acqua"] = F("%s ml" % m.group(1), "descrizione", float(m.group(1)) / 1000, "l")
        t = t[:m.start()] + "%s ml" % m.group(1) + t[m.end():]
    m = re.search(r"\b(\d+(?:,\d+)?)x(\d+(?:,\d+)?)(?:x(\d+(?:,\d+)?))?(mm)?(?![\w])", t)
    if m:
        if m.group(4):
            testo = " x ".join(g for g in m.group(1, 2, 3) if g) + " mm"
            at["dimensioni"] = F(testo, "descrizione", _misura_num(m.group(1)), "mm")
            t = t[:m.start()] + testo + t[m.end():]
        else:
            t = t[:m.start()] + "@MIS@" + "x".join(g for g in m.group(1, 2, 3) if g) + "@" + t[m.end():]

    # --- vie, scarico, installazione ------------------------------------------------------------------------------------
    m = re.search(r"(?<!\d e )\b(\d(?:/\d)?) (vie|via)\b", t)
    if m:
        at["vie"] = F(m.group(1), "descrizione", float(m.group(1)[0]))
    m = re.search(r"\b(con|senza) scarico\b(?! libero)", t)
    if m:
        at["scarico"] = F("%s scarico" % m.group(1), "descrizione")
    for rx, val in [(r"\bincasso a soffitto\b", "incasso a soffitto"), (r"\bsospes[oa]\b", "sospeso"),
                    (r"\ba terra\b", "a terra"), (r"\bappoggio\b", "appoggio"), (r"\bincasso\b", "incasso"),
                    (r"\besterno\b", "esterno"), (r"\ba parete\b", "a parete"), (r"\ba muro\b", "a muro")]:
        pass

    # --- nome -----------------------------------------------------------------------------------------------------------
    t = t.replace("@D@", "Ø").replace("@MM@", " mm").replace("ø", "Ø")
    t = re.sub(r"@MIS@([^@]+)@", r"\1", t)
    t = re.sub(r"\b([lh])\.(\d)", lambda x: x.group(1).upper() + "." + x.group(2), t)
    t = re.sub(r"\bwc\b", "WC", t)
    t = re.sub(r"\babs\b", "ABS", t)
    t = re.sub(r"\bled\b", "LED", t)
    t = re.sub(r"\b(soft close)\b", "soft close", t)
    t = re.sub(r"\b([a-z]{2,}\d+[a-z0-9]*)\b", lambda x: x.group(1).upper(), t)        # sigle e codici: IS01, BCKTELVASO
    t = re.sub(r"(?<!\w)(r\.|itr|itf|ver|l108|bck[a-z0-9]+)(?!\w)", lambda x: x.group(1).upper(), t)
    t = re.sub(r"\b(versilia|ecostyle|teo|kite|vito|smile|stilox|viktor|sail|surf|wave|platinum|silver)\b",
               lambda x: x.group(1).capitalize(), t)
    t = re.sub(r"\bper gold\b", "per Gold", t)
    t = re.sub(r"\bsolid surface\b", "Solid Surface", t)
    t = re.sub(r"\bsilverflex\b", "Silverflex", t)
    t = re.sub(r"\b(bsope[0-9/a-z]+(?:/[a-z])*|bs ter [0-9/]+|la0[0-9/]+|bi0[0-9/]+|in0[0-9/]+|do0\d|va0\d|bpm/bpp/bpw|"
               r"bncolc[a-z0-9]+)", lambda x: x.group(1).upper(), t)
    if "compatibilita" in at:
        t = t.replace("@comp@", at["compatibilita"]["valore"]).replace("@COMP@", at["compatibilita"]["valore"])
    pezzi = [t]
    if materiale and materiale[1] not in t:
        pezzi.append(materiale[1])
    if coda:
        pezzi.append(" ".join(coda))
    nome = " ".join(p for p in pezzi if p)
    if finitura:
        nome += ", " + finitura
    if linea:
        nome += ", " + linea
    nome = re.sub(r"\s{2,}", " ", nome).strip(" ,")
    nome = nome[:1].upper() + nome[1:]
    nome, at = fonti.integra(cod, nome, at, amb)
    AMB_LOC[:] = amb
    return nome, at


def _poll(p):
    p = p.rstrip('"')
    if "." in p:
        a, b = p.split(".")
        n, d = b.split("/")
        return float(a) + float(n) / float(d)
    n, d = p.split("/")
    return float(n) / float(d)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMB_LOC = []        # frasi trovate da analizza per l'articolo in corso
AMBIGUI = [
    (r"senza scarico (45)\b", "«%s» in fondo al miscelatore Italia R non spiegato (altezza? angolo?): lasciato nel nome"),
    (r"\b(R\.) e leva\b", "«2 piastre R.» (rotonde?) del set esterno Stilox non spiegato: lasciato nel nome"),
    (r"\b(Termop\.)", "«%s» del sedile Gold universale (termoplastico? termoindurente?): lasciato nel nome"),
    (r"\b(ITR|ITF|VER)\b", "Sigla «%s» del ricambio non spiegata (linea Italia R / Versilia?): lasciata nel nome"),
    (r"\b((?:IS|PG|CE|CA|DO|GL|SM)\d\d|ISO4|TER\d)\b", "Sigla «%s» del sedile non spiegata (modello del vaso compatibile?): "
                                                       "lasciata nel nome, nessuna compatibilita'"),
    (r"\b(L108)\b", "«%s» della presa d'acqua senza unita': lasciato nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr):
    del AMB_LOC[:]
    nome, at = _analizza_base(cod, descr)
    regole = list(AMBIGUI) + [(lambda c, n, a, f=f: f, "%s") for f in AMB_LOC]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
