# -*- coding: utf-8 -*-
"""Legge le pagine prodotto (HTML, in italiano) di www.ercos.it per il catalogo «Ercos - Ponsi».

Il sito (Ercos S.p.a., Rodengo Saiano BS; Ponsi = marchio dei sedili) ha pagine di elenco /it/prodotti/<linea> e pagine
prodotto /it/prodotto/<nome>-<codice>?product_id=N. Ogni prodotto ha delle VARIANTI (finitura, misura, ...): la pagina
mostra il codice della variante scelta («Codice: BPMAROSTON7080») e le «Caratteristiche tecniche» della variante.
Le varianti si leggono con la stessa richiesta che fa la pagina quando si sceglie una finitura o una misura
(POST onSelectAttribute -> JSON con code, values, description): una richiesta per combinazione.
Saltate le linee «Caldo» (radiatori, scaldasalviette, valvole d'arredo): non sono nel catalogo.
Scraping educato: una richiesta alla volta, pausa 0,7 s, User-Agent generico (robots.txt: nessun divieto). Nessun PDF
(le schede tecniche e le istruzioni sono PDF: NON aperte).
Scrive fonti/ercos_it/pagine.json: [{url, product_id, titolo, codice, testo, chiavi, varianti:[{code, values, testo}]}].
Ripresa: rilancia finche' «da leggere 0».
Uso:  py -3.15 fonti/scrape_ercos.py [--elenco]
"""
import html
import itertools
import json
import os
import re
import sys
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; catalog-research)"}
BASE = "https://www.ercos.it"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ercos_it", "pagine.json")
CALDO = re.compile(r"caldo|radiator|comby|liberty|colonnine|e-100|elettra|scaldasalviette|monica|tekno|opera|"
                   r"^square-|valvole-darredo|adattatori|complementi-ed-accessori|ricambi-e-accessori|^square$")

S = requests.Session()


def get(url):
    r = S.get(url, headers=UA, timeout=30)
    time.sleep(0.7)
    return r.text


def testo(t):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    righe = [" ".join(html.unescape(r).replace("\xa0", " ").split()) for r in t.split("\n")]
    return [r for r in righe if r]


def parte_centrale(righe):
    """Dal titolo del prodotto fino a «Prodotti correlati» / «Seguici»."""
    ini = 0
    for i, r in enumerate(righe):
        if r.startswith("Cerca prodotti"):
            ini = i + 1
    fine = len(righe)
    for i, r in enumerate(righe):
        if i > ini and (r == "Prodotti correlati" or r.startswith("Seguici sui")):
            fine = i
            break
    return righe[ini:fine]


def elenco():
    home = get(BASE + "/it")
    linee = sorted(set(re.findall(r'href="(?:https://www\.ercos\.it)?/it/prodotti/([^"#?]+)"', home)))
    linee = [l for l in linee if not CALDO.search(l)]
    prodotti = {}
    for l in linee:
        n = 1
        while True:
            t = get(BASE + "/it/prodotti/" + l + ("?page=%d" % n if n > 1 else ""))
            nuovi = 0
            for slug in re.findall(r'href="(?:https://www\.ercos\.it)?/it/prodotto/([^"?#]+)', t):
                if slug not in prodotti:
                    nuovi += 1
                prodotti.setdefault(slug, {"slug": slug, "linee": set()})["linee"].add(l)
            n += 1
            if not nuovi or not re.search(r'[?&]page=%d' % n, t):    # elenchi su piu' pagine
                break
    return linee, prodotti


def leggi_prodotto(slug):
    url = "%s/it/prodotto/%s" % (BASE, slug)
    t = get(url)
    m = re.search(r"handleSelect(?:Click|Change)\([^,]+, '(\d+)'", t) or re.search(r"product_id=(\d+)", t)
    pid = m.group(1) if m else ""
    righe = parte_centrale(testo(t))
    cod = re.search(r"Codice:\s*</[^>]+>\s*([^<]+)", t)
    cod = cod.group(1).strip() if cod else ""
    tit = re.search(r"<title>(.*?)</title>", t, re.S)
    chiavi = {}
    for val, _p, key in re.findall(r"handleSelectClick\('([^']*)', '(\d+)', '([a-z_]+)'", t):
        chiavi.setdefault(key, [])
        if html.unescape(val) not in chiavi[key]:
            chiavi[key].append(html.unescape(val))
    for m in re.finditer(r"handleSelectChange\(this, '\d+', '([a-z_]+)', '([^']*)'\)\">(.*?)</select>", t, re.S):
        key = m.group(1)
        chiavi[key] = [html.unescape(v) for v in re.findall(r'<option value="([^"]*)"', m.group(3))]
    att = re.search(r"handleSelect(?:Click|Change)\([^,]+, '\d+', '[a-z_]+', '([^']*)'\)", t)
    default = json.loads(html.unescape(att.group(1))) if att else {}
    varianti = esplora(url, pid, chiavi, default, [])
    return {"url": url, "product_id": pid, "titolo": html.unescape(tit.group(1)).strip() if tit else "",
            "codice": cod, "testo": righe, "chiavi": chiavi, "default": default, "varianti": varianti}


def _valori(frammento):
    """Valori dei selettori nell'HTML di una risposta: la pagina mostra solo le finiture disponibili per la misura scelta."""
    out = {}
    for val, _p, key in re.findall(r"handleSelectClick\('([^']*)', '(\d+)', '([a-z_]+)'", frammento):
        out.setdefault(key, set()).add(html.unescape(val))
    for m in re.finditer(r"handleSelectChange\(this, '\d+', '([a-z_]+)', '[^']*'\)\">(.*?)</select>", frammento, re.S):
        out.setdefault(m.group(1), set()).update(html.unescape(v) for v in re.findall(r'<option value="([^"]*)"', m.group(2)))
    return out


