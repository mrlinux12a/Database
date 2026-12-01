# -*- coding: utf-8 -*-
"""Foto del catalogo «Bampi» dalle pagine prodotto HTML di www.bampi.it (/prodotto/<prodotto>/).

Le pagine NON hanno i codici del catalogo: un codice si collega alla pagina con cui e' gia' collegato nei dati (attributi di
origine «sito» in materiale_attributo, fonte = la pagina: vedi bampi_fonti.py). La foto e' quella principale della pagina
(og:image, la stessa della prima posizione della galleria WooCommerce).
  * La pagina «bamplast-pp-tech» NON si usa: e' la pagina di tutto il sistema (266 pezzi: tubi, curve, braghe, riduzioni...)
    e la sua foto non mostra il pezzo del codice.
  * Restano fuori i pezzi che la pagina nomina solo come compatibili (monoblocco Multy sulla pagina della cassetta) o che non
    sono il prodotto della pagina (ricambi, piattelli, kit): regex `NON_PRODOTTO` sul nomeV1.
Affidabilita': «media» se la pagina ha un solo codice del catalogo (e' il prodotto, senza codice scritto), «solo serie» se
ne ha piu' di uno (misure, colori, versioni della stessa gamma).
robots.txt di bampi.it: le pagine /prodotto/ sono permesse. Una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Uso:  py -3.15 fonti/foto_bampi.py [--prova]
"""
import html
import os
import re
import sys
import time

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import foto_comune as fc  # noqa: E402

CAT = "Bampi"
ESCLUSE = {"https://www.bampi.it/prodotto/bamplast-pp-tech/"}
NON_PRODOTTO = re.compile(r"(?i)monoblocco|ricambio|piattello|\bkit\b|guarnizione")


def collegati():
    import psycopg2
    import arricchimento  # noqa: F401
    conn = psycopg2.connect()
    with conn.cursor() as cur:
        cur.execute("SELECT m.cod_fornitore, m.nomev1, array_agg(DISTINCT x.fonte) FROM materiale m "
                    "JOIN materiale_attributo x ON x.codice = m.codice "
                    "WHERE m.catalogo = %s AND x.origine = 'sito' GROUP BY 1, 2", (CAT,))
        out = cur.fetchall()
    conn.close()
    return out


def main():
    prova = "--prova" in sys.argv
    mappa = fc.leggi_mappa(CAT)
    arts = {a[0]: a[1] for a in fc.articoli(CAT)}
    per_pag, note = {}, {}
    for cod, v1, fonti in collegati():
        if cod in mappa:
            continue
        fonti = [f for f in fonti if f]
        if len(fonti) != 1 or fonti[0] in ESCLUSE:
            continue
        if NON_PRODOTTO.search(v1 or ""):
            note[cod] = (arts.get(cod, ""), "la pagina %s non e' di questo pezzo: foto non usata" % fonti[0])
            continue
        per_pag.setdefault(fonti[0], []).append((cod, v1))
    for pag, el in sorted(per_pag.items()):
        print(pag.rsplit("/", 2)[1], len(el), "|", " ; ".join(v for _, v in el)[:200])
    print("pagine", len(per_pag), "- codici", sum(len(v) for v in per_pag.values()), "- esclusi", len(note))
    if prova:
        return
    nuove, ko, usati = {}, [], {}
    files = os.path.join(fc.cartella(CAT), "_file")
    for pag, el in sorted(per_pag.items()):
        t = requests.get(pag, headers={"User-Agent": fc.UA}, timeout=60).text
        time.sleep(0.7)
        m = re.search(r'<meta property="og:image" content="([^"]+)"', t)
        if not m:
            for cod, _ in el:
                note[cod] = (arts.get(cod, ""), "la pagina %s non ha una foto principale" % pag)
            continue
        u = html.unescape(m.group(1))
        nome = fc.nome_unico(CAT, u, usati)
        usati[nome] = u
        esito = fc.scarica(u, os.path.join(files, nome))
        if esito is not True:
            ko.append(u)
            continue
        aff = "media" if len(el) == 1 else "solo serie"
        for cod, _ in el:
            nuove[cod] = {"file": "_file/" + nome, "url": u, "pagina": pag, "affidabilita": aff}
    n = fc.aggiungi(CAT, nuove, ko)
    for cod, descr in arts.items():
        if cod not in nuove and cod not in mappa and cod not in note:
            note[cod] = (descr, "nessuna pagina di bampi.it con la foto di questo pezzo (la pagina Bamplast PP-tech e' di "
                                "tutto il sistema)" if cod in {c for c, v, f in collegati() if f == [list(ESCLUSE)[0]]}
                         else "nessuna pagina di bampi.it per questo prodotto")
    fc.senza(CAT, note)
    print("aggiunte", n, "- non scaricate", len(ko))


if __name__ == "__main__":
    main()
