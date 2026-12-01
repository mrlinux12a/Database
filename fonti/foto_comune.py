# -*- coding: utf-8 -*-
"""Pezzi comuni agli script che recuperano le foto mancanti (foto_effebi.py, foto_ercos_varianti.py, ...).

- scarica(url, dest): scarica UNA immagine (una richiesta, pausa 0,5 s, User-Agent generico, nessun tentativo contro i
  403) e controlla che sia davvero un'immagine (jpg / png / webp / gif). Con curl=True usa curl (siti che chiudono la
  connessione TLS di Python).
- aggiungi(catalogo, nuove, url_ko): aggiunge alla foto/<Catalogo>/mappa.json le voci nuove SENZA toccare quelle che
  c'erano, toglie da senza_foto.txt i codici che ora hanno la foto e aggiunge gli URL non scaricati a da_scaricare.txt.
- senza(catalogo, codici_note): riscrive senza_foto.txt con le note date ({cod: (descrizione, nota)}) per i codici che
  restano senza foto.
"""
import json
import os
import subprocess
import time
import urllib.parse

import requests

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(QUI)
FOTO = os.path.join(PROG, "foto")
UA = "Mozilla/5.0 (compatible; db-serio-foto)"
PAUSA = 0.5


def e_immagine(dati):
    return (dati[:3] == b"\xff\xd8\xff" or dati[:4] == b"\x89PNG" or (dati[:4] == b"RIFF" and dati[8:12] == b"WEBP")
            or dati[:4] == b"GIF8")


def nome_file(url, prefisso=""):
    base = os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(url).path)) or "foto.jpg"
    base = "".join(c if c.isalnum() or c in "._-" else "_" for c in base)
    return (prefisso + "_" + base) if prefisso else base


def nome_unico(catalogo, url, usati=None):
    """Nome del file in _file/ per questo URL: quello dell'URL, ma se lo stesso nome e' gia' usato nella mappa (o in `usati`)
    da un ALTRO URL (WordPress: .../2023/06/1-1.jpg e .../2024/07/1-1.jpg) si mettono davanti le cartelle dell'URL."""
    nome = nome_file(url)
    occupati = {}
    for v in leggi_mappa(catalogo).values():
        occupati.setdefault(v["file"].split("/", 1)[-1], set()).add(v.get("url"))
    for n, u in (usati or {}).items():
        occupati.setdefault(n, set()).add(u)
    if nome in occupati and occupati[nome] != {url}:
        parti = [p for p in urllib.parse.urlparse(url).path.split("/")[:-1] if p][-2:]
        nome = "_".join(parti + [nome])
    elif nome not in occupati and os.path.exists(os.path.join(cartella(catalogo), "_file", nome)):
        parti = [p for p in urllib.parse.urlparse(url).path.split("/")[:-1] if p][-2:]
        nome = "_".join(parti + [nome])       # file sul disco che nessuna voce della mappa usa: non lo si riusa
    return nome


def scarica(url, dest, curl=False):
    """True se il file c'e' (gia' scaricato o scaricato ora); altrimenti la stringa dell'errore."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    try:
        if curl:
            r = subprocess.run(["curl", "-sS", "-L", "-m", "60", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
            if r.returncode:
                raise OSError(r.stderr.decode("utf-8", "replace")[:200])
            dati, _, codice = r.stdout.rpartition(b"\n")
            if codice.strip() != b"200":
                raise OSError("HTTP " + codice.decode().strip())
        else:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
            if r.status_code != 200:
                raise OSError("HTTP %d" % r.status_code)
            dati = r.content
        if not e_immagine(dati):
            raise ValueError("non e' un'immagine")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest + ".tmp", "wb") as f:
            f.write(dati)
        os.replace(dest + ".tmp", dest)
        return True
    except Exception as e:  # noqa: BLE001
        return str(e)
    finally:
        time.sleep(PAUSA)


def cartella(catalogo):
    return os.path.join(FOTO, catalogo)


def leggi_mappa(catalogo):
    p = os.path.join(cartella(catalogo), "mappa.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def aggiungi(catalogo, nuove, url_ko=()):
    """nuove = {cod: {"file": "_file/x.jpg", "url": ..., "pagina": ..., "affidabilita": ...}}; le voci che c'erano restano."""
    cart = cartella(catalogo)
    os.makedirs(os.path.join(cart, "_file"), exist_ok=True)
    mappa = leggi_mappa(catalogo)
    aggiunte = 0
    for cod, v in nuove.items():
        if cod in mappa:
            continue
        if not os.path.exists(os.path.join(cart, v["file"])):
            continue
        mappa[cod] = v
        aggiunte += 1
    p = os.path.join(cart, "mappa.json")
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(mappa, f, ensure_ascii=False, indent=0)
    os.replace(p + ".tmp", p)
    # senza_foto.txt: via i codici che ora hanno la foto
    sf = os.path.join(cart, "senza_foto.txt")
    if os.path.exists(sf):
        righe = open(sf, encoding="utf-8").read().splitlines()
        tenute = [r for r in righe if r.startswith("#") or r.split(";", 1)[0].strip() not in mappa]
        with open(sf, "w", encoding="utf-8") as f:
            f.write("\n".join(tenute) + "\n")
    if url_ko:
        ds = os.path.join(cart, "da_scaricare.txt")
        vecchi = open(ds, encoding="utf-8").read().splitlines() if os.path.exists(ds) else []
        with open(ds, "w", encoding="utf-8") as f:
            f.write("\n".join(vecchi + [u for u in url_ko if u not in vecchi]) + "\n")
    return aggiunte


def senza(catalogo, note, intestazione="# Codici senza foto dal sito ufficiale (Cod. Fornitore;Descrizione;Nota)"):
    """Riscrive senza_foto.txt: note = {cod: (descrizione, nota)} per i codici che restano senza foto (non in mappa)."""
    mappa = leggi_mappa(catalogo)
    cart = cartella(catalogo)
    os.makedirs(cart, exist_ok=True)
    with open(os.path.join(cart, "senza_foto.txt"), "w", encoding="utf-8") as f:
        f.write(intestazione + "\n")
        for cod, (descr, nota) in sorted(note.items()):
            if cod not in mappa:
                f.write("%s;%s;%s\n" % (cod, (descr or "").replace(";", ","), nota))


def articoli(catalogo):
    """[(cod_fornitore, descrizione, nomev1, {chiave: valore})] del catalogo, dal database."""
    import psycopg2
    sys_path = os.path.join(PROG)
    import sys
    if sys_path not in sys.path:
        sys.path.insert(0, sys_path)
    import arricchimento  # noqa: F401  (legge .env)
    conn = psycopg2.connect()
    with conn.cursor() as cur:
        cur.execute("SELECT m.codice, m.cod_fornitore, m.descrizione, m.nomev1 FROM materiale m WHERE m.catalogo = %s",
                    (catalogo,))
        righe = cur.fetchall()
        cur.execute("SELECT x.codice, x.chiave, x.valore FROM materiale_attributo x JOIN materiale m ON m.codice = x.codice "
                    "WHERE m.catalogo = %s", (catalogo,))
        att = {}
        for c, k, v in cur.fetchall():
            att.setdefault(c, {})[k] = v
    conn.close()
    return [(f, d, v1, att.get(c, {})) for c, f, d, v1 in righe]
