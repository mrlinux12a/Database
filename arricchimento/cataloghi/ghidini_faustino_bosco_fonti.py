# -*- coding: utf-8 -*-
"""Dati dalle pagine HTML di www.ghidini-sifoni.it/prodotto/… (WooCommerce, HTML servito dal server, lette il 2026-11-23 con
fonti/scrape_ghidini.py: sitemap pubblica, una pagina alla volta, pausa 0,7 s; nessun PDF). Origine `sito`, fonte = pagina.

Ogni pagina ha la TABELLA DEI CODICI «ART. | Descrizione | Misura | Conf | Pacco | Peso»: la colonna ART. e' il codice fornitore
del catalogo (con «●» / «○» dopo il codice degli articoli nero / bianco opaco, tolti). 393 codici su 394 sono in una tabella
(manca 2368114F, che non prende nulla). I dati si collegano CODICE PER CODICE (`ghidini_faustino_bosco_fonti_dati.CODICI`,
generato da fonti/genera_ghidini_dati.py).

Che cosa entra (solo dove la descrizione del catalogo non ha gia' quell'attributo; mai sovrascrivere il catalogo):
  attacco      dalla colonna «Misura»: «1” 1/4» -> 1.1/4", «F.1″ 1/2 x M.1″ 1/4» -> 1.1/2"F x 1.1/4"M, «1” 1/4 – 1”» (sifoni Tipo,
               adattabili) -> 1.1/4"-1". Non le misure con piu' pollici senza legenda (847, 848: «1” 1/4 1” 1/4 3/4” 19»).
  diametro     «D. 40», «D. 40/50» della colonna Misura (uno solo). Nei sifoni con piletta il «D. 80» e' la piletta
               («CON PILETTA … | 1” 1/2 D. 80»): testo «80 mm (piletta)»; nei sifoni senza piletta il Ø del tubo di uscita si
               prende dalla colonna Descrizione («TUBO DI USCITA IN PP D. 40») -> «40 mm (uscita)». 120/121 (condensa, «1″ D. 46»)
               non lo prendono: non si sa di che cosa sia.
  lunghezza    «cm. 25» della Misura (tubi, prolunghe, tubo pieghevole) e «TUBO DI USCITA cm. 25» della Descrizione (sifoni:
               «250 mm (tubo di uscita)»); «mm. 200» delle prolunghe/curve con un solo numero; «3 mt» della guaina.
  dimensioni   «mm. 65 x 120» (curve lisce), «mm. 30 x 48» (morsetti), «mm. 150 x 150» (flange), «cm. 25 x 18» (tubi a squadra),
               «BICCHIERE 100×60 mm.»: con l'unita' scritta. Non «100 X 100», «140 X 140», «500 X 500», «95-104» (senza unita').
  altezza      «H. 62 mm.», «H. 25 mm.», «H. 50 mm.» (prolunghe 821): solo con «mm.» scritto («D. 70 H. 70» della 623 no).
  materiale    1) la Descrizione della riga quando comincia con il nome dell'articolo («TUBO CON BATTENTE IN OTTONE CROMATO»,
               «GUARNIZIONE … IN PVC», «ROSONE IN PP», «COPERCHIO IN ABS CROMATO»); 2) per sifoni, pilette, pozzetti e colonne
               il testo della pagina «Sifone … in polipropilene / in PEHD / in ottone cromato» (primo materiale, prima della
               virgola; non «in ottone e plastica» delle pagine 389-395); 3) il tag «Materiali» della pagina: Ottone Cromato /
               Ottone Colorato -> ottone, Rame Cromato -> rame, Moplen, Acciaio (solo 1710 Vitone), Gomma (guarnizioni, non le
               Fasit). Il tag «Plastica» e' troppo generico: non si usa.
  finitura     tag Ottone Cromato / Rame Cromato -> cromato; categoria Nero Opaco / Bianco Opaco dei «Ottone Colorato».
  compatibilita «PER ART. 340», «PER SIFONE IN PP», «PER MOD. TIPO ART. 350»… della Descrizione della riga; il sottotitolo della
               pagina «Sifone per Lavabo», «Piletta per Lavello Inox», «… per Doccia / Vasca / Lavatrice».
Contraddizioni (valore NON inserito, scritto nelle AMBIGUE del modulo): vedi CONTRADDIZIONI qui sotto e i controlli automatici
in `integra` (attacco, Ø, lunghezza e materiale del catalogo diversi da quelli del sito).
Non usati: «Conf», «Pacco» (pezzi per scatola) e «Peso» (della scatola), «capacita' di scarico 30 L/minuto» della 363 Sole (non
e' un dato della tabella), le misure senza unita'.
"""
import re

