# -*- coding: utf-8 -*-
"""Legge le pagine di FAMIGLIA (HTML, in italiano) di www.tece.com per il catalogo «Tece».

Il sito (TECE GmbH, Emsdetten; Drupal) non ha pagine per numero d'articolo: le pagine /it/... sono pagine di gamma
(TECEsquare, TECEdrainline, TECEflex, TECEfloor...) con testo, caratteristiche e a volte tabelle; schede, listini e
cataloghi sono PDF (NON aperti). robots.txt permette tutto tranne /core/, /profiles/, /admin/, /search/...
Scraping educato: una richiesta alla volta, pausa 1 s, User-Agent generico. URL dalla sitemap (sitemap.xml?page=1..5),
solo /it/ e senza magazine, servizi (brochure PDF), azienda, privacy, referenze, bim.
Scrive fonti/tece_com/pagine.json: [{url, titolo, testo}] (testo = righe della parte centrale). Ripresa: rilancia finche'
«da leggere 0».
Uso:  py -3.15 fonti/scrape_tece.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tece_com", "pagine.json")
ESCLUSI = re.compile(r"/it/(?:magazine|magazin|servizi|azienda|informativa|termini|note-legali|referenze|contatti|news|"
                     r"tuincentrum|design-creation|project-planning|installazione-assemblaggio)\b|/bim$")


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>", "\n", t)
    t = re.sub(r"(?i)<td[^>]*>|<th[^>]*>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    righe = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    return [r for r in righe if r]


def get(url):
    r = requests.get(url, headers=UA, timeout=60)
    time.sleep(1.0)
    return r


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    urls = []
    for n in range(1, 6):
        t = get("https://www.tece.com/sitemap.xml?page=%d" % n).text
        urls += [u for u in re.findall(r"<loc>([^<]+)</loc>", t) if "/it/" in u and not ESCLUSI.search(u)]
    da = [u for u in dict.fromkeys(urls) if u not in fatte]
    print("gia' lette", len(fatte), "- da leggere", len(da))
    for u in da:
        try:
            r = get(u)
            if r.status_code != 200:
                print("HTTP", r.status_code, u)
                continue
            t = r.text
            tit = re.search(r"<title>(.*?)</title>", t, re.S)
            pagine.append({"url": u, "titolo": html.unescape(tit.group(1)).strip() if tit else "", "testo": testo(t)})
        except Exception as e:
            print("ERRORE", u, e)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)
    print("pagine", len(pagine))


if __name__ == "__main__":
    main()
