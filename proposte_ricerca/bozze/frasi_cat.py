"""Frasi da idraulico: che schede mostra la pagina delle categorie (emulata) per ognuna."""
import sys
import cat_vs_nome as c

FRASI = ["raccordo a t 16", "raccordo tee 16", "t 16", "rubinetto a sfera 1/2", "rubinetto 3/4", "colla", "silicone",
         "teflon", "canapa", "pasta per filetti", "ghiera", "aumento", "minipompa", "squadretta", "sottolavello",
         "jolly", "clapet", "tubo ferro", "mannesmann", "armaflex", "girello", "nipplo", "nipple", "tuttofiletto",
         "kit canotto", "staffa radiatore", "mensola radiatore", "valvola termostatica", "testina termostatica",
         "detentore", "filtro a y", "filtro", "manometro", "pressfitting", "raccordo a pressare 16", "valvola di ritegno",
         "rubinetto lavatrice", "flessibile 30 cm", "tubo multistrato 16", "rame 15", "curva rame 15", "tassello 8",
         "fischer 8", "vite autofilettante", "fascetta", "guarnizione 1/2", "o-ring", "sifone lavello", "piletta click clack",
         "scarico lavatrice", "termosifone", "radiatore", "valvola radiatore", "circolatore", "pompa ricircolo"]
for q in (sys.argv[1:] or FRASI):
    tipo, lista = c.schede(q)
    print("%-26s -> tipo letto «%s», %d schede: %s" % (q, tipo, len(lista), " | ".join(f["nome"] for f in lista[:4])))
