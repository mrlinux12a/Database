# -*- coding: utf-8 -*-
"""Legge le pagine articolo (HTML, in italiano) di www.pianagozzano.it per il catalogo «Piana».

Il sito (Piana s.n.c. di Paolo Piana, Gozzano NO) ha 9 pagine di categoria (catalogo_0100_… … catalogo_0900_…) che
rimandano a pagine «catalogo_articoli.php?lingua=1&articolo=articoloNNNNita»; ogni pagina elenca dei riquadri
«Art. 0070 C» + descrizione («Canotto con cartella in ottone cromato») + un PDF per articolo (NON aperto).
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico (robots.txt assente: 302 alla home). Nessun PDF.
Scrive fonti/pianagozzano_it/pagine.json: [{url, titolo, categoria, articoli: [[art, descrizione, pdf]]}].
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_piana.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "http://www.pianagozzano.it/"
CATEGORIE = ["catalogo_0100_erogazione_acqua.php", "catalogo_0200_curvette_sottolavabo.php",
             "catalogo_0300_rubinetti_sottolavabo.php", "catalogo_0400_canotti_rosoni_eccentrici.php",
             "catalogo_0500_raccorderia.php", "catalogo_0600_ribinetteria_e_valvolame.php",
             "catalogo_0700_tubetti_e_flessibili.php", "catalogo_0800_componenti_bagno.php", "catalogo_0900_design.php"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pianagozzano_it", "pagine.json")


def pulito(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return " ".join(html.unescape(s).replace("\xa0", " ").split())


def leggi(url, categoria, titolo):
    t = requests.get(url, headers=UA, timeout=30).text
    art = []
    for box in re.findall(r'<div class="boxarticolo">(.*?)</p></div>', t, re.S):
        c = re.search(r'<p class="code"[^>]*>(.*?)</p>', box, re.S)
        d = re.search(r'<p class="descrizione">(.*)', box, re.S)
        pdf = re.search(r'href="([^"]+\.pdf)"', box)
        art.append([pulito(c.group(1)) if c else "", pulito(d.group(1)) if d else "", pdf.group(1) if pdf else ""])
    return {"url": url, "titolo": titolo, "categoria": categoria, "articoli": art}


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    da = []
    for cat in CATEGORIE:
        t = requests.get(BASE + cat + "?lingua=1", headers=UA, timeout=30).text
        time.sleep(0.7)
        for href, tit in re.findall(r'href="(catalogo_articoli\.php\?lingua=1&(?:amp;)?articolo=articolo\w+)\s*"[^>]*>(.*?)</a>', t, re.S):
            u = BASE + html.unescape(href)
            if u not in fatte and u not in [x[0] for x in da]:
                da.append((u, cat, pulito(tit)))
    print("gia' lette", len(fatte), "- da leggere", len(da))
    for i, (u, cat, tit) in enumerate(da, 1):
        try:
            pagine.append(leggi(u, cat, tit))
        except Exception as e:
            print("ERRORE", u, e)
        if i % 25 == 0:
            print(i)
        time.sleep(0.7)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    print("pagine", len(pagine), "riquadri", sum(len(p["articoli"]) for p in pagine))


if __name__ == "__main__":
    main()
