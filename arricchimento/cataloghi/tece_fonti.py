# -*- coding: utf-8 -*-
"""Dati di FAMIGLIA dal sito www.tece.com (pagine HTML in italiano, lette con fonti/scrape_tece.py il 2026-11-25; testo in
fonti/tece_com/pagine.json). Origine `sito`, fonte = la pagina.

Il sito non ha pagine per numero d'articolo (ne' tabelle di codici): i fatti valgono per la GAMMA e per il TIPO di pezzo di
cui parla la pagina, e solo quando la descrizione non dice gia' la stessa cosa. Schede, listini «Assortimento completo
2025/26» e cataloghi sono PDF: NON aperti.

Letto e usato (citazioni dalle pagine):
  * TECEflex (/sistemi-multistrato/teceflex, /tubi-raccordi, /lavorazione): «Tubi multistrato ... dal 16 al 63 mm», «Gamma
    completa di raccordi dal 16 al 63 mm», «Raccordi in PPSU disponibili nelle dimensioni 16-40 mm» -> la «Dim. N» del
    catalogo e' il Ø in mm (nessuna frase di ambiguita'). «Tecnologia di connessione igienica senza O-ring» -> guarnizione
    «senza O-ring» dei raccordi a pressare. «l'espansione e la pressatura assiale» -> tipo_raccordo «a pressare (pressatura
    assiale)». Raccordi in ottone e bronzo «per impianti di acqua potabile, riscaldamento, gas e aria compressa»; in PPSU
    «per acqua potabile, riscaldamento e aria compressa». Tubo bianco «Per acqua potabile, riscaldamento e aria compressa»;
    tubo giallo (gas) «UNI TS 11344: 2014», «omologazione DVGW fino a 100 mbar».
  * TECElogo (/sistemi-multistrato/tecelogo, /tubi-raccordi): «Dimensioni dal 16 al 63 mm», «Raccordo ad innesto rapido
    TECElogo», «Ideale per impianti di acqua potabile e riscaldamento», materiali a contatto con l'acqua secondo il
    «D.M. Salute n.174/2004».
  * TECEfloor: attuatore SLQ «available as 230 V or 24 V versions ... IP 54» (= servomotore SLQ TA 2.0, che il catalogo ha a
    230 V e a 24 V; NON la testina con microinterruttore, solo 230 V); collettore in acciaio inox «contalitri ... e sistema
    di bloccaggio secondo DIN EN 1264-4»; pannelli: «Il pannello isolante piano 10plus ha uno spessore di soli 10 mm»,
    bugnati Speedy/Compact «adatti per tubi di riscaldamento con dimensioni 16 e 17 mm», Klimaboden «pannello bugnato di
    soli 10 mm di spessore ... da abbinare al tubo ... da 12 x 1,5 mm», Klett (a strappo) «spessori da 26 mm o 43 mm» e
    «tappetino autoadesivo di 2 mm» (conferma le misure del catalogo: restano di origine `descrizione`).
  * TECEdrainline: «Realizzata in acciaio inox» (canaletta), setaccio per capelli «Realizzato in acciaio inox», sifone
    antiodore «Tubo a immersione in plastica con membrana di tenuta», lunghezze nominali 700-1500 mm (conferma).
  * TECEdrainprofile: profilo in acciaio inox (anche le finiture PVD: «Le parti a vista in acciaio inox ... della canaletta
    doccia TECEdrainprofile vengono rifinite con ... PVD»).
  * TECEdrainpoint S: «realizzato in plastica» (pozzetti), griglie «in due dimensioni (100 x 100 mm / 150 x 150 mm)»
    (-> il «100 mm» del catalogo di griglie, portagriglia e inserti = 100 x 100 mm), set ultrapiatto 114 e torretta con
    guaina premontata «conforme alla norma DIN 18534».
  * Seal System: il set sigillante per attacchi a parete e' la soluzione per la «norma DIN 18534».
  * Placche: TECEloop «in plastica» (non le Cristallo ne' le metallizzate), TECEnow orinatoio «una placca in plastica»,
    TECEbase «placca di comando in plastica», TECEsolid «la placca di comando in acciaio inox», TECEplanus «in acciaio inox»,
    TECEsquare «versione in acciaio inox» (le Metallo), TECEvelvet «materiale FENIX NTM®».
  * Cassette: valvola di riempimento F10 «soddisfa le norme DIN EN 14124 e DIN 4109»; modulo TECEprofil con risciacquo
    igienico: «Pressione max. dell'acqua: 10 bar», «flusso volumetrico costante di 5 l/min», «Spina a 2 perni per
    alimentazione 12 V»; Octa II «profondita' d'installazione di soli 8 cm» (-> «8 cm» del catalogo = profondita').
  * TECEone: «dispositivo di sicurezza integrato ... soddisfa i requisiti della DIN EN 1717».

Contraddizioni (valori NON inseriti, scritti come ambiguita' dal modulo tece.py):
  * portata dei pozzetti TECEdrainline: tabella del sito piatto 0,8 / normale 0,9 / maxi 1,4 l/s, catalogo 0,7 / 0,8 / 1,2
    l/s (l'ultrapiatto 0,5 l/s coincide: inserito). Anche le altezze h2 della stessa tabella non sono usate.
  * piedini di montaggio TECEdrainline «maxi»: sito 139-182 mm, catalogo 139-187 mm.
  * TECEplanus orinatoio «rete da 12 V» (catalogo) / «Alimentazione da rete 230 V» (sito): tensione non inserita.
Non usati: classi e omologazioni per Paese (DVGW, KIWA, RINA), Cradle to Cradle, spessori totali dei pannelli Speedy/
Compact (il sito non dice quale spessore va con quale modello), l'altezza della seduta TECElux, le pagine «magazine».
"""
import re

