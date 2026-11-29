# -*- coding: utf-8 -*-
"""Catalogo "Georg Fischer" (Georg Fischer Fittings GmbH, +GF+: raccordi filettati in ghisa malleabile e acciaio, neri e
zincati). 990 articoli. I valori vengono dal TESTO della descrizione (origine `descrizione`), dal CODICE solo dove la
descrizione non li ha (origine `codice`, vedi sotto) e dalle pagine del produttore in `georg_fischer_fonti.py` (`sito`).

Come si legge la descrizione: «<figura>-<tipo> <specifiche> <materiale> <finitura> Ø<misure> <maschio/femmina> [sede …]».
  130r-tee …, 90-gomito …, 1a-curva …   il numero iniziale e' la FIGURA +GF+ (numero del modello nel catalogo GF; la Linea del CSV
                                        e' «Figura 130») -> tipo_base «figura 130R», in fondo al nomeV1 e tolto dal nomeV2.
                                        «r» = ridotto (scritto anche nelle misure: Ø1"x1/2"), «a» = variante: restano nella figura.
  Ghisa / Acciaio                       materiale
  Zincato / Nera / Nero                 finitura «zincato» / «nero» (nel nome «ghisa zincata», «acciaio nero»)
  Ø1/2"  Ø1"x1/2"  Ø1.1/4"x1"x1.1/4"     attacco (pollici); Maschio/femmina, Femmina -> maschio_femmina
  Sede Piana / Sede Conica, Destro/sinistro, 90° 45° 30° 15°, Con/Senza Bordo, 2/4 Fori: restano nel nome
Codice fornitore 770 FFF T SS (983 articoli su 984 hanno questa forma): FFF = figura, T = 1 nera / 2 zincata (vale per tutti i
  979 articoli che scrivono la finitura), SS = misura 01…12 = 1/8" 1/4" 3/8" 1/2" 3/4" 1" 1.1/4" 1.1/2" 2" 2.1/2" 3" 4" (vale
  per tutti gli articoli con una misura sola). Usati SOLO per le descrizioni che non scrivono finitura o misura
  («Controdado,un Lato Sfacciato»): origine `codice`.
Casi lasciati nel nome (ambigui): «L.70» della figura 526 (lunghezza senza unita'), «2 Fori/4 Fori» delle flange.
Correzioni (descrizioni vecchie o in inglese, riscritte come le sorelle della stessa Linea):
  «F092 GOMITI GHISA NERI MF 3/8 +GF+» (codice 09201005, l'unico fuori schema; la Linea dice «Figura 1» ma la descrizione
  dice F092 = gomito figura 92: tenuta la figura scritta nella descrizione), «F130 Tee Gh.nero F3"-1"1/2-3"», «F374 Girello
  Gh.nero 1"1/4-3/4"», «F595 Tappo M Ghisa Zinc.1/2"», «Tee, Reducing,with Internal Threads 130 4. 11/2. B Black» (4" x
  1.1/2", nero; il materiale non e' scritto), «Plug, Plain,solid 291 A 1. G Galvanised» (tappo pieno senza bordo, zincato),
  «Union End Taper Seat,with Internal Thread 381 1. G Galvanised» (codolo per bocchettone sede conica, femmina, zincato).
"""
import re

from ..comuni import F
from . import georg_fischer_fonti

RISCRITTE = {   # descrizione originale -> descrizione nella forma delle sorelle
    "F092 GOMITI GHISA NERI MF 3/8 +GF+": '92-gomito Ghisa Nera Ø3/8" Maschio/femmina',
    'F130 Tee Gh.nero F3"-1"1/2-3"': '130r-tee Ghisa Nera Femmina Ø3"x1.1/2"x3"',
    'F130 Tee Gh.nero F 3"-2"-3"': '130r-tee Ghisa Nera Femmina Ø3"x2"x3"',
    'F374 Girello Gh.nero 1"1/4-3/4"': '374-girello Ghisa Nera Ø1.1/4"x3/4"',
    'F595 Tappo M Ghisa Zinc.1/2"': '595-tappo Maschio Ghisa Zincato Ø1/2"',
    "Tee, Reducing,with Internal Threads 130 4. 11/2. B Black": '130r-tee Nero Femmina Ø4"x1.1/2"',
    "Plug, Plain,solid 291 A 1. G Galvanised": '291a-tappo Pieno Senza Bordo Zincato Ø1"',
    "Plug, Plain,solid 291 A 11/4. G Galvanised": '291a-tappo Pieno Senza Bordo Zincato Ø1.1/4"',
    "Union End Taper Seat,with Internal Thread 381 1. G Galvanised": '381-codolo Per Bocchettone Sede Conica Zincato Femmina Ø1"',
    "Controdado,un Lato Sfacciato": "310a-controdado Un Lato Sfacciato",
}
MISURE_CODICE = {"01": '1/8"', "02": '1/4"', "03": '3/8"', "04": '1/2"', "05": '3/4"', "06": '1"', "07": '1.1/4"',
                 "08": '1.1/2"', "09": '2"', "10": '2.1/2"', "11": '3"', "12": '4"'}
