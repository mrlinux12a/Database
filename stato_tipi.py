# -*- coding: utf-8 -*-
"""Scrive proposte_tipi/STATO.md: le famiglie GIA' divise in tipi e quelle DA FARE (metodo in CLAUDE.md «Famiglie divise
in tipi»). Non cambia il database. Si rilancia dopo ogni famiglia divisa (e dopo unisci_famiglie.py):

  py -3.15 stato_tipi.py            scrive proposte_tipi/STATO.md
  py -3.15 stato_tipi.py --stampa   lo stampa e basta

Fatte = le madri di arricchimento/tipi/ (data e file della proposta dal modulo). Da fare = le famiglie senza madre, per
fasce: grandi e mescolate (>= 100 articoli e >= 4 cataloghi: da dividere), grandi di 1-3 cataloghi (da guardare, di solito
gia' ordinate), medie mescolate (20-99 articoli e >= 4 cataloghi: da guardare), piccolissime (1-4 articoli: da unire in una
famiglia piu' grande alla fine). Il numero di articoli e' quello «principale» (senza gli «anche»).
"""
import argparse
import datetime
import os

from arricchisci import collega
from arricchimento import tipi

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proposte_tipi", "STATO.md")
SPECIALI = {"Ambiguità"}                 # famiglie che non sono tipi di prodotto


def fmt(n):
    return f"{n:,}".replace(",", ".")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stampa", action="store_true", help="stampa senza scrivere il file")
    a = ap.parse_args()
    cur = collega().cursor()
    cur.execute("select exists (select 1 from information_schema.columns where table_name = 'famiglia' and column_name = 'madre')")
    ha_madre = cur.fetchone()[0]
    cur.execute("select f.nome, " + ("f.madre" if ha_madre else "null") + """, m.catalogo, m.nomev2, count(*)
                   from materiale m join famiglia f on f.id = m.famiglia_id group by 1, 2, 3, 4""")
    fam = {}
    for nome, madre, cat, v2, n in cur.fetchall():
        x = fam.setdefault(nome, {"madre": madre, "n": 0, "cat": {}, "v2": set()})
        x["n"] += n
        x["cat"][cat] = x["cat"].get(cat, 0) + n
        x["v2"].add(v2)
    cur.execute("select count(*), count(famiglia_id) from materiale")
    totale, con_fam = cur.fetchone()
    distinti = {}
    if ha_madre:                                         # articoli DIVERSI per madre (gli «anche» una volta)
        cur.execute("""select f.madre, count(distinct m.codice) from materiale m join famiglia f on f.madre is not null
                       and (f.id = m.famiglia_id or exists (select 1 from tipo_incerto t where t.codice = m.codice
                       and t.famiglia_id = f.id)) group by 1""")
        distinti = dict(cur.fetchall())

    r = [f"# Famiglie divise in tipi: fatte e da fare",
         "",
         f"Aggiornato il {datetime.date.today().isoformat()} con `py -3.15 stato_tipi.py` (non scrivere a mano: si rifà dal "
         "database). Metodo in CLAUDE.md, «Famiglie divise in tipi». Articoli = quelli che hanno la famiglia come "
         "principale.",
         ""]

    # --- fatte --------------------------------------------------------------------------------------------------------
    fatte = []
    for m in tipi.MODULI:
        figli = [(t, fam[t]) for t in m.TIPI if t in fam]
        cats = set(c for _, x in figli for c in x["cat"])
        fatte.append((m.MADRE, getattr(m, "DATA", ""), getattr(m, "PROPOSTA", ""), len(figli),
                      distinti.get(m.MADRE, sum(x["n"] for _, x in figli)), len(cats)))
    r += [f"## Fatte ({len(fatte)} famiglie, {fmt(sum(f[4] for f in fatte))} articoli)", "",
          "| | Famiglia | Data | Tipi | Articoli | Cataloghi | Scelte |", "|---|---|---|---:|---:|---:|---|"]
    for madre, data, prop, nt, n, nc in fatte:
        link = f"[{os.path.basename(prop)}]({os.path.basename(prop)})" if prop else ""
        r.append(f"| ✅ | {madre} | {data} | {nt} | {fmt(n)} | {nc} | {link} |")
    r.append("")

    # --- da fare ------------------------------------------------------------------------------------------------------
    resto = [(nome, x) for nome, x in fam.items() if not x["madre"] and nome not in SPECIALI]
    resto.sort(key=lambda y: (-y[1]["n"], y[0].lower()))

    def riga(nome, x):
        top = max(x["cat"].values()) * 100 // x["n"]
        return (f"| ⬜ | {nome} | {fmt(x['n'])} | {len(x['cat'])} | {len(x['v2'])} | {top}% | "
                + ", ".join(c for c, _ in sorted(x["cat"].items(), key=lambda y: -y[1])[:4])
                + (" …" if len(x["cat"]) > 4 else "") + " |")

    testa = ["| | Famiglia | Articoli | Cataloghi | Nomi diversi | Catalogo più grande | Cataloghi principali |",
             "|---|---|---:|---:|---:|---:|---|"]
    fasce = [
        ("Da dividere: grandi e mescolate (100+ articoli, 4+ cataloghi)",
         "Il lavoro vero, una alla volta (o a gruppi che si dividono con le stesse regole, come i raccordi).",
         lambda x: x["n"] >= 100 and len(x["cat"]) >= 4),
        ("Da guardare: grandi ma di 1-3 cataloghi (100+ articoli)",
         "Di solito già ordinate (un solo produttore): si dividono solo se a guardarle sono mescolate.",
         lambda x: x["n"] >= 100 and len(x["cat"]) < 4),
        ("Da guardare: medie mescolate (20-99 articoli, 4+ cataloghi)",
         "Si guardano dopo le grandi; molte vanno bene come sono.",
         lambda x: 20 <= x["n"] < 100 and len(x["cat"]) >= 4),
    ]
    for titolo, nota, cond in fasce:
        el = [(n, x) for n, x in resto if cond(x)]
        r += [f"## {titolo}: {len(el)} famiglie, {fmt(sum(x['n'] for _, x in el))} articoli", "", nota, ""] + testa
        r += [riga(n, x) for n, x in el] + [""]
    altre = [(n, x) for n, x in resto if 5 <= x["n"] < 100 and not (x["n"] >= 20 and len(x["cat"]) >= 4)]
    piccole = [(n, x) for n, x in resto if x["n"] < 5]
    r += [f"## Per ora niente: {len(altre)} famiglie da 5 a 99 articoli di 1-3 cataloghi ({fmt(sum(x['n'] for _, x in altre))} "
          "articoli)", "",
          f"## Da unire alla fine: {len(piccole)} famiglie piccolissime (1-4 articoli, {fmt(sum(x['n'] for _, x in piccole))} "
          "articoli)", "",
          "Il contrario della divisione: ognuna va messa come tipo dentro una famiglia più grande.", "",
          ", ".join(f"{n} ({x['n']})" for n, x in sorted(piccole, key=lambda y: y[0].lower())), "",
          f"Articoli in tutto: {fmt(totale)}, senza famiglia: {fmt(totale - con_fam)}.", ""]
    testo = "\n".join(r)
    if a.stampa:
        print(testo)
        return
    with open(FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
    print("scritto", FILE, "-", len(fatte), "fatte,", sum(1 for _, x in resto if fasce[0][2](x)), "da dividere")


if __name__ == "__main__":
    main()