from ..comuni import F

B = "https://www.tece.com/it/"
U_FLEX = B + "sistemi-multistrato/teceflex"
U_FLEX_TR = B + "sistemi-multistrato/teceflex/tubi-raccordi"
U_FLEX_LAV = B + "sistemi-multistrato/teceflex/lavorazione"
U_LOGO = B + "sistemi-multistrato/tecelogo"
U_LOGO_TR = B + "sistemi-multistrato/tecelogo/tubi-raccordi"
U_FLOOR_COLL = B + "sistemi-multistrato/tecefloor/collettori-regolazione"
U_FLOOR_PAN = B + "sistemi-multistrato/tecefloor/pannelli"
U_DL = B + "drenaggi/tecedrainline"
U_DL_POZ = B + "drenaggi/tecedrainline/pozzetti-accessori"
U_DP_PVD = B + "drenaggi/tecedrainprofile/finiture-pvd"
U_DPS = B + "drenaggi/tecedrainpoint-s"
U_DPS_MOD = B + "drenaggi/tecedrainpoint-s/sistema-modulare"
U_SEAL = B + "drenaggi/seal-system"
U_LOOP = B + "placche-di-azionamento-wc/teceloop-semplicemente-essenziale"
U_NOW_OR = B + "placche-di-comando-orinatoio/tecenow-orinatoio"
U_BASE = B + "placche-di-comando-wc/tecebase-placca-di-comando-wc"
U_SOLID = B + "placche-di-azionamento-wc/tecesolid"
U_PLANUS_OR = B + "placche-di-comando-orinatoio/teceplanus-orinatoio"
U_SQ = B + "placche-di-comando-wc/tecesquare"
U_VELVET = B + "placche-di-comando-wc/placca-di-comando-wc-tecevelvet"
U_UNI_MM = B + "cassette-di-scarico-ad-incasso/cassetta-di-scarico-tece-uni-da-13-cm/montaggio-manutenzione"
U_RISC = B + "modulo-con-risciacquo-igienico"
U_ONE = B + "ceramiche-sanitarie/il-wc-bidet-teceone"

# tabella dei pozzetti TECEdrainline (pozzetti-accessori): portata in l/s -> controllo del catalogo
PORTATA_POZZETTI = {"ultrapiatto": 0.5, "piatto": 0.8, "normale": 0.9, "maxi": 1.4, "verticale": 1.3}
PIEDINI_DRAINLINE = {"94÷142": True, "139÷182": True}          # altezze dei piedini sul sito

RACCORDO = re.compile(r"^(?:ricambio )?(?:curva|gomito|innesto|raccordo a t|terminale|bocchettone|giunto a gomito|"
                      r"adattatore rapido|cappucci|tappo|manicotto(?! sigillante)|staffa con terminali|collettore a \d vie|"
                      r"unità di fissaggio|raccordo|valvola ad incasso)\b")


def _s(at, chiave, valore, fonte, num=None, unita=None):
    """Aggiunge il fatto del sito solo se la descrizione non ha gia' quell'attributo."""
    if chiave not in at:
        at[chiave] = F(valore, "sito", num, unita, fonte)


