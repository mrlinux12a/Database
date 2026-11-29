# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.ghidini-sifoni.it per il catalogo «Ghidini Faustino Bosco».

Scraping educato: elenco delle pagine dalla sitemap pubblica (product-sitemap.xml), una richiesta alla volta, pausa 0,7 s,
User-Agent generico, robots.txt rispettato (le pagine /prodotto/ non sono escluse). Nessun PDF.
Scrive fonti/ghidini_sifoni_it/pagine.json: [{url, titolo, sottotitolo, testo, categorie, tag, righe: [[celle...]]}].
Uso:  py -3.15 fonti/scrape_ghidini.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
SITEMAP = "https://www.ghidini-sifoni.it/product-sitemap.xml"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ghidini_sifoni_it", "pagine.json")


def pulito(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return " ".join(html.unescape(s).replace("\xa0", " ").split())


def leggi(url):
    t = requests.get(url, headers=UA, timeout=30).text
    p = {"url": url}
    m = re.search(r'<h2 class="product-title">(.*?)</h2>', t, re.S)
    p["titolo"] = pulito(m.group(1)) if m else ""
    m = re.search(r'<div class="kw-details-desc">(.*?)</div>', t, re.S)
    if m:
        blocco = m.group(1)
        h = re.search(r"<h2>(.*?)</h2>", blocco, re.S)
        p["sottotitolo"] = pulito(h.group(1)) if h else ""
        p["testo"] = pulito(re.sub(r"<h2>.*?</h2>", "", blocco, flags=re.S))
    else:
        m = re.search(r'woocommerce-product-details__short-description">(.*?)</div>', t, re.S)
        p["sottotitolo"], p["testo"] = "", pulito(m.group(1)) if m else ""
    m = re.search(r'<span class="posted_in">(.*?)</span>', t, re.S)
    p["categorie"] = [pulito(x) for x in re.findall(r'rel="tag">(.*?)</a>', m.group(1))] if m else []
    p["url_categorie"] = re.findall(r'href="([^"]+)"', m.group(1)) if m else []
    m = re.search(r'<span class="tagged_as">(.*?)</span>', t, re.S)
    p["tag"] = [pulito(x) for x in re.findall(r'rel="tag">(.*?)</a>', m.group(1))] if m else []
    righe = []
    m = re.search(r'<div class="shopengine-product-description">(.*?)</div>', t, re.S)
    if m:
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S):
            celle = [pulito(td) for td in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            if any(celle):
                righe.append(celle)
        if not righe:
            p["descrizione_lunga"] = pulito(m.group(1))[:3000]
    p["righe"] = righe
    return p


def main():
    xml = requests.get(SITEMAP, headers=UA, timeout=30).text
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if "/prodotto/" in u and "/en/" not in u]
    print(len(urls), "pagine")
    pagine = []
    if os.path.exists(OUT):                      # ripresa: si rileggono solo le pagine che mancano (errori di rete)
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
        fatte = {p["url"] for p in pagine}
        urls = [u for u in urls if u not in fatte]
        print("gia' lette", len(fatte), "- da leggere", len(urls))
    for i, u in enumerate(urls, 1):
        try:
            pagine.append(leggi(u))
        except Exception as e:                    # una pagina che non risponde resta fuori (si vede nel conteggio)
            print("ERRORE", u, e)
        if i % 25 == 0:
            print(i)
        time.sleep(0.7)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    print("scritte", len(pagine), "pagine in", OUT)


if __name__ == "__main__":
    main()
