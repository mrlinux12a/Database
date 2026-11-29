# Prompt da incollare in Claude (Claude Code, nella cartella dove c'è il CSV del catalogo)

---

Ti passo il catalogo di un fornitore (un file CSV, es. `Lira SPA.csv`). Il tuo compito è trovare online **le foto dei prodotti**,
scaricarle e preparare una cartella che si possa copiare così com'è nel nostro progetto. Lavora come descritto qui sotto, senza
cambiare formati o nomi: la nostra pagina web legge i file in questo modo preciso.

## 1. Il CSV in ingresso

- Separatore `;`, codifica UTF-8 (a volte con BOM). Colonne: `Codice;Descrizione;Sigla;Marca;Cod. Fornitore;Linea;Serie;U.M.;Listino;Sc1;Sc2;Sc3;Sc4;Netto;Vecchio Codice`.
- Il **nome del catalogo** = nome del file senza `.csv` (es. `Lira SPA`), maiuscole e spazi compresi.
- La chiave di tutto è la colonna **`Cod. Fornitore`** (il codice del produttore, es. `9.1275.02`, `1945.040`, `A.8274.01`), scritta esattamente com'è nel CSV.
- **Prezzi e sconti** (Listino, Sc1–Sc4, Netto) non li usi, non li scrivi da nessuna parte e non li mandi in nessuna richiesta.

## 2. Come trovare le foto (una pagina = una foto = solo i codici di quella pagina)

1. **Trova il sito ufficiale del produttore** (quello della colonna Marca). Controlla che sia davvero il suo: certificato valido, non un sito che reindirizza
   o una pagina predefinita del server. I negozi online (Amazon, eBay, rivenditori) **non** sono fonti per le foto.
2. **Guarda se `Cod. Fornitore` è il numero d'articolo del produttore**: quasi sempre le pagine prodotto hanno una tabella
   con i codici («Art.», «Codice», «Cod.»). Se sì, il collegamento si fa **codice per codice**.
3. **Ricerca per famiglia, non a tappeto**: apri le pagine prodotto/famiglia del sito (le liste dei prodotti, le serie), leggi la tabella dei codici di ogni pagina
   e collega **la foto principale di quella pagina ai soli codici elencati in quella tabella**. Cerca il singolo codice (con la ricerca del sito
   o con una ricerca web) solo per i codici rimasti senza pagina dopo questo giro.
