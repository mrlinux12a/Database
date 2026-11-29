# -*- coding: utf-8 -*-
"""Dati dal sito www.ercos.it per il catalogo «Ercos - Ponsi» (origine `sito`, fonte = pagina del prodotto).

Come sono stati letti: fonti/scrape_ercos.py legge le pagine prodotto HTML (/it/prodotto/<nome>-<codice>) e, per i
prodotti con varianti (finitura, misura, dimensione...), la stessa richiesta che fa la pagina quando si sceglie una
variante: per ogni variante il sito da' il CODICE (= codice fornitore del catalogo), i valori scelti («Misura: 700x1600mm»)
e le «Caratteristiche tecniche» («• Materiale: Composito di Marmo», «• PxL: 700x1600mm», «• Attacchi: 1/2"G»...).
fonti/genera_ercos_dati.py tiene solo i codici del catalogo -> ercos_ponsi_fonti_dati.py. Nessun PDF aperto (schede
tecniche e istruzioni sono PDF).

Che cosa si usa, SOLO per il codice che il sito elenca (collegamento esatto, codice per codice):
  * UNITA' delle misure scritte senza unita' nel catalogo: «70x160» del piatto doccia e' in cm se il sito per quel codice
    da' «700x1600mm» (numeri x10), in mm se da' gli stessi numeri; «L.600» / «H.1600» idem con le misure della scheda.
    Il valore dell'attributo (dimensioni/larghezza/altezza) e' quello del sito (origine `sito`); se il sito non ha la
    misura o ne da' un'altra, la misura resta nel nome senza unita' (AMBIGUE).
  * Dimensioni dal sito quando il catalogo non ne scrive: solo dal valore del SELETTORE della variante («Misura»,
    «Dimensione»), non dal testo libero della scheda (le schede delle varianti sono spesso copiate: la variante grafite
    del piatto Stone scrive «Finitura: Sabbia Opaco»).
  * Materiale («Materiale: …», anche «… in acciaio inox») se il catalogo non lo scrive; «metallo» non si usa (generico).
    Se il catalogo scrive un altro materiale, non si inserisce nulla e si scrive l'ambiguita'.
  * Attacco «1/2"G» delle doccette e dei flessibili -> attacco 1/2" (filettatura G).
  * Installazione («Installazione: Appoggio o a filo pavimento» dei piatti doccia), foro di scarico del piatto
    («Foro piatto doccia Ø 90mm») -> scarico.
Non usati: finitura della scheda (copiata tra le varianti), numero di funzioni/getti (il sito si contraddice: «Doccetta
tonda in ABS, 3 funzioni» con «Funzioni: 2»; nessun attributo), testo di presentazione.
"""
import re

from ..comuni import F, it, numero

try:
    from .ercos_ponsi_fonti_dati import DATI
except ImportError:          # dati non ancora generati
    DATI = {}

MAT = [(r"truciolare", "truciolare"), (r"composito di marmo", "composito di marmo"),(r"acciaio inox|inox", "acciaio inox"), (r"acciaio", "acciaio"),(r"\babs\b", "ABS"),
       (r"ottone", "ottone"), (r"ceramica", "ceramica"), (r"marmoresina", "marmoresina"), (r"acrilico", "acrilico"),
       (r"polipropilene", "polipropilene"), (r"alluminio", "alluminio"), (r"cristallo", "cristallo"), (r"vetro", "vetro"),
       (r"\bmdf\b", "MDF"), (r"nobilitato", "nobilitato"), (r"resina", "resina"), (r"termoindurente", "termoindurente"),
       (r"duroplast", "duroplast")]
N = r"\d+(?:[.,]\d+)?"


def _num(x):
    return numero(x.replace(".", ",")) if "." in x and "," not in x else numero(x)


def _misure_sito(d):
    """Tutti i numeri in mm che il sito da' per il codice: selettore (affidabile) e righe della scheda."""
    sel, testo = [], []
    for k, v in d["valori"].items():
        if re.search(r"misura|dimension|lunghezza|larghezza", k, re.I):
            sel += [_num(x) for x in re.findall(N, v or "")]
    for r in d["righe"]:
        if re.match(r"(?i)(?:dimensioni|misure|soffione|pxl|lxp|lxh|l|h|p|a|b|larghezza|altezza|profondit\w+|lunghezza|ingombro)\b[^:]*:", r) \
                and re.search(r"mm|cm", r):
            fatt = 10 if re.search(r"\bcm\b", r) else 1
            testo += [_num(x) * fatt for x in re.findall(N, r.split(":", 1)[1])]
    return sel, testo


