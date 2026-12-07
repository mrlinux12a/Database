# -*- coding: utf-8 -*-
"""La COPERTINA di ogni tipo / famiglia: la foto, tra quelle degli articoli che ci sono dentro, che ne da' meglio l'idea.

  py -3.15 scegli_copertine.py --fogli CARTELLA    prepara per ogni famiglia fino a 6 foto candidate e le disegna in fogli
                                                   (CARTELLA/foglio_NNN.jpg + candidati.json); non scrive nel progetto
  py -3.15 scegli_copertine.py --scrivi CARTELLA   legge CARTELLA/scelte*.txt (righe «numero=candidato», 0 = nessuna va bene;
                                                   «numero=c», senza scelta = il primo) e scrive copertine.json
  py -3.15 scegli_copertine.py --mancanti          le famiglie con articoli che non hanno copertina

Candidate: prima le foto degli articoli del genere piu' numeroso nella famiglia (prime due parole del nomeV2), poi le piu'
usate, grandi, su fondo bianco, di cataloghi diversi. La scelta si fa GUARDANDO i fogli. copertine.json si puo' correggere a
mano: {"famiglie": {nome: percorso dentro foto/}, "categorie": {...}, "macro": {...}}; le foto di categorie (madri o prima
parola) e macro-categorie sono, se non scritte, quella della loro famiglia con piu' articoli (le scrive la pagina).
"""
import argparse
import collections
import glob
import json
import math
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, "web"))
import arricchimento  # noqa: E402,F401
import server  # noqa: E402
from psycopg2.pool import ThreadedConnectionPool  # noqa: E402
from urllib.parse import unquote  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FILE = os.path.join(QUI, "copertine.json")
N_CAND, LATO, PER_FOGLIO = 6, 190, 9


def leggi_db():
    server.POOL = ThreadedConnectionPool(1, server.POOL_MAX, dbname=os.environ.get("PGDATABASE", "db_serio_finale"),
                                         host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                                         user=os.environ.get("PGUSER", "postgres"),
                                         password=os.environ.get("PGPASSWORD") or None)

    def esegui(cur):
        cur.execute("SELECT f.nome, f.madre, m.catalogo, m.codice, m.cod_fornitore, coalesce(m.nomev2, '') "
                    "FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id")
        return cur.fetchall()
    return server.con_cursore(esegui)


_INFO = {}


def info(rel):
    """(punti di qualita', impronta) di una foto; None se non si apre."""
    if rel not in _INFO:
        try:
            with Image.open(os.path.join(server.CARTELLA_FOTO, rel)) as im:
                w, h = im.size
                im.draft("RGB", (200, 200))
                if im.mode in ("RGBA", "LA", "P"):
                    im = im.convert("RGBA")
                    fondo = Image.new("RGBA", im.size, "white")
                    fondo.alpha_composite(im)
                    im = fondo
                p = im.convert("L").resize((48, 48))
            px = p.load()
            bordo = [px[i, j] for i in range(48) for j in range(48) if i < 2 or j < 2 or i > 45 or j > 45]
            bianco = sum(v > 238 for v in bordo) / len(bordo)
            pieno = sum(px[i, j] < 235 for i in range(48) for j in range(48)) / 2304
            q = (1.0 if min(w, h) >= 500 else 0.5 if min(w, h) >= 250 else 0.0) + bianco
            if max(w, h) / max(1, min(w, h)) > 3:
                q -= 0.8
            if pieno < 0.04:                      # quasi vuota: disegno al tratto o puntino
                q -= 1.0
            m = p.resize((8, 8))
            v = list(m.getdata())
            media = sum(v) / 64
            _INFO[rel] = (q, sum(1 << i for i, x in enumerate(v) if x > media))
        except Exception:
            _INFO[rel] = None
    return _INFO[rel]


def candidati():
    fam = collections.defaultdict(list)
    for nome, madre, cat, codice, forn, v2 in leggi_db():
        fam[(nome, madre)].append((cat, codice, forn, v2))
    elenco = []
    # insieme le famiglie vicine: stessa madre / stessa prima parola
    for (nome, madre), righe in sorted(fam.items(), key=lambda x: ((x[0][1] or x[0][0].split()[0]).lower(), -len(x[1]))):
        testa = lambda v2: " ".join(v2.lower().split()[:2])
        teste = collections.Counter(testa(r[3]) for r in righe)
        files = {}
        for cat, codice, forn, v2 in righe:
            foto = server.foto_di(cat, forn, codice)
            if foto:
                rel = unquote(foto[0][len("/foto/"):])
                f = files.setdefault(rel, {"n": 0, "quota": 0, "cat": cat, "nome": v2,
                                           "dubbia": server.stato_foto(cat, forn, codice) == "dubbia"})
                f["n"] += 1
                f["quota"] = max(f["quota"], teste[testa(v2)] / len(righe))
        massimo = max((f["n"] for f in files.values()), default=1)
        for f in files.values():
            f["punti"] = 2.5 * f["quota"] + 1.5 * math.log1p(f["n"]) / math.log1p(massimo) - (0.4 if f["dubbia"] else 0)
        # la qualita' si misura solo sulle migliori (aprire tutte le foto e' lento)
        prime = sorted(files, key=lambda r: -files[r]["punti"])[:60]
        buone = {r: files[r]["punti"] + info(r)[0] for r in prime if info(r)}
        scelte, per_cat = [], collections.Counter()
        while len(scelte) < N_CAND:
            resto = [r for r in buone if r not in scelte
                     and all(bin(info(r)[1] ^ info(s)[1]).count("1") > 4 for s in scelte)]
            if not resto:
                break
            r = max(resto, key=lambda r: buone[r] - 0.7 * per_cat[files[r]["cat"]])
            scelte.append(r)
            per_cat[files[r]["cat"]] += 1
        elenco.append({"nome": nome, "madre": madre, "n": len(righe), "foto": scelte,
                       "testi": [t for t, _ in teste.most_common(3)]})
    return elenco


