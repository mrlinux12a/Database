# -*- coding: utf-8 -*-
"""Dal file grezzo fonti/ercos_it/pagine.json (scrape_ercos.py) scrive arricchimento/cataloghi/ercos_ponsi_fonti_dati.py con
le sole varianti il cui codice e' un codice fornitore del catalogo «Ercos - Ponsi»:
    DATI = {codice: {"url", "titolo", "valori": {chiave del selettore: valore}, "righe": [caratteristiche tecniche]}}
Il codice e' quello che la pagina mostra per la variante («Codice: BPMAROSTON7080») = codice fornitore del catalogo.
Un prodotto senza varianti ha un solo codice (quello della pagina) e le righe della pagina.
Uso:  py -3.15 fonti/genera_ercos_dati.py "<cartella dei CSV>\\Ercos - Ponsi.csv"
"""
import csv
import html
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
GREZZO = os.path.join(QUI, "ercos_it", "pagine.json")
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "ercos_ponsi_fonti_dati.py")


def caratteristiche(righe):
    """Le righe «• Chiave: valore» (e «• testo») delle caratteristiche tecniche, fino a «Informazioni tecniche»."""
    out = []
    for r in righe:
        if r.startswith("Informazioni tecniche"):
            break
        if r.startswith("•") or out and not r.startswith(("Codice", "Finitura:", "Misura:", "Dimensione:")) and \
                re.match(r"^[A-Z]{1,3}:\s", r):
            out.append(r.lstrip("• ").strip())
    return out


def main():
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        codici = {r["Cod. Fornitore"].strip() for r in csv.DictReader(f, delimiter=";")}
    with open(GREZZO, encoding="utf-8") as f:
        pagine = json.load(f)
    dati = {}
    doppi = {}
    for p in pagine:
        tit = html.unescape(re.sub(r"\s*\|\s*Ercos.*$", "", p["titolo"])).strip()
        varianti = p["varianti"] or [{"code": p["codice"], "values": {}, "testo": p["testo"]}]
        for v in varianti:
            c = (v.get("code") or "").strip()
            if c not in codici:
                continue
            righe = caratteristiche(v["testo"]) if p["varianti"] else caratteristiche(p["testo"])
            d = {"url": p["url"], "titolo": tit, "valori": v.get("values") or {}, "righe": righe}
            if c in dati and dati[c] != d:
                doppi.setdefault(c, [dati[c]["url"]]).append(p["url"])
            dati.setdefault(c, d)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# GENERATO da fonti/genera_ercos_dati.py dalle pagine HTML di www.ercos.it: non modificare a mano.\n")
        f.write("DATI = {\n")
        for c in sorted(dati):
            f.write("    %r: %r,\n" % (c, dati[c]))
        f.write("}\n")
        f.write("# codici presenti in piu' pagine (si usa la prima)\nDOPPI = %r\n" % doppi)
    print("codici del catalogo", len(codici), "- trovati sul sito", len(dati), "- in piu' pagine", len(doppi))
    mancano = sorted(codici - set(dati))
    print("non trovati", len(mancano), mancano[:80])


if __name__ == "__main__":
    main()
