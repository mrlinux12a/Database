# -*- coding: utf-8 -*-
"""Foto delle VARIANTI di www.ercos.it per il catalogo «Ercos - Ponsi» (i codici che la prima ricerca delle foto aveva
lasciato senza: aveva letto solo la variante mostrata all'apertura della pagina).

Per ogni codice senza foto che e' una variante gia' letta da scrape_ercos.py (fonti/ercos_it/pagine.json) si rifa' la stessa
richiesta che fa la pagina quando si sceglie quella variante (POST onSelectAttribute): la risposta JSON ha
variant.main = le immagini della variante, con il nome originale del file uguale al codice («BNSOFXSF25_01.jpg») e il nome
sul disco del sito (/storage/app/uploads/public/656/0b4/ef5/6560b4ef5743f860295981.jpg). Si prende la prima immagine
«main» SOLO se la risposta e' proprio quella variante (variant.code == codice): affidabilita' «alta».
robots.txt di ercos.it: nessun divieto. Una richiesta alla volta, pausa 0,7 s, User-Agent generico. Nessun PDF.
Aggiunge a foto/Ercos - Ponsi/mappa.json (le voci che c'erano restano) e toglie i codici trovati da senza_foto.txt.
Uso:  py -3.15 fonti/foto_ercos_varianti.py
"""
import ast
import json
import os
import sys
import time

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import foto_comune as fc  # noqa: E402

CAT = "Ercos - Ponsi"
PAGINE = os.path.join(QUI, "ercos_it", "pagine.json")
CACHE = os.path.join(QUI, "ercos_it", "foto_varianti.json")


def lista(x):
    if isinstance(x, list):
        return x
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except (ValueError, SyntaxError):
            return []
    return []


def main():
    pagine = json.load(open(PAGINE, encoding="utf-8"))
    mappa = fc.leggi_mappa(CAT)
    tutti = {a[0] for a in fc.articoli(CAT)}
    senza = tutti - set(mappa)
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    h = {"User-Agent": fc.UA, "X-OCTOBER-REQUEST-HANDLER": "onSelectAttribute", "X-Requested-With": "XMLHttpRequest"}
    lavori = []
    for x in pagine:
        keys = list(x.get("chiavi") or {})
        for v in x.get("varianti") or []:
            if v["code"] in senza and keys:
                lavori.append((x, keys, v))
    print("codici senza foto", len(senza), "- varianti note da chiedere", len(lavori), flush=True)
    for i, (x, keys, v) in enumerate(lavori, 1):
        if v["code"] in cache:
            continue
        attr = dict(x.get("default") or {})
        attr.update({k: v["values"].get(k) for k in keys[:-1]})
        try:
            r = requests.post(x["url"], headers=h, timeout=30, data={
                "product_id": x["product_id"], "variant_attributes": json.dumps(attr, ensure_ascii=False),
                "variant_key": keys[-1], "variant_value": v["values"].get(keys[-1])})
            d = r.json()
            var = d.get("variant") if isinstance(d, dict) else None
            if isinstance(var, dict) and var.get("code") == v["code"]:
                main_ = [m for m in lista(var.get("main")) if str(m.get("content_type", "")).startswith("image/")]
                cache[v["code"]] = {"pagina": x["url"], "immagini": [[m["disk_name"], m.get("file_name")] for m in main_]}
            else:
                cache[v["code"]] = {"pagina": x["url"], "immagini": [], "nota": "la risposta non e' questa variante"}
        except Exception as e:  # noqa: BLE001
            print("  errore", v["code"], e, flush=True)
        time.sleep(0.7)
        if i % 25 == 0:
            json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print(i, "/", len(lavori), flush=True)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    nuove, ko = {}, []
    files = os.path.join(fc.cartella(CAT), "_file")
    for cod, c in cache.items():
        if cod in mappa or not c["immagini"]:
            continue
        disk, orig = c["immagini"][0]
        url = "https://www.ercos.it/storage/app/uploads/public/%s/%s/%s/%s" % (disk[:3], disk[3:6], disk[6:9], disk)
        esito = fc.scarica(url, os.path.join(files, disk))
        if esito is True:
            nuove[cod] = {"file": "_file/" + disk, "url": url, "pagina": c["pagina"], "affidabilita": "alta",
                          "nome_originale": orig}
        else:
            ko.append(url)
            print("  non scaricata", cod, url, esito, flush=True)
    n = fc.aggiungi(CAT, nuove, ko)
    print("aggiunte alla mappa", n, "- non scaricate", len(ko), "- senza immagine nella variante",
          sum(1 for c in cache.values() if not c["immagini"]))


if __name__ == "__main__":
    main()