def esplora(url, pid, chiavi, default, varianti, fatte=None):
    """Tutte le combinazioni dei selettori; i valori nuovi visti nelle risposte (finiture di un'altra misura) si aggiungono."""
    if not chiavi:
        return varianti
    keys = list(chiavi)
    h = dict(UA)
    h.update({"X-OCTOBER-REQUEST-HANDLER": "onSelectAttribute", "X-Requested-With": "XMLHttpRequest"})
    visti = {v["code"] for v in varianti}
    fatte = set(fatte or ())
    if varianti:                       # combinazioni gia' trovate in una lettura precedente
        fatte |= {tuple(v["values"].get(k) for k in keys) for v in varianti}
    while True:
        nuove = [c for c in itertools.product(*[chiavi[k] for k in keys]) if c not in fatte]
        if not nuove:
            break
        for combo in nuove:
            fatte.add(combo)
            attr = dict(default)
            attr.update(dict(zip(keys[:-1], combo[:-1])))
            try:
                r = S.post(url, headers=h, timeout=30, data={
                    "product_id": pid, "variant_attributes": json.dumps(attr, ensure_ascii=False),
                    "variant_key": keys[-1], "variant_value": combo[-1]})
                time.sleep(0.7)
                d = r.json()
            except Exception as e:
                print("  ERRORE variante", pid, combo, e)
                continue
            if not isinstance(d, dict):
                continue
            for key, vals in _valori(d.get("#variants") or "").items():
                if key in chiavi:
                    for x in sorted(vals):
                        if x not in chiavi[key]:
                            chiavi[key].append(x)
            v = d.get("variant")
            if not isinstance(v, dict) or v.get("code") in visti:
                continue
            visti.add(v["code"])
            varianti.append({"code": v.get("code"),
                             "values": {k: x.get("value") for k, x in (v.get("values") or {}).items()},
                             "testo": testo(v.get("description") or "")})
    return varianti


def completa():
    """Seconda passata sui prodotti con piu' selettori: cerca le finiture che la pagina mostrava solo per altre misure."""
    with open(OUT, encoding="utf-8") as f:
        pagine = json.load(f)
    for i, p in enumerate(pagine):
        if len(p["chiavi"]) < 2 or p.get("completo"):
            continue
        prima = len(p["varianti"])
        esplora(p["url"], p["product_id"], p["chiavi"], p.get("default") or (p["varianti"][0]["values"] if p["varianti"] else {}), p["varianti"])
        p["completo"] = True
        print(i + 1, "/", len(pagine), p["codice"], prima, "->", len(p["varianti"]), "varianti", flush=True)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(pagine, f, ensure_ascii=False, indent=0)
    print("fatto completa")


def cerca(file_codici):
    """Terza passata: i codici del catalogo che non sono in nessuna pagina letta si cercano con la ricerca del sito
    (/it/risultati-ricerca?q=CODICE); le pagine prodotto trovate e non ancora lette si leggono come le altre
    (es. le versioni nero opaco dei miscelatori, che gli elenchi non mostrano)."""
    with open(OUT, encoding="utf-8") as f:
        pagine = json.load(f)
    fatte = {p["slug"] for p in pagine}
    with open(file_codici, encoding="utf-8") as f:
        codici = [c.strip() for c in f if c.strip()]
    nuovi = []
    for c in codici:
        t = get(BASE + "/it/risultati-ricerca?q=" + c)
        for slug in re.findall(r'href="(?:https://www\.ercos\.it)?/it/prodotto/([^"?#]+)', t):
            if slug not in fatte and slug not in nuovi:
                nuovi.append(slug)
    print("codici cercati", len(codici), "- pagine nuove", len(nuovi), flush=True)
    for i, slug in enumerate(nuovi):
        try:
            p = leggi_prodotto(slug)
            p["slug"] = slug
            p["linee"] = ["(ricerca)"]
            pagine.append(p)
            print(i + 1, "/", len(nuovi), p["codice"], len(p["varianti"]), "varianti", flush=True)
        except Exception as e:
            print("ERRORE", slug, e, flush=True)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(pagine, f, ensure_ascii=False, indent=0)
    print("fatto cerca")


def main():
    if "--completa" in sys.argv:
        return completa()
    if "--cerca" in sys.argv:
        return cerca(sys.argv[sys.argv.index("--cerca") + 1])
    pagine = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            pagine = json.load(f)
    fatte = {p["slug"] for p in pagine}
    linee, prodotti = elenco()
    print("linee", len(linee), "prodotti", len(prodotti))
    if "--elenco" in sys.argv:
        for slug, d in sorted(prodotti.items()):
            print(slug, sorted(d["linee"]))
        return
    da = [(slug, d) for slug, d in prodotti.items() if slug not in fatte]
    print("gia' letti", len(fatte), "- da leggere", len(da))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for i, (slug, d) in enumerate(da):
        try:
            p = leggi_prodotto(slug)
            p["slug"] = slug
            p["linee"] = sorted(d["linee"])
            pagine.append(p)
            print(i + 1, "/", len(da), p["codice"], len(p["varianti"]), "varianti", flush=True)
        except Exception as e:
            print("ERRORE", slug, e, flush=True)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(pagine, f, ensure_ascii=False, indent=0)
    print("fatto; da leggere ancora", len([1 for s in prodotti if s not in {p["slug"] for p in pagine}]))


if __name__ == "__main__":
    main()
