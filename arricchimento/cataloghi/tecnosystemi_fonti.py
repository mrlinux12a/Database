# -*- coding: utf-8 -*-
"""Dati dal sito www.tecnosystemi.com per il catalogo «Tecnosystemi» (letto il 2026-11-26 con fonti/scrape_tecnosystemi.py:
solo le pagine prodotto dei marchi Smart Clima, Toolsplit e Showgas; dati per codice in tecnosystemi_fonti_dati.py,
generato da fonti/genera_tecnosystemi_dati.py). Nessun PDF aperto (schede tecniche, certificazioni).

Collegamento CODICE PER CODICE: ogni pagina prodotto elenca i «Modelli a disposizione» con il codice (= codice fornitore
del catalogo: 11120072, N11120072, B-11130062, SCD100317...) e una tabellina «CHIAVE / valore». Si usano:
  * UNITA' delle misure che il catalogo scrive senza unita' («Bacinella … 1100x550», «Tappetino … 330 X 330 X 10»,
    «Mensola … L.430», «Guscio H720», «Piano supplementare H 400»): si aggiunge «mm» solo se la riga del codice ha gli
    STESSI numeri in colonne «[mm]» (A/B/C/H/L/DIMENSIONI…), come in Tecnogas; numeri diversi = misura lasciata nel nome;
  * canaline (nomi «Canalina …»): «A [mm]» x «B [mm]» = sezione -> dimensioni;
  * «COLORE» -> colore (se il catalogo non lo scrive), «PESO [kg]» -> peso, «SPESSORE [mm]» -> spessore;
  * «LINE»: il sito scrive «EKON LINE» dove il catalogo scrive «Eco Line» (nome diverso: frase di ambiguita').
Fatti della PAGINA (righe «•» delle CARATTERISTICHE TECNICHE), validi per i codici della pagina, solo se la pagina ne ha
UNO del tipo: temperatura di esercizio (non se la pagina ne ha due, «colorati»), materiale («PVC rigido…», «Materiale
plastico…», «Realizzata in lamiera elettrozincata», «Materiale: nylon caricato vetro», «Tubo rame Cu-DHP secondo EN
12735-1» -> anche normativa), alimentazione «230 V – 50 Hz». Le pagine-kit (supporti Infinity con basi, bacinella, cavo)
hanno piu' materiali (basi in lamiera, bacinella in ABS): nessun materiale.
NON usati: quote A/B/C/D… delle altre tabelle (significato non scritto), «PORTATA [kg]» (carico, nessun attributo),
tabelle trasposte (tubi in rame con «SPESSORE GUAINA», «PRESSIONE DI SCOPPIO»: non lette a coppie).
"""
import re

from ..comuni import F, numero

try:
    from .tecnosystemi_fonti_dati import DATI
except ImportError:                      # dati non ancora generati
    DATI = {}

MAT = [(r"^PVC rigido\b", "PVC rigido"), (r"^(?:In )?[Mm]ateriale plastico\b", "materiale plastico"),
       (r"^Realizzat[oa] in (lamiera elettrozincata|lamiera zincata|polistirolo antiurto|acciaio inox|alluminio|"
        r"plastica ABS|ABS|polipropilene|gomma(?: naturale)?(?: vulcanizzata)?(?: SBR)?)\b", None),
       (r"^Lamiera elettrozincata$", "lamiera elettrozincata"), (r"^Materiale: ([\w ]+)$", None),
       (r"^Tubo rame Cu-DHP\b", "rame Cu-DHP")]


def _num(v):
    try:
        return numero(v)
    except (ValueError, AttributeError):
        return None


def _mm_valori(riga):
    out = set()
    for k, v in riga.items():
        if "[mm]" in k or k in ("H[mm]",):
            for x in re.findall(r"\d+(?:[.,]\d+)?", v):
                out.add(_num(x))
    return out


