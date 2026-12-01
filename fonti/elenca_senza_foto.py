# -*- coding: utf-8 -*-
"""Elenca gli articoli SENZA foto (come la pagina web: menu «Foto» -> senza foto), catalogo per catalogo.

Scrive fonti/senza_foto/<catalogo>.csv (codice;cod_fornitore;descrizione;linea;serie;nomev1;famiglia) e stampa i totali.
Uso:  py -3.15 fonti/elenca_senza_foto.py ["Catalogo"] [--bassa]   (--bassa: anche quelli con la foto di qualita' bassa)
Non scrive nel database.
"""
import csv
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(QUI)
sys.path.insert(0, os.path.join(PROG, "web"))
sys.path.insert(0, PROG)
import server  # noqa: E402
from psycopg2 import pool  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
BASSA = "--bassa" in sys.argv
server.POOL = pool.SimpleConnectionPool(1, 2)
OUT = os.path.join(QUI, "senza_foto")
os.makedirs(OUT, exist_ok=True)


def esegui(cur):
    cur.execute("SELECT m.catalogo, m.codice, m.cod_fornitore, m.descrizione, m.linea, m.serie, m.nomev1, f.nome "
                "FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id ORDER BY m.catalogo, m.cod_fornitore")
    return cur.fetchall()


righe = server.con_cursore(esegui)
per_cat = {}
for cat, codice, forn, descr, linea, serie, v1, fam in righe:
    if args and cat not in args:
        continue
    ins = server.insiemi_foto(cat)
    f = (forn or "").lower()
    senza = f not in ins["con"] and codice not in ins["con"]
    bassa = not senza and (f in ins["bassa"] or codice in ins["bassa"])
    if senza or (BASSA and bassa):
        per_cat.setdefault(cat, []).append((codice, forn, descr, linea, serie, v1, fam or "", "senza" if senza else "bassa"))

tot = 0
for cat, el in sorted(per_cat.items(), key=lambda x: -len(x[1])):
    nome = "".join(c if c.isalnum() else "_" for c in cat.lower())
    with open(os.path.join(OUT, nome + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codice", "cod_fornitore", "descrizione", "linea", "serie", "nomev1", "famiglia", "stato"])
        w.writerows(el)
    tot += len(el)
    print("%-26s %5d" % (cat, len(el)))
print("totale", tot)
