# -*- coding: utf-8 -*-
"""Dati dal sito www.dabpumps.com per il catalogo «DAB Pumps» (letto il 2026-11-26 con fonti/scrape_dab.py: 229 pagine
/it_it/prodotti/catalogo/…, testo in fonti/dabpumps_com/pagine.json). Nessun PDF aperto (schede tecniche, manuali,
dichiarazioni di conformita').

Il sito NON ha tabelle per codice: ogni pagina e' una GAMMA (Evosta 2, Evoplus, Pulsar, Feka VS, 4GG…) con un riquadro
«Caratteristiche / Specifiche tecniche» a coppie valore / ETICHETTA. Il collegamento e' per GAMMA: il modello del catalogo
(tipo_base, nomeV1) -> pagina con la tabella `PAGINE` (regex sul nomeV1 in minuscolo, la prima che combacia). Si usano solo
i dati che valgono per tutta la gamma:
  * «TEMPERATURA DEL LIQUIDO» (anche «CAMPO DI TEMPERATURA DEL LIQUIDO», «… POMPATO») -> temperatura;
  * «PRESSIONE DI ESERCIZIO» (anche «… MASSIMA», «PRESSIONE NOMINALE») -> pressione (solo un numero in bar);
  * «GRADO DI PROTEZIONE» (anche «… DEL MOTORE», «… DELLA POMPA») -> grado_ip; «CLASSE DI ISOLAMENTO» -> classe_isolamento;
  * «CERTIFICAZIONI» -> normativa.
NON usati: «PORTATA» e «PREVALENZA» (campo di tutta la gamma, non del modello), profondita' di immersione, passaggio
libero, sabbia disciolta, protocolli, «CONNESSIONE DI MANDATA» (puo' cambiare con il modello); i testi descrittivi.
Pagine con dati diversi per versioni (Evosta 2 / SAN / SOL) sono pagine diverse: ognuna per il suo modello.
"""
import json
import os
import re

from ..comuni import F, numero