CORREZIONI = [
    (r"\bcurva a\b", "curva a"), (r"\bdistribuzione atee\b", "distribuzione a tee"), (r'\ba "y"', "a Y"),
    (r"\bmaschio/femmina\b", "maschio/femmina"), (r"\b(\d) (fori|curve?)\b", r"\1 \2"),
    # «130-raccordo Tee», «180-raccordo Croce», «270-raccordo A Manicotto», «280-raccordo Nipple»: «raccordo» non aggiunge nulla
    # (le figure sorelle 130r/240/245 scrivono solo «tee», «manicotto», «nipple»); resta «raccordo sorpasso» (85)
    (r"^raccordo (?:a )?(tee|croce|manicotto|nipple)\b", r"\1"),
    (r"\bl\.(\d+)\b", r"L.\1"),
]
POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'


def _pollici(t):
    t = t.rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def analizza(cod, descr):
    d = " ".join(descr.split())
    d = RISCRITTE.get(d, d)
    at = {}
    m = re.match(r"(\d+[a-z]*)-(.*)$", d, re.I)
    figura, s = (m.group(1).upper(), m.group(2)) if m else ("", d)
    s = s.lower()
    for a, b in CORREZIONI:
        s = re.sub(a, b, s)

    # --- materiale e finitura: «ghisa zincato» -> «in ghisa zincata» ------------------------------------------------------
    mat = re.search(r"\b(ghisa|acciaio)\b", s)
    fin = re.search(r"\b(zincat[oa]|ner[oa])\b", s)
    if mat:
        at["materiale"] = F(mat.group(1))
    if fin:
        at["finitura"] = F("zincato" if fin.group(1).startswith("zinc") else "nero")
    if mat or fin:
        s = re.sub(r"\s*\b(?:ghisa|acciaio)\b", "", s)
        s = re.sub(r"\s*\b(?:zincat[oa]|ner[oa])\b", "", s)
        pezzo = (mat.group(1) if mat else "")
        if fin:
            f = "zincat" if fin.group(1).startswith("zinc") else "ner"
            pezzo += (" " if pezzo else "") + f + ("a" if mat and mat.group(1) == "ghisa" else "o")
        dopo = " in " + pezzo if mat else " " + pezzo
    else:
        dopo = ""

    # --- attacchi in pollici --------------------------------------------------------------------------------------------
    mo = re.search(r'ø(%s(?:x%s)*)' % (POLL, POLL), s)
    if mo:
        parti = mo.group(1).split("x")
        at["attacco"] = F(" x ".join(parti), num=_pollici(parti[0]), unita='"')
        s = s.replace(mo.group(0), "Ø" + mo.group(1))
    # «300-tappo Femmina … Ø1/2" Femmina»: la seconda «femmina» ripete la prima
    s = re.sub(r"^(\w+ (maschio|femmina)\b.*?)\s+\2$", r"\1", s)
    mf = re.findall(r"\b(maschio|femmina)(?:/(maschio|femmina))?\b", s)
    if len(mf) == 1:
        a, b = mf[0]
        at["maschio_femmina"] = F(a + ("/" + b if b else ""))

    # --- dal codice: solo dove la descrizione non lo scrive -----------------------------------------------------------------
    mc = re.fullmatch(r"770(\d{3})([12])(\d{2})", cod)
    if mc:
        if "finitura" not in at:
            at["finitura"] = F({"1": "nero", "2": "zincato"}[mc.group(2)], "codice")
            dopo += " " + {"1": "nero", "2": "zincato"}[mc.group(2)]
        if "attacco" not in at and mc.group(3) in MISURE_CODICE:
            p = MISURE_CODICE[mc.group(3)]
            at["attacco"] = F(p, "codice", _pollici(p), '"')
            s += " Ø" + p

    # --- nome: tipo + specifiche, poi materiale/finitura, poi figura ---------------------------------------------------------
    m2 = re.search(r"\s(?:maschio|femmina|Ø)", s)
    if dopo:
        s = (s[:m2.start()] + dopo + s[m2.start():]) if m2 else s + dopo
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"\b([xy])\b(?=\s|$)", lambda m: m.group(1).upper(), s)
    nome = s[:1].upper() + s[1:]
    if figura:
        at["tipo_base"] = F("figura " + figura)
        nome += ", figura " + figura
    return nome, georg_fischer_fonti.integra(cod, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMBIGUI = [
    (r"\b([24] fori)\b", "«%s» della flangia: numero dei fori, non c'e' un attributo: lasciato nel nome"),
    (r"\b(L\.\d+),", "«%s» della figura 526 senza unita' (mm?): nessuna lunghezza, lasciato nel nome"),
]
_analizza_base = analizza


def analizza(cod, descr):
    nome, at = _analizza_base(cod, descr)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI)
    return nome, at