def fogli(cartella):
    os.makedirs(cartella, exist_ok=True)
    elenco = candidati()
    for i, e in enumerate(elenco, 1):
        e["num"] = i
    json.dump(elenco, open(os.path.join(cartella, "candidati.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    try:
        font = ImageFont.truetype("arialbd.ttf", 17)
        piccolo = ImageFont.truetype("arialbd.ttf", 15)
    except OSError:
        font = piccolo = ImageFont.load_default()
    con = [e for e in elenco if e["foto"]]
    for k in range(0, len(con), PER_FOGLIO):
        gruppo = con[k:k + PER_FOGLIO]
        foglio = Image.new("RGB", (N_CAND * LATO, len(gruppo) * (LATO + 24)), "white")
        d = ImageDraw.Draw(foglio)
        for riga, e in enumerate(gruppo):
            y = riga * (LATO + 24)
            d.rectangle([0, y, N_CAND * LATO, y + 23], fill=(30, 40, 70))
            d.text((6, y + 3), "%d. %s  (%d)" % (e["num"], e["nome"], e["n"]), fill="white", font=font)
            for j, rel in enumerate(e["foto"]):
                with Image.open(os.path.join(server.CARTELLA_FOTO, rel)) as im:
                    im.draft("RGB", (LATO * 2, LATO * 2))
                    im = im.convert("RGBA")
                    im.thumbnail((LATO - 8, LATO - 8))
                    foglio.paste(im, (j * LATO + (LATO - im.width) // 2, y + 24 + (LATO - im.height) // 2), im)
                d.rectangle([j * LATO, y + 24, j * LATO + LATO - 1, y + 23 + LATO], outline=(170, 170, 170))
                d.rectangle([j * LATO, y + 24, j * LATO + 20, y + 42], fill=(200, 40, 40))
                d.text((j * LATO + 6, y + 25), str(j + 1), fill="white", font=piccolo)
        foglio.save(os.path.join(cartella, "foglio_%03d.jpg" % (k // PER_FOGLIO + 1)), quality=82)
    print("famiglie %d, con candidate %d, senza foto %d, fogli %d" %
          (len(elenco), len(con), len(elenco) - len(con), math.ceil(len(con) / PER_FOGLIO)))


def scrivi(cartella):
    elenco = json.load(open(os.path.join(cartella, "candidati.json"), encoding="utf-8"))
    scelte = {}
    for p in sorted(glob.glob(os.path.join(cartella, "scelte*.txt"))):
        for pezzo in open(p, encoding="utf-8").read().split():
            if "=" in pezzo:
                n, c = pezzo.split("=")
                scelte[int(n)] = int(c)
    vecchie = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {}
    famiglie = dict(vecchie.get("famiglie", {}))
    senza_scelta = 0
    for e in elenco:
        if not e["foto"]:
            continue
        if e["num"] not in scelte:
            senza_scelta += 1
            continue
        c = scelte[e["num"]]
        if c == 0:
            famiglie.pop(e["nome"], None)
        else:
            assert 1 <= c <= len(e["foto"]), (e["num"], c)
            famiglie[e["nome"]] = e["foto"][c - 1]
    dati = {"famiglie": dict(sorted(famiglie.items())), "categorie": vecchie.get("categorie", {}),
            "macro": vecchie.get("macro", {})}
    json.dump(dati, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("copertine scritte: %d; famiglie con foto non ancora guardate: %d" % (len(famiglie), senza_scelta))


def mancanti():
    dati = json.load(open(FILE, encoding="utf-8"))["famiglie"] if os.path.exists(FILE) else {}
    conta = collections.Counter(r[0] for r in leggi_db())
    senza = [(n, f) for f, n in conta.items()
             if f not in dati or not os.path.exists(os.path.join(server.CARTELLA_FOTO, dati[f]))]
    for n, f in sorted(senza, reverse=True):
        print("%5d  %s" % (n, f))
    print("senza copertina: %d famiglie su %d, %d articoli" % (len(senza), len(conta), sum(n for n, _ in senza)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fogli")
    ap.add_argument("--scrivi")
    ap.add_argument("--mancanti", action="store_true")
    a = ap.parse_args()
    if a.fogli:
        fogli(a.fogli)
    elif a.scrivi:
        scrivi(a.scrivi)
    elif a.mancanti:
        mancanti()
    else:
        ap.print_help()
