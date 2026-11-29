# -*- coding: utf-8 -*-
"""Dati dalle pagine HTML del produttore (www.lira.com/index.php/it/prodotti-it/…, Joomla/VirtueMart, HTML servito dal
server) per il catalogo Lira SPA: origine `sito`, `fonte` = indirizzo della pagina. Lette il 2026-11-23 due volte (due
letture con richieste diverse, citazioni letterali: le tabelle coincidono). Nessun PDF.

Il codice fornitore del catalogo E' l'«Art.» delle tabelle del sito (9.1275.02, 1945.040, A.8274.01, 9.3983.01…): i fatti
si collegano CODICE PER CODICE; un codice che non e' in una tabella letta non prende nulla.

Che cosa si e' usato (solo dove la descrizione non lo dice gia'):
  * Spazio 1 / 2 / 3, New Spazio 2, Spazio 2 NT, Spazio 1NT Evolution, Spazio Bagno, Spazio Bagno NT: tabella
    «EXIT Ø | A | ART. | COLOR…». «Ø» -> diametro dell'uscita; «A» (1 ½" cucina, 1"/1¼" bagno) -> attacco: l'intestazione non
    lo spiega, ma per lo Spazio Bagno coincide con il «1"-1"1/4» delle descrizioni. Colonne colore riconosciute SOLO dal nome
    del file dell'icona (bianco.jpg / grigio.jpg / nero.jpg): il colore si prende solo se la descrizione non ne dice uno;
    i codici che il catalogo chiama «Metallizzato»/«Metal.» stanno nella colonna grigio.jpg (non e' una contraddizione
    sicura: grigio metallizzato?) e NON prendono il colore. Frase «COLONNA D'ACQUA CONFORME A EN 274» -> normativa.
    «Polypropylene» nella colonna EXIT e' il tubo d'uscita, non il sifone: nessun materiale (regola 4).
  * Spazio NT Clima: «Polypropylene Ø32-Ø40 | 1"/1¼"» per A.8500.01 (bianco).
  * 1745 Basket TPR / TPT, 1945 Basket, 1755 Salterello TPR, 1955 Salterello: «per lavelli inox, sintetici e ceramica con
    foro di scarico Ø 90» -> diametro «90 mm» (foro di scarico) e compatibilita'; EXIT 1½" / 2" -> attacco. «A max 32 mm /
    30 mm» (nota «A = mm Max») non si usa: non dice di che cosa (spessore del lavello?).
    1945.240 «Basket 2» e 1955.377 «Salterello Universale 2» = EXIT 2" della tabella: nel nomeV1 «Ø2"», attacco dal sito.
  * Durgo: «Valvole di aerazione antiodore in plastica ABS», tabella «Ø | ART.» (9.3983.07 = Ø140: conferma il «140»);
    Durgo Plus 50: «Ø 50», «Air l/s 19,2» -> portata 19,2 l/s (D 124 / H 102 senza unita': non usati).
  * Glu-Glu Stop Cucina: «EXIT A Ø» Ø40 A.1500.01 (bianco) / A.1500.02 (grigio), Ø50 A.1500.03 (bianco), Ø50 A.1500.05
    (cella colore vuota); «Per lavelli da cucina». Glu-Glu Stop Bagno A.1510.01 (bianco): «Per lavabo e bidet»,
    «Adattatore per uscita a muro Ø 40 incluso».
  * Jolly / Jolly Curve: «002424 Ø 40 x 230 (1½”)», «002624 Ø 32 x 280 (1¼”)»… -> attacco e Ø dove il catalogo non li
    scrive; la seconda misura resta senza unita' anche sul sito (nessuna lunghezza).
Contraddizioni, valori NON inseriti (scritti nelle AMBIGUE del modulo):
  * viti per Basket: catalogo «Mm42» 8.0100.35, «H Mm61» 8.0100.32, «Mm85» 8.0100.52; sito «32», «52», «(Min 39) 76»;
  * A.1500.03 «Glu-glu Stop 40-50» nel catalogo, Ø50 sul sito;
  * 9.1275.07 / 9.1275.17 «Uscita Pp 40-50» nel catalogo, «Polypropylene Ø50» sul sito.
Sciolto con il sito: «A/acid» della guarnizione 8.0252.06 = «Acid resistant» / «Anti acidi» -> «antiacido» nel nomeV1.
Non letto: pagine Spazio 1 NT Evolution + Basket Mini Gattinara, 1745 Basket TPT colori «NON PVD» (caricati via JavaScript).
"""
from ..comuni import F

