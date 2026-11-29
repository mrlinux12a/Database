# -*- coding: utf-8 -*-
"""Foto del catalogo «Piana» dalle pagine HTML di www.pianagozzano.it (le stesse lette da scrape_piana.py).

Ogni pagina ha dei riquadri «Art. 0070 C» con l'immagine dell'articolo (catalogo/immagini/<art>.png, circa 200 px: sul sito
non c'e' una versione piu' grande, solo il PDF, che NON si apre). Il codice fornitore si collega all'Art. con la regola di
piana_fonti._chiave (chiave PIU' LUNGA con cui comincia il codice, seguita da una cifra); le varianti SB / NI con il riquadro
della stessa finitura. Affidabilita': «media» (la pagina e' l'articolo giusto ma il codice completo, con misure e finitura,
non e' scritto); «solo serie» se la foto e' della finitura base e il codice e' SB/NI. Se lo stesso Art. ha immagini diverse
in pagine diverse (raccorderia gialla / cromata) il codice NON prende foto (senza_foto.txt).
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico. Nessun PDF.
Scrive foto/Piana/_file/, foto/Piana/mappa.json, foto/Piana/senza_foto.txt e fonti/pianagozzano_it/immagini.json (ripresa).
Uso:  py -3.15 fonti/foto_piana.py      (da db_serio, senza -I)
"""
import csv
import html
import json
import os
import re
import sys
import time
from urllib.parse import urljoin

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(QUI)
sys.path.insert(0, PROG)
from arricchimento.cataloghi.piana_fonti import _chiave  # noqa: E402
from genera_piana_dati import chiavi  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (compatible; db-serio-foto)"}
PAGINE = os.path.join(QUI, "pianagozzano_it", "pagine.json")
IMMAGINI = os.path.join(QUI, "pianagozzano_it", "immagini.json")
CART = os.path.join(PROG, "foto", "Piana")
FINITURE = ("SB", "NI")


def env(k):
    for r in open(os.path.join(PROG, ".env"), encoding="utf-8"):
        if r.startswith(k + "="):
            return r.split("=", 1)[1].strip()


def leggi_immagini():
    """{url pagina: [[art, url immagine], ...]} con ripresa."""
    fatte = json.load(open(IMMAGINI, encoding="utf-8")) if os.path.exists(IMMAGINI) else {}
    pagine = json.load(open(PAGINE, encoding="utf-8"))
    da = [p["url"] for p in pagine if p["url"] not in fatte]
    print("pagine gia' lette", len(fatte), "- da leggere", len(da))
    for u in da:
        try:
            t = requests.get(u, headers=UA, timeout=30).text
            box = []
            for b in re.findall(r'<div class="boxarticolo">(.*?)</p></div>', t, re.S):
                c = re.search(r'<p class="code"[^>]*>(.*?)</p>', b, re.S)
                im = re.search(r'<img src="([^"]+)"', b)
                if c and im:
                    art = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", c.group(1))).split())
                    box.append([art, urljoin(u, html.unescape(im.group(1)))])
            fatte[u] = box
        except Exception as e:
            print("ERRORE", u, e)
        time.sleep(0.7)
        json.dump(fatte, open(IMMAGINI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return fatte


def tipo(dati):
    if dati[:3] == b"\xff\xd8\xff": return "jpg"
    if dati[:8] == b"\x89PNG\r\n\x1a\n": return "png"
    if dati[:4] == b"RIFF" and dati[8:12] == b"WEBP": return "webp"
    if dati[:3] == b"GIF": return "gif"
    return None


def main():
    pag = leggi_immagini()
    # {(chiave, finitura): {url immagine: pagina}}
    per = {}
    for u, box in pag.items():
        for art, img in box:
            ks, fin = chiavi(art)
            for k in ks:
                per.setdefault((k, fin), {}).setdefault(img, u)
    csvp = os.path.join(env("CARTELLA_CATALOGHI"), "Piana.csv")
    righe = list(csv.DictReader(open(csvp, encoding="utf-8-sig"), delimiter=";"))
    os.makedirs(os.path.join(CART, "_file"), exist_ok=True)
    mappa, senza, scaricate = {}, [], {}
    for r in righe:
        cod, descr = r["Cod. Fornitore"].strip(), " ".join(r["Descrizione"].split())
        k = _chiave(cod)
        if not k:
            senza.append((cod, descr, "Art. non trovato nelle pagine di www.pianagozzano.it")); continue
        fin = next((f for f in FINITURE if cod.upper().endswith(f)), "")
        imgs, aff = per.get((k, fin)), "media"
        if not imgs and fin:
            imgs, aff = per.get((k, "")), "solo serie"
        if not imgs:
            senza.append((cod, descr, f"Art. {k}: nessuna immagine sul sito")); continue
        if len(imgs) > 1:
            # raccorderia gialla e cromata: sul sito l'immagine della cromata ha «-CR» nel nome (0052-CR.png / 0052.png);
            # codice ...CR = cromato, ...TR = grezzo (giallo). Altre finiture (CS) restano senza foto.
            cr = {i: p for i, p in imgs.items() if "-CR" in os.path.basename(i).upper()}
            altre = {i: p for i, p in imgs.items() if i not in cr}
            if cod.upper().endswith("CR") and len(cr) == 1:
                imgs = cr
            elif cod.upper().endswith("TR") and len(altre) == 1:
                imgs = altre
        if len(imgs) > 1:
            senza.append((cod, descr, f"Art. {k}: immagini diverse in pagine diverse ({', '.join(sorted(imgs))}): non scelta"))
            continue
        img, pagina = next(iter(imgs.items()))
        if img not in scaricate:
            nome = os.path.basename(img.split("?")[0])
            dest = os.path.join(CART, "_file", nome)
            if not os.path.exists(dest):
                time.sleep(0.7)
                try:
                    resp = requests.get(img, headers=UA, timeout=30)
                except Exception as e:
                    resp = None
                    print("ERRORE", img, e)
                if resp is None or resp.status_code != 200 or not tipo(resp.content):
                    scaricate[img] = None
                    print("non scaricata", img, resp.status_code if resp is not None else "")
                else:
                    open(dest, "wb").write(resp.content)
            scaricate[img] = scaricate.get(img, "_file/" + nome) if os.path.exists(dest) else None
        if not scaricate[img]:
            senza.append((cod, descr, f"Art. {k}: immagine non scaricabile {img}")); continue
        mappa[cod] = {"file": scaricate[img], "url": img, "pagina": pagina, "affidabilita": aff}
    json.dump(mappa, open(os.path.join(CART, "mappa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    with open(os.path.join(CART, "senza_foto.txt"), "w", encoding="utf-8") as f:
        f.write("# Codici senza foto dal sito ufficiale (Cod. Fornitore;Descrizione;Nota)\n")
        for c, d, n in senza:
            f.write(f"{c};{d};{n}\n")
    with open(os.path.join(CART, "da_scaricare.txt"), "w", encoding="utf-8") as f:
        f.write("# Foto trovate sul sito ufficiale ma non scaricabili (url)\n")
        for img, v in scaricate.items():
            if not v:
                f.write(img + "\n")
    print("codici", len(righe), "con foto", len(mappa), "senza", len(senza), "file", len({v["file"] for v in mappa.values()}))


if __name__ == "__main__":
    main()
