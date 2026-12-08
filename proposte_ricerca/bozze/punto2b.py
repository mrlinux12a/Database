"""Punto 2, versione prudente: le schede trovate dagli articoli entrano SOLO se i nomi dei tipi non bastano:
  - nessuna scheda, oppure
  - la pagina ha dovuto ignorare una parola scritta («raccordo tee» -> solo «raccordo»), oppure
  - una parola e' solo un pezzo di un'altra nei nomi dei tipi («t» dentro «tappo»), oppure
  - la ricerca per nome legge la frase come un NOME ALTERNATIVO di un tipo («rubinetto a sfera» = valvola a sfera).
Se i nomi bastano, le schede restano quelle di oggi, nello stesso ordine.
Non scrive nulla. Uso: py -3.15 punto2b.py [frase ...]"""
import re
import sys
import time
import psycopg2
import cat_vs_nome as c
import motore

# come web/index.html: RX_MISURA + RX_UNITA (cm, bar, gradi... sono misure, non parole del tipo)
c.RX_MISURA = re.compile(r"\d|^[ø½¼¾]|^(mezz[oa]|pol|poll\w*|pollic\w*|quart[oi]|trequarti|ottav[oi]|dn|pn|diametro|maschio|"
                         r"femmina|bimaschio|bifemmina|mf|fm|ff|mm|m[/x-]?f|f[/x-]?f|m|f|vie|gradi|bar|atm|volt|watt|cm|"
                         r"metr[oi]|litr[oi])$", re.I)

FRASI = ["valvola a sfera 1/2", "gomito 20", "tee 16", "piletta", "manometro", "nipple", "squadretta", "sottolavello",
         "tubo ferro", "girello", "rubinetto 3/4", "teflon", "colla", "raccordo tee 16", "raccordo a t 16", "t 16",
         "kit canotto", "pasta per filetti", "canapa", "silicone", "ghiera", "aumento", "minipompa", "jolly", "clapet",
         "mannesmann", "armaflex", "tuttofiletto", "staffa radiatore", "mensola radiatore", "testina termostatica",
         "detentore", "filtro a y", "pressfitting", "valvola di ritegno", "rubinetto lavatrice", "flessibile 30 cm",
         "tubo multistrato 16", "rame 15", "curva rame 15", "tassello 8", "fischer 8", "vite autofilettante", "fascetta",
         "guarnizione 1/2", "o-ring", "sifone lavello", "piletta click clack", "scarico lavatrice", "termosifone",
         "radiatore", "valvola radiatore", "circolatore", "pompa ricircolo", "rubinetto a sfera 1/2"]


def forme(testo):
    toks = c.tok(testo) + [t.replace("-", "") for t in re.split(r"[^\w-]+", c.norm(testo)) if "-" in t]
    return set(toks) | {c.radice(t) for t in toks}


def parole_intere(f, parole):
    """Ogni parola scritta e' una parola intera (o la sua radice) del nome, della madre o di un nome alternativo?"""
    fs = forme(f["nome"] + " " + (f.get("madre") or "") + " " + " ".join(f.get("alias") or []))
    return all(w.replace("-", "") in fs for w in parole)


def main():
    con = psycopg2.connect(dbname="db_serio_finale", host="localhost", user="postgres")
    t0 = time.time()
    ix = motore.Indice()
    ix.costruisci(con.cursor())
    motore.INDICE = ix
    print("indice %.0f s" % (time.time() - t0), flush=True)
    nomi = {f["id"]: f["nome"] for f in c.FAM}
    uguali, cambiate = [], []
    for q in (sys.argv[1:] or FRASI):
        parole = " ".join(w for w in q.split() if not c.RX_MISURA.search(w))
        tipo, oggi = c.schede(q)
        par = c.parole_ricerca(parole)
        ignorate = c.norm(tipo).split() != c.norm(parole).split()
        intere = [f for f in oggi if parole_intere(f, par)]
        r = motore.cerca(parole)
        alias = [x for x in r.get("condizioni", []) if x.get("tipo") == "alias"]
        if not oggi:
            perche = "nessuna scheda"
        elif ignorate:
            perche = "parola ignorata"
        elif alias:
            perche = "nome alternativo: %s" % alias[0]["etichetta"]
        elif not intere:
            perche = "solo pezzo di parola"
        else:
            uguali.append((q, len(oggi), [nomi[f["id"]] for f in oggi[:3]]))
            continue
        mot = motore.ordina_tipi(r)
        cambiate.append((q, perche, len(oggi), [nomi[f["id"]] for f in oggi[:3]], len(mot),
                         ["%s (%d)" % (nomi.get(t["id"], t["id"]), t["np"]) for t in mot[:4]], r.get("tolte")))
    print("\nUGUALI A OGGI (%d frasi):" % len(uguali))
    for q, n, primi in uguali:
        print("  %-24s %3d schede: %s" % (q, n, " | ".join(primi)))
    print("\nCAMBIANO (%d frasi):" % len(cambiate))
    for q, perche, n, primi, nm, dopo, tolte in cambiate:
        print("  «%s» [%s]" % (q, perche))
        print("     oggi %3d: %s" % (n, " | ".join(primi)))
        print("     dopo %3d: %s%s" % (nm, " | ".join(dopo), ("   (tolte: %s)" % tolte) if tolte else ""))


if __name__ == "__main__":
    main()
