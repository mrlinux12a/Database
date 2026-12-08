# -*- coding: utf-8 -*-
"""Prepara pacchetto_foto.zip: la cartella da mandare a chi cerca le foto mancanti. Non scrive nel database.

Dentro: gli elenchi degli articoli senza foto (come il menu «Foto» della pagina), le istruzioni (strumenti_foto/CLAUDE.md),
gli script per scaricare e controllare. NIENTE prezzi, sconti o altri dati commerciali.
Il ritorno (consegne.zip) si carica con importa_foto.py.
Uso:  py -3.15 prepara_pacchetto_foto.py
"""
import collections
import csv
import json
import os
import shutil
import sys
import urllib.parse
import zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "web")]
import server  # noqa: E402
from psycopg2 import pool  # noqa: E402

MODELLI = os.path.join(QUI, "strumenti_foto")
DEST = os.path.join(QUI, "pacchetto_foto")
COLONNE = ["prodotto", "cod_fornitore", "nome", "descrizione", "tipo", "linea", "serie", "ean",
           "pagina_di_un_parente", "nota_precedente", "url_da_non_usare"]


def leggi_db(cur):
    cur.execute("SELECT m.catalogo, m.codice, m.cod_fornitore, coalesce(m.nomev1, m.descrizione), m.descrizione, "
                "coalesce(f.nome, ''), coalesce(m.linea, ''), coalesce(m.serie, ''), coalesce(e.valore, ''), "
                "lower(coalesce(m.nomev2, m.codice)) FROM materiale m "
                "LEFT JOIN famiglia f ON f.id = m.famiglia_id "
                "LEFT JOIN materiale_attributo e ON e.codice = m.codice AND e.chiave = 'ean' "
                "ORDER BY m.catalogo, lower(coalesce(m.nomev2, m.codice)), m.cod_fornitore")
    return cur.fetchall()


def mappa_di(catalogo):
    for d in os.listdir(server.CARTELLA_FOTO):
        p = os.path.join(server.CARTELLA_FOTO, d, "mappa.json")
        if d.lower() == catalogo.lower() and os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return d, {k.strip().lower(): v for k, v in json.load(f).items()}
    return None, {}


def note_di(cartella):
    note = {}
    p = cartella and os.path.join(server.CARTELLA_FOTO, cartella, "senza_foto.txt")
    if p and os.path.exists(p):
        with open(p, encoding="utf-8-sig", errors="replace") as f:
            for r in f:
                parti = r.rstrip("\n").split(";")
                if len(parti) > 1 and not r.startswith("#"):
                    note[parti[0].strip().lower()] = parti[-1].strip()
    return note


def tolte():
    fuori = collections.defaultdict(set)
    p = os.path.join(server.CARTELLA_FOTO, "foto_tolte.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                if r["url"]:
                    fuori[(r["catalogo"].lower(), r["codice"].strip().lower())].add(r["url"])
    return fuori


def main():
    server.POOL = pool.SimpleConnectionPool(1, 2)
    righe = server.con_cursore(leggi_db)
    sbagliate = tolte()
    per_cat = collections.defaultdict(list)
    for r in righe:
        per_cat[r[0]].append(r)
    if os.path.isdir(DEST):
        shutil.rmtree(DEST)
    os.makedirs(os.path.join(DEST, "da_cercare"))
    os.makedirs(os.path.join(DEST, "consegne"))
    riepilogo, siti = [], {}
    for cat, art in per_cat.items():
        con = server.insiemi_foto(cat)["con"]
        cartella, mappa = mappa_di(cat)
        note = note_di(cartella)
        parente, domini = {}, collections.Counter()
        for _, codice, forn, *_resto, chiave in art:
            v = mappa.get(forn.strip().lower())
            if v and v.get("pagina"):
                parente.setdefault(chiave, v["pagina"])
                domini[urllib.parse.urlparse(v["pagina"]).netloc] += 1
        siti[cat] = [d for d, _ in domini.most_common(3) if d]
        mancanti, numeri = [], {}
        for _, codice, forn, nome, descr, tipo, linea, serie, ean, chiave in art:
            f = forn.strip().lower()
            if forn.lower() in con or codice in con:
                continue
            mancanti.append([numeri.setdefault(chiave, len(numeri) + 1), forn.strip(), nome, descr, tipo, linea, serie, ean,
                             parente.get(chiave, ""), note.get(f, ""), " ".join(sorted(sbagliate[(cat.lower(), f)]))])
        if not mancanti:
            continue
        with open(os.path.join(DEST, "da_cercare", cat + ".csv"), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(COLONNE)
            w.writerows(mancanti)
        riepilogo.append([cat, len(art), len(mancanti), len(numeri)])
    riepilogo.sort(key=lambda x: -x[3])
    with open(os.path.join(DEST, "RIEPILOGO.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["catalogo", "articoli", "articoli_senza_foto", "prodotti_senza_foto"])
        w.writerows(riepilogo)
    with open(os.path.join(MODELLI, "note_cataloghi.json"), encoding="utf-8") as fh:
        avvertenze = json.load(fh)
    with open(os.path.join(DEST, "CATALOGHI.md"), "w", encoding="utf-8") as fh:
        fh.write("# I cataloghi\n\nSiti = da dove vengono le foto che ci sono già (punto di partenza, controllali).\n")
        for cat, _, senza, prodotti in riepilogo:
            fh.write("\n## %s\n\n%d articoli senza foto, %d prodotti.\n" % (cat, senza, prodotti))
            if siti[cat]:
                fh.write("Siti: %s\n" % ", ".join(siti[cat]))
            if cat in avvertenze:
                fh.write("%s\n" % avvertenze[cat])
    for n in ("CLAUDE.md", "LEGGIMI.txt", "scarica_foto.py", "controlla.py"):
        shutil.copy(os.path.join(MODELLI, n), os.path.join(DEST, n))
    zip_path = DEST + ".zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for cartella, _, files in os.walk(DEST):
            for n in files:
                p = os.path.join(cartella, n)
                z.write(p, os.path.relpath(p, QUI))
        z.writestr("pacchetto_foto/consegne/", "")
    print("cataloghi %d, articoli senza foto %d, prodotti %d" % (
        len(riepilogo), sum(r[2] for r in riepilogo), sum(r[3] for r in riepilogo)))
    print("zip: %s (%d KB)" % (zip_path, os.path.getsize(zip_path) // 1024))


if __name__ == "__main__":
    main()
