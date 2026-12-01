# -*- coding: utf-8 -*-
"""Foto dei codici Tecnogas che la prima ricerca aveva lasciato senza, ma che SONO nella tabella sku di una pagina prodotto
di www.tecnogas.net (lette da scrape_tecnogas.py: fonti/tecnogas_net/pagine.json, «varianti» con lo sku a 11 cifre).

Per ogni pagina si rilegge l'HTML e si prende la foto principale (data-large_image della galleria WooCommerce). Il codice
prende la foto solo se e' nella tabella sku di QUELLA pagina (affidabilita' «alta», come le altre foto Tecnogas). Le pagine
di RICAMBI («Ricambi per gruppi manometrici», «Ricambi per pompe», ...) hanno una foto generica che non mostra il singolo
ricambio: i loro codici restano senza foto (nota in senza_foto.txt). Una pagina con piu' foto diverse nella galleria non si
usa (non si sa quale variante mostrano): i codici restano senza foto.
robots.txt di tecnogas.net: nessun divieto per /prodotto/. Una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Uso:  py -3.15 fonti/foto_tecnogas_sku.py
"""
import html
import json
import os
import re
import sys
import time

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import foto_comune as fc  # noqa: E402

CAT = "Tecnogas"
PAGINE = os.path.join(QUI, "tecnogas_net", "pagine.json")


def main():
    pagine = json.load(open(PAGINE, encoding="utf-8"))
    mappa = fc.leggi_mappa(CAT)
    arts = {a[0]: a[1] for a in fc.articoli(CAT)}
    senza = set(arts) - set(mappa)
    per_pagina = {}
    for y in pagine:
        for v in y["varianti"]:
            s = str(v.get("sku", "")).lstrip("0")
            if s in senza:
                per_pagina.setdefault(y["url"], set()).add(s)
    print("codici senza foto nelle tabelle sku", sum(len(v) for v in per_pagina.values()), "in", len(per_pagina), "pagine")
    nuove, ko, note, usati = {}, [], {}, {}
    files = os.path.join(fc.cartella(CAT), "_file")
    for url, codici in sorted(per_pagina.items()):
        titolo = next(y["titolo"] for y in pagine if y["url"] == url)
        if re.match(r"(?i)ricambi", titolo):
            for c in codici:
                note[c] = "codice nella tabella della pagina %s, ma la foto e' generica (ricambi): non usata" % url
            continue
        t = requests.get(url, headers={"User-Agent": fc.UA}, timeout=60).text
        time.sleep(0.7)
        tabella = {s.lstrip("0") for s in re.findall(r'<tr id="(\d+[A-Z0-9]*)"', t)}
        foto = []
        for f in re.findall(r'data-large_image="([^"]+)"', t):
            f = html.unescape(f)
            if f not in foto:
                foto.append(f)
        if len(foto) != 1:
            for c in codici:
                note[c] = "pagina %s con %d foto diverse: non si sa quale e' la variante" % (url, len(foto))
            print("  ", url, "foto:", len(foto))
            continue
        nome = fc.nome_unico(CAT, foto[0], usati)     # WordPress ripete i nomi (1-1.jpg) in mesi diversi
        usati[nome] = foto[0]
        esito = fc.scarica(foto[0], os.path.join(files, nome))
        if esito is not True:
            ko.append(foto[0])
            print("  non scaricata", foto[0], esito)
            continue
        for c in codici:
            if c in tabella:
                nuove[c] = {"file": "_file/" + nome, "url": foto[0], "pagina": url, "affidabilita": "alta"}
            else:
                note[c] = "codice non nella tabella HTML della pagina %s" % url
        print("  ", url, len(codici), "codici ->", nome)
    n = fc.aggiungi(CAT, nuove, ko)
    # riscrive le note di chi resta senza: nota nuova per chi e' stato guardato ora, vecchia per gli altri
    vecchie = {}
    sf = os.path.join(fc.cartella(CAT), "senza_foto.txt")
    for r in open(sf, encoding="utf-8").read().splitlines():
        if r and not r.startswith("#"):
            c, d, nota = (r.split(";") + ["", ""])[:3]
            vecchie[c] = (d, nota)
    for c, nota in note.items():
        vecchie[c] = (arts.get(c, ""), nota)
    fc.senza(CAT, vecchie)
    print("aggiunte", n, "- non scaricate", len(ko), "- lasciate senza (ricambi / piu' foto)", len(note))


if __name__ == "__main__":
    main()