def integra(cod, nome, at, amb):
    d = DATI.get(cod)
    if not d:
        return nome, at
    url = d["url"]
    righe = d["righe"]
    kv = {}
    for r in righe:
        if ":" in r:
            k, v = r.split(":", 1)
            kv.setdefault(k.strip().lower(), v.strip())
    sel, testo = _misure_sito(d)
    tutte = sel + testo

    # --- misure senza unita' nel nome: AxB(xC) -------------------------------------------------------------------------
    m = re.search(r"(?<![\w.,Ø])(%s)x(%s)(?:x(%s))?(?!\s?(?:mm|cm)\b)(?![\w.]|,\d)" % (N, N, N), nome)
    if m:
        cat = [_num(g) for g in m.groups() if g]
        for fatt, un in ((1, "mm"), (10, "cm")):
            if all(any(abs(c * fatt - s) < 0.01 for s in tutte) for c in cat):
                testo_nome = " x ".join(g for g in m.groups() if g) + " " + un
                nome = nome[:m.start()] + testo_nome + nome[m.end():]
                val = " x ".join(it(c * fatt) for c in cat) + " mm"
                if re.search(r"(?i)soffione\s+$", nome[:m.start()]) and not nome.lower().startswith("soffione"):
                    val += " (soffione)"            # colonne doccia: «Soffione: acciaio inox, 250x250mm»
                at["dimensioni"] = F(val, "sito", cat[0] * fatt, "mm", url)
                break
        else:
            amb.append("Misure «%s» senza unita': il sito per %s non da' le stesse misure (%s); lasciate nel nome"
                       % (m.group(0), cod, ", ".join(it(x) for x in tutte) or "nessuna"))
    # --- L.600, H.1600 ---------------------------------------------------------------------------------------------------
    for lett in ("L", "H"):
        m = re.search(r"\b%s\.(%s)(?![\w.]|,\d|\s?(?:mm|cm)\b)" % (lett, N), nome)
        if not m:
            continue
        c = _num(m.group(1))
        mobile = re.match(r"(?i)(?:base|top|consolle|cassetto|colonna|vano|pensile|specchio|lavabo|porta salviette)\b", nome)
        for fatt, un in ((1, "mm"), (10, "cm")):
            # misura nominale: i mobili e i lavabi hanno sul sito la misura reale («L.600» = 595 mm, «L.600» = 610 mm)
            toll = 0.021 * c * fatt if mobile else 0.01
            vicine = [s for s in tutte if abs(c * fatt - s) <= toll]
            if not vicine:
                continue
            v = c * fatt
            ing = kv.get("ingombro") or kv.get("misure") or ""
            ing_mm = re.sub(r"\s*x\s*", " x ", ing.replace("mm", "").strip()) + " mm" if re.match(
                r"%s(?:\s?x\s?%s)+\s?mm$" % (N, N), ing) else None
            if lett == "H":
                parola, chiave, val = "altezza", "altezza", "%s mm" % it(v)
            elif mobile:
                parola, chiave, val = "larghezza", "dimensioni", "larghezza %s mm" % it(v)
                if ing_mm and any(abs(_num(x) - s) < 0.01 for x in re.findall(N, ing_mm) for s in vicine):
                    val = ing_mm                       # «Misure: 595x500x455 mm», «Ingombro: 500x420x150mm»
            else:
                parola, chiave, val = "lunghezza", "lunghezza", "%s mm" % it(v)
                if "lunghezza bocca" in kv:
                    val += " (bocca)"
            nome = nome[:m.start()] + "%s %s %s" % (parola, m.group(1), un) + nome[m.end():]
            at[chiave] = F(val, "sito", v, "mm", url)
            if lett == "H" and mobile and ing_mm and "dimensioni" not in at:
                at["dimensioni"] = F(ing_mm, "sito", _num(re.findall(N, ing_mm)[0]), "mm", url)
            lun = kv.get("lunghezza", "")
            r = re.match(r"(%s)\s*-\s*(%s)\s*mm$" % (N, N), lun)
            if lett == "L" and r and "campo_regolazione" not in at:      # box doccia: «Lunghezza: 670-690mm»
                at["campo_regolazione"] = F("%s÷%s mm" % (r.group(1), r.group(2)), "sito", _num(r.group(1)), "mm", url)
            break
    if "altezza" not in at and re.match(r"(\d+)\s?mm$", kv.get("altezza", "")) and \
            re.match(r"(?i)(?:parete|walk|porta|lato|fisso|box)\b", nome):          # box doccia: «Altezza: 1900mm»
        h = re.match(r"(\d+)", kv["altezza"]).group(1)
        at["altezza"] = F("%s mm" % h, "sito", float(h), "mm", url)
    # --- dimensioni dal selettore della variante quando il catalogo non ne scrive -----------------------------------------
    resta = re.search(r"\b[LH]\.\d|(?<![\w.,Ø])\d+(?:,\d+)?x\d+(?![\w.]|\s?(?:mm|cm)\b)", nome)   # misura del catalogo non capita
    if sel and not resta and not ({"dimensioni", "diametro", "lunghezza", "larghezza"} & at.keys()):
        for k, v in d["valori"].items():
            if re.search(r"misura|dimension", k, re.I) and v:
                vv = v.replace("Ø", "Ø ").replace("mm", " mm").replace("x", " x ")
                vv = re.sub(r"\s+", " ", vv).strip()
                if vv.startswith("Ø"):
                    at["diametro"] = F(vv.replace("Ø ", "") , "sito", sel[0], "mm", url)
                else:
                    at["dimensioni"] = F(vv, "sito", sel[0], "mm", url)
                break
    # --- materiale ---------------------------------------------------------------------------------------------------------
    mat = kv.get("materiale")
    if mat and re.match(r"(?i)(?:parete|walk|porta|lato|fisso|box)\b", nome):
        mat = None              # box doccia: «Materiale: Alluminio Spazzolato» e' il profilo (il box e' anche cristallo)
    if mat:
        trovato = None
        for rx, val in MAT:
            if re.search(rx, mat, re.I):
                trovato = val
                break
        cat = at.get("materiale", {}).get("valore", "").lower()
        uguali = (not trovato or not cat or trovato.lower() in cat or
                  trovato == "acciaio inox" and "acciaio" in cat or
                  cat == "ceramica" and re.search(r"(?i)vetro\s?china", mat) or       # vitreous china = ceramica
                  cat == "marmoresina" and trovato == "composito di marmo" or
                  cat.startswith("alluminio") and trovato == "alluminio")
        if not uguali:
            # contraddizione: nessun materiale (regola 1), si scrive l'ambiguita'
            amb.append("Materiale: catalogo «%s», sito «%s» (%s): valore non inserito" % (cat, mat, url))
            del at["materiale"]
        elif trovato and not cat:
            at["materiale"] = F(trovato, "sito", None, None, url)
    # --- specchi con lampada: «Potenza lampada: 4,8W», «Grado di protezione: IP44» --------------------------------------------
    m = re.match(r"(%s)\s?W$" % N, kv.get("potenza lampada", "") or kv.get("potenza", ""))
    if m and "potenza" not in at:
        at["potenza"] = F("%s W" % m.group(1), "sito", _num(m.group(1)), "W", url)
    m = re.search(r"\bIP\s?(\d{2})\b", kv.get("grado di protezione", ""))
    if m and "grado_ip" not in at:
        at["grado_ip"] = F("IP" + m.group(1), "sito", float(m.group(1)), None, url)
    # --- attacco «1/2"G» -------------------------------------------------------------------------------------------------------
    a = kv.get("attacchi") or kv.get("attacco")
    if a and "attacco" not in at:
        m = re.match(r'^(\d/\d)\s*[”"]\s*(G)?$', a)
        if m:
            p = m.group(1)
            n_, d_ = p.split("/")
            at["attacco"] = F(p + '"', "sito", float(n_) / float(d_), '"', url)
            if m.group(2) and "filettatura" not in at:
                at["filettatura"] = F("G", "sito", None, None, url)
    # --- installazione e foro di scarico dei piatti doccia ---------------------------------------------------------------------
    inst = kv.get("installazione")
    if inst and "installazione" not in at:
        at["installazione"] = F(inst[:1].lower() + inst[1:], "sito", None, None, url)
    sc = kv.get("scarico")
    if sc and "scarico" not in at:
        m = re.search(r"[Ff]oro[^,]*?Ø\s?(\d+)\s?mm", sc)
        if m:
            at["scarico"] = F("foro Ø%s mm" % m.group(1), "sito", float(m.group(1)), "mm", url)
    return nome, at
