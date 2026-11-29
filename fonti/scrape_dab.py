# -*- coding: utf-8 -*-
"""Legge le pagine di GAMMA (HTML, in italiano) di www.dabpumps.com per il catalogo «DAB Pumps».

Il sito (DAB Pumps S.p.A., Mestrino PD; Adobe AEM) ha una pagina per gamma (/it_it/prodotti/catalogo/<categoria>/<gamma>):
testo, componenti («Cassa in acciaio AISI 304», «Corpo pompa in ghisa…») e un riquadro «Specifiche tecniche» (portata,
prevalenza, temperatura del liquido, pressione di esercizio, grado di protezione, classe di isolamento). Nessuna tabella
per codice; schede tecniche, manuali e dichiarazioni sono PDF (NON aperti).
robots.txt: «Allow: /» (anche per ClaudeBot). URL dalla sitemap it-sitemap.xml, solo /it_it/prodotti/catalogo/.
Scraping educato: una richiesta alla volta, pausa 1 s, User-Agent generico.
Scrive fonti/dabpumps_com/pagine.json: [{url, titolo, testo}] (testo fino a «Tutto il supporto che ti serve»).
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_dab.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dabpumps_com", "pagine.json")


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>|<!--.*?-->", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>", "\n", t)
    t = re.sub(r"(?i)<td[^>]*>|<th[^>]*>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    righe = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    return [r for r in righe if r]


def get(url):
    for prova in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=90)
            time.sleep(1.0)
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
    r = get("https://www.dabpumps.com/it-sitemap.xml")
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", r.text) if "/it_it/prodotti/catalogo/" in u]
    da = [u for u in dict.fromkeys(urls) if u not in fatte]
    print("pagine catalogo", len(set(urls)), "- gia' lette", len(fatte), "- da leggere", len(da), flush=True)
    for i, u in enumerate(da, 1):
        r = get(u)
        if r is None or r.status_code != 200:
            print("HTTP", r.status_code if r is not None else "-", u)
            continue
        m = re.search(r"(?s)<title>(.*?)</title>", r.text)
        righe = testo(r.text)
        try:
            righe = righe[:righe.index("Tutto il supporto che ti serve")]
        except ValueError:
            pass
        pagine.append({"url": u, "titolo": html.unescape(m.group(1)).strip() if m else "", "testo": righe})
        if i % 20 == 0:
            salva(pagine)
            print(i, "/", len(da), flush=True)
    salva(pagine)
    print("fatto: pagine", len(pagine))


if __name__ == "__main__":
    main()
