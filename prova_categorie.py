"""Prova automatica della pagina Categorie (passo 1 di proposte_ricerca/PIANO.md, 2026-12-08).

Rifà la strada di chi cerca dalla pagina Categorie (#/famiglie): scrive una frase, guarda le schede dei tipi, apre il tipo
giusto con i filtri letti dalla frase e guarda i prodotti della prima schermata. Non scrive nel database.

Per essere uguale alla pagina usa il SUO codice:
  - le schede: le funzioni di web/index.html (dividiFrase, vicinanza, schedePerFrase, serveCorrezione, fraseCorretta),
    lette dal file ed eseguite con node (il blocco da «/* ===== FAMIGLIE» a «// == fine della logica delle schede»);
  - il resto: le funzioni di web/server.py chiamate direttamente (elenco_famiglie, suggerisci, filtri_tipo, cerca), con
    l'indice della ricerca costruito qui (~20 s), senza passare dal sito.
Come la pagina: se nessun tipo ha le parole scritte la frase si corregge con /api/suggerisci; /api/filtri_tipo si chiede
per le prime 40 schede e quelle senza articoli vanno in fondo; il tipo si apre con tutti i filtri letti (f=chiave::valore),
la parola trovata solo nei nomi come ricerca (ordine per rilevanza) e la marca come catalogo; prodotti, non articoli.

Le frasi e le risposte giuste sono in prove_categorie.json:
  {"q": frase, "tipi": [nomi dei tipi giusti, "madre:Nome" = un tipo qualsiasi di quella madre, "rx:regex" = i tipi con
                        quel nome],
   "misure": [[chiave, regex], ...]   chiave (anche «diametro|dimensioni») che il resto della frase deve diventare nel tipo
                                      giusto, e tutti i valori del filtro devono combaciare con la regex; chiave "nome" =
                                      parola cercata nei nomi; ogni parola rimasta senza filtro («nessuno con …») = sbagliato
   "pezzo": {"nome": regex sul nomeV2 del prodotto, "attr": {chiave: regex}}   il pezzo giusto (anche uno solo degli
                                      articoli del prodotto deve avere quei valori)
   "caselle": [regex, ...]            le caselle della pagina (passo 6, 2026-12-09: «slot» di /api/filtri_tipo, quelle
                                      del primo tipo con articoli): ogni regex deve combaciare con una casella scritta
                                      «etichetta: valore», le celle con « · » e le proposte tra parentesi («Ø: 16 · (16) ·
                                      (16)», «Attacco: 3/4" · 1/2"», «angolo: 90°», «tubo: ?» = vuota)
   "fonte": "registro" | "8/12" | "pdf" ..., "nota": "...", "stato": "da_confermare" (risposta giusta non sicura: si
   conta a parte)}
Per ogni frase dice: (1) il tipo giusto è nelle prime 3 schede? (2) la misura è stata letta giusta? (3) il pezzo giusto è
nella prima schermata del tipo (--schermata, default 10 prodotti)?

In più un CAMPIONE di prodotti cercati con le parole del loro catalogo (le prime parole del nomeV2 senza misure, come
proposte_ricerca/bozze/cat_vs_nome.py dell'8/12): il tipo dell'articolo è tra le prime 3 / 8 schede? e la ricerca per nome
lo trova tra i primi 30 articoli? Il campione è sempre lo stesso (ordinato per md5 del codice).

Uso:
  py -3.15 prova_categorie.py                       prova tutto e salva in proposte_ricerca/prove/categorie_<data>.json
  py -3.15 prova_categorie.py --mostra              e stampa ogni frase con schede, filtri e prodotti
  py -3.15 prova_categorie.py --solo "tee 16" --mostra   solo queste frasi (ripetibile), non salva
  py -3.15 prova_categorie.py --campione 0          senza il campione (piu' veloce)
  py -3.15 prova_categorie.py --confronta A.json B.json   che cosa e' cambiato tra due prove salvate
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "web"))
sys.path.insert(0, BASE)
os.chdir(BASE)
import server  # noqa: E402  (legge anche .env tramite arricchimento)
import motore  # noqa: E402
from psycopg2.pool import ThreadedConnectionPool  # noqa: E402

INDEX = os.path.join(BASE, "web", "index.html")
FRASI = os.path.join(BASE, "prove_categorie.json")
CARTELLA = os.path.join(BASE, "proposte_ricerca", "prove")

# codice della pagina eseguito con node: le funzioni pure delle schede + questo pezzo che legge le frasi da stdin
DRIVER = r"""
const fs = require("fs"), vm = require("vm");
const src = fs.readFileSync(process.argv[1], "utf8");
const riga = src.match(/^const norm = .*$/m);
const i = src.indexOf("/* ================= FAMIGLIE"), j = src.indexOf("// == fine della logica delle schede");
if (!riga || i < 0 || j < i) { console.error("blocco delle schede non trovato in index.html"); process.exit(2); }
const dati = JSON.parse(fs.readFileSync(0, "utf8"));
const ctx = { dati, uscita: null };
vm.runInNewContext(riga[0] + "\n" + src.slice(i, j) + `
const fam = dati.famiglie;
for (const v of dati.voci) v.q = riscrivi(v.q, dati.riscritture);
uscita = dati.fase === "a" ? dati.voci.map((v) => serveCorrezione(v.q, fam))
  : dati.fase === "c" ? dati.voci.map((v) => forseCerchi(
      schedePerFrase(v.capito ? fraseCorretta(v.q, v.capito) : v.q, fam, v.macro || "", false), fam, v.trovati, v.ordine, v.nome_capito)
      .map((f) => f.id))
  : dati.voci.map((v) => {
      const frase = v.capito ? fraseCorretta(v.q, v.capito) : v.q;
      const s = schedePerFrase(frase, fam, v.macro || "", false);
      return { frase, tipo: s.div.tipo, resto: s.div.resto, fuori: s.fuori, ids: s.lista.map((f) => f.id) };
    });`, ctx);
