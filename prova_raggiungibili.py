# -*- coding: utf-8 -*-
"""Prova della RICERCA PER NOME su OGNI articolo: lo si trova scrivendo quello che scriverebbe una persona? Non scrive nulla.

Per ogni articolo si scrivono quattro frasi e si guarda se l'articolo esce e in che posizione:
  codice    il codice fornitore (00549922, 549922 senza zeri)                       -> deve essere il primo
  nome      il nomeV2 + le misure dell'articolo scritte come nel catalogo            -> «Valvola a sfera 1/2" femmina/femmina»
  parlato   il tipo di prodotto detto in breve + le misure scritte come si dicono     -> «valvola a sfera mezzo pollice ff»
            (pollici: 1/2, 1/2", mezzo pollice, G1/2, 1/2 pp, 1/2 poll, 5/4, sei quarti, 0,5 pollici; Ø: 20, d20, Ø20,
            20 mm, fi 20; maschio/femmina: ff, f/f, fxf, femmina femmina, mxf, bimaschio, fem…)
            la grafia si sceglie a caso ma sempre uguale per lo stesso codice (la prova si ripete uguale)
  nomev1    il nomeV1 intero                                                         -> deve essere tra i primi
  errori    la frase «parlato» con UN ERRORE DI BATTITURA IN OGNI PAROLA di almeno 4 lettere (lettera mancante, doppia,
            scambiata con la vicina o sostituita da un tasto vicino; mai la prima lettera): «manicoto tre quati femina»
Posizione = la migliore possibile tra gli articoli con lo stesso punteggio (a pari punteggio l'ordine e' alfabetico).
«con i filtri» = quanti risultati restano scegliendo nei filtri i valori di attributo dell'articolo: e' il modo di arrivarci
quando la frase da sola non basta (tanti articoli uguali tranne una misura che non si e' scritta).

  py -3.15 prova_raggiungibili.py                     tutti gli articoli (qualche minuto)
  py -3.15 prova_raggiungibili.py --campione 3000     un campione (sempre lo stesso)
  py -3.15 prova_raggiungibili.py --catalogo Caleffi  un catalogo
  py -3.15 prova_raggiungibili.py --elenco persi.txt  scrive gli articoli non trovati / lontani, con le frasi usate
"""
import argparse
import collections
import hashlib
import os
import re
import sys
import time

import psycopg2

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "web"))
sys.path.insert(0, QUI)
import arricchimento  # noqa: E402,F401  (legge .env)
import motore  # noqa: E402

CHIAVI_MISURA = ("attacco", "diametro", "dn", "pn", "maschio_femmina", "vie", "tensione", "pressione")


def scelta(codice, sale, opzioni):
    h = int(hashlib.md5((codice + "|" + sale).encode("utf-8")).hexdigest()[:8], 16)
    return opzioni[h % len(opzioni)]


# come si dicono i pollici (2026-11-30: anche «1/2 pp», «1/2 poll», «1/2''», 5/4 e 6/4, «cinque quarti», decimali)
DETTI = {"1/2": ["1/2", '1/2"', "mezzo pollice", "mezzo", "G1/2", "1/2 pp", "1/2 poll", "1/2''", "un mezzo", "0,5 pollici"],
         "3/4": ["3/4", '3/4"', "tre quarti", "trequarti", "3/4 pp", "3/4 poll", "0,75 pollici"],
         "1": ['1"', "1 pollice", "un pollice", "1 poll", "1''"],
         "1.1/4": ["1.1/4", "1 1/4", '1"1/4', "11/4", "pollice e un quarto", "5/4", "cinque quarti", "1 1/4poll", "1,25 pollici"],
         "1.1/2": ["1.1/2", "1 1/2", "1-1/2", "11/2", "pollice e mezzo", "6/4", "sei quarti", "1,5 pollici"],
         "2": ['2"', "2 pollici", "due pollici", "2 poll"],
         "3/8": ["3/8", '3/8"', "tre ottavi", "3/8 pp"], "1/4": ["1/4", '1/4"', "un quarto"],
         "2.1/2": ["2.1/2", "2 1/2", "due e mezzo", "2 pollici e mezzo"]}
