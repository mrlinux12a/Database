# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.euroacque.it per il catalogo «Euroacque».

Scraping educato: elenco delle pagine dalla sitemap pubblica (portfolio-sitemap.xml, solo /prodotto/), una richiesta alla
volta, pausa 0,7 s, User-Agent generico, robots.txt rispettato (nessuna esclusione). Nessun PDF (le «Schede tecniche» sono
PDF e non si aprono senza il permesso dell'utente).
Scrive fonti/euroacque_it/pagine.json: [{url, titolo, sottotitolo, testo}]. Ripresa: rilegge solo le pagine mancanti.
Uso:  py -3.15 fonti/scrape_euroacque.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
SITEMAP = "https://www.euroacque.it/portfolio-sitemap.xml"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "euroacque_it", "pagine.json")


def righe(blocco):
    b = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", blocco)
    b = re.sub(r"<(br|/p|/tr|/li|/h\d|/div)[^>]*>", "\n", b)
    b = re.sub(r"<t[dh][^>]*>", " | ", b)
    b = html.unescape(re.sub(r"<[^>]+>", "", b)).replace("\xa0", " ")
    return [" ".join(x.split()) for x in b.split("\n") if x.strip()]


def leggi(url):
    t = requests.get(url, headers=UA, timeout=30).text
    p = {"url": url}
    # il contenuto sta tra il primo «Torna alla categoria» e il secondo
    rr = righe(t)
    try:
        i = rr.index("Torna alla categoria")
        j = rr.index("Torna alla categoria", i + 1)
        corpo = rr[i + 1:j]
    except ValueError:
        corpo = rr
    p["titolo"] = corpo[0] if corpo else ""
    p["sottotitolo"] = corpo[1] if len(corpo) > 1 else ""
    p["testo"] = [x for x in corpo[2:] if x != "Scheda tecnica (PDF)"]
    p["pdf"] = sorted(set(re.findall(r'href="([^"]+\.pdf)"', t, re.I)))
    return p


def main():
    xml = requests.get(SITEMAP, headers=UA, timeout=30).text
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if "/prodotto/" in u]
    print(len(urls), "pagine")
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
        fatte = {p["url"] for p in pagine}
        urls = [u for u in urls if u not in fatte]
        print("gia' lette", len(fatte), "- da leggere", len(urls))
    for i, u in enumerate(urls, 1):
        try:
            pagine.append(leggi(u))
        except Exception as e:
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
