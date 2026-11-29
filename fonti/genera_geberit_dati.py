# -*- coding: utf-8 -*-
"""Genera arricchimento/cataloghi/geberit_fonti_dati.py dalle pagine di catalog.geberit.it lette con scrape_geberit.py.

Tiene SOLO gli articoli il cui numero e' un codice fornitore del catalogo «Geberit» (CSV in CARTELLA_CATALOGHI o tabella
materiale): url della pagina, titolo, descrizione breve dell'articolo, EAN, attributi tecnici dell'articolo, dati tecnici e
proprieta' della pagina. Per i ricambi: i gruppi di ricambi in cui il codice compare (nome, serie, anni, note).
Uso:  py -3.15 fonti/genera_geberit_dati.py
"""
import json
import os
import pprint

import psycopg2

QUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(QUI, "geberit_com", "pagine.json")
OUT = os.path.join(QUI, "..", "arricchimento", "cataloghi", "geberit_fonti_dati.py")
SCARTA = {"La vostra regione attuale", "Legale", "Modifica impostazioni dei cookie"}


def codici():
    con = psycopg2.connect(dbname=os.environ.get("PGDATABASE", "db_serio_finale"), user=os.environ.get("PGUSER", "postgres"),
                           host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"))
    cur = con.cursor()
    cur.execute("select cod_fornitore from materiale where catalogo = 'Geberit'")
    return {r[0] for r in cur.fetchall()}


def main():
    with open(SRC, encoding="utf-8") as f:
        pagine = json.load(f)
    cod = codici()
    dati, ricambi = {}, {}
    for p in pagine:
        for a in p.get("articoli") or []:
            if a["id"] not in cod:
                continue
            usi = [r for r in p.get("usi") or [] if not r.startswith("Clicca su") and r not in ("Destinazioni d'uso",)]
            voce = {"u": p["url"], "t": p["titolo"], "d": a.get("descrizione"), "e": a.get("ean"),
                    "a": [x for x in a.get("attributi") or [] if x[2] not in (None, "")],
                    "k": [x for x in p.get("tecnici") or [] if x[0] not in SCARTA and not x[0].startswith("©")],
                    "p": usi, "m": [r for r in p.get("dotazione") or [] if r != "Materiale in dotazione"],
                    "i": [r for r in p.get("info") or [] if "QR CODE" not in r], "r": p.get("percorso") or []}
            vecchia = dati.get(a["id"])
            if vecchia is None or len(voce["a"]) + len(voce["k"]) > len(vecchia["a"]) + len(vecchia["k"]):
                dati[a["id"]] = voce
        r = p.get("ricambi")
        if r:
            for q in r.get("posizioni") or []:
                if q.get("id") in cod:
                    ricambi.setdefault(q["id"], []).append({"u": p["url"], "g": r.get("gruppo"), "s": r.get("serie"),
                                                            "da": r.get("da"), "a": r.get("a"), "n": q.get("nome"),
                                                            "note": q.get("note")})
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# Generato da fonti/genera_geberit_dati.py (pagine HTML di catalog.geberit.it). Non modificare a mano.\n")
        f.write("DATI = ")
        f.write(pprint.pformat(dati, width=200, sort_dicts=True))
        f.write("\n\nRICAMBI = ")
        f.write(pprint.pformat(ricambi, width=200, sort_dicts=True))
        f.write("\n")
    print("pagine", len(pagine), "- articoli del catalogo", len(dati), "- ricambi", len(ricambi),
          "- senza dati", len(cod - set(dati) - set(ricambi)))


if __name__ == "__main__":
    main()
