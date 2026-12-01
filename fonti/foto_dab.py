# -*- coding: utf-8 -*-
"""Foto del catalogo «DAB Pumps» dalle pagine di GAMMA di www.dabpumps.com (/it_it/prodotti/catalogo/...).

Il sito non ha pagine per codice: ogni pagina e' una gamma (Evosta 2, Evoplus, KLM/KLP, Feka VS, 4GG...) con un'immagine
del prodotto al centro del riquadro iniziale («hero-banner__center-image»: s7g10.scene7.com/is/image/dabpumps/<nome>).
Il codice si collega alla pagina con la stessa tabella dei dati di gamma (`dab_pumps_fonti.PAGINE`, regex sul nomeV1) piu'
qualche gamma in `EXTRA` (S4, SS, SMC, FK, Fekafos, Soccorrer: pagine che c'erano ma non servivano per i dati).
La foto e' della GAMMA, non del modello (misura, potenza, versione possono cambiare l'aspetto): affidabilita' «solo serie»
(la pagina web la mostra come «Da verificare»). Prende la foto SOLO il prodotto principale della pagina: famiglie in
`FAMIGLIE_OK` (pompe, circolatori, motori, gruppi, stazioni, inverter, quadri, controllori); accessori, kit, cavi,
sensori, ricambi restano senza foto anche se nominano la gamma («Kit raccordi Esytwin» non e' la pompa Esybox).
robots.txt di dabpumps.com: «Allow: /». Una richiesta alla volta, pausa 0,7 s, User-Agent generico. Nessun PDF.
Scrive foto/DAB Pumps/_file/, mappa.json, senza_foto.txt; le pagine lette in fonti/dabpumps_com/immagini.json (ripresa).
Uso:  py -3.15 fonti/foto_dab.py
"""
import html
import json
import os
import re
import sys
import time

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(QUI)
sys.path.insert(0, QUI)
sys.path.insert(0, PROG)
import foto_comune as fc  # noqa: E402
from arricchimento.cataloghi import dab_pumps_fonti as dab  # noqa: E402

CAT = "DAB Pumps"
BASE = dab.BASE
CACHE = os.path.join(QUI, "dabpumps_com", "immagini.json")
EXTRA = [   # (regex sul nomeV1 minuscolo, pagina) gamme senza dati usati ma con una pagina e una foto
    (r", s4 \d.*\b4g[gx]\b", "s4-pompe-sommerse/s4-water-cooled-motor"),   # «S4 C/Motore in Bagno d'Acqua» (4GG, 4GX)
    (r", ss6[a-e]? ", "ss-pompe-sommerse/ss-06"), (r", ss7[a-e]? ", "ss-pompe-sommerse/ss-07"),
    (r", ss8[a-e]? ", "ss-pompe-sommerse/ss-08"), (r", ss10[a-e]? ", "ss-pompe-sommerse/ss-10"),
    (r", smc6", "smc-pompe-sommerse/smc-06"), (r", smc8", "smc-pompe-sommerse/smc-08"),
    (r", smc10", "smc-pompe-sommerse/smc-10"), (r", smc12", "smc-pompe-sommerse/smc-12"),
    (r", fkc ", "fk/fk-c"), (r", fkv ", "fk/fk-v"),
    (r", fekafos 280 double\b", "fekafos-fekabox/fekafos-280-double"), (r", fekafos 280\b", "fekafos-fekabox/fekafos-280"),
    (r", fekafos 550 double\b", "fekafos-fekabox/fekafos-550-double"),
    (r", fekabox 200\b", "fekafos-fekabox/fekabox-200"), (r", fekabox 110\b", "fekafos-fekabox/fekabox-110"),
    (r", soccorrer\b", "soccorrer/soccorrer"),
]
_EXTRA = [(re.compile(a), b) for a, b in EXTRA]
FAMIGLIE_OK = re.compile(r"^(?:Pompa |Circolatore|Motore sommerso|Gruppo di pressurizzazione|Stazione di sollevamento|"
                         r"Inverter per pompa|Quadro elettrico per pompe|Controllore di pressione|Soccorritore per pompe|"
                         r"Parte idraulica per pompa sommersa)")


