# -*- coding: utf-8 -*-
"""Da fonti/ghidini_sifoni_it/pagine.json (scrape_ghidini.py) scrive arricchimento/cataloghi/ghidini_faustino_bosco_fonti_dati.py
con le sole righe delle tabelle del sito che hanno un codice del catalogo «Ghidini Faustino Bosco».
Il codice del sito puo' avere dopo uno spazio «●» / «○» (nero / bianco opaco, legenda dei colori): si toglie.
Uso:  py -3.15 fonti/genera_ghidini_dati.py "<percorso del CSV del catalogo>"
"""
import csv
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "ghidini_faustino_bosco_fonti_dati.py")


def main(csv_path):
    with open(os.path.join(QUI, "ghidini_sifoni_it", "pagine.json"), encoding="utf-8") as f:
        pagine = json.load(f)
    with open(csv_path, encoding="utf-8-sig") as f:
        codici = {r["Cod. Fornitore"].strip() for r in csv.DictReader(f, delimiter=";")}
    righe = {}
    pag = {}
    for p in pagine:
        intest = p["righe"][0] if p["righe"] and p["righe"][0][0].upper().startswith("ART") else None
        for r in p["righe"]:
            if r is intest or not r or not r[0].strip():
                continue
            c = r[0].replace("●", "").replace("○", "").strip()
            if c in codici and c not in righe:
                d = dict(zip(intest, r)) if intest else {}
                righe[c] = (p["url"], d.get("Descrizione", ""), d.get("Misura", ""))
                pag[p["url"]] = (p["titolo"], p.get("sottotitolo", ""), p.get("testo", ""), tuple(p["tag"]),
                                 tuple(p["categorie"]))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write('"""Generato da fonti/genera_ghidini_dati.py dalle pagine HTML di www.ghidini-sifoni.it/prodotto/… (lette il '
                '2026-11-23).\nPAGINE: url -> (titolo, sottotitolo, testo, tag = materiali, categorie);  CODICI: codice fornitore '
                '-> (url, colonna «Descrizione», colonna «Misura»)."""\n\n')
        f.write("PAGINE = {\n")
        for u in sorted(pag):
            f.write("    %r: %r,\n" % (u, pag[u]))
        f.write("}\n\nCODICI = {\n")
        for c in sorted(righe):
            f.write("    %r: %r,\n" % (c, righe[c]))
        f.write("}\n")
    print(len(righe), "codici su", len(codici), "-", len(pag), "pagine; mancano:", sorted(codici - set(righe)))


if __name__ == "__main__":
    main(sys.argv[1])