def integra(cod, nome, at, amb):
    d = DATI.get(cod)
    if not d:
        return nome, at
    url, titolo, desc, riga, bullet = d
    mm = _mm_valori(riga)
    # --- unita' delle misure senza unita' (stessi numeri sul sito) ---------------------------------------------------------
    m = re.search(r"(?<![\w.,])(\d+(?:x\d+){1,2})(?!\s?(?:mm|cm|m)\b)(?![\w.]|,\d)", nome)
    if m and mm:
        nums = [_num(x) for x in m.group(1).split("x")]
        if all(n in mm for n in nums):
            nome = nome[:m.end()] + " mm" + nome[m.end():]
            at["dimensioni"] = F(m.group(1).replace("x", " x ") + " mm", "sito", None, None, url)
        else:
            amb.append("Misure «%s» senza unita' (sul sito altri numeri): lasciate nel nome" % m.group(1))
    m = re.search(r"\bL\.(\d+)(?!\s?(?:mm|cm|m)\b)(?!\d|,\d)", nome)
    if m:
        l = _num(m.group(1))
        if l in mm:                                   # lo stesso numero in una colonna «[mm]» della riga del codice
            nome = nome[:m.start()] + "lunghezza %s mm" % m.group(1) + nome[m.end():]
            at["lunghezza"] = F(m.group(1) + " mm", "sito", l, "mm", url)
    m = re.search(r"\bH\.(\d+)(?!\s?(?:mm|cm|m)\b)(?!\d|,\d)", nome)
    if m:
        h = _num(m.group(1))
        sito = [_num(v) for k, v in riga.items() if k in ("H [mm]", "H[mm]", "ALTEZZA [mm]")]
        if h in sito or (h in mm and not sito):
            nome = nome[:m.start()] + "altezza %s mm" % m.group(1) + nome[m.end():]
            at["altezza"] = F(m.group(1) + " mm", "sito", h, "mm", url)
    # --- canaline: sezione A x B ------------------------------------------------------------------------------------------
    if re.match(r"(?i)canalina\b", nome) and "A [mm]" in riga and "B [mm]" in riga and "dimensioni" not in at:
        a, b = riga["A [mm]"], riga["B [mm]"]
        if re.fullmatch(r"\d+", a) and re.fullmatch(r"\d+", b):
            at["dimensioni"] = F("%s x %s mm (sezione A x B)" % (a, b), "sito", None, None, url)
    # --- colore, peso, spessore ---------------------------------------------------------------------------------------------
    if "COLORE" in riga and "colore" not in at:
        at["colore"] = F(riga["COLORE"].lower(), "sito", None, None, url)
    p = riga.get("PESO [kg]")
    if p and _num(p) is not None:
        at["peso"] = F(p + " kg", "sito", _num(p), "kg", url)
    s = riga.get("SPESSORE [mm]")
    if s and "spessore" not in at and _num(s) is not None:
        at["spessore"] = F(s + " mm", "sito", _num(s), "mm", url)
    line = riga.get("LINE", "")
    if line == "EKON LINE" and "Eco Line" in nome:
        amb.append("Versione «Eco Line» nel catalogo, «EKON LINE» sul sito: lasciato «Eco Line»")
    # --- fatti della pagina -------------------------------------------------------------------------------------------------
    temp = [b for b in bullet if b.lower().startswith("temperatura di esercizio")]
    if len(temp) == 1 and "temperatura" not in at:
        m = re.search(r"(-?\s?\d+)\s?°C\s?/\s?\+?\s?(\d+)\s?°C", temp[0])
        if m:
            a, b = m.group(1).replace(" ", ""), m.group(2)
            at["temperatura"] = F("%s÷%s °C" % (a, b), "sito", float(b), "°C", url)
    mats = []
    for b in bullet:
        for rx, v in MAT:
            m = re.search(rx, b)
            if m:
                v = v or m.group(1).lower()
                v = re.sub(r"\babs\b", "ABS", v).replace("sbr", "SBR")
                if len(v.split()) <= 4:
                    mats.append((v, b))
                break
    if len(mats) == 1 and "materiale" not in at:
        at["materiale"] = F(mats[0][0], "sito", None, None, url)
        m = re.search(r"\bsecondo (EN [\d-]+)", mats[0][1])
        if m and "normativa" not in at:
            at["normativa"] = F(m.group(1), "sito", None, None, url)
    ali = [b for b in bullet if re.match(r"(?i)(?:alimentazione|tensione di alimentazione)\b", b)]
    if len(ali) == 1 and re.search(r"(?i)cavo (?:scaldante|riscaldante)|pompa|elettric|elettronic|termostat|elettrovalvola|"
                                    r"bobina|purificatore|sollevatore", nome):
        m = re.search(r"(\d{2,3})\s?V\b", ali[0])
        if m and "tensione" not in at:
            at["tensione"] = F(m.group(1) + " V", "sito", float(m.group(1)), "V", url)
        m = re.search(r"(\d{2})\s?Hz\b", ali[0])
        if m and "frequenza" not in at:
            at["frequenza"] = F(m.group(1) + " Hz", "sito", float(m.group(1)), "Hz", url)
    return nome, at