BASE = "https://www.lira.com/index.php/it/prodotti-it/"
P = {
    "sp1": BASE + "spazio-cucina/spazio-1", "sp2": BASE + "spazio-cucina/spazio-4", "sp3": BASE + "spazio-cucina/spazio-5",
    "nsp2": BASE + "spazio-cucina/new-spazio-2", "sp2nt": BASE + "spazio-cucina/spazio-nt/spazio-2-nt",
    "sp1nt": BASE + "spazio-cucina/spazio-1nt-2-0-evolution", "clima": BASE + "spazio-cucina/spazio-nt/spazio-nt-clima",
    "bagno": BASE + "spazio-bagno/spazio-bagno", "bagnont": BASE + "spazio-bagno/spazio-bagno-nt",
    "b1745r": BASE + "pilette/1745-basket-tpr", "b1745t": BASE + "pilette/1745-basket-tpt", "b1945": BASE + "1945-basket",
    "s1755": BASE + "pilette/1755-tpr", "s1955": BASE + "pilette/1955",
    "durgo": BASE + "accessori/valvole-di-aerazione/durgo", "durgop": BASE + "accessori/valvole-di-aerazione/durgo-plus-50",
    "glucu": BASE + "accessori/valvole-di-aerazione/glu-glu-stop-cucina",
    "gluba": BASE + "accessori/valvole-di-aerazione/glu-glu-stop-bagno",
    "jolly": BASE + "accessori/prolunghe/jolly", "jc": BASE + "accessori/prolunghe/jolly-curve",
    "jc1": BASE + "accessori/prolunghe/jolly-curve-1", "jc2": BASE + "accessori/prolunghe/jolly-curve-2",
}
EN274 = "EN 274 (colonna d'acqua)"

