# -*- coding: utf-8 -*-
"""Genera arricchimento/cataloghi/piana_fonti_dati.py da fonti/pianagozzano_it/pagine.json (scritto da scrape_piana.py).

ART = {chiave: [(descrizione del sito, url della pagina, finitura della variante o ""), ...]}
chiave = numero d'articolo Piana senza spazi e senza la sigla di finitura: «Art. 0160 S B» -> "0160SB",
«Art. 0526 S SB» -> "0526S" (finitura "SB"), «Art. 0320 0322 B» -> "0320B" e "0322B", «Art. 0250-0270» -> "0250" e "0270".
Uso:  py -3.15 fonti/genera_piana_dati.py
"""
import json
import os
import pprint
import re

QUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(QUI, "pianagozzano_it", "pagine.json")
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "piana_fonti_dati.py")
FINITURE = {"SB", "NI"}


def chiavi(art):
    t = re.sub(r"^Art\.\s*", "", art).strip()
    m = re.match(r"(\d{4})(?:\s*-\s*|\s+)(\d{4})\b\s*(.*)$", t)
    if m:
        numeri, resto = [m.group(1), m.group(2)], m.group(3)
    else:
        m = re.match(r"(\d{4})\s*(.*)$", t)
        numeri, resto = [m.group(1)], m.group(2)
    tok = resto.split()
    fin = "".join(x for x in tok if x in FINITURE)
    lettere = "".join(x for x in tok if x not in FINITURE)
    return [n + lettere for n in numeri], fin


def main():
    with open(SRC, encoding="utf-8") as f:
        pagine = json.load(f)
    art = {}
    for p in pagine:
        for a, d, _pdf in p["articoli"]:
            ks, fin = chiavi(a)
            for k in ks:
                v = (d, p["url"], fin)
                if v not in art.setdefault(k, []):
                    art[k].append(v)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# GENERATO da fonti/genera_piana_dati.py (pagine HTML www.pianagozzano.it): non modificare a mano.\n")
        f.write("ART = ")
        f.write(pprint.pformat(art, width=140, sort_dicts=True))
        f.write("\n")
    print(len(art), "chiavi")


if __name__ == "__main__":
    main()
