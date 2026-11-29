# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.tecnosystemi.com per il catalogo «Tecnosystemi».

Il sito (WordPress + Yoast) ha una pagina per prodotto (/prodotti/<nome>/) con «CARATTERISTICHE TECNICHE» (testo) e
«Modelli a disposizione»: per ogni modello il CODICE (= codice fornitore del catalogo, es. B-11130062), la descrizione
in maiuscolo e una tabellina (MODELLO, A [mm], B [mm], …). Schede tecniche e certificazioni sono PDF (NON aperti).
robots.txt: «Disallow:» vuoto (tutto permesso tranne /wp/wp-admin/). URL dalle products-sitemap*.xml, solo /prodotti/.
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Scrive fonti/tecnosystemi_com/pagine.json: [{url, titolo, testo}] (testo = righe tra il titolo e «Soluzioni su misura»).
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_tecnosystemi.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tecnosystemi_com", "pagine.json")
MARCHI = {"smart-clima", "toolsplit", "showgas"}          # le tre Linee del catalogo


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>|<form.*?</form>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>", "\n", t)
    t = re.sub(r"(?i)<td[^>]*>|<th[^>]*>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    righe = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    return [r for r in righe if r]


def get(url):
    for prova in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            time.sleep(0.7)
            return r
        except requests.RequestException as e:
            print("errore", e, url)
            time.sleep(5)
    return None


def salva(pagine):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=0)
    for prova in range(5):
        try:
            os.replace(tmp, OUT)
            return
        except PermissionError:
            time.sleep(2)


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    # elenco /prodotti/page/N/: ogni scheda ha le classi «brands-<marchio>» -> solo i marchi del catalogo
    # (il sito ha 1.432 pagine prodotto e risponde in ~5 s: leggerle tutte richiederebbe ore)
    elenco = os.path.join(os.path.dirname(OUT), "elenco.json")
    marchi = {}
    if os.path.exists(elenco):
        with open(elenco, encoding="utf-8") as f:
            marchi = json.load(f)
    else:
        n = 1
        while True:
            r = get("https://www.tecnosystemi.com/prodotti/" + ("page/%d/" % n if n > 1 else ""))
            if r is None or r.status_code != 200:
                break
            schede = list(re.finditer(r'class="(chip-news post-\d+[^"]*)"', r.text))
            if not schede:
                break
            for m in schede:
                h = re.search(r'href="(https://www\.tecnosystemi\.com/prodotti/[^"]+)"', r.text[m.end():m.end() + 3000])
                if h:
                    marchi[h.group(1)] = re.findall(r"brands-([\w-]+)", m.group(1))
            n += 1
            if n % 20 == 0:
                print("elenco pagina", n, len(marchi), flush=True)
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(elenco, "w", encoding="utf-8") as f:
            json.dump(marchi, f, ensure_ascii=False, indent=0)
    urls = [u for u, b in marchi.items() if set(b) & MARCHI]
    da = [u for u in dict.fromkeys(urls) if u not in fatte]
    print("prodotti nell'elenco", len(marchi), "- dei marchi del catalogo", len(urls), "- gia' lette", len(fatte),
          "- da leggere", len(da), flush=True)
    for i, u in enumerate(da, 1):
        r = get(u)
        if r is None or r.status_code != 200:
            print("HTTP", r.status_code if r is not None else "-", u)
            continue
        m = re.search(r"(?s)<title>(.*?)</title>", r.text)
        righe = testo(r.text)
        try:
            fine = righe.index("Soluzioni su misura")
        except ValueError:
            fine = len(righe)
        righe = righe[:fine]
        pagine.append({"url": u, "titolo": html.unescape(m.group(1)).strip() if m else "", "testo": righe})
        if i % 25 == 0:
            salva(pagine)
            print(i, "/", len(da), flush=True)
    salva(pagine)
    print("fatto: pagine", len(pagine))


if __name__ == "__main__":
    main()
