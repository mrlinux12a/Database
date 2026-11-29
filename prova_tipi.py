# -*- coding: utf-8 -*-
"""Prova e controllo di una famiglia MADRE divisa in tipi (metodo in CLAUDE.md, «Famiglie divise in tipi»), senza scrivere
nel database.

  py -3.15 prova_tipi.py "Guarnizione"                     tipo di ogni articolo (come unisci_famiglie.py), numeri per tipo
                                                           e CSV proposte_tipi/<file della proposta>_articoli.csv
  py -3.15 prova_tipi.py "Guarnizione" --extra "O-ring"    conta anche gli articoli che oggi stanno in altre famiglie
  py -3.15 prova_tipi.py --foto prima.txt                  fotografia codice|catalogo|famiglia|gialli e «anche» di TUTTI
                                                           gli articoli (prima e dopo unisci_famiglie.py)
  py -3.15 prova_tipi.py --confronta prima.txt dopo.txt "Guarnizione"
                                                           che cosa e' cambiato: spostamenti verso i tipi della madre, e
                                                           (deve essere 0) gli articoli cambiati FUORI dalla madre

Il modulo della madre deve essere gia' in arricchimento/tipi/__init__.py (MODULI). Scritto il 2026-11-27 dopo la quinta
famiglia divisa: prima ogni volta si riscriveva uno script a mano.
"""
import argparse
import collections
import csv
import os

from arricchisci import collega
from arricchimento import tipi
from arricchimento.famiglie_comuni import classifica
from unisci_famiglie import _nei_tipi

CARTELLA = os.path.dirname(os.path.abspath(__file__))


def prova(madre, extra, out=None):
    mod = tipi.DIVISE[madre]
    cur = collega().cursor()
    cur.execute("select m.codice, m.catalogo, m.nomev2, f.nome, m.nomev1, m.linea, m.serie from materiale m "
                "left join famiglia f on f.id = m.famiglia_id where m.nomev2 is not null order by m.catalogo, m.nomev1")
    righe = cur.fetchall()
    cur.execute("select codice, chiave, valore from materiale_attributo where chiave = any(%s)", [list(tipi.CHIAVI)])
    attr = collections.defaultdict(dict)
    for c, k, v in cur.fetchall():
        attr[c][k] = v
    if out is None:
        base = os.path.splitext(os.path.basename(getattr(mod, "PROPOSTA", "") or madre.lower().replace(" ", "_")))[0]
        out = os.path.join(CARTELLA, "proposte_tipi", base + "_articoli.csv")
    cont, gialli, anche = collections.Counter(), collections.Counter(), collections.Counter()
    per_cat = collections.defaultdict(collections.Counter)
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["tipo", "giallo", "anche", "catalogo", "codice", "famiglia di prima", "linea / serie", "nomeV1"])
        for codice, cat, v2, fam, v1, linea, serie in righe:
            c = classifica(v2, v1)                      # come unisci_famiglie.py
            if not c and fam in tipi.DIVISE:
                c = (fam, False, ())
            elif not c and fam in tipi.MADRE_DI:
                c = (tipi.MADRE_DI[fam], False, ())
            if not c:
                continue
            art = {"codice": codice, "catalogo": cat, "linea": linea, "serie": serie, "nomev1": v1, "nomev2": v2,
                   "attr": attr.get(codice, {})}
            t, inc, an = _nei_tipi(c, art)
            if not (t in mod.TIPI or any(x in mod.TIPI for x in an) or fam == madre or fam in extra):
                continue
            cont[t] += 1
            per_cat[t][cat] += 1
            gialli[t] += bool(inc)
            for x in an:
                anche[x] += 1
            w.writerow([t, "sì" if inc else "", ", ".join(an), cat, codice, fam or "", "%s / %s" % (linea or "", serie or ""), v1])
    print("articoli: %d   (CSV: %s)" % (sum(cont.values()), os.path.relpath(out, CARTELLA)))
    for t in list(mod.TIPI) + sorted(set(cont) - set(mod.TIPI)):
        if cont[t] or anche[t]:
            print("%-55s %5d  gialli %4d  +anche %4d   %s" % (t[:55], cont[t], gialli[t], anche[t],
                                                            ", ".join("%s %d" % x for x in per_cat[t].most_common())))


def foto(file):
    cur = collega().cursor()
    cur.execute("""select m.codice, m.catalogo, coalesce(f.nome, '-'),
                          coalesce((select string_agg(f2.nome || case when t.principale then '(g)' else '(a)' end, ', '
                                                      order by f2.nome)
                                      from tipo_incerto t join famiglia f2 on f2.id = t.famiglia_id
                                     where t.codice = m.codice), '')
                   from materiale m left join famiglia f on f.id = m.famiglia_id order by m.codice""")
    righe = cur.fetchall()
    with open(file, "w", encoding="utf-8", newline="\n") as fh:
        for r in righe:
            fh.write("|".join(r) + "\n")
    print("%d articoli fotografati in %s" % (len(righe), file))


def confronta(prima, dopo, madre):
    def leggi(f):
        return {r[0]: r for r in (l.rstrip("\n").split("|") for l in open(f, encoding="utf-8"))}
    a, b = leggi(prima), leggi(dopo)
    dentro = set(tipi.DIVISE[madre].TIPI) | {madre} if madre else set()
    sposta, fuori = collections.Counter(), []
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x == y:
            continue
        if x and y and x[2] != y[2]:
            sposta[(x[2], y[2])] += 1
        tocca = lambda r: r and (r[2] in dentro or any(t in r[3] for t in dentro))   # noqa: E731
        if not (tocca(x) or tocca(y)):
            fuori.append((x, y))
    for (da, verso), n in sorted(sposta.items(), key=lambda z: -z[1]):
        print("%5d  %-45s -> %s" % (n, da[:45], verso))
    print("articoli cambiati fuori da «%s» e dai suoi tipi: %d" % (madre, len(fuori)))
    for x, y in fuori[:40]:
        print("   ", x, "->", y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("madre", nargs="?")
    ap.add_argument("--extra", default="", help="altre famiglie (separate da ;) i cui articoli si contano anche se escono")
    ap.add_argument("--csv", help="file CSV (default: proposte_tipi/<proposta>_articoli.csv)")
    ap.add_argument("--foto", metavar="FILE")
    ap.add_argument("--confronta", nargs=2, metavar=("PRIMA", "DOPO"))
    a = ap.parse_args()
    if a.foto:
        foto(a.foto)
    elif a.confronta:
        confronta(a.confronta[0], a.confronta[1], a.madre)
    elif a.madre:
        prova(a.madre, set(x for x in a.extra.split(";") if x), a.csv)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
