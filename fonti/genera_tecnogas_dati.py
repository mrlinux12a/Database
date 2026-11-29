# -*- coding: utf-8 -*-
"""Genera arricchimento/cataloghi/tecnogas_fonti_dati.py dalle pagine lette con scrape_tecnogas.py (fonti/tecnogas_net/
pagine.json): per ogni codice fornitore del catalogo «Tecnogas» che compare come «sku» nella tabella delle varianti di una
pagina prodotto (sku = codice con gli zeri davanti: 00000012510 = 12510), la riga della variante (testo «modello») e i dati
della pagina (percorso, titolo, sottotitolo, «Informazioni prodotto», «Caratteristiche tecniche»). Niente prezzi.
Uso:  py -3.15 fonti/genera_tecnogas_dati.py        (legge i codici dal CSV in CARTELLA_CATALOGHI)
"""
import csv
import json
import os
import pprint

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
PAGINE = os.path.join(QUI, "tecnogas_net", "pagine.json")
OUT = os.path.join(RADICE, "arricchimento", "cataloghi", "tecnogas_fonti_dati.py")


def cartella():
    for r in open(os.path.join(RADICE, ".env"), encoding="utf-8"):
        if r.startswith("CARTELLA_CATALOGHI="):
            return r.split("=", 1)[1].strip()
    raise SystemExit("CARTELLA_CATALOGHI non trovata nel .env")


def chiave(sku):
    return sku.strip().lstrip("0").upper()


def main():
    righe = list(csv.DictReader(open(os.path.join(cartella(), "Tecnogas.csv"), encoding="utf-8-sig"), delimiter=";"))
    codici = {chiave(r["Cod. Fornitore"]): r["Cod. Fornitore"].strip() for r in righe}
    pagine = json.load(open(PAGINE, encoding="utf-8"))
    dati, pag = {}, {}
    for i, p in enumerate(pagine):
        for v in p.get("varianti", []):
            k = chiave(v["sku"])
            if k in codici:
                cod = codici[k]
                if cod in dati and dati[cod]["p"] != i:
                    dati[cod].setdefault("altre", []).append(i)          # stesso codice in piu' pagine
                    continue
                dati[cod] = {"p": i, "modello": v["modello"]}
                pag[i] = {k2: p.get(k2) for k2 in ("url", "percorso", "titolo", "sottotitolo", "info", "caratteristiche")}
                pag[i]["n_varianti"] = len(p.get("varianti", []))
    for cod, d in dati.items():
        for j in d.get("altre", []):
            p = pagine[j]
            pag[j] = {k2: p.get(k2) for k2 in ("url", "percorso", "titolo", "sottotitolo", "info", "caratteristiche")}
            pag[j]["n_varianti"] = len(p.get("varianti", []))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# GENERATO da fonti/genera_tecnogas_dati.py: non modificare a mano.\n"
                "# PAGINE = {indice: pagina www.tecnogas.net}; CODICI = {codice fornitore: {p: indice, modello: riga della"
                " tabella delle varianti, altre: [pagine in cui compare ancora]}}\n")
        f.write("PAGINE = " + pprint.pformat(pag, width=130, sort_dicts=True) + "\n\n")
        f.write("CODICI = " + pprint.pformat(dati, width=130, sort_dicts=True) + "\n")
    print("codici del catalogo trovati sul sito:", len(dati), "su", len(codici), "- pagine:", len(pag))
    mancano = sorted(set(codici.values()) - set(dati))
    print("non trovati:", len(mancano))
    print(" ".join(mancano))


if __name__ == "__main__":
    main()
