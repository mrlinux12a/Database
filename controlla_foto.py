# -*- coding: utf-8 -*-
"""Controlla le cartelle foto/<Catalogo>/ (mappa.json + _file/) consegnate da chi cerca le foto. Non scrive nulla.

Per ogni cartella: codici della mappa che NON sono nel catalogo (DB, o CSV in CARTELLA_CATALOGHI se il catalogo non e' ancora
importato; es. Geberit consegnato con i codici senza punti), file mancanti, file che non sono immagini o con l'estensione
sbagliata (TIFF salvati come .jpg: il browser non li mostra), qualita' bassa (soglie di web/server.py), file non usati,
codici senza nessuna voce (ne' mappa ne' senza_foto.txt / da_scaricare.txt), cartelle che non c'entrano.
Con --famiglie: le foto date ad articoli di FAMIGLIE diverse (solo cataloghi nel DB): da guardare a occhio, spesso una foto
di serie finita su un altro tipo di prodotto (tubo su curve e terminali, pompa su impianti a osmosi...).
Uso:  py -3.15 controlla_foto.py ["Catalogo" ...] [--famiglie]
"""
import collections
import csv
import json
import os
import sys

import psycopg2

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "web"))


def env():
    p = os.path.join(QUI, ".env")
    if os.path.exists(p):
        for r in open(p, encoding="utf-8"):
            r = r.strip()
            if r and not r.startswith("#") and "=" in r:
                k, v = r.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


env()
from server import CARTELLA_FOTO as FOTO, SOGLIA_BYTE, SOGLIA_LATO, dimensioni  # noqa: E402
CSVDIR = os.environ.get("CARTELLA_CATALOGHI", "")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")


def tipo(p):
    with open(p, "rb") as f:
        t = f.read(12)
    if t[:3] == b"\xff\xd8\xff": return "jpg"
    if t[:8] == b"\x89PNG\r\n\x1a\n": return "png"
    if t[:4] == b"RIFF" and t[8:12] == b"WEBP": return "webp"
    if t[:3] == b"GIF": return "gif"
    if t[4:12] in (b"ftypavif", b"ftypavis"): return "avif"
    if t[:4] in (b"II*\x00", b"MM\x00*"): return "TIFF"
    return "NON IMMAGINE"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    famiglie = "--famiglie" in sys.argv
    cur = psycopg2.connect(dbname=os.environ.get("PGDATABASE", "db_serio_finale"), user=os.environ.get("PGUSER", "postgres"),
                           host=os.environ.get("PGHOST", "localhost"), password=os.environ.get("PGPASSWORD") or None).cursor()
    cur.execute("select m.catalogo, m.cod_fornitore, m.nomev1, coalesce(f.nome,'-') from materiale m "
                "left join famiglia f on f.id = m.famiglia_id")
    db = collections.defaultdict(dict)
    for cat, c, nome, fam in cur.fetchall():
        db[cat.lower()][(c or "").strip()] = (nome, fam)
    csvs = {os.path.splitext(f)[0].lower(): os.path.join(CSVDIR, f)
            for f in (os.listdir(CSVDIR) if os.path.isdir(CSVDIR) else []) if f.lower().endswith(".csv")}
    for d in sorted(os.listdir(FOTO)):
        cart = os.path.join(FOTO, d)
        if not os.path.isdir(cart) or d.startswith((".", "_")) or (args and d not in args):
            continue
        print("=" * 90)
        mp = os.path.join(cart, "mappa.json")
        if not os.path.exists(mp):
            print(f"{d}: nessuna mappa.json: non e' una cartella di foto scaricate?", sorted(os.listdir(cart))[:6])
            continue
        try:
            mappa = json.load(open(mp, encoding="utf-8"))
        except ValueError as e:
            print(d, ": mappa.json NON LEGGIBILE", e)
            continue
        if d.lower() in db:
            cod, fonte = set(db[d.lower()]), "DB"
        elif d.lower() in csvs:
            with open(csvs[d.lower()], encoding="utf-8-sig", errors="replace") as f:
                cod = {(r.get("Cod. Fornitore") or "").strip() for r in csv.DictReader(f, delimiter=";")}
            fonte = "CSV"
        else:
            cod, fonte = None, "nessuno (nome della cartella diverso dal catalogo?)"
        print(f"{d}: {len(mappa)} codici in mappa | catalogo: {fonte}" + (f", {len(cod)} codici" if cod else ""))
        print("  affidabilita:", dict(collections.Counter(v.get("affidabilita", "?") for v in mappa.values())))
        if cod is not None:
            fuori = [c for c in mappa if c.strip() not in cod]
            if fuori:
                senza_punti = {c.replace(".", "").replace(" ", "") for c in cod}
                quasi = sum(c.replace(".", "").replace(" ", "") in senza_punti for c in fuori)
                print(f"  !! codici della mappa NON nel catalogo: {len(fuori)} ({quasi} uguali senza punti/spazi)", fuori[:6])
        usati = collections.Counter(v.get("file") for v in mappa.values())
        mancano, cattivi, bassa = [], [], []
        for f, n in usati.items():
            p = os.path.join(cart, f or "")
            if not f or not os.path.exists(p):
                mancano.append(f); continue
            t = tipo(p)
            e = os.path.splitext(f)[1].lower().lstrip(".").replace("jpeg", "jpg")
            if t != e:
                cattivi.append(f"{f} ({t})")
            dim = dimensioni(p)
            if (dim and min(dim) < SOGLIA_LATO) or os.path.getsize(p) < SOGLIA_BYTE:
                bassa.append((f, n))
        print(f"  file usati: {len(usati)} | qualita' bassa: {len(bassa)} file ({sum(n for _, n in bassa)} codici)")
        if mancano: print(f"  !! file mancanti: {len(mancano)}", mancano[:5])
        if cattivi: print(f"  !! contenuto diverso dall'estensione: {len(cattivi)}", cattivi[:5])
        fd = os.path.join(cart, "_file")
        if os.path.isdir(fd):
            orfani = {"_file/" + x for x in os.listdir(fd)} - set(usati)
            if orfani: print(f"  file in _file non usati: {len(orfani)}", sorted(orfani)[:4])
        altre = [x for x in os.listdir(cart) if os.path.isdir(os.path.join(cart, x)) and x not in ("_file",)]
        if altre: print("  altre cartelle (la pagina ignora quelle con «_»):", altre)
        liste = set()
        for nome in ("senza_foto.txt", "da_scaricare.txt"):
            p = os.path.join(cart, nome)
            if os.path.exists(p):
                liste |= {r.split(";")[0].strip() for r in open(p, encoding="utf-8-sig", errors="replace")
                          if r.strip() and not r.startswith("#")}
        if cod is not None:
            nessuna = sorted(c for c in cod if c and c not in mappa and c not in liste)
            print(f"  con foto {len(set(mappa) & cod)} / {len(cod)} | senza nessuna voce: {len(nessuna)}", nessuna[:5])
        if famiglie and d.lower() in db:
            per = collections.defaultdict(list)
            for c, v in mappa.items():
                per[v.get("file")].append(c)
            for f, cs in sorted(per.items(), key=lambda x: -len(x[1])):
                fam = collections.Counter(db[d.lower()].get(c, ("", "?"))[1] for c in cs)
                fam = {k: n for k, n in fam.items() if k not in ("-", "Ambiguità")}
                if len(fam) > 1:
                    print(f"  ? {f} ({len(cs)} codici): {fam}")
    print("=" * 90)


if __name__ == "__main__":
    main()