SESSO_DETTO = {"femmina/femmina": ["ff", "f/f", "femmina femmina", "femmina", "fxf", "f-f", "doppia femmina"],
               "maschio/femmina": ["mf", "m/f", "maschio femmina", "mxf", "m-f"],
               "femmina/maschio": ["mf", "f/m", "maschio femmina", "fxm"],
               "maschio/maschio": ["mm", "m/m", "maschio maschio", "maschio", "mxm", "bimaschio"],
               "femmina": ["femmina", "f", "fem"], "maschio": ["maschio", "m", "masc"]}


def pollici_detti(codice, valore, i):
    """'1/2" F' -> «mezzo pollice f» (una grafia a caso, sempre uguale per lo stesso codice)."""
    out = []
    for j, (intero, fraz, sx) in enumerate(re.findall(r'(?:(\d)\.)?(\d+/\d+|\d+)"\s*([MF](?:/[MF])?)?', valore)):
        k = (intero + "." + fraz) if intero else fraz
        out.append(scelta(codice, "p%d%d" % (i, j), DETTI.get(k, [k + '"', k + " pollici"])))
        if sx:
            out.append(scelta(codice, "s%d%d" % (i, j), [sx.lower(), sx.lower().replace("/", "")]))
    return out


def frase_parlata(codice, nome_tipo, v2, attr):
    """Il tipo in breve + le misure come si dicono. Tipo: la madre o il nome della famiglia senza parentesi (prima parte
    dei nomi con «/»); se la famiglia non c'e', le prime parole del nomeV2."""
    tipo = nome_tipo or ""
    tipo = re.sub(r"\([^)]*\)", " ", tipo)
    if "/" in tipo:
        parti = [p.strip() for p in tipo.split("/")]
        tipo = scelta(codice, "tipo", [parti[0] + " " + " ".join(parti[-1].split()[1:]), parti[-1]])
    if not tipo.strip():
        tipo = " ".join(v2.split()[:3])
    pezzi = [tipo.lower()]
    a = dict(attr)
    if "attacco" in a and '"' in a["attacco"]:
        pezzi += pollici_detti(codice, a["attacco"], 0)
    elif "diametro" in a and '"' in a["diametro"]:
        pezzi += pollici_detti(codice, a["diametro"], 1)
    elif "diametro" in a:
        n = re.findall(r"\d+(?:,\d+)?", a["diametro"])
        if n:
            pezzi.append(scelta(codice, "d", [n[0], "d" + n[0], "Ø" + n[0], n[0] + " mm", "diametro " + n[0], "fi " + n[0]]))
    if "dn" in a:
        n = re.findall(r"\d+", a["dn"])
        if n:
            pezzi.append(scelta(codice, "dn", ["dn" + n[0], "dn " + n[0], "DN" + n[0]]))
    if "maschio_femmina" in a and not any(x in ("m", "f", "mf", "ff", "mm", "f/f", "m/f", "m/m", "f/m") for x in pezzi):
        pezzi.append(scelta(codice, "sx", SESSO_DETTO.get(a["maschio_femmina"], [a["maschio_femmina"]])))
    if "vie" in a:
        n = re.findall(r"\d+", a["vie"])
        if n:
            pezzi.append(scelta(codice, "vie", [n[0] + " vie", {"2": "due", "3": "tre", "4": "quattro"}.get(n[0], n[0]) + " vie"]))
    return " ".join(pezzi)


