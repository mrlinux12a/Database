import json, os, sys, urllib.parse, urllib.request
import psycopg2

con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
cur = con.cursor()
madre = sys.argv[1] if len(sys.argv) > 1 else "Tee"
testo = sys.argv[2] if len(sys.argv) > 2 else "16"
cur.execute("SELECT id, nome, (SELECT count(*) FROM materiale m WHERE m.famiglia_id = f.id) FROM famiglia f WHERE madre = %s ORDER BY 3 DESC", (madre,))
fam = cur.fetchall()
for fid, nome, n in fam:
    print(fid, n, nome)
ids = ",".join(str(f[0]) for f in fam)
u = "http://127.0.0.1:8001/api/filtri_tipo?" + urllib.parse.urlencode({"famiglie": ids, "testo": testo})
r = json.load(urllib.request.urlopen(u, timeout=60))
print("\nparole:", r["parole"])
nomi = {str(f[0]): f[1] for f in fam}
for fid, info in r["per"].items():
    print("\n==", nomi.get(fid), "| n =", info["n"], "/", info["totale"], "| testo nel nome:", info["testo"], "| mancano:", info["mancano"])
    for f in info["filtri"]:
        print("   filtro", f["chiave"], "<-", f["testo"], ":", f["valori"][:8], "..." if len(f["valori"]) > 8 else "")
