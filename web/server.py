"""Sito di consultazione di db_serio_finale: per ogni codice fornitore mostra nomeV1 e gli attributi trovati
(solo quelli con un valore: dove non c'e' niente, la riga non esiste).

Uso:  py -3.15 web/server.py [--porta 8001] [--apri] [--host 127.0.0.1]
Di default e' raggiungibile solo da questo PC. Connessione al database: PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE
(default: localhost, 5432, postgres, nessuna password, db_serio_finale).

Su un server (VPS) le impostazioni stanno nel file .env (vedi .env.example e README, "Pagina web su una VPS"):
  WEB_HOST=0.0.0.0     ascolta su tutte le interfacce (default 127.0.0.1 = solo questo computer)
  WEB_PORTA=8001
  WEB_UTENTE / WEB_PASSWORD   accesso con nome e password (autenticazione HTTP Basic). Se il sito ascolta fuori da
                              127.0.0.1 la password e' OBBLIGATORIA: senza, il server non parte.
La pagina e' in sola lettura (GET; l'unico POST e' /api/registra, che scrive solo nel registro delle ricerche) e non mostra
prezzi. /salute risponde "ok" senza password (per i controlli).

Indirizzi
  /                 la pagina
  /api/cataloghi    i cataloghi presenti, ognuno con i suoi numeri (articoli, attributi, famiglie, fonti)
  /api/articoli     ?catalogo=Nome &q=parole &attr=chiave|__nessuno &origine=descrizione|codice|sito|web &famiglia=id
                    &ordine=codice|nome &pagina=N &unisci=1 (un prodotto per riga: articoli con lo stesso nome, web/prodotti.py)
                    &f=chiave::valore   (ripetibile: l'articolo deve avere tutti quei valori di attributo)
  /api/faccette     stessi filtri di /api/articoli + &chiave=attributo: gli attributi che hanno piu' di un valore tra gli articoli
                    filtrati e, per `chiave`, i suoi valori con il numero di articoli
  /api/attributi    ?catalogo=Nome   elenco degli attributi con il numero di articoli che hanno un valore (e da quale origine)
  /api/info         ?catalogo=Nome   informazioni utili: famiglie, attributi candidati, fonti consultate, articoli senza attributi
  /api/famiglie     ?catalogo=Nome   le famiglie (per le schede della pagina): articoli, cataloghi, attributi che servono a filtrare
  /api/candidati    ?catalogo=Nome   tutti gli attributi candidati, con il nome dell'articolo di esempio
  /api/suggerisci   ?q=parole &catalogo=Nome   per il menu che si apre mentre si scrive: famiglie e articoli piu' pertinenti
  /api/filtri_tipo ?famiglie=id,id &testo=parole &catalogo=Nome   le parole dopo il nome del tipo come filtri (filtri_tipo)
                    (l'ultima parola puo' essere a meta'), e come e' stata capita la frase
  /foto/<file>      le foto degli articoli (cartella `foto` del progetto o CARTELLA_FOTO; vedi indice_foto)
  /api/registra     POST, corpo JSON: un evento della pagina per il registro delle ricerche (registra_evento)

Filtri comuni: famiglia=-1 = articoli senza famiglia (con &proposta=Nome: solo quelli della famiglia da approvare «Nome»,
tabella famiglia_proposta; /api/famiglie le elenca in «proposte»); f=chiave::valore ripetuto con la STESSA chiave = uno qualsiasi di quei valori
(con chiavi diverse: tutti). /api/faccette con &tutte=1 restituisce i valori di tutti gli attributi in una volta.
/api/articoli accetta anche ordine=a:<chiave> (&verso=desc) per ordinare secondo un attributo (prima il numero, poi il testo),
e ordine=rilevanza (con q): dal piu' pertinente. Con q la risposta dice anche come e' stata capita la frase (`capito`, `tolte`)
e in quali famiglie sono i risultati (`famiglie_trovate`).

Ricerca per nome (web/motore.py, dal 2026-11-29): all'avvio, prima di rispondere, si costruisce un indice in memoria (~10-20 s);
si ricostruisce in sottofondo quando il database cambia (controllo ogni minuto; intanto vale l'indice di prima). Se l'indice non
si costruisce, e con RICERCA_SEMPLICE=1, vale la ricerca di prima (web/ricerca.py, in SQL, lenta).
"""
import argparse
import base64
import gzip
import hmac
import itertools
import json
import os
import re
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse

import psycopg2
from psycopg2.pool import ThreadedConnectionPool

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE))
sys.path.insert(0, BASE)
import arricchimento  # noqa: E402,F401  (legge il file .env)
import ricerca  # noqa: E402  (come si legge la frase di ricerca: alias delle famiglie, misure, plurali)
import motore  # noqa: E402  (ricerca per nome: indice in memoria, misure in tutte le grafie, ordine per pertinenza)
import categorie  # noqa: E402  (macro-categorie della ricerca per categorie)
import prodotti  # noqa: E402  (articoli con lo stesso nome = un prodotto con le tendine degli attributi)
from arricchimento import ambiguita  # noqa: E402  (ambiguita' tra nome e attributi, famiglia «Ambiguità»)
INDEX = os.path.join(BASE, "index.html")

# ---- foto degli articoli ---------------------------------------------------------------------------------------------
# Cartella delle foto: CARTELLA_FOTO nel .env, altrimenti la cartella `foto` del progetto. Una foto si collega a un
# articolo dal NOME DEL FILE = codice fornitore (o codice interno), con eventuale suffisso dopo "_" per averne piu' di una:
#   foto/652514.jpg   foto/652514_2.jpg   foto/652514_retro.png
# Si puo' usare una sottocartella per catalogo (foto/Aquatechnik/652514.jpg): vale solo per quel catalogo, e vince sulla
# cartella principale se lo stesso codice c'e' in tutte e due. Le foto si vedono da /foto/<percorso>.
CARTELLA_FOTO = os.path.abspath(os.environ.get("CARTELLA_FOTO") or os.path.join(os.path.dirname(BASE), "foto"))
TIPI_FOTO = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif",
             ".avif": "image/avif"}
_FOTO = {"quando": 0.0, "stato": ({}, set(), {}), "qual": {}}
# stato = (indice, dubbie, insiemi): si sostituisce tutto insieme quando la cartella cambia (vedi indice_foto)
_FOTO_LETTURA = threading.Lock()   # una sola lettura della cartella alla volta
FOTO_OGNI = 15                     # secondi tra un controllo della cartella delle foto e il successivo


# Foto scaricate dal sito del produttore (scarica_foto.py): foto/<Catalogo>/_file/<nome>.jpg + foto/<Catalogo>/mappa.json
# {codice fornitore: {"file": "_file/<nome>.jpg", "affidabilita": "alta|media|solo serie", ...}}. La cartella _file non
# si indicizza per nome: le foto si collegano ai codici solo tramite la mappa (una foto per molti codici, senza copie).
SOGLIA_LATO = 600          # foto con il lato corto sotto questi pixel = qualita' bassa
SOGLIA_BYTE = 25_000       # o file piu' piccolo di cosi'
_DIM = {}                  # {percorso: (mtime, larghezza, altezza)}


def dimensioni(percorso):
    """(larghezza, altezza) di un jpg/png/webp/gif leggendo solo l'intestazione; None se non riconosciuta."""
    try:
        mt = os.path.getmtime(percorso)
        if percorso in _DIM and _DIM[percorso][0] == mt:
            return _DIM[percorso][1:]
        with open(percorso, "rb") as f:
            testa = f.read(32)
            dim = None
            if testa[:8] == b"\x89PNG\r\n\x1a\n":
                dim = (int.from_bytes(testa[16:20], "big"), int.from_bytes(testa[20:24], "big"))
            elif testa[:3] == b"GIF":
                dim = (int.from_bytes(testa[6:8], "little"), int.from_bytes(testa[8:10], "little"))
            elif testa[:4] == b"RIFF" and testa[8:12] == b"WEBP":
                if testa[12:16] == b"VP8X":
                    dim = (1 + int.from_bytes(testa[24:27], "little"), 1 + int.from_bytes(testa[27:30], "little"))
                elif testa[12:16] == b"VP8 ":
                    dim = (int.from_bytes(testa[26:28], "little") & 0x3FFF, int.from_bytes(testa[28:30], "little") & 0x3FFF)
            elif testa[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    while b and b != b"\xff":
                        b = f.read(1)
                    while b == b"\xff":
                        b = f.read(1)
                    if not b:
                        break
                    lung = int.from_bytes(f.read(2), "big")
                    if b[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        s = f.read(5)
                        dim = (int.from_bytes(s[3:5], "big"), int.from_bytes(s[1:3], "big"))
                        break
                    f.seek(lung - 2, 1)
        _DIM[percorso] = (mt,) + (dim or (0, 0))
        return dim
    except OSError:
        return None


def qualita_file(rel):
    """'bassa' se la foto e' piccola (lato corto < SOGLIA_LATO px o file < SOGLIA_BYTE), altrimenti 'ok'."""
    q = _FOTO["qual"].get(rel)
    if q is None:                                         # una volta per file e per ogni rilettura dell'indice
        p = os.path.join(CARTELLA_FOTO, rel)
        dim = dimensioni(p)
        try:
            piccolo = os.path.getsize(p) < SOGLIA_BYTE
        except OSError:
            piccolo = False
        q = _FOTO["qual"][rel] = "bassa" if (dim and min(dim) < SOGLIA_LATO) or piccolo else "ok"
    return q


def _leggi_cartella_foto():
    """(indice, dubbie) letti dalla cartella delle foto: vedi indice_foto. I file indicati dalle mappa.json si cercano
    nell'elenco della loro cartella (un os.listdir per cartella) e non uno per uno: 30.000 os.path.exists costavano ~0,6 s,
    gli elenchi ~0,06 s (2026-12-08). normcase: su Windows i nomi non badano alle maiuscole, come os.path.exists."""
    indice, dubbie, elenchi = {}, set(), {}

    def esiste(rel):
        su, nome = os.path.split(rel)
        if su not in elenchi:
            try:
                elenchi[su] = {os.path.normcase(x) for x in os.listdir(os.path.join(CARTELLA_FOTO, su))}
            except OSError:
                elenchi[su] = set()
        return os.path.normcase(nome) in elenchi[su]

    if os.path.isdir(CARTELLA_FOTO):
        for radice, cartelle, file in os.walk(CARTELLA_FOTO):
            cartelle[:] = sorted(c for c in cartelle if not c.startswith((".", "_")))
            rel_dir = os.path.relpath(radice, CARTELLA_FOTO)
            prima = "" if rel_dir == "." else rel_dir.replace("\\", "/").split("/")[0].lower()
            for nome in sorted(file):
                base, est = os.path.splitext(nome)
                if est.lower() not in TIPI_FOTO or nome.startswith("."):
                    continue
                rel = nome if rel_dir == "." else rel_dir.replace("\\", "/") + "/" + nome
                base = base.lower()
                indice.setdefault((prima, base), []).append(rel)
                if "_" in base:                                  # 652514_2 -> anche sotto 652514
                    indice.setdefault((prima, base.split("_", 1)[0]), []).append(rel)
            if "mappa.json" in file and rel_dir != "." and "/" not in rel_dir.replace("\\", "/"):
                try:                                             # foto scaricate dal produttore: dopo quelle messe a mano
                    with open(os.path.join(radice, "mappa.json"), encoding="utf-8") as f:
                        mappa = json.load(f)
                except (OSError, ValueError):
                    mappa = {}
                for cod, v in mappa.items():
                    chiave = (prima, cod.strip().lower())
                    rel = rel_dir.replace("\\", "/") + "/" + v["file"]
                    if chiave in indice or not esiste(rel):
                        continue                                 # c'e' gia' una foto messa a mano per questo codice
                    indice[chiave] = [rel]
                    if v.get("affidabilita", "alta") != "alta":
                        dubbie.add(chiave)
    return indice, dubbie


def _rileggi_foto():
    """Rilegge la cartella delle foto; se e' cambiata, il nuovo indice prende il posto del vecchio (in una volta sola, gli
    insiemi si rifanno quando servono). Di solito gira in sottofondo (indice_foto)."""
    with _FOTO_LETTURA:
        if time.time() - _FOTO["quando"] < FOTO_OGNI:
            return                                       # appena riletta (piu' richieste insieme)
        try:
            indice, dubbie = _leggi_cartella_foto()
            vecchio = _FOTO["stato"]
            if indice != vecchio[0] or dubbie != vecchio[1]:
                _FOTO["stato"] = (indice, dubbie, {})
        except Exception as e:                           # si tiene l'indice di prima
            print("Foto non rilette:", repr(e), file=sys.stderr, flush=True)
        _FOTO["quando"] = time.time()


def indice_foto():
    """{(sottocartella in minuscolo o "", nome base in minuscolo): [percorsi relativi]}. In _FOTO["stato"][1] i (catalogo,
    codice) la cui foto viene da un abbinamento non sicuro (mappa.json: media / solo serie). La cartella si ricontrolla al
    massimo ogni FOTO_OGNI secondi, IN SOTTOFONDO: chi cerca usa intanto l'indice di prima e non aspetta (fino al
    2026-12-08 la rilettura, 0,6-1,4 s, la pagava una ricerca ogni 15 s). Si aspetta solo la prima lettura."""
    if not _FOTO["quando"]:
        _rileggi_foto()
    elif time.time() - _FOTO["quando"] >= FOTO_OGNI and not _FOTO_LETTURA.locked():
        threading.Thread(target=_rileggi_foto, daemon=True).start()
    return _FOTO["stato"][0]


def stato_foto(catalogo, *codici):
    """'senza' | 'bassa' (tutte le foto sono piccole) | 'dubbia' (abbinamento non sicuro) | 'ok' per un articolo."""
    foto = foto_di(catalogo, *codici)
    if not foto:
        return "senza"
    if all(qualita_file(unquote(f[len("/foto/"):])) == "bassa" for f in foto):
        return "bassa"
    cat = (catalogo or "").lower()
    if any((cat, str(c).strip().lower()) in _FOTO["stato"][1] for c in codici if c):
        return "dubbia"
    return "ok"


def insiemi_foto(catalogo):
    """{'con': codici (minuscoli) che hanno foto, 'bassa': ..., 'dubbia': ...} per un catalogo (o tutti se vuoto)."""
    indice_foto()
    indice, dubbie, insiemi = _FOTO["stato"]             # tutti e tre dello stesso indice
    if catalogo in insiemi:
        return insiemi[catalogo]
    cat = (catalogo or "").lower()
    ins = {"con": set(), "bassa": set(), "dubbia": set()}
    for (cartella, cod), rels in indice.items():
        if catalogo and cartella not in (cat, ""):
            continue
        ins["con"].add(cod)
        if all(qualita_file(r) == "bassa" for r in rels):
            ins["bassa"].add(cod)
        elif (cartella, cod) in dubbie:
            ins["dubbia"].add(cod)
    insiemi[catalogo] = ins
    return ins


def miniatura(percorso, rel, larghezza):
    """Percorso della miniatura (JPEG, lato lungo = larghezza) o None se Pillow non c'e' o l'immagine non si legge."""
    try:
        from PIL import Image
    except ImportError:
        return None
    nome = re.sub(r"[^A-Za-z0-9._-]+", "_", rel) + ".jpg"
    dest = os.path.join(CARTELLA_FOTO, "_miniature", str(larghezza), nome)
    try:
        if os.path.exists(dest) and os.path.getmtime(dest) >= os.path.getmtime(percorso):
            return dest
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with Image.open(percorso) as im:
            if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:      # il trasparente diventa bianco, non nero
                im = im.convert("RGBA")
                im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im)
            im = im.convert("RGB")
            im.thumbnail((larghezza, larghezza))
            tmp = dest + ".%d.tmp" % threading.get_ident()
            im.save(tmp, "JPEG", quality=82, optimize=True)
            os.replace(tmp, dest)
        return dest
    except Exception:
        return None


def nome_cartella_foto():
    """Come chiamare la cartella delle foto nella pagina: relativa al progetto se e' dentro, altrimenti il percorso."""
    progetto = os.path.dirname(BASE)
    if os.path.dirname(CARTELLA_FOTO) == progetto:
        return os.path.basename(CARTELLA_FOTO)
    return CARTELLA_FOTO


def foto_di(catalogo, *codici):
    """Indirizzi delle foto di un articolo: prima quelle della sottocartella del catalogo, altrimenti quelle della cartella
    principale. Il file col nome esatto viene prima delle varianti (_2, _retro...)."""
    indice = indice_foto()
    if not indice:
        return []
    for cartella in ((catalogo or "").lower(), ""):
        trovate = []
        for cod in codici:
            if cod:
                for rel in indice.get((cartella, str(cod).strip().lower()), []):
                    if rel not in trovate:
                        trovate.append(rel)
        if trovate:
            esatte = [r for r in trovate if "_" not in os.path.splitext(os.path.basename(r))[0]]
            return ["/foto/" + quote(r) for r in esatte + [r for r in trovate if r not in esatte]][:12]
    return []
PER_PAGINA = 50
ORIGINI = ("descrizione", "codice", "sito", "web")
NESSUNO = "__nessuno"              # filtro speciale: articoli senza nessun attributo
POOL = None
CREDENZIALI = None                 # b"utente:password" se l'accesso e' protetto


POOL_MAX = 8
# piu' richieste insieme delle connessioni (si scrive in fretta, la pagina si ricarica): si aspetta una connessione libera
# invece di fallire con «connection pool exhausted» (2026-12-07: la pagina diceva «Impossibile leggere il database»)
_POSTI = threading.BoundedSemaphore(POOL_MAX)


def con_cursore(funzione):
    _POSTI.acquire()
    try:
        conn = POOL.getconn()
        try:
            conn.autocommit = True
            with conn.cursor() as cur:
                return funzione(cur)
        finally:
            POOL.putconn(conn)
    finally:
        _POSTI.release()


_RICHIESTA = threading.local()     # parametri della richiesta in corso che non passano da tutte le funzioni (filtro foto)
_TIPO_INCERTO = [False]
_PROPOSTE = [False]


def ha_proposte():
    """True se c'e' la tabella famiglia_proposta (famiglie da approvare, la scrive proponi_famiglie.py --prefisso --salva)."""
    if not _PROPOSTE[0]:
        _PROPOSTE[0] = bool(con_cursore(lambda cur: cur.execute("SELECT to_regclass('famiglia_proposta') IS NOT NULL") or cur.fetchone()[0]))
    return _PROPOSTE[0]


_MADRE = [False]


def ha_madre():
    """True se la tabella famiglia ha la colonna madre (famiglie divise in tipi, la scrive unisci_famiglie.py, 2026-11-26).
    Un database di prima non ce l'ha: la pagina raggruppa solo per la prima parola del nome, come prima."""
    if not _MADRE[0]:
        _MADRE[0] = bool(con_cursore(lambda cur: cur.execute(
            "SELECT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'famiglia' AND column_name = 'madre')")
            or cur.fetchone()[0]))
    return _MADRE[0]


def ha_tipo_incerto():
    """True se c'e' la tabella tipo_incerto (articoli in giallo / messi ANCHE in un altro tipo, la scrive unisci_famiglie.py).
    Un database di prima (VPS non aggiornata) non ce l'ha: la pagina funziona lo stesso, senza giallo e senza doppi."""
    if not _TIPO_INCERTO[0]:
        _TIPO_INCERTO[0] = bool(con_cursore(lambda cur: cur.execute("SELECT to_regclass('tipo_incerto') IS NOT NULL") or cur.fetchone()[0]))
    return _TIPO_INCERTO[0]


_DERIVATI = {"vista": None, "quando": 0.0}


def ta():
    """La tabella degli attributi da LEGGERE per filtrare, cercare e mostrare: «attributo_tutti» (attributi del catalogo +
    dati ricavati dai nomi, materiale_derivato, li scrive deriva.py: passo 5 del piano della ricerca, 2026-12-09) se la
    vista c'e', altrimenti «materiale_attributo». Con STRATO_DERIVATO=0 sempre materiale_attributo (la pagina di prima).
    Si ricontrolla al massimo ogni 30 s (la vista si crea con deriva.py anche a sito acceso)."""
    if os.environ.get("STRATO_DERIVATO", "1") == "0":
        return "materiale_attributo"
    ora = time.time()
    if _DERIVATI["vista"] is None or (not _DERIVATI["vista"] and ora - _DERIVATI["quando"] > 30):
        _DERIVATI["quando"] = ora
        try:
            _DERIVATI["vista"] = bool(con_cursore(lambda cur: cur.execute(
                "SELECT to_regclass('attributo_tutti') IS NOT NULL") or cur.fetchone()[0]))
        except Exception:
            _DERIVATI["vista"] = False
    return "attributo_tutti" if _DERIVATI["vista"] else "materiale_attributo"


def motore_attivo():
    """True se la ricerca per nome usa il motore (indice pronto e RICERCA_SEMPLICE non impostata)."""
    return ricerca.ATTIVA and motore.INDICE.pronto


# ---- registro delle ricerche (2026-11-30; dal 2026-12-07 le ricerche FINITE e le scelte) -------------------------------
# Una riga per evento in log/ricerche.jsonl, mandata dalla pagina (web/index.html, «registro») con POST /api/registra:
#   cerca    una ricerca FINITA: il risultato e' rimasto sullo schermo 2 secondi, oppure chi cerca ha scelto qualcosa o ha
#            lasciato la pagina (prima si scriveva ogni richiesta: anche «valv», «valvola a» mentre si scriveva, e ogni
#            tasto nella pagina delle categorie). Con la frase (q), dove (cerca = pagina dei risultati, categorie = pagina
#            delle categorie, famiglia = «Cerca in questa famiglia», con tipo), quanti articoli (n) e prodotti (np), le
#            parole tolte / corrette, il «forse cercavi» (forse), i primi tipi mostrati (fam), il catalogo scelto;
#   tipo     ha scelto un tipo di prodotto tra quelli trovati (tipo; posto = posizione nella fila, da 1);
#   filtro   ha scelto un filtro (chiave, valore; tipo = il tipo in cui era, se c'e');
#   apre     ha aperto un articolo (cod = codice fornitore, catalogo, tipo; posto = posizione del prodotto, da 1);
#   tendina  ha scelto un valore nella tendina di un prodotto (chiave, valore);
#   sugg     ha scelto dal menu che si apre mentre si scrive (tipo e posto, oppure cod e catalogo);
#   forse    ha cliccato «Forse cercavi …» (nuova = la frase proposta).
# «s» = un numero a caso della scheda del browser (sessionStorage): lega le ricerche e le scelte di una stessa visita.
# Niente indirizzi, nomi o altri dati di chi cerca. Serve a rivedi_ricerche.py: che cosa scrivono davvero gli idraulici,
# che cosa non trovano, che cosa scelgono dopo. RICERCA_REGISTRO=0 lo spegne; --registro PERCORSO (o
# RICERCA_FILE_REGISTRO) scrive altrove (istanza di prova); oltre 5 MB il file diventa ricerche.jsonl.1 (si tiene solo il
# precedente). Le righe di prima (senza «ev») erano una per richiesta: rivedi_ricerche.py le legge ancora.
FILE_REGISTRO = os.environ.get("RICERCA_FILE_REGISTRO") or os.path.join(os.path.dirname(BASE), "log", "ricerche.jsonl")
REGISTRO_ATTIVO = os.environ.get("RICERCA_REGISTRO", "1").strip().lower() not in ("0", "no", "false", "falso")
_LOCK_REGISTRO = threading.Lock()
EVENTI = {"cerca", "tipo", "filtro", "apre", "tendina", "sugg", "forse", "casella"}
# «casella» (passo 6, 2026-12-09): un clic sulle caselle della pagina Categorie; azione = valore, proposta (il pezzo uguale),
# togli, salta (la domanda della casella), altra (un'altra lettura di un numero: «o 16 bar»)
_CAMPI_TESTO = ("q", "dove", "tipo", "chiave", "valore", "cod", "catalogo", "nuova", "forse", "azione")
_CAMPI_NUMERO = ("n", "np", "posto")
_CAMPI_ELENCO = ("tolte", "corrette", "fam")


def registra_evento(dati):
    """Scrive una riga del registro per un evento della pagina (dict): solo i campi noti, accorciati. -> True se scritta."""
    if not REGISTRO_ATTIVO or not isinstance(dati, dict) or dati.get("ev") not in EVENTI:
        return False
    riga = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "ev": dati["ev"]}
    s = dati.get("s")
    if isinstance(s, str) and re.fullmatch(r"[a-z0-9]{6,24}", s):
        riga["s"] = s
    for k in _CAMPI_TESTO:
        v = dati.get(k)
        if isinstance(v, str) and v.strip():
            riga[k] = v.strip()[:200]
    for k in _CAMPI_NUMERO:
        v = dati.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 1e9:
            riga[k] = int(v)
    for k in _CAMPI_ELENCO:
        v = dati.get(k)
        if isinstance(v, list):
            riga[k] = [str(x).strip()[:120] for x in v[:5] if isinstance(x, (str, int, float)) and str(x).strip()]
    if riga["ev"] == "cerca" and "q" not in riga:
        return False
    try:
        with _LOCK_REGISTRO:
            os.makedirs(os.path.dirname(FILE_REGISTRO) or ".", exist_ok=True)
            if os.path.exists(FILE_REGISTRO) and os.path.getsize(FILE_REGISTRO) > 5_000_000:
                os.replace(FILE_REGISTRO, FILE_REGISTRO + ".1")
            with open(FILE_REGISTRO, "a", encoding="utf-8") as f:
                f.write(json.dumps(riga, ensure_ascii=False) + "\n")
        return True
    except Exception as e:                       # il registro non deve mai fermare la pagina
        print("Registro delle ricerche:", repr(e), file=sys.stderr)
        return False


