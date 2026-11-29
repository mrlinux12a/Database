# -*- coding: utf-8 -*-
"""Genera arricchimento/cataloghi/plasson_fonti_dati.py dalle pagine lette con scrape_plasson.py.

Per ogni codice del catalogo che compare nella «TABELLA DIMENSIONI» VISIBILE di una pagina di famiglia di www.plasson.it
scrive {codice: (url, serie, famiglia, {colonna: valore})}. Le «schede» per codice (Peso [g], Materiale, SDR, Pack,
D. Nom. Principale, P.Nominale Acqua) stanno dentro un commento HTML (non si vedono sulla pagina) e hanno gli stessi
valori segnaposto per prodotti diversi (Materiale PE100, 440 pezzi, D. Nom. 20...): NON si usano.
Uso:  py -3.15 fonti/genera_plasson_dati.py
"""
import csv
import json
import os
import pprint
import re

QUI = os.path.dirname(os.path.abspath(__file__))
PAGINE = os.path.join(QUI, "plasson_it", "pagine.json")
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "plasson_fonti_dati.py")
CSV = r"C:\Users\SAMSUNG\lavoro\flash_express\cataloghi_filtrati\Plasson.csv"


def main():
    with open(CSV, encoding="utf-8-sig") as f:
        codici = {r["Cod. Fornitore"].strip() for r in csv.DictReader(f, delimiter=";")}
    with open(PAGINE, encoding="utf-8") as f:
        pagine = json.load(f)
    dati = {}
    for p in pagine:
        t = p["testo"]
        if "TABELLA DIMENSIONI" not in t:
            continue
        serie = t[t.index("Home") + 2] if "Home" in t and t.index("Home") + 2 < len(t) else ""
        famiglia = re.sub(r"\s*\(\d+ articol[oi]\)$", "", next((r for r in t[1:15] if re.match(r"^\w+ - ", r)), p["titolo"]))
        j = t.index("TABELLA DIMENSIONI")
        hdr = []
        k = j + 2
        while k < len(t) and t[k].startswith("|"):
            v = t[k][1:].strip()
            if v in codici:
                break
            hdr.append(v)
            k += 1
        hdr = [h for h in hdr if h]
        if not hdr or hdr[0] != "Prodotto":
            continue
        n = len([h for h in hdr if h != "DWG"])
        while k < len(t):
            m = re.match(r"^\| (\S+)$", t[k])
            if m and m.group(1) in codici:
                celle = []
                q = k + 1
                while q < len(t) and len(celle) < n - 1 and t[q].startswith("|"):
                    celle.append(t[q][1:].strip())
                    q += 1
                riga = dict(zip(hdr[1:], celle))
                riga = {a: b for a, b in riga.items() if b and a != "DWG"}
                if m.group(1) not in dati:
                    dati[m.group(1)] = (p["url"], serie, famiglia, riga)
                k = q
            else:
                k += 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# generato da fonti/genera_plasson_dati.py: NON modificare a mano\n")
        f.write("# {codice fornitore: (url della pagina di famiglia, serie, famiglia, {colonna della TABELLA DIMENSIONI: valore})}\n")
        f.write("DATI = " + pprint.pformat(dati, width=150, sort_dicts=True) + "\n")
    print("codici del catalogo", len(codici), "- trovati sul sito", len(dati))


if __name__ == "__main__":
    main()
