# -*- coding: utf-8 -*-
"""Scarica le foto elencate in consegne/<Catalogo>/foto.csv e scrive consegne/<Catalogo>/mappa.json.

Uso:  python scarica_foto.py "<Catalogo>"
foto.csv: codice_produttore;url_foto;pagina_prodotto;affidabilita_abbinamento
Una richiesta alla volta, pausa 0,5 s, User-Agent generico, nessun tentativo contro i 403 (finiscono in da_scaricare.txt).
Una foto gia' in _file/ (anche messa a mano) non si riscarica."""
import collections
import csv
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))


def immagine(dati):
    return (dati[:3] == b"\xff\xd8\xff" or dati[:4] == b"\x89PNG" or (dati[:4] == b"RIFF" and dati[8:12] == b"WEBP")
            or dati[:4] == b"GIF8" or dati[4:12] in (b"ftypavif", b"ftypavis"))


def nome_di(url):
    base = os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(url).path)) or "foto.jpg"
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in base)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    radice = os.path.join(QUI, "consegne", sys.argv[1])
    files = os.path.join(radice, "_file")
    os.makedirs(files, exist_ok=True)
    with open(os.path.join(radice, "foto.csv"), encoding="utf-8-sig", newline="") as f:
        righe = [r for r in csv.DictReader(f, delimiter=";") if r.get("url_foto")]
    urls = sorted({r["url_foto"].strip() for r in righe})
    ripetuti = collections.Counter(nome_di(u).lower() for u in urls)
    nomi = {}
    for u in urls:
        n = nome_di(u)
        if ripetuti[n.lower()] > 1:                       # stesso nome da indirizzi diversi: prefisso stabile
            n = hashlib.md5(u.encode()).hexdigest()[:6] + "_" + n
        if os.path.splitext(n)[1].lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"):
            n += ".jpg"
        nomi[u] = n
    errori = []
    for i, u in enumerate(urls, 1):
        dest = os.path.join(files, nomi[u])
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            continue
        try:
            richiesta = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; db-serio-foto)"})
            dati = urllib.request.urlopen(richiesta, timeout=60).read()
            if not immagine(dati):
                raise ValueError("non e' un'immagine")
            with open(dest, "wb") as f:
                f.write(dati)
        except Exception as e:                            # noqa: BLE001
            errori.append((u, str(e)))
        if i % 25 == 0:
            print(i, "/", len(urls), "errori", len(errori), flush=True)
        time.sleep(0.5)
    mappa = {}
    for r in righe:
        n = nomi[r["url_foto"].strip()]
        if os.path.exists(os.path.join(files, n)):
            mappa[r["codice_produttore"].strip()] = {
                "file": "_file/" + n, "url": r["url_foto"].strip(), "pagina": (r.get("pagina_prodotto") or "").strip(),
                "affidabilita": (r.get("affidabilita_abbinamento") or "media").strip()}
    with open(os.path.join(radice, "mappa.json"), "w", encoding="utf-8") as f:
        json.dump(mappa, f, ensure_ascii=False, indent=0)
    with open(os.path.join(radice, "da_scaricare.txt"), "w", encoding="utf-8") as f:
        f.writelines("%s\t%s\n" % (u, nomi[u]) for u, _ in errori)
    print("indirizzi", len(urls), "- codici collegati", len(mappa), "- non scaricati", len(errori))
    for u, e in errori[:5]:
        print("  ", u, e)


if __name__ == "__main__":
    main()
