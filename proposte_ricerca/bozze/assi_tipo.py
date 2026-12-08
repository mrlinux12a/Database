"""Per ogni tipo: quali attributi fanno da TENDINA (cambiano tra le varianti dello stesso prodotto) e quali restano uguali
in tutto il prodotto (dato di gamma). Serve a capire a che cosa si riferisce un numero scritto da solo."""
import collections, os, sys
import psycopg2

PROGETTO = r"C:\Users\SAMSUNG\lavoro\flash_express\db_serio"
sys.path.insert(0, os.path.join(PROGETTO, "web"))
import prodotti

con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
cur = con.cursor()
tipi = sys.argv[1:]
for tipo in tipi:
    cur.execute("SELECT m.codice, m.cod_fornitore, m.catalogo, lower(coalesce(m.nomev2,'')) FROM materiale m JOIN famiglia f "
                "ON f.id = m.famiglia_id WHERE f.nome = %s", (tipo,))
    art = cur.fetchall()
    cur.execute("SELECT x.codice, x.chiave, x.valore FROM materiale_attributo x JOIN materiale m USING (codice) JOIN famiglia f "
                "ON f.id = m.famiglia_id WHERE f.nome = %s AND x.chiave <> 'ean'", (tipo,))
    at = collections.defaultdict(dict)
    for c, k, v in cur.fetchall():
        at[c][k] = v
    per_prod = collections.defaultdict(list)
    for c, forn, cat, v2 in art:
        per_prod[(cat, v2 or "#" + c)].append((c, forn, at.get(c, {})))
    asse = collections.Counter()       # prodotti in cui la chiave e' una tendina
    costante = collections.Counter()   # prodotti (2+ varianti) in cui la chiave c'e' ed e' uguale per tutte
    n_multi = 0
    for var in per_prod.values():
        if len(var) < 2:
            continue
        n_multi += 1
        for k in prodotti.assi(var):
            asse[k] += 1
        chiavi = set().union(*[set(a) for _, _, a in var])
        for k in chiavi:
            valori = {a.get(k) for _, _, a in var}
            if len(valori) == 1 and None not in valori:
                costante[k] += 1
    print("== %s: %d articoli, %d prodotti, %d con 2+ varianti" % (tipo, len(art), len(per_prod), n_multi))
    print("   tendina (asse):", ", ".join("%s %d" % kv for kv in asse.most_common(8)))
    print("   uguale in tutto il prodotto:", ", ".join("%s %d" % kv for kv in costante.most_common(8)))
