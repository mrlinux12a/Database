# -*- coding: utf-8 -*-
"""Dati dal sito www.plasson.it per il catalogo «Plasson» (letto il 2026-11-26 con fonti/scrape_plasson.py: 249 pagine di
famiglia delle sezioni Compressione, Elettrofusione e Ghisa; dati per codice in plasson_fonti_dati.py, generato da
fonti/genera_plasson_dati.py). Nessun PDF aperto (schede tecniche e certificati sono PDF).

Collegamento CODICE PER CODICE: la «TABELLA DIMENSIONI» visibile della pagina di famiglia ha una riga per «Cod. Mistral»
(= codice fornitore del catalogo): 1.728 codici su 1.763. Si usano solo le colonne con un significato chiaro:
  * «PN» -> pn (se il catalogo non lo scrive; se lo scrive diverso: contraddizione, valore non inserito);
  * «SDR» -> sdr solo se e' un numero solo (i raccordi elettrici scrivono «7,4÷17», «11÷33»: SDR dei TUBI su cui si
    saldano, non del raccordo: non usato);
  * «MOP» -> pressione «MOP 5 bar» (pressione massima di esercizio per il gas);
  * «peso (kg)» -> peso;
  * «DN» -> dn se il catalogo non lo scrive (collari per tubi in acciaio/ghisa, giunti, guarnizioni);
  * la lettera del filetto nell'intestazione della colonna delle misure («dxR», «dxRp», «dxRp/Rc», «RxG», «dxG»…) ->
    filettatura «R», «Rp», «Rp/Rc», «G» (solo per gli articoli con un attacco filettato);
  * prima misura della stessa colonna («d», «dxR», «dxd1», «Dmin-Dmax»…) confrontata con il Ø del catalogo: se e' diversa
    -> contraddizione, Ø del catalogo tolto (AMBIGUE);
  * serie «P7 - BIANCO & NERO»: gamma (tipo_base «Bianco & Nero», origine sito) degli articoli in PP che il catalogo scrive
    senza gamma.
NON usati: le «schede» per codice dentro un commento HTML (Materiale «PE100», «Pack 440», «D. Nom. Principale 20» uguali
per prodotti diversi: valori segnaposto non mostrati sulla pagina), le quote dei disegni (A, E, H, L, l, z...), le
colonne «D tubi PVC / De tubi GHISA / De tubi acciaio» delle fasce di riparazione.
"""
import re

from ..comuni import F, numero
from .plasson_fonti_dati import DATI


def _num(v):
    m = re.match(r"\s*(\d+(?:[.,]\d+)?)", v or "")
    return numero(m.group(1)) if m else None


def integra(cod, nome, at, amb):
    d = DATI.get(cod)
    if not d:
        return nome, at
    url, serie, famiglia, col = d
    # --- PN --------------------------------------------------------------------------------------------------------------
    pn = col.get("PN", "").replace("*", "").strip()
    if pn and re.fullmatch(r"\d+(?:,\d+)?(?:-\d+)?", pn):
        sito = "PN" + pn.replace("-", "/")
        cat = set(re.findall(r"\d+(?:,\d+)?", at["pn"]["valore"])) if "pn" in at else set()
        if "pn" not in at:
            at["pn"] = F(sito, "sito", numero(pn.split("-")[-1]), "PN", url)
        elif not cat & set(pn.split("-")):         # «PN16» / «PN10-16» (foratura per i due) non si contraddicono
            amb.append("PN «%s» nel catalogo, «%s» sul sito: PN non inserito" % (at["pn"]["valore"], sito))
            at.pop("pn")
    # --- SDR (solo un numero) ------------------------------------------------------------------------------------------------
    sdr = col.get("SDR", "").replace("*", "").strip()
    if sdr and re.fullmatch(r"\d+(?:,\d+)?", sdr):
        if "sdr" not in at:
            at["sdr"] = F("SDR " + sdr, "sito", numero(sdr), "SDR", url)
        elif at["sdr"]["num"] != numero(sdr):
            amb.append("SDR «%s» nel catalogo, «SDR %s» sul sito: SDR non inserito" % (at["sdr"]["valore"], sdr))
            at.pop("sdr")
    # --- MOP, peso, DN -------------------------------------------------------------------------------------------------------
    mop = col.get("MOP", "").strip()
    if re.fullmatch(r"\d+(?:,\d+)?", mop) and "pressione" not in at:
        at["pressione"] = F("MOP %s bar" % mop, "sito", numero(mop), "bar", url)
    peso = col.get("peso (kg)", "").strip()
    if re.fullmatch(r"\d+(?:,\d+)?", peso):
        at["peso"] = F(peso + " kg", "sito", numero(peso), "kg", url)
    dn = col.get("DN", "").strip()
    if re.fullmatch(r"\d+", dn) and "dn" not in at:
        at["dn"] = F("DN" + dn, "sito", float(dn), "DN", url)
    # --- filettatura dalla colonna delle misure --------------------------------------------------------------------------------
    chiave = next((k for k in col if re.fullmatch(r"(?:d|dn)?(?:x?(?:Rp1|Rp|Rc|R1|R|G1|G|d1|d|DN|Dmin-Dmax|n))+(?:/Rc)?", k)
                   and k not in ("d", "D", "DN")), None)
    if chiave and "attacco" in at:
        lettere = []
        for x in re.findall(r"Rp/Rc|Rp|Rc|R|G", chiave):
            if x not in lettere:
                lettere.append(x)
        if lettere:
            at["filettatura"] = F(", ".join(lettere), "sito", None, None, url)
    # --- Ø del catalogo contro la prima misura del sito -----------------------------------------------------------------------
    mis = next((col[k] for k in ("d", "dxR", "dxRp", "dxd1", "dxd1xd", "dxRpxd", "dxRxd", "dxG", "dxDN", "dxn", "Dmin-Dmax",
                                 "dxRp/Rc", "dxDmin-Dmax", "dxRpxRp") if k in col), None)
    if mis and "diametro" in at and at["diametro"]["num"] is not None:
        m = re.match(r"\s*(\d+(?:,\d+)?)", mis)
        if m and numero(m.group(1)) != at["diametro"]["num"]:
            amb.append("Ø «%s» nel catalogo, «%s» sul sito: Ø non inserito" % (at["diametro"]["valore"], mis))
            at.pop("diametro")
    # --- gamma Bianco & Nero -----------------------------------------------------------------------------------------------------
    if serie == "P7 - BIANCO & NERO" and "tipo_base" not in at and re.search(r"\bin polipropilene\b", nome):
        at["tipo_base"] = F("Bianco & Nero", "sito", None, None, url)
    return nome, at
