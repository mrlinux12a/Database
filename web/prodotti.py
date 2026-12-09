"""Prodotti = articoli con lo STESSO NOME che si distinguono solo per gli attributi (richiesta dell'utente, 2026-12-07).

Un prodotto e' l'insieme degli articoli dello stesso catalogo con lo stesso nomeV2 (il nome senza le informazioni che sono
attributi: «Tee» Ø20, Ø25, Ø32… sono un prodotto solo, con le misure nel menu). La pagina mostra un prodotto per riga con
una tendina per ogni attributo che cambia tra le sue varianti; scegliendo un valore si passa all'articolo (codice) giusto.

Perche' catalogo + nomeV2 e non anche la famiglia: dentro una famiglia o una ricerca i prodotti si formano solo con gli
articoli che passano i filtri, quindi la famiglia e' gia' uguale; tra famiglie diverse (i tipi di una madre divisa: «Tee» in
«Tee a pressare» e in «Tee filettato») lo stesso nome dello stesso catalogo e' lo stesso prodotto, con il tipo di raccordo
nel menu. Marche diverse restano prodotti diversi (il catalogo non e' un attributo). nomeV2 vuoto = un prodotto per articolo.

Le tendine (assi) si scelgono con `assi()`: si prendono gli attributi che cambiano, in un ordine fisso (prima gamma/modello,
poi le misure, poi finitura, colore, materiale…), e un attributo entra solo se separa ancora varianti che le tendine di prima
non separano. Cosi' un dato che dipende da un altro (il peso dalla misura, la temperatura dal modello) non diventa una tendina
ma resta un valore della variante scelta. EAN e peso non sono mai tendine. Se dopo tutte le tendine restano articoli con gli
stessi valori (lo stesso nome e gli stessi attributi, 769 articoli al 2026-12-07) si aggiunge la tendina «Codice».
"""

# chiave del prodotto in SQL (su `materiale m`): la stessa regola di chiave() qui sotto
CHIAVE_SQL = "(m.catalogo || '|' || coalesce(nullif(lower(m.nomev2), ''), '#' || m.codice))"


def chiave(catalogo, nomev2, codice):
    n = (nomev2 or "").lower()
    return catalogo + "|" + (n if n else "#" + codice)


# ordine in cui si provano gli attributi come tendine; gli altri dopo, nell'ordine della tabella attributo. I dati ricavati
# dai nomi (deriva.py, passo 5 del piano della ricerca, 2026-12-09) vengono dopo quelli del catalogo: le misure di ogni
# uscita («Ø20 · Ø16 · Ø20») separano i tee che il catalogo distingue solo col codice (Giacomini Ø20/2x20/2x16/2 ha Ø 20 come
# il Ø20/2x20/2x20/2), il tubo Ø x spessore i tee Effebi 16x2 e 16x2,25. Il gruppo del materiale non e' mai una tendina (c'e'
# gia' il materiale).
PRIMA = ["tipo_base", "diametro", "dn", "attacco", "dimensioni", "lunghezza", "altezza", "spessore", "interasse",
         "n_derivazioni", "vie", "maschio_femmina", "misure", "tubo_misura", "angolo", "forma", "tubo", "filettatura",
         "tipo_raccordo", "pn", "sdr", "finitura", "colore",
         "materiale", "confezione", "volume_acqua", "compatibilita", "validita_ricambio", "potenza", "tensione", "portata",
         "pressione", "prevalenza", "taratura", "campo_regolazione", "temperatura", "comando", "installazione", "uso"]
MAI = {"ean", "peso", "materiale_gruppo"}
CODICE = "__codice"                      # tendina finale per gli articoli che nessun attributo separa


def assi(varianti, ordine_attr=None):
    """varianti = [(codice, cod_fornitore, {chiave: valore})]. Restituisce le chiavi delle tendine, in ordine."""
    if len(varianti) < 2:
        return []
    ordine_attr = ordine_attr or {}
    chiavi = set()
    for _, _, at in varianti:
        chiavi.update(at)
    chiavi -= MAI
    pos = {k: i for i, k in enumerate(PRIMA)}
    candidati = sorted(chiavi, key=lambda k: (pos.get(k, len(PRIMA)), ordine_attr.get(k, 999), k))
    blocchi = [list(range(len(varianti)))]
    scelti = []
    for k in candidati:
        if all(len(b) < 2 for b in blocchi):
            break
        nuovi, separa = [], False
        for b in blocchi:
            per = {}
            for i in b:
                per.setdefault(varianti[i][2].get(k), []).append(i)
            if len(per) > 1:
                separa = True
            nuovi += per.values()
        if separa:
            scelti.append(k)
            blocchi = nuovi
    if any(len(b) > 1 for b in blocchi):
        scelti.append(CODICE)
    return scelti
