# -*- coding: utf-8 -*-
"""Legge le pagine HTML del catalogo prodotti Geberit (catalog.geberit.it, in italiano) per il catalogo «Geberit».

Il catalogo online (Next.js) ha una pagina per prodotto (/it-IT/product/PRO_…) e una per gruppo di ricambi
(/it-IT/spare-part/SPT_…). Ogni pagina elenca gli ARTICOLI con il numero d'articolo Geberit (= codice fornitore del CSV:
«118.133.11.1», Mapress «68703»), il codice EAN, la descrizione breve, gli articoli sostituiti («Sostituito no. art.») e gli
attributi tecnici dell'articolo (nome, unita', valore: «d, ø / Diametro esterno (mm)» 15). I dati degli articoli sono nel
payload React della pagina stessa (self.__next_f.push): si leggono da li', senza chiamare l'API del sito.
Dalla pagina si tengono anche: titolo, percorso (categorie), le sezioni «Dati tecnici», «Destinazioni d'uso / Proprieta'»,
«Materiale in dotazione» e le «Informazioni aggiuntive» (testo). Schede dati, documenti, CAD sono PDF/ZIP: NON aperti.
robots.txt: «Disallow: *search*, /user/, /list/»: si leggono solo le pagine delle due sitemap (products, spare-parts).
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico.
Scrive fonti/geberit_com/pagine.json: [{url, titolo, percorso, articoli:[{id, ean, descrizione, sostituisce,
sostituito_da, attributi:[[nome, unita, valore], …]}], tecnici:[[etichetta, valore]…], usi:[righe], dotazione:[righe],
info:[righe]}]. Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_geberit.py
"""
import html
import json
import os
import re
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geberit_com", "pagine.json")
SITEMAP = ["https://catalog.geberit.it/products/it-IT/sitemap.xml",
           "https://catalog.geberit.it/spare-parts/it-IT/sitemap.xml"]


