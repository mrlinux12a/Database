"""Esegue una query SQL scritta in un file e stampa le righe (separate da |)."""
import sys
import psycopg2

sql = open(sys.argv[1], encoding="utf-8").read()
con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
cur = con.cursor()
for parte in [s for s in sql.split(";\n") if s.strip()]:
    cur.execute(parte)
    if cur.description:
        print("#", " | ".join(d[0] for d in cur.description))
        for r in cur.fetchall():
            print(" | ".join("" if v is None else str(v) for v in r))
        print()
