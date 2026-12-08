# -*- coding: utf-8 -*-
"""Carica in foto/ le foto consegnate da chi le ha cercate (consegne.zip di pacchetto_foto, o la cartella gia' estratta).

Solo AGGIUNGE: un codice che ha gia' una foto non si tocca. Salta: codici che non sono nel catalogo, file che non sono
immagini, abbinamenti gia' tolti perche' sbagliati (foto/foto_tolte.csv). Segnala le immagini date a tipi diversi.
Uso:  py -3.15 importa_foto.py consegne.zip --prova     (non scrive: guarda che cosa entrerebbe)
      py -3.15 importa_foto.py consegne.zip
"""
import collections
import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
import zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "web")]
import server  # noqa: E402
from psycopg2 import pool  # noqa: E402

LIVELLI = ("alta", "media", "solo serie")
ESTENSIONI = {b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png", b"GIF8": ".gif"}


def estensione(percorso):
    """Estensione secondo il contenuto, o None se non e' un'immagine."""
    with open(percorso, "rb") as f:
        t = f.read(12)
    for inizio, est in ESTENSIONI.items():
        if t.startswith(inizio):
            return est
    if t[:4] == b"RIFF" and t[8:12] == b"WEBP":
        return ".webp"
    if t[4:12] in (b"ftypavif", b"ftypavis"):
        return ".avif"
    return None


def impronta(percorso):
    with open(percorso, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def articoli(cur):
    cur.execute("SELECT m.catalogo, m.codice, m.cod_fornitore, coalesce(f.nome, split_part(m.nomev2, ' ', 1)) "
                "FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id")
    return cur.fetchall()


def estrai(zip_path, dove):
    """Estrae solo mappa.json e le immagini, rifiutando i percorsi che escono dalla cartella."""
    base = os.path.realpath(dove)
    with zipfile.ZipFile(zip_path) as z:
        for n in z.namelist():
            if n.endswith("/") or not n.lower().endswith(("mappa.json", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")):
                continue
            if os.path.realpath(os.path.join(dove, n)).startswith(base + os.sep):
                z.extract(n, dove)


def trova_mappe(radice):
    for cartella, _, files in os.walk(radice):
        if "mappa.json" in files:
            yield os.path.basename(cartella), cartella


def main():
    argomenti = [a for a in sys.argv[1:] if not a.startswith("--")]
    prova = "--prova" in sys.argv
    if len(argomenti) != 1:
        sys.exit(__doc__)
    sorgente = argomenti[0]
    temp = None
    if sorgente.lower().endswith(".zip"):
        temp = tempfile.mkdtemp(prefix="foto_consegnate_")
        estrai(sorgente, temp)
        sorgente = temp
    server.POOL = pool.SimpleConnectionPool(1, 2)
    cataloghi = collections.defaultdict(dict)
    for cat, codice, forn, tipo in server.con_cursore(articoli):
        cataloghi[cat.lower()][forn.strip()] = (cat, codice, tipo)
    tolte = set()
    p = os.path.join(server.CARTELLA_FOTO, "foto_tolte.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig", newline="") as f:
            tolte = {(r["catalogo"].lower(), r["codice"].strip(), r["url"]) for r in csv.DictReader(f, delimiter=";")}
    totale = 0
    for nome, cartella in sorted(trova_mappe(sorgente)):
        art = cataloghi.get(nome.lower())
        if art is None:
            print("SALTATO %s: nessun catalogo con questo nome" % nome)
            continue
        catalogo = next(iter(art.values()))[0]
        esistenti = [d for d in os.listdir(server.CARTELLA_FOTO) if d.lower() == nome.lower()]
        dest = os.path.join(server.CARTELLA_FOTO, esistenti[0] if esistenti else catalogo)
        mp = os.path.join(dest, "mappa.json")
        mappa = {}
        if os.path.exists(mp):
            with open(mp, encoding="utf-8") as f:
                mappa = json.load(f)
        with open(os.path.join(cartella, "mappa.json"), encoding="utf-8") as f:
            nuove = json.load(f)
        saltati = collections.Counter()
        aggiunte, copie, usi = {}, {}, collections.defaultdict(set)
        con = server.insiemi_foto(catalogo)["con"]
        for cod, v in nuove.items():
            cod = cod.strip()
            origine = os.path.realpath(os.path.join(cartella, v.get("file", "")))
            if cod not in art:
                saltati["codice non nel catalogo"] += 1
            elif cod in mappa or cod.lower() in con:
                saltati["ha gia' una foto"] += 1
            elif not origine.startswith(os.path.realpath(cartella) + os.sep) or not os.path.isfile(origine):
                saltati["file mancante"] += 1
            elif estensione(origine) is None:
                saltati["non e' un'immagine"] += 1
            elif (nome.lower(), cod, v.get("url", "")) in tolte:
                saltati["abbinamento gia' tolto perche' sbagliato"] += 1
            else:
                base = os.path.basename(origine)
                radice, est = os.path.splitext(base)
                vera = estensione(origine)
                if est.lower() != vera and not (vera == ".jpg" and est.lower() == ".jpeg"):
                    base = radice + vera
                gia = os.path.join(dest, "_file", base)
                preso = copie.get(base)
                if (os.path.exists(gia) and impronta(gia) != impronta(origine)) or (
                        preso and impronta(preso) != impronta(origine)):
                    base = impronta(origine)[:8] + "_" + base          # stesso nome, immagine diversa
                copie[base] = origine
                usi[base].add(art[cod][2])
                livello = v.get("affidabilita")
                aggiunte[cod] = {"file": "_file/" + base, "url": v.get("url", ""), "pagina": v.get("pagina", ""),
                                 "affidabilita": livello if livello in LIVELLI else "media"}
        conta = collections.Counter(v["affidabilita"] for v in aggiunte.values())
        print("%s: %d da aggiungere (%s), %d immagini%s" % (
            catalogo, len(aggiunte), ", ".join("%s %d" % (k, conta[k]) for k in LIVELLI), len(copie),
            "".join("; saltati %d: %s" % (n, m) for m, n in saltati.items())))
        for base, tipi in sorted(usi.items()):
            if len(tipi) > 1:
                print("   DA GUARDARE %s: %s" % (base, " | ".join(sorted(tipi))))
        totale += len(aggiunte)
        if prova or not aggiunte:
            continue
        os.makedirs(os.path.join(dest, "_file"), exist_ok=True)
        for base, origine in copie.items():
            if not os.path.exists(os.path.join(dest, "_file", base)):
                shutil.copy(origine, os.path.join(dest, "_file", base))
        mappa.update(aggiunte)
        with open(mp + ".tmp", "w", encoding="utf-8") as f:
            json.dump(mappa, f, ensure_ascii=False, indent=0)
        os.replace(mp + ".tmp", mp)
    print("Totale: %d articoli %s" % (totale, "riceverebbero la foto (prova: non ho scritto nulla)" if prova else
                                      "hanno ora la foto"))
    if temp:
        shutil.rmtree(temp, ignore_errors=True)


if __name__ == "__main__":
    main()
