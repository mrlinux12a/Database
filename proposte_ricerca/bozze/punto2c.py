"""Casi «colla» e «rubinetto a sfera»: dove sta oggi la scheda giusta e che tipi trova la ricerca per nome."""
import time
import psycopg2
import cat_vs_nome as c
import motore


def main():
    con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
    t0 = time.time()
    ix = motore.Indice()
    ix.costruisci(con.cursor())
    motore.INDICE = ix
    print("indice %.0f s" % (time.time() - t0), flush=True)
    nomi = {f["id"]: f["nome"] for f in c.FAM}
    for q in ["colla", "rubinetto a sfera", "adesivo", "o-ring"]:
        tipo, oggi = c.schede(q)
        par = c.parole_ricerca(q)
        print("\n=== «%s»: oggi %d schede" % (q, len(oggi)))
        for i, f in enumerate(oggi, 1):
            toks = c.tok(f["nome"]) + c.tok(f.get("madre") or "") + c.tok(" ".join(f.get("alias") or []))
            if all(any(t == w or c.radice(t) == w for t in toks) for w in par):
                print("   parola intera al posto %d: %s (madre %s, alias %s)" % (i, f["nome"], f.get("madre"), f.get("alias")))
        r = motore.cerca(q)
        print("   ricerca per nome, primi tipi: %s" % " | ".join(
            "%s (%d)" % (nomi.get(t["id"], t["id"]), t["np"]) for t in motore.ordina_tipi(r)[:6]))
        print("   capito: %s  tolte: %s" % (r.get("condizioni"), r.get("tolte")))
    fam = [f for f in c.FAM if any(x in c.norm(f["nome"] + " " + " ".join(f.get("alias") or [])) for x in ("adesiv", "colla ", "colle", "sigillant", "mastice"))]
    print("\nfamiglie con adesivo/colla/sigillante/mastice:", [(f["nome"], f["n"], f.get("alias")) for f in fam])


if __name__ == "__main__":
    main()
