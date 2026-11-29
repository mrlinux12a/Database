# -*- coding: utf-8 -*-
"""Anteprima riga per riga di un catalogo: descrizione -> nomeV2 + attributi (+ ambiguita'), SENZA scrivere nel database.
Serve al punto 5 della procedura (controllo a campione): si vede subito che cosa resta nel nomeV2 e da dove viene ogni valore.

  py -3.15 anteprima.py --catalogo "Lira SPA"                       tutti gli articoli
  py -3.15 anteprima.py --catalogo "Lira SPA" --ambigue             anche le frasi di ambiguita'
  py -3.15 anteprima.py --catalogo "Lira SPA" --cerca "^piletta"    solo i nomeV2 (o descrizioni) che combaciano (regex, minuscole)
  py -3.15 anteprima.py --catalogo "Lira SPA" --senza               solo gli articoli senza attributi (gamma esclusa)
  py -3.15 anteprima.py --catalogo "Lira SPA" --descrizione         mostra anche la descrizione del catalogo
Colonne: codice fornitore | nomeV2 | attributi (chiave=valore, «*» = da sito/web, «#» = dal codice).
Imparato con Lira SPA (2026-11-23): lo script di controllo si riscriveva a ogni catalogo nello scratchpad.
"""
import argparse
import re
import sys

from arricchimento import cataloghi, v2
from arricchisci import collega, valido

SEGNO = {"sito": "*", "web": "*", "codice": "#", "descrizione": ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogo", required=True)
    ap.add_argument("--ambigue", action="store_true")
    ap.add_argument("--cerca", help="regex su nomeV2 o descrizione (senza badare alle maiuscole)")
    ap.add_argument("--senza", action="store_true", help="solo articoli senza attributi oltre a tipo_base")
    ap.add_argument("--descrizione", action="store_true")
    a = ap.parse_args()
    cur = collega().cursor()
    cur.execute("select cod_fornitore, descrizione, " + ", ".join(cataloghi.COLONNE_RIGA) +
                " from materiale where catalogo = %s order by cod_fornitore", (a.catalogo,))
    righe = [r[:2] + (dict(zip(cataloghi.COLONNE_RIGA, r[2:])),) for r in cur.fetchall()]
    if not righe:
        sys.exit("Nessun articolo per il catalogo %r" % a.catalogo)
    modulo, nome_modulo = cataloghi.carica(a.catalogo)
    if hasattr(modulo, "prepara"):
        modulo.prepara([(r[0], r[1]) for r in righe])
    rx = re.compile(a.cerca, re.I) if a.cerca else None
    n = 0
    for forn, descr, colonne in righe:
        nome, at = cataloghi.analizza(modulo, forn, descr, colonne)
        at = {k: v for k, v in at.items() if valido(k, v)}
        n2 = v2.pulisci(nome, at)
        if rx and not (rx.search(n2) or rx.search(descr)):
            continue
        if a.senza and set(at) - {"tipo_base"}:
            continue
        n += 1
        attr = "; ".join("%s=%s%s" % (k, SEGNO.get(v["origine"], "?"), v["valore"]) for k, v in at.items())
        print("%-14s %-60s | %s" % (forn, n2, attr))
        if a.descrizione:
            print("      < " + " ".join(descr.split()))
        if a.ambigue:
            for f in cataloghi.ambiguita(modulo, forn):
                print("      ! " + f)
    print("%d articoli mostrati su %d (modulo %s)" % (n, len(righe), nome_modulo), file=sys.stderr)


if __name__ == "__main__":
    main()