# codice -> (pagina, Ø uscita/foro o None, attacco o None, colore dall'icona o None, EN 274?)
TAB = {
    # Spazio cucina: EXIT Ø | A 1 ½"
    "9.1279.06": ("sp1", "40", '1.1/2"', "bianco", 1), "9.1279.07": ("sp1", "40", '1.1/2"', "grigio", 1),
    "9.1279.18": ("sp1", "40", '1.1/2"', "bianco", 1), "9.1279.19": ("sp1", "40", '1.1/2"', "grigio", 1),
    "9.1275.02": ("sp2", "40", '1.1/2"', "bianco", 1), "9.1275.03": ("sp2", "40", '1.1/2"', "grigio", 1),
    "9.1275.18": ("sp2", "40", '1.1/2"', "bianco", 1), "9.1275.19": ("sp2", "40", '1.1/2"', "grigio", 1),
    "9.1275.07": ("sp2", None, '1.1/2"', "bianco", 1),          # Ø50 sul sito, «40-50» nel catalogo: Ø non usato
    "9.1273.04": ("sp3", "40", '1.1/2"', "bianco", 1),
    "9.1275.50": ("nsp2", "40", '1.1/2"', "bianco", 1), "9.1275.68": ("nsp2", "40", '1.1/2"', "bianco", 1),
    "9.1275.17": ("nsp2", None, '1.1/2"', "bianco", 1),         # idem 9.1275.07
    "9.1285.01": ("sp2nt", "40", '1.1/2"', "bianco", 1), "9.1285.02": ("sp2nt", "40", '1.1/2"', "grigio", 1),
    "9.1290.01": ("sp1nt", "40", '1.1/2"', "bianco", 1), "9.1290.02": ("sp1nt", "40", '1.1/2"', "grigio", 1),
    "9.1290.09": ("sp1nt", "40", '1.1/2"', "nero", 1),
    "A.8500.01": ("clima", "32-40", '1"-1.1/4"', "bianco", 0),
    # Spazio bagno: Ø32-Ø40 | A 1"/1¼"
    "A.1115.01": ("bagno", "32-40", '1"-1.1/4"', "bianco", 1), "A.1115.12": ("bagno", "32-40", '1"-1.1/4"', "grigio", 1),
    "A.1115.83": ("bagno", "32-40", '1"-1.1/4"', "nero", 1), "A.1115.68": ("bagno", None, '1"-1.1/4"', "grigio", 1),
    "A.8274.01": ("bagnont", "32-40", '1"-1.1/4"', "bianco", 1), "A.8274.16": ("bagnont", "32-40", '1"-1.1/4"', "grigio", 1),
    "A.8274.26": ("bagnont", "32-40", '1"-1.1/4"', "nero", 1),
    # pilette: foro di scarico Ø 90, EXIT
    "1745.040": ("b1745r", "90", '1.1/2"', None, 0), "1745.080": ("b1745t", "90", '1.1/2"', None, 0),
    "1945.040": ("b1945", "90", '1.1/2"', None, 0), "1945.240": ("b1945", "90", '2"', None, 0),
    "1755.070": ("s1755", "90", '1.1/2"', None, 0), "1755.672": ("s1755", "90", '2"', None, 0),
    "1955.040": ("s1955", "90", '1.1/2"', None, 0), "1955.377": ("s1955", "90", '2"', None, 0),
    # valvole
    "9.3983.01": ("durgo", "32", None, None, 0), "9.3983.02": ("durgo", "40", None, None, 0),
    "9.3983.03": ("durgo", "50", None, None, 0), "9.3983.04": ("durgo", "75", None, None, 0),
    "9.3983.05": ("durgo", "90", None, None, 0), "9.3983.06": ("durgo", "110", None, None, 0),
    "9.3983.07": ("durgo", "140", None, None, 0), "9.3983.50": ("durgop", "50", None, None, 0),
    "A.1500.01": ("glucu", "40", None, "bianco", 0), "A.1500.02": ("glucu", "40", None, "grigio", 0),
    "A.1500.03": ("glucu", None, None, "bianco", 0),             # Ø50 sul sito, «40-50» nel catalogo: Ø non usato
    "A.1500.05": ("glucu", "50", None, None, 0), "A.1510.01": ("gluba", None, None, "bianco", 0),
    # prolunghe Jolly: «002424 Ø 40 x 230 (1½”)»
    "8.2644.03": ("jolly", "32", '1.1/4"', "bianco", 0), "8.2444.03": ("jolly", "40", '1.1/2"', "bianco", 0),
    "8.2444.04": ("jolly", "40", '1.1/2"', "grigio", 0),
    "8.2624.03": ("jc", "32", '1.1/4"', "bianco", 0), "8.2424.07": ("jc", "40", '1.1/2"', "bianco", 0),
    "8.2424.08": ("jc", "40", '1.1/2"', "grigio", 0), "8.2428.01": ("jc", "40", '1.1/2"', "bianco", 0),
    "8.2631.01": ("jc1", "32", '1.1/4"', "bianco", 0), "8.2431.01": ("jc1", "40", '1.1/2"', "bianco", 0),
    "8.2457.01": ("jc2", "40", None, "bianco", 0),
}
PILETTE = {"b1745r", "b1745t", "b1945", "s1755", "s1955"}
COMP = {"sp1": "lavello a una vasca", "sp2": "lavello a due vasche", "sp3": "lavello a tre vasche",
        "nsp2": "lavello a due vasche", "sp2nt": "lavello a due vasche", "sp1nt": "lavello a una vasca",
        "bagno": "lavabo", "bagnont": "lavabo", "glucu": "lavello da cucina", "gluba": "lavabo e bidet"}


def _poll(t):
    t = t.split("-")[0].rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def integra(cod, at):
    if cod not in TAB:
        return at
    pag, d, att, col, en = TAB[cod]
    url = P[pag]

    def s(chiave, valore, num=None, unita=None, forza=False):
        if forza or chiave not in at:
            at[chiave] = F(valore, "sito", num, unita, url)

    if d:
        testo = d + " mm" + (" (foro di scarico)" if pag in PILETTE else "")
        s("diametro", testo, float(d.split("-")[0]), "mm")
    if att:
        s("attacco", att, _poll(att), '"', forza=(cod in ("1945.240", "1955.377")))   # «2» della descrizione = 2" del sito
    if col and "colore" not in at and "finitura" not in at:
        s("colore", col)
    if en:
        s("normativa", EN274)
    if pag in PILETTE:
        s("compatibilita", "lavelli inox, sintetici e ceramica")
    elif pag in COMP:
        s("compatibilita", COMP[pag])
    if pag in ("durgo", "durgop"):
        s("materiale", "ABS")
    if pag == "durgop":
        s("portata", "19,2 l/s (aria)", round(19.2 * 3.6, 2), "m³/h")
    return at