def integra(cod, nome, at, gamma, tipo, amb):
    g = gamma or ""
    tipo = tipo or ""
    mat = at.get("materiale", {}).get("valore", "")
    fin = at.get("finitura", {}).get("valore", "")
    # --- TECEflex ------------------------------------------------------------------------------------------------------
    if g == "TECEflex":
        if RACCORDO.match(tipo) and "eurocono" not in nome.lower():
            if mat == "PPSU":
                _s(at, "fluidi", "acqua potabile, riscaldamento, aria compressa", U_FLEX_TR)
            elif mat:
                _s(at, "fluidi", "acqua potabile, riscaldamento, gas, aria compressa", U_FLEX_TR)
            if not tipo.startswith(("valvola", "collettore", "staffa", "unità")):
                _s(at, "tipo_raccordo", "a pressare", U_FLEX_LAV)      # «pressatura assiale»: valore comune agli altri cataloghi
                _s(at, "guarnizione", "senza O-ring", U_FLEX)
        elif tipo.startswith("tubo multistrato"):
            if at.get("fluidi", {}).get("valore") == "gas":
                _s(at, "normativa", "UNI/TS 11344:2014", U_FLEX_TR)
                _s(at, "pressione", "100 mbar (omologazione DVGW)", U_FLEX_TR, 0.1, "bar")
            else:
                _s(at, "fluidi", "acqua potabile, riscaldamento, aria compressa", U_FLEX_TR)
    # --- TECElogo ------------------------------------------------------------------------------------------------------
    if g.startswith("TECElogo"):
        if RACCORDO.match(tipo) and "eurocono" not in nome.lower() and not tipo.startswith(("valvola", "staffa")):
            _s(at, "tipo_raccordo", "a innesto rapido", U_LOGO_TR)
            _s(at, "fluidi", "acqua potabile, riscaldamento", U_LOGO)
            _s(at, "normativa", "D.M. 174/2004 (materiali a contatto con l'acqua)", U_LOGO_TR)
        elif tipo.startswith("tubo multistrato"):
            _s(at, "fluidi", "acqua potabile, riscaldamento", U_LOGO)
    # --- TECEfloor ----------------------------------------------------------------------------------------------------
    if g == "TECEfloor":
        if re.match(r"servomotore slq ta 2\.0\b", tipo):
            _s(at, "grado_ip", "IP54", U_FLOOR_COLL)
        if re.match(r"collettore in acciaio inox \d+ attacchi", tipo):
            _s(at, "normativa", "DIN EN 1264-4 (contalitri e bloccaggio)", U_FLOOR_COLL)
        if re.match(r"pannello isolante piano a fogli 10plus", tipo):
            _s(at, "spessore", "10 mm", U_FLOOR_PAN, 10.0, "mm")
        if re.match(r"pannello (?:bugnato|termoformato rigido) (?:compact|speedy) \d+", tipo):
            _s(at, "compatibilita", "tubi da 16 e 17 mm", U_FLOOR_PAN)
        if re.match(r'pannello preformato "klimaboden"', tipo):
            _s(at, "spessore", "10 mm", U_FLOOR_PAN, 10.0, "mm")
            _s(at, "compatibilita", "tubo 12 x 1,5 mm", U_FLOOR_PAN)
    # --- drenaggi -----------------------------------------------------------------------------------------------------
    if g.startswith("TECEdrainline"):
        if re.match(r"canaletta\b", tipo):
            _s(at, "materiale", "acciaio inox", U_DL)
        if re.match(r"setaccio per capelli\b", tipo):
            _s(at, "materiale", "acciaio inox", U_DL_POZ)
        if re.match(r"sifone antiodore con membrana\b", tipo):
            _s(at, "materiale", "plastica", U_DL_POZ)
    if g == "TECEdrainprofile" and re.match(r"profilo doccia\b", tipo):
        _s(at, "materiale", "acciaio inox", U_DP_PVD)
    if g.startswith("TECEdrainpoint S"):
        if re.match(r"(?:set )?pozzetto di drenaggio\b", tipo):
            _s(at, "materiale", "plastica", U_DPS)
        m = re.search(r"\b(100|150) mm\b", nome)
        if m and re.match(r"(?:griglia|portagriglia|inserto piastrellabile)\b", tipo):
            n = m.group(1)
            _s(at, "dimensioni", "%s x %s mm" % (n, n), U_DPS_MOD, float(n), "mm")
        if cod in ("3601104", "3660020", "3660021"):
            _s(at, "normativa", "DIN 18534", U_DPS_MOD)
    if cod == "704805":
        _s(at, "normativa", "DIN 18534", U_SEAL)
    # --- placche ------------------------------------------------------------------------------------------------------
    placca = re.match(r"placca\b", tipo)
    if placca:
        if g == "TECEloop" and "metallizzat" not in fin and "plastica" not in mat:
            _s(at, "materiale", "plastica", U_LOOP)
        if g == "TECEnow" and "orinatoio" in tipo:
            _s(at, "materiale", "plastica", U_NOW_OR)
        if g == "TECEbase":
            _s(at, "materiale", "plastica", U_BASE)
        if g.startswith("TECEsolid"):
            _s(at, "materiale", "acciaio inox", U_SOLID)
        if g == "TECEvelvet":
            _s(at, "materiale", "FENIX NTM", U_VELVET)
        if g.startswith("TECEsquare") and "Metallo" in g:
            _s(at, "materiale", "acciaio inox", U_SQ)
    if g == "TECEplanus" and "orinatoio" in tipo:
        _s(at, "materiale", "acciaio inox", U_PLANUS_OR)
    # --- cassette, moduli, WC ------------------------------------------------------------------------------------------
    if re.match(r"valvola di riempimento f ?10 universale", tipo):
        _s(at, "normativa", "DIN EN 14124, DIN 4109", U_UNI_MM)
    if cod in ("9300104", "9300105"):
        _s(at, "pressione", "10 bar (max)", U_RISC, 10.0, "bar")
        _s(at, "portata", "5 l/min (risciacquo igienico)", U_RISC, 0.3, "m³/h")
        _s(at, "tensione", "12 V", U_RISC, 12.0, "V")
    if g == "TECEone" and re.match(r"wc con bidet\b", tipo):
        _s(at, "normativa", "DIN EN 1717 (dispositivo di sicurezza integrato)", U_ONE)
    return nome, at
