#!/usr/bin/env python
"""Strato derivato della ricerca (passo 5 del piano, proposte_ricerca/PIANO.md; 2026-12-09).

Ricava dai NOMI (nomeV1), dalle colonne Linea / Serie del catalogo e dagli ATTRIBUTI gia' scritti dei dati in piu' per
cercare e filtrare, senza toccare i moduli dei cataloghi, i nomeV2 ne' arricchimento/attributi.py (decisione dell'8/12).
Le righe vanno nella tabella `materiale_derivato`; la pagina le legge con la vista `attributo_tutti` (materiale_attributo
+ materiale_derivato) e le mostra con l'origine «ricavato» e il testo da cui sono lette. Non vanno nell'esportazione:
dopo import_catalogo.py, arricchisci.py, importa_risultati.py o unisci_famiglie.py si rilancia questo script (un minuto).
Con STRATO_DERIVATO=0 nell'ambiente il sito non le usa (torna come prima).

Chiavi (righe della tabella `attributo`, ognuna nel gruppo a cui appartiene: Attacchi, Dimensioni, Uso, Materiali):
  misure            le misure di OGNI uscita, nell'ordine in cui sono scritte, solo con due uscite o piu' (con una sola
                    sono gia' il Ø o l'attacco del catalogo): «Ø20 · Ø20 · Ø16» (tee Giacomini «Ø20/2x20/2x16/2», che
                    come Ø ha solo 20; lo spessore va in tubo_misura), «Ø22 · 1/2" F · Ø22», «DN20 · DN12 · DN20»,
                    «Ø250 · Ø150 · Ø150» (Air Control «1xØ250 + 2xØ150»), «1/2" F · 1/2" F» (Caleffi «Ø1/2"F/F»)
  forma             «uguale» (tutte le uscite scritte uguali, o «uguale» scritto), «ridotto» (misure diverse dello stesso
                    genere, o «ridotto» scritto), «con attacco filettato» (uscite per il tubo e uscite filettate insieme).
                    Una misura sola («Tee Ø15») NON e' «uguale»: e' una convenzione (decisione dell'8/12), la pagina lo puo'
                    proporre ma non diventa un dato.
  tubo              il materiale del tubo su cui va il raccordo, solo se e' scritto: nel nome («per rame»), nella Serie
                    del catalogo («Raccordi A Compressione Per Tubi In Rame»), nella compatibilita' («rame») o in una
                    pagina del produttore letta (SISTEMI: indirizzo e frase su ogni riga; regola 2 del progetto)
  tubo_misura       Ø x spessore del tubo («16x2», «20x2,25»): i due tee Effebi 16x2 e 16x2,25 ora si distinguono
  angolo            «90°», «45°», «67°30'» (dal nome; non °C)
  materiale_gruppo  il materiale in pochi gruppi: «acciaio inox», «acciaio al carbonio», «acciaio zincato», «acciaio
                    (non specificato)» (= «acciaio» da solo o solo il grado, DD11 / S235JR: NON e' «al carbonio»)...

Regole: mai un valore che non e' scritto (regola 1 del progetto); quando una lettura non e' sicura l'articolo non prende
il valore e lo si vede con --scartati. Correzioni a mano: derivati_correzioni.json (codice, chiave, valore o null per
togliere, perche'), applicate per ultime.

Uso:
  py -3.15 deriva.py --prova                      conta per chiave, regola e famiglia; non scrive
  py -3.15 deriva.py                              ricalcola tutta la tabella materiale_derivato (e la vista)
  py -3.15 deriva.py --codice 549922 [--codice …] i dati ricavati di alcuni articoli, con la regola e il testo letto
  py -3.15 deriva.py --cerca "^raccordo tee"      come --codice, per gli articoli il cui nomeV1 combacia (regex)
  py -3.15 deriva.py --prova --mostra misure      esempi a caso di una chiave (--quanti N)
  py -3.15 deriva.py --prova --scartati misure    gli articoli che la regola ha saltato, con il motivo
  py -3.15 deriva.py --foto prima.txt             fotografia codice|chiave|valore di quello che si scriverebbe
  py -3.15 deriva.py --confronta prima.txt dopo.txt   che cosa cambia tra due fotografie (per chiave, con esempi)
"""
import argparse
import collections
import io
import json
import os
import random
import re
import sys

import psycopg2
import psycopg2.extras

QUI = os.path.dirname(os.path.abspath(__file__))
CORREZIONI = os.path.join(QUI, "derivati_correzioni.json")