from ..comuni import F, it
from .ghidini_faustino_bosco_fonti_dati import CODICI, PAGINE

# codice -> frase: catalogo e sito non dicono la stessa cosa (oltre ai controlli automatici di integra)
CONTRADDIZIONI = {
    "2355100": "Materiale: il catalogo dice «Griglia ottone cromata», la pagina 2355 del sito ha il tag «Acciaio»: tenuto il "
               "catalogo, nessun materiale dal sito",
    "2397363": "Materiale: il catalogo dice «ghiera in polipropilene», il sito «VITE E GHIERA IN POLICARBONATO» (e la pagina 363 "
               "Sole «ghiera di fissaggio in policarbonato»): materiale non inserito",
    "2397363SSC": "Materiale: il catalogo dice «ghiera in polipropilene», il sito «VITE E GHIERA IN POLICARBONATO»: materiale "
                  "non inserito",
    "2364S": "Compatibilita': il catalogo dice «art. 115/120/121», il sito «PER SIFONE LAVATRICE ART. 105/107/115»: nessuna "
             "compatibilita'",
    "2396SL": "Compatibilita': il catalogo dice «per Slimmy», il sito «PER ART. 4203»: tenuto il catalogo (Slimmy puo' essere "
              "il nome dell'art. 4203, non scritto sul sito)",
    "2396C4050": "Nome: il catalogo dice «Curva in PP Ø40/50», il sito «CODOLO CURVO 40/50»: lasciato il nome del catalogo",
    "2395370": "Nome: il catalogo dice «Sifone interno con O-ring», il sito «BICCHIERE INTERNO PER ART. 370 CON GUARNIZIONI»: "
               "lasciato il nome del catalogo",
    "2395CAN": "Nome: il catalogo dice «Filtro e sifone per canalina doccia», il sito «CONFEZIONE VASCHETTA + FILTRO»: lasciato "
               "il nome del catalogo",
    "560114": "Materiale: la pagina 560 Tubolare dice «Sifone a tubo in acciaio cromato», ma ha il tag «Ottone Cromato»: "
              "materiale non inserito",
    "56011425": "Materiale: la pagina 560 Tubolare dice «Sifone a tubo in acciaio cromato», ma ha il tag «Ottone Cromato»: "
                "materiale non inserito",
    "200170": "Compatibilita': il catalogo dice «art. 360-365-623», il sito «PER ART. 360/365/369/622» (622 refuso?): tenuto "
              "il catalogo",
}
NO_MATERIALE = {"2355100", "2397363", "2397363SSC", "560114", "56011425", "2360A"}   # 2360A: tag «Acciaio», riga «PIASTRA ABS»
NO_DIAMETRO = {"120", "121"}
NO_COMPAT = {"2364S"}

NOMI_ARTICOLO = ("TUBO", "GUARNIZIONE", "ROSONE", "PROLUNGA", "MANICOTTO", "CODOLO", "RACCORDO", "CURVA", "RIDUZIONE", "TAPPO",
                 "GHIERA", "DADO", "FLANGIA", "CESTELLO", "GRIGLIA", "COPERCHIO", "PIPEFLEX", "MORSETTO", "PIASTRA", "VITE",
                 "VITONE", "GUAINA", "BICCHIERE")