def pagina_di(nomev1):
    n = nomev1.lower()
    return next((b for rx, b in dab._RX if rx.search(n)), None) or next((b for rx, b in _EXTRA if rx.search(n)), None)


def immagine(t):
    """URL dell'immagine centrale del riquadro iniziale (il prodotto), o None."""
    m = (re.search(r'hero-banner__center-image.*?<img class="cmp-image__image" src="([^"]+)"', t, re.S)      # pagine «advanced»
         or re.search(r'cmp-product-header__image.*?<img class="cmp-image__image" src="([^"]+)"', t, re.S))  # pagine normali
    if not m:
        return None
    u = html.unescape(m.group(1))
    if "scene7.com/is/image/" in u:
        u = u.split("?", 1)[0] + "?fmt=png-alpha&wid=1200"      # stessa immagine, 1200 px (parametri del server di immagini)
    return u


def famiglie():
    import psycopg2
    import arricchimento  # noqa: F401
    conn = psycopg2.connect()
    with conn.cursor() as cur:
        cur.execute("SELECT m.cod_fornitore, coalesce(f.nome, '') FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id "
                    "WHERE m.catalogo = %s", (CAT,))
        out = dict(cur.fetchall())
    conn.close()
    return out


def main():
    arts = fc.articoli(CAT)
    fam = famiglie()
    mappa = fc.leggi_mappa(CAT)
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    note, per_pag = {}, {}
    for cod, descr, v1, _at in arts:
        if cod in mappa:
            continue
        pag = pagina_di(v1 or "")
        f = fam.get(cod, "")
        if not pag:
            note[cod] = (descr, "nessuna pagina di gamma sul sito per questo modello")
        elif not FAMIGLIE_OK.match(f):
            note[cod] = (descr, "la pagina %s%s e' della gamma, non di questo pezzo (%s): foto non usata" % (BASE, pag, f or "?"))
        else:
            per_pag.setdefault(pag, []).append(cod)
    print("pagine da guardare", len(per_pag), "- codici", sum(len(v) for v in per_pag.values()), flush=True)
    for pag in sorted(per_pag):
        if cache.get(pag):
            continue
        try:
            r = requests.get(BASE + pag, headers={"User-Agent": fc.UA}, timeout=60)
            cache[pag] = immagine(r.text) if r.status_code == 200 else None
        except Exception as e:  # noqa: BLE001
            print("  errore", pag, e, flush=True)
            continue
        time.sleep(0.7)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    nuove, ko, usati = {}, [], {}
    files = os.path.join(fc.cartella(CAT), "_file")
    descr = {a[0]: a[1] for a in arts}
    for pag, codici in sorted(per_pag.items()):
        u = cache.get(pag)
        if not u:
            for c in codici:
                note[c] = (descr[c], "la pagina %s%s non ha l'immagine del prodotto" % (BASE, pag))
            continue
        nome = re.sub(r"[^A-Za-z0-9._-]+", "_", u.split("/is/image/dabpumps/")[-1].split("?")[0]) + ".png"
        usati[nome] = u
        esito = fc.scarica(u, os.path.join(files, nome))
        if esito is not True and "wid=1200" in u:      # «illegal image size»: l'originale e' piu' piccolo di 1200 px
            u = u.replace("&wid=1200", "")
            esito = fc.scarica(u, os.path.join(files, nome))
        if esito is not True:
            ko.append(u)
            for c in codici:
                note[c] = (descr[c], "foto della pagina %s%s non scaricata (%s)" % (BASE, pag, esito))
            continue
        for c in codici:
            nuove[c] = {"file": "_file/" + nome, "url": u, "pagina": BASE + pag, "affidabilita": "solo serie"}
        print("  ", pag, len(codici), "codici ->", nome, flush=True)
    n = fc.aggiungi(CAT, nuove, ko)
    fc.senza(CAT, note)
    print("aggiunte", n, "- senza foto", len(note), "- non scaricate", len(ko))


if __name__ == "__main__":
    main()