# ---- le chiavi nuove (tabella attributo) ------------------------------------------------------------------------------
# ogni chiave nel gruppo degli attributi a cui appartiene (la pagina le mostra accanto ai dati del catalogo, con l'origine
# «ricavato dal nome»); l'ordine (51-56) le mette dopo quelle del catalogo dello stesso gruppo
CHIAVI = [  # chiave, etichetta, breve, ordine, gruppo
    ("misure", "Misure delle uscite (ricavate dal nome)", "Misure uscite", 51, "Attacchi"),
    ("forma", "Forma (uguale / ridotto / con attacco filettato)", "Forma", 52, "Attacchi"),
    ("tubo", "Tubo su cui va (materiale)", "Tubo", 53, "Uso"),
    ("tubo_misura", "Tubo: Ø x spessore", "Tubo Ø x sp.", 54, "Dimensioni"),
    ("angolo", "Angolo", "Angolo", 55, "Dimensioni"),
    ("materiale_gruppo", "Materiale (gruppo)", "Gruppo materiale", 56, "Materiali e finiture"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS materiale_derivato (
    codice      text NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    chiave      text NOT NULL REFERENCES attributo(chiave),
    valore      text NOT NULL,
    valore_num  numeric,
    unita       text,
    regola      text NOT NULL,
    da          text NOT NULL,
    fonte       text,
    PRIMARY KEY (codice, chiave)
);
CREATE INDEX IF NOT EXISTS materiale_derivato_chiave ON materiale_derivato (chiave, valore);
CREATE OR REPLACE VIEW attributo_tutti AS
    SELECT codice, chiave, valore, valore_num, unita, origine, fonte FROM materiale_attributo
    UNION ALL
    SELECT codice, chiave, valore, valore_num, unita, 'ricavato'::text, regola || ': ' || da || coalesce(' — ' || fonte, '')
    FROM materiale_derivato;
"""

# ---- dove valgono le misure per uscita ---------------------------------------------------------------------------------
# madri (o famiglie) dei raccordi e delle valvole: nel loro nome il gruppo «Ø…x…x…» sono le uscite
MADRI_MISURE = {"Tee", "Curva / Gomito", "Manicotto", "Riduzione", "Raccordo diritto", "Raccordo adattatore", "Bocchettone",
                "Nipplo", "Tappo", "Valvola a sfera", "Portagomma", "Rubinetto di arresto", "Raccordo di transizione",
                "Raccordo meccanico", "Raccordo a Y", "Raccordo bicono", "Raccordo per contatore"}
VALVOLE = {"Valvola a sfera", "Rubinetto di arresto"}         # non sono raccordi: niente forma, niente tubo del sistema
RACCORDI = MADRI_MISURE - VALVOLE
USCITE = {"Tee": 3, "Raccordo a Y": 3, "Tappo": 1}          # le altre: 2
# la forma (uguale / ridotto / con attacco filettato) solo per i raccordi con piu' uscite: la riduzione e' sempre ridotta,
# il tappo ha un'uscita sola, il portagomma e il raccordo per contatore hanno una forma loro
FORMA = RACCORDI - {"Riduzione", "Tappo", "Portagomma", "Raccordo per contatore"}

# ---- tubo: le pagine dei produttori lette (regola 2: indirizzo e frase su ogni riga) -----------------------------------
# (catalogo, regex sulla Serie o sul nomeV1, tubo, indirizzo, frase letta)
SISTEMI = [
    ("Raccorderie Metalliche", r"inoxpres", "acciaio inox", "https://www.racmet.com/it-it/inoxpres-acciaio-inox.aspx",
     "«I raccordi realizzati in acciaio 316L possono essere accoppiati ad una gamma di tubi da 15 a 168 mm di diametro "
     "in qualità 316L, 304L e 444.»"),
    ("Raccorderie Metalliche", r"steelpres", "acciaio al carbonio",
     "https://www.racmet.com/it-it/steelpres-acciaio-carbonio.aspx",
     "«Il sistema steelPRES è composto da tubi, raccordi, attrezzature e materiali di installazione.» «Un assortimento "
     "completo di raccordi e tubi Ø 12-108 mm in qualità E195 (raccordi) e UNI EN 10305-3 (tubi).» (titolo: «Sistemi di "
     "raccordi a pressare in acciaio al carbonio»)"),
    ("Raccorderie Metalliche", r"marinepres", "cupronichel", "https://www.racmet.com/it-it/marine-pres.aspx",
     "«La gamma di tubi, realizzati nella lega rame/nichel 90/10 CuNi10Fe1.6Mn secondo la norma DIN86019 […] I raccordi, "
     "anch’essi realizzati nella stessa lega dei tubi»"),
    ("Tece", r"teceflex", "multistrato", "https://www.tece.com/it/sistemi-multistrato/teceflex",
     "«Sistemi multistrato TECEflex» «Tubi multistrato a pareti spesse e resistenti alle curvature dal 16 al 63 mm.»"),
    ("Tece", r"tecelogo", "multistrato", "https://www.tece.com/it/sistemi-multistrato/tecelogo/tubi-raccordi",
     "«Tubo multistrato TECElogo […] Raccordi ad innesto rapido in tutte le dimensioni più comuni dal 16 al 63 mm»"),
    ("Aquatechnik", r"safety-plus|safety plus", "multistrato",
     "https://bertani.pinaxo.com/public/5bd03bc1be395e5374c346374e81a5fa/aquatechnik-safety-safetyplus/",
     "copertina del catalogo Safety / Safety-Plus: «per tubi multistrato»"),
]
# Lette e NON usate (2026-12-09): Giacomini RM151 «Per tubi in plastica o multistrato.» (vale per quel codice e dice due
# tubi); Geberit FlowFit: «Per tubi multistrato Geberit ML» e «Per tubi monostrato Geberit» sulla stessa pagina (due
# tubi); Effebi Tof Multipinza: pagina 403; aesPRES: «sistema Pressfitting […] in rame», non dice il tubo; Plasson: le
# pagine dei raccordi hanno solo le tabelle.

# il tubo scritto: parola -> valore
TUBI = [
    (r"multistrato", "multistrato"),
    (r"rame", "rame"),
    (r"polietilene|pe-?hd|pe ?100|pe ?80|pe(?![\w-])", "polietilene (PE)"),
    (r"pe-?x[abc]?|pex", "PE-X"),
    (r"pe-?rt", "PE-RT"),
    (r"pp-?r(?:ct)?|polipropilene random", "PP-R"),
    (r"ferro", "ferro"),
    (r"acciaio inox|inox", "acciaio inox"),
    (r"pvc", "PVC"),
    (r"piombo", "piombo"),
    (r"cupronichel", "cupronichel"),
    (r"plastica", "plastica (non specificata)"),    # «per tubi in plastica»: con un sistema multistrato = due tubi, niente
]
RX_TUBO_PAROLA = "(?:" + "|".join(p for p, _ in TUBI) + ")"
# «per rame», «per tubo rame», «per tubi in rame», «per tubo multistrato», «per polietilene»; non «per tubi Ø20/25»
RX_PER_TUBO = re.compile(r"\bper (?:il |i )?(?:tub[oi] |tubazioni )?(?:in |di )?(" + RX_TUBO_PAROLA + r")\b(?!\s*[-/]\s*\w)",
                         re.I)
# la Serie / Linea che dice il tubo: «Per Tubi In Rame», «X Tubi Plastici» (non usato: troppo generico), «Tof Push Pe»,
# «Sistema Giacogreen In PP-R»
RX_SERIE_TUBO = re.compile(r"\b(?:per|x) tub[oi] (?:in )?(" + RX_TUBO_PAROLA + r")\b", re.I)
SERIE_TUBO = [  # (catalogo, regex sulla Serie, tubo): la Serie scrive il tubo senza «per tubi»
    ("Effebi", r"\btof push[- ]pe\b", "polietilene (PE)"),
    ("Giacomini", r"\bsistema giacogreen in pp-r\b", "PP-R"),
]

# ---- gruppi del materiale (il primo materiale scritto nel valore; a pari posto il piu' preciso) -----------------------
GRUPPI_MATERIALE = [
    ("multistrato", r"multistrato|\b(?:pe-?x[abc]?|pex-?[abc]?|pe-?rt)\s*[/-]\s*al\b"),
    ("acciaio inox", r"\bacciaio inox|\binox\b|inossidabil|\baisi ?\d|\b1\.4\d{3}\b|\bacciaio crni|\bcrni"),
    ("ghisa", r"\bghisa\b"),
    ("acciaio al carbonio", r"\bacciaio al carbonio|\bal carbonio\b"),
    ("acciaio zincato", r"\b(?:acciaio|lamiera|ferro)\b[^,;]*?\b(?:elettro)?zincat|\b(?:elettro)?zincat"),
    ("acciaio (non specificato)", r"\bacciaio\b|\blamiera d.acciaio\b"),
    ("ferro", r"\bferro\b"),
    ("cupronichel", r"cupronichel"),
    ("ottone", r"\bottone\b"),
    ("bronzo", r"\bbronzo\b"),
    ("rame", r"\brame\b"),
    ("alluminio", r"\balluminio\b"),
    ("zama / zinco", r"\bzama\b|\bzinco\b|\bzinc\b"),
    ("PP-R", r"\bpp-?r(?:ct|f)?\b|polipropilene random"),
    ("polipropilene (PP)", r"polipropilene|\bpp(?:-?[hc]|-?md|e)?\b|\bmoplen\b"),
    ("PE-X", r"\bpe-?x[abc]?\b|\bpex(?:-?[abc])?\b"),
    ("PE-RT", r"\bpe-?rt\b"),
    ("polietilene (PE)", r"polietilene|\bpe-?(?:hd|ld|e)\b|\bpehd\b|\bpe ?100\b|\bpe ?80\b|\bpe\b"),
    ("PVC", r"\bpvc\b"),
    ("PPSU", r"\bppsu\b"),
    ("ABS", r"\babs\b"),
    ("POM (resina acetalica)", r"\bpom\b|\bdelrin\b|hostaform|acetalic"),
    ("poliammide (nylon)", r"\bnylon\b|poliammid|\bpa ?6"),
    ("PTFE", r"\bptfe\b|\bteflon\b"),
    ("gomma / elastomero", r"\bgomma\b|\bepdm\b|\b[hn]?nbr\b|\bfkm\b|\bfpm\b|\bsbr\b|silicon|\bmvq\b|neoprene|"
                           r"policloroprene|elastomer|\bsibr\b|\bpara\b"),
    ("poliuretano", r"poliuretan|\bpur\b"),
    ("polistirene (EPS / XPS)", r"polistir|\beps\b|\bxps\b"),
    ("vetro", r"\bvetro\b|\bcristallo\b"),
    ("ceramica", r"ceramic|vetrochina"),
    ("legno", r"\blegno\b|truciolare|\bbamb[uù]\b"),
    ("composito minerale (marmo)", r"composito di marmo|marmoresina"),
    ("grafite", r"grafite"),
    ("piombo", r"\bpiombo\b"),
    ("magnesio", r"\bmagnesio\b"),
    ("plastica (non specificata)", r"\bplastic[ao]\b|materiale (?:plastico|sintetico|termoplastico)|tecnopolimero|"
                                   r"\bresina\b|termoindurente|duroplast"),
]
RX_GRUPPI = [(g, re.compile(r, re.I)) for g, r in GRUPPI_MATERIALE]

# ---- angoli -----------------------------------------------------------------------------------------------------------
# non «90 °C» (temperatura); «90°F» e' «90° femmina» (nei cataloghi nessuna temperatura e' in Fahrenheit)
RX_ANGOLO = re.compile(r"(?<![\d.,/°])(\d{1,3})(?:[.,](\d))?\s*°\s*(?:(\d{1,2})\s*['’′])?(?!\s*[Cc](?![a-z]))")
RX_ANGOLO_CAMPO = re.compile(r"\d\s*°?\s*(?:[-÷/]|a)\s*\d{1,3}\s*°")    # «0-90°», «0° a 90°», «87°/90°»: piu' angoli
# famiglie in cui il grado e' una rotazione o un campo, non la forma del pezzo
FAMIGLIE_SENZA_ANGOLO = re.compile(r"attuator|servomotor|comando|motore|testa termostatica|termometr|termostat|manometr|"
                                   r"sonda|regolat|cronotermostat|valvola miscelatrice|valvola di zona|"
                                   r"valvola deviatrice|vitone|cartuccia|maniglia|leva|volantino", re.I)


# =========================================================================================================================
# misure per uscita
# =========================================================================================================================
# dove comincia un gruppo di misure: «Ø…», «DN…», un filetto metrico «M22x1…»
RX_INIZIO = re.compile(r"(?<![\w/.,])(?:Ø|DN\s?(?=\d)|M(?=\d+(?:,\d+)?x\d))", re.I)
# un pollice senza «Ø» davanti («Rubinetto arresto 1/2" per cassetta»): solo se nel nome non c'e' nessun gruppo con Ø / DN
RX_POLL_NUDO = re.compile(r"(?<![\w/.,\"])(?=(?:\d+\.)?\d+(?:/\d+)?\")")
RX_TOK = re.compile(r"""\s*(?:Ø\s*)?(?:
      (?P<poll>(?:\d+\.\d+/\d+|\d+/\d+|\d+)")(?P<mf>[MFmf](?:/[MFmf])*(?![a-wyzA-WYZ]))?
    | (?P<met>M\d+(?:,\d+)?x\d+(?:,\d+)?)(?P<mfm>[MF](?![a-zA-Z]))?(?![\d/]|[.,]\d)
    | (?P<dn>DN\s?)(?P<dnv>\d+)(?![\d"/]|[.,]\d)
    | (?P<mm>\d+(?:,\d+)?)(?:/(?P<sp>\d+(?:,\d+)?))?(?![\d"/]|[.,]\d)
    )""", re.X | re.I)
RX_SEP = re.compile(r"\s*[xX]\s*(?=Ø|DN|\d|M\d)")
RX_CAMPO_DOPO = re.compile(r"\s*(?:[÷]|-\s*\d|/\s*\d)")                 # «Ø24÷28», «Ø21-18»: un campo, non uscite
RX_AIR = re.compile(r"(?<!\w)(\d)\s*x\s*Ø\s*(\d+)(?:\s*\+\s*(\d)\s*x\s*Ø\s*(\d+))+", re.I)   # 1xØ250 + 2xØ150
RX_AIR_UNO = re.compile(r"(\d)\s*x\s*Ø\s*(\d+)", re.I)
RX_AIR_N = re.compile(r"(?<![\w,.])([23])\s*x\s*Ø\s*(\d+)(?![\d,./x])", re.I)               # Air Control: Tee 3xØ125
RX_MF_TRATTINO = re.compile(r"(?<![\w/])Ø(\d+)([MF])\s*-\s*(\d+)([MF])(?!\w)")             # GBD: Ø100M-150F
RX_RID_TRATTINO = re.compile(r"(?<![\w/])Ø(\d+)\s*-\s*(\d+)(?![\d,./-]|\s*-)")             # riduzione Ø250-160
RX_RIDOTTO_A = re.compile(r"(?<![\w/])Ø(\d+)\s+ridott[oa]\s+Ø(\d+)(?![\d/]|[.,]\d)", re.I)     # GBD: Ø130 ridotto Ø80
# il gruppo dopo «per tubi» e' il tubo («Portagomma curvo Ø32 per tubi Ø20/25»); quello dopo «flangia» / «flangiata» e' il
# Ø della flangia (tappi e riduzioni per radiatori: «Tappo Ø1" con flangia Ø42»), se nel nome c'e' un altro gruppo (nel
# «Gomito con flangia Ø18x1/2"F» e' l'unico: sono le uscite)
RX_PER_TUBI_PRIMA = re.compile(r"\bper (?:i |il )?(?:tub[oi]|canotti|tubazioni)(?: in \w+)?\s*$", re.I)
RX_FLANGIA_PRIMA = re.compile(r"\bflangi(?:a|at[oa])\s*$", re.I)
RX_MF_PAROLE = re.compile(r"\b(maschio|femmina)((?:\s*/\s*(?:maschio|femmina))*)\b", re.I)


def _num(s):
    return float(s.replace(",", "."))


def _fmt(x):
    return ("%g" % x).replace(".", ",")


class Uscita:
    __slots__ = ("genere", "v", "sp", "mf")

    def __init__(self, genere, v, sp=None, mf=""):
        self.genere, self.v, self.sp, self.mf = genere, v, sp, mf     # genere: mm | poll | dn

    def testo(self):
        if self.genere in ("poll", "met"):
            return self.v + (" " + self.mf if self.mf else "")
        if self.genere == "dn":
            return "DN" + self.v
        # lo spessore del tubo («Ø20/2») non e' nella misura dell'uscita: va in tubo_misura («20x2»), cosi' «tee 20x16x20»
        # trova anche i Giacomini Ø20/2x16/2x20/2
        return "Ø" + self.v + (" " + self.mf if self.mf else "")

    def misura(self):                  # la misura senza maschio / femmina (per «uguale»)
        return (self.genere, self.v, self.sp)


RX_TRATTINO_POLL = re.compile(r"\s*-\s*(?=(?:\d+\.)?\d+(?:/\d+)?\")")


def _gruppo(n1, i, ridotto=False):
    """Legge le uscite dal gruppo che comincia in n1[i] («Ø…», «DN…», «M22x1…» o un pollice).
    -> (uscite, testo letto, motivo se scartato)."""
    dn = n1[i:i + 2].upper() == "DN"
    j = i + 1 if n1[i] == "Ø" else i
    uscite = []
    while True:
        m = RX_TOK.match(n1, j)
        if not m or m.end() == j:
            break
        if m.group("poll"):
            mf = (m.group("mf") or "").upper()
            parti = mf.split("/") if mf else [""]
            for p in parti:
                uscite.append(Uscita("poll", m.group("poll"), None, p))
        elif m.group("met"):
            uscite.append(Uscita("met", m.group("met")[0].upper() + m.group("met")[1:].lower(), None,
                                 (m.group("mfm") or "").upper()))
        elif m.group("dn") or (dn and m.group("mm")):
            v = m.group("dnv") or m.group("mm")
            if m.group("sp"):
                return [], n1[i:m.end()], "DN con barra"
            uscite.append(Uscita("dn", v))
        else:
            v, sp = m.group("mm"), m.group("sp")
            if not sp and uscite and uscite[-1].genere == "mm" and not uscite[-1].sp and _num(v) < 6:
                uscite[-1].sp = v                       # «Ø20x2», «(16x2)»: lo spessore del tubo
            else:
                uscite.append(Uscita("mm", v, sp))
        j = m.end()
        t = RX_TRATTINO_POLL.match(n1, j)
        if t and m.group("poll") and ridotto:        # «Giunto … ridotto Ø3/8"-1/4"»: due uscite, non un campo
            j = t.end()
            continue
        if RX_CAMPO_DOPO.match(n1, j):
            return [], n1[i:j + 3], "campo (÷ / -)"
        s = RX_SEP.match(n1, j)
        if not s:
            break
        j = s.end()
    letto = n1[i:j].strip()
    if re.match(r"\s*cm\b", n1[j:]):
        return [], letto, "in cm"
    return uscite, letto, ""


def misure_uscite(n1, attr, madre):
    """-> (uscite, testo letto, motivo se scartato). attr = {chiave: valore} del catalogo."""
    m = RX_AIR.search(n1)
    if m:                                       # Air Control: «1xØ250 + 2xØ150»
        uscite = []
        for k, v in RX_AIR_UNO.findall(m.group(0)):
            uscite += [Uscita("mm", v) for _ in range(int(k))]
        return uscite, m.group(0), ""
    m = RX_MF_TRATTINO.search(n1)
    if m:                                       # GBD: «Aumento Ø100M-150F»
        return [Uscita("mm", m.group(1), None, m.group(2)), Uscita("mm", m.group(3), None, m.group(4))], m.group(0), ""
    m = RX_RID_TRATTINO.search(n1)
    if m and madre == "Riduzione" and int(m.group(1)) > int(m.group(2)):   # Air Control: «Riduzione Ø250-160»
        return [Uscita("mm", m.group(1)), Uscita("mm", m.group(2))], m.group(0), ""
    m = RX_RIDOTTO_A.search(n1)
    if m:                                       # GBD: «Ø130 ridotto Ø80»
        return [Uscita("mm", m.group(1)), Uscita("mm", m.group(2))], m.group(0), ""
    m = RX_AIR_N.search(n1)
    if m:                                       # Air Control: «Tee 90° 3xØ125» = tre uscite da Ø125
        return [Uscita("mm", m.group(2)) for _ in range(int(m.group(1)))], m.group(0), ""
    gruppi = []
    inizi = [s.start() for s in RX_INIZIO.finditer(n1)]
    if not inizi:                               # nessun Ø / DN / filetto metrico: i pollici scritti senza Ø
        inizi = [s.start() for s in RX_POLL_NUDO.finditer(n1)]
    flange = []
    for i in inizi:
        prima = n1[max(0, i - 24):i]
        if RX_PER_TUBI_PRIMA.search(prima):
            continue
        u, letto, motivo = _gruppo(n1, i, ridotto=re.search(r"\bridott[oaie]\b", n1, re.I) is not None)
        (flange if RX_FLANGIA_PRIMA.search(prima) else gruppi).append((u, letto, motivo))
    gruppi = gruppi or flange
    if not gruppi:
        return [], "", "nessuna misura con Ø o DN"
    validi = [g for g in gruppi if g[0] and not g[2]]
    if not validi:
        return [], gruppi[0][1], gruppi[0][2] or "misura non letta"
    if len(validi) == 2 and madre in RACCORDI and all(len(g[0]) == 1 for g in validi) and \
            {validi[0][0][0].genere, validi[1][0][0].genere} in ({"dn", "poll"}, {"mm", "poll"}):
        # «DN15, Ø3/4"M» (Eurotis: lato a pressare e filetto), «Portagomma Ø14 … da Ø1/2" femmina»: due uscite
        validi = [([validi[0][0][0], validi[1][0][0]], validi[0][1] + " … " + validi[1][1], "")]
    if len(validi) > 1:
        return [], " | ".join(g[1] for g in validi), "piu' gruppi di misure"
    uscite, letto, _ = validi[0]
    # controlli: numeri da soli piccoli, numeri dopo un pollice non confermati dal Ø del catalogo, pollici che il catalogo
    # non ha come attacco (pollice NOMINALE delle curve a saldare: «Ø1/2"x21,3» = Ø21,3, non un filetto da 1/2")
    diametro = attr.get("diametro", "")
    d_attr = {_num(x) for x in re.findall(r"\d+(?:,\d+)?", diametro) if '"' not in diametro}
    attacco = attr.get("attacco", "")

    def scritto(v, testo):
        return re.search(r"(?<![\d./])" + re.escape(v), testo) is not None
    # il pollice NOMINALE dei pezzi a saldare (Raccorderie Metalliche, Oter): «Ø3"x88,9» con Ø 88,9 mm nel catalogo, «Ø5"»
    # con Ø «5" (nominale)»: l'uscita e' il Ø in mm, se c'e'
    nominali = [u for u in uscite if u.genere == "poll" and not scritto(u.v, attacco) and
                (scritto(u.v + " (nominale)", diametro) or (len(uscite) == 2 and uscite[1].genere == "mm" and
                                                             uscite[1] is not u and _num(uscite[1].v) in d_attr))]
    if nominali:
        uscite = [u for u in uscite if u not in nominali]
        if not uscite:
            return [], letto, "pollice nominale (pezzo a saldare)"
    misto = any(u.genere in ("poll", "met") for u in uscite) and any(u.genere == "mm" for u in uscite)
    for u in uscite:
        if u.genere == "mm":
            v = _num(u.v)
            if u.sp:
                if v < 6 or _num(u.sp) > 6:
                    return [], letto, "Ø/spessore strano"
            elif v < 6:
                return [], letto, "numero piccolo"
            elif misto and v not in d_attr:
                return [], letto, "numero dopo il pollice non e' il Ø del catalogo"
        elif u.genere == "poll" and not scritto(u.v, attacco) and not (scritto(u.v, diametro) and "nominale" not in diametro):
            # ne' attacco ne' Ø in pollici (il rame dei condizionatori: Ø1/2" = Ø del tubo) nel catalogo
            return [], letto, "pollice che non e' un attacco del catalogo"
    # maschio / femmina scritti a parole: una parola sola vale per tutti i pollici, piu' parole in ordine
    pollici = [u for u in uscite if u.genere in ("poll", "met") and not u.mf]
    if pollici and len(pollici) == sum(1 for u in uscite if u.genere in ("poll", "met")):
        pm = RX_MF_PAROLE.search(n1)
        if pm:
            parole = [w.strip().lower() for w in pm.group(0).split("/")]
            sigle = ["M" if w == "maschio" else "F" for w in parole]
            if len(sigle) == 1:
                for u in pollici:
                    u.mf = sigle[0]
            elif len(pollici) == 1 and len(sigle) == USCITE.get(madre, 2) and len(uscite) == 1:
                uscite = [Uscita(pollici[0].genere, pollici[0].v, None, s) for s in sigle]
            elif len(sigle) == len(pollici):
                for u, s in zip(pollici, sigle):
                    u.mf = s
    return uscite, letto, ""


def forma_di(n1, uscite, madre):
    """-> (forma, regola, letto) o None."""
    if madre not in FORMA:
        return None
    t = n1.lower()
    scritta = "uguale" if re.search(r"\buguali?\b", t) else ("ridotto" if re.search(r"\bridott[oaie]\b", t) else "")
    dalle = ""
    if len(uscite) >= 2:
        misure = {u.misura() for u in uscite}
        generi = {u.genere for u in uscite}
        if len(misure) == 1:
            dalle = "uguale"
        elif generi & {"poll", "met"} and generi & {"mm", "dn"}:
            dalle = "con attacco filettato"
        else:
            dalle = "ridotto"
    if scritta and dalle and dalle != "con attacco filettato" and scritta != dalle:
        return None                              # scritto «ridotto» ma misure uguali (o il contrario): niente
    if scritta:
        return scritta, "forma scritta nel nome", scritta
    if dalle:
        return dalle, "forma dalle misure delle uscite", " · ".join(u.testo() for u in uscite)
    return None


# =========================================================================================================================
# le regole per un articolo
# =========================================================================================================================
RX_ALTRO_TUBO = re.compile(r"\s*(?:[-/,]|\be\b|\bed\b|\bo\b|\boppure\b)\s*(?:tub[oi] )?(?:in |di )?(" + RX_TUBO_PAROLA +
                           r")\b", re.I)


def _tubo_valore(parola):
    """«rame» -> «rame», «PE» -> «polietilene (PE)», «PP-R» -> «PP-R»."""
    p = re.sub(r"^(?:tub[oi]|tubazioni)\s+|^(?:in|di)\s+", "", parola.strip().lower())
    return next((val for rx, val in TUBI if re.fullmatch(rx, p, re.I)), None)


def tubo_di(cat, n1, linea, serie, attr, sistemi=True):
    """-> (tubo, regola, letto, fonte) o None. Piu' tubi diversi (scritti insieme, o il nome contro il sistema) = None."""
    trovati = []                                 # (valore, regola, letto, fonte)
    for m in RX_PER_TUBO.finditer(n1):
        trovati.append((_tubo_valore(m.group(1)), "tubo scritto nel nome", m.group(0), None))
        a = RX_ALTRO_TUBO.match(n1, m.end())     # «per rame e multistrato», «per rame/ottone»: due tubi
        if a:
            trovati.append((_tubo_valore(a.group(1)), "tubo scritto nel nome", m.group(0) + a.group(0), None))
    comp = attr.get("compatibilita", "")
    if re.fullmatch(r"\s*(?:tub[oi] )?(?:in )?" + RX_TUBO_PAROLA + r"\s*", comp, re.I):
        trovati.append((_tubo_valore(comp), "tubo dalla compatibilita' del catalogo", "compatibilità «%s»" % comp, None))
    for s in (serie, linea):
        m = RX_SERIE_TUBO.search(s or "")
        if m:
            trovati.append((_tubo_valore(m.group(1)), "tubo dalla Serie del catalogo", "Serie «%s»" % s.strip(), None))
    for c, rx, tubo in SERIE_TUBO:
        if c == cat and re.search(rx, serie or "", re.I):
            trovati.append((tubo, "tubo dalla Serie del catalogo", "Serie «%s»" % serie.strip(), None))
    if sistemi:
        for c, rx, tubo, url, frase in SISTEMI:
            if c == cat and (re.search(rx, serie or "", re.I) or re.search(rx, n1, re.I)):
                trovati.append((tubo, "tubo del sistema (pagina del produttore)", frase, url))
    valori = {}
    for v, regola, letto, url in trovati:
        if v:
            valori.setdefault(v, (v, regola, letto, url))
    if len(valori) != 1:
        return None                              # nessuno, o due tubi diversi (contraddizione / due sistemi)
    return next(iter(valori.values()))


def angolo_di(n1):
    """-> (testo, gradi, letto) o None (nessun angolo, o piu' angoli)."""
    if RX_ANGOLO_CAMPO.search(n1):
        return None
    angoli = {}
    for m in RX_ANGOLO.finditer(n1):
        g = int(m.group(1)) + (int(m.group(2)) / 10 if m.group(2) else 0) + (int(m.group(3)) / 60 if m.group(3) else 0)
        if not 0 < g <= 360:
            continue
        testo = m.group(1) + ("," + m.group(2) if m.group(2) else "") + "°" + (m.group(3) + "'" if m.group(3) else "")
        angoli[round(g, 3)] = (testo, g, m.group(0).strip())
    if len(angoli) != 1:
        return None
    return next(iter(angoli.values()))


def gruppo_materiale(valore):
    """-> (gruppo, testo letto) o None: il primo materiale scritto; a pari posto la regola piu' precisa (prima in lista)."""
    meglio = None
    for k, (g, rx) in enumerate(RX_GRUPPI):
        m = rx.search(valore)
        if m and (meglio is None or (m.start(), k) < meglio[0]):
            meglio = ((m.start(), k), g)
    return meglio[1] if meglio else None


def ricava(art, attr):
    """art = (codice, catalogo, nomev1, linea, serie, famiglia, madre); attr = {chiave: valore}.
    -> (righe [(chiave, valore, valore_num, unita, regola, da, fonte)], scartati {chiave: motivo})."""
    codice, cat, n1, linea, serie, fam, madre = art
    righe, scartati = [], {}
    gruppo_fam = madre or fam or ""
    if gruppo_fam in MADRI_MISURE or fam in MADRI_MISURE:
        uscite, letto, motivo = misure_uscite(n1, attr, gruppo_fam)
        if uscite:
            # le misure per uscita solo con due uscite o piu': con una sola sono gia' il Ø o l'attacco del catalogo
            if len(uscite) >= 2:
                testo = " · ".join(u.testo() for u in uscite)
                mm = [_num(u.v) for u in uscite if u.genere in ("mm", "dn")]
                righe.append(("misure", testo, max(mm) if mm else None, "mm" if mm else None, "misure dal nome", letto,
                              None))
            tubi = list(dict.fromkeys(u.v + "x" + u.sp for u in uscite if u.genere == "mm" and u.sp))
            if tubi:
                righe.append(("tubo_misura", " · ".join(tubi), _num(tubi[0].split("x")[0]), "mm", "misura del tubo dal nome",
                              letto, None))
            f = forma_di(n1, uscite, gruppo_fam)
            if f:
                righe.append(("forma", f[0], None, None, f[1], f[2], None))
        else:
            scartati["misure"] = motivo + (" «%s»" % letto if letto else "")
            f = forma_di(n1, [], gruppo_fam)
            if f:
                righe.append(("forma", f[0], None, None, f[1], f[2], None))
        # il tubo del sistema (pagina del produttore) vale per i raccordi, di cui parlano le pagine, non per le valvole
        t = tubo_di(cat, n1, linea, serie, attr, sistemi=gruppo_fam in RACCORDI or fam in RACCORDI)
        if t:
            righe.append(("tubo", t[0], None, None, t[1], t[2], t[3]))
    else:
        t = tubo_di(cat, n1, linea, serie, attr, sistemi=False) if RX_PER_TUBO.search(n1) else None
        if t and t[1] == "tubo scritto nel nome":     # fuori dai raccordi: solo il tubo scritto nel nome
            righe.append(("tubo", t[0], None, None, t[1], t[2], t[3]))
    if not FAMIGLIE_SENZA_ANGOLO.search(fam or "") and not FAMIGLIE_SENZA_ANGOLO.search(madre or ""):
        a = angolo_di(n1)
        if a:
            righe.append(("angolo", a[0], round(a[1], 3), "°", "angolo dal nome", a[2], None))
    if attr.get("materiale"):
        g = gruppo_materiale(attr["materiale"])
        if g:
            righe.append(("materiale_gruppo", g, None, None, "gruppo del materiale", attr["materiale"], None))
        else:
            scartati["materiale_gruppo"] = "materiale senza gruppo «%s»" % attr["materiale"]
    return righe, scartati


# =========================================================================================================================
# lettura, scrittura, prove
# =========================================================================================================================
def connetti():                                  # come arricchisci.py
    return psycopg2.connect(dbname=os.environ.get("PGDATABASE", os.environ.get("DB_NAME", "db_serio_finale")),
                            user=os.environ.get("PGUSER", os.environ.get("DB_USER", "postgres")),
                            host=os.environ.get("PGHOST", os.environ.get("DB_HOST", "localhost")),
                            password=os.environ.get("PGPASSWORD") or os.environ.get("DB_PASSWORD") or None)


def leggi(cur):
    cur.execute("SELECT m.codice, m.catalogo, coalesce(m.nomev1, ''), coalesce(m.linea, ''), coalesce(m.serie, ''), "
                "coalesce(f.nome, ''), coalesce(f.madre, '') FROM materiale m LEFT JOIN famiglia f ON f.id = m.famiglia_id "
                "ORDER BY m.codice")
    articoli = cur.fetchall()
    cur.execute("SELECT codice, chiave, valore FROM materiale_attributo")
    attr = {}
    for c, k, v in cur.fetchall():
        attr.setdefault(c, {})[k] = v
    return articoli, attr


def correzioni():
    if not os.path.exists(CORREZIONI):
        return []
    with open(CORREZIONI, encoding="utf-8") as f:
        return json.load(f).get("correzioni", [])


def calcola(articoli, attr):
    """-> (righe per codice {codice: {chiave: riga}}, scartati {codice: {chiave: motivo}})."""
    tutte, scartati = {}, {}
    for a in articoli:
        righe, sc = ricava(a, attr.get(a[0], {}))
        if righe:
            tutte[a[0]] = {r[0]: r for r in righe}
        if sc:
            scartati[a[0]] = sc
    for c in correzioni():                       # a mano, per ultime
        cod, k, v = c["codice"], c["chiave"], c.get("valore")
        if v is None:
            tutte.get(cod, {}).pop(k, None)
        else:
            tutte.setdefault(cod, {})[k] = (k, v, c.get("valore_num"), c.get("unita"), "correzione a mano",
                                            c.get("perche", "derivati_correzioni.json"), None)
    return tutte, scartati


def scrivi(con, tutte):
    cur = con.cursor()
    for k, et, breve, ordine, gruppo in CHIAVI:
        cur.execute("INSERT INTO attributo (chiave, etichetta, gruppo, nuovo, ordine, breve) VALUES (%s, %s, %s, false, %s, %s) "
                    "ON CONFLICT (chiave) DO UPDATE SET etichetta = EXCLUDED.etichetta, gruppo = EXCLUDED.gruppo, "
                    "ordine = EXCLUDED.ordine, breve = EXCLUDED.breve", (k, et, gruppo, ordine, breve))
    cur.execute(SCHEMA)
    cur.execute("DELETE FROM materiale_derivato")
    righe = [(cod,) + r for cod, per in tutte.items() for r in per.values()]
    psycopg2.extras.execute_values(cur, "INSERT INTO materiale_derivato (codice, chiave, valore, valore_num, unita, regola, "
                                        "da, fonte) VALUES %s", righe, page_size=2000)
    con.commit()
    cur.execute("ANALYZE materiale_derivato")
    con.commit()
    return len(righe)


def riepilogo(articoli, tutte, scartati):
    per_chiave = collections.Counter()
    per_regola = collections.Counter()
    for per in tutte.values():
        for k, r in per.items():
            per_chiave[k] += 1
            per_regola[(k, r[4])] += 1
    print("articoli: %d, con almeno un dato ricavato: %d" % (len(articoli), len(tutte)))
    for k, *_ in CHIAVI:
        print("  %-17s %6d" % (k, per_chiave[k]), "  ", "; ".join("%s %d" % (rg, n) for (kk, rg), n in
                                                                 per_regola.most_common() if kk == k))
    # copertura per famiglia madre dei raccordi
    print("\nmisure / forma / tubo per famiglia (articoli: con misure, scartati, con forma, con tubo):")
    cop = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for a in articoli:
        g = a[6] or a[5]
        if g in MADRI_MISURE or a[5] in MADRI_MISURE:
            x = cop[g]
            x[0] += 1
            per = tutte.get(a[0], {})
            x[1] += "misure" in per
            x[2] += "misure" in scartati.get(a[0], {})
            x[3] += "forma" in per
            x[4] += "tubo" in per
    for g, (n, mi, sc, fo, tu) in sorted(cop.items(), key=lambda x: -x[1][0]):
        print("  %-26s %5d   misure %5d (%3.0f%%)  scartati %4d  forma %5d  tubo %5d" % (g, n, mi, 100 * mi / n, sc, fo, tu))
    motivi = collections.Counter()
    for sc in scartati.values():
        for k, m in sc.items():
            motivi[(k, re.sub(r" «.*", "", m))] += 1
    print("\nscartati (chiave, motivo):")
    for (k, m), n in motivi.most_common(20):
        print("  %-17s %-55s %5d" % (k, m, n))
    valori = collections.Counter((k, r[1]) for per in tutte.values() for k, r in per.items()
                                 if k in ("forma", "tubo", "materiale_gruppo"))
    for k in ("forma", "tubo", "materiale_gruppo"):
        print("\n%s:" % k, ", ".join("%s %d" % (v, n) for (kk, v), n in valori.most_common() if kk == k))


def mostra(articoli, tutte, chiave, quanti):
    nomi = {a[0]: a for a in articoli}
    cod = [c for c, per in tutte.items() if chiave in per]
    random.seed(7)
    for c in sorted(random.sample(cod, min(quanti, len(cod))), key=lambda c: (nomi[c][1], nomi[c][2])):
        r = tutte[c][chiave]
        print("%-22s %-60s -> %-34s [%s: %s]" % (nomi[c][1][:22], nomi[c][2][:60], r[1], r[4], r[5][:70]))


def mostra_scartati(articoli, scartati, chiave, quanti):
    nomi = {a[0]: a for a in articoli}
    cod = [c for c, sc in scartati.items() if chiave in sc]
    random.seed(7)
    for c in sorted(random.sample(cod, min(quanti, len(cod))), key=lambda c: (nomi[c][1], nomi[c][2])):
        print("%-22s %-70s  %s" % (nomi[c][1][:22], nomi[c][2][:70], scartati[c][chiave]))


def dettaglio(articoli, attr, codici=(), cerca=""):
    rx = re.compile(cerca, re.I) if cerca else None
    for a in articoli:
        if (codici and a[0] not in codici) or (rx and not rx.search(a[2])):
            continue
        righe, sc = ricava(a, attr.get(a[0], {}))
        print("%s  [%s] %s  (%s%s)" % (a[0], a[1], a[2], a[5], " / " + a[6] if a[6] else ""))
        for r in righe:
            print("     %-17s %-34s %s: %s%s" % (r[0], r[1], r[4], r[5][:90], " — " + r[6] if r[6] else ""))
        for k, m in sc.items():
            print("     %-17s (scartato) %s" % (k, m))


def foto(tutte, file):
    with open(file, "w", encoding="utf-8", newline="\n") as f:
        for c in sorted(tutte):
            for k in sorted(tutte[c]):
                f.write("%s|%s|%s\n" % (c, k, tutte[c][k][1]))
    print("fotografia di %d righe in %s" % (sum(len(p) for p in tutte.values()), file))


def confronta(a, b):
    def carica(file):
        d = {}
        with open(file, encoding="utf-8") as f:
            for riga in f:
                c, k, v = riga.rstrip("\n").split("|", 2)
                d[(c, k)] = v
        return d
    x, y = carica(a), carica(b)
    per = collections.defaultdict(lambda: [0, 0, 0, []])
    for key in set(x) | set(y):
        k = key[1]
        if key not in x:
            per[k][0] += 1
            per[k][3].append("+ %s %s" % (key[0], y[key]))
        elif key not in y:
            per[k][1] += 1
            per[k][3].append("- %s %s" % (key[0], x[key]))
        elif x[key] != y[key]:
            per[k][2] += 1
            per[k][3].append("~ %s %s -> %s" % (key[0], x[key], y[key]))
    if not per:
        print("nessuna differenza")
    for k, (piu, meno, cambiati, es) in sorted(per.items()):
        print("%-17s nuovi %d, tolti %d, cambiati %d" % (k, piu, meno, cambiati))
        for e in sorted(es)[:12]:
            print("     " + e)


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--prova", action="store_true", help="non scrive: conta e mostra")
    ap.add_argument("--codice", action="append", default=[], help="mostra i dati ricavati di questo articolo (ripetibile)")
    ap.add_argument("--cerca", default="", help="mostra i dati ricavati degli articoli il cui nomeV1 combacia (regex)")
    ap.add_argument("--mostra", default="", help="esempi a caso di questa chiave")
    ap.add_argument("--scartati", default="", help="gli articoli saltati da questa chiave, con il motivo")
    ap.add_argument("--quanti", type=int, default=40)
    ap.add_argument("--foto", default="", help="scrive la fotografia codice|chiave|valore in questo file (non scrive nel db)")
    ap.add_argument("--confronta", nargs=2, metavar=("PRIMA", "DOPO"))
    a = ap.parse_args()
    if a.confronta:
        confronta(*a.confronta)
        return
    con = connetti()
    articoli, attr = leggi(con.cursor())
    if a.codice or a.cerca:
        dettaglio(articoli, attr, set(a.codice), a.cerca)
        return
    tutte, scartati = calcola(articoli, attr)
    if a.foto:
        foto(tutte, a.foto)
        return
    if a.mostra:
        mostra(articoli, tutte, a.mostra, a.quanti)
        return
    if a.scartati:
        mostra_scartati(articoli, scartati, a.scartati, a.quanti)
        return
    riepilogo(articoli, tutte, scartati)
    if not a.prova:
        n = scrivi(con, tutte)
        print("\nscritte %d righe in materiale_derivato (vista attributo_tutti)" % n)


if __name__ == "__main__":
    main()
