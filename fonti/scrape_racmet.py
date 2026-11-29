# -*- coding: utf-8 -*-
"""Legge le pagine di famiglia (HTML, in italiano) di www.racmet.com per il catalogo «Raccorderie Metalliche».

robots.txt di www.racmet.com (2026-11-25): vieta solo /it-it/reserved-area-video-tutorial.aspx -> pagine di famiglia permesse.
Il catalogo online catalog.racmet.com (tabelle con i codici articolo) ha robots.txt «User-agent: * / Disallow: /»: NON si legge.
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico. Nessun PDF.
Scrive fonti/racmet_com/pagine.json: [{url, titolo, testo}] (testo = pagina senza tag, spazi normalizzati).
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_racmet.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "https://www.racmet.com/it-it/"
PAGINE = ["sistemi-di-raccordi-a-pressare-v1.aspx", "inoxpres-acciaio-inox.aspx", "inoxpres-uniko-2.aspx",
          "inoxpres-304l.aspx", "inoxpres-uniko-304l.aspx", "inoxpres-ht.aspx", "inoxpres-gas.aspx", "inoxpres-steam.aspx",
          "steelpres-acciaio-carbonio.aspx", "aes-pres.aspx", "aes-pres-gas.aspx", "aespres-uniko-v1.aspx",
          "aespres-uniko-gas.aspx", "marine-pres.aspx", "attrezzature.aspx", "attrezzature-uniko.aspx",
          "raccordi-a-saldare-e-filettati.aspx", "raccordi-in-acciaio-inossidabile.aspx",
          "raccordi-in-acciaio-al-carbonio.aspx", "collari-e-sistemi-di-fissaggio.aspx", "tappi-ed-accessori.aspx",
          "certificazioni-di-prodotto.aspx", "impianti-gas.aspx"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "racmet_com", "pagine.json")


def pulito(s):
    s = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>|</div>|</tr>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ")
    righe = [" ".join(r.split()) for r in s.split("\n")]
    return "\n".join(r for r in righe if r)


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    da = [BASE + p for p in PAGINE if BASE + p not in fatte]
    print("gia' lette", len(fatte), "- da leggere", len(da))
    for u in da:
        try:
            r = requests.get(u, headers=UA, timeout=40)
            t = r.text
            tit = re.search(r"(?is)<title>(.*?)</title>", t)
            pagine.append({"url": u, "stato": r.status_code, "titolo": pulito(tit.group(1)) if tit else "", "testo": pulito(t)})
        except Exception as e:
            print("ERRORE", u, e)
        time.sleep(0.7)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    print("pagine", len(pagine))


if __name__ == "__main__":
    main()
