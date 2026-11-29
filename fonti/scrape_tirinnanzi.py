# -*- coding: utf-8 -*-
"""Legge le pagine HTML di www.tirinnanzi.com per il catalogo «Giuseppe Tirinnanzi» (marchio GTL, Legnano).

Il sito ha l'elenco dei prodotti per categoria (/prodotti/categoria/NN?pag=N&num=100): per ogni prodotto titolo (la
descrizione intera, in MAIUSCOLO), «cod. 090400TP1/2» (= codice fornitore del catalogo), pezzi per confezione e il codice a
barre EAN 13 (che e' anche l'indirizzo della pagina prodotto /prodotto/<EAN>). La pagina prodotto ha in piu' la «Scheda
Tecnica»: «ALTERNATIVE» (codici simili) e «MISURE» («mm. 17X4X4»). www.tirinnanzi.com/robots.txt non esiste (404): nessun
divieto. Il sito mostra anche il prezzo: NON viene salvato (regola 7). Nessun PDF (catalogo e supplementi sono PDF: non aperti).
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico.

Scrive fonti/tirinnanzi_com/elenco.json   [{cat, titolo, codice, ean, pezzi, um}]
     e fonti/tirinnanzi_com/pagine.json   {ean: {titolo, codice, scheda: [righe di testo della scheda tecnica]}}
Le pagine prodotto lette sono solo quelle dei codici del CSV del catalogo (CARTELLA_CATALOGHI nel .env).
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_tirinnanzi.py [--solo-elenco]
"""
import csv
import html
import json
import os
import re
import sys
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "https://www.tirinnanzi.com"
QUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(QUI, "tirinnanzi_com")
ELENCO = os.path.join(DIR, "elenco.json")
PAGINE = os.path.join(DIR, "pagine.json")


def get(url):
    for prova in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            time.sleep(0.7)
            if r.status_code == 200:
                return r.text
            print("HTTP", r.status_code, url)
            if r.status_code == 404:
                return None
        except requests.RequestException as e:
            print("errore", e, url)
        time.sleep(5 * (prova + 1))
    return None


def salva(percorso, dati):
    os.makedirs(DIR, exist_ok=True)
    tmp = percorso + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=0)
    for prova in range(10):
        try:
            os.replace(tmp, percorso)
            return
        except PermissionError:          # file aperto da un altro processo (Windows)
            time.sleep(2)


def pulito(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ").split())


def categorie():
    t = get(BASE + "/") or ""
    return sorted(set(re.findall(r'href="/prodotti/categoria/(\d+)"', t)))


def leggi_elenco():
    out = []
    for cat in categorie():
        pag = 1
        while True:
            t = get("%s/prodotti/categoria/%s?pag=%d&num=100" % (BASE, cat, pag))
            if not t:
                break
            righe = t.split('class="row no-gutters riga-prodotto')[1:]
            if not righe:
                break
            for r in righe:
                ean = re.search(r'href="/prodotto/(\d+)"', r)
                tit = re.search(r"<h3>(.*?)<span", r, re.S)
                cod = re.search(r"cod\.\s*([^<]+)</span>", r)
                pz = re.search(r"Pezzi per confezione:\s*([^<]*)<", r)
                um = re.search(r"Unit\S* di misura:\s*([^<]*)<", r)
                out.append({"cat": cat, "titolo": pulito(tit.group(1)) if tit else "", "codice": pulito(cod.group(1)) if cod else "",
                            "ean": ean.group(1) if ean else "", "pezzi": pulito(pz.group(1)) if pz else "",
                            "um": pulito(um.group(1)) if um else ""})
            print("categoria", cat, "pagina", pag, "prodotti", len(righe), "totale", len(out))
            if len(righe) < 100:
                break
            pag += 1
    salva(ELENCO, out)
    return out


def scheda(t):
    """Righe di testo della pagina prodotto dal titolo fino alla fine della scheda tecnica, senza il prezzo."""
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<!--.*?-->", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>|</span>|</dt>|</dd>", "\n", t)
    righe = [" ".join(html.unescape(re.sub(r"<[^>]+>", " ", r)).replace("\xa0", " ").split()) for r in t.split("\n")]
    righe = [r for r in righe if r]
    try:
        i = righe.index("Scheda Tecnica")
    except ValueError:
        return []
    fine = next((j for j in range(i, len(righe)) if righe[j].startswith("Giuseppe Tirinnanzi S.p.A.")), len(righe))
    return [r for r in righe[i + 1:fine] if "€" not in r and "iva esclusa" not in r.lower()]


def codici_catalogo():
    cartella = None
    env = os.path.join(QUI, "..", ".env")
    if os.path.exists(env):
        for riga in open(env, encoding="utf-8"):
            if riga.startswith("CARTELLA_CATALOGHI="):
                cartella = riga.split("=", 1)[1].strip()
    cartella = os.environ.get("CARTELLA_CATALOGHI", cartella)
    with open(os.path.join(cartella, "Giuseppe Tirinnanzi.csv"), encoding="utf-8-sig") as f:
        return {r["Cod. Fornitore"].strip() for r in csv.DictReader(f, delimiter=";")}


def main():
    if os.path.exists(ELENCO) and "--rifai-elenco" not in sys.argv:
        elenco = json.load(open(ELENCO, encoding="utf-8"))
    else:
        elenco = leggi_elenco()
    print("elenco:", len(elenco), "prodotti")
    if "--solo-elenco" in sys.argv:
        return
    voluti = codici_catalogo()
    pagine = json.load(open(PAGINE, encoding="utf-8")) if os.path.exists(PAGINE) else {}
    da_leggere = [p for p in elenco if p["codice"] in voluti and p["ean"] and p["ean"] not in pagine]
    da_leggere = list({p["ean"]: p for p in da_leggere}.values())
    print("codici del catalogo nell'elenco:", len({p["codice"] for p in elenco} & voluti), "di", len(voluti),
          "- da leggere", len(da_leggere))
    for n, p in enumerate(da_leggere, 1):
        t = get("%s/prodotto/%s" % (BASE, p["ean"]))
        if t is None:
            continue
        tit = re.search(r"<title>(.*?)</title>", t, re.S)
        pagine[p["ean"]] = {"titolo": pulito(tit.group(1)).replace(" - Scheda tecnica - Tirinnanzi", "") if tit else "",
                            "codice": p["codice"], "scheda": scheda(t)}
        if n % 50 == 0:
            salva(PAGINE, pagine)
            print(n, "/", len(da_leggere))
    salva(PAGINE, pagine)
    rimasti = [p for p in da_leggere if p["ean"] not in pagine]
    print("fatto; da leggere", len(rimasti))


if __name__ == "__main__":
    main()
