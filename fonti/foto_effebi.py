# -*- coding: utf-8 -*-
"""Foto del catalogo «Effebi» dalla sezione «Figure» delle pagine prodotto di www.effebi.com (lette da
scrape_effebi_figure.py: fonti/effebi_com/figure.json). Ogni riquadro ha una didascalia («Art. 0101», «Art. 0161..L»,
«280/OT c», «TOF-MP U13», «TOF/M OT») e l'immagine grande (/media/<n>/w-1024/...).

Come si collega un codice a un riquadro (stesse regole dei dati di famiglia, effebi_fonti.py):
  VALVOLE: il codice comincia con il numero d'articolo della didascalia (e finisce con il suffisso quando la didascalia lo
    scrive: «Art. 0161..L» -> 0161N211L) E la gamma del tipo_base e' quella della pagina (Aster ACS 1079R… non e' la Venus
    1079). Vince la didascalia piu' lunga; se restano piu' immagini diverse con la stessa lunghezza il codice resta senza.
  RACCORDI: la figura del tipo_base e' la didascalia della pagina della sua gamma: «Tof Link 280/OT» -> «280/OT» (codici
    ottone cromato, che finiscono con C, -> «280/OT c»), «Tof Copper 08DM» -> «08DM», «Tof-Multipinza U11» -> «TOF-MP U11»
    («… Ridotto» -> «TOF-MP U11 RIDOTTO»; U31 ridotto/allargato: non si sa quale dei 4 riquadri, nessuna foto), Tof Push /
    Push OT / FE / C con la tabella `PUSH`, Kronos «Art. E101...P».
La foto mostra l'articolo (la figura), non la misura del codice: affidabilita' «media» (la pagina web la mostra come
«Da verificare»). I raccordi Tof Link che la pagina non mostra (solo 6 figure su molte) e le gamme senza pagina restano
senza foto (senza_foto.txt con il motivo).
robots.txt di effebi.com: nessun divieto. Immagini scaricate con curl (il server chiude la connessione TLS di Python), una
alla volta, pausa 0,5 s, User-Agent generico. Nessun PDF.
Scrive foto/Effebi/_file/, mappa.json, senza_foto.txt.  Uso:  py -3.15 fonti/foto_effebi.py [--prova]
"""
import json
import os
import re
import sys
from collections import Counter

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(QUI)
sys.path.insert(0, QUI)
sys.path.insert(0, PROG)
import foto_comune as fc  # noqa: E402
from arricchimento.cataloghi import effebi_fonti as ef  # noqa: E402

CAT = "Effebi"
FIG = os.path.join(QUI, "effebi_com", "figure.json")
R = "https://www.effebi.com/ita/prodotti/raccordi/"
ALTRO_PEZZO = {"XA", "XB", "XG", "GL", "C3"}
PUSH = {   # tipo_base -> (pagina, didascalia)
    "Tof/M Push-PE": ("tof-push", "TOF/M"), "Tof/M RD Push-PE": ("tof-push", "TOF/M RD"),
    "Tof/F Push-PE": ("tof-push", "TOF/F"), "Tof/F RD Push-PE": ("tof-push", "TOF/F RD"),
    "Tof/B Push-PE": ("tof-push", "TOF/B"), "Tof/B FE/PE": ("tof-push", "TOF/B FE/PE"),
    "Tof/T Gas Push-PE": ("tof-push", "TOF/T GAS"), "Tof/T Push-PE": ("tof-push", "TOF/T PE"),
    "Tof/G M Push-PE": ("tof-push", "TOF/G M"), "Tof/G F Push-PE": ("tof-push", "TOF/G F"),
    "Tof/G PE Push-PE": ("tof-push", "TOF/G PE"),
    "Tof/M OT": ("tof-push-ot", "TOF/M OT"), "Tof/F OT": ("tof-push-ot", "TOF/F OT"),
    "Tof/T Gas OT": ("tof-push-ot", "TOF/T GAS OT"), "Tof/T PE OT": ("tof-push-ot", "TOF/T PE OT"),
    "Tof/B OT": ("tof-push-ot", "TOF/B OT"), "Tof/G M OT": ("tof-push-ot", "TOF/G M OT"),
    "Tof/G PE OT": ("tof-push-ot", "TOF/G PE OT"),
    "Tof/FE M": ("tof-fe", "TOF/FE M"), "Tof/FE F": ("tof-fe", "TOF/FE F"), "Tof/FE B": ("tof-fe", "TOF/FE B"),
    "Tof/C": ("tof-c", "TOF/C"),
}