process.stdout.write(JSON.stringify(ctx.uscita));
"""


def node(fase, famiglie, voci):
    r = subprocess.run(["node", "-e", DRIVER, INDEX], input=json.dumps(
        {"fase": fase, "famiglie": famiglie, "voci": voci, "riscritture": motore.riscritture()}),
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("node: " + r.stderr.strip())
    return json.loads(r.stdout)


def schede(famiglie, voci):
    """Per ogni voce {q, macro}: la frase (corretta se serve), il nome del tipo, il resto e le schede (id) come la pagina
    prima di /api/filtri_tipo."""
    serve = node("a", famiglie, voci)
    for v, s in zip(voci, serve):
        v["capito"] = server.suggerisci(v["q"]).get("capito") if s else None
    return node("b", famiglie, voci)


def forse(famiglie, voci, risposte):
    """La riga «Forse cerchi» di ogni frase (forseCerchi della pagina, con i tipi della ricerca per nome di /api/articoli):
    la aggiunge alle risposte di schede()."""
    for v, sc in zip(voci, risposte):
        r = server.cerca(v["q"], 1, "", "", "rilevanza", "", 0, (), "asc", False)
        v["trovati"], v["nome_capito"] = r.get("famiglie_trovate", []), r.get("capito", [])
        ids = sc["ids"]                                  # l'ordine sullo schermo: le schede senza articoli in fondo
        per = server.filtri_tipo(ids[:40], sc["resto"])["per"] if sc["resto"] and ids else {}
        spente = {i for i in ids[:40] if per.get(i) and not per[i]["n"]}
        v["ordine"] = [i for i in ids if i not in spente] + [i for i in ids if i in spente]
    for sc, ids in zip(risposte, node("c", famiglie, voci)):
        sc["forse"] = ids
    return risposte


def norm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if not ("̀" <= c <= "ͯ")).lower()


# ---- una frase ---------------------------------------------------------------------------------------------------------
def tipi_attesi(voce, fam_per_id):
    nomi = set()
    for t in voce.get("tipi", []):
        if t.startswith("madre:"):
            m = t[6:]
            nomi |= {f["nome"] for f in fam_per_id.values() if f.get("madre") == m or f["nome"] == m}
        elif t.startswith("rx:"):
            nomi |= {f["nome"] for f in fam_per_id.values() if re.search(t[3:], f["nome"], re.I)} or {t}
        else:
            nomi.add(t)
    return nomi


def testo_casella(s):
    """Una casella come la mostra la pagina: «Ø: 16 · (16) · (16)» (celle; tra parentesi le proposte), «angolo: 90°»,
    «tubo: ?» (vuota)."""
    if s.get("celle"):
        v = " · ".join("(%s)" % c["v"] if c.get("proposta") else c["v"] for c in s["celle"])
    else:
        v = s.get("valore") or "?"
    return "%s: %s" % (s.get("etichetta") or s["chiave"], v)


def prova_frase(voce, sc, fam_per_id, schermata):
    """sc = risposta di node per la frase. -> dizionario dei risultati (serializzabile)."""
    ids = sc["ids"]
    ordine, per, r = ids, {}, None
    if sc["resto"] and ids:                             # come la pagina: filtri per le prime 40 schede, le spente in fondo
        r = server.filtri_tipo(ids[:40], sc["resto"])
        per = r["per"]
        spente = [i for i in ids[:40] if per.get(i) and not per[i]["n"]]
        ordine = [i for i in ids if i not in spente] + spente
    nomi = [fam_per_id[i]["nome"] for i in ordine]
    attesi = tipi_attesi(voce, fam_per_id)
    posto = next((k + 1 for k, n in enumerate(nomi) if n in attesi), 0)
    if attesi - {f["nome"] for f in fam_per_id.values()}:
        print("ATTENZIONE: «%s»: tipi attesi che non esistono: %s" % (voce["q"], sorted(attesi - {f["nome"] for f in fam_per_id.values()})))
    ris = {"q": voce["q"], "frase": sc["frase"], "tipo_letto": sc["tipo"], "resto": sc["resto"], "fuori": sc["fuori"],
           "n_schede": len(ordine), "primi": nomi[:5], "posto_tipo": posto,
           "ok_tipo": 0 < posto <= 3 if attesi else None, "stato": voce.get("stato", ""), "fonte": voce.get("fonte", "")}
    ris["forse"] = [fam_per_id[i]["nome"] for i in sc.get("forse", []) if i in fam_per_id]
    # (1 bis) il tipo giusto si vede subito: nelle prime 3 schede o nella riga «Forse cerchi»
    ris["ok_visto"] = ris["ok_tipo"] or bool(attesi & set(ris["forse"])) if attesi else None
    if not attesi and ordine:                            # frase senza risposta giusta (--solo): si apre la prima scheda
        posto = 1
    fid = ordine[posto - 1] if posto else None
    info = per.get(fid) if fid is not None else None
    if posto and sc["resto"] and posto > 40:
        info = None                                      # la pagina non legge i filtri oltre la 40a scheda
    ris["tipo_aperto"] = fam_per_id[fid]["nome"] if fid is not None else ""
    ris["filtri"] = [[f["chiave"], f["valori"][:6], f["testo"]] for f in (info or {}).get("filtri", [])]
    ris["nel_nome"] = (info or {}).get("testo", "")
    ris["mancano"] = (info or {}).get("mancano", [])
    ris["marca"] = (info or {}).get("catalogo", "")
    # (2) la misura letta giusta?
    if voce.get("misure"):
        if not fid:
            ris["ok_misure"], ris["perche_misure"] = False, "tipo giusto assente"
        elif info is None:
            ris["ok_misure"], ris["perche_misure"] = False, "filtri non letti"
        else:
            ok, perche = True, []
            for chiave, rx in voce["misure"]:
                if chiave == "nome":
                    buono = bool(re.search(rx, info.get("testo", ""), re.I))
                else:
                    f = [x for x in info["filtri"] if re.fullmatch(chiave, x["chiave"])]
                    buono = bool(f) and all(re.search(rx, v, re.I) for x in f for v in x["valori"])
                if not buono:
                    ok = False
                    perche.append("%s ~ %s" % (chiave, rx))
            ris["ok_misure"], ris["perche_misure"] = ok, "; ".join(perche)
    # (2 bis) le caselle (passo 6): quelle del primo tipo con articoli, come la pagina (che le chiede anche senza resto)
    if voce.get("caselle"):
        if not ids:
            ris["ok_caselle"], ris["perche_caselle"] = False, "nessuna scheda"
        else:
            rc = r if r is not None else server.filtri_tipo(ids[:40], sc["resto"])
            ris["caselle"] = [testo_casella(s) for s in rc.get("slot", [])]
            ris["guida"] = fam_per_id.get(rc.get("guida"), {}).get("nome", "")
            manca = [rx for rx in voce["caselle"] if not any(re.search(rx, t, re.I) for t in ris["caselle"])]
            ris["ok_caselle"], ris["perche_caselle"] = not manca, "; ".join(manca)
    # parole del resto che nel tipo giusto non trovano niente: la scheda diventa «nessuno con …» e va in fondo
    ris["ok_parole"] = not ris["mancano"] if (fid and sc["resto"] and info is not None) else None
    # (3) il pezzo giusto nella prima schermata del tipo aperto con i filtri
    if voce.get("pezzo") or fid:
        prodotti, tot = [], 0
        if fid:
            q = (info or {}).get("testo", "")
            filtri = [(f["chiave"], v) for f in (info or {}).get("filtri", []) for v in f["valori"]]
            r = server.cerca(q, 1, "", "", "rilevanza" if q else "comune", (info or {}).get("catalogo", ""), fid, filtri,
                             "asc", True)
            tot = r["totale_p"]
            for p in r["prodotti"]:
                righe = [r["righe"][k] for k in p["righe"]]
                prodotti.append({"nome": p["nome"] or righe[0]["nome2"] or righe[0]["nome"], "cat": righe[0]["catalogo"],
                                 "n": p["n"], "attr": [{k: v for k, v, _, _ in x["attr"]} for x in righe]})
        ris["prodotti"] = [[p["cat"], p["nome"], p["n"]] for p in prodotti[:schermata]]
        ris["totale_prodotti"] = tot
        pz = voce.get("pezzo")
        if pz:
            def giusto(p):
                if pz.get("nome") and not re.search(pz["nome"], p["nome"] or "", re.I):
                    return False
                return any(all(k in a and re.search(rx, a[k] or "", re.I) for k, rx in (pz.get("attr") or {}).items())
                           for a in p["attr"])
            ris["posto_pezzo"] = next((k + 1 for k, p in enumerate(prodotti) if giusto(p)), 0)
            ris["ok_pezzo"] = 0 < ris["posto_pezzo"] <= schermata
            ris["ok_pezzo3"] = 0 < ris["posto_pezzo"] <= 3
    return ris


# ---- campione di prodotti con le parole del catalogo (come bozze/cat_vs_nome.py) ----------------------------------------
RX_MISURA_TESTA = re.compile(r"\d|^[ø½¼¾]|^(mezz[oa]|pol|poll\w*|pollic\w*|quart[oi]|trequarti|ottav[oi]|dn|pn|diametro|"
                             r"maschio|femmina|bimaschio|bifemmina|mf|fm|ff|mm|m[/x-]?f|f[/x-]?f|m|f)$", re.I)


def testa(v2):
    t = re.sub(r"\([^)]*\)", " ", (v2 or "").split(",")[0])
    return " ".join([x for x in t.split() if not RX_MISURA_TESTA.search(x)][:4])


def campione(n, famiglie, fam_per_id):
    def leggi(cur):
        cur.execute("SELECT m.codice, m.catalogo, coalesce(m.nomev2,''), m.famiglia_id FROM materiale m JOIN famiglia f "
                    "ON f.id = m.famiglia_id WHERE f.nome <> 'Ambiguità'")
        return cur.fetchall()
    per_prod = {}
    for r in server.con_cursore(leggi):
        per_prod.setdefault((r[1], r[2].lower()), r)
    prodotti = sorted(per_prod.values(), key=lambda r: hashlib.md5(r[0].encode()).hexdigest())[:n]
    frasi = sorted({testa(r[2]) for r in prodotti} - {""})
    risposte = dict(zip(frasi, schede(famiglie, [{"q": q} for q in frasi])))
    ix = motore.INDICE

    def famiglie_codici(cur, codici):
        cur.execute("SELECT codice, famiglia_id FROM materiale WHERE codice = ANY(%s)", (codici,))
        return dict(cur.fetchall())
    nome_primi = {}
    tutti = set()
    for q in frasi:
        r = motore.cerca(q)
        nome_primi[q] = [ix.docs[d][0] for d, _ in r["docs"][:30]]
        tutti |= set(nome_primi[q])
    fam_di = server.con_cursore(lambda cur: famiglie_codici(cur, list(tutti)))
    tot = collections.Counter()
    per_cat = collections.defaultdict(collections.Counter)
    for codice, cat, v2, fid in prodotti:
        q = testa(v2)
        if not q:
            continue
        ids = risposte[q]["ids"]
        pos = ids.index(fid) + 1 if fid in ids else 0
        nome_ok = any(fam_di.get(c) == fid for c in nome_primi[q])
        tot["n"] += 1
        tot["top3"] += 0 < pos <= 3
        tot["top8"] += 0 < pos <= 8
        tot["ovunque"] += pos > 0
        tot["nome"] += nome_ok
        tot["solo_nome"] += (not pos) and nome_ok
        tot["zero_schede"] += not ids
        per_cat[cat]["n"] += 1
        per_cat[cat]["top8"] += 0 < pos <= 8
    return {"prodotti": tot["n"], "frasi": len(frasi), "top3": tot["top3"], "top8": tot["top8"], "ovunque": tot["ovunque"],
            "nome_top30": tot["nome"], "solo_nome": tot["solo_nome"], "zero_schede": tot["zero_schede"],
            "per_catalogo": {c: [v["n"], v["top8"]] for c, v in per_cat.items()}}


# ---- riepilogo e confronto ---------------------------------------------------------------------------------------------
def pct(a, b):
    return "%5.1f%%" % (100 * a / b) if b else "   - "


def riepilogo(frasi):
    out = {}
    for gruppo, sel in (("tutte", lambda r: r["stato"] != "da_confermare"), ("da_confermare", lambda r: r["stato"] == "da_confermare")):
        rr = [r for r in frasi if sel(r)]
        c = collections.Counter()
        for r in rr:
            for k in ("ok_tipo", "ok_visto", "ok_misure", "ok_caselle", "ok_pezzo", "ok_pezzo3", "ok_parole"):
                if r.get(k) is not None:
                    c[k + "_n"] += 1
                    c[k] += bool(r[k])
            c["zero_schede"] += not r["n_schede"]
            c["con_forse"] += bool(r.get("forse"))
        out[gruppo] = dict(c, frasi=len(rr))
    per_fonte = collections.defaultdict(collections.Counter)
    for r in frasi:
        if r["stato"] != "da_confermare" and r.get("ok_tipo") is not None:
            per_fonte[r["fonte"] or "-"]["n"] += 1
            per_fonte[r["fonte"] or "-"]["ok"] += bool(r["ok_tipo"])
    out["per_fonte"] = {k: dict(v) for k, v in per_fonte.items()}
    return out


def stampa_riepilogo(rie, camp):
    for gruppo in ("tutte", "da_confermare"):
        c = rie[gruppo]
        if not c["frasi"]:
            continue

        def x(k):
            return "%d/%d %s" % (c.get(k, 0), c.get(k + "_n", 0), pct(c.get(k, 0), c.get(k + "_n", 0)))
        print("%s: %d frasi\n   tipo giusto nelle prime 3 schede %s\n   misura letta giusta %s\n   pezzo giusto nella prima "
              "schermata %s\n   pezzo giusto nei primi 3 prodotti %s\n   tutte le parole trovate nel tipo giusto %s\n   nessuna scheda %d"
              % ("FRASI" if gruppo == "tutte" else "DA CONFERMARE", c["frasi"], x("ok_tipo"), x("ok_misure"), x("ok_pezzo"), x("ok_pezzo3"),
                 x("ok_parole"), c.get("zero_schede", 0)))
        if "ok_visto_n" in c:
            print("   tipo giusto nelle prime 3 schede o in «Forse cerchi» %s (la riga compare in %d frasi)"
                  % (x("ok_visto"), c.get("con_forse", 0)))
        if "ok_caselle_n" in c:
            print("   caselle giuste (passo 6) %s" % x("ok_caselle"))
    print("   per fonte (tipo nelle prime 3): " + ", ".join("%s %d/%d" % (k, v["ok"], v["n"]) for k, v in sorted(rie["per_fonte"].items())))
    if camp:
        n = camp["prodotti"]
        print("CAMPIONE: %d prodotti (%d frasi) | tipo giusto nelle prime 3 schede %s, prime 8 %s, tra le schede %s | ricerca per "
              "nome nei primi 30 articoli %s | trovati solo per nome %s | nessuna scheda %s"
              % (n, camp["frasi"], pct(camp["top3"], n), pct(camp["top8"], n), pct(camp["ovunque"], n),
                 pct(camp["nome_top30"], n), pct(camp["solo_nome"], n), pct(camp["zero_schede"], n)))


def segno(x):
    return "-" if x is None else ("si" if x else "NO")


def stampa_frase(r):
    print("\n«%s»%s  [%s]" % (r["q"], " -> «%s»" % r["frase"] if r["frase"] != r["q"] else "", r["fonte"] or "-"))
    print("   tipo letto «%s», resto «%s»%s, %d schede: %s" % (r["tipo_letto"], r["resto"], " (fuori macro)" if r["fuori"] else "",
                                                             r["n_schede"], " | ".join(r["primi"][:4])))
    print("   tipo giusto: %s (posto %s)   misura: %s %s   pezzo: %s (posto %s)   parole trovate: %s"
          % (segno(r.get("ok_tipo")), r["posto_tipo"] or "-", segno(r.get("ok_misure")), r.get("perche_misure", ""),
             segno(r.get("ok_pezzo")), r.get("posto_pezzo", "-") or "-", segno(r.get("ok_parole"))))
    if r.get("forse"):
        print("   forse cerchi: %s" % " | ".join(r["forse"]))
    if "caselle" in r:
        print("   caselle (%s): %s   giuste: %s %s" % (r.get("guida", ""), " | ".join(r["caselle"]) or "-",
                                                    segno(r.get("ok_caselle")), r.get("perche_caselle", "")))
    if r["tipo_aperto"]:
        print("   aperto «%s»: filtri %s%s%s%s, %s prodotti" % (
            r["tipo_aperto"], "; ".join("%s=%s" % (k, ",".join(v)) for k, v, _ in r["filtri"]) or "-",
            " · nel nome «%s»" % r["nel_nome"] if r["nel_nome"] else "", " · marca %s" % r["marca"] if r["marca"] else "",
            " · nessuno con %s" % r["mancano"] if r["mancano"] else "", r.get("totale_prodotti", 0)))
        for cat, nome, n in r.get("prodotti", [])[:6]:
            print("      - [%s] %s (%d)" % (cat, nome, n))


def confronta(a, b):
    A, B = json.load(open(a, encoding="utf-8")), json.load(open(b, encoding="utf-8"))
    for X in (A, B):                                     # per le prove salvate prima di ok_pezzo3
        for r in X["frasi"]:
            if "posto_pezzo" in r:
                r["ok_pezzo3"] = 0 < r["posto_pezzo"] <= 3
    print("PRIMA (%s):" % A["quando"])
    stampa_riepilogo(riepilogo(A["frasi"]), A.get("campione"))
    print("DOPO (%s):" % B["quando"])
    stampa_riepilogo(riepilogo(B["frasi"]), B.get("campione"))
    pa = {r["q"]: r for r in A["frasi"]}
    meglio, peggio = [], []
    for r in B["frasi"]:
        p = pa.get(r["q"])
        if not p:
            continue
        for k, nome in (("ok_tipo", "tipo"), ("ok_misure", "misura"), ("ok_caselle", "caselle"), ("ok_pezzo", "pezzo"),
                        ("ok_pezzo3", "pezzo nei primi 3"), ("ok_parole", "parole")):
            if p.get(k) is None or r.get(k) is None or bool(p[k]) == bool(r[k]):
                continue
            posto = {"ok_tipo": "posto_tipo", "ok_pezzo": "posto_pezzo", "ok_pezzo3": "posto_pezzo"}.get(k)
            dove = " (posto %s -> %s)" % (p.get(posto) or "-", r.get(posto) or "-") if posto else ""
            (meglio if r[k] else peggio).append("%-42s %s%s" % ("«%s»" % r["q"], nome, dove))
    print("\nPOSTO DEL PEZZO GIUSTO cambiato:")
    for r in B["frasi"]:
        p = pa.get(r["q"])
        if p and "posto_pezzo" in r and p.get("posto_pezzo") != r["posto_pezzo"]:
            print("   %-42s %s -> %s" % ("«%s»" % r["q"], p.get("posto_pezzo") or "-", r["posto_pezzo"] or "-"))
    print("\nMIGLIORATE (%d):" % len(meglio))
    for x in meglio:
        print("  ", x)
    print("PEGGIORATE (%d):" % len(peggio))
    for x in peggio:
        print("  ", x)
    nuove = [r["q"] for r in B["frasi"] if r["q"] not in pa]
    if nuove:
        print("Frasi nuove (non nella prima prova): %d" % len(nuove))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--frasi", default=FRASI)
    ap.add_argument("--solo", action="append", default=[], help="prova solo questa frase (ripetibile; anche non nel file)")
    ap.add_argument("--campione", type=int, default=2000, help="prodotti del campione (0 = niente campione)")
    ap.add_argument("--schermata", type=int, default=10, help="prodotti nella prima schermata del tipo")
    ap.add_argument("--mostra", action="store_true", help="stampa ogni frase")
    ap.add_argument("--errori", action="store_true", help="stampa solo le frasi con un controllo sbagliato")
    ap.add_argument("--salva", default="", help="file dei risultati (default proposte_ricerca/prove/categorie_<data>.json)")
    ap.add_argument("--confronta", nargs=2, metavar=("PRIMA", "DOPO"))
    a = ap.parse_args()
    if a.confronta:
        return confronta(*a.confronta)

    t0 = time.time()
    server.POOL = ThreadedConnectionPool(1, server.POOL_MAX, dbname=os.environ.get("PGDATABASE", "db_serio_finale"),
                                         host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                                         user=os.environ.get("PGUSER", "postgres"), password=os.environ.get("PGPASSWORD") or None)
    motore.aggiorna(server.con_cursore, subito=True)
    server.insiemi_foto("")
    d = server.elenco_famiglie("")
    famiglie = json.loads(json.dumps(d["famiglie"], default=str))
    fam_per_id = {f["id"]: f for f in famiglie}
    print("indice e famiglie pronti in %.0f s (%d tipi)" % (time.time() - t0, len(famiglie)), flush=True)

    dati = json.load(open(a.frasi, encoding="utf-8"))
    voci = dati["prove"]
    if a.solo:
        per_q = {v["q"]: v for v in voci}
        voci = [per_q.get(q, {"q": q}) for q in a.solo]
    t1 = time.time()
    domande = [{"q": v["q"], "macro": v.get("macro", "")} for v in voci]
    risposte = forse(famiglie, domande, schede(famiglie, domande))
    with ThreadPoolExecutor(6) as ex:
        frasi = list(ex.map(lambda x: prova_frase(x[0], x[1], fam_per_id, a.schermata), zip(voci, risposte)))
    print("%d frasi provate in %.0f s" % (len(frasi), time.time() - t1), flush=True)
    if a.mostra or a.errori or a.solo:
        for r in frasi:
            if a.mostra or a.solo or any(r.get(k) is False for k in ("ok_tipo", "ok_misure", "ok_caselle", "ok_pezzo", "ok_parole")):
                stampa_frase(r)
        print()
    camp = None
    if a.campione and not a.solo:
        t2 = time.time()
        camp = campione(a.campione, famiglie, fam_per_id)
        print("campione in %.0f s" % (time.time() - t2), flush=True)
    rie = riepilogo(frasi)
    stampa_riepilogo(rie, camp)
    print("tempo totale %.0f s" % (time.time() - t0))
    if not a.solo:
        os.makedirs(CARTELLA, exist_ok=True)
        quando = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
        dove = a.salva or os.path.join(CARTELLA, "categorie_%s.json" % quando)
        json.dump({"quando": quando, "schermata": a.schermata, "riepilogo": rie, "campione": camp, "frasi": frasi},
                  open(dove, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("salvato in %s" % os.path.relpath(dove, BASE))


if __name__ == "__main__":
    main()
