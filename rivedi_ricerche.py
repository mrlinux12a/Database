# -*- coding: utf-8 -*-
"""Che cosa cercano davvero gli idraulici sulla pagina, e che cosa NON trovano. Legge log/ricerche.jsonl (lo scrive
web/server.py: una riga per ogni ricerca per nome, prima pagina, senza filtri; niente dati di chi cerca). Non scrive nulla.

  py -3.15 rivedi_ricerche.py                   tutto il registro
  py -3.15 rivedi_ricerche.py --da 2026-12-01   solo da quel giorno
  py -3.15 rivedi_ricerche.py --file percorso   un altro registro (per esempio copiato dalla VPS)

Che cosa stampa e che cosa farne:
  * frasi che non trovano NIENTE          -> una parola nuova (sinonimo) o un nome alternativo di famiglia da aggiungere,
                                             oppure un prodotto che nei cataloghi non c'e' (va bene cosi')
  * parole TOLTE (la frase intera non trovava niente e la pagina ha tolto una parola)
                                          -> parole che chi cerca usa e i cataloghi no: sinonimi_ricerca.json («verso» o
                                             «gruppi»), alias_famiglie.json (frasi -> famiglia), o «conosciute» se e' una
                                             parola giusta da non correggere (marca che non vendiamo, prodotto che non c'e')
  * parole CORRETTE                       -> controllare che la correzione sia giusta («canapa -> canna» non lo era)
  * «forse cercavi»                       -> se la proposta e' sempre giusta, la parola e' un errore comune
Le frasi vere che vanno bene si possono aggiungere a prove_ricerca.json (con la famiglia attesa).
"""
import argparse
import collections
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))


def leggi(percorsi, da):
    righe = []
    for p in percorsi:
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            for riga in f:
                try:
                    r = json.loads(riga)
                except ValueError:
                    continue
                if da and r.get("t", "") < da:
                    continue
                righe.append(r)
    return righe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--da", default="", help="AAAA-MM-GG: solo le ricerche da quel giorno")
    ap.add_argument("--file", default="", help="registro da leggere (di solito log/ricerche.jsonl)")
    ap.add_argument("--quante", type=int, default=30)
    a = ap.parse_args()
    base = a.file or os.path.join(QUI, "log", "ricerche.jsonl")
    righe = leggi([base + ".1", base], a.da)
    if not righe:
        print("Nessuna ricerca registrata in", base, "(il registro si riempie usando la pagina web)")
        return
    norm = lambda q: re.sub(r"\s+", " ", q.strip().lower())
    tutte = collections.Counter(norm(r["q"]) for r in righe)
    vuote = collections.Counter(norm(r["q"]) for r in righe if not r.get("n"))
    tolte = collections.Counter(w.lower() for r in righe for w in r.get("tolte", []))
    corrette = collections.Counter(c for r in righe for c in r.get("corrette", []))
    forse = collections.Counter((norm(r["q"]), r["forse"]) for r in righe if r.get("forse"))
    n = len(righe)
    print("Ricerche: %d (%d frasi diverse), dal %s al %s" % (n, len(tutte), min(r["t"] for r in righe),
                                                             max(r["t"] for r in righe)))
    print("  senza risultati: %d (%.1f%%)   con parole tolte: %d (%.1f%%)   con correzioni: %d" % (
        sum(vuote.values()), 100.0 * sum(vuote.values()) / n, sum(1 for r in righe if r.get("tolte")),
        100.0 * sum(1 for r in righe if r.get("tolte")) / n, sum(1 for r in righe if r.get("corrette"))))

    def elenco(titolo, contatore):
        print("\n" + titolo)
        if not contatore:
            print("   (nessuna)")
        for k, c in contatore.most_common(a.quante):
            print("  %4d  %s" % (c, k if isinstance(k, str) else "  ->  ".join(k)))
    elenco("Frasi che NON trovano niente (sinonimo o nome alternativo da aggiungere?):", vuote)
    elenco("Parole TOLTE perche' con le altre non trovavano niente:", tolte)
    elenco("Parole CORRETTE (la correzione e' giusta?):", corrette)
    elenco("«Forse cercavi» proposto:", forse)
    elenco("Frasi piu' cercate:", tutte)


if __name__ == "__main__":
    main()
