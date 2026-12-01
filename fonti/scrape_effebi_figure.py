# -*- coding: utf-8 -*-
"""Legge le pagine prodotto HTML di www.effebi.com (sitemap, /ita/prodotti/<categoria>/<gamma>) e ne salva la sezione
«Figure»: per ogni riquadro la didascalia («Art. 0101»), la descrizione («F/F con leva in alluminio da 1/8” a 3”») e
l'immagine grande (href del riquadro, /media/<n>/w-1024/...). Serve a foto_effebi.py.

robots.txt di effebi.com: nessun divieto. Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Si usa curl (il server chiude la connessione TLS di Python/requests). Nessun PDF.
Scrive fonti/effebi_com/figure.json = {url pagina: {"titolo": ..., "figure": [[didascalia, descrizione, url immagine]]}}
con ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_effebi_figure.py
"""
import html
import json
import os
import re
import subprocess
import time

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "effebi_com", "figure.json")
UA = "Mozilla/5.0 (compatible; db-serio-foto)"
# pagine usate da effebi_fonti.py che la sitemap non elenca
EXTRA = ["https://www.effebi.com/ita/prodotti/raccordi/tof-push", "https://www.effebi.com/ita/prodotti/raccordi/tof-push-ot"]


def scarica(url):
    r = subprocess.run(["curl", "-sS", "-L", "-m", "60", "-A", UA, url], capture_output=True)
    if r.returncode:
        raise OSError(r.stderr.decode("utf-8", "replace")[:200])
    return r.stdout.decode("utf-8", "replace")


def testo(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def figure(t):
    out = []
    for m in re.finditer(r'<a class="card-wrapper card-wrapper--products-grid" href="([^"]+)"\s+data-fancybox="figure"'
                         r'(.*?)</a>', t, re.S):
        blocco = m.group(2)
        tit = re.search(r'card__caption-title[^>]*>(.*?)</h2>', blocco, re.S)
        des = re.search(r'card__caption-description">(.*?)</div>', blocco, re.S)
        out.append([testo(tit.group(1)) if tit else "", testo(des.group(1)) if des else "", html.unescape(m.group(1))])
    return out


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fatte = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    sm = scarica("https://www.effebi.com/sitemap.xml")
    pagine = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm) if "/ita/prodotti/" in u and u.count("/") >= 6
              and not u.endswith("/")]
    pagine += [u for u in EXTRA if u not in pagine]
    da = [u for u in pagine if u not in fatte]
    print("pagine", len(pagine), "- gia' lette", len(pagine) - len(da), "- da leggere", len(da), flush=True)
    for i, u in enumerate(da, 1):
        try:
            t = scarica(u)
            tit = re.search(r"<title>(.*?)</title>", t, re.S)
            fatte[u] = {"titolo": testo(tit.group(1)) if tit else "", "figure": figure(t)}
        except Exception as e:  # noqa: BLE001
            print("errore", u, e, flush=True)
        if i % 20 == 0 or i == len(da):
            json.dump(fatte, open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            os.replace(OUT + ".tmp", OUT)
            print(i, "/", len(da), flush=True)
        time.sleep(0.7)
    json.dump(fatte, open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    os.replace(OUT + ".tmp", OUT)
    print("da leggere", len([u for u in pagine if u not in fatte]))


if __name__ == "__main__":
    main()