VICINI = {"a": "sqz", "b": "vn", "c": "xv", "d": "sf", "e": "wr", "f": "dg", "g": "fh", "h": "gj", "i": "uo", "l": "ko",
          "m": "n", "n": "bm", "o": "ip", "p": "o", "q": "w", "r": "et", "s": "ad", "t": "ry", "u": "yi", "v": "cb", "z": "xa"}


def sbaglia(codice, frase):
    """Un errore di battitura in ogni parola di sole lettere lunga almeno 4 (sempre lo stesso per lo stesso codice)."""
    out = []
    for j, w in enumerate(frase.split()):
        if len(w) < 4 or not w.isalpha():
            out.append(w)
            continue
        h = int(hashlib.md5((codice + "|e%d" % j).encode("utf-8")).hexdigest()[:8], 16)
        i = 1 + h % (len(w) - 1)                         # mai la prima lettera
        tipo = (h >> 8) % 4
        doppie = [k for k in range(1, len(w)) if w[k] == w[k - 1]]
        if tipo == 0:                                    # lettera mancante (o doppia scritta singola: manicoto)
            k = doppie[0] if doppie else i
            w = w[:k] + w[k + 1:]
        elif tipo == 1:                                  # lettera doppia
            w = w[:i] + w[i] + w[i:]
        elif tipo == 2 and i < len(w) - 1:               # due lettere scambiate
            w = w[:i] + w[i + 1] + w[i] + w[i + 2:]
        else:                                            # tasto vicino
            c = w[i].lower()
            w = w[:i] + (VICINI.get(c, "e")[h % len(VICINI.get(c, "e"))]) + w[i + 1:]
        out.append(w)
    return " ".join(out)


def frase_nome(v2, attr):
    a = dict(attr)
    pezzi = [v2]
    for k in ("attacco", "diametro", "dn", "maschio_femmina", "vie"):
        if k in a:
            pezzi.append(a[k])
    return " ".join(pezzi)


def posizione(risultato, doc):
    """(posizione migliore a pari punteggio, quanti hanno lo stesso punteggio) o (None, 0) se non c'e'."""
    s = None
    for d, x in risultato["docs"]:
        if d == doc:
            s = x
            break
    if s is None:
        return None, 0
    sopra = sum(1 for _, x in risultato["docs"] if x > s + 1e-9)
    pari = sum(1 for _, x in risultato["docs"] if abs(x - s) <= 1e-9)
    return sopra + 1, pari


