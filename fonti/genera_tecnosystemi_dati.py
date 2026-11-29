# -*- coding: utf-8 -*-
"""Genera arricchimento/cataloghi/tecnosystemi_fonti_dati.py dalle pagine lette con scrape_tecnosystemi.py.

Ogni pagina prodotto di www.tecnosystemi.com ha «CARATTERISTICHE TECNICHE» (righe con «•») e i «Modelli a disposizione»:
per ogni modello il CODICE (= codice fornitore del catalogo), la descrizione in maiuscolo e una tabellina a coppie
«| CHIAVE» / «| valore» (MODELLO, LINE, A [mm], B [mm], L [mm], PORTATA [kg], PESO [kg], SPESSORE RAME [mm]...).
Scrive {codice: (url, titolo, descrizione del sito, {chiave: valore}, [righe «•» della pagina])} solo per i codici del
catalogo. Una tabella che non si legge a coppie (chiavi senza unita' / valori al posto delle chiavi) non si usa.
Uso:  py -3.15 fonti/genera_tecnosystemi_dati.py
"""
import csv
import json
import os
import pprint
import re

QUI = os.path.dirname(os.path.abspath(__file__))
PAGINE = os.path.join(QUI, "tecnosystemi_com", "pagine.json")
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "tecnosystemi_fonti_dati.py")
CSV = r"C:\Users\SAMSUNG\lavoro\flash_express\cataloghi_filtrati\Tecnosystemi.csv"
CHIAVE = re.compile(r"^(?:[A-Z][A-Za-zÀ-Ú.\s/ØxX]*(?:\[[^\]]+\])?|MODELLO|LINE|COLORE|VITE|TASSELLO \[mm\]|CONF\. MIN\. DA)$")


def main():
    with open(CSV, encoding="utf-8-sig") as f:
        codici = {r["Cod. Fornitore"].strip() for r in csv.DictReader(f, delimiter=";")}
    with open(PAGINE, encoding="utf-8") as f:
        pagine = json.load(f)
    dati = {}
    for p in pagine:
        t = p["testo"]
        bullet = [r[1:].strip() for r in t if r.startswith("•")]
        titolo = p["titolo"].replace("Tecnosystemi - ", "")
        i = 0
        while i < len(t):
            r = t[i]
            if r in codici and i + 2 < len(t) and not t[i + 1].startswith("|") and t[i + 2].startswith("|"):
                desc = t[i + 1]
                celle = []
                k = i + 2
                while k < len(t) and t[k].startswith("|"):
                    celle.append(t[k][1:].strip())
                    k += 1
                riga = {}
                if len(celle) % 2 == 0 and all(CHIAVE.match(celle[j]) and "[" in celle[j] or celle[j] in
                                                ("MODELLO", "LINE", "COLORE", "VITE", "CONF. MIN. DA")
                                                for j in range(0, len(celle), 2)):
                    riga = {celle[j]: celle[j + 1] for j in range(0, len(celle), 2)}
                if r not in dati:
                    dati[r] = (p["url"], titolo, desc, riga, bullet)
                i = k
                continue
            i += 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# generato da fonti/genera_tecnosystemi_dati.py: NON modificare a mano\n")
        f.write("# {codice fornitore: (url, titolo della pagina, descrizione del sito, {chiave: valore}, [righe «•» della pagina])}\n")
        f.write("DATI = " + pprint.pformat(dati, width=150, sort_dicts=True) + "\n")
    con_tab = sum(1 for v in dati.values() if v[3])
    print("codici del catalogo", len(codici), "- trovati sul sito", len(dati), "- con tabella", con_tab)


if __name__ == "__main__":
    main()
