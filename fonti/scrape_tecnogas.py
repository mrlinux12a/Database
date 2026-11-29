# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.tecnogas.net per il catalogo «Tecnogas».

Scraping educato: elenco delle pagine dalle sitemap pubbliche (product-sitemap*.xml, solo /prodotto/ = italiano), una
richiesta alla volta, pausa 0,7 s, User-Agent generico, robots.txt rispettato (esclude solo carrello e wp-admin). Nessun PDF
(le «schede tecniche» sono PDF: si annota solo il loro indirizzo, non si aprono senza il permesso dell'utente).
Di ogni pagina si tengono: percorso (breadcrumb), titolo, sottotitolo («Modello VENERE»), righe della tabella delle varianti
(sku = codice fornitore con gli zeri davanti, «modello» = descrizione della variante), testo «Informazioni prodotto», tabella
«Caratteristiche tecniche» (righe «CHIAVE | valore»). NIENTE prezzi e niente «Dati fisici» (imballo/logistica).
Scrive fonti/tecnogas_net/pagine.json: [{url, percorso, titolo, sottotitolo, varianti:[{sku, modello}], info:[...],
caratteristiche:[...], pdf:[...]}]. Ripresa: rilegge solo le pagine mancanti (salva ogni 50 pagine).
Uso:  py -3.15 fonti/scrape_tecnogas.py            pagine prodotto delle categorie Condizionamento e Ventilazione
      py -3.15 fonti/scrape_tecnogas.py --tutto    tutte le pagine prodotto italiane della sitemap (1.476, ~3 ore)
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
SITEMAP = "https://www.tecnogas.net/product-sitemap%s.xml"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tecnogas_net", "pagine.json")


def righe(blocco):
    b = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", blocco)
    b = re.sub(r"\s+", " ", b)                       # gli a capo del sorgente non contano: contano i tag
    b = re.sub(r"<(br|/p|/tr|/li|/h\d|/div|/ul)[^>]*>", "\n", b)
    b = re.sub(r"<li[^>]*>", "\n- ", b)
    b = re.sub(r"<t[dh][^>]*>", " | ", b)
    b = html.unescape(re.sub(r"<[^>]+>", "", b)).replace("\xa0", " ")
    out = []
    for x in b.split("\n"):
        x = " ".join(x.split()).strip()
        x = re.sub(r"^\|\s*", "", x)
        if x and x != "|":
            out.append(x)
    return out


def sezione(t, titolo):
    """contenuto del primo <div class="content"> dopo <h3>titolo</h3>"""
    i = t.find("<h3>%s</h3>" % titolo)
    if i < 0:
        return []
    j = t.find('<div class="content">', i)
    k = t.find("</section>", j)
    fine = min(x for x in (t.find('<div class="feature">', j), t.find('<div class="info">', j), k) if x > 0)
    return righe(t[j:fine])


def leggi(url):
    t = requests.get(url, headers=UA, timeout=40).text
    p = {"url": url}
    m = re.search(r'"@type":"BreadcrumbList".*?"itemListElement":(\[.*?\])\}', t)
    if m:
        try:
            p["percorso"] = [x.get("name", "") for x in json.loads(m.group(1))]
        except ValueError:
            p["percorso"] = re.findall(r'"name":"([^"]+)"', m.group(1))
    m = re.search(r'<h1 class="product_title[^"]*">(.*?)</h1>', t, re.S)
    p["titolo"] = " ".join(righe(m.group(1))) if m else ""
    m = re.search(r'woocommerce-product-details__short-description">(.*?)</div>', t, re.S)
    p["sottotitolo"] = " ".join(righe(m.group(1))) if m else ""
    var = []
    for m in re.finditer(r'<tr id="([^"]+)">(.*?)</tr>', t, re.S):
        mod = re.search(r'<td class="mod"[^>]*>(.*?)</td>', m.group(2), re.S)
        var.append({"sku": m.group(1).strip(), "modello": " ".join(righe(mod.group(1))) if mod else ""})
    p["varianti"] = var
    p["info"] = sezione(t, "Informazioni prodotto")
    p["caratteristiche"] = sezione(t, "Caratteristiche tecniche")
    p["pdf"] = sorted(set(re.findall(r'href="([^"]+\.pdf)"', t, re.I)))
    return p


def salva(pagine):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=1)
    for prova in range(10):             # su Windows il file e' bloccato se un altro programma lo sta leggendo (2026-11-25)
        try:
            os.replace(OUT + ".tmp", OUT)
            return
        except PermissionError:
            time.sleep(3)
    print("ATTENZIONE: %s bloccato, i dati sono in %s.tmp (rinominalo)" % (OUT, OUT), flush=True)


def prodotti_delle_categorie(rami=("condizionamento", "ventilazione")):
    """Le pagine prodotto elencate nelle categorie (e sottocategorie, con le pagine /page/N/) dei rami dati: il sito ha
    1.476 pagine prodotto (anche riscaldamento, fumisteria, gas...), il catalogo Tecnogas e' tutto in «Condizionamento»
    (con VMC e barriere d'aria anche in «Ventilazione»). Leggere solo queste dimezza il tempo (~2-8 s a pagina)."""
    xml = requests.get("https://www.tecnogas.net/product_cat-sitemap.xml", headers=UA, timeout=30).text
    cat = [u for u in re.findall(r"<loc>([^<]+)</loc>", xml)
           if "/categoria-prodotto/" in u and any("/categoria-prodotto/%s/" % r in u for r in rami)]
    urls, viste = [], set()
    coda = list(cat)
    while coda:
        c = coda.pop(0)
        if c in viste:
            continue
        viste.add(c)
        time.sleep(0.7)
        try:
            t = requests.get(c, headers=UA, timeout=60).text
        except Exception as e:
            print("ERRORE", c, e, flush=True)
            continue
        urls += re.findall(r'<a href="(https://www\.tecnogas\.net/prodotto/[^"]+)" class="woocommerce-LoopProduct-link', t)
        coda += [p for p in re.findall(r'href="(%s/page/\d+/)"' % re.escape(c.rstrip("/")), t) if p not in viste]
    print(len(viste), "pagine di categoria", flush=True)
    return list(dict.fromkeys(urls))


def main():
    import sys
    if "--tutto" in sys.argv:                    # tutte le pagine prodotto della sitemap
        urls = []
        for n in ("", "2", "3", "4", "5", "6"):
            xml = requests.get(SITEMAP % n, headers=UA, timeout=30).text
            urls += [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if "/prodotto/" in u]
            time.sleep(0.7)
    else:
        urls = prodotti_delle_categorie()
    urls = list(dict.fromkeys(urls))
    print(len(urls), "pagine")
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
        fatte = {p["url"] for p in pagine}
        urls = [u for u in urls if u not in fatte]
        print("gia' lette", len(fatte), "- da leggere", len(urls), flush=True)
    for i, u in enumerate(urls, 1):
        try:
            pagine.append(leggi(u))
        except Exception as e:
            print("ERRORE", u, e, flush=True)
        if i % 50 == 0:
            salva(pagine)
            print(i, flush=True)
        time.sleep(0.7)
    salva(pagine)
    print("scritte", len(pagine), "pagine in", OUT)


if __name__ == "__main__":
    main()
