# -*- coding: utf-8 -*-
"""Ambiguita' tra nome e attributi (richiesta dell'utente, 2026-11-23): ogni volta che un modulo di catalogo trova
un'ambiguita' (un numero senza unita', una sigla che puo' voler dire due cose, il catalogo che dice una cosa e il sito
un'altra, un'unita' presa per buona dalle sorelle...) la scrive per l'articolo, e l'articolo va ANCHE nella famiglia
«Ambiguità» (oltre al suo tipo, dove resta trovabile).

  * Il modulo del catalogo ha un dizionario  AMBIGUE = {cod_fornitore: ["testo dell'ambiguita'", ...]}  che `analizza`
    riempie (una frase per ambiguita': che cosa e' ambiguo e che cosa si e' fatto: «lasciato nel nome», «valore non
    inserito», «preso in mm come le sorelle»).
  * arricchisci.py le scrive nella tabella `ambiguita` (codice, testo); esporta.py / importa_risultati.py le portano con il
    catalogo; la pagina web le mostra sulla scheda e nel dettaglio dell'articolo.
  * La famiglia «Ambiguità» e' fatta con la tabella tipo_incerto (principale = false = l'articolo sta ANCHE li'): la rifanno
    `sincronizza` (chiamata da arricchisci.py, unisci_famiglie.py, importa_risultati.py). Non e' un tipo di prodotto: niente
    barretta rossa (segna_nuove.py la salta) e nessuna regola in famiglie_comuni.py.
"""

import re

FAMIGLIA = "Ambiguità"

# ---- regole comuni: cio' che e' RIMASTO nel nomeV2 (non e' diventato un attributo) e sembra una misura ------------------
N = r"\d+(?:[.,]\d+)?"
COMUNI = [
    ("misure", re.compile(r"(?<![\w.,/÷Ø-])(%s(?:\s?x\s?%s)+)(?!\s?(?:mm|cm|m|\"|°|')(?!\w)|[\w,./\"])" % (N, N), re.I),
     "Misure «%s» senza unita' (quale misura, in che unita'?): nessun attributo, lasciate nel nome"),
    ("lettera", re.compile(r"(?<!\w)((?:L|H|Sp|D)\.\s?%s(?:\s?[x/]\s?%s)*)(?!\s?(?:mm|cm|m)\b|[\w,.])" % (N, N), re.I),
     "«%s» senza unita': nessun attributo, lasciato nel nome"),
    ("diametro", re.compile(r"(Ø\s?[\w\"'./,÷x-]*\d[\w\"'./,÷x-]*)"),
     "«%s» rimasto nel nome: misura di che cosa (del pezzo, del tubo o dell'articolo a cui va)? Nessun attributo"),
    ("unita", re.compile(r"(?<![\w.,÷/x-])(%s(?:\s?(?:÷|/|-)\s?%s)?\s?(?:bar|mbar|kpa|°c|mm|cm|l/min|l/h|m³/h|kw|w|v|hz|nm)"
                         r"(?:\s?h2o)?)(?!\w)" % (N, N), re.I),
     "«%s» rimasto nel nome senza diventare un attributo: da controllare (che cosa misura? manca una regola?)"),
]
# una grandezza con il suo nome davanti non e' ambigua («profondita' 30 cm», «lunghezza di lavoro 100 mm», «Kv 3,9 m³/h»)
NOMINATA = re.compile(r"(?i)\b(?:lunghezza(?: di lavoro)?|altezza|spessore|profondit[aà]|larghezza|isolante|piastra|ancora|"
                      r"capillare|prolunga|kv|interasse|corsa|cavo|esagono|apertura|regolabile)\s*$")   # «regolabile 12 cm» (sifoni Ghidini)
# scala di manometri/termometri/idrometri: non c'e' un attributo «campo di misura» (proposto, non aggiunto)
SCALA = (r"^(?:mano|termo|idro|termomano)metro\b.*?(-?\d+(?:,\d+)?\s?÷\s?\+?\d+(?:,\d+)?\s?(?:bar|°C|m)\b)",
         "Scala «%s» dello strumento: non c'e' un attributo «campo di misura», lasciata nel nome")