MAT_RIGA = [("PEHD", "PEHD"), ("PP", "polipropilene"), ("PVC", "PVC"), ("ABS", "ABS"), ("MOPLEN", "Moplen"),
            ("OTTONE", "ottone"), ("RAME", "rame"), ("GOMMA", "gomma"), ("POLICARBONATO", "policarbonato"),
            ("PLASTICA", "plastica"), ("ACCIAIO INOX", "acciaio inox")]
MAT_PAGINA = [("polipropilene", "polipropilene"), ("PEHD", "PEHD"), ("ottone", "ottone"), ("acciaio", "acciaio")]
TAG = {"Ottone Cromato": ("ottone", "cromato"), "Ottone Colorato": ("ottone", None), "Rame Cromato": ("rame", "cromato"),
       "Moplen": ("Moplen", None)}

POLL = r"(\d)\s?[″”\"]\s?(\d/\d)?"
_POLL1 = r"(\d/\d|\d)\s?[″”\"](?:\s?(\d/\d))?"


def _poll(intero, fraz):
    if "/" in intero:                       # «3/4″»
        a, b = intero.split("/")
        return intero + '"', int(a) / int(b)
    if fraz:
        a, b = fraz.split("/")
        return "%s.%s\"" % (intero, fraz), int(intero) + int(a) / int(b)
    return intero + '"', float(intero)


def attacco(misura):
    """(testo, num) o None"""
    m = re.fullmatch(r"\s*F\.\s?%s\s*x\s*M\.\s?%s.*" % (_POLL1, _POLL1), misura)
    if m:
        a, n = _poll(m.group(1), m.group(2))
        b, _ = _poll(m.group(3), m.group(4))
        return a + "F x " + b + "M", n, "femmina/maschio"
    poll = re.findall(_POLL1, misura)
    if len(poll) == 2 and re.search(r"[″”]\s?(?:\d/\d)?\s*[–-]\s*\d", misura):
        a, n = _poll(*poll[0])
        b, _ = _poll(*poll[1])
        return a + "-" + b, n, None
    if len(poll) == 1:
        a, n = _poll(*poll[0])
        return a, n, None
    return None


def _num(t):
    return float(t.replace(",", "."))