4. **Regole di abbinamento** (sono le nostre, non allargarle):
   - stesse prime 3–4 cifre **non** vuol dire stessa foto. Una serie può avere due pagine e due foto diverse (es. maschio/femmina,
     versioni «AUS» o «PN40»): conta **la pagina in cui il codice è elencato**;
   - un codice che non è in nessuna pagina **non prende foto** (finisce nell'elenco dei senza foto);
   - non inventare: niente foto «simili» prese da un altro prodotto o da un altro produttore.
5. **Affidabilità** di ogni abbinamento (campo `affidabilita`):
   - `alta` = il codice è scritto nella tabella (o nel testo) della pagina da cui viene la foto;
   - `media` = la pagina è chiaramente il prodotto giusto (stesso nome e stessa misura nella descrizione), ma il codice non vi è scritto;
   - `solo serie` = la foto è della serie/gamma, non della variante precisa (altra misura, altro colore).
   Nel dubbio scegli il livello più basso. `media` e `solo serie` la nostra pagina li mostra come «Da verificare».
6. **Foto da preferire**: l'immagine principale del prodotto nella risoluzione più grande che la pagina offre (non la miniatura,
   non il logo, non l'icona di colore o della norma). Formati accettati: jpg, jpeg, png, webp, gif, avif.

## 3. Regole di comportamento (obbligatorie)

- **Scraping educato**: una richiesta alla volta, **pausa di almeno 0,5 s** tra le richieste, User-Agent generico
  (`Mozilla/5.0 (compatible; db-serio-foto)`), rispetta `robots.txt`.
- **Niente trucchi contro i blocchi**: se il sito risponde **403** (o chiede login o captcha), non cambiare user-agent, non usare proxy
  e non riprovare a ripetizione. L'URL va in `da_scaricare.txt` e la foto la scarica una persona a mano.
- **Hai il permesso di scaricare le immagini delle foto prodotto.** **PDF, cataloghi e listini invece no**: se le foto si trovano solo dentro un PDF,
  fermati e chiedimelo, dicendo nome del file, sito e dimensione.
- Nessun dato personale o commerciale nelle richieste (niente prezzi, niente nomi di clienti).
- Un file scaricato si controlla: dev'essere un'immagine vera (inizia con `FF D8 FF` = jpg, `89 50 4E 47` = png, `RIFF` = webp).
  Un file HTML salvato come .jpg è un errore e non va nella mappa.

## 4. Che cosa consegni (formato esatto)

Una cartella con **il nome esatto del catalogo**:

```
<Nome catalogo>/
    _file/                       le foto, UNA copia per immagine (anche se vale per 50 codici)
        <nome>.jpg
    mappa.json                   {codice fornitore: {...}}  (vedi sotto)
    da_scaricare.txt             un URL per riga: foto trovate ma non scaricabili (403, errore)
    senza_foto.txt               un codice fornitore per riga: codici senza nessuna pagina/foto
    foto_articoli_<nome>.csv     l'elenco usato per scaricare (vedi passo 5)
    RESOCONTO.md                 vedi passo 6
```

**Nome dei file in `_file/`**: il nome del file nell'URL (`os.path.basename` del percorso, senza `?…`). Se due URL diversi hanno lo stesso
nome, aggiungi davanti un prefisso corto e stabile (es. il nome della cartella della pagina): i nomi in `_file/` devono essere unici.

**`mappa.json`**: UTF-8, `ensure_ascii=False`, un oggetto con chiave = `Cod. Fornitore` esattamente come nel CSV (spazi interni compresi,
es. `"536043 AUS"`) e valore:

```json
{
  "9.1275.02": {
    "file": "_file/spazio2_bianco.jpg",
    "url": "https://www.produttore.it/images/prodotti/spazio2_bianco.jpg",
    "pagina": "https://www.produttore.it/it/prodotti/spazio-2",
    "affidabilita": "alta"
  }
}
```

- `file` comincia **sempre** con `_file/` ed è il percorso relativo alla cartella del catalogo;
- `url` = indirizzo da cui hai scaricato l'immagine; `pagina` = pagina prodotto in cui il codice (o la serie) è elencato;
- `affidabilita` = `alta` | `media` | `solo serie` (scritto così, minuscolo, con lo spazio);
- nella mappa vanno **solo** i codici la cui immagine è davvero in `_file/`. Più codici possono puntare allo stesso file.

## 5. Come scaricare (stesso procedimento del nostro `scarica_foto.py`)

Prima scrivi `foto_articoli_<nome>.csv` (separatore `;`, UTF-8 con BOM) con le colonne
`codice_produttore;url_foto;pagina_prodotto;affidabilita_abbinamento`, una riga per codice. Poi scarica con questo script
(salvalo come `scarica_foto.py` accanto alla cartella e lancialo con `python scarica_foto.py "foto_articoli_<nome>.csv" "<Nome catalogo>"`):

```python
"""Scarica le foto elencate in un CSV (codice_produttore;url_foto;pagina_prodotto;affidabilita_abbinamento) in
<Catalogo>/_file/ e scrive <Catalogo>/mappa.json. Una richiesta alla volta, pausa 0,5 s, UA generico, niente tentativi
contro i 403 (finiscono in da_scaricare.txt). Una foto gia' scaricata non viene riscaricata."""
import csv, json, os, sys, time, urllib.request, urllib.parse

csv_path, catalogo = sys.argv[1], sys.argv[2]
RADICE = os.path.join(os.getcwd(), catalogo)
FILES = os.path.join(RADICE, "_file")
os.makedirs(FILES, exist_ok=True)

righe = list(csv.DictReader(open(csv_path, encoding="utf-8-sig"), delimiter=";"))
urls = sorted({r["url_foto"] for r in righe if r["url_foto"]})
nome_file = {u: os.path.basename(urllib.parse.urlparse(u).path) for u in urls}
assert len(set(nome_file.values())) == len(nome_file), "nomi file duplicati: aggiungi un prefisso"

ko = []
for i, u in enumerate(urls, 1):
    dest = os.path.join(FILES, nome_file[u])
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        continue
    rich = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; db-serio-foto)"})
    try:
        dati = urllib.request.urlopen(rich, timeout=30).read()
        if dati[:3] != b"\xff\xd8\xff" and dati[:4] != b"\x89PNG" and dati[:4] != b"RIFF":
            raise ValueError("non e' un'immagine")
        open(dest, "wb").write(dati)
    except Exception as e:
        ko.append((u, str(e)))
    if i % 25 == 0:
        print(i, "/", len(urls), "errori", len(ko), flush=True)
    time.sleep(0.5)

mappa = {}
for r in righe:
    f = nome_file.get(r["url_foto"])
    if f and os.path.exists(os.path.join(FILES, f)):
        mappa[r["codice_produttore"].strip()] = {"file": "_file/" + f, "url": r["url_foto"], "pagina": r["pagina_prodotto"],
                                                 "affidabilita": r.get("affidabilita_abbinamento") or "alta"}
json.dump(mappa, open(os.path.join(RADICE, "mappa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
with open(os.path.join(RADICE, "da_scaricare.txt"), "w", encoding="utf-8") as f:
    for u, e in ko:
        f.write(u + "\n")
print("scaricate", len(urls) - len(ko), "su", len(urls), "- codici collegati", len(mappa), "- errori", len(ko))
```

Attenzione: in `.strip()` lo script toglie solo gli spazi all'inizio e alla fine del codice; il codice deve restare identico a `Cod. Fornitore`.

## 6. Controlli finali e resoconto

Prima di consegnare controlla:
- ogni chiave di `mappa.json` esiste nella colonna `Cod. Fornitore` del CSV;
- ogni `file` della mappa esiste in `_file/` ed è un'immagine vera;
- nessuna foto in `_file/` che nessun codice usa;
- conta le foto di **qualità bassa** (lato corto sotto 600 px o file sotto 25 KB): non vanno tolte, ma segnalate.

In `RESOCONTO.md` scrivi:
- sito usato (e i siti scartati, con il motivo);
- totali: codici del CSV, codici con foto (alta / media / solo serie), codici senza foto, foto in `_file/`, foto di qualità bassa, URL in `da_scaricare.txt`;
- come hai collegato i codici: tabella della pagina, ricerca del sito, altro;
- i casi dubbi (pagine con più varianti, codici simili con foto diverse, contraddizioni tra catalogo e sito).

Alla fine comprimi la cartella `<Nome catalogo>/` in uno zip e dimmi dove si trova.
Chi la riceve la copia in `foto/<Nome catalogo>/` del progetto: la pagina web la legge da sola. Le foto messe a mano come `foto/<Nome catalogo>/<codice>.jpg` hanno la precedenza sulla mappa.