def frasi(cod, nome, at, regole=(), salta=(), testi=None):
    """Le frasi di ambiguita' di un articolo: regole del catalogo + regole comuni sul nomeV2.
    regole: [(regex sul nomeV1, senza badare alle maiuscole | funzione(cod, nome, at) -> testo/True o None,
              frase con eventuale %s = gruppo 1 della regex o testo restituito dalla funzione)]
    salta:  nomi delle regole comuni da non usare per questo catalogo;
    testi:  {nome della regola comune: frase} per dire meglio, in quel catalogo, che cosa e' (es. il Ø dei ricambi Effebi).
    Una regola comune non ripete un testo gia' citato da una frase del catalogo."""
    from . import v2
    out = []
    nome = nome or ""
    for rx, frase in regole:
        if callable(rx):
            m = rx(cod, nome, at)
            if m:
                out.append(frase % m if "%s" in frase and isinstance(m, str) else frase)
            continue
        m = re.search(rx, nome, re.I)
        if m:
            out.append(frase % (m.group(1) if m.groups() else m.group(0)) if "%s" in frase else frase)
    n2 = v2.pulisci(nome, at)
    gia = " ".join(out).lower()
    for chiave, rx, frase in COMUNI:
        if chiave in salta:
            continue
        frase = (testi or {}).get(chiave, frase)
        for m in rx.finditer(n2):
            testo = m.group(1).strip().rstrip(",")
            if chiave == "unita" and (NOMINATA.search(n2[:m.start()]) or re.fullmatch(r"0\s?-\s?10\s?V", testo)):
                continue
            if "«%s" % testo.lower() in gia or testo.lower() in gia:
                continue
            out.append(frase % testo)
    return list(dict.fromkeys(out))


def registra(ambigue, cod, nome, at, regole=(), salta=(), testi=None):
    """Riempie il dizionario AMBIGUE del modulo per questo codice (o lo svuota se non ci sono ambiguita')."""
    ambigue.pop(cod, None)
    f = frasi(cod, nome, at, regole, salta, testi)
    if f:
        ambigue[cod] = f
    return f
NOTA = ("Articoli con un'ambiguita' tra nome e attributi (vedi il testo sulla scheda dell'articolo). L'articolo resta anche nel "
        "suo tipo. Non e' un tipo di prodotto: la scrive arricchimento/ambiguita.py.")
TABELLA = """CREATE TABLE IF NOT EXISTS ambiguita (
    codice text NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    testo  text NOT NULL,
    PRIMARY KEY (codice, testo));
CREATE TABLE IF NOT EXISTS tipo_incerto (
    codice      text    NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    famiglia_id integer NOT NULL REFERENCES famiglia(id) ON DELETE CASCADE,
    principale  boolean NOT NULL,
    PRIMARY KEY (codice, famiglia_id));"""


def scrivi(cur, catalogo, per_codice):
    """per_codice = {codice interno: [testi]}: riscrive le ambiguita' del catalogo e la famiglia «Ambiguità»."""
    cur.execute(TABELLA)
    cur.execute("delete from ambiguita where codice in (select codice from materiale where catalogo = %s)", (catalogo,))
    righe = [(c, t) for c, testi in per_codice.items() for t in dict.fromkeys(testi) if t and t.strip()]
    if righe:
        cur.executemany("insert into ambiguita (codice, testo) values (%s, %s) on conflict do nothing", righe)
    sincronizza(cur, catalogo)
    return len(righe)


def sincronizza(cur, catalogo=None):
    """Mette ANCHE nella famiglia «Ambiguità» gli articoli che hanno almeno un'ambiguita' (del catalogo, o di tutti)."""
    cur.execute(TABELLA)
    cur.execute("insert into famiglia (nome, note) values (%s, %s) on conflict (nome) do update set note = excluded.note "
                "returning id", (FAMIGLIA, NOTA))
    fid = cur.fetchone()[0]
    dove, p = (" and codice in (select codice from materiale where catalogo = %s)", [catalogo]) if catalogo else ("", [])
    cur.execute("delete from tipo_incerto where famiglia_id = %s" + dove, [fid] + p)
    cur.execute("insert into tipo_incerto (codice, famiglia_id, principale) select distinct codice, %s, false from ambiguita "
                "where true" + dove + " on conflict (codice, famiglia_id) do nothing", [fid] + p)
    cur.execute("update materiale set famiglia_id = null where famiglia_id = %s", (fid,))   # mai come famiglia principale
    cur.execute("select 1 from tipo_incerto where famiglia_id = %s limit 1", (fid,))
    if not cur.fetchone():
        cur.execute("delete from famiglia where id = %s", (fid,))


def per_codice(cur, codici):
    """{codice: [testi]} per la pagina web e l'esportazione (tabella assente = nessuna ambiguita')."""
    cur.execute("select to_regclass('ambiguita') is not null")
    if not cur.fetchone()[0] or not codici:
        return {}
    cur.execute("select codice, testo from ambiguita where codice = any(%s) order by codice, testo", (list(codici),))
    out = {}
    for c, t in cur.fetchall():
        out.setdefault(c, []).append(t)
    return out