def anche_sql(famiglia, cur=None):
    """I codici degli articoli che stanno ANCHE nel tipo `famiglia` (tabella tipo_incerto, non principale) come UN solo
    valore per PostgreSQL ('{a,b,...}', da usare con «= ANY(%s::text[])») e quanti sono: il testo lo scrive PostgreSQL
    stesso, cosi' in Python c'e' una stringa sola e non 5.100 codici («Ambiguita'»). ("", 0) se non ce ne sono. Senza ORDER
    BY: ordinare i codici con la collazione del database costava 9 ms su 10. `cur` = il cursore di chi chiama se ne ha gia'
    uno (dentro con_cursore): non si chiede una seconda connessione."""
    def leggi(c):
        c.execute("SELECT array_agg(codice)::text, count(*) FROM tipo_incerto WHERE famiglia_id = %s AND NOT principale",
                  (famiglia,))
        testo, n = c.fetchone()
        return testo or "", n
    return leggi(cur) if cur is not None else con_cursore(leggi)


def elenco_sql(valori):
    """Un elenco di testi come UN solo valore per PostgreSQL ('{"a","b"}'), da usare con «= ANY(%s::text[])». psycopg2
    scrive una lista Python come ARRAY['a','b',...]: con i 30.000 codici del filtro foto PostgreSQL impiegava ~80 ms a
    leggerla e Python ~23 ms a scriverla, cosi' ~40 e ~9 ms (2026-12-08)."""
    return "{" + ",".join('"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"' for v in valori) + "}"


def codici_sql(risultato):
    """I codici trovati dal motore, nell'ordine di pertinenza, come un solo valore per PostgreSQL (elenco_sql). Si scrive
    una volta per risultato: una ricerca lo usa in 3-4 query (filtro, ordine per pertinenza, tipi trovati)."""
    if "codici_sql" not in risultato:
        risultato["codici_sql"] = elenco_sql(motore.codici_di(risultato))
    return risultato["codici_sql"]


MOLTI_CODICI = 1000


def colonna_codice(n):
    """La colonna da confrontare con un elenco di `n` codici («... = ANY(%s::text[])»). Oltre MOLTI_CODICI si confronta
    byte per byte (COLLATE "C": per l'uguaglianza il risultato e' lo stesso, 2026-12-08): per usare l'indice PostgreSQL
    ordinerebbe l'elenco con la collazione italiana del database, lenta su Windows (5.000 codici: 6-40 ms in piu' per query;
    «rubinetto», 5.756 articoli: conto 106 -> 64 ms, pagina 83 -> 45), cosi' legge la tabella con una tabella hash (~10 ms).
    Con pochi codici l'indice e' meglio (301 codici: 2 contro 11 ms)."""
    return 'm.codice COLLATE "C"' if n > MOLTI_CODICI else "m.codice"


NON_SPECIFICATO = ""                 # valore di filtro «non specificato»: gli articoli SENZA quell'attributo (f=chiave::)


def condizioni(q, attr, origine, catalogo="", famiglia=0, filtri=(), escludi="", foto=None, cur=None):
    """Condizione SQL (su `materiale m`) e parametri per i filtri della pagina. `filtri` = [(chiave, valore), ...]: per ogni
    chiave l'articolo deve avere UNO dei valori scelti, e deve soddisfare TUTTE le chiavi (le faccette). `escludi` = chiave
    di cui non applicare il filtro (serve a contare le alternative di un attributo gia' filtrato). famiglia=-1 = senza famiglia.
    `cur` = il cursore di chi chiama, se ne ha gia' uno (serve a leggere gli articoli ANCHE del tipo, vedi anche_sql)."""
    where, params = [], []
    if catalogo:
        where.append("m.catalogo = %s")
        params.append(catalogo)
    filtro_foto = getattr(_RICHIESTA, "foto", "") if foto is None else foto        # senza | bassa | dubbia | con (vedi do_GET)
    if filtro_foto in ("senza", "bassa", "dubbia", "con"):
        ins = insiemi_foto(catalogo)
        if filtro_foto == "senza":
            where.append("NOT (lower(m.cod_fornitore) = ANY(%s::text[]) OR m.codice = ANY(%s::text[]))")
            elenco = ins["con"]
        else:
            where.append("(lower(m.cod_fornitore) = ANY(%s::text[]) OR m.codice = ANY(%s::text[]))")
            elenco = ins["con" if filtro_foto == "con" else filtro_foto]
        testo = elenco_sql(elenco)
        params += [testo, testo]
    v2 = getattr(_RICHIESTA, "v2", "")                    # una variante (nomeV2 esatto) dentro la famiglia
    if v2:
        where.append("m.nomev2 = %s")
        params.append(v2)
    if famiglia == -1:
        where.append("m.famiglia_id IS NULL")
        proposta = getattr(_RICHIESTA, "proposta", "")       # una famiglia da approvare (gli articoli sono senza famiglia)
        if proposta:
            if ha_proposte():
                where.append("EXISTS (SELECT 1 FROM famiglia_proposta p WHERE p.codice = m.codice AND p.nome = %s)")
                params.append(proposta)
            else:
                where.append("FALSE")
    elif famiglia:
        anche, n_anche = anche_sql(famiglia, cur) if ha_tipo_incerto() else ("", 0)
        if anche:                                        # anche gli articoli che stanno ANCHE in questo tipo (indecisi)
            # I loro codici si leggono prima e vanno nella query come elenco fisso (2026-12-08): PostgreSQL sa quanti sono, li
            # cerca con l'indice o con una tabella hash. Forme provate e lasciate:
            #  - «OR EXISTS (SELECT ... t.codice = m.codice ...)» (fino al 2026-12-07): stimava meta' degli articoli e leggeva
            #    tutti i 205.000 attributi (filtri di un tipo 1-1,5 s, adesso 0,01-0,3 s);
            #  - «m.codice IN (... UNION ALL ...)»: con il filtro foto rifaceva la sottoquery per ogni articolo (7-20 s e oltre);
            #  - «OR m.codice = ANY(ARRAY(SELECT ...))»: l'elenco si scorre tutto per ogni riga («Ambiguita'», 5.100 codici, con
            #    un filtro: da 0,02 a 0,12 s).
            # Con molti codici (oggi solo «Ambiguita'») il confronto e' byte per byte: vedi colonna_codice.
            where.append("(m.famiglia_id = %s OR " + colonna_codice(n_anche) + " = ANY(%s::text[]))")
            params += [famiglia, anche]
        else:
            where.append("m.famiglia_id = %s")
            params.append(famiglia)

    tab = ta()

    def nel_testo(operatore):
        return ("(m.cod_fornitore {o} %s OR m.nomev1 {o} %s OR m.nomev2 {o} %s OR m.descrizione {o} %s OR EXISTS "
                "(SELECT 1 FROM {t} x WHERE x.codice = m.codice AND x.valore {o} %s))").format(o=operatore, t=tab)

    def pezzo(parola):                                   # % e _ scritti dall'utente valgono come lettere
        return re.sub(r"([\\%_])", r"\\\1", parola)

    if (q or "").strip() and motore_attivo():         # ricerca per nome: gli articoli trovati dal motore (web/motore.py)
        trovati = motore.cerca(q)
        where.append(colonna_codice(len(trovati["docs"])) + " = ANY(%s::text[])")
        params.append(codici_sql(trovati))
    elif ricerca.ATTIVA:
        parole, gruppi = ricerca.espandi(q)              # misure («mezzo pollice»), plurali, nomi alternativi delle famiglie
        for parola in parole:
            if re.fullmatch(r"\d+(?:\.\d+)?/\d+", parola):   # misura in pollici (1/2): 1/2 non e' dentro 1.1/2 ne' 1/20
                where.append(nel_testo("~*"))
                params += [r"(^|[^0-9.])" + re.escape(parola) + r"([^0-9]|$)"] * 5
            else:
                where.append(nel_testo("ILIKE"))
                params += ["%" + pezzo(ricerca.radice(parola)) + "%"] * 5
        for gruppo, nomi in gruppi:                      # nome alternativo: la famiglia indicata OPPURE il testo scritto
            if len("".join(gruppo)) < 4:                 # sigle corte (vic): parola intera, non dentro «avvicinatore»
                operatore, modello = "~*", r"\y" + re.escape("".join(gruppo)) + r"\y"
            else:
                operatore, modello = "ILIKE", "%" + "%".join(pezzo(ricerca.radice(p)) for p in gruppo) + "%"
            # una famiglia MADRE divisa in tipi (Valvola a sfera, 2026-11-27) non ha piu' articoli suoi: valgono i suoi tipi
            madre = " OR madre = ANY(%s)" if ha_madre() else ""
            where.append("(m.famiglia_id IN (SELECT id FROM famiglia WHERE nome = ANY(%s)" + madre + ") OR "
                         + nel_testo(operatore) + ")")
            params += [list(nomi)] * (2 if madre else 1) + [modello] * 5
    else:                                                # ricerca semplice (RICERCA_SEMPLICE=1): sottostringa, come prima
        for parola in q.split()[:8]:
            where.append(nel_testo("ILIKE"))
            params += ["%" + pezzo(parola) + "%"] * 5
    if attr == NESSUNO:
        where.append("NOT EXISTS (SELECT 1 FROM materiale_attributo x WHERE x.codice = m.codice)")
    elif attr or origine:
        sub = "SELECT 1 FROM " + tab + " x WHERE x.codice = m.codice"
        if attr:
            sub += " AND x.chiave = %s"
            params.append(attr)
        if origine:
            sub += " AND x.origine = %s"
            params.append(origine)
        where.append("EXISTS (" + sub + ")")
    per_chiave = {}
    for chiave, valore in filtri:
        if chiave != escludi:
            per_chiave.setdefault(chiave, []).append(valore)
    for chiave, valori in per_chiave.items():
        scritti = [v for v in valori if v != NON_SPECIFICATO]
        senza = "NOT EXISTS (SELECT 1 FROM " + tab + " x WHERE x.codice = m.codice AND x.chiave = %s)"
        con = "EXISTS (SELECT 1 FROM " + tab + " x WHERE x.codice = m.codice AND x.chiave = %s AND x.valore = ANY(%s))"
        if len(scritti) == len(valori):
            where.append(con)
            params += [chiave, valori]
        elif scritti:                                   # «non specificato» insieme a dei valori: l'uno o gli altri
            where.append("(" + con + " OR " + senza + ")")
            params += [chiave, scritti, chiave]
        else:
            where.append(senza)
            params.append(chiave)
    return " AND ".join(where) or "TRUE", params


# ---- ordine «più comuni prima» dentro un tipo (passo 3 del piano della ricerca, 2026-12-08) ----------------------------
# Prima l'ordine era alfabetico: in «Tee a pressare» Ø16 i primi erano «2 raccordi tee disassati con staffa» e «Raccordo tee
# 45°», i tee normali al 7°-8° posto. Ora un prodotto (web/prodotti.py) va prima se:
#   1. non e' un kit / set / coppia / ricambio / confezione di piu' pezzi («2 raccordi…»);
#   2. il suo nomeV2 ha meno parole oltre al nome del tipo (e della madre), a «raccordo», alle parole vuote e a quelle che
#      dicono «normale» (uguale, intermedio, diritto…): «Raccordo tee» 0, «Raccordo tee ridotto» 1, «… disassato con staffa» 2;
#   3. la stessa forma (le stesse parole in piu') c'e' in piu' marche dell'insieme;
#   4. ha piu' varianti (misure) nell'insieme; poi il nome.
# Non e' un dato nuovo: e' solo un ordine (la forma vera, «uguale / ridotto», arriva con il passo 5).
_RX_PAROLA_N = re.compile(r"[a-z0-9°\"]+")
_PAROLE_VUOTE = {"a", "al", "alla", "allo", "ai", "agli", "alle", "di", "da", "del", "della", "dello", "dei", "degli",
                 "delle", "in", "con", "per", "e", "ed", "il", "lo", "la", "i", "gli", "le", "un", "una", "uno", "x", "su"}
_PAROLE_GENERICHE = {"raccord", "t", "te", "tipo"}
_PAROLE_NORMALI = {"normal", "ugual", "standard", "semplic", "intermedi", "diritt", "dritt"}
_PAROLE_SPECIALI = {"kit", "set", "coppi", "ricambi", "assortiment", "confezion", "esposizion", "seri"}


def _radice_n(w):
    return w[:-1] if len(w) > 3 and w[-1] in "aeio" else w


def _parole_n(testo):
    return [_radice_n(w) for w in _RX_PAROLA_N.findall(motore.normalizza(testo or ""))]


def ordina_comuni(righe, nome_tipo=""):
    """righe = [(codice, catalogo, nomev2, nomev1, nome della famiglia, madre)] -> [[codici di un prodotto], ...] nell'ordine
    «più comuni prima» (vedi sopra); dentro un prodotto gli articoli per nomeV1 e codice. nome_tipo = il tipo aperto (se
    dato vale per tutti; se no ogni articolo usa la sua famiglia)."""
    prod = {}
    for codice, cat, n2, n1, fam, madre in righe:
        k = prodotti.chiave(cat, n2, codice)
        p = prod.setdefault(k, {"cat": cat, "nome": n2 or n1, "cod": [], "tipo": nome_tipo or (fam + " " + (madre or ""))})
        p["cod"].append((n1.lower(), codice))
    forme = {}
    for p in prod.values():
        base = set(_parole_n(p["tipo"])) | _PAROLE_GENERICHE | _PAROLE_NORMALI
        parole = [w for w in _parole_n(p["nome"]) if w not in _PAROLE_VUOTE]
        p["speciale"] = int(bool(re.match(r"\s*\d", p["nome"] or "")) or any(w in _PAROLE_SPECIALI for w in parole))
        p["forma"] = frozenset(w for w in parole if w not in base)
        forme.setdefault(p["forma"], set()).add(p["cat"])
    ordinati = sorted(prod.values(), key=lambda p: (p["speciale"], len(p["forma"]), -len(forme[p["forma"]]), -len(p["cod"]),
                                                     (p["nome"] or "").lower()))
    return [[c for _, c in sorted(p["cod"])] for p in ordinati]