def righe(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<!--.*?-->", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>|</td>|</th>|</a>|</button>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    out = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    return [r for r in out if r]


def sezione(h, ident):
    m = re.search(r'<section[^>]*id="%s"' % ident, h)
    if not m:
        return ""
    fine = [x for x in (h.find("<section", m.end()), h.find("</main>", m.end())) if x > 0]
    return h[m.start(): min(fine) if fine else len(h)]


def coppie(rr):
    """righe «etichetta, valore» della tabella dei dati tecnici (desktop + mobile = doppioni)."""
    out = []
    for a, b in zip(rr[::2], rr[1::2]):
        if [a, b] not in out:
            out.append([a, b])
    return out


def payload(h):
    parti = re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', h, re.S)
    out = []
    for p in parti:
        try:
            out.append(json.loads(p))
        except ValueError:
            pass
    return "".join(out)


def pulito(x):
    return None if x in (None, "$undefined") or (isinstance(x, str) and x.startswith("$f:")) else x


def attributi(ta):
    attr = []
    if isinstance(ta, list):
        for a in ta:
            if isinstance(a, dict):
                vals = [v.get("value") for v in (a.get("values") or []) if isinstance(v, dict) and pulito(v.get("value")) is not None]
                attr.append([a.get("name"), pulito(a.get("unitOfMeasure")) or "", " / ".join(map(str, vals))])
    return attr


def articoli(pl):
    """articoli della pagina (quelli di «productArticlesData»; gli «Altri prodotti» no)."""
    dec = json.JSONDecoder()
    propri = set()
    for m in re.finditer(r'"productArticlesData":', pl):
        try:
            obj, _ = dec.raw_decode(pl, m.end())
        except ValueError:
            continue
        for a in obj.get("articles") or []:
            if isinstance(a, dict) and a.get("id"):
                propri.add(a["id"])
    trovati = {}
    for m in re.finditer(r'\{"href":"https://api\.prd\.mbp\.geberit\.com/product-data/v3/articles/', pl):
        try:
            obj, _ = dec.raw_decode(pl, m.start())
        except ValueError:
            continue
        aid = obj.get("id")
        if propri and aid not in propri:
            continue
        attr = attributi(obj.get("technicalAttributes"))
        voce = {"id": aid, "ean": pulito(obj.get("eanCode")), "descrizione": pulito(obj.get("description")),
                "sostituisce": pulito(obj.get("replacementFor")), "sostituito_da": pulito(obj.get("replacedBy")),
                "attributi": attr}
        vecchia = trovati.get(aid)
        if vecchia is None or len(attr) > len(vecchia["attributi"]) or (voce["ean"] and not vecchia["ean"]):
            trovati[aid] = voce
    return list(trovati.values())


def ricambi(pl):
    """pagina di ricambi: gruppo (nome, serie, anni) + posizioni (id, nome, note) + articoli per cui vale."""
    dec = json.JSONDecoder()
    for m in re.finditer(r'\{"href":"https://api\.prd\.mbp\.geberit\.com/product-data/v3/spare-parts/', pl):
        try:
            obj, _ = dec.raw_decode(pl, m.start())
        except ValueError:
            continue
        if not isinstance(obj.get("positions"), list):
            continue
        pos = []
        for p in obj["positions"]:
            if isinstance(p, dict):
                pos.append({"id": pulito(p.get("id")), "prodotto": pulito(p.get("productId")), "posizione": pulito(p.get("position")),
                            "nome": pulito(p.get("name")), "note": pulito(p.get("remarks")),
                            "sostituisce": pulito(p.get("replacementFor")), "sostituito_da": pulito(p.get("replacedBy")),
                            "attributi": attributi(p.get("technicalAttributes"))})
        validi = [[pulito(v.get("id")), pulito(v.get("name"))] for v in obj.get("validForArticles") or [] if isinstance(v, dict)]
        return {"gruppo": pulito(obj.get("name")), "serie": pulito(obj.get("series")), "marca": pulito(obj.get("brand")),
                "da": pulito(obj.get("manufactureFrom")), "a": pulito(obj.get("manufactureTo")),
                "info": [x for x in obj.get("additionalInformation") or [] if isinstance(x, str)],
                "posizioni": pos, "validi": validi}
    return None


def leggi(url, h):
    m = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", h)
    titolo = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).split()) if m else ""
    i, k = h.find("<main"), h.find("</main>")
    rp = righe(h[i:k]) if i >= 0 else []
    percorso = []
    if titolo in rp and "Toggle menu" in rp[:rp.index(titolo)]:
        percorso = rp[rp.index("Toggle menu") + 1: rp.index(titolo)]
    pl = payload(h)
    if "/spare-part/" in url:
        return {"url": url, "titolo": titolo, "percorso": percorso, "ricambi": ricambi(pl)}
    art = righe(sezione(h, "article"))
    info = art[art.index("Informazioni aggiuntive") + 1:] if "Informazioni aggiuntive" in art else []
    tec = righe(sezione(h, "technicalData"))
    if tec and tec[0] == "Dati tecnici":
        tec = tec[1:]
    usi = righe(sezione(h, "applicationPurposes"))
    dot = righe(sezione(h, "delivery"))
    return {"url": url, "titolo": titolo, "percorso": percorso, "articoli": articoli(pl),
            "tecnici": coppie(tec), "usi": usi, "dotazione": dot, "info": info}


def get(url):
    for prova in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=90)
            time.sleep(0.7)
            return r
        except requests.RequestException as e:
            print("errore", e, url, flush=True)
            time.sleep(5)
    return None


def salva(pagine):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(pagine, f, ensure_ascii=False, indent=0)
    for prova in range(5):
        try:
            os.replace(tmp, OUT)
            return
        except PermissionError:
            time.sleep(2)


def main():
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["url"] for p in pagine}
    urls = []
    for s in SITEMAP:
        r = get(s)
        urls += re.findall(r"<loc>([^<]+)</loc>", r.text)
    da = [u for u in dict.fromkeys(urls) if u not in fatte]
    print("pagine", len(set(urls)), "- gia' lette", len(fatte), "- da leggere", len(da), flush=True)
    for i, u in enumerate(da, 1):
        r = get(u)
        if r is None or r.status_code != 200:
            print("HTTP", r.status_code if r is not None else "-", u, flush=True)
            continue
        try:
            pagine.append(leggi(u, r.text))
        except Exception as e:  # una pagina strana non ferma la lettura
            print("non letta", u, e, flush=True)
            continue
        if i % 25 == 0:
            salva(pagine)
            print(i, "/", len(da), flush=True)
    salva(pagine)
    print("fatto: pagine", len(pagine), flush=True)


if __name__ == "__main__":
    main()
