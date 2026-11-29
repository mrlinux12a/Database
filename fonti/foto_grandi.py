# -*- coding: utf-8 -*-
"""Riscarica in una risoluzione piu' grande le foto gia' in foto/<Catalogo>/mappa.json, dallo STESSO indirizzo del produttore
(stessa immagine, solo un'altra misura): non cambia quali codici hanno quale foto.

  Georg Fischer  assets.georgfischer.com/is/image/...      -> aggiunge ?wid=1200 (server di immagini Scene7)
  Geberit        images.data.geberit.com/image/upload/f_auto,t_ProductMedium/... -> senza trasformazione (originale)
(Tece: la versione «print» risponde 403: lasciata.)
Una richiesta alla volta, pausa 0,7 s, User-Agent generico. Se la nuova immagine non e' piu' grande della vecchia o non e'
un'immagine, si tiene la vecchia. I file vecchi vanno in foto/<Catalogo>/_vecchie/ (la pagina web non legge le cartelle «_»).
Uso:  py -3.15 fonti/foto_grandi.py "Georg Fischer"     (ripetibile: salta le foto gia' grandi)
"""
import io
import json
import os
import shutil
import sys
import time

import requests
from PIL import Image

PROG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (compatible; db-serio-foto)"}
LATO = 600


def grande(cat, url):
    if cat == "Georg Fischer" and "/is/image/" in url:
        return url.split("?")[0] + "?wid=1200"
    if cat == "Geberit" and "/image/upload/" in url:
        a, b = url.split("/image/upload/", 1)
        parti = b.split("/")
        if "," in parti[0] or parti[0].startswith(("f_", "t_")):
            parti = parti[1:]
        return a + "/image/upload/" + "/".join(parti)
    return None


def misura(p):
    try:
        with Image.open(io.BytesIO(open(p, "rb").read())) as im:
            return im.size
    except Exception:
        return (0, 0)


def scrivi(mp, m):
    """Scrive la mappa in un file temporaneo e lo sostituisce; riprova se Windows tiene il file occupato (server web,
    antivirus: «Invalid argument» / «Permission denied»)."""
    for prova in range(20):
        try:
            with open(mp + ".tmp", "w", encoding="utf-8") as f:
                json.dump(m, f, ensure_ascii=False, indent=2)
            os.replace(mp + ".tmp", mp)
            return
        except OSError:
            time.sleep(0.5)
    raise OSError("mappa.json occupata: " + mp)


def main(cat):
    cart = os.path.join(PROG, "foto", cat)
    mp = os.path.join(cart, "mappa.json")
    m = json.load(open(mp, encoding="utf-8"))
    per = {}
    for c, v in m.items():
        per.setdefault(v["file"], v["url"])
    cambi, fatte, tenute = {}, 0, 0
    for f, url in sorted(per.items()):
        vecchio = os.path.join(cart, f)
        if min(misura(vecchio)) >= LATO:
            continue
        nuovo_url = grande(cat, url)
        if not nuovo_url:
            continue
        time.sleep(0.7)
        try:
            r = requests.get(nuovo_url, headers=UA, timeout=60)
        except Exception as e:
            print("ERRORE", nuovo_url, e); continue
        try:
            im = Image.open(io.BytesIO(r.content)); dim = im.size; fmt = (im.format or "").lower()
        except Exception:
            dim, fmt = (0, 0), ""
        if r.status_code != 200 or min(dim) <= min(misura(vecchio)):
            tenute += 1
            continue
        est = {"jpeg": ".jpg", "png": ".png", "webp": ".webp", "gif": ".gif"}.get(fmt, ".jpg")
        nf = os.path.splitext(f)[0] + est
        os.makedirs(os.path.join(cart, "_vecchie"), exist_ok=True)
        shutil.move(vecchio, os.path.join(cart, "_vecchie", os.path.basename(f)))
        open(os.path.join(cart, nf), "wb").write(r.content)
        cambi[f] = (nf, nuovo_url)
        for v in m.values():                               # la mappa si scrive subito: un'interruzione non la rompe
            if v["file"] == f:
                v["file"], v["url"] = nf, nuovo_url
        scrivi(mp, m)
        fatte += 1
        if fatte % 50 == 0:
            print(fatte)
    for v in m.values():
        if v["file"] in cambi:
            v["file"], v["url"] = cambi[v["file"]]
    scrivi(mp, m)
    print(cat, "file", len(per), "ingranditi", fatte, "tenuti (nessuna versione piu' grande)", tenute)


if __name__ == "__main__":
    main(sys.argv[1])