def con_filtri(risultato, ix, attr_di, doc):
    """Quanti risultati hanno TUTTI i valori di attributo dell'articolo (i filtri che si sceglierebbero)."""
    mio = set(attr_di.get(ix.docs[doc][0], ()))
    if not mio:
        return len(risultato["docs"])
    return sum(1 for d, _ in risultato["docs"] if mio <= set(attr_di.get(ix.docs[d][0], ())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campione", type=int, default=0)
    ap.add_argument("--catalogo", default="")
    ap.add_argument("--elenco", default="")
    a = ap.parse_args()
    cur = psycopg2.connect(dbname=os.environ.get("PGDATABASE", "db_serio_finale"), user=os.environ.get("PGUSER", "postgres"),
                           host=os.environ.get("PGHOST", "localhost"), password=os.environ.get("PGPASSWORD") or None).cursor()
    t0 = time.time()
    ix = motore.Indice()
    ix.costruisci(cur)
    motore.INDICE = ix
    print("Indice costruito in %.1f s" % (time.time() - t0), flush=True)
    cur.execute("SELECT m.codice, m.cod_fornitore, m.catalogo, coalesce(m.nomev1, ''), coalesce(m.nomev2, ''), "
                "coalesce(f.madre, f.nome, '') FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id")
    righe = cur.fetchall()
    cur.execute("SELECT codice, chiave, valore FROM materiale_attributo WHERE chiave <> 'ean'")
    attr_di = collections.defaultdict(list)
    for codice, chiave, valore in cur.fetchall():
        attr_di[codice].append((chiave, valore))
    if a.catalogo:
        righe = [r for r in righe if r[2] == a.catalogo]
    if a.campione and a.campione < len(righe):
        righe = sorted(righe, key=lambda r: hashlib.md5(r[0].encode()).hexdigest())[:a.campione]
    print("Articoli provati:", len(righe), flush=True)

    PROVE = ("codice", "nome", "parlato", "errori", "nomev1")
    tot = {p: collections.Counter() for p in PROVE}
    per_cat = collections.defaultdict(lambda: collections.Counter())
    persi = []
    t1 = time.time()
    for n, (codice, forn, cat, v1, v2, tipo) in enumerate(righe):
        doc = ix.doc_di[codice]
        attr = [(k, v) for k, v in attr_di.get(codice, ()) if k in CHIAVI_MISURA]
        frasi = {"codice": forn, "nome": frase_nome(v2 or v1, attr), "parlato": frase_parlata(codice, tipo, v2 or v1, attr),
                 "nomev1": v1}
        frasi["errori"] = sbaglia(codice, frasi["parlato"])
        for p in PROVE:
            q = frasi[p]
            if not q.strip():
                continue
            r = motore.cerca(q)
            pos, pari = posizione(r, doc)
            c = tot[p]
            c["n"] += 1
            if pos is None:
                c["persi"] += 1
                per_cat[cat][p + " persi"] += 1
                persi.append((p, cat, forn, v1, q, len(r["docs"]), [x["etichetta"] for x in r["condizioni"]], r["tolte"]))
                continue
            c["trovati"] += 1
            c["primo"] += pos == 1
            c["top10"] += pos <= 10
            c["top50"] += pos <= 50
            if p in ("parlato", "errori"):
                nf = con_filtri(r, ix, attr_di, doc)
                c["filtri<=10"] += nf <= 10
                if p == "parlato" and pos > 50 and nf > 10:
                    persi.append(("parlato lontano", cat, forn, v1, q, len(r["docs"]), [x["etichetta"] for x in r["condizioni"]],
                                  "posizione %d, %d con i filtri" % (pos, nf)))
            per_cat[cat][p + " top10"] += pos <= 10
        per_cat[cat]["n"] += 1
        if n and n % 5000 == 0:
            print("  %d articoli, %.0f s" % (n, time.time() - t1), flush=True)
    print("Prove fatte in %.0f s\n" % (time.time() - t1))
    print("%-9s %8s %9s %9s %9s %9s %12s" % ("frase", "articoli", "trovati", "primo", "primi 10", "primi 50", "con filtri≤10"))
    for p in PROVE:
        c = tot[p]
        if not c["n"]:
            continue
        pc = lambda k: "%6.1f%%" % (100.0 * c[k] / c["n"])
        print("%-9s %8d %9s %9s %9s %9s %12s" % (p, c["n"], pc("trovati"), pc("primo"), pc("top10"), pc("top50"),
                                                pc("filtri<=10") if p in ("parlato", "errori") else ""))
    print("\nPer catalogo (parlato: trovati nei primi 10 / persi):")
    for cat in sorted(per_cat):
        c = per_cat[cat]
        print("  %-28s %6d   parlato top10 %5.1f%%  persi %d   nome top10 %5.1f%%   codice persi %d" % (
            cat, c["n"], 100.0 * c["parlato top10"] / c["n"], c["parlato persi"], 100.0 * c["nome top10"] / c["n"],
            c["codice persi"]))
    if a.elenco:
        with open(a.elenco, "w", encoding="utf-8") as f:
            for p, cat, forn, v1, q, n, capito, tolte in persi:
                f.write("%s | %s | %s | %s\n    frase: %s\n    risultati: %d  capito: %s  %s\n" % (p, cat, forn, v1, q, n, capito, tolte))
        print("\nElenco scritto in", a.elenco, "(%d righe)" % len(persi))


if __name__ == "__main__":
    main()