_PAG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonti", "dabpumps_com", "pagine.json")
BASE = "https://www.dabpumps.com/it_it/prodotti/catalogo/"
PAGINE = [   # (regex sul nomeV1 minuscolo, pagina)
    (r"\bevosta2? 2?.*\bsan\b.*\(r1/2\"\)|evosta2 11/85", "evosta-circolatori/evosta-2-san-v-evosta-2-san"),
    (r"\bevosta2? .*\bsol\b", "evosta-circolatori/evosta-2-sol"),
    (r"\bevosta2? .*\bsan\b", "evosta-circolatori/evosta-2-san"),
    (r"\bevosta 3\b", "evosta-circolatori/evosta-3"),
    (r"\bevosta 2\b", "evosta-circolatori/evosta-2"),
    (r"\bevoplus small san\b", "evoplus-circolatori/evoplus-small-san"),
    (r"\bevoplus small\b", "evoplus-circolatori/evoplus-small"),
    (r"\bevoplus san\b", "evoplus-circolatori/evoplus-san"),
    (r"\bevoplus\b", "evoplus-circolatori/evoplus"),
    (r", vs \d", "va/vs"),
    (r", dcp2e |, dcp2-ge .*ngdrive|ngdrive.*, dcp2", "cme-cm-ge-cpe-cp-ge-dcme-dcm-ge-dcpe-dcp-ge/dcp2e-dcp2-ge---ngdrive"),
    (r"ngdrive.*, (?:cp2e|cp2-ge) ", "cme-cm-ge-cpe-cp-ge-dcme-dcm-ge-dcpe-dcp-ge/cp2e-cp2-ge---ngdrive"),
    (r"mce\d+.*, (?:cp2e|cp2-ge) ", "cme-cm-ge-cpe-cp-ge-dcme-dcm-ge-dcpe-dcp-ge/cp2e-cp2-ge---mce-c"),
    (r", (?:dcpe|dcp-ge) ", "cme-cm-ge-cpe-cp-ge-dcme-dcm-ge-dcpe-dcp-ge/dcpe-dcp-ge---mce-c"),
    (r", (?:cpe|cp-ge) ", "cme-cm-ge-cpe-cp-ge-dcme-dcm-ge-dcpe-dcp-ge/cpe-cp-ge---mce-c"),
    (r", (?:dcp2|dcp2-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/dcp2-dcp2-g"),
    (r", (?:cp2|cp2-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/cp2-cp2-g"),
    (r", (?:dcm2|dcm2-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/dcm2-dcm2-g"),
    (r", (?:cm2|cm2-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/cm2-cm2-g"),
    (r", (?:dcp|dcp-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/dcp-dcp-g"),
    (r", (?:cp|cp-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/cp-cp-g"),
    (r", (?:dcm|dcm-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/dcm-dcm-g"),
    (r", (?:cm|cm-g) \d", "cm-cm-g-cm2-cm2-g-cp-cp-g-cp2-cp2-g-dcm-dcm-g-dcm2-dcm2-g-dcp-dcp-g-dcp2-dcp2-g/cm-cm-g"),
    (r", dklpe ", "klm-klp/dklpe-ngdrive"), (r", klpe ", "klm-klp/klpe-ngdrive"),
    (r", (?:dklm|dklp) ", "klm-klp/dklm-dklp"), (r", (?:klm|klp) ", "klm-klp/klm-klp"), (r", (?:alm|alp) ", "alm-alp/alm-alp"),
    (r"\besybox mini\b", "esybox-line/esybox-mini-3"), (r"\besybox max\b", "esybox-line/esybox-max"),
    (r"\besybox diver\b", "esybox-line/esybox-diver"), (r"\besybox pop\b", "esybox-line/esybox_pop"),
    (r", esybox$|\besybox sistema", "esybox-line/esybox"),
    (r", jet(?:inox)? \d+ .*control-d", "jet/jet-control-d"),
    (r", jet (?:151|251)\b", "jet/jet-151-jet-251"), (r", jet (?:200|300)\b", "jet/jet-200-jet-300"),
    (r", jetcom\b", "jet/jet-com"), (r", jetinox\b", "jet/jet-inox"), (r", jet \d", "jet/jet"),
    (r", aquajet-inox\b", "jet/aquajet-inox"), (r", aquajet\b", "jet/aquajet"),
    (r", euroinox .*control-d gset", "euro/euro-inox-control-d-gset"), (r", euroinox .*control-d", "euro/euro-inox-control-d"),
    (r", euroinox\b", "euro/euro-inox"), (r", eurocom\b", "euro/euro-com"), (r", euro \d", "euro/euro"),
    (r", multi inox\b", "euro/multi-inox"), (r", kps\b", "kpf-kps/kps"), (r", kpf\b", "kpf-kps/kpf"),
    (r", divertron\b", "divertron/divertron"), (r", dtron2\b", "dtron/dtron-2"), (r", dtron3\b", "dtron/dtron-3"),
    (r", divertek\b", "divertek/divertek"), (r", pulsar dry\b", "pulsar/pulsar-dry"), (r", pulsar\b", "pulsar/pulsar"),
    (r", drenag fx\b", "fx/fx-drenag"), (r", drenag 1[02]00\b", "drenag/drenag-1000-drenag-1200"),
    (r", feka fxc\b", "fx/fx-feka-c"), (r", feka fxs\b", "fx/fx-feka-s"), (r", feka fx ?v\b", "fx/fx-feka-v"),
    (r", grinder fx\b", "fx/fx-grinder"), (r", verty nova\b", "nova/verty-nova"), (r", nova up \d+m-ae\b", "nova/nova-up-mae"),
    (r", nova up\b", "nova/nova-up"), (r", nova \d", "nova/nova"), (r", feka vs grinder\b", "feka/feka-vs-grinder"),
    (r", feka vs\b", "feka/feka-vs"), (r", feka bvp\b", "feka/feka-bvp"), (r", feka \d", "feka/feka"),
    (r", 4gg\b", "motore-sommerso-per-pozzo-da-4-pollici/4gg"), (r", 4gx\b", "motore-sommerso-per-pozzo-da-4-pollici/4gx"),
    (r", 4ol\b", "motore-sommerso-per-pozzo-da-4-pollici/4ol"), (r", 6gf\b", "motore-sommerso-per-pozzo-da-6-pollici/6gf"),
    (r", 6gx\b", "motore-sommerso-per-pozzo-da-6-pollici/6gx"), (r", tr6", "motore-sommerso-riavvolgibile/tr-06"),
    (r", tr8", "motore-sommerso-riavvolgibile/tr-08"), (r", tr10", "motore-sommerso-riavvolgibile/tr-10"),
    (r", micra hs\b", "micra/micra-hs"), (r", micra \d", "micra/micra"),
    (r", genix vt\b", "genix---stazioni-di-sollevamento/genix-vt"), (r", genix wl\b", "genix---stazioni-di-sollevamento/genix-wl"),
    (r", genix\b", "genix---stazioni-di-sollevamento/genix"), (r", novabox\b", "novabox---stazioni-di-sollevamento/novabox"),
    (r", ngdrive\b", "inverter/ngdrive"), (r", adac\b", "inverter/adac"), (r", mce/c\b", "inverter/mce-c"),
    (r", mce/p\b", "inverter/mce-p"), (r", control-d gset\b", "on-off-controller/control-d-gset"),
    (r", control-d\b", "on-off-controller/control-d"), (r", quickpress\b", "on-off-controller/quick-press"),
    (r"\bngpanel\b", "quadro-elettrico/ngpanel"),
]
_RX = [(re.compile(a), b) for a, b in PAGINE]
_DATI = None


