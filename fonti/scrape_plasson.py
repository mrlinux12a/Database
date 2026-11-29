# -*- coding: utf-8 -*-
"""Legge le pagine di FAMIGLIA (HTML, in italiano) di www.plasson.it per il catalogo «Plasson».

Il sito (Plasson Italia, CMS «indx.php») ha tre livelli: sezione (/compressione, /elettrofusione, /ghisa) -> serie
(/compressione/serie-uno) -> famiglia (/compressione/serie-uno/10150-gomito-90-uno-filettato-femmina). La pagina di
famiglia elenca i codici («Cod. Mistral: 1015U0020005» = codice fornitore del catalogo) con la «TABELLA DIMENSIONI»
(d x Rp, A, l, E, PN, peso) e una scheda per codice (Materiale, SDR, D. Nom. Principale, P.Nominale Acqua/Gas...).
Schede tecniche e certificati sono PDF (NON aperti). www.plasson.it/robots.txt non esiste (risponde «Errore percorso»):
nessun divieto. Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Scrive fonti/plasson_it/pagine.json: [{url, titolo, testo}]. Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_plasson.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "https://www.plasson.it"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plasson_it", "pagine.json")
SEZIONI = ["/compressione", "/elettrofusione", "/ghisa"]


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>", "", t)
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


def figli(url, html_):
    pref = url[len(BASE):].rstrip("/") + "/"
    out = []
    for h in re.findall(r'href="(%s[^"#?]+)"' % re.escape(pref), html_):
        if h.count("/") == pref.count("/"):
            out.append(BASE + html.unescape(h))
    return list(dict.fromkeys(out))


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
    famiglie = []
    for s in SEZIONI:
        r = get(BASE + s)
        serie = figli(BASE + s, r.text) if r is not None else []
        print(s, "serie", len(serie), flush=True)
        for u in serie:
            r = get(u)
            if r is None or r.status_code != 200:
                continue
            famiglie += figli(u, r.text)
    da = [u for u in dict.fromkeys(famiglie) if u not in fatte]
    print("famiglie", len(set(famiglie)), "- gia' lette", len(fatte), "- da leggere", len(da), flush=True)
    for i, u in enumerate(da, 1):
        r = get(u)
        if r is None or r.status_code != 200:
            print("HTTP", r.status_code if r is not None else "-", u)
            continue
        m = re.search(r"(?s)<title>(.*?)</title>", r.text)
        pagine.append({"url": u, "titolo": html.unescape(m.group(1)).strip() if m else "", "testo": testo(r.text)})
        if i % 25 == 0:
            salva(pagine)
            print(i, "/", len(da), flush=True)
    salva(pagine)
    print("fatto: pagine", len(pagine))


if __name__ == "__main__":
    main()