def integra(cod, nome, at, amb):
    """Aggiunge i dati del sito per il codice; `amb` = lista delle frasi di ambiguita' dell'articolo (si allunga)."""
    if cod not in CODICI:
        return at
    url, riga, mis = CODICI[cod]
    titolo, sotto, testo, tag, cat = PAGINE[url]
    if cod in CONTRADDIZIONI:
        amb.append(CONTRADDIZIONI[cod])

    def s(chiave, valore, num=None, unita=None):
        if chiave not in at:
            at[chiave] = F(valore, "sito", num, unita, url)

    sifone = re.match(r"(?i)sifone", nome) is not None
    # attacco
    a = attacco(mis) if not re.search(r"\d[″”]\s?(?:\d/\d)?\s+\d[″”]", mis) else None
    if a:
        if "attacco" in at:
            if at["attacco"]["num"] is not None and abs(at["attacco"]["num"] - a[1]) > 0.01:
                amb.append("Attacco: il catalogo dice %s, il sito %s («%s»): tenuto il catalogo"
                           % (at["attacco"]["valore"], a[0], mis))
        else:
            s("attacco", a[0], a[1], '"')
            if a[2]:
                s("maschio_femmina", a[2])
    # diametro
    dd = re.findall(r"D\.\s?(\d+(?:[/-]\d+)?)(?![\d×x])", mis)
    du = re.search(r"(?:USCITA|IN USCITA)[^,|]*?D\.\s?(\d+(?:/\d+)?)", riga)
    if cod not in NO_DIAMETRO:
        d, nota = None, ""
        if sifone and du:
            d, nota = du.group(1), " (uscita)"
        elif sifone and len(dd) == 1 and re.search(r"(?i)\bpilett", riga + " " + nome):
            d, nota = dd[0], " (piletta)"
        elif len(dd) == 1:
            d = dd[0]
        elif len(dd) == 2 and dd[0] == dd[1]:
            d = dd[0]
        if d:
            n = _num(re.split(r"[/-]", d)[0])
            if "diametro" in at:
                n0 = at["diametro"]["num"]
                if n0 is not None and abs(n0 - n) > 0.01 and "(" not in at["diametro"]["valore"] and not nota:
                    amb.append("Ø: il catalogo dice %s, il sito «D. %s»: tenuto il catalogo" % (at["diametro"]["valore"], d))
            else:
                s("diametro", d + " mm" + nota, n, "mm")
    # lunghezza
    lung = None
    m = re.search(r"TUBO DI USCITA(?: IN \w+)?(?: D\.\s?\d+)?\s+cm\.\s?(\d+)", riga)
    if m:
        lung = (float(m.group(1)) * 10, " (tubo di uscita)")
    elif not sifone:
        m = re.fullmatch(r"(?:.*\s)?cm\.\s?(\d+(?:,\d+)?)", mis.strip())
        m2 = re.search(r"\bmm\.\s?(\d+)\b(?!\s?[x×X])", mis)
        m3 = re.fullmatch(r"(\d+)\s?mt", mis.strip())
        if m:
            lung = (_num(m.group(1)) * 10, "")
        elif m2 and re.match(r"(?i)(prolunga|curva|vitone)", nome):
            lung = (float(m2.group(1)), "")
        elif m3:
            lung = (float(m3.group(1)) * 1000, "")
    if lung:
        v, nota = lung
        if "lunghezza" in at:
            if at["lunghezza"]["num"] is not None and abs(at["lunghezza"]["num"] - v) > 0.01:
                amb.append("Lunghezza: il catalogo dice %s, il sito %s mm: tenuto il catalogo" % (at["lunghezza"]["valore"], it(v)))
        else:
            testo_l = ("%s m" % it(v / 1000)) if v >= 1000 else "%s mm" % it(v)
            s("lunghezza", testo_l + nota, v, "mm")
    # dimensioni
    m = re.search(r"\b(mm|cm)\.\s?(\d+(?:,\d+)?)\s?[x×X]\s?(\d+(?:,\d+)?)", mis) or \
        re.search(r"BICCHIERE (\d+)×(\d+) (mm)", riga)
    if m and "dimensioni" not in at:
        if m.re.pattern.startswith("BICCHIERE"):
            s("dimensioni", "%s x %s mm (bicchiere)" % (m.group(1), m.group(2)))
        else:
            s("dimensioni", "%s x %s %s" % (m.group(2), m.group(3), m.group(1)))
    # altezza
    m = re.search(r"H\.\s?(\d+(?:[.,]\d+)?)\s?mm", mis + " " + (riga if re.match(r"PROLUNGA", riga) else ""))
    if m:
        s("altezza", m.group(1).replace(".", ",") + " mm", _num(m.group(1)), "mm")
    # materiale e finitura
    # tubo di uscita dei sifoni: catalogo «T/pp» / «t/ottone» contro sito «TUBO DI USCITA IN OTTONE / IN PP»
    m1 = re.search(r"\btubo di uscita in (ottone|polipropilene)\b", nome)
    m2 = re.search(r"TUBO DI USCITA IN (OTTONE|PP)\b", riga)
    if m1 and m2 and {"ottone": "OTTONE", "polipropilene": "PP"}[m1.group(1)] != m2.group(1):
        amb.append("Tubo di uscita: il catalogo dice «in %s», il sito «%s»: lasciato il nome del catalogo"
                   % (m1.group(1), m2.group(0)))
    if cod not in NO_MATERIALE:
        mat = fin = None
        debole = False                        # materiale dal solo tag della pagina: non basta per dire «contraddizione»
        primo = riga.split(" ")[0]
        if primo in NOMI_ARTICOLO and nome.split(" ")[0].upper().rstrip("EI") == primo.rstrip("EI"):   # riga = l'articolo
            testa = re.split(r" CON ", riga)[0]                   # non «CODOLO PEHD CON DADO IN OTTONE»
            m = re.search(r"\bIN (%s)\b(?: (CROMATO|NERO OPACO|BIANCO OPACO))?" % "|".join(k for k, _ in MAT_RIGA), testa)
            if m:
                mat = dict(MAT_RIGA)[m.group(1)]
                fin = (m.group(2) or "").lower() or None
        if not mat and re.match(r"(?i)(sifone|piletta|pilettone|pozzetto|colonna)", nome):
            m = re.match(r"(?i)[^,]*?\bin (polipropilene|PEHD|ottone|acciaio)\b(?! e )( cromato| colorato)?", sotto) or \
                re.match(r"(?i)[^,]*?\bin (polipropilene|PEHD|ottone|acciaio)\b(?! e )( cromato| colorato)?", testo)
            if m and not re.search(r"(?i)\bin ottone e plastica", sotto + testo):
                mat = dict(MAT_PAGINA)[m.group(1)]
        if not mat:
            debole = True
            for t in tag:
                if t in TAG:
                    mat, fin = TAG[t][0], fin or TAG[t][1]
                    break
                if t == "Acciaio" and cod == "1710":
                    mat = "acciaio"
                if t == "Gomma" and re.match(r"(?i)guarnizion", nome) and "fasit" not in (nome + riga).lower():
                    mat = "gomma"
        if fin is None:
            fin = next((TAG[t][1] for t in tag if t in TAG and TAG[t][1]), None)
            if "Ottone Colorato" in tag:
                fin = next((c.lower() for c in cat if c in ("Nero Opaco", "Bianco Opaco")), fin)
        if mat:
            if "materiale" in at:
                m0 = at["materiale"]["valore"].lower()
                if not debole and m0 not in mat.lower() and mat.lower() not in m0 and \
                        not (m0 == "polipropilene" and mat == "plastica"):
                    amb.append("Materiale: il catalogo dice %s, il sito %s: tenuto il catalogo" % (at["materiale"]["valore"], mat))
            else:
                s("materiale", mat)
        if fin and "finitura" not in at and "colore" not in at:
            s("finitura", fin)
    # compatibilita'
    if "compatibilita" not in at and cod not in NO_COMPAT:
        m = re.search(r"\bPER ((?:MOD\. [\w ]+? )?ART\. [\dA-Z/ ]+?|SIFONE (?:IN )?(?:PP|OTTONE|LAVATRICE|LAVELLO|CONDENSA)|"
                      r"SIFONI MOD\. [A-Z/ ]+|PILETTA VASCA|DOCCE CON FORO D\. \d+|CANALINA DOCCIA|VASO|PIASTRA INOX|"
                      r"PILETTONE PAVIMENTO)(?=\s*(?:$|,|\(| IN | CON |\|)| DA )", riga)
        if m:
            c = m.group(1).strip().lower().replace("mod. ", "modello ").replace("art.", "art.")
            c = re.sub(r"modello ([a-z/ ]+?)(?= art\.|$)", lambda x: "modello " + x.group(1).title(), c)
            c = re.sub(r"\bpp\b", "PP", c)
            s("compatibilita", c)
        else:
            m = re.search(r"\bper (Lavabo/Bidet|Lavabo|Bidet|Lavello Inox|Lavello|Lavelli|Doccia|Docce|Vasca|Lavatrice|"
                          r"Lavatoi|Pavimento)\b", sotto or titolo)
            if m:
                s("compatibilita", m.group(1).lower())
    return at
