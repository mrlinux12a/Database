# -*- coding: utf-8 -*-
"""Controlla le consegne (consegne/<Catalogo>/) e, con --zip, crea consegne.zip da rimandare.

Errori (vanno corretti): codice che non e' nell'elenco da_cercare, immagine mancante o finta, affidabilita scritta male,
indirizzo gia' segnato come sbagliato per quel codice. Avvisi (vanno guardati): la stessa immagine data a tipi di prodotto
diversi, foto piccole.
Uso:  python controlla.py [--zip]"""
import collections
import csv
import hashlib
import json
import os
import sys
import zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
CONSEGNE = os.path.join(QUI, "consegne")
LIVELLI = ("alta", "media", "solo serie")


def immagine(p):
    with open(p, "rb") as f:
        d = f.read(12)
    return (d[:3] == b"\xff\xd8\xff" or d[:4] == b"\x89PNG" or (d[:4] == b"RIFF" and d[8:12] == b"WEBP")
            or d[:4] == b"GIF8" or d[4:12] in (b"ftypavif", b"ftypavis"))


def main():
    errori, totale, cataloghi = 0, 0, []
    for cat in sorted(os.listdir(CONSEGNE)) if os.path.isdir(CONSEGNE) else []:
        radice = os.path.join(CONSEGNE, cat)
        if not os.path.isdir(radice):
            continue
        print("=" * 80)
        elenco = os.path.join(QUI, "da_cercare", cat + ".csv")
        mp = os.path.join(radice, "mappa.json")
        if not os.path.exists(elenco):
            print("ERRORE", cat, ": nessun elenco con questo nome in da_cercare/")
            errori += 1
            continue
        if not os.path.exists(mp):
            print(cat, ": manca mappa.json (lancia scarica_foto.py)")
            errori += 1
            continue
        with open(elenco, encoding="utf-8-sig", newline="") as f:
            art = {r["cod_fornitore"]: r for r in csv.DictReader(f, delimiter=";")}
        with open(mp, encoding="utf-8") as f:
            mappa = json.load(f)
        usi, piccole, guai = collections.defaultdict(list), set(), []
        for cod, v in mappa.items():
            r = art.get(cod)
            p = os.path.join(radice, v.get("file", ""))
            if r is None:
                guai.append("%s: codice non presente nell'elenco" % cod)
            elif not v.get("file", "").startswith("_file/") or not os.path.isfile(p):
                guai.append("%s: file mancante %s" % (cod, v.get("file")))
            elif not immagine(p):
                guai.append("%s: non e' un'immagine %s" % (cod, v["file"]))
            elif v.get("affidabilita") not in LIVELLI:
                guai.append("%s: affidabilita deve essere una di %s" % (cod, ", ".join(LIVELLI)))
            elif v.get("url") and v["url"] in (r.get("url_da_non_usare") or "").split(" "):
                guai.append("%s: questa immagine era gia' sbagliata (url_da_non_usare)" % cod)
            else:
                with open(p, "rb") as f:
                    usi[hashlib.md5(f.read()).hexdigest()].append((cod, r, v["file"]))
                if os.path.getsize(p) < 25000:
                    piccole.add(v["file"])
        for g in guai[:30]:
            print("  ERRORE", g)
        errori += len(guai)
        totale += len(mappa)
        cataloghi.append(cat)
        for lista in usi.values():
            tipi = {r["tipo"] or r["nome"].split(" ")[0] for _, r, _ in lista}
            if len(tipi) > 1:
                print("  GUARDA %s e' data a tipi diversi: %s" % (lista[0][2], " | ".join(sorted(tipi))))
        coperti = collections.Counter(v.get("affidabilita") for v in mappa.values())
        print("%s: %d codici su %d senza foto (%s) - %d immagini, %d piccole - %d errori"
              % (cat, len(mappa), len(art), ", ".join("%s %d" % (k, coperti[k]) for k in LIVELLI), len(usi),
                 len(piccole), len(guai)))
    print("=" * 80)
    print("TOTALE: %d codici con foto, %d errori" % (totale, errori))
    if "--zip" in sys.argv:
        if errori:
            sys.exit("Correggi gli errori prima di creare lo zip.")
        dest = os.path.join(QUI, "consegne.zip")
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_STORED) as z:
            for cat in cataloghi:
                for cartella, _, files in os.walk(os.path.join(CONSEGNE, cat)):
                    for n in files:
                        p = os.path.join(cartella, n)
                        z.write(p, os.path.relpath(p, QUI))
        print("Creato", dest)
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
