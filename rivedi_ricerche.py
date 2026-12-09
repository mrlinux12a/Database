# -*- coding: utf-8 -*-
"""Che cosa cercano davvero gli idraulici sulla pagina, che cosa NON trovano e che cosa scelgono dopo. Legge
log/ricerche.jsonl (lo scrive web/server.py con gli eventi della pagina, vedi «registro» in web/index.html; niente dati di
chi cerca). Non scrive nulla.

  py -3.15 rivedi_ricerche.py                   tutto il registro
  py -3.15 rivedi_ricerche.py --da 2026-12-01   solo da quel giorno
  py -3.15 rivedi_ricerche.py --file percorso   un altro registro (per esempio copiato dalla VPS)

Il registro (dal 2026-12-07) ha una riga per evento: «cerca» = una ricerca FINITA (il risultato o il menu e' rimasto sullo
schermo 2 secondi, o si e' scelto qualcosa; «dove»: menu = il menu che si apre mentre si scrive, cerca = pagina dei
risultati, categorie, famiglia = ricerca dentro un tipo), poi le scelte: «tipo» (un tipo di prodotto tra quelli trovati),
«filtro», «apre» (un articolo), «tendina», «sugg» (una voce del menu), «forse» («Forse cercavi»), «casella» (dal 2026-12-09:
un clic sulle caselle della pagina Categorie, con «azione» = valore, proposta, togli, salta, altra). «s» lega le righe di una
stessa visita (un numero a caso della scheda del browser). Le righe di prima (fino al 2026-12-07, senza «ev») erano una per
richiesta: valgono come ricerche, senza scelte. Una ricerca senza scelte seguita subito da una frase che comincia con lei
(«valvola a» e poi «valvola a sfera») era solo una pausa mentre si scriveva e non si conta.

Che cosa stampa e che cosa farne:
  * frasi che non trovano NIENTE          -> una parola nuova (sinonimo) o un nome alternativo di famiglia da aggiungere,
                                             oppure un prodotto che nei cataloghi non c'e' (va bene cosi')
  * parole TOLTE (la frase intera non trovava niente e la pagina ha tolto una parola)
                                          -> parole che chi cerca usa e i cataloghi no: sinonimi_ricerca.json («verso» o
                                             «gruppi»), alias_famiglie.json (frasi -> famiglia), o «conosciute» se e' una
                                             parola giusta da non correggere (marca che non vendiamo, prodotto che non c'e')
  * parole CORRETTE                       -> controllare che la correzione sia giusta («canapa -> canna» non lo era)
  * «forse cercavi»                       -> se la proposta e' sempre giusta, la parola e' un errore comune
  * ricerche SENZA SCELTA (trovano qualcosa, ma poi nessun clic) e frasi RISCRITTE subito dopo (frase -> frase nuova)
                                          -> la prima frase non dava quello che serviva: sinonimo, nome alternativo,
                                             ordine dei tipi o dei risultati da guardare
  * TIPI scelti e in che posto erano      -> se il tipo scelto non e' tra i primi, l'ordine dei tipi
                                             (motore.ordina_tipi) va guardato per quella frase
  * FILTRI usati per tipo                 -> gli attributi che servono davvero per scegliere in quel tipo (ordine dei filtri)
  * ARTICOLI aperti e in che posto        -> quanto in basso si deve andare per trovare l'articolo
Le frasi vere che vanno bene si possono aggiungere a prove_ricerca.json (con la famiglia attesa).
"""
import argparse
import collections
import json
import os
import re
import time

QUI = os.path.dirname(os.path.abspath(__file__))
SCELTE = {"tipo", "filtro", "apre", "tendina", "sugg", "forse", "casella"}


def leggi(percorsi, da):
    righe = []
    for p in percorsi:
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            for riga in f:
                try:
                    r = json.loads(riga)
                except ValueError:
                    continue
                if not isinstance(r, dict) or (da and r.get("t", "") < da):
                    continue
                if "ev" not in r:                        # righe di prima: una ricerca per richiesta, senza scelte
                    r = dict(r, ev="cerca", dove="famiglia" if r.get("in_famiglia") else "cerca", vecchia=True)
                righe.append(r)
    return righe


def norm(q):
    return re.sub(r"\s+", " ", (q or "").strip().lower())


def secondi(t):
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return time.mktime(time.strptime(t, f))
        except (ValueError, TypeError):
            pass
    return None


