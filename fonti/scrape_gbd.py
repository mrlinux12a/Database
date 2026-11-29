# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.gbd.it per il catalogo «GBD SPA».

Il sito (G.B.D. S.p.A., Villa Guardia CO) ha 4 categorie (sistemi in inox, in plastica, per legna e pellet, industriali) ->
pagine di serie (monoparete, tubazione flessibile, ...) -> pagine prodotto («Uniplus PL», «Plasterm PR», «Flexomega FO»...).
Ogni pagina prodotto ha: Descrizione, Caratteristiche Prodotto, Designazioni UNI EN 1856-1 / 14471, Diametro, Finiture
disponibili e dei PDF (presentazione, misure tecniche, DoP: NON aperti).
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico (robots.txt assente: 404). Nessun PDF.
Scrive fonti/gbd_it/pagine.json: [{url, titolo, testo}] (testo = righe della parte centrale della pagina).
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_gbd.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "https://www.gbd.it"
CATEGORIE = ["/prodotti/sistemi-in-inox.html", "/prodotti/sistemi-in-plastica.html",
             "/prodotti/sistemi-per-legna-e-pellet.html", "/prodotti/sistemi-industriali.html"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gbd_it", "pagine.json")


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>", "\n", t)
    t = re.sub(r"(?i)<td[^>]*>|<th[^>]*>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    righe = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    righe = [r for r in righe if r]
    # solo la parte centrale: dal titolo della pagina fino all'indirizzo dell'azienda
    for i, r in enumerate(righe):
        if r == "Home" and i + 1 < len(righe) and righe[i + 1] == "Prodotti":
            righe = righe[i - 2:]
            break
    for i, r in enumerate(righe):
        if r.startswith("G.B.D. Spa"):
            righe = righe[:i]
            break
    return righe


def get(url):
    r = requests.get(url, headers=UA, timeout=30)
    time.sleep(0.7)
    return r.text


def link(t, prefisso):
    return sorted(set(u for u in re.findall(r'href="(%s/[^"#]+\.html)"' % re.escape(prefisso), t)))


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    da = []
    for cat in CATEGORIE:
        serie = link(get(BASE + cat), cat[:-5])
        for s in serie:
            for p in link(get(BASE + s), s[:-5]):
                if BASE + p not in fatte and BASE + p not in da:
                    da.append(BASE + p)
            if BASE + s not in fatte and BASE + s not in da:
                da.append(BASE + s)          # anche la pagina di serie (testo di presentazione)
    print("gia' lette", len(fatte), "- da leggere", len(da))
    for u in da:
        try:
            t = get(u)
            tit = re.search(r"<title>(.*?)</title>", t, re.S)
            pdf = re.findall(r'href="([^"]+\.pdf)"', t)
            pagine.append({"url": u, "titolo": html.unescape(tit.group(1)).strip() if tit else "", "testo": testo(t), "pdf": pdf})
        except Exception as e:
            print("ERRORE", u, e)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    print("pagine", len(pagine))


if __name__ == "__main__":
    main()