def _carica():
    global _DATI
    if _DATI is None:
        _DATI = {}
        try:
            with open(_PAG, encoding="utf-8") as f:
                pagine = json.load(f)
        except OSError:
            pagine = []
        for p in pagine:
            t = p["testo"]
            i = next((k for k, r in enumerate(t) if r in ("Caratteristiche tecniche", "Specifiche tecniche")), None)
            if i is None:
                continue
            spec = {}
            k = i + 1
            while k + 1 < len(t) and len(spec) < 12:
                val, lab = t[k], t[k + 1]
                if lab.isupper() and len(lab) > 3 and not val.isupper() or (lab.isupper() and re.match(r"IP|F$|[A-H]$", val)):
                    spec[lab] = val
                    k += 2
                else:
                    break
            _DATI[p["url"].split("/catalogo/")[1]] = (p["url"], spec)
    return _DATI


def integra(cod, nome, at, amb, serie=""):
    n = nome.lower()
    pag = next((b for rx, b in _RX if rx.search(n)), None)
    if not pag:
        return nome, at
    d = _carica().get(pag)
    if not d:
        return nome, at
    url, spec = d
    for lab, val in spec.items():
        if "TEMPERATURA" in lab and "AMBIENTE" not in lab and "temperatura" not in at:
            m = re.search(r"(-?\s?\+?\d+)\s?°\s?C.*?(?:a|÷|/)\s?\+?\s?(\d+)\s?°\s?C", val) or re.search(r"^\+?\s?(\d+)\s?°\s?C$", val)
            if m and m.lastindex == 2:
                a = m.group(1).replace(" ", "").replace("+", "")
                at["temperatura"] = F("%s÷%s °C" % (a, m.group(2)), "sito", float(m.group(2)), "°C", url)
            elif m:
                at["temperatura"] = F("max %s °C" % m.group(1), "sito", float(m.group(1)), "°C", url)
        elif lab.startswith("PRESSIONE") and "INGRESSO" not in lab and "DIFFERENZIALE" not in lab and "pressione" not in at:
            m = re.match(r"(\d+(?:[.,]\d+)?)\s?bar\b", val)
            if m:
                at["pressione"] = F(m.group(1) + " bar", "sito", numero(m.group(1)), "bar", url)
        elif lab.startswith("GRADO DI PROTEZIONE") and "grado_ip" not in at:
            m = re.match(r"IP\s?(X?\d+)", val)
            if m:
                at["grado_ip"] = F("IP" + m.group(1), "sito", None, None, url)
        elif lab == "CLASSE DI ISOLAMENTO" and "classe_isolamento" not in at and re.fullmatch(r"[A-H]", val):
            at["classe_isolamento"] = F("classe " + val, "sito", None, None, url)
        elif lab == "CERTIFICAZIONI" and "normativa" not in at:
            at["normativa"] = F(val, "sito", None, None, url)
    return nome, at