def cerca(q, pagina, attr, origine, ordine, catalogo="", famiglia=0, filtri=(), verso="asc", unisci=False):
    """Articoli che contengono TUTTE le parole di `q` nel codice fornitore, nel nomeV1, nella descrizione o in un valore
    di attributo (senza badare alle maiuscole); opzionalmente solo quelli che hanno l'attributo `attr` (con quell'origine)
    e quelli che hanno certi valori di attributo (`filtri`). ordine = codice | nome | a:<chiave attributo>.
    unisci=True: la pagina conta PRODOTTI (web/prodotti.py) e porta tutte le loro varianti che passano i filtri; `prodotti`
    = [{chiave, righe (indici in `righe`), n, nome, assi (le tendine)}]. `totale` = articoli, `totale_p` = prodotti."""
    cond, params = condizioni(q, attr, origine, catalogo, famiglia, filtri)
    desc = " DESC" if verso == "desc" else ""
    p_ordine, unione, p_unione = [], "", []
    con_motore = bool((q or "").strip()) and motore_attivo()
    risultato = motore.cerca(q) if con_motore else None
    if ordine == "rilevanza" and not con_motore:
        ordine = "nome"
    if ordine == "rilevanza":                            # dal piu' pertinente: la posizione nell'elenco del motore
        unione = " JOIN unnest(%s::text[]) WITH ORDINALITY AS rr(c, pos) ON rr.c = m.codice"
        p_unione = [codici_sql(risultato)]
        ordina = "rr.pos" + desc
    elif ordine.startswith("a:"):
        sub = "(SELECT x.%s FROM " + ta() + " x WHERE x.codice = m.codice AND x.chiave = %%s)"
        ordina = (sub % "valore_num") + desc + " NULLS LAST, lower(" + (sub % "valore") + ")" + desc + " NULLS LAST, m.codice"
        p_ordine = [ordine[2:], ordine[2:]]
    elif ordine == "nome":
        ordina = "lower(m.nomev1)" + desc + ", m.codice"
    else:
        ordina = "lower(m.cod_fornitore)" + desc + ", m.codice"

    def esegui(cur):
        cur.execute("SELECT count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m WHERE " + cond, params)
        totale, totale_p = cur.fetchone()
        colonne = ("SELECT m.codice, m.cod_fornitore, m.nomev1, m.descrizione, m.nomev2, m.catalogo, f.nome, "
                   + prodotti.CHIAVE_SQL + " FROM materiale m" + unione + " LEFT JOIN famiglia f ON f.id = m.famiglia_id WHERE ")
        if ordine == "comune":                          # piu' comuni prima: l'ordine si calcola qui (ordina_comuni)
            nome_tipo = ""
            if famiglia > 0:
                cur.execute("SELECT nome, " + ("coalesce(madre, '')" if ha_madre() else "''") + " FROM famiglia WHERE id = %s",
                            (famiglia,))
                nome_tipo = " ".join(cur.fetchone() or ())
            cur.execute("SELECT m.codice, m.catalogo, coalesce(m.nomev2, ''), coalesce(m.nomev1, ''), coalesce(f.nome, ''), "
                        + ("coalesce(f.madre, '')" if ha_madre() else "''") + " FROM materiale m LEFT JOIN famiglia f "
                        "ON f.id = m.famiglia_id WHERE " + cond, params)
            gruppi_c = ordina_comuni(cur.fetchall(), nome_tipo)
            if desc:
                gruppi_c.reverse()
            if not unisci:
                gruppi_c = [[c] for g in gruppi_c for c in g]
            pagine = max(1, -(-len(gruppi_c) // PER_PAGINA))
            pag = min(max(1, pagina), pagine)
            codici = [c for g in gruppi_c[(pag - 1) * PER_PAGINA:pag * PER_PAGINA] for c in g]
            cur.execute("SELECT m.codice, m.cod_fornitore, m.nomev1, m.descrizione, m.nomev2, m.catalogo, f.nome, "
                        + prodotti.CHIAVE_SQL + " FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id "
                        "WHERE m.codice = ANY(%s)", [codici])
            per_codice = {r[0]: r for r in cur.fetchall()}
            righe = [per_codice[c] for c in codici if c in per_codice]
        elif unisci:                                    # una riga per PRODOTTO (articoli con lo stesso nome, web/prodotti.py)
            pagine = max(1, -(-totale_p // PER_PAGINA))
            pag = min(max(1, pagina), pagine)
            # i prodotti della pagina, nell'ordine del loro primo articolo, e i loro articoli nell'ordine scelto (una lettura)
            cur.execute("WITH s AS (SELECT m.codice, " + prodotti.CHIAVE_SQL + " AS pk, row_number() OVER (ORDER BY " + ordina
                        + ") AS rn FROM materiale m" + unione + " WHERE " + cond + "), p AS (SELECT pk, min(rn) AS mr FROM s "
                        "GROUP BY pk ORDER BY mr LIMIT %s OFFSET %s) SELECT s.codice FROM s JOIN p USING (pk) ORDER BY p.mr, s.rn",
                        p_ordine + p_unione + params + [PER_PAGINA, (pag - 1) * PER_PAGINA])
            codici = [r[0] for r in cur.fetchall()]
            cur.execute("SELECT m.codice, m.cod_fornitore, m.nomev1, m.descrizione, m.nomev2, m.catalogo, f.nome, "
                        + prodotti.CHIAVE_SQL + " FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id "
                        "WHERE m.codice = ANY(%s)", [codici])
            per_codice = {r[0]: r for r in cur.fetchall()}
            righe = [per_codice[c] for c in codici if c in per_codice]
        else:
            pagine = max(1, -(-totale // PER_PAGINA))
            pag = min(max(1, pagina), pagine)
            cur.execute(colonne + cond + " ORDER BY " + ordina + " LIMIT %s OFFSET %s",
                        p_unione + params + p_ordine + [PER_PAGINA, (pag - 1) * PER_PAGINA])
            righe = cur.fetchall()
        attributi = {r[0]: [] for r in righe}
        if righe:
            cur.execute("SELECT x.codice, x.chiave, x.valore, x.origine, x.fonte "
                        "FROM " + ta() + " x JOIN attributo a ON a.chiave = x.chiave "
                        "WHERE x.codice = ANY(%s) ORDER BY a.ordine", (list(attributi),))
            for codice, chiave, valore, orig, fonte in cur.fetchall():
                attributi[codice].append([chiave, valore, orig, fonte])
        amb = ambiguita.per_codice(cur, list(attributi))     # ambiguita' tra nome e attributi (tabella ambiguita)
        # quanti articoli dello stesso insieme (famiglia, ricerca, filtri) hanno / non hanno foto, senza il filtro foto
        cond_f, params_f = condizioni(q, attr, origine, catalogo, famiglia, filtri, foto="", cur=cur)
        cur.execute("SELECT lower(m.cod_fornitore), m.codice FROM materiale m WHERE " + cond_f, params_f)
        ins = insiemi_foto(catalogo)
        n_foto = {"tutte": 0, "con": 0, "senza": 0, "bassa": 0, "dubbia": 0}
        for forn, codice in cur.fetchall():
            n_foto["tutte"] += 1
            if forn in ins["con"] or codice in ins["con"]:
                n_foto["con"] += 1
                for k in ("bassa", "dubbia"):
                    if forn in ins[k] or codice in ins[k]:
                        n_foto[k] += 1
            else:
                n_foto["senza"] += 1
        capito = {}
        if con_motore:                                   # come e' stata capita la frase e in quali famiglie sono i risultati
            cond_t, params_t = condizioni(q, "", "", catalogo, 0, (), foto="")
            cur.execute("SELECT f.id, f.nome, f.madre, count(*), min(rr.pos), count(DISTINCT " + prodotti.CHIAVE_SQL + ") "
                        "FROM materiale m JOIN unnest(%s::text[]) "
                        "WITH ORDINALITY AS rr(c, pos) ON rr.c = m.codice JOIN famiglia f ON f.id = m.famiglia_id WHERE "
                        + cond_t + " GROUP BY 1, 2, 3", [codici_sql(risultato)] + params_t)
            # i tipi nell'ordine del motore (motore.ordina_tipi: prima chi ha in testa al nome la prima parola scritta...)
            posto = {t["id"]: k for k, t in enumerate(motore.ordina_tipi(risultato, catalogo))}
            tipi = sorted(cur.fetchall(), key=lambda r: (posto.get(r[0], len(posto)), r[4]))[:14]
            capito = {"capito": [c for c in risultato["condizioni"]], "tolte": risultato["tolte"],
                      "codice": risultato["codice"], "forse": risultato.get("forse", ""),
                      "non_abbiamo": motore.non_abbiamo(risultato["condizioni"]),
                      "famiglie_trovate": [{"id": i, "nome": n, "madre": m, "n": c, "np": npr}
                                           for i, n, m, c, _, npr in tipi]}
        uscita = [{"codice": codice, "cod": forn, "nome": nome, "nome2": nome2, "descr": descr,
                   "attr": attributi[codice], "catalogo": cat, "famiglia": fam, "amb": amb.get(codice, []),
                   "foto": foto_di(cat, forn, codice), "foto_stato": stato_foto(cat, forn, codice)}
                  for codice, forn, nome, descr, nome2, cat, fam, _ in righe]
        gruppi = []
        if unisci:                                       # le varianti di ogni prodotto e le sue tendine
            ordine_attr = ordine_attributi(cur)
            per = {}
            for i, r in enumerate(righe):
                per.setdefault(r[7], []).append(i)
            for pk, indici in per.items():
                varianti = [(uscita[i]["codice"], uscita[i]["cod"], {k: v for k, v, _, _ in uscita[i]["attr"]}) for i in indici]
                nomi = {(uscita[i]["nome2"] or "") for i in indici}
                gruppi.append({"chiave": pk, "righe": indici, "n": len(indici),
                               "nome": uscita[indici[0]]["nome2"] if len(nomi) == 1 else "",
                               "assi": prodotti.assi(varianti, ordine_attr)})
        return {"totale": totale, "totale_p": totale_p, "pagina": pag, "pagine": pagine, "per_pagina": PER_PAGINA,
                "unisci": unisci, "cartella_foto": nome_cartella_foto(), "n_foto": n_foto, **capito,
                "righe": uscita, "prodotti": gruppi}

    return con_cursore(esegui)


_ORDINE_ATTR = {}


def ordine_attributi(cur):
    """{chiave: ordine} della tabella attributo (una volta sola)."""
    if not _ORDINE_ATTR:
        cur.execute("SELECT chiave, ordine FROM attributo")
        _ORDINE_ATTR.update(cur.fetchall())
    return _ORDINE_ATTR


def varianti(famiglia, catalogo=""):
    """Cosa e' stato raggruppato in un tipo: le FAMIGLIE di partenza (dalla nota «Nata dall'unione di: ...» che scrive
    unisci_famiglie.py) con quanti articoli e in quali cataloghi. Le famiglie di partenza avevano come nome il nomeV2 dei loro
    articoli, quindi il conto si fa sul nomeV2 uguale; quello che resta sono articoli che prima non avevano famiglia.
    Per ogni voce: `incerti` = articoli messi qui come tipo piu' vicino senza esserne sicuri, `anche` = gli altri tipi in cui
    stanno anche (indecisi), `extra` = articoli che stanno in un altro tipo e ANCHE qui (tabella tipo_incerto). In giallo."""
    def esegui(cur):
        cur.execute("SELECT nome, note FROM famiglia WHERE id = %s", (famiglia,))
        riga = cur.fetchone() or ("", "")
        nome_tipo, note = riga[0], riga[1] or ""
        m = re.search(r"Nata dall'unione di: (.*)\.$", note)
        assorbite = [x for x in (m.group(1).split("; ") if m else []) if x]
        filtro = " AND m.catalogo = %s" if catalogo else ""
        pc = [catalogo] if catalogo else []
        incerto = ha_tipo_incerto()
        if incerto:
            cur.execute("SELECT m.nomev2, m.catalogo, count(*), count(t.codice) FROM materiale m LEFT JOIN tipo_incerto t "
                        "ON t.codice = m.codice AND t.famiglia_id = m.famiglia_id AND t.principale "
                        "WHERE m.famiglia_id = %s" + filtro + " GROUP BY 1, 2", [famiglia] + pc)
        else:
            cur.execute("SELECT m.nomev2, m.catalogo, count(*), 0 FROM materiale m WHERE m.famiglia_id = %s" + filtro
                        + " GROUP BY 1, 2", [famiglia] + pc)
        v = {}
        for nome2, cat, n, n_inc in cur.fetchall():
            e = v.setdefault(nome2 or "", {"v2": nome2 or "", "n": 0, "cataloghi": {}, "incerti": 0, "anche": [], "extra": False})
            e["n"] += n
            e["incerti"] += n_inc
            e["cataloghi"][cat] = n
        extra = []
        if incerto:
            # gli articoli di questo tipo che stanno ANCHE in altri tipi
            cur.execute("SELECT m.nomev2, string_agg(DISTINCT f.nome, '; ') FROM materiale m JOIN tipo_incerto t ON t.codice = m.codice "
                        "AND NOT t.principale JOIN famiglia f ON f.id = t.famiglia_id WHERE m.famiglia_id = %s" + filtro
                        + " GROUP BY 1", [famiglia] + pc)
            for nome2, altri in cur.fetchall():
                if (nome2 or "") in v:
                    v[nome2 or ""]["anche"] = altri.split("; ")
            # gli articoli di altri tipi che stanno ANCHE qui
            cur.execute("SELECT m.nomev2, m.catalogo, count(*), string_agg(DISTINCT f.nome, '; ') FROM tipo_incerto t "
                        "JOIN materiale m ON m.codice = t.codice JOIN famiglia f ON f.id = m.famiglia_id "
                        "WHERE t.famiglia_id = %s AND NOT t.principale" + filtro + " GROUP BY 1, 2", [famiglia] + pc)
            per_v2 = {}
            for nome2, cat, n, principale in cur.fetchall():
                e = per_v2.setdefault(nome2 or "", {"nome": nome2 or "", "v2": nome2 or "", "n": 0, "cataloghi": {}, "incerti": 0,
                                                    "anche": [], "extra": True, "base": False})
                e["n"] += n
                e["incerti"] += n
                e["cataloghi"][cat] = n
                e["anche"] = sorted(set(e["anche"]) | set(principale.split("; ")))
            extra = list(per_v2.values())
        elenco, usate = [], set()
        for nome in ([nome_tipo] if nome_tipo in v else []) + assorbite:       # la famiglia che si chiamava gia' come il tipo + quelle assorbite
            if nome in usate:
                continue
            usate.add(nome)
            e = v.get(nome)
            if e:
                elenco.append(dict(e, nome=nome, base=nome == nome_tipo))
        elenco += extra
        elenco.sort(key=lambda e: (-e["n"], e["nome"].lower()))
        altre = sorted((e for k, e in v.items() if k not in usate), key=lambda e: (-e["n"], e["v2"].lower()))
        tutte = elenco + altre
        return {"famiglia": famiglia, "nome": nome_tipo, "famiglie": elenco, "n_famiglie": len(elenco),
                "altre": altre[:200], "n_altre": sum(e["n"] for e in altre),
                "n_gialli": sum(e["incerti"] for e in tutte), "n_extra": sum(e["n"] for e in extra)}
    return con_cursore(esegui)


def riepilogo_foto():
    """Per catalogo: articoli, con foto buona, da verificare (abbinamento dubbio), qualita' bassa, senza foto."""
    def esegui(cur):
        cur.execute("SELECT catalogo, codice, cod_fornitore FROM materiale")
        out = {}
        for cat, codice, forn in cur.fetchall():
            r = out.setdefault(cat, {"catalogo": cat, "totale": 0, "ok": 0, "dubbia": 0, "bassa": 0, "senza": 0})
            ins = insiemi_foto(cat)
            f = (forn or "").lower()
            r["totale"] += 1
            if f not in ins["con"] and codice not in ins["con"]:
                r["senza"] += 1
            elif f in ins["bassa"] or codice in ins["bassa"]:
                r["bassa"] += 1
            elif f in ins["dubbia"] or codice in ins["dubbia"]:
                r["dubbia"] += 1
            else:
                r["ok"] += 1
        return sorted(out.values(), key=lambda r: r["catalogo"])
    return {"cataloghi": con_cursore(esegui), "soglia_lato": SOGLIA_LATO, "soglia_kb": SOGLIA_BYTE // 1000}


MAX_VALORI = 60                  # valori mostrati per attributo nelle faccette


def faccette(q, attr, origine, catalogo="", famiglia=0, filtri=(), chiave=""):
    """Per l'insieme di articoli che passa i filtri: gli attributi che HANNO PIU' DI UN VALORE (quelli che servono a restringere:
    un attributo con un solo valore non distingue niente) e, se `chiave` e' data, i valori di quell'attributo con il numero di
    articoli. E' il modo di arrivare all'articolo: prima la famiglia, poi un attributo dopo l'altro."""
    cond, params = condizioni(q, attr, origine, catalogo, famiglia, filtri)

    def esegui(cur):
        cur.execute("SELECT x.chiave, count(DISTINCT x.valore), count(*) FROM materiale m "
                    "JOIN " + ta() + " x ON x.codice = m.codice JOIN attributo a ON a.chiave = x.chiave "
                    "WHERE " + cond + " GROUP BY x.chiave, a.ordine HAVING count(DISTINCT x.valore) > 1 ORDER BY a.ordine", params)
        chiavi = [{"chiave": c, "valori": nv, "articoli": n} for c, nv, n in cur.fetchall()]
        valori = []
        if chiave:
            cur.execute("SELECT x.valore, count(*) FROM materiale m JOIN " + ta() + " x ON x.codice = m.codice "
                        "WHERE " + cond + " AND x.chiave = %s GROUP BY x.valore ORDER BY count(*) DESC, x.valore LIMIT %s",
                        params + [chiave, MAX_VALORI])
            valori = [{"valore": v, "n": n} for v, n in cur.fetchall()]
        return {"chiavi": chiavi, "chiave": chiave, "valori": valori}

    return con_cursore(esegui)


MAX_VALORI_TUTTE = 80              # valori per attributo quando si chiedono tutte le faccette insieme
# filtri in fondo e chiusi (passo 3 del piano della ricerca): dati che quasi mai servono a scegliere il pezzo
_FILTRI_IN_FONDO = ["pressione", "temperatura", "normativa", "peso", "ean"]
# valori che sono lo stesso numero ripetuto («16 x 16 x 16 mm», «15 x 15 mm», «1/2" x 1/2"») = una voce sola con il valore
# semplice («16 mm», «1/2"»): Tece e Geberit scrivono i tee cosi', gli altri «16 mm». «20 x 16 x 20 mm» resta a parte.
_CHIAVI_UNIBILI = {"diametro", "attacco", "dn"}
_RX_RIPETUTO = re.compile(r"^(\S+)(?: x \1)+((?: [^\d\s][^x]*)?)$")


def valore_unito(chiave, valore):
    """Il valore semplice di un valore fatto dello stesso numero ripetuto (vedi _RX_RIPETUTO); se no il valore stesso."""
    if chiave not in _CHIAVI_UNIBILI:
        return valore
    m = _RX_RIPETUTO.match(valore or "")
    return m.group(1) + m.group(2) if m else valore


def _chiavi_slot(ids, madre, tend, var):
    """Le chiavi dei dati principali del primo tipo (per l'ordine dei filtri della pagina del tipo): quelle delle sue
    caselle (_stampino), con la casella delle uscite = Ø, attacco, DN e le misure ricavate dai nomi."""
    gruppo, spec = _stampino(ids, madre, tend, var)
    return gruppo, [k for s in spec for k in (_USCITE if s["chiave"] == "uscite" else (s["chiave"],))]


def faccette_tutte(q, attr, origine, catalogo="", famiglia=0, filtri=()):
    """Tutti gli attributi utili a restringere, ciascuno con i suoi valori e il numero di articoli. Per un attributo gia'
    filtrato i numeri sono calcolati SENZA il suo filtro, cosi' si vedono (e si possono aggiungere) le alternative.
    Passo 3 del piano della ricerca (2026-12-08): in un tipo prima i dati principali (le chiavi degli slot, `principale`),
    poi le altre tendine dei prodotti del tipo, poi gli altri nell'ordine della tabella attributo; pressione, temperatura,
    normativa, peso, EAN in fondo (`in_fondo`, la pagina li tiene chiusi). Ogni attributo con piu' valori ha anche la voce
    «non specificato» (valore "", `senza`) con gli articoli che non ce l'hanno; i valori fatti dello stesso numero ripetuto
    sono una voce sola (`uniti` = i valori scritti, da filtrare tutti insieme)."""
    filtrate = list(dict.fromkeys(k for k, _ in filtri))

    def esegui(cur):
        tab = ta()
        cur.execute("SELECT chiave FROM attributo ORDER BY ordine")
        ordine = {c: i for i, (c,) in enumerate(cur.fetchall())}
        cond, params = condizioni(q, attr, origine, catalogo, famiglia, filtri, cur=cur)
        cur.execute("SELECT count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m WHERE " + cond, params)
        totale, totale_p = cur.fetchone()
        cur.execute("SELECT x.chiave, x.valore, min(x.valore_num), count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m "
                    "JOIN " + tab + " x ON x.codice = m.codice WHERE " + cond + " GROUP BY 1, 2", params)
        gruppi = {}
        for chiave, valore, num, n, np_ in cur.fetchall():
            if chiave not in filtrate:
                gruppi.setdefault(chiave, []).append((valore, num, n, np_))
        cur.execute("SELECT x.chiave, count(DISTINCT x.codice) FROM materiale m JOIN " + tab + " x ON x.codice = m.codice "
                    "WHERE " + cond + " GROUP BY 1", params)
        senza = {k: totale - n for k, n in cur.fetchall()}          # articoli dell'insieme senza quell'attributo
        for chiave in filtrate:
            cond_k, params_k = condizioni(q, attr, origine, catalogo, famiglia, filtri, escludi=chiave, cur=cur)
            cur.execute("SELECT x.valore, min(x.valore_num), count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m "
                        "JOIN " + tab + " x ON x.codice = m.codice WHERE " + cond_k + " AND x.chiave = %s "
                        "GROUP BY 1", params_k + [chiave])
            gruppi[chiave] = cur.fetchall()
            cur.execute("SELECT count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM " + tab + " x WHERE x.codice = m.codice "
                        "AND x.chiave = %s)) FROM materiale m WHERE " + cond_k, [chiave] + params_k)
            senza[chiave] = cur.fetchone()[0]
        attributi, costanti = [], []
        for chiave, valori in gruppi.items():
            uniti = {}                                   # valore semplice -> [valore, num, n, np, [valori scritti]]
            for v, num, n, np_ in valori:
                u = uniti.setdefault(valore_unito(chiave, v), [valore_unito(chiave, v), num, 0, 0, []])
                u[2] += n
                u[3] += np_                              # un prodotto con «16 mm» e «16 x 16 x 16 mm» conta due volte
                u[4].append(v)
                if num is not None and (u[1] is None or num < u[1]):
                    u[1] = num
            valori = list(uniti.values())
            if len(valori) < 2 and chiave not in filtrate:      # un solo valore non distingue niente: e' una
                costanti.append({"chiave": chiave, "valore": valori[0][0], "n": valori[0][2], "np": valori[0][3]})  # comune
                continue
            valori.sort(key=lambda v: (-v[2], v[0]))
            voci = [{"valore": v, "num": float(num) if num is not None else None, "n": n, "np": np_,
                     **({"uniti": scritti} if scritti != [v] else {})} for v, num, n, np_, scritti in valori[:MAX_VALORI_TUTTE]]
            if senza.get(chiave, 0) > 0:
                voci.append({"valore": NON_SPECIFICATO, "num": None, "n": senza[chiave], "np": None, "senza": True})
            attributi.append({"chiave": chiave, "n_valori": len(valori), "articoli": sum(v[2] for v in valori),
                              "filtrato": chiave in filtrate, "valori": voci})
        principali, tendine = [], {}
        if famiglia and famiglia > 0:                    # in un tipo: le caselle e le tendine dei suoi prodotti
            try:
                _, _, _, madre, tend, var = _dati_filtri_tipo([famiglia], catalogo)
                principali = _chiavi_slot([famiglia], madre, tend, var)[1]
                tendine = tend.get(famiglia, {})
            except Exception as e:                       # l'ordine dei filtri non deve mai fermare la pagina
                print("faccette_tutte: slot non letti:", repr(e), file=sys.stderr)
        fondo = {k: i for i, k in enumerate(_FILTRI_IN_FONDO)}
        prin = {k: i for i, k in enumerate(principali)}

        def posto(a):
            k = a["chiave"]
            if k in fondo:
                return (3, fondo[k], 0)
            if k in prin:
                return (0, prin[k], 0)
            if k in tendine:
                return (1, -tendine[k], ordine.get(k, 999))
            return (2, ordine.get(k, 999), 0)
        attributi.sort(key=posto)
        for a in attributi:
            a["principale"] = a["chiave"] in prin
            a["in_fondo"] = a["chiave"] in fondo
        costanti.sort(key=lambda a: ordine.get(a["chiave"], 999))
        return {"totale": totale, "totale_p": totale_p, "attributi": attributi, "costanti": costanti}

    return con_cursore(esegui)


FILE_LAVORI = os.path.join(os.path.dirname(BASE), "lavori_raggruppamento.json")
_LAVORI = {"mt": None, "per_famiglia": {}}


def lavori_per_famiglia():
    """{nome famiglia: [lavoro, ...]} da lavori_raggruppamento.json (si rilegge quando il file cambia). Un lavoro e' una barretta
    sulla scheda: tipo "nuovo" (verde) o "migliorato" (azzurra)."""
    try:
        mt = os.path.getmtime(FILE_LAVORI)
    except OSError:
        return {}
    if _LAVORI["mt"] != mt:
        try:
            with open(FILE_LAVORI, encoding="utf-8") as f:
                lavori = json.load(f).get("lavori", [])
        except (OSError, ValueError):
            lavori = []
        per = {}
        for l in sorted(lavori, key=lambda l: (l.get("data", ""), l.get("id", ""))):
            for nome in l.get("famiglie", []):
                per.setdefault(nome, []).append({"id": l.get("id"), "data": l.get("data"),
                                                 "tipo": "migliorato" if l.get("tipo") == "migliorato" else "nuovo", "nota": l.get("nota", "")})
        _LAVORI.update(mt=mt, per_famiglia=per)
    return _LAVORI["per_famiglia"]


FILE_NUOVE = os.path.join(os.path.dirname(BASE), "famiglie_nuove.json")
_NUOVE = {"mt": None, "per_famiglia": {}}


def nuove_per_famiglia():
    """{nome famiglia: {"catalogo", "data", "tipo"}} da famiglie_nuove.json (segna_nuove.py): famiglie e tipi nati lavorando un
    catalogo e non ancora approvati. Nella pagina: barretta ROSSA. Si rilegge quando il file cambia; senza file: niente."""
    try:
        mt = os.path.getmtime(FILE_NUOVE)
    except OSError:
        return {}
    if _NUOVE["mt"] != mt:
        per = {}
        try:
            with open(FILE_NUOVE, encoding="utf-8") as f:
                cataloghi = json.load(f).get("cataloghi", {})
        except (OSError, ValueError):
            cataloghi = {}
        for cat, voce in cataloghi.items():
            for nome, info in (voce.get("nuove") or {}).items():
                per.setdefault(nome, {"catalogo": cat, "data": info.get("data", voce.get("data", "")),
                                      "tipo": "tipo" if info.get("tipo") == "tipo" else "famiglia"})
        _NUOVE.update(mt=mt, per_famiglia=per)
    return _NUOVE["per_famiglia"]


FILE_COPERTINE = os.path.join(os.path.dirname(BASE), "copertine.json")
_COPERTINE = {"mt": None, "dati": {}}


def copertine():
    """copertine.json (scegli_copertine.py): la foto che rappresenta ogni famiglia/tipo, e quelle messe a mano per categorie e
    macro-categorie, come indirizzi /foto/...; un file che manca non si mostra. Si rilegge quando il file cambia."""
    try:
        mt = os.path.getmtime(FILE_COPERTINE)
    except OSError:
        return {"famiglie": {}, "categorie": {}, "macro": {}}
    if mt != _COPERTINE["mt"]:
        try:
            with open(FILE_COPERTINE, encoding="utf-8") as f:
                letti = json.load(f)
        except (OSError, ValueError):
            letti = {}
        _COPERTINE.update(mt=mt, dati={
            parte: {nome: "/foto/" + quote(rel) for nome, rel in (letti.get(parte) or {}).items()
                    if os.path.exists(os.path.join(CARTELLA_FOTO, rel))}
            for parte in ("famiglie", "categorie", "macro")})
    return _COPERTINE["dati"]


def elenco_famiglie(catalogo=""):
    """Le famiglie per le schede della pagina: articoli (nel catalogo scelto o in tutti), cataloghi in cui c'e', e gli
    attributi che distinguono i suoi articoli (piu' di un valore), dal piu' diffuso."""
    filtro = " AND m.catalogo = %s" if catalogo else ""
    p = [catalogo] if catalogo else []

    def esegui(cur):
        cur.execute("SELECT f.id, f.nome, m.catalogo, count(*) FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id "
                    "GROUP BY f.id, f.nome, m.catalogo")
        fam = {}
        for i, nome, cat, n in cur.fetchall():
            fam.setdefault(i, {"id": i, "nome": nome, "cataloghi": {}})["cataloghi"][cat] = n
        gialli = {}
        if ha_tipo_incerto():                   # articoli che stanno ANCHE in un tipo (indecisi) e quanti sono in giallo
            cur.execute("SELECT f.id, f.nome, m.catalogo, count(*) FROM tipo_incerto t JOIN materiale m ON m.codice = t.codice "
                        "JOIN famiglia f ON f.id = t.famiglia_id WHERE NOT t.principale GROUP BY 1, 2, 3")
            for i, nome, cat, n in cur.fetchall():
                c = fam.setdefault(i, {"id": i, "nome": nome, "cataloghi": {}})["cataloghi"]
                c[cat] = c.get(cat, 0) + n
            cur.execute("SELECT t.famiglia_id, count(*) FROM tipo_incerto t JOIN materiale m ON m.codice = t.codice WHERE TRUE"
                        + filtro + " GROUP BY 1", p)
            gialli = dict(cur.fetchall())
        cur.execute("SELECT m.famiglia_id, x.chiave, count(DISTINCT x.valore), count(*) FROM materiale m "
                    "JOIN " + ta() + " x ON x.codice = m.codice JOIN attributo a ON a.chiave = x.chiave "
                    "WHERE m.famiglia_id IS NOT NULL" + filtro + " GROUP BY 1, 2 HAVING count(DISTINCT x.valore) > 1 "
                    "ORDER BY 1, 4 DESC", p)
        chiavi = {}
        for i, chiave, nv, n in cur.fetchall():
            chiavi.setdefault(i, []).append({"chiave": chiave, "valori": nv, "articoli": n})
        famiglie = []
        lavori = lavori_per_famiglia()
        nuove = nuove_per_famiglia()
        cur.execute("SELECT id, madre FROM famiglia") if ha_madre() else cur.execute("SELECT id, NULL FROM famiglia")
        madre_tutte = dict(cur.fetchall())
        alias = ricerca.alias_per_famiglia() if ricerca.ATTIVA else {}
        for f in fam.values():
            n = f["cataloghi"].get(catalogo, 0) if catalogo else sum(f["cataloghi"].values())
            if n:
                famiglie.append(dict(f, n=n, comune=len(f["cataloghi"]) > 1, attributi=chiavi.get(f["id"], []),
                                     lavori=lavori.get(f["nome"], []), alias=alias.get(f["nome"], []),
                                     gialli=gialli.get(f["id"], 0), nuova=nuove.get(f["nome"]),
                                     macro=categorie.macro_di(f["nome"], madre_tutte.get(f["id"]))))
        famiglie.sort(key=lambda f: (-f["n"], f["nome"].lower()))
        cop = copertine()
        for f in famiglie:
            f["copertina"] = cop["famiglie"].get(f["nome"])
        madri, madri_p, madre_di = {}, {}, {}   # famiglie madre divise in tipi: madre -> articoli DIVERSI (gli «anche» una volta)
        if ha_madre():
            cur.execute("SELECT id, madre FROM famiglia WHERE madre IS NOT NULL")
            madre_di = dict(cur.fetchall())
            for f in famiglie:
                f["madre"] = madre_di.get(f["id"])
        cur.execute("SELECT count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m WHERE m.famiglia_id IS NULL" + filtro, p)
        senza, senza_p = cur.fetchone()
        cur.execute("SELECT count(*), count(DISTINCT " + prodotti.CHIAVE_SQL + ") FROM materiale m WHERE TRUE" + filtro, p)
        totale, totale_p = cur.fetchone()
        proposte = []                           # famiglie da approvare: gli articoli restano senza famiglia
        if ha_proposte():
            cur.execute("SELECT p.nome, m.catalogo, count(*), min(p.nota), min(p.data), count(DISTINCT " + prodotti.CHIAVE_SQL + ") "
                        "FROM famiglia_proposta p "
                        "JOIN materiale m ON m.codice = p.codice WHERE m.famiglia_id IS NULL" + filtro +
                        " GROUP BY 1, 2", p)
            per = {}
            for nome, cat, n, nota, data, np_ in cur.fetchall():
                x = per.setdefault(nome, {"nome": nome, "n": 0, "np": 0, "cataloghi": {}, "note": [], "data": str(data)})
                x["n"] += n
                x["np"] += np_                      # la chiave del prodotto contiene il catalogo: si sommano
                x["cataloghi"][cat] = n
                if nota and nota not in x["note"]:
                    x["note"].append(nota)
            proposte = sorted(per.values(), key=lambda x: (-x["n"], x["nome"].lower()))
        # articoli di ogni famiglia (anche quelli che ci stanno ANCHE): servono per contare gli articoli DIVERSI delle madri e
        # delle macro-categorie (in Python: la query unica con OR EXISTS su tipo_incerto impiegava ~5 s)
        cur.execute("SELECT m.codice, m.famiglia_id, " + prodotti.CHIAVE_SQL + " FROM materiale m WHERE m.famiglia_id IS NOT NULL" + filtro, p)
        per_fam, pk = {}, {}                    # pk: codice -> chiave del prodotto (web/prodotti.py)
        for codice, fid, chiave in cur.fetchall():
            per_fam.setdefault(fid, []).append(codice)
            pk[codice] = chiave
        if ha_tipo_incerto():
            cur.execute("SELECT t.codice, t.famiglia_id, " + prodotti.CHIAVE_SQL + " FROM tipo_incerto t JOIN materiale m ON m.codice = t.codice "
                        "WHERE NOT t.principale" + filtro, p)
            for codice, fid, chiave in cur.fetchall():
                per_fam.setdefault(fid, []).append(codice)
                pk[codice] = chiave

        def n_prodotti(codici):
            return len({pk[c] for c in codici})
        for f in famiglie:
            f["np"] = n_prodotti(per_fam.get(f["id"], ()))
        if madri_di_id := (madre_di if ha_madre() else {}):
            insiemi = {}
            for fid, madre in madri_di_id.items():
                insiemi.setdefault(madre, set()).update(per_fam.get(fid, ()))
            madri = {m: len(c) for m, c in insiemi.items() if c}
            madri_p = {m: n_prodotti(c) for m, c in insiemi.items() if c}
        # macro-categorie (web/categorie.py): quante famiglie e articoli in ognuna, nell'ordine della pagina
        conta = {}
        for f in famiglie:
            for mc in f["macro"]:
                x = conta.setdefault(mc, [set(), 0])
                x[0].update(per_fam.get(f["id"], ()))
                x[1] += 1
        macro = [{"nome": nome, "icona": categorie.ICONE.get(nome, "punto"), "n": len(conta[nome][0]),
                  "np": n_prodotti(conta[nome][0]), "famiglie": conta[nome][1]}
                 for nome in [m[0] for m in categorie.MACRO] + [categorie.ALTRO] if nome in conta]
        for x in macro:                          # copertina: quella scritta, o del suo tipo piu' numeroso che ne ha una
            x["copertina"] = cop["macro"].get(x["nome"]) or next(
                (f["copertina"] for f in famiglie if x["nome"] in f["macro"] and f["copertina"]), None)
        return {"copertine_categorie": cop["categorie"], "catalogo": catalogo, "totale": totale, "totale_p": totale_p, "senza_famiglia": senza, "senza_famiglia_p": senza_p,
                "famiglie": famiglie, "proposte": proposte, "madri": madri, "madri_p": madri_p, "macro": macro,
                "riscritture": motore.riscritture()}

    return con_cursore(esegui)


def suggerisci(q, catalogo=""):
    """Per il menu che si apre mentre si scrive: le famiglie e gli articoli piu' pertinenti (l'ultima parola puo' essere a
    meta': «valvola a sf»), e come e' stata capita la frase."""
    if not (q or "").strip() or not motore_attivo():
        return {"pronto": motore.INDICE.pronto, "famiglie": [], "articoli": [], "capito": [], "totale": 0}
    r = motore.cerca(q, finale=True)
    ix = r["ix"]
    docs = [(d, s) for d, s in r["docs"] if not catalogo or ix.docs[d][3] == catalogo]
    fam = motore.famiglie_di(r, 6, catalogo)
    primi = [ix.docs[d][0] for d, _ in docs[:6]]

    def esegui(cur):
        cur.execute("SELECT m.codice, m.cod_fornitore, m.nomev1, m.catalogo, f.nome FROM materiale m LEFT JOIN famiglia f "
                    "ON f.id = m.famiglia_id WHERE m.codice = ANY(%s)", (primi,))
        per = {c: {"codice": c, "cod": forn, "nome": nome, "catalogo": cat, "famiglia": fn} for c, forn, nome, cat, fn in cur.fetchall()}
        return [per[c] for c in primi if c in per]
    return {"pronto": True, "famiglie": fam, "articoli": con_cursore(esegui), "capito": r["condizioni"], "tolte": r["tolte"],
            "totale": len(docs), "codice": r["codice"], "forse": r.get("forse", "")}


# un numero scritto da solo («canotto 90») non e' una temperatura, un peso, una confezione...; con piu' attributi che lo
# hanno vince quello con piu' articoli, con questi pesi (le misure prima; per le parole colore, finitura, materiale).
# Pressione, PN e temperatura valgono solo con l'unita' scritta («16 bar», «PN16», «90 °C»: passo 2 del piano della
# ricerca, 2026-12-08: «tee 16» diventava 16 bar); la filettatura mai (il «1» di «EN 10226-1» prendeva «gomito 1»).
_NUMERO_NO = {"temperatura", "peso", "confezione", "validita_ricambio", "ean", "fluidi", "normativa", "compatibilita", "tipo_base",
              "pressione", "pn", "filettatura"}
# «misure» (le misure di ogni uscita, ricavate dai nomi: passo 5) vale come il Ø: «tee 20x16x20» prende quello dei due che
# ha piu' articoli (nei tee a pressare 10 con le misure ricavate, 5 con il Ø del catalogo)
_PESO_NUMERO = {"diametro": 3, "dn": 3, "misure": 3, "attacco": 2, "dimensioni": 1.5, "lunghezza": 1.5, "altezza": 1.2}
# dati ricavati (passo 5): «multistrato» = il tubo su cui va il raccordo, «uguale» / «ridotto» = la forma; a pari articoli
# vince il materiale del pezzo («raccordo rame» = in rame), il gruppo del materiale serve solo per i filtri
_PESO_PAROLA = {"colore": 3, "finitura": 3, "materiale": 3, "tipo_base": 2, "compatibilita": 0.7, "guarnizione": 0.5,
                "validita_ricambio": 0.3, "tubo": 2, "forma": 2, "materiale_gruppo": 1}
_RX_NUM_SOLO = re.compile(r"(?<![\w.,/])(\d+(?:[.,]\d+)?)(?![\d/]|[.,]\d)")
# l'altra lettura di un numero da solo che vale solo con l'unita': come scriverlo per sceglierla
_CON_UNITA = {"pressione": "{} bar", "pn": "PN{}", "temperatura": "{} °C"}
# i numeri di un valore, in ordine («20 x 16 x 20 mm» -> 20, 16, 20), senza le frazioni dei pollici
_RX_NUM_VALORE = re.compile(r"(?<![\d/.,])(\d+(?:[.,]\d+)?)(?![\d/]|[.,]\d)")
# piu' misure scritte insieme: «16x16x16», «20 x 16», «16*16*16», «80×80»; e lo stesso numero ripetuto, «16 16 16»
_RX_GRUPPO = re.compile(r"(?<![\w.,/])(\d+(?:[.,]\d+)?(?:\s*[x*×]\s*\d+(?:[.,]\d+)?)+)(?![\w/]|[.,]\d)")
_RX_UGUALI = re.compile(r"(?<![\w.,/])(\d+(?:[.,]\d+)?)(?:\s+\1(?![\w.,/]))+")
_RX_ANGOLO = re.compile(r"(?<![\d.,/])(\d{1,3})\s*°")
_ANGOLO_MAX = 180
# le caselle (slot) dei dati principali di un tipo (passo 2 del piano della ricerca, 2026-12-08; passo 6, 2026-12-09).
# Per le madri piu' cercate le caselle sono fisse (lo «stampino», _STAMPINI): la casella delle USCITE = le misure del pezzo
# (Ø, attacco o DN, in una casella sola con tante celle quante sono le sue misure: tee 3, riduzione e manicotto 2, curva 1),
# l'angolo, il tubo su cui va il raccordo (dato ricavato dai nomi, deriva.py). Per gli altri tipi si calcolano dalle tendine
# dei prodotti (web/prodotti.py) tra le chiavi di _SLOT_CHIAVI. «angolo» e' un dato ricavato dai nomi (deriva.py, passo 5);
# senza lo strato derivato si legge dai nomi («90°») come prima.
_SLOT_CHIAVI = ["diametro", "dn", "attacco", "dimensioni", "lunghezza", "altezza", "spessore", "interasse", "n_derivazioni",
                "vie", "maschio_femmina", "volume_acqua"]
_STAMPINI = {"Tee": [("uscite", 3), "tubo"], "Riduzione": [("uscite", 2), "tubo"], "Manicotto": [("uscite", 2), "tubo"],
             "Curva / Gomito": [("uscite", 1), "angolo", "tubo"], "Valvola a sfera": ["attacco", "maschio_femmina"]}
_UGUALE = {"Tee", "Manicotto"}          # un numero solo propone il pezzo uguale («tee 16» -> 16 · 16 · 16, celle tratteggiate)
_USCITE = ("diametro", "attacco", "dn", "misure")    # i dati che riempiono la casella delle uscite (in quest'ordine nei filtri)
_COPERTURA = 0.5                        # P2: una casella vuota si mostra se almeno meta' degli articoli del tipo ha il dato
_DOMANDA = {"uscite": "Che misura?", "diametro": "Che Ø?", "attacco": "Che attacco?", "dn": "Che DN?", "angolo": "Che angolo?",
            "tubo": "Per che tubo?", "maschio_femmina": "Maschio o femmina?", "lunghezza": "Che lunghezza?",
            "altezza": "Che altezza?", "spessore": "Che spessore?", "interasse": "Che interasse?", "dimensioni": "Che misure?",
            "n_derivazioni": "Quante derivazioni?", "vie": "Quante vie?", "volume_acqua": "Che capacità?"}
# P1: «lunghezza 20», «l.20», «h 50», «sp. 2»: il numero e' quel dato (senza unita' = mm, come i cataloghi; «50 m» = metri).
# Cosi' si scrive anche l'altra lettura di un numero («tubo 16» = Ø16, «o lunghezza 16»).
_RX_DATO = re.compile(r"(?<![\w.,/])(lunghezza|lungo|lunga|lungh\.|lung\.|l\.|altezza|alto|alta|h\.?|spessore|sp\.?)\s*"
                      r"(\d+(?:[.,]\d+)?)\s*(mm|cm|m)?(?![\w/]|[.,]\d)")
_DATO = {"lunghezza": "lunghezza", "lungo": "lunghezza", "lunga": "lunghezza", "lungh.": "lunghezza", "lung.": "lunghezza",
         "l.": "lunghezza", "altezza": "altezza", "alto": "altezza", "alta": "altezza", "h": "altezza", "h.": "altezza",
         "spessore": "spessore", "sp": "spessore", "sp.": "spessore"}
_ORDINE_PREF = {"p": 0, "d": 1, "mm": 2, "dn": 3, "m": 4, "g": 5, "sx": 9}
_CACHE_FT = {}                              # (ids, catalogo) -> (firma, dati letti dal database)
_LOCK_FT = threading.Lock()


def _numeri(v):
    return [float(n.replace(",", ".")) for n in _RX_NUM_VALORE.findall(motore.normalizza(v))]


_RX_USCITA_MM = re.compile(r"^(?:Ø|DN)(\d+(?:,\d+)?)(?: [MF])?$")


def _uscite_mm(v):
    """Le uscite di un valore di «misure» (deriva.py: «Ø20 · Ø16 M · DN20 · 1/2" F»): il numero di quelle in mm (Ø, DN),
    None per le altre (pollici, filetti M)."""
    out = []
    for parte in v.split(" · "):
        m = _RX_USCITA_MM.match(parte.strip())
        out.append(float(m[1].replace(",", ".")) if m else None)
    return out


_RX_POLL_VAL = re.compile(r'(\d+(?:\.\d+/\d+|/\d+)?)"')
_RX_CAMPO = re.compile(r"\d\s*(?:÷|-)\s*\d")


def _uscite_valore(k, v):
    """Le uscite di un valore di Ø, attacco, DN o delle misure ricavate (deriva.py), in ordine, come gettoni: ("mm", 20.0),
    ("dn", 20.0), ("p", "1/2"), ("M", 10.0). [] se il valore non si legge (campi «117÷147», testi): «20 x 16 x 20 mm» ->
    Ø20, Ø16, Ø20; «Ø28 · 1/2" F · Ø28» -> Ø28, 1/2", Ø28; «3/4" M x 1/2" F» -> 3/4", 1/2"."""
    if k == "misure":
        out = []
        for parte in v.split(" · "):
            parte = parte.strip()
            m = re.match(r"(Ø|DN\s*|M)(\d+(?:,\d+)?)", parte)
            if m:
                out.append(({"Ø": "mm", "M": "M"}.get(m[1], "dn"), float(m[2].replace(",", "."))))
                continue
            m = _RX_POLL_VAL.match(parte)
            if not m:
                return []
            out.append(("p", m[1]))
        return out
    if _RX_CAMPO.search(v):
        return []
    if k == "diametro":
        if '"' in v:
            return []
        f = 10 if re.search(r"\bcm\b", v) else 1
        return [("mm", n * f) for n in _numeri(v.split("(")[0])]
    if k == "attacco":
        ps = _RX_POLL_VAL.findall(v)
        if ps:
            return [("p", x) for x in ps]
        return [("M", float(x.replace(",", "."))) for x in re.findall(r"\bM(\d+(?:[.,]\d+)?)", v)]
    if k == "dn":
        return [("dn", float(x)) for x in re.findall(r"(?<![\d/.])(\d+)(?![\d/\".,])", v)]
    return []


def _uscite_combaciano(frase, art):
    """Le misure scritte (frase = [set di gettoni], in ordine) vanno con le uscite dell'articolo (art = [gettone])?
    Tutte uguali («16 16 16», «16x16x16»): ogni uscita e' quella misura (anche l'articolo che scrive una misura sola, «Ø16»);
    due misure diverse («20 16», «3/4 1/2»): le uscite sono quelle due, in qualunque ordine, e ci sono tutte e due (i
    cataloghi scrivono le riduzioni grande x piccola o al contrario); tre o piu': le uscite in quell'ordine (20 · 16 · 20 non
    e' 20 · 20 · 16: l'altra lettura si propone a parte)."""
    if not art:
        return False
    comune = set.intersection(*frase)
    if comune:
        return all(g in comune for g in art)
    if len(frase) == 2:
        a, b = frase
        return len(art) >= 2 and all(g in a or g in b for g in art) and any(g in a for g in art) and any(g in b for g in art)
    return len(art) == len(frase) and all(g in f for g, f in zip(art, frase))


def _fmt(x):
    return ("%g" % x).replace(".", ",")


def _num_pollice(s):
    """«1.1/4» -> 1.25, «1/2» -> 0.5, «2» -> 2 (per ordinare)."""
    try:
        if "." in s:
            a, b = s.split(".", 1)
            return float(a) + _num_pollice(b)
        if "/" in s:
            a, b = s.split("/", 1)
            return float(a) / float(b)
        return float(s)
    except (ValueError, ZeroDivisionError):
        return 99.0


def _chiave_gettone(g):
    return ({"mm": 0, "dn": 1, "p": 2, "M": 3}.get(g[0], 4), _num_pollice(g[1]) if g[0] == "p" else g[1])


def _etichetta_gettone(g, corta=False):
    """«Ø20», «DN20», «1/2"», «M10»; corta: «20» per il Ø (dentro la casella, che dice gia' «Ø»). Scritta cosi' la misura
    si rilegge uguale nella frase."""
    if g[0] == "p":
        return g[1] + '"'
    return {"mm": "" if corta else "Ø", "dn": "DN", "M": "M"}.get(g[0], "") + _fmt(g[1])


def _testo_uscite(u):
    """Come scrivere nella frase le uscite di un articolo: «20x16x20», «16», «3/4" x 1/2"», «28 x 1/2" x 28»."""
    t = [_etichetta_gettone(g, corta=True) for g in u]
    if len(t) == 1:
        return t[0]
    return "x".join(t) if all(g[0] == "mm" for g in u) else " x ".join(t)


def _testo_valore(k, v):
    """Come scrivere nella frase il valore di una casella perche' la pagina lo rilegga uguale («90°» -> «90», «16 x 16 x 16
    mm» -> «16x16x16», lunghezza «50 m» -> «lunghezza 50 m»)."""
    if k == "angolo":
        return v.rstrip("°")
    if k in ("diametro", "dimensioni") and re.fullmatch(r"[\d.,]+( x [\d.,]+)* mm", v):
        return v[:-3].replace(" x ", "x")
    if k in ("lunghezza", "altezza", "spessore"):
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(mm|cm|m)", v)
        if m:
            return k + " " + m[1] + " " + m[2]
    return v


def _stampino(ids, madre, tend, var):
    """Le caselle del primo tipo di `ids` (i tipi della stessa madre hanno le stesse): a mano (_STAMPINI) o dalle tendine
    dei prodotti. -> (gruppo, [{"chiave", "celle", "uguale"}])."""
    m0 = madre.get(ids[0], ("", ""))
    gruppo = [i for i in ids if m0[0] and madre.get(i, ("", ""))[0] == m0[0]] or ids[:1]
    nome = next((n for n in m0 if n in _STAMPINI), "")
    if nome:
        return gruppo, [{"chiave": s[0], "celle": s[1], "uguale": nome in _UGUALE} if isinstance(s, tuple)
                        else {"chiave": s, "celle": 1, "uguale": False} for s in _STAMPINI[nome]]
    conta, nvar = {}, sum(var.get(i, 0) for i in gruppo)
    for i in gruppo:
        for k, n in tend.get(i, {}).items():
            if k in _SLOT_CHIAVI:
                conta[k] = conta.get(k, 0) + n
    scelte = [k for k, n in sorted(conta.items(), key=lambda x: -x[1]) if n >= max(1, 0.15 * nvar)][:3]
    if "maschio_femmina" in scelte and "attacco" not in scelte:
        scelte.remove("maschio_femmina")
    return gruppo, [{"chiave": k, "celle": 1, "uguale": False} for k in sorted(scelte, key=_SLOT_CHIAVI.index)]


def _casella_di(k, ha):
    """La casella che un dato letto con la chiave `k` riempie, tra le caselle `ha` del tipo (se nessuna: la chiave)."""
    if "uscite" in ha and k in _USCITE:
        return "uscite"
    if "tubo" in ha and k in ("tubo", "tubo_misura"):
        return "tubo"
    if k == "misure" and "diametro" in ha:          # le misure delle uscite vanno nella casella del Ø
        return "diametro"
    return k


def _dati_filtri_tipo(ids, catalogo):
    """Articoli, attributi e tendine dei tipi `ids`: dalla memoria se il database non e' cambiato (firma_liste), cosi'
    mentre si scrive «tee 1», «tee 16», «tee 16 a» il database si legge una volta sola."""
    chiave = (tuple(ids), catalogo)
    firma = firma_liste()[0]
    with _LOCK_FT:
        x = _CACHE_FT.get(chiave)
        if x and x[0] == firma:
            return x[1]

    def esegui(cur):
        incerto = (" OR m.codice = ANY(%s::text[])") if ha_tipo_incerto() else ""
        anche = []
        if incerto:
            cur.execute("SELECT codice, famiglia_id FROM tipo_incerto WHERE famiglia_id = ANY(%s) AND NOT principale", (ids,))
            anche = cur.fetchall()
        p = [ids] + ([elenco_sql({c for c, _ in anche})] if incerto else [])
        cur.execute("SELECT m.codice, m.catalogo, coalesce(m.marca, ''), m.famiglia_id, coalesce(m.nomev1, ''), "
                    "coalesce(m.nomev2, '') FROM materiale m WHERE (m.famiglia_id = ANY(%s)" + incerto + ")" +
                    (" AND m.catalogo = %s" if catalogo else ""), p + ([catalogo] if catalogo else []))
        art = {c: (cat, marca, fid, nome, n2) for c, cat, marca, fid, nome, n2 in cur.fetchall()}
        fam_di = {c: {v[2]} for c, v in art.items()}
        for c, fid in anche:
            if c in fam_di:
                fam_di[c].add(fid)
        cur.execute("SELECT codice, chiave, valore, valore_num FROM " + ta() + " WHERE codice = ANY(%s::text[]) "
                    "AND chiave <> 'ean'", (elenco_sql(art),))
        attr = {}
        for c, k, v, num in cur.fetchall():
            attr.setdefault(c, []).append((k, v, num))
        madre = {}
        if ha_madre():
            cur.execute("SELECT id, coalesce(madre, ''), nome FROM famiglia WHERE id = ANY(%s)", (ids,))
            madre = {i: (m, n) for i, m, n in cur.fetchall()}
        return art, fam_di, attr, madre

    art, fam_di, attr, madre = con_cursore(esegui)
    # tendine: per ogni tipo, in quanti prodotti (stesso catalogo e nomeV2) ogni attributo e' una tendina
    tend, var = {}, {}
    for fid in ids:
        per = {}
        for c, fs in fam_di.items():
            if fid in fs:
                cat, _, _, _, n2 = art[c]
                per.setdefault(prodotti.chiave(cat, n2, c), []).append(c)
        t = {}
        for cods in per.values():
            if len(cods) < 2:
                continue
            for k in prodotti.assi([(c, "", {k: v for k, v, _ in attr.get(c, ())}) for c in cods]):
                t[k] = t.get(k, 0) + 1
        tend[fid] = t
        var[fid] = sum(1 for cods in per.values() if len(cods) > 1)
    dati = (art, fam_di, attr, madre, tend, var)
    with _LOCK_FT:
        if len(_CACHE_FT) > 64:
            _CACHE_FT.clear()
        _CACHE_FT[chiave] = (firma, dati)
    return dati


def filtri_tipo(famiglie, testo, catalogo=""):
    """Ricerca per categoria (2026-12-07, richiesta dell'utente): le parole scritte DOPO il nome del tipo («canotto da 90
    geberit») diventano filtri della pagina del tipo. Per ogni tipo in `famiglie` (id) si guarda negli articoli del tipo
    quale attributo ha quel valore: un numero da solo («90») vale per ogni attributo che lo scrive come numero intero o lo
    comprende in un campo («25-30 mm»), una misura («1/2», «dn 50», «ff») per gli attributi con la stessa misura (come la
    legge web/motore.py), una parola («cromato», «ottone») per i valori che hanno una parola che comincia cosi'; il nome di
    un catalogo («geberit») restringe al catalogo. Se piu' attributi hanno il valore vince quello con piu' articoli, e per
    un numero da solo quello che e' una TENDINA dei prodotti del tipo (la misura che si sceglie) e la prima casella vuota;
    a pari articoli il dato del catalogo prima di quello ricavato dai nomi.
    Una parola che nessun attributo ha ma che e' scritta nei nomi («sfera») restringe per nome e torna in "testo" (la
    pagina del tipo la mette nella sua ricerca). Le misure valgono anche con le equivalenti (DN15 = 1/2").
    Numeri (passo 2 del piano della ricerca, 2026-12-08): pressione, PN e temperatura solo con l'unita' («tee 16» = Ø16,
    «16 bar» c'e' come altra lettura); un numero fino a 180 che nei nomi del tipo e' scritto come angolo («curva 90» ->
    «90°») e' l'angolo se gli articoli con l'angolo sono piu' di quelli con l'attributo; «16x16x16», «16*16*16», «16 16 16»
    = i valori con tutti i numeri 16; «20x16x20», «80x80» = i valori con quei numeri in quell'ordine (anche in mm se scritti
    in cm); se non c'e', i numeri sotto 6 in fondo sono lo spessore del tubo («tee 20x2» = 20); «1 3/4» e' 1" e 3/4" se
    1.3/4" non c'e' in nessun tipo.
    Caselle (passo 6, 2026-12-09): nei tipi con piu' uscite (tee, riduzione, manicotto: _STAMPINI) le misure scritte una
    dopo l'altra sono le USCITE del pezzo: «tee 20 16 20» = 20 · 16 · 20 in quell'ordine (l'altro ordine, «o 20 20 16», e'
    un'altra lettura), «riduzione 20 16» = 20 e 16 in qualunque ordine, «tee 16 16 16» = tutte 16; se nessun articolo le
    ha, si leggono una per una come prima. «lunghezza 20», «l.20», «h 50», «sp 2» = quel dato (P1). Le caselle sono quelle
    del primo tipo con articoli (la «guida»: P4), riempite come le ha lette lui; ogni casella ha i valori che esistono con le
    ALTRE parole della frase, la domanda (la prima vuota e' quella accesa sulla pagina) e, per il tee con un numero solo, la
    proposta del tee uguale (celle tratteggiate). Una casella vuota si mostra solo se almeno meta' degli articoli del tipo ha
    quel dato (P2); un filtro che toglie molti articoli senza il dato lo dice in "senza" (la scheda: «148 senza lunghezza»).
    -> {"per": {id: {"filtri": [{chiave, valori, testo, testi}], "testo", "catalogo", "n", "totale", "mancano",
                     "senza": [{chiave, n}]}},
        "parole": [{testo, scritta, occ, capita, chiave, marca, misura, altre: [{chiave, testo, n}], casella}],
        "slot": [{chiave, etichetta, valore, scritta, occ, prima, dopo, letta, n_celle, celle: [{v, proposta}], proposta,
                  domanda, valori: [{v, testo, n, pref}]}],
        "guida": id del tipo che da' le caselle}
    scritta = le parole della frase lette in quella casella (minuscole, come motore.normalizza), occ = quante volte la
    stessa scritta compare prima nella frase: la pagina cambia o toglie proprio quelle; prima / dopo = le altre parole
    scritte insieme («1/2 ff»: cambiando l'attacco, femmina/femmina resta)."""
    ids = list(dict.fromkeys(int(x) for x in famiglie if str(x).lstrip("-").isdigit()))[:40]
    if not ids:
        return {"per": {}, "parole": [], "slot": [], "guida": None}
    art, fam_di, attr, madre, tend, var = _dati_filtri_tipo(ids, catalogo)
    cache_g, cache_u, nomi = {}, {}, {}

    def gettoni(k, v, num):
        g = cache_g.get((k, v))
        if g is None:
            g = set(motore._gettoni_attributo(k, v, num))
            for _, alt in motore.misure(v)[1]:
                g |= alt
            cache_g[(k, v)] = g
        return g

    def uscite_di(k, v):
        u = cache_u.get((k, v))
        if u is None:
            u = cache_u[(k, v)] = _uscite_valore(k, v)
        return u

    def uscite_art(c):
        """Le uscite di un articolo: dalle misure ricavate dai nomi (deriva.py) se ci sono, se no dal Ø, dall'attacco, dal DN."""
        per_k = {}
        for k, v, _ in attr.get(c, ()):
            if k in _USCITE and k not in per_k:
                u = uscite_di(k, v)
                if u:
                    per_k[k] = u
        return next((per_k[k] for k in ("misure", "diametro", "attacco", "dn") if k in per_k), [])

    def nome_di(c):                         # codice -> (nome normalizzato, gettoni delle misure, angoli)
        if c not in nomi:
            n = motore.normalizza(art[c][3])
            nomi[c] = (n, set().union(set(), *[alt for _, alt in motore.misure(n)[1]]),
                       {float(a) for a in _RX_ANGOLO.findall(n) if int(a) <= _ANGOLO_MAX})
        return nomi[c]

    # le parole della frase: prima le misure (come le legge il motore, una per genere: «1/2 ff» = 1/2" e femmina/femmina),
    # poi i gruppi di numeri, i numeri da soli e le parole; ognuna col suo posto nella frase (inizio, fine)
    testo = motore.correggi_chiavi(testo, motore.INDICE)[0] if (testo or "").strip() else ""
    tn = motore.normalizza(testo)
    presi = []

    def dove(scritta):
        """(inizio, fine) della parola nella frase, la prima volta non ancora presa da un'altra parola (cosi' i due 20 di
        «20 16 20» hanno due posti); (999, 999) se non si trova."""
        s = motore.normalizza(scritta).strip()
        for t in dict.fromkeys((s, s.strip('"'))):
            if not t:
                continue
            sx = r"(?<![\d/])(?<!\d[.,])" if t[0].isdigit() else r"(?<!\w)" if t[0].isalnum() else ""
            dx = r"(?![\d/]|[.,]\d)" if t[-1].isdigit() else r"(?!\w)" if t[-1].isalnum() else ""
            for m in re.finditer(sx + re.escape(t) + dx, tn):
                if not any(a < m.end() and m.start() < b for a, b in presi):
                    presi.append((m.start(), m.end()))
                    return (m.start(), m.end())
        return (999, 999)

    pezzi = []
    for m in list(_RX_DATO.finditer(tn)):              # «lunghezza 20», «l.20», «h 50»: il numero e' quel dato (P1)
        x = float(m[2].replace(",", "."))
        pezzi.append(("dato", m[0].strip(), (_DATO[m[1]], x * {"cm": 10, "m": 1000}.get(m[3] or "", 1), None if m[3] else x),
                      {"span": dove(m[0])}))
    if pezzi:
        testo = _RX_DATO.sub(" ", tn)
    resto, trovate = motore.misure(testo, domanda=True)
    # «1 3/4»: il motore lo legge 1.3/4"; sono due misure (1" e 3/4"; dopo «16x2» il 2 e' del tubo) se nei tipi gli articoli
    # con 1" e 3/4" nello stesso valore sono piu' di quelli con 1.3/4" («manicotto ridotto 1 3/4»: 1 con 2" x 1.3/4")
    misti = [(s, alt) for s, alt in trovate if any(re.fullmatch(r"p:\d+\.\d+/\d+", g) for g in alt)]
    if misti:
        nuovo = testo
        for s, alt in misti:
            m = re.fullmatch(r"(\d+)[\s.]+(\d+/\d+)\s*(.*)", s.strip())
            if not m:
                continue
            i = nuovo.find(s)
            dopo_x = i > 0 and re.search(r"\d\s*[x*×]\s*$", nuovo[:i])
            misto, due = set(), set()
            for c in art:
                for k, v, num in attr.get(c, ()):
                    g = gettoni(k, v, num)
                    if alt & g:
                        misto.add(c)
                    elif "p:" + m[1] in g and "p:" + m[2] in g:
                        due.add(c)
                if alt & nome_di(c)[1]:
                    misto.add(c)
            if not dopo_x and misto and len(misto) >= len(due):
                continue
            prima = m[1] + ("" if dopo_x or int(m[1]) > 6 else '"')
            # dopo «16x» non « x »: «2 x 1/2"» il motore lo legge 2" x 1/2"
            nuovo = nuovo[:i] + prima + (" ; " if dopo_x else " x ") + m[2] + '"' + (" " + m[3] if m[3] else "") + nuovo[i + len(s):]
        if nuovo != testo:
            testo = nuovo
            resto, trovate = motore.misure(testo, domanda=True)
    for scritta, alt in trovate:
        span = dove(scritta)                            # le misure della stessa scritta («1/2 ff») hanno lo stesso posto
        gruppi = {}
        for g in alt:
            gruppi.setdefault(g.partition(":")[0], set()).add(g)
        # stesso posto («1/2 ff»): prima la misura, poi maschio/femmina (sempre nello stesso ordine: l'ordine di un set
        # cambia da un avvio all'altro)
        for pref, gs in sorted(gruppi.items(), key=lambda x: (_ORDINE_PREF.get(x[0], 8), x[0])):
            # scritta come la scrivono i cataloghi («mezzo pollice» -> 1/2", «ff» -> femmina/femmina)
            t = motore._etichetta_misura(max(gs, key=lambda g: len(g.partition(":")[2])))
            pezzi.append(("misura", t, gs | {g for g, _ in motore._equivalenti(gs)}, {"span": span, "g": gs}))

    def gruppo_di(scritta, nums):
        """Le letture di piu' numeri scritti insieme, nell'ordine in cui si provano."""
        if len(set(nums)) == 1:
            return ("gruppo", scritta, [("uguali", nums[0])])
        letture = [("sequenza", tuple(nums))]
        corti = list(nums)
        while len(corti) > 1 and corti[-1] < 6:      # «20x2», «16x2,25»: lo spessore del tubo
            corti.pop()
        if len(corti) == 1:
            letture.append(("numero", corti[0]))
        return ("gruppo", scritta, letture)

    for m in list(_RX_GRUPPO.finditer(resto))[::-1]:
        nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", m[1])]
        pezzi.append(gruppo_di(re.sub(r"\s*[*×]\s*", "x", re.sub(r"\s+", "", m[1])), nums) + ({"span": dove(m[1]), "nums": nums},))
        resto = resto[:m.start()] + " § " + resto[m.end():]
    for m in list(_RX_UGUALI.finditer(resto))[::-1]:
        x, n = float(m[1].replace(",", ".")), len(m[0].split())
        pezzi.append(gruppo_di("x".join([m[1]] * n), [x] * n) + ({"span": dove(m[0]), "nums": [x] * n},))
        resto = resto[:m.start()] + " § " + resto[m.end():]
    for w in re.findall(r"[\w./,\"'-]+", resto):
        w = w.strip(".,-'")
        if not w or w == "§" or w in motore.STOP or w in ("x", "per"):
            continue
        if _RX_NUM_SOLO.fullmatch(w) and len(w) <= 15:     # un numero lunghissimo non e' una misura (float() da' inf)
            pezzi.append(("numero", w, float(w.replace(",", ".")), {"span": dove(w)}))
        elif len(w) >= 2:
            pezzi.append(("parola", w, motore.radice(w) if re.fullmatch(r"\w+", w) else w, {"span": dove(w)}))
    pezzi.sort(key=lambda p: p[3]["span"])

    def uscita_di(p):
        """Le misure di un pezzo della frase come uscita di un raccordo ({gettoni}), None se non e' una misura."""
        if p[0] == "numero":
            g = {("mm", p[2]), ("dn", p[2])}
            if p[2] == int(p[2]) and 1 <= p[2] <= 4:     # «riduzione 2 1»: anche 2" x 1"
                g.add(("p", "%d" % p[2]))
            return g
        if p[0] != "misura":
            return None
        g = set()
        for t in p[3]["g"]:
            pref, _, v = t.partition(":")
            if pref == "p":
                g.add(("p", v))
            elif pref in ("d", "mm", "dn", "m"):
                try:
                    g.add(({"d": "mm", "m": "M"}.get(pref, pref), float(v.replace(",", "."))))
                except ValueError:
                    pass
        return g or None

    def cella(qs, g, k=""):
        """Il testo di una cella della casella delle uscite: il numero scritto, «1/2"», «DN50» (come la chiave letta)."""
        ordine = {"attacco": ("p", "M", "mm", "dn"), "dn": ("dn", "mm", "p", "M")}.get(k, ("mm", "dn", "p", "M"))
        if k not in ("attacco", "dn"):
            for q in qs:
                if q[0] == "numero":
                    return _fmt(q[2])
        for t in ordine:
            v = sorted(x for kk, x in g if kk == t)
            if v:
                return _etichetta_gettone((t, v[0]), corta=True)
        return qs[0][1]

    def unisci(lista):
        """I pezzi della frase per un tipo con piu' uscite (tee, riduzione, manicotto): le misure scritte una dopo l'altra
        («20 16 20», «3/4 1/2», «dn 50 dn 40») diventano un pezzo solo, le «uscite»; i gruppi «20x16x20» anche (non «20x2»,
        «16x2,25»: tubo), con i numeri vicini («20 20 16»: il «20 20» letto come gruppo + 16 = 20 · 20 · 16). Se nessun
        articolo ha quelle uscite si leggono una per una («parti»)."""
        def gruppo_uscite(q):
            nums = q[3].get("nums") or []
            return q[0] == "gruppo" and len(nums) >= 2 and min(nums) >= 6

        out, i = [], 0
        while i < len(lista):
            p = lista[i]
            posti, j = [], i                    # posti: [posto, [pezzi], gettoni, chiuso]
            while j < len(lista):
                q = lista[j]
                sp = q[3]["span"]
                attaccato = not posti or (sp[0] < 999 and re.fullmatch(r"[\s x*×]*", tn[posti[-1][0][1]:sp[0]]))
                if gruppo_uscite(q):            # «20x16x20», «20 20»: un posto per numero
                    if not attaccato:
                        break
                    posti += [[sp, [q], {("mm", x), ("dn", x)}, True] for x in q[3]["nums"]]
                    j += 1
                    continue
                g = uscita_di(q)
                if g is None:
                    break
                if posti and sp == posti[-1][0] and not posti[-1][3]:   # stessa scritta («16mm»: Ø16 e 16 mm)
                    posti[-1][1].append(q)
                    posti[-1][2].update(g)
                elif not attaccato:
                    break
                else:
                    posti.append([sp, [q], set(g), False])
                j += 1
            if len(posti) >= 2 and posti[0][0][0] < 999:
                s, e = posti[0][0][0], posti[-1][0][1]
                parti = list({id(q): q for _, qs, _, _ in posti for q in qs}.values())
                out.append(("uscite", tn[s:e].strip(), {"tok": [g for _, _, g, _ in posti], "parti": parti,
                                                        "posti": [(qs, g) for _, qs, g, _ in posti],
                                                        "celle": [cella(qs, g) for _, qs, g, _ in posti]}, {"span": (s, e)}))
                i = j
            else:
                out.append(p)
                i += 1
        return out
    uniti = unisci(pezzi)

    def combacia(tipo, x, k, v, num):
        if tipo == "uscite":
            return k in _USCITE and _uscite_combaciano(x, uscite_di(k, v))
        if tipo == "dato":                      # «lunghezza 20»: il dato (in mm), o il numero scritto se senza unita'
            kk, in_mm, scritto = x
            if k != kk:
                return False
            if num is not None and abs(float(num) - in_mm) < 1e-6:
                return True
            return scritto is not None and any(abs(n - scritto) < 1e-9 for n in _numeri(v))
        if k == "misure":
            # le misure di ogni uscita (deriva.py, passo 5) servono per i numeri scritti da soli o insieme («tee 20x16x20»,
            # «tee ridotto 20 16») e solo per le uscite in mm («Ø20», «DN20»). Una misura col segno («gomito 1/2», «Ø20») o
            # un numero che e' un pollice («gomito 1» = 1") restano all'attacco o al Ø del catalogo: «1" F · 1/2" F» non e'
            # un gomito da 1/2" (prima della correzione «gomito 1 zincato» filtrava le misure delle uscite)
            if tipo not in ("numero", "uguali", "sequenza"):
                return False
            ns = _uscite_mm(v)
            if tipo == "numero":
                return any(n is not None and abs(n - x) < 1e-9 for n in ns)
            if not ns or None in ns:           # «Ø22 · 1/2" F · Ø22» non e' una sequenza di numeri
                return False
            if tipo == "uguali":
                return all(abs(n - x) < 1e-9 for n in ns)
            return len(ns) == len(x) and all(abs(a - b) < 1e-9 for a, b in zip(ns, x))
        if tipo == "misura":
            g = gettoni(k, v, num)
            due = {y for y in x if y.startswith("sx:") and len(y) == 5}
            if due:                             # «ff»: femmina/femmina (o «femmina» scritta una volta), non femmina/maschio
                sx = {y for y in g if y.startswith("sx:")}
                return bool(due & sx) or (len(sx) == 1 and next(iter(sx))[3] in next(iter(due))[3:] and
                                          len(set(next(iter(due))[3:])) == 1)
            return bool(x & g)
        if tipo in ("numero", "uguali", "sequenza"):
            if k in _NUMERO_NO:
                return False
            if k == "angolo":                   # l'angolo ricavato dal nome (deriva.py): i gradi, «87°30'» = 87,5
                return tipo == "numero" and num is not None and abs(float(num) - x) < 1e-9
            if tipo == "uguali":
                ns = _numeri(v)
                return bool(ns) and (all(abs(n - x) < 1e-9 for n in ns) or
                                     ("mm" in v and all(abs(n - 10 * x) < 1e-9 for n in ns)))
            if tipo == "sequenza":
                ns = _numeri(v)
                return len(ns) == len(x) and (all(abs(a - b) < 1e-9 for a, b in zip(ns, x)) or
                                              ("mm" in v and all(abs(a - 10 * b) < 1e-9 for a, b in zip(ns, x))))
            if any(abs(float(n.replace(",", ".")) - x) < 1e-9 for n in _RX_NUM_SOLO.findall(motore.normalizza(v))):
                return True
            return any(lo <= x <= hi for pref, lo, hi in motore._intervalli_attributo(k, v) if pref in ("d", "mm"))
        if tipo == "angolo":
            return False
        if not re.fullmatch(r"\w+", x):        # «25/60», «2c/5u»: il testo intero dentro il valore
            return re.search(r"(?<![\w/])" + re.escape(x) + r"(?![\w/])", motore.normalizza(v)) is not None
        return any(t.startswith(x) for t in re.findall(r"[a-zø0-9]+", motore.normalizza(v)))

    def nel_nome(tipo, x, c):
        n, misurate, angoli = nome_di(c)
        if tipo == "uscite":                    # le uscite che nessun attributo ha si leggono una per una
            return False
        if tipo == "dato":                      # «lunghezza 50»: nel nome «50 m», «L.50 m» (non «Ø50»)
            kk, in_mm, scritto = x
            if kk != "lunghezza":
                return False
            for m in re.finditer(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(mm|cm|mt|metri|m)(?![\w/])", n):
                val = float(m[1].replace(",", "."))
                if abs(val * {"mm": 1, "cm": 10}.get(m[2], 1000) - in_mm) < 1e-6 or (scritto is not None and abs(val - scritto) < 1e-9):
                    return True
            return False
        if tipo == "misura":
            return bool(x & misurate)
        if tipo in ("numero", "uguali"):
            return any(abs(float(v.replace(",", ".")) - x) < 1e-9 for v in _RX_NUM_SOLO.findall(n))
        if tipo == "sequenza":
            return re.search(r"(?<![\d.,])" + r"\s*[x*×]\s*".join(
                re.escape(("%g" % a).replace(".", ",")) for a in x) + r"(?!\d)", n) is not None
        if tipo == "angolo":
            return x in angoli
        if not re.fullmatch(r"\w+", x):
            return re.search(r"(?<![\w/])" + re.escape(x) + r"(?![\w/])", n) is not None
        return any(t.startswith(x) for t in re.findall(r"[a-zø0-9]+", n))

    # nomi dei cataloghi e delle marche (parole di 3+ lettere) -> catalogo
    nomi_cat = {}
    for cat, marca, _, _, _ in art.values():
        for nome in {cat, marca}:
            for t in re.findall(r"[a-z0-9]+", motore.normalizza(nome)):
                if len(t) >= 3:
                    nomi_cat.setdefault(t, set()).add(cat)

    def marca_di(pezzo):
        if pezzo[0] != "parola" or len(pezzo[2]) < 3 or catalogo:
            return ""
        cats = set().union(*[v for t, v in nomi_cat.items() if t.startswith(pezzo[2])] or [set()])
        return next(iter(cats)) if len(cats) == 1 else ""

    def letture(pezzo):
        """(tipo, valore) da provare in ordine; un numero da solo fino a 180 puo' essere anche un angolo."""
        if pezzo[0] == "gruppo":
            return pezzo[2]
        if pezzo[0] == "uscite":
            return [("uscite", pezzo[2]["tok"])]
        if pezzo[0] == "numero" and pezzo[2] <= _ANGOLO_MAX and pezzo[2] == int(pezzo[2]):
            return [("numero", pezzo[2]), ("angolo", pezzo[2])]
        return [(pezzo[0], pezzo[2])]

    marche = {p[1]: marca_di(p) for p in pezzi}
    per, capite, chiavi, altre = {}, {}, {}, {}   # chiavi: testo -> {chiave scelta: quanti articoli}; altre: altre letture
    # registro[tipo]: gli articoli di partenza, i filtri messi (pezzo, prova), i pezzi senza articoli e come e' stato letto
    # ogni pezzo: servono per le caselle (i valori che esistono con le ALTRE parole della frase)
    registro = {}
    tutti = {c for c, fs in fam_di.items() if fs & set(ids)}
    cat_scelto = next((m for m in marche.values() if m), "")
    def solo_sx(pezzo):
        """«ff», «maschio femmina»: una misura fatta solo di maschio/femmina (non riempie la casella delle misure)."""
        return pezzo[0] == "misura" and bool(pezzo[3]["g"]) and all(g.startswith("sx:") for g in pezzo[3]["g"])

    def casella_pezzo(pezzo, k, ha):
        """La casella che riempie un pezzo della frase letto con la chiave `k` («ff» letto nell'attacco «1/2" F»: la
        casella maschio/femmina se il tipo ce l'ha, se no nessuna)."""
        if not k:
            return ""
        if solo_sx(pezzo):
            return "maschio_femmina" if "maschio_femmina" in ha else ""
        return _casella_di(k, ha)

    for fid in (ids if tn.strip() else []):
        spec = _stampino([fid], madre, tend, var)[1]
        ha = {s["chiave"] for s in spec}
        # le chiavi delle caselle nell'ordine in cui i numeri le riempiono; le misure ricavate dai nomi (deriva.py) no: un
        # numero va prima al Ø del catalogo, le misure vincono solo se hanno piu' articoli (vedi sotto)
        ordine_t = [k for s in spec for k in (("diametro", "attacco", "dn") if s["chiave"] == "uscite" else (s["chiave"],))]
        celle_t = next((s["celle"] for s in spec if s["chiave"] == "uscite"), 0)
        if cat_scelto:
            for t, m in marche.items():
                if m:
                    capite[t] = True
                    chiavi.setdefault(t, {})["catalogo"] = 1
        corr = {c for c, fs in fam_di.items() if fid in fs and (not cat_scelto or art[c][0] == cat_scelto)}
        rec = registro[fid] = {"corr0": set(corr), "appl": [], "manca": [], "lette": []}
        totale = sum(1 for fs in fam_di.values() if fid in fs)
        filtri, mancano, nel_testo, piene, senza = [], [], [], set(), []
        coda = list(uniti if celle_t >= 2 else pezzi)
        while coda:                             # ogni parola restringe gli articoli rimasti (la marca prima di tutto)
            pezzo = coda.pop(0)
            if marche.get(pezzo[1]):
                rec["lette"].append((pezzo, "catalogo"))
                continue
            scelta, usata = None, None          # (chiave, {valore: articoli}) o ("nome"/"angolo", articoli, testo)
            prove = letture(pezzo)
            # prima tutte le letture negli attributi, poi nei nomi («tee 20x2»: Ø20, anche se «20x2» e' scritto nei nomi)
            for tipo, x, solo_nome in [(t, x, False) for t, x in prove] + [(t, x, True) for t, x in prove]:
                conta = {}                      # chiave -> {valore: articoli}
                if solo_nome:
                    con_nome = {c for c in corr if nel_nome(tipo, x, c)}
                    if con_nome:                # nessun attributo, ma e' scritto nel nome: restringe per nome
                        scritto = ("x".join("%g" % a for a in x) if tipo == "sequenza" else
                                   _fmt(x[2] if x[2] is not None else x[1]) if tipo == "dato" else pezzo[1])
                        scelta, usata = ("nome", con_nome, scritto), (tipo, x)
                        break
                    continue
                if tipo != "angolo":
                    for c in corr:
                        for k, v, num in attr.get(c, ()):
                            if combacia(tipo, x, k, v, num):
                                conta.setdefault(k, {}).setdefault(v, set()).add(c)
                if tipo == "numero" and pezzo[0] == "numero" and x <= _ANGOLO_MAX:
                    ang = {c for c in corr if x in nome_di(c)[2]}
                    n_attr = max((len(set().union(*d.values())) for k, d in conta.items() if k != "angolo"), default=0)
                    if len(ang) > n_attr:       # «curva 90»: gli articoli a 90° sono piu' di quelli con Ø90
                        con_attr = set().union(*conta["angolo"].values()) if "angolo" in conta else set()
                        if ang <= con_attr:     # l'angolo ricavato (passo 5) li ha tutti: filtro «Angolo: 90°»
                            scelta = ("angolo", conta["angolo"])
                        else:                   # se no, come prima: «90°» cercato nei nomi
                            scelta, usata = ("angolo", ang, "%g°" % x), ("angolo", x)
                        break
                    conta.pop("angolo", None)   # l'angolo non vince: il numero e' una misura
                if conta:
                    n_k = {k: len(set().union(*d.values())) for k, d in conta.items()}
                    peso = _PESO_NUMERO if pezzo[0] != "parola" else _PESO_PAROLA
                    t = tend.get(fid, {})
                    # a pari articoli il dato del catalogo prima di quello ricavato dai nomi (Ø prima delle misure)
                    k = max(conta, key=lambda k: (n_k[k] * peso.get(k, 1) * (3 if t.get(k) else 1), k != "misure"))
                    if pezzo[0] != "parola":     # i numeri riempiono le caselle in ordine: la prima casella libera
                        cand = ["maschio_femmina"] if solo_sx(pezzo) else [s for s in ordine_t if s != "maschio_femmina"]
                        libere = [s for s in cand if s in conta and casella_pezzo(pezzo, s, ha) not in piene
                                  and n_k[s] >= 0.25 * max(n_k.values())]
                        if libere and libere[0] != k and k not in libere:
                            k = libere[0]
                    # «tee 20x16x20»: le misure delle uscite (deriva.py, passo 5) hanno anche i tee che il catalogo scrive
                    # solo «Ø20» (Giacomini, Effebi «Ø20/2x16/2x20/2»): se contengono tutti quelli del Ø e altri, vincono
                    if (tipo in ("sequenza", "uscite") and k != "misure" and "misure" in conta
                            and set().union(*conta[k].values()) < set().union(*conta["misure"].values())):
                        k = "misure"
                    scelta = (k, conta[k])
                    break
            if scelta is None:
                if pezzo[0] == "uscite":        # nessun articolo con queste uscite: le misure una per una
                    coda[0:0] = pezzo[2]["parti"]
                    continue
                capite.setdefault(pezzo[1], False)
                mancano.append(pezzo[1])
                rec["manca"].append(pezzo)
                rec["lette"].append((pezzo, None))
                continue
            capite[pezzo[1]] = True
            if len(scelta) == 3:               # scritto nei nomi («nome», o l'angolo «90°» letto dai nomi)
                corr = scelta[1]
                nel_testo.append(scelta[2])
                piene.add(_casella_di(scelta[0], ha))
                rec["appl"].append((pezzo, ("nome",) + usata))
                rec["lette"].append((pezzo, scelta[0]))
                chiavi.setdefault(pezzo[1], {})[scelta[0]] = chiavi.get(pezzo[1], {}).get(scelta[0], 0) + len(corr)
                continue
            k, valori = scelta
            # P2: gli articoli rimasti che il dato non lo hanno proprio (il filtro li toglie): se sono tanti la scheda lo dice
            dati_k = _USCITE if k in _USCITE else (k,)
            n_senza = sum(1 for c in corr if not any(kk in dati_k for kk, _, _ in attr.get(c, ())))
            if n_senza >= 3 and n_senza >= 0.2 * len(corr):
                senza.append({"chiave": k, "n": n_senza})
            filtri.append({"chiave": k, "valori": sorted(valori), "testo": pezzo[1], "testi": [pezzo[1]]})
            corr &= set().union(*valori.values())
            piene.add(casella_pezzo(pezzo, k, ha))
            rec["appl"].append((pezzo, ("attr", k, set(valori))))
            rec["lette"].append((pezzo, k))
            chiavi.setdefault(pezzo[1], {})[k] = chiavi.get(pezzo[1], {}).get(k, 0) + len(corr)
        if corr and not mancano:                # nei filtri solo i valori degli articoli rimasti (meno chip sulla pagina)
            restano = {(k, v) for c in corr for k, v, _ in attr.get(c, ())}
            for f in filtri:
                f["valori"] = [v for v in f["valori"] if (f["chiave"], v) in restano] or f["valori"]
            # due parole lette nello stesso dato («gomito 1/2 ff»: 1/2" e femmina/femmina nell'attacco «1/2" F»): un
            # filtro solo, con i valori che vanno bene per tutte e due (sulla pagina due filtri dello stesso dato = «o»)
            uniti_f = {}
            for f in filtri:
                g = uniti_f.get(f["chiave"])
                if g is None:
                    uniti_f[f["chiave"]] = f
                    continue
                g["valori"] = [v for v in g["valori"] if v in f["valori"]] or sorted(set(g["valori"]) | set(f["valori"]))
                g["testo"] += " " + f["testo"]
                g["testi"] += f["testi"]
            filtri = list(uniti_f.values())
        per[fid] = {"filtri": filtri, "testo": " ".join(nel_testo), "catalogo": cat_scelto,
                    "n": 0 if mancano else len(corr), "totale": totale, "mancano": mancano,
                    "senza": [] if mancano else senza}

    # la guida = il primo tipo con articoli: le sue caselle e la sua lettura delle parole sono quelle che la pagina mostra
    # (P4: la casella dice come ha letto il numero la prima scheda); le altre letture partono da quella
    guida = next((f for f in ids if per.get(f, {}).get("n")), ids[0])
    lette_g = {id(p): k for p, k in registro.get(guida, {}).get("lette", ()) if k}

    def scelta_di(pezzo):
        return lette_g.get(id(pezzo)) or max(chiavi[pezzo[1]], key=chiavi[pezzo[1]].get)

    # le altre letture di un numero da solo (in tutti i tipi): con l'unita' (16 bar, PN16, 90 °C), come Ø, come angolo o
    # come lunghezza (P1: «tubo 16» = Ø16, «o lunghezza 16»)
    for pezzo in pezzi:
        if pezzo[0] != "numero" or not chiavi.get(pezzo[1]):
            continue
        scelta, x, w = scelta_di(pezzo), pezzo[2], pezzo[1]
        conta = {}
        for c in tutti:
            for k, v, num in attr.get(c, ()):
                if k in _CON_UNITA and k != scelta and any(abs(n - x) < 1e-9 for n in _numeri(v)):
                    conta.setdefault(k, set()).add(c)
                elif k == "diametro" and scelta not in ("diametro", "nome") and combacia("numero", x, k, v, num):
                    conta.setdefault(k, set()).add(c)
                elif k == "lunghezza" and scelta not in ("lunghezza", "nome") and combacia("numero", x, k, v, num):
                    conta.setdefault(k, set()).add(c)
            if scelta != "angolo" and x <= _ANGOLO_MAX and x in nome_di(c)[2]:
                conta.setdefault("angolo", set()).add(c)
        scrivi = dict(_CON_UNITA, diametro="Ø{}", angolo="{}°", lunghezza="lunghezza {}")
        altre[w] = [{"chiave": k, "testo": scrivi[k].format(w), "n": len(cs)}
                    for k, cs in sorted(conta.items(), key=lambda x: -len(x[1]))][:3]
    # «tee 20x2» letto come tubo 20x2 (tubo_misura, passo 5): l'altra lettura e' il solo Ø20, con tutti i tee da 20 (anche
    # quelli che non scrivono lo spessore del tubo)
    for pezzo in pezzi:
        if pezzo[0] != "gruppo" or not chiavi.get(pezzo[1]):
            continue
        scelta = scelta_di(pezzo)
        x0 = next((x for t, x in pezzo[2] if t == "numero"), None)
        if scelta in ("diametro", "nome") or x0 is None:
            continue
        cs = {c for c in tutti for k, v, num in attr.get(c, ()) if k == "diametro" and combacia("numero", x0, k, v, num)}
        if cs:
            altre[pezzo[1]] = [{"chiave": "diametro", "testo": "Ø%g" % x0, "n": len(cs)}]
    # «tee 20 16 20» = 20 · 16 · 20 in quell'ordine: gli altri ordini delle stesse misure sono altre letture («o 20 20 16»:
    # i cataloghi non scrivono tutti la derivazione nello stesso posto)
    for pezzo in uniti:
        if pezzo[0] != "uscite" or len(pezzo[2]["tok"]) < 3 or not chiavi.get(pezzo[1]) or set.intersection(*pezzo[2]["tok"]):
            continue
        tok, viste, alt = pezzo[2]["tok"], set(), []
        for perm in itertools.permutations(range(len(tok))):
            chiave_p = tuple(frozenset(tok[i]) for i in perm)
            if chiave_p in viste or list(perm) == list(range(len(tok))):
                viste.add(chiave_p)
                continue
            viste.add(chiave_p)
            n = sum(1 for c in tutti if _uscite_combaciano([tok[i] for i in perm], uscite_art(c)))
            if n:
                alt.append({"chiave": "uscite", "testo": " ".join(pezzo[2]["celle"][i] for i in perm), "n": n})
        if alt:
            altre[pezzo[1]] = sorted(alt, key=lambda a: -a["n"])[:2]

    def occorrenza(scritta, a):
        """Quante volte la scritta compare nella frase prima del posto `a` (stessi confini di dove()): la pagina sostituisce
        quella giusta («curva 90 90»: il primo 90 e' il Ø, il secondo l'angolo)."""
        if not scritta or a >= 999:
            return 0
        sx = r"(?<![\d/])(?<!\d[.,])" if scritta[0].isdigit() else r"(?<!\w)" if scritta[0].isalnum() else ""
        dx = r"(?![\d/]|[.,]\d)" if scritta[-1].isdigit() else r"(?!\w)" if scritta[-1].isalnum() else ""
        return sum(1 for m in re.finditer(sx + re.escape(scritta) + dx, tn) if m.start() < a)

    def supera(c, prova):
        if prova[0] == "attr":
            return any(k == prova[1] and v in prova[2] for k, v, _ in attr.get(c, ()))
        return nel_nome(prova[1], prova[2], c)

    def valori_casella(b, codici, pref=None):
        """I valori di una casella tra gli articoli `codici`, con i prodotti che li hanno: [{v, testo, n, pref}] (testo =
        come scriverlo nella frase). pref = la misura scritta nella casella delle uscite («tee 16»): prima i valori che la
        hanno, prima il pezzo uguale (16 · 16 · 16) e poi i ridotti, poi le altre misure."""
        prod = {}
        if b == "uscite":                       # le uscite intere: «Ø20 · Ø16 · Ø20», «Ø16», «3/4" · 1/2"»
            for c in codici:
                u = uscite_art(c)
                if u:
                    cat, _, _, _, n2 = art[c]
                    prod.setdefault(tuple(u), set()).add(prodotti.chiave(cat, n2, c))

            def ordina(us):
                return sorted(us, key=lambda u: (_chiave_gettone(u[0]), len(set(u)) > 1, len(u),
                                                 [_chiave_gettone(g) for g in u]))
            con = [u for u in prod if pref and any(g in pref for g in u)]
            prima = sorted(sorted(con, key=lambda u: -len(prod[u]))[:30], key=lambda u: (len(set(u)) > 1, len(u) < 2,
                                                                                         [_chiave_gettone(g) for g in u]))
            altri = ordina(sorted((u for u in prod if u not in set(con)), key=lambda u: -len(prod[u]))[:40 - len(prima)])
            return [{"v": " · ".join(_etichetta_gettone(g) for g in u), "testo": _testo_uscite(u), "n": len(prod[u]),
                     "pref": u in set(prima)} for u in prima + altri]
        for c in codici:
            cat, _, _, nome, n2 = art[c]
            vals = [valore_unito(k, v) for k, v, _ in attr.get(c, ()) if k == b]
            if b == "angolo" and not vals:      # l'angolo ricavato (deriva.py) o, se manca, quello scritto nel nome
                vals = [a + "°" for a in _RX_ANGOLO.findall(motore.normalizza(nome)) if int(a) <= _ANGOLO_MAX]
            for v in vals:
                prod.setdefault(v, set()).add(prodotti.chiave(cat, n2, c))
        scelti = sorted(prod, key=lambda v: (-len(prod[v]), v))[:40]

        def misura(v):                          # 1/2" prima di 3/4" prima di 1" (non 1" prima di 1/2" come i numeri)
            u = _uscite_valore(b, v) if b in ("attacco", "diametro", "dn") else []
            return (0, [_chiave_gettone(g) for g in u], v) if u else (1, _numeri(v) or [1e9], v)
        scelti.sort(key=misura)
        return [{"v": v, "testo": _testo_valore(b, v), "n": len(prod[v])} for v in scelti]

    def etichetta_uscite(pz):
        """«Ø», «Attacco» (pollici, filetti M), «DN» o «Misure» (miste: «16 x 1/2" x 16») dalle misure scritte."""
        toks = pz[2]["tok"] if pz[0] == "uscite" else [uscita_di(pz) or set()]
        generi = set()
        for t in toks:
            kk = {g[0] for g in t}
            generi.add("mm" if "mm" in kk else "p" if kk <= {"p", "M"} else "dn" if kk == {"dn"} else "?")
        return {frozenset({"p"}): "Attacco", frozenset({"dn"}): "DN", frozenset({"mm"}): "Ø"}.get(frozenset(generi), "Misure")

    def caselle(guida):
        """Le caselle del tipo guida (e dei tipi della sua madre), riempite come le ha lette lui. -> (caselle, riempie)"""
        gruppo, spec = _stampino([guida] + [i for i in ids if i != guida], madre, tend, var)
        ha = {s["chiave"] for s in spec}
        riempie = {}                            # casella -> (pezzo, chiave letta)
        rec_g = registro.get(guida)
        for pezzo, k in (rec_g["lette"] if rec_g else []):
            b = casella_pezzo(pezzo, k, ha)
            if b in ha and b not in riempie:
                riempie[b] = (pezzo, k)
        art_g = [c for c, fs in fam_di.items() if guida in fs]
        out = []
        for s in spec:
            b = s["chiave"]
            pz, k = riempie.get(b, (None, ""))
            dati_b = set(_USCITE) if b == "uscite" else {b}
            if pz is None and art_g:            # P2: vuota solo se almeno meta' degli articoli del tipo ha il dato
                con = sum(1 for c in art_g if any(x in dati_b for x, _, _ in attr.get(c, ()))
                          or (b == "angolo" and nome_di(c)[2]))
                if con < _COPERTURA * len(art_g):
                    continue
            # i valori che esistono con le ALTRE parole della frase, nei tipi della madre che hanno tutte le altre parole
            codici = set()
            for t in gruppo:
                r_t = registro.get(t)
                if r_t is None:
                    codici |= {c for c, fs in fam_di.items() if t in fs}
                    continue
                if any(p is not pz for p in r_t["manca"]):
                    continue
                cs = r_t["corr0"]
                for p, prova in r_t["appl"]:
                    if p is not pz:
                        cs = {c for c in cs if supera(c, prova)}
                codici |= cs
            voce = {"chiave": b, "valore": "", "scritta": "", "occ": 0, "letta": k or "", "domanda": _DOMANDA.get(b, ""),
                    "n_celle": s["celle"] if b == "uscite" else 1,
                    "valori": valori_casella(b, codici, uscita_di(pz) if b == "uscite" and pz is not None
                                             and pz[0] in ("numero", "misura") and s["celle"] > 1 else None)}
            if pz is not None:
                a, e = pz[3]["span"]
                voce["scritta"] = tn[a:e].strip() if a < 999 else pz[1]
                voce["occ"] = occorrenza(voce["scritta"], a)
                voce["valore"] = pz[1]
                if b == "angolo":
                    voce["valore"] = re.sub(r"°$", "", pz[1]) + "°"
                elif pz[0] == "dato":           # «lunghezza 250» nella casella «Lunghezza»: «250»
                    voce["valore"] = re.sub(r"^\D+", "", pz[1]).strip()
                # le altre parole scritte insieme («1/2 ff»: cambiando o togliendo l'attacco, «femmina/femmina» resta):
                # la pagina mette al posto della scritta prima + nuovo valore + dopo
                parti = [id(q) for q in pz[2]["parti"]] if pz[0] == "uscite" else [id(pz)]
                pos = {id(q): i for i, q in enumerate(pezzi)}
                mio = min((pos[i] for i in parti if i in pos), default=-1)
                dentro = [q for q in pezzi if id(q) not in parti and a <= q[3]["span"][0] and q[3]["span"][1] <= e < 999]
                voce["prima"] = " ".join(q[1] for q in dentro if pos[id(q)] < mio)
                voce["dopo"] = " ".join(q[1] for q in dentro if pos[id(q)] > mio)
            if b == "uscite":
                if k in ("diametro", "attacco", "dn"):
                    voce["etichetta"] = {"attacco": "Attacco", "dn": "DN"}.get(k, "Ø")
                elif k:                         # misure ricavate dai nomi: come sono scritte le misure della frase
                    voce["etichetta"] = etichetta_uscite(pz)
                else:                           # vuota: come scrivono le misure gli articoli del tipo
                    quanti = {"Ø": 0, "Attacco": 0, "DN": 0}
                    for c in art_g:
                        ks = {x for x, _, _ in attr.get(c, ())}
                        quanti["Ø"] += bool(ks & {"diametro", "misure"})
                        quanti["Attacco"] += "attacco" in ks
                        quanti["DN"] += "dn" in ks
                    voce["etichetta"] = max(quanti, key=quanti.get)
            if pz is not None and b == "uscite":
                if pz[0] == "uscite":
                    voce["celle"] = [{"v": cella(qs, g, k)} for qs, g in pz[2]["posti"]]
                elif pz[0] == "gruppo" and pz[3].get("nums"):
                    voce["celle"] = [{"v": _fmt(x)} for x in pz[3]["nums"]]
                else:
                    g = uscita_di(pz)
                    v = cella([pz], g, k) if g else pz[1]
                    voce["celle"] = [{"v": v}]
                    if s["uguale"] and s["celle"] > 1 and g:     # «tee 16»: propone il tee uguale (celle tratteggiate)
                        voce["celle"] += [{"v": v, "proposta": True} for _ in range(s["celle"] - 1)]
                        voce["proposta"] = ("x" if re.fullmatch(r"[\d,]+", v) else " x ").join([v] * s["celle"])
            out.append(voce)
        return out, riempie

    slot, riempie = caselle(guida)
    riempite = {id(v[0]): b for b, v in riempie.items()}
    # le parole come le ha lette la guida (la prima scheda); capita anche se la capisce un altro tipo
    parole = []
    for pezzo, k in (registro[guida]["lette"] if guida in registro else []):
        t = pezzo[1]
        cg = chiavi.get(t) or {}
        a, e = pezzo[3]["span"]
        scritta = tn[a:e].strip() if a < 999 else t
        parole.append({"testo": t, "scritta": scritta, "occ": occorrenza(scritta, a), "capita": bool(k) or bool(capite.get(t)),
                       "chiave": k or (max(cg, key=cg.get) if cg else ("nome" if capite.get(t) else "")),
                       "marca": marche.get(t, ""), "misura": pezzo[0] in ("misura", "gruppo", "uscite", "dato"),
                       "altre": altre.get(t, []), "casella": riempite.get(id(pezzo), "")})
    return {"per": per, "parole": parole, "slot": slot, "guida": guida}


def elenco_candidati(catalogo=""):
    """Tutti gli attributi candidati (testo ripetuto nel nomeV2), con il nome dell'articolo di esempio."""
    def esegui(cur):
        cur.execute("SELECT c.id, c.catalogo, c.testo, c.n, c.stato, c.esempio_codice, c.note, e.nomev1, e.nomev2 "
                    "FROM attributo_candidato c LEFT JOIN LATERAL (SELECT m.nomev1, m.nomev2 FROM materiale m "
                    "WHERE m.catalogo = c.catalogo AND (m.cod_fornitore = c.esempio_codice OR m.codice = c.esempio_codice) "
                    "LIMIT 1) e ON TRUE" + (" WHERE c.catalogo = %s" if catalogo else "") +
                    " ORDER BY c.n DESC, c.testo", [catalogo] if catalogo else [])
        return {"candidati": [{"id": i, "catalogo": cat, "testo": t, "n": n, "stato": s, "esempio": es, "note": note,
                               "esempio_nome": n1, "esempio_nome2": n2}
                              for i, cat, t, n, s, es, note, n1, n2 in cur.fetchall()]}

    return con_cursore(esegui)


def elenco_attributi(catalogo=""):
    """Attributi con il numero di articoli che hanno un valore: di tutto il database o di un solo catalogo."""
    filtro_m = " WHERE catalogo = %s" if catalogo else ""
    filtro_x = " AND x.codice IN (SELECT codice FROM materiale WHERE catalogo = %s)" if catalogo else ""
    p = [catalogo] if catalogo else []

    def esegui(cur):
        cur.execute("SELECT count(*) FROM materiale" + filtro_m, p)
        totale = cur.fetchone()[0]
        cur.execute("SELECT count(DISTINCT x.codice) FROM materiale_attributo x WHERE TRUE" + filtro_x, p)
        con_attributi = cur.fetchone()[0]
        cur.execute("SELECT x.chiave, x.origine, count(*) FROM " + ta() + " x WHERE TRUE" + filtro_x +
                    " GROUP BY x.chiave, x.origine", p)
        origini = {}
        for chiave, orig, n in cur.fetchall():
            origini.setdefault(chiave, {})[orig] = n
        cur.execute("SELECT a.chiave, a.etichetta, coalesce(a.breve, a.etichetta), a.gruppo, a.nuovo "
                    "FROM attributo a ORDER BY a.ordine")
        attributi = [{"chiave": c, "etichetta": e, "breve": b, "gruppo": g, "nuovo": nuovo,
                      "n": sum(origini.get(c, {}).values()), "origini": origini.get(c, {})}
                     for c, e, b, g, nuovo in cur.fetchall()]
        return {"totale": totale, "con_attributi": con_attributi, "senza": totale - con_attributi,
                "attributi": attributi}

    return con_cursore(esegui)


def elenco_cataloghi():
    """Un blocco di numeri per catalogo: serve alla scelta del catalogo e al riepilogo in cima alla pagina."""
    def esegui(cur):
        cur.execute("SELECT catalogo, count(*), count(nomev1), count(famiglia_id), count(DISTINCT famiglia_id) "
                    "FROM materiale GROUP BY catalogo ORDER BY catalogo")
        cataloghi = {c: {"nome": c, "articoli": n, "con_nome": nn, "con_famiglia": nf, "famiglie": fam,
                         "con_attributi": 0, "valori": 0, "origini": {}, "candidati": 0}
                     for c, n, nn, nf, fam in cur.fetchall()}
        cur.execute("SELECT m.catalogo, x.origine, count(*) FROM materiale_attributo x "
                    "JOIN materiale m ON m.codice = x.codice GROUP BY 1, 2")
        for c, orig, n in cur.fetchall():
            cataloghi[c]["origini"][orig] = n
            cataloghi[c]["valori"] += n
        cur.execute("SELECT m.catalogo, count(DISTINCT x.codice) FROM materiale_attributo x "
                    "JOIN materiale m ON m.codice = x.codice GROUP BY 1")
        for c, n in cur.fetchall():
            cataloghi[c]["con_attributi"] = n
        cur.execute("SELECT catalogo, count(*) FROM attributo_candidato WHERE stato = 'proposto' GROUP BY 1")
        for c, n in cur.fetchall():
            if c in cataloghi:
                cataloghi[c]["candidati"] = n
        # famiglie in comune: con articoli di almeno due cataloghi (per catalogo: quante delle sue famiglie lo sono)
        cur.execute("SELECT m.catalogo, count(DISTINCT m.famiglia_id) FROM materiale m WHERE m.famiglia_id IN "
                    "(SELECT famiglia_id FROM materiale WHERE famiglia_id IS NOT NULL GROUP BY 1 "
                    "HAVING count(DISTINCT catalogo) > 1) GROUP BY 1")
        for c in cataloghi.values():
            c["comuni"] = 0
        for c, n in cur.fetchall():
            cataloghi[c]["comuni"] = n
        cur.execute("SELECT count(*) FROM (SELECT 1 FROM materiale WHERE famiglia_id IS NOT NULL GROUP BY famiglia_id "
                    "HAVING count(DISTINCT catalogo) > 1) x")
        return {"cataloghi": list(cataloghi.values()), "comuni": cur.fetchone()[0]}

    return con_cursore(esegui)


def info_catalogo(catalogo):
    """Informazioni utili per chi controlla un catalogo: famiglie, candidati, pagine consultate, articoli senza attributi."""
    filtro = " AND m.catalogo = %s" if catalogo else ""
    p = [catalogo] if catalogo else []

    def esegui(cur):
        # le famiglie sono condivise tra cataloghi: per ognuna i numeri di OGNI catalogo, cosi' si vede quali sono in comune
        cur.execute("SELECT f.id, f.nome, m.catalogo, count(*) FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id "
                    "GROUP BY f.id, f.nome, m.catalogo")
        per_famiglia = {}
        for i, nome, cat, c in cur.fetchall():
            per_famiglia.setdefault(i, {"id": i, "nome": nome, "cataloghi": {}})["cataloghi"][cat] = c
        famiglie = []
        for f in per_famiglia.values():
            n = f["cataloghi"].get(catalogo, 0) if catalogo else sum(f["cataloghi"].values())
            if n:
                famiglie.append({"id": f["id"], "nome": f["nome"], "n": n, "cataloghi": f["cataloghi"],
                                 "comune": len(f["cataloghi"]) > 1})
        famiglie.sort(key=lambda f: (-f["n"], f["nome"].lower()))
        famiglie = famiglie[:400]
        cur.execute("SELECT testo, n, stato, esempio_codice, catalogo FROM attributo_candidato"
                    + (" WHERE catalogo = %s" if catalogo else "") + " ORDER BY n DESC, testo LIMIT 100", p)
        candidati = [{"testo": t, "n": n, "stato": s, "esempio": e, "catalogo": c} for t, n, s, e, c in cur.fetchall()]
        cur.execute("SELECT x.fonte, x.origine, count(*), count(DISTINCT x.chiave) FROM materiale_attributo x "
                    "JOIN materiale m ON m.codice = x.codice WHERE x.fonte IS NOT NULL" + filtro +
                    " GROUP BY 1, 2 ORDER BY 3 DESC", p)
        fonti = [{"url": u, "origine": o, "valori": n, "attributi": na} for u, o, n, na in cur.fetchall()]
        cur.execute("SELECT count(*) FROM materiale m WHERE m.famiglia_id IS NULL" + filtro, p)
        senza_famiglia = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM materiale m WHERE NOT EXISTS "
                    "(SELECT 1 FROM materiale_attributo x WHERE x.codice = m.codice)" + filtro, p)
        senza_attributi = cur.fetchone()[0]
        return {"catalogo": catalogo, "famiglie": famiglie, "candidati": candidati, "fonti": fonti,
                "senza_famiglia": senza_famiglia, "senza_attributi": senza_attributi}

    return con_cursore(esegui)


# ---- le liste chieste a ogni apertura della pagina (2026-12-08) --------------------------------------------------------
# /api/cataloghi e /api/famiglie contano tutti gli attributi (0,6-1,5 s) e la pagina aspetta la prima prima di mostrarsi,
# ma cambiano solo quando cambia il database (o uno dei file JSON delle famiglie): la risposta pronta (JSON e gzip) si
# tiene in memoria con la «firma» di quando e' stata calcolata, e si ricalcola quando la firma e' diversa.
_TABELLE_LISTE = ["materiale", "materiale_attributo", "attributo", "attributo_candidato", "famiglia", "famiglia_proposta",
                  "tipo_incerto", "materiale_derivato"]
_LISTE = {}                        # (funzione, catalogo) -> (firma, JSON, JSON compresso)
_LOCK_LISTE = threading.Lock()     # un calcolo alla volta: chi arriva insieme aspetta e trova la risposta pronta


def firma_liste():
    """Cambia quando cambiano le liste: righe inserite / cambiate / cancellate di ogni tabella (contatori di PostgreSQL,
    ~1 ms, aggiornati entro un secondo circa), il suo file (cambia con TRUNCATE o un database ripristinato) e le date dei
    file JSON che entrano nell'elenco delle famiglie."""
    def leggi(cur):
        cur.execute("SELECT relname, n_tup_ins, n_tup_upd, n_tup_del, pg_relation_filenode(relid) "
                    "FROM pg_stat_user_tables WHERE relname = ANY(%s) ORDER BY relid", (_TABELLE_LISTE,))
        return tuple(cur.fetchall())

    def data(percorso):
        try:
            return os.path.getmtime(percorso)
        except OSError:
            return None
    return con_cursore(leggi), tuple(data(f) for f in (FILE_COPERTINE, FILE_NUOVE, FILE_LAVORI, ricerca.FILE_ALIAS,
                                                       motore.FILE_SINONIMI))


def lista_pronta(funzione, catalogo=""):
    """(JSON, JSON compresso) di funzione(catalogo), o di funzione() senza catalogo, dalla memoria se niente e' cambiato."""
    chiave = (funzione.__name__, catalogo)
    firma = firma_liste()          # letta PRIMA del calcolo: un cambiamento durante il calcolo lo fa rifare la volta dopo
    pronta = _LISTE.get(chiave)
    if pronta and pronta[0] == firma:
        return pronta[1:]
    with _LOCK_LISTE:
        pronta = _LISTE.get(chiave)
        if pronta and pronta[0] == firma:
            return pronta[1:]
        dati = funzione(catalogo) if catalogo else funzione()
        corpo = json.dumps(dati, ensure_ascii=False).encode("utf-8")
        compresso = gzip.compress(corpo, compresslevel=5, mtime=0)
        if not catalogo or dati.get("totale"):     # un catalogo che non esiste (scritto nell'indirizzo) non occupa memoria
            _LISTE[chiave] = (firma, corpo, compresso)
        return corpo, compresso


COMPRIMI_DA = 1024                 # byte: le risposte di testo / JSON piu' grandi si mandano compresse (gzip)


class Handler(BaseHTTPRequestHandler):
    def accetta_gzip(self):
        """True se il browser accetta le risposte compresse con gzip (intestazione Accept-Encoding; «gzip;q=0» = no)."""
        for parte in (self.headers.get("Accept-Encoding") or "").split(","):
            nome, _, resto = parte.partition(";")
            if nome.strip().lower() == "gzip":
                q = resto.strip().lower()
                if not q.startswith("q="):
                    return True
                try:
                    return float(q[2:]) > 0
                except ValueError:
                    return False
        return False

    def invia(self, stato, corpo, tipo, compresso=None):
        """Le risposte di testo e JSON da COMPRIMI_DA byte in su vanno compresse con gzip a chi le accetta (2026-12-08): gli
        articoli di «a pressare» passano da 1.600 a 72 KB (6 ms per comprimerli), la pagina da 126 a 35 KB. Livello 5: il 6
        e il 9 tolgono il 3-6% in piu' e costano il 20-60% in piu'."""
        self.send_response(stato)
        self.send_header("Content-Type", tipo)
        if len(corpo) >= COMPRIMI_DA and tipo.startswith(("text/", "application/json")):
            self.send_header("Vary", "Accept-Encoding")
            if self.accetta_gzip():
                corpo = compresso or gzip.compress(corpo, compresslevel=5, mtime=0)
                self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def invia_foto(self, rel, larghezza=0):
        """Un file della cartella delle foto (solo immagini, solo dentro quella cartella). Con `larghezza` (?w=480) una
        miniatura JPEG (serve Pillow; se manca si invia l'originale), salvata in foto/_miniature per le richieste dopo."""
        percorso = os.path.realpath(os.path.join(CARTELLA_FOTO, rel))
        tipo = TIPI_FOTO.get(os.path.splitext(percorso)[1].lower())
        if (not tipo or "\0" in rel or not percorso.startswith(os.path.realpath(CARTELLA_FOTO) + os.sep)
                or not os.path.isfile(percorso)):
            self.invia(404, b"Foto non trovata", "text/plain; charset=utf-8")
            return
        if larghezza:
            mini = miniatura(percorso, rel, larghezza)
            if mini:
                percorso, tipo = mini, "image/jpeg"
        with open(percorso, "rb") as f:
            corpo = f.read()
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "private, max-age=86400")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(corpo)

    def json(self, dati):
        self.invia(200, json.dumps(dati, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def json_pronto(self, corpo, compresso):
        """Come json(), per una risposta gia' scritta e compressa (lista_pronta)."""
        self.invia(200, corpo, "application/json; charset=utf-8", compresso)

    def autorizzato(self):
        if CREDENZIALI is None:
            return True
        intest = self.headers.get("Authorization", "")
        if intest.startswith("Basic "):
            try:
                dato = base64.b64decode(intest[6:].strip(), validate=True)
            except ValueError:
                dato = b""
            if hmac.compare_digest(dato, CREDENZIALI):
                return True
        corpo = "Accesso riservato".encode("utf-8")
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Catalogo materiali", charset="UTF-8"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)
        return False

    def do_GET(self):
        t0 = time.time()
        try:
            self._get()
        finally:
            if time.time() - t0 > 2:                     # richieste lente: una riga nel registro (per capire dove)
                print("Richiesta lenta (%.1f s): %s" % (time.time() - t0, self.path[:160]), flush=True)

    def do_POST(self):
        """Solo /api/registra: un evento della pagina per il registro delle ricerche (registra_evento)."""
        if urlparse(self.path).path != "/api/registra":
            self.invia(404, b"Pagina non trovata", "text/plain; charset=utf-8")
            return
        if not self.autorizzato():
            return
        try:
            n = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            n = -1
        if not 0 < n <= 8192:                            # un evento e' qualche centinaio di byte
            self.invia(400, b"Evento non valido", "text/plain; charset=utf-8")
            return
        try:
            dati = json.loads(self.rfile.read(n).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            dati = None
        registra_evento(dati)
        self.send_response(204)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def _get(self):
        url = urlparse(self.path)
        if url.path == "/salute":                       # controllo di funzionamento (systemd, monitor): niente dati
            self.invia(200, b"ok", "text/plain; charset=utf-8")
            return
        if not self.autorizzato():
            return
        if url.path in ("/", "/index.html"):
            with open(INDEX, "rb") as f:
                self.invia(200, f.read(), "text/html; charset=utf-8")
        elif url.path.startswith("/foto/"):
            try:
                w = int((parse_qs(url.query).get("w") or ["0"])[0])
            except ValueError:
                w = 0
            self.invia_foto(unquote(url.path[len("/foto/"):]), w if 100 <= w <= 1200 else 0)
        elif url.path in ("/api/articoli", "/api/attributi", "/api/cataloghi", "/api/info", "/api/faccette",
                          "/api/famiglie", "/api/candidati", "/api/foto", "/api/varianti", "/api/suggerisci",
                          "/api/filtri_tipo"):
            motore.aggiorna(con_cursore)                 # l'indice della ricerca si rifa' se il database e' cambiato
            args = parse_qs(url.query)
            _RICHIESTA.foto = (args.get("foto") or [""])[0]
            _RICHIESTA.v2 = (args.get("v2") or [""])[0][:300]
            _RICHIESTA.proposta = (args.get("proposta") or [""])[0][:200]

            def arg(nome, default=""):
                return (args.get(nome) or [default])[0]

            filtri = [tuple(f.split("::", 1)) for f in args.get("f", [])[:40] if "::" in f]    # f=chiave::valore, ripetibile

            try:
                if url.path == "/api/attributi":
                    self.json(elenco_attributi(arg("catalogo")[:120]))
                elif url.path == "/api/filtri_tipo":
                    self.json(filtri_tipo(arg("famiglie").split(","), arg("testo")[:200], arg("catalogo")[:120]))
                elif url.path == "/api/suggerisci":
                    self.json(suggerisci(arg("q")[:200], arg("catalogo")[:120]))
                elif url.path == "/api/varianti":
                    try:
                        fam_id = int(arg("famiglia", "0"))
                    except ValueError:
                        fam_id = 0
                    self.json(varianti(fam_id, arg("catalogo")[:120]))
                elif url.path == "/api/foto":
                    self.json(riepilogo_foto())
                elif url.path == "/api/cataloghi":
                    self.json_pronto(*lista_pronta(elenco_cataloghi))
                elif url.path == "/api/info":
                    self.json(info_catalogo(arg("catalogo")[:120]))
                elif url.path == "/api/famiglie":
                    self.json_pronto(*lista_pronta(elenco_famiglie, arg("catalogo")[:120]))
                elif url.path == "/api/candidati":
                    self.json(elenco_candidati(arg("catalogo")[:120]))
                else:
                    try:
                        pagina = int(arg("pagina", "1"))
                    except ValueError:
                        pagina = 1
                    origine = arg("origine")
                    ordine = arg("ordine", "codice")
                    try:
                        famiglia = int(arg("famiglia", "0"))
                    except ValueError:
                        famiglia = 0
                    origine = origine if origine in ORIGINI else ""
                    if url.path == "/api/faccette" and arg("tutte") == "1":
                        self.json(faccette_tutte(arg("q"), arg("attr")[:60], origine, arg("catalogo")[:120], famiglia,
                                                 filtri))
                    elif url.path == "/api/faccette":
                        self.json(faccette(arg("q"), arg("attr")[:60], origine, arg("catalogo")[:120], famiglia, filtri,
                                           arg("chiave")[:60]))
                    else:
                        valido = ordine in ("codice", "nome", "rilevanza", "comune") or re.fullmatch(r"a:[a-z0-9_]{1,40}", ordine)
                        risposta = cerca(arg("q"), pagina, arg("attr")[:60], origine, ordine if valido else "codice",
                                         arg("catalogo")[:120], famiglia, filtri, arg("verso"), arg("unisci") == "1")
                        self.json(risposta)          # il registro lo scrive la pagina, a ricerca finita (/api/registra)
            except Exception as e:
                print("Errore database:", repr(e), file=sys.stderr)
                self.invia(500, b'{"errore": "database non raggiungibile"}', "application/json; charset=utf-8")
        else:
            self.invia(404, b"Pagina non trovata", "text/plain; charset=utf-8")

    def log_message(self, fmt, *args):       # niente riga di log per ogni richiesta
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 128       # connessioni in coda mentre il sito prepara la ricerca (socketserver ne tiene 5)
    # Su Windows SO_REUSEADDR lascia aprire la stessa porta a due copie del sito, e le richieste vanno all'una o all'altra
    # (provato il 2026-12-08): senza, la seconda copia si ferma subito con «porta gia' occupata». Su Linux resta: serve a
    # riaprire la porta subito dopo un riavvio, e li' non lascia aprire una porta gia' in ascolto.
    allow_reuse_address = sys.platform != "win32"


def main():
    global POOL, CREDENZIALI, FILE_REGISTRO
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=os.environ.get("WEB_HOST", "127.0.0.1"),
                    help="0.0.0.0 = raggiungibile da altri computer (serve WEB_PASSWORD)")
    ap.add_argument("--porta", type=int, default=int(os.environ.get("WEB_PORTA", "8001")))
    ap.add_argument("--apri", action="store_true", help="apre il browser")
    ap.add_argument("--registro", default="", help="file del registro delle ricerche (default log/ricerche.jsonl; per "
                                                   "un'istanza di prova un altro file, es. log/ricerche_prova.jsonl)")
    a = ap.parse_args()
    if a.registro:
        FILE_REGISTRO = os.path.abspath(a.registro)

    utente, password = os.environ.get("WEB_UTENTE", "flash"), os.environ.get("WEB_PASSWORD", "")
    if password:
        CREDENZIALI = ("%s:%s" % (utente, password)).encode("utf-8")
    elif a.host not in ("127.0.0.1", "localhost", "::1"):
        sys.exit("Il sito ascolterebbe su %s, cioe' sarebbe raggiungibile da altri computer, ma manca WEB_PASSWORD.\n"
                 "Metti WEB_UTENTE e WEB_PASSWORD nel file .env (vedi .env.example) e riavvia." % a.host)

    # La porta si apre PER PRIMA (2026-12-08): se e' occupata (un'altra copia del sito ancora accesa) si esce subito, invece
    # di preparare la ricerca (~20 s, ~300 MB) e uscire dopo: sulla VPS pm2 rilanciava il sito di continuo (56 riavvii).
    # Le richieste che arrivano mentre si prepara la ricerca aspettano in coda e hanno risposta appena il sito e' pronto.
    try:
        server = Server((a.host, a.porta), Handler)
    except OSError:
        sys.exit("La porta %d e' gia' occupata: il sito e' probabilmente gia' acceso su http://localhost:%d" % (a.porta, a.porta))

    try:
        POOL = ThreadedConnectionPool(1, POOL_MAX, dbname=os.environ.get("PGDATABASE", "db_serio_finale"),
                                      host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                                      user=os.environ.get("PGUSER", "postgres"),
                                      password=os.environ.get("PGPASSWORD") or None)
        conn = POOL.getconn()
        with conn.cursor() as cur:
            cur.execute("SELECT count(*), count(nomev1) FROM materiale")
            n, n_nomi = cur.fetchone()
        conn.rollback()
        POOL.putconn(conn)
    except Exception as e:
        server.server_close()
        sys.exit("Non riesco a leggere il database (PostgreSQL acceso? import fatto con avvia_import.bat?): %r" % (e,))
    if n and not n_nomi:
        print("ATTENZIONE: gli articoli non hanno ancora nomeV1 e attributi: lancia arricchisci.py (o avvia_import.bat).")
    # l'elenco delle foto si prepara in sottofondo (la prima lettura apre tutte le foto: qualche secondo), intanto la ricerca
    threading.Thread(target=lambda: insiemi_foto(""), daemon=True).start()
    # e le liste dell'apertura della pagina, cosi' anche il primo che entra non le aspetta
    threading.Thread(target=lambda: [lista_pronta(f) for f in (elenco_cataloghi, elenco_famiglie)], daemon=True).start()
    if ricerca.ATTIVA:            # indice della ricerca per nome PRIMA di rispondere (~10 s): senza, le prime ricerche andrebbero
        print("Preparo la ricerca per nome…", flush=True)        # sulla ricerca semplice, lenta; i ricalcoli poi vanno in sottofondo
        motore.aggiorna(con_cursore, subito=True)

    url = "http://localhost:%d" % a.porta
    dove = url if a.host in ("127.0.0.1", "localhost", "::1") else "http://<indirizzo-del-server>:%d (ascolta su %s)" % (
        a.porta, a.host)
    print("Database %s: %d articoli. Sito su %s%s (CTRL+C per spegnerlo)"
          % (os.environ.get("PGDATABASE", "db_serio_finale"), n, dove,
             ", accesso con utente %r e password" % utente if CREDENZIALI else ""), flush=True)
    if a.apri:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
