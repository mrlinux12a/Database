"""Problema 3: con le parole del catalogo (testa del nomeV2) la RICERCA PER CATEGORIA (come la fa web/index.html:
dividiFrase + vicinanza sui nomi dei tipi) mostra il tipo dell'articolo? E la ricerca per nome (web/motore.py)?
Non scrive nulla. Uso: py -3.15 cat_vs_nome.py [--campione N]"""
import collections, hashlib, json, os, re, sys, time, unicodedata
import psycopg2

PROGETTO = r"C:\Users\SAMSUNG\lavoro\flash_express\db_serio"
sys.path.insert(0, os.path.join(PROGETTO, "web"))
sys.path.insert(0, PROGETTO)
os.chdir(PROGETTO)
import arricchimento  # noqa: F401
import motore

QUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(QUI, "famiglie.json"), encoding="utf-8"))
FAM = D["famiglie"]

STOP_RIC = {"a", "ad", "al", "alla", "alle", "con", "da", "dei", "del", "della", "delle", "di", "e", "il", "in", "la", "le",
            "lo", "per", "su", "un", "una", "uno"}


def norm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if not ("\u0300" <= c <= "\u036f")).lower()


def radice(w):
    if re.fullmatch(r"[^\W\d_]+", w) and ((len(w) >= 5 and w[-1] in "aeiou") or (len(w) == 4 and w.endswith("i"))):
        return w[:-1]
    return w


def parole_ricerca(q):
    tutte = [w for w in re.split(r"[\s/,]+", norm(q).replace("dritt", "diritt")) if w]
    tenute = [w for w in tutte if w not in STOP_RIC] if any(w not in STOP_RIC for w in tutte) else tutte
    return [radice(w) for w in tenute]


def tok(s):
    return [t for t in re.split(r"[^\w]+|_", norm(s)) if t]


def vicinanza(f, parole, qn):
    if not parole:
        return 0
    tn, tm, ta = tok(f["nome"]), tok(f.get("madre") or ""), tok(" ".join(f.get("alias") or []))
    p = 0
    for w in parole:
        s = -1
        for t in tn:
            s = max(s, 5 if (t == w or radice(t) == w) else 4 if t.startswith(w) else 1 if w in t else -1)
        for t in tm:
            s = max(s, 3 if t.startswith(w) else 1 if w in t else -1)
        for t in ta:
            s = max(s, 2 if t.startswith(w) else 0.5 if w in t else -1)
        if s < 0:
            return -1
        p += s
    nn = norm(f["nome"])
    if tn and tn[0].startswith(parole[0]):
        p += 2
    if qn and nn.startswith(qn):
        p += 3
    elif qn and qn in nn:
        p += 1
    return p


RX_MISURA = re.compile(r"\d|^[ø½¼¾]|^(mezz[oa]|pol|poll\w*|pollic\w*|quart[oi]|trequarti|ottav[oi]|dn|pn|diametro|maschio|femmina|"
                       r"bimaschio|bifemmina|mf|fm|ff|mm|m[/x-]?f|f[/x-]?f|m|f)$", re.I)


def dividi(q, base):
    w = q.split()
    nome = [x for x in w if not RX_MISURA.search(x)]
    for k in range(len(nome), 0, -1):
        tipo = " ".join(nome[:k])
        par, qn = parole_ricerca(tipo), norm(tipo)
        if par and any(vicinanza(f, par, qn) >= 0 for f in base):
            return tipo
    return " ".join(nome) or q


def schede(q):
    """I tipi mostrati dalla pagina delle categorie per la frase q, nell'ordine della pagina."""
    tipo = dividi(q, FAM)
    par, qn = parole_ricerca(tipo), norm(tipo).strip()
    lista = [f for f in FAM if all(w in norm(f["nome"] + (" " + f["madre"] if f.get("madre") else "")) + " " +
                                   norm(" ".join(f.get("alias") or [])) for w in par)]
    v = {f["id"]: vicinanza(f, par, qn) for f in lista}
    lista.sort(key=lambda f: (-v[f["id"]], -f["n"]))
    return tipo, lista


def testa(v2):
    t = re.split(r",", v2 or "")[0]
    t = re.sub(r"\([^)]*\)", " ", t)
    w = [x for x in t.split() if not RX_MISURA.search(x)][:4]
    return " ".join(w)