def ricerche_con_scelte(righe):
    """Per ogni visita («s»), ogni ricerca con le scelte fatte dopo, fino alla ricerca seguente: [[cerca, [scelte]]].
    Una scelta dal menu (o un tipo) con una frase diversa da quella della ricerca in corso e' una ricerca a se' (fatta dal
    menu mentre si scriveva, senza aprire i risultati)."""
    per = collections.defaultdict(list)
    for r in righe:
        if r.get("s") and not r.get("vecchia"):
            per[r["s"]].append(r)
    out = []
    for s, eventi in per.items():
        corrente = None
        for r in eventi:
            if r["ev"] == "cerca":
                corrente = [r, []]
                out.append(corrente)
            elif r["ev"] in SCELTE:
                q = norm(r.get("q"))
                if corrente is None or (q and q != norm(corrente[0].get("q")) and r["ev"] in ("sugg", "tipo", "forse")):
                    corrente = [{"ev": "cerca", "q": r.get("q", ""), "t": r.get("t", ""), "s": s, "dove": "menu"}, []]
                    out.append(corrente)
                corrente[1].append(r)
    return out


def interrotte(sequenze, finestra):
    """Le ricerche che erano solo una pausa mentre si scriveva: senza scelte e seguite entro `finestra` secondi da una frase
    che comincia con questa («valvola a» -> «valvola a sfera»). -> insieme di id() delle righe."""
    out = set()
    for lista in sequenze:
        for (c1, sc1), (c2, _) in zip(lista, lista[1:]):
            q1, q2 = norm(c1.get("q")), norm(c2.get("q"))
            t1, t2 = secondi(c1.get("t")), secondi(c2.get("t"))
            if not sc1 and q1 and q2 != q1 and q2.startswith(q1) and None not in (t1, t2) and 0 <= t2 - t1 <= finestra:
                out.add(id(c1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--da", default="", help="AAAA-MM-GG: solo le ricerche da quel giorno")
    ap.add_argument("--file", default="", help="registro da leggere (di solito log/ricerche.jsonl)")
    ap.add_argument("--quante", type=int, default=30)
    a = ap.parse_args()
    base = a.file or os.path.join(QUI, "log", "ricerche.jsonl")
    righe = leggi([base + ".1", base], a.da)
    if not righe:
        print("Nessuna ricerca registrata in", base, "(il registro si riempie usando la pagina web)")
        return
    rs = ricerche_con_scelte(righe)
    per_visita = collections.defaultdict(list)
    for c, sc in rs:
        per_visita[c.get("s")].append((c, sc))
    # le righe di prima (senza visita, l'ora al minuto) in fila come nel file; le nuove per visita
    via = interrotte([[(r, []) for r in righe if r.get("vecchia")]], 60) | interrotte(per_visita.values(), 30)
    cerche = [r for r in righe if r["ev"] == "cerca" and norm(r.get("q")) and id(r) not in via]
    if not cerche:
        print("Nessuna ricerca nel registro", base)
        return
    tutte = collections.Counter(norm(r["q"]) for r in cerche)
    vuote = collections.Counter(norm(r["q"]) for r in cerche if not r.get("n"))
    tolte = collections.Counter(w.lower() for r in cerche for w in r.get("tolte", []))
    corrette = collections.Counter(c for r in cerche for c in r.get("corrette", []))
    forse = collections.Counter((norm(r["q"]), r["forse"]) for r in cerche if r.get("forse"))
    n = len(cerche)
    vecchie = sum(1 for r in cerche if r.get("vecchia"))
    print("Ricerche: %d (%d frasi diverse), dal %s al %s" % (n, len(tutte), min(r.get("t", "") for r in righe),
                                                             max(r.get("t", "") for r in righe)))
    if vecchie:
        print("  di cui %d del registro di prima (una riga per richiesta; senza scelte)" % vecchie)
    if via:
        print("  non contate %d pause mentre si scriveva («valvola a» e poi «valvola a sfera»)" % len(via))
    dove = collections.Counter(r.get("dove", "cerca") for r in cerche)
    print("  dove: " + ", ".join("%s %d" % (k, c) for k, c in dove.most_common()))
    print("  senza risultati: %d (%.1f%%)   con parole tolte: %d (%.1f%%)   con correzioni: %d" % (
        sum(vuote.values()), 100.0 * sum(vuote.values()) / n, sum(1 for r in cerche if r.get("tolte")),
        100.0 * sum(1 for r in cerche if r.get("tolte")) / n, sum(1 for r in cerche if r.get("corrette"))))

    def elenco(titolo, contatore):
        print("\n" + titolo)
        if not contatore:
            print("   (nessuna)")
        for k, c in contatore.most_common(a.quante):
            print("  %4d  %s" % (c, k if isinstance(k, str) else "  ->  ".join(str(x) for x in k)))
    elenco("Frasi che NON trovano niente (sinonimo o nome alternativo da aggiungere?):", vuote)
    elenco("Parole TOLTE perche' con le altre non trovavano niente:", tolte)
    elenco("Parole CORRETTE (la correzione e' giusta?):", corrette)
    elenco("«Forse cercavi» proposto:", forse)

    # ---- le scelte (registro dal 2026-12-07) ----
    rs = [(c, sc) for c, sc in rs if id(c) not in via]
    if rs:
        con = sum(1 for _, sc in rs if sc)
        print("\nRicerche con le scelte (registro nuovo): %d, con almeno una scelta %d (%.1f%%)" % (
            len(rs), con, 100.0 * con / len(rs)))
        senza = collections.Counter(norm(c.get("q")) for c, sc in rs if not sc and c.get("n"))
        elenco("Frasi che trovano qualcosa ma dopo NESSUNA scelta (non era quello che serviva?):", senza)
        riscritte = collections.Counter()
        per_visita = collections.defaultdict(list)
        for c, sc in rs:
            per_visita[c.get("s")].append((c, sc))
        for lista in per_visita.values():
            for (c1, sc1), (c2, _) in zip(lista, lista[1:]):
                q1, q2 = norm(c1.get("q")), norm(c2.get("q"))
                t1, t2 = secondi(c1.get("t")), secondi(c2.get("t"))
                if sc1 or not q1 or not q2 or q1 == q2 or t1 is None or t2 is None or t2 - t1 > 180:
                    continue
                riscritte[(q1, q2)] += 1
        elenco("Frasi RISCRITTE subito dopo, senza scelte (frase -> frase nuova: che parola mancava?):", riscritte)

    tipi = [r for r in righe if r["ev"] in ("tipo", "sugg") and r.get("tipo")]
    if tipi:
        posti = collections.Counter(min(r.get("posto") or 99, 9) for r in tipi)
        print("\nTipi scelti: %d; posto del tipo scelto: %s" % (len(tipi), ", ".join(
            "%s %d" % ("9+" if p == 9 else str(p), c) for p, c in sorted(posti.items()))))
        elenco("Frase -> tipo scelto:", collections.Counter((norm(r.get("q")), r["tipo"]) for r in tipi))
        elenco("Tipo scelto NON tra i primi 3 (ordine dei tipi da guardare):",
               collections.Counter((norm(r.get("q")), r["tipo"], "posto %d" % r.get("posto", 0)) for r in tipi
                                   if (r.get("posto") or 0) > 3))
    filtri = [r for r in righe if r["ev"] in ("filtro", "tendina") and r.get("chiave")]
    if filtri:
        per_tipo = collections.defaultdict(collections.Counter)
        for r in filtri:
            per_tipo[r.get("tipo") or "(ricerca per nome, senza tipo)"][r["chiave"]] += 1
        print("\nFiltri e tendine usati, per tipo (gli attributi che servono per scegliere):")
        for tipo, c in sorted(per_tipo.items(), key=lambda x: -sum(x[1].values()))[:a.quante]:
            print("  %4d  %s: %s" % (sum(c.values()), tipo, ", ".join("%s %d" % (k, v) for k, v in c.most_common(8))))
    caselle = [r for r in righe if r["ev"] == "casella"]
    if caselle:                                 # passo 6: le caselle della pagina Categorie (tee = Ø · Ø · Ø, angolo, tubo…)
        print("\nCaselle usate (pagina Categorie): %d; per casella e azione: %s" % (len(caselle), ", ".join(
            "%s %s %d" % (k, az, n) for (k, az), n in collections.Counter(
                (r.get("chiave") or "-", r.get("azione") or "-") for r in caselle).most_common(12))))
        elenco("Domande SALTATE (la casella non serve per quella frase?):",
               collections.Counter((norm(r.get("q")), r.get("chiave") or "-") for r in caselle if r.get("azione") == "salta"))
        elenco("Altre letture scelte (un numero letto male: «o 16 bar»):",
               collections.Counter((norm(r.get("q")), r.get("valore") or "-") for r in caselle if r.get("azione") == "altra"))
    aperti = [r for r in righe if r["ev"] == "apre"]
    if aperti:
        posti = sorted(r.get("posto") or 0 for r in aperti if r.get("posto"))
        if posti:
            print("\nArticoli aperti: %d; posto del prodotto: mediana %d, nei primi 10 %.1f%%, oltre il 50° %d" % (
                len(aperti), posti[len(posti) // 2], 100.0 * sum(1 for p in posti if p <= 10) / len(posti),
                sum(1 for p in posti if p > 50)))
    elenco("Frasi piu' cercate:", tutte)


if __name__ == "__main__":
    main()