def art(didascalia):
    """«Art. 0161..L» -> ("0161", "L"); «Art. 2435 V2» -> ("2435V2", ""); altro -> None."""
    m = re.match(r"(?:Art\.|Part No\.)\s*(.+)$", didascalia.strip(), re.I)
    if not m:
        return None
    s = m.group(1).replace(" ", "").upper()
    parti = re.split(r"\.{2,}", s, maxsplit=1) + [""]
    return parti[0], parti[1]


def main():
    prova = "--prova" in sys.argv
    fig = json.load(open(FIG, encoding="utf-8"))
    pagine_valv = []          # (pagina, gamma, pre, suf, img)
    per_pagina = {}           # pagina corta -> {didascalia maiuscola: [img]}
    for url, v in fig.items():
        corta = url.split("/prodotti/", 1)[1]
        per_pagina[corta] = {}
        for tit, _des, img in v["figure"]:
            per_pagina[corta].setdefault(tit.strip().upper(), []).append(img)
            a = art(tit)
            if a and not corta.startswith(("raccordi/", "ricambi")) and len(a[0]) >= 4:
                pagine_valv.append((url, ef._gamma(url), a[0], a[1], img))
    arts = fc.articoli(CAT)
    mappa = fc.leggi_mappa(CAT)
    trovati, note = {}, {}

    def una(imgs):
        imgs = sorted(set(imgs))
        return imgs[0] if len(imgs) == 1 else None

    for cod, descr, _v1, at in arts:
        if cod in mappa:
            continue
        c = cod.upper()
        tb = at.get("tipo_base", "")
        d = (descr or "").lower()
        if tb in PUSH:
            pag, dida = PUSH[tb]
            img = una(per_pagina.get("raccordi/" + pag, {}).get(dida, []))
            if img:
                trovati[cod] = (img, R + pag)
            else:
                note[cod] = (descr, "nessuna figura «%s» sulla pagina %s%s" % (dida, R, pag))
            continue
        m = re.match(r"Tof Link (\S+)$", tb)
        if m:
            cromo = c.endswith("C") and "cromat" in d
            dida = m.group(1).upper() + (" C" if cromo else "")
            img = una(per_pagina.get("raccordi/tof-link", {}).get(dida, []))
            if img:
                trovati[cod] = (img, R + "tof-link")
            else:
                note[cod] = (descr, "la pagina %stof-link non ha la figura %s" % (R, dida.replace(" C", " c")))
            continue
        m = re.match(r"Tof (Copper|Lock|Cold) (\S+)$", tb)
        if m:
            pag = "tof-" + m.group(1).lower()
            img = una(per_pagina.get("raccordi/" + pag, {}).get(m.group(2).upper(), []))
            if img:
                trovati[cod] = (img, R + pag)
            else:
                note[cod] = (descr, "nessuna figura %s sulla pagina %s%s" % (m.group(2), R, pag))
            continue
        m = re.match(r"Tof-Multipinza (U\w+)$", tb)
        if m:
            f = m.group(1).upper()
            pag = per_pagina.get("raccordi/tof-multipinza", {})
            if f == "U31":
                dida = None if re.search(r"ridott|allargat", d) else "TOF-MP U31_1"
            elif "ridott" in d:
                dida = "TOF-MP %s RIDOTTO" % f
            else:
                dida = "TOF-MP " + f
            img = una(pag.get(dida, [])) if dida else None
            if img and "gas" not in d:
                trovati[cod] = (img, R + "tof-multipinza")
            else:
                note[cod] = (descr, "nessuna figura sicura per %s sulla pagina %stof-multipinza" % (f, R))
            continue
        m = re.match(r"Kronos (E\d+)$", tb)
        if m:
            imgs = [img for dida, im in per_pagina.get("raccordi/kronos-push", {}).items() for img in im
                    if (art(dida) or ("", ""))[0] and c.startswith(art(dida)[0]) and c.endswith(art(dida)[1])]
            img = una(imgs)
            if img:
                trovati[cod] = (img, R + "kronos-push")
            else:
                note[cod] = (descr, "nessuna figura sulla pagina %skronos-push" % R)
            continue
        raccordo = bool(tb and re.match(r"(?:Tof|Kronos|Effebi|Guaritof)", tb))
        if raccordo or not tb:
            note[cod] = (descr, "nessuna pagina di effebi.com con la figura di questa gamma (%s)" % (tb or "gamma non scritta"))
            continue
        gamma = re.split(r"[\s-]", tb)[0]
        cand = [(len(pre) + len(suf), img, url, pre + suf) for url, g, pre, suf, img in pagine_valv
                if g == gamma and c.startswith(pre) and c.endswith(suf)]
        if not cand:
            note[cod] = (descr, "nessuna figura «Art.» per questo codice sulle pagine della gamma %s" % gamma)
            continue
        lung = max(x[0] for x in cand)
        migliori = {(img, url) for n, img, url, _k in cand if n == lung}
        if len({img for img, _ in migliori}) > 1:
            note[cod] = (descr, "piu' figure diverse per lo stesso articolo: %s" % ", ".join(sorted(u for _, u in migliori)))
            continue
        img, url = sorted(migliori)[0]
        # variante scritta nella gamma ma non nella didascalia («Venus 1021XA» e figura «Art. 1021»): la figura mostra l'articolo
        # base. Accessorio o altro pezzo (portagomma XA/XB, girello XG, sicurezza GL, sottolavabo C3) -> nessuna foto;
        # filetto, colore, ATEX (N5, W, N, F) -> stessa forma, «solo serie».
        tok = tb.split()[-1].upper().replace(".", "")
        chiavi = {k for n, im, _u, k in cand if im == img}
        extra = next((tok[len(k):] for k in sorted(chiavi, key=len, reverse=True)
                      if tok.startswith(k) and len(tok) > len(k)), "") if tok not in chiavi else ""
        if extra in ALTRO_PEZZO:
            note[cod] = (descr, "variante %s: la figura %s mostra l'articolo base, non questa versione" % (tok, url))
            continue
        trovati[cod] = (img, url, "solo serie" if extra else "media")

    print("articoli", len(arts), "- gia' con foto", len(mappa), "- trovati ora", len(trovati), "- senza", len(note))
    print("immagini diverse", len({v[0] for v in trovati.values()}))
    for k, n in Counter(n for _, n in note.values()).most_common(12):
        print("  %4d %s" % (n, k[:150]))
    if prova:
        import random
        random.seed(1)
        for cod in random.sample(sorted(trovati), 25):
            tb = next(at.get("tipo_base", "") for c, _d, _v, at in arts if c == cod)
            print("   ", cod, "|", tb, "|", trovati[cod][0].rsplit("/", 1)[1], "|", trovati[cod][1].rsplit("/", 1)[1])
        return
    nuove, ko = {}, []
    files = os.path.join(fc.cartella(CAT), "_file")
    fatte = {}
    for cod, (img, pag, *aff) in sorted(trovati.items()):
        if img not in fatte:
            mid = re.search(r"/media/(\d+)/", img)
            nome = (mid.group(1) + "_" if mid else "") + fc.nome_file(img)
            fatte[img] = (nome, fc.scarica(img, os.path.join(files, nome), curl=True))
            if fatte[img][1] is not True:
                ko.append(img)
                print("  non scaricata", img, fatte[img][1], flush=True)
        nome, esito = fatte[img]
        if esito is True:
            nuove[cod] = {"file": "_file/" + nome, "url": img, "pagina": pag, "affidabilita": (aff or ["media"])[0]}
        else:
            note[cod] = (dict((a[0], a[1]) for a in arts)[cod], "foto non scaricata: %s" % img)
    n = fc.aggiungi(CAT, nuove, ko)
    fc.senza(CAT, note)
    print("aggiunte", n, "- non scaricate", len(ko))


if __name__ == "__main__":
    main()