def main():
    campione = int(sys.argv[sys.argv.index("--campione") + 1]) if "--campione" in sys.argv else 0
    con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
    cur = con.cursor()
    cur.execute("SELECT m.codice, m.catalogo, coalesce(m.nomev2,''), m.famiglia_id, f.nome, f.madre FROM materiale m "
                "JOIN famiglia f ON f.id = m.famiglia_id WHERE f.nome <> 'Ambiguità'")
    righe = cur.fetchall()
    # un articolo per prodotto (catalogo + nomeV2)
    per_prod = {}
    for r in righe:
        per_prod.setdefault((r[1], r[2].lower()), r)
    prodotti = sorted(per_prod.values(), key=lambda r: hashlib.md5(r[0].encode()).hexdigest())
    if campione:
        prodotti = prodotti[:campione]
    t0 = time.time()
    ix = motore.Indice()
    ix.costruisci(cur)
    motore.INDICE = ix
    print("indice %.0f s, prodotti provati %d" % (time.time() - t0, len(prodotti)), flush=True)
    cur.execute("SELECT codice, famiglia_id FROM materiale")
    fam_di = dict(cur.fetchall())
    tot = collections.Counter()
    per_cat = collections.defaultdict(collections.Counter)
    esempi = collections.defaultdict(list)
    cache = {}
    for codice, cat, v2, fid, fnome, fmadre in prodotti:
        q = testa(v2)
        if not q:
            continue
        if q not in cache:
            tipo, lista = schede(q)
            ids = [f["id"] for f in lista]
            r = motore.cerca(q)
            primi = [ix.docs[d][0] for d, _ in r["docs"][:30]]
            fam_nome = collections.Counter(fam_di.get(c) for c in primi)
            cache[q] = (tipo, ids, fam_nome, len(lista))
        tipo, ids, fam_nome, nl = cache[q]
        pos = ids.index(fid) + 1 if fid in ids else 0
        cat_ok = 0 < pos <= 8
        nome_ok = fam_nome.get(fid, 0) > 0
        tot["n"] += 1
        per_cat[cat]["n"] += 1
        tot["cat_top8"] += cat_ok
        tot["cat_ovunque"] += pos > 0
        tot["nome_top30"] += nome_ok
        per_cat[cat]["cat_top8"] += cat_ok
        per_cat[cat]["nome_top30"] += nome_ok
        if not pos and nome_ok:
            tot["solo_nome"] += 1
            esempi["solo_nome"].append((cat, q, fnome, tipo, nl))
        if not pos and not nome_ok:
            tot["nessuno"] += 1
            esempi["nessuno"].append((cat, q, fnome, tipo, nl))
        if nl == 0:
            tot["zero_schede"] += 1
    n = tot["n"]
    print("prodotti %d | categoria: tipo giusto nelle prime 8 schede %.1f%%, tra le schede %.1f%% | nome: tipo giusto tra i primi 30 articoli %.1f%%"
          % (n, 100 * tot["cat_top8"] / n, 100 * tot["cat_ovunque"] / n, 100 * tot["nome_top30"] / n))
    print("trovati SOLO per nome: %d (%.1f%%) | da nessuna delle due: %d | frasi con zero schede: %d"
          % (tot["solo_nome"], 100 * tot["solo_nome"] / n, tot["nessuno"], tot["zero_schede"]))
    print("\nper catalogo: prodotti, categoria top8 %, nome top30 %")
    for cat, c in sorted(per_cat.items(), key=lambda x: -x[1]["n"]):
        print("  %-26s %5d  %5.1f%%  %5.1f%%" % (cat, c["n"], 100 * c["cat_top8"] / c["n"], 100 * c["nome_top30"] / c["n"]))
    for k in ("solo_nome", "nessuno"):
        print("\nEsempi %s (catalogo | parole del catalogo | tipo giusto | tipo letto dalla pagina | schede):" % k)
        visti = set()
        for e in esempi[k]:
            if e[1] in visti:
                continue
            visti.add(e[1])
            print("  ", " | ".join(str(x) for x in e))
            if len(visti) >= 40:
                break


if __name__ == "__main__":
    main()
