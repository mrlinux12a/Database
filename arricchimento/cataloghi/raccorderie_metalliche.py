# -*- coding: utf-8 -*-
"""Catalogo "Raccorderie Metalliche" (Raccorderie Metalliche S.p.A., Campitello di Marcaria MN; marchio RM). 5.069 articoli in
5 Linee del CSV: sistemi di raccordi a pressare (inoxPRES acciaio inox 316L/304L, varianti Gas/Steam/HT/Uniko, steelPRES
acciaio al carbonio zincato, aesPRES rame/bronzo e Uniko, marinePRES cupronichel, tubi, attrezzature Klauke/Novopress, O-ring),
raccordi a saldare e filettati in acciaio inox (curve, riduzioni, tee, fondelli, flange, raccorderia filettata, valvole a sfera,
collari e fissaggi inox), raccordi a saldare e filettati in acciaio al carbonio (nero e zincato, flange, bulloni, guarnizioni),
collari e sistemi di staffaggio (profili, mensole, collari, staffe per sanitari), tappi e accessori per radiatori.

Come si legge la descrizione: «<articolo> [sigle] <tipo> <specifiche> Ø<misure> <materiale> [Pressare|Saldare]».
  * Il numero iniziale e' l'ARTICOLO RM («181/450», «183/000», «268/z», «700/316l», «92l»), seguito a volte da SIGLE di
    variante: G = gas, Gu = gas Uniko, U = Uniko, Unw = Uniko 304L, Nw = 304L, St = steam, Ht = HT free (O-ring FKM),
    Cn = cupronichel (marinePRES), Npt = filetto NPT (-> filettatura «NPT»), Inox = versione inox (-> materiale), M = maschio,
    Iso, I, Tmp/Tms/Tm-clip (bulloni per profili). -> tipo_base = gamma + articolo + sigle («Inoxpres 181/450 G»,
    «Steelpres 381/450»), «articolo 268/Z» fuori dai sistemi a pressare; in fondo al nomeV1, tolto dal nomeV2.
  * La GAMMA viene dalla Serie del CSV (VUOLE_RIGA): «… Inoxpres …», «… Inoxpres Uniko …», «… Steelpres …», «Raccordi Rame
    Pressare Aespres / Uniko …», «… Marinepres …». Le parole Inoxpres/Steelpres/Aespres/Uniko/Marinepres della descrizione
    si tolgono dal testo (sono nel tipo_base). Nelle attrezzature «per tubi Inoxpres» resta (compatibilita').
  * Ø dei raccordi a pressare = Ø esterno del tubo in mm (Ø15, Ø76,1, Ø28x22x28) -> diametro «28 x 22 x 28 mm»; i pollici
    («Ø15x1/2"m») -> attacco «1/2" M»; la lettera m/f dopo il pollice resta nel gruppo («Ø15x1/2"M»).
    Raccordi A SALDARE «Ø3/4"x26,9»: il pollice e' la misura NOMINALE, 26,9 il Ø esterno -> diametro 26,9 mm, nessun attacco;
    «Ø5"» da solo (tee a saldare), valvole /SW /BW e bocchettoni «… Saldare» senza lettera m/f: pollice nominale ->
    diametro «5" (nominale)», nessun attacco.
    Tubi «Ø15x1mm», «Ø54x1,5» -> diametro + spessore (mm come il gruppo Ø); «Barra 6m» -> lunghezza «barra da 6 m».
    Tronchetti, barilotti e viti di allungamento: «Ø1"x35mm», «Ø1"xL.70mm», «L.100» -> attacco + lunghezza; «L.N» senza unita'
    preso in mm come le sorelle 530/I e 600/I che scrivono «mm» (AMBIGUE, una frase per articolo).
    Collari «Ø3/8" Per Tubo Ø16÷18» -> diametro «16÷18 mm» (il campo del tubo); solo «Ø1"» -> diametro 1" (come Oter).
    Mensole, viti, rondelle «Ø8,8x245», «Ø4x40», «Ø40x4»: Ø = prima misura, il resto (senza unita') resta nel nome (AMBIGUE).
  * Flange «Pn6 Dn15 Ø1/2"»: PN, DN; il pollice e' la misura nominale (attacco solo per le flange FILETTATE); v2 toglie
    «DN15 Ø1/2"» insieme. «Uni6091», «Uni2253», «Din2642» -> normativa.
  * «Sp.2» -> spessore 2 mm (il sito dice «in 2 e 3 mm di spessore» per i raccordi a saldare inox).
  * Materiale: «Acciaio Inox Aisi 316l» -> «acciaio inox AISI 316L» (anche «Aisi316l» da solo); «Inox 444»; «Inox»;
    «Acciaio Zincato/Nero/Verniciato» -> acciaio + finitura; «Ottone Cromato/Nichelato»; Rame; Cupronichel; Ghisa; Nylon;
    Plastica; PVC; Alluminio; O-ring «In Epdm/Fkm/Hnbr/Nbr/Mvq» -> materiale. «Zincato» da solo -> finitura.
    Colori (nero, verde, giallo, rosso, blu, bianco) -> colore (non per le valvole a sfera 982/F: colore della leva?, AMBIGUE).
  * Gas (parola, sigla G/Gu o Serie «Gas») -> fluidi «gas»; «Acqua/gas» -> «acqua e gas»; Steam (o Serie Steam) -> «vapore»;
    «aria compressa». Eccezione: «Ø1/2"m Gas M8» (222) = filetto gas -> filettatura «gas».
  * tipo_raccordo «a pressare»: parola «Pressare», o raccordo (curva, gomito, tee, manicotto, riduzione, bocchettone, tappo,
    raccordo, croce, sorpasso / S di scavalcamento) di una Serie «Raccordi …» della Linea dei sistemi a pressare; «a saldare»:
    parola «Saldare». 269/F-M «Manicotto misto filettato» (senza «Pressare») non prende nulla: non si sa se e' a pressare.
  * «Destro/Sinistro» di tappi e riduzioni per radiatori -> filettatura «filettatura destra/sinistra».
  * «Fkm-ht» -> guarnizione «O-ring FKM-HT»; «Gommato/Con Gomma» -> guarnizione «gomma» («con gomma» nel nome).
  * «per profilo 41», «per radiatori in alluminio» -> compatibilita'; «parete cartongesso» -> installazione «parete in
    cartongesso»; nelle attrezzature «per UAP2/3L/4L-UNP2», «per ACO203XL-ZB221» -> compatibilita'.
  * Serie «Raccorderia Filettata Iso 4144» -> normativa «ISO 4144».
  * Aespres della Serie «Racc.Rame Pressare Uniko Acq/Gas» scritti come «Gomito Rame 90  28f-3/4f   Aespres Acqua/gas»,
    «Manicotto Rame  35f-1'1/4m»: riscritti nella forma delle sorelle («Gomito 90° femmina/femmina Ø28x3/4"F in rame, per
    acqua e gas»); «1'» = 1" (apostrofo per i pollici), «C/batt.» = con battuta, «Flang.» = con flangia, «Ff/Mf» = femmina/
    femmina, maschio/femmina.
  * Descrizioni in maiuscolo o troncate: `FIX` (solo testo del catalogo).
Dati di famiglia dal sito www.racmet.com in `raccorderie_metalliche_fonti.py` (vedi il suo docstring; il catalogo online
catalog.racmet.com NON e' usato: robots.txt «Disallow: /»).
"""
import re

from ..comuni import F, it, numero
from . import raccorderie_metalliche_fonti as fonti

VUOLE_RIGA = True

FIX = {   # descrizioni in maiuscolo / troncate / fuori schema, riscritte con il solo testo del catalogo
    "397308015": '397 Curva 90° Maschio/femmina Ø15x3/8"m Steelpres',            # «CURVA 90 MF 3/8X15 STEELPRES»
    "092100316": '92 Gomito 90° Ø1" Maschio/femmina Acciaio Inox Aisi 316',       # «GOMITO 90 MF 1 AISI316»
    "090112316": '90 Gomito 90° Ø1.1/2" Femmina/femmina Acciaio Inox Aisi 316',   # «GOMITO 90 FF 11/2 AISI316»
    "11504241G": "O-ring In Nbr Gas Giallo Ø42mm",                                # «O-RING NBR [GIALLO] GAS DM 42»
    "432350316": "432/316l Flangia Cieca EN1092/5 Pn10 Dn350 Acciaio Inox Aisi 316l",   # «FLANGIA CIECA EN1092/5 DN350 PN10 316L»
    "690304015AG": "Manicotto Rame 15f-3/4f Aespres Acqua/gas",                   # «Manic. Fil. F 3/4x15 Aespres Acquagas»
    "687304018AG": "Manicotto Rame 18f-3/4m Aespres Acqua/gas",                   # «… Aespres Acqua» (troncata)
    "183018012UNW": '183/002 Unw Manicotto Ø18x1/2" Con Dado Acciaio Inox Aisi 304l Pressare',   # «… Con D Acciaio …»
    "189102022MF": '189 MF Tee Ø22x1/2"x22 Maschio/femmina Acciaio Inox Aisi 316l Pressare',    # «189/maschio/femmina Tee …»
    "189304028MF": '189 MF Tee Ø28x3/4"x28 Maschio/femmina Acciaio Inox Aisi 316l Pressare',
    # tipo «Bullone» non scritto: preso dalle sorelle 214 («214 Tm/clip Bullone M8x40 Profilo 27/18-28/30-32/20»)
    "214010040I": "214 Tm/clip Inox Bullone M10x40 Profilo 27/30/32 Acciaio Inox Aisi 316",
    "214008040I": "214 Tm/clip Inox Bullone M8x40 Profilo 27/30/32 Acciaio Inox Aisi 316",
    # «Per Tubo Acciaio Inox Aisi 304»: il materiale e' del collare come nelle sorelle 156 (AMBIGUE)
    "156015304": "156 Collare Ø15 Per Tubo, Acciaio Inox Aisi 304",
}
FRASI = {
    "214010040I": "Tipo «bullone» non scritto (la descrizione comincia con «Tm/clip Inox M10x40»): preso dalle sorelle 214",
    "214008040I": "Tipo «bullone» non scritto (la descrizione comincia con «Tm/clip Inox M8x40»): preso dalle sorelle 214",
    "156015304": "«Per Tubo Acciaio Inox Aisi 304»: materiale del collare o del tubo? Preso come materiale del collare come le "
                 "sorelle 156 «… Per Tubo Ø16÷18 Acciaio Inox Aisi 304»",
}

VARIANTI = {"g", "gu", "u", "unw", "nw", "st", "ht", "cn", "npt", "inox", "m", "m_u", "i", "iso", "tmp", "tms", "tm/clip",
            "ma/s", "ma", "mu", "m2-4", "p", "p6", "ig", "mf"}
GAMMA_PAROLE = r"\b(?:inoxpres|steelpres{1,2}|aespres|marinepres|uniko)\b"
RACCORDI = r"^(?:curva|gomito|tee|manicotto|mezzo manicotto|riduzione|bocchettone|tappo|raccordo|croce|sorpasso|adattatore|" \
           r"s di scavalcamento|scavalco)\b"
FILETTATI_LUNGHI = r"^(?:tronchetto|barilotto|vite di allungamento|manicotto maschio/femmina)\b"   # pollice x lunghezza
POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'
SIGLE = {"aisi": "AISI", "ptfe": "PTFE", "epdm": "EPDM", "fkm": "FKM", "fkm-ht": "FKM-HT", "hnbr": "HNBR", "nbr": "NBR",
         "mvq": "MVQ", "pvc": "PVC", "npt": "NPT", "iso": "ISO", "wc": "WC", "ts": "TS", "pe": "PE", "fm-ul": "FM-UL",
         "ss": "SS", "s.s.": "S.S.", "klauke": "Klauke", "novopress": "Novopress", "besser": "Besser", "genovese": "Genovese",
         "inoxpres": "Inoxpres", "steelpres": "Steelpres", "i-press": "I-Press", "cento": "Cento", "duecento": "Duecento",
         "plus": "Plus", "usa": "USA", "y": "Y", "s": "S", "3d": "3D", "rr": "RR", "en1092/5": "EN1092/5", "mini": "Mini",
         "wireless": "wireless", "xl": "XL", "bt": "BT", "kit": "kit", "nw": "NW", "zb": "ZB", "aco": "ACO",
         "ansi": "ANSI", "uniko": "Uniko"}
CORREZIONI = [
    (r"\bbochettone\b", "bocchettone"), (r"\bacciao\b", "acciaio"), (r"\basquadra\b", "a squadra"),
    (r"\bsteelpress\b", "steelpres"), (r"\bunita esterna\b", "unità esterna"), (r"\b3vie\b", "3 vie"),
    (r"\b3pezzi\b", "3 pezzi"), (r"\b2batterie\b", "2 batterie"), (r'"s" di scavalcamento', "S di scavalcamento"),
    (r"\baisi(3\d\dl?)\b", r"aisi \1"), (r"\bcupro nichel\b", "cupronichel"),
    (r"\braccordo (?=tee\b|manicotto\b)", ""), (r"\bwc/bidet\b", "WC/bidet"), (r"\btappo di chiusura\b", "tappo chiusura"),
    (r"\bdima 3d\b", "dima 3D"), (r"\bvalvola sfera\b", "valvola a sfera"), (r"\bvalvola ritegno\b", "valvola di ritegno"),
    (r"\bflangia collarino\b", "flangia a collarino"), (r"\bmisto filetto\b", "misto filettato"),
    (r"\btappo chiusura\b", "tappo di chiusura"), (r"\bvite allungamento\b", "vite di allungamento"),
    (r"\b(profilo )ø", r"\1"), (r"\b(adattatore femmina/femmina) (\d+x\d+)\b", r"\1 ø\2"), (r"(\d)mm÷", r"\1÷"),
]


def _poll(t):
    """'1.1/2"' -> 1.5"""
    t = t.rstrip('"MFmf ')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _aespres_ag(d):
    """«Gomito Rame 90  28f-3/4f   Aespres Acqua/gas» -> «Gomito 90° Femmina/femmina Ø28x3/4"f Rame Aespres Acqua/gas»."""
    m = re.match(r"(\w+)\s+rame\s+(.*?)\s*aespres\s+(acqua/gas)$", d, re.I)
    if not m:
        return d
    tipo, resto, fl = m.group(1), m.group(2), m.group(3)
    resto = re.sub(r"\bc/batt\.\s*", "Con Battuta ", resto, flags=re.I)
    flang = bool(re.match(r"flang\.", resto, re.I))
    resto = re.sub(r"^flang\.\s*", "", resto, flags=re.I)
    ang = re.match(r"(90|45)\s+", resto)
    if ang:
        resto = resto[ang.end():]
    lett = re.match(r"(ff|mf)\s+", resto, re.I)
    if lett:
        resto = resto[lett.end():]
    extra = ""
    if resto.lower().startswith("con battuta "):
        extra, resto = " Con Battuta", resto[12:]
    tok = resto.strip().split("-")
    lettere, parti = [], []
    for t in tok:
        mt = re.fullmatch(r"(\d+)(?:'(\d/\d)?|(/\d+))?([mf])?", t.strip(), re.I)
        if not mt:
            return d
        n, fraz_ap, fraz, l = mt.groups()
        if "'" in t or fraz:
            p = n + ("." + fraz_ap if fraz_ap else "") + (fraz or "") + '"' + (l or "")
        else:
            p = n
        lettere.append((l or "").lower())
        parti.append(p)
    mf = ""
    if lett:
        mf = {"ff": "Femmina/femmina", "mf": "Maschio/femmina"}[lett.group(1).lower()]
    elif all(lettere) and len(lettere) >= 2:
        mf = "/".join({"f": "femmina", "m": "maschio"}[x] for x in lettere)
        mf = mf[:1].upper() + mf[1:]
    s = tipo
    if ang:
        s += " " + ang.group(1) + "°"
    if mf:
        s += " " + mf
    if flang:
        s += " Con Flangia"
    s += extra + " Ø" + "x".join(parti) + " Rame Aespres " + fl
    return s


def _gamma(serie):
    s = serie.lower()
    if "attrezzature" in s or "benda" in s:
        return None
    if "inoxpres uniko" in s:
        return "Inoxpres Uniko"
    for k, g in (("inoxpres", "Inoxpres"), ("steelpres", "Steelpres"), ("marinepres", "Marinepres")):
        if k in s:
            return g
    if "rame pressare" in s:
        return "Aespres Uniko" if "uniko" in s else "Aespres"
    return None


AMB_LOC = []     # frasi di ambiguita' trovate dentro analizza (svuotata a ogni articolo)


def _analizza(cod, descr, riga):
    del AMB_LOC[:]
    riga = riga or {}
    serie, linea = riga.get("serie") or "", riga.get("linea") or ""
    d = " ".join(FIX.get(cod, descr).split())
    d = _aespres_ag(d)
    at = {}
    gamma = _gamma(serie)

    # --- articolo e sigle di variante -----------------------------------------------------------------------------------
    articolo, variante = "", []
    m = re.match(r"(\d{2,3}[a-z]{0,3}(?:[/-][a-z0-9_.]+)*)\s+", d, re.I)
    if m:
        articolo, d = m.group(1), d[m.end():]
        while True:
            mv = re.match(r"(\S+)\s+", d)
            if mv and mv.group(1).lower() in VARIANTI and not re.match(r"\S+\s+(?:x|ø)", d, re.I):
                variante.append(mv.group(1).lower())
                d = d[mv.end():]
            else:
                break
    # mensole per profili «208 L 30/32 Mensola …», «207 T 30 Mensola …»: la sigla e la misura del profilo
    mm = re.match(r"([lt]) ([\d/]+) (mensola .*)$", d, re.I)
    if mm:
        variante.append(mm.group(1).lower())
        d = mm.group(3) + " per profilo " + mm.group(2)
    elif re.match(r"l profilo\b", d, re.I):          # «157-p6 L Profilo 41x41x2»
        variante.append("l")
        d = d[2:]
    s = d.lower()
    for a, b in CORREZIONI:
        s = re.sub(a, b, s)
    if gamma:
        s = re.sub(GAMMA_PAROLE, " ", s)
    s = " ".join(s.split())

    # --- tipo di raccordo --------------------------------------------------------------------------------------------------
    racc = None
    if re.search(r"^(?:mensola|staffa|supporto)\b", s):      # «Mensola Saldare A Parete»: non e' un raccordo
        s = re.sub(r"\bsaldare\b", "da saldare", s)
    elif re.search(r"\bpressare\b", s):
        racc = "a pressare"
    elif re.search(r"\bsaldare\b", s):
        racc = "a saldare"
    s = re.sub(r"\s*\b(?:pressare|(?<!da )saldare)\b", "", s)
    raccordo_gamma = bool(gamma) and "racc" in serie.lower() and bool(re.match(RACCORDI, s)) and racc != "a saldare" \
        and not articolo.startswith("269")        # 269 «Manicotto misto filettato»: non si sa se e' a pressare
    if racc is None and raccordo_gamma:
        racc = "a pressare"
    if racc:
        at["tipo_raccordo"] = F(racc)

    # --- fluidi ---------------------------------------------------------------------------------------------------------
    fluido = None
    if re.search(r"\bacqua/gas\b", s):
        fluido = "acqua e gas"
        s = re.sub(r"\s*\bacqua/gas\b", "", s)
    if articolo.startswith("222") and re.search(r'"m gas\b', s):
        at["filettatura"] = F("gas")
        s = s.replace('"m gas', '"m gas').replace(" gas m", " gas, M")
    elif re.search(r"\bgas\b", s):
        fluido = fluido or "gas"
        s = re.sub(r"\s*\b(?:per )?gas\b", "", s)
    elif {"g", "gu", "ig"} & set(variante) or (raccordo_gamma and " gas " in " " + serie.lower() + " "):
        fluido = "gas"
    if re.search(r"\bsteam\b", s):
        fluido = "vapore"
        s = re.sub(r"\s*\bsteam\b", "", s)
    elif raccordo_gamma and "steam" in serie.lower():
        fluido = "vapore"
    if re.search(r"\b(?:per )?(?:impianto )?aria compressa\b", s):
        fluido = "aria compressa"
        s = re.sub(r"\s*\bper (?:impianto )?aria compressa\b", "", s)
    if fluido:
        at["fluidi"] = F(fluido)

    # --- guarnizione / O-ring -------------------------------------------------------------------------------------------
    if re.search(r"\bfkm-ht\b", s):
        at["guarnizione"] = F("O-ring FKM-HT")
        s = re.sub(r"\bfkm-ht\b", "con o-ring fkm-ht", s)
    if re.search(r"\bgommat[oi]\b|\bcon gomma\b", s):
        at["guarnizione"] = F("gomma")
        s = re.sub(r"\bgommat[oi]\b", "con gomma", s)
        s = re.sub(r"\bcon gomma\b(.*)\bcon gomma\b", r"con gomma\1", s)

    # --- materiale e finitura ---------------------------------------------------------------------------------------------
    corpo, coda = s, ""
    mat = fin = None
    regole_mat = [
        (r"\b(?:acciaio inox )?aisi (316l|304l|316|304)\b", lambda g: "acciaio inox AISI " + g.upper()),
        (r"\binox 444\b", lambda g: "acciaio inox 444"),
        (r"\bacciaio inox\b", lambda g: "acciaio inox"),
        (r"\bcupronichel\b", lambda g: "cupronichel"),
        (r"\bottone\b", lambda g: "ottone"), (r"\brame\b", lambda g: "rame"), (r"\bghisa\b", lambda g: "ghisa"),
        (r"\bnylon\b", lambda g: "nylon"), (r"\bplastica\b", lambda g: "plastica"), (r"\balluminio\b", lambda g: "alluminio"),
        (r"\bin (epdm|fkm|hnbr|nbr|mvq|pvc)\b", lambda g: g.upper()), (r"\bpvc\b", lambda g: "PVC"),
        (r"^(?:o-ring|guarnizione) (epdm|fkm|hnbr|nbr|mvq)\b(?!-)", lambda g: g.upper()),
        (r"\bcartoncino\b", lambda g: "cartoncino"),
        (r"\bacciaio\b", lambda g: "acciaio"),
    ]
    for rx, f in regole_mat:          # non il materiale del tubo o del radiatore a cui va («per tubo rame»)
        mm_ = next((x for x in re.finditer(rx, corpo)
                    if not re.search(r"\bper (?:tubo|tubi|radiator[ei]|raccordo)(?: in)?\s*$", corpo[:x.start()])), None)
        if mm_:
            mat = f(mm_.group(1) if mm_.groups() else "")
            a_, b_ = mm_.span(1) if rx.startswith("^") else mm_.span()       # «Guarnizione Hnbr»: resta «guarnizione»
            prima = re.sub(r"\bin\s*$", "", corpo[:a_])                      # «Morsetto In Ghisa M12»: via anche «in»
            corpo = prima + " " + corpo[b_:]
            break
    corpo = re.sub(r"\b(?:acciaio inox|aisi)\b(?!\s*\d)", " ", corpo) if mat and mat.startswith("acciaio inox") else corpo
    if mat is None and "inox" in variante:
        mat = "acciaio inox"
    if mat is None and re.search(r"\binox\b", corpo):
        mat = "acciaio inox"
        corpo = re.sub(r"\binox\b", " ", corpo, count=1)
    regole_fin = [
        (r"\bzincato esterno\b", "zincato esterno"), (r"\bzincato rivestito polipropilene\b", "zincato, rivestito in polipropilene"),
        (r"\bzincat[oaie](?=/bianco)", "zincato"), (r"\bzincat[oaie]\b", "zincato"), (r"\bnero\b(?=.*$)", None),
        (r"\bverniciato\b", "verniciato"), (r"\bcromato\b", "cromato"), (r"\bnichelato\b", "nichelato"),
    ]
    for rx, v in regole_fin:
        mf_ = re.search(rx, corpo)
        if not mf_:
            continue
        if v is None:            # «nero» e' finitura solo dopo «acciaio» (acciaio nero); altrove e' un colore
            if mat == "acciaio" and re.search(r"^\s*nero\b", corpo[mf_.start():]) and not re.search(r"o-ring|guarnizion", corpo):
                fin = "nero"
                corpo = corpo[:mf_.start()] + " " + corpo[mf_.end():]
            continue
        fin = fin or v
        corpo = corpo[:mf_.start()] + " " + corpo[mf_.end():]
    s = " ".join((corpo + " " + coda).split())
    s = s.replace("/bianco", " bianco")
    if mat:
        at["materiale"] = F(mat)
    if fin:
        at["finitura"] = F(fin)

    # --- colore ----------------------------------------------------------------------------------------------------------
    mc = re.search(r"\b(nero|verde|giallo|rosso|blu|bianco)\b", s)
    if mc:
        if s.startswith("valvola"):
            AMB_LOC.append("«%s» della valvola: colore della leva/maniglia? Nessun colore, lasciato nel nome" % mc.group(1))
        elif re.search(r"\b(?:cappuccio|etichetta)\s+" + mc.group(1), s):
            pass
        else:
            at["colore"] = F(mc.group(1))

    # --- misure scritte in modo particolare -------------------------------------------------------------------------------
    s = re.sub(r'(\d)"(\d)/(\d)', r'\1.\2/\3"', s)                     # 1"1/2 -> 1.1/2"
    s = re.sub(r'(?<![\d./])(\d) (\d/\d)"', r'\1.\2"', s)                # 1 1/4" -> 1.1/4"
    s = re.sub(r'(?<=ø)(\d+\.\d+/\d+|\d+/\d+)(?=x)', r'\1"', s)          # Ø1.1/4x1/2" -> Ø1.1/4"x1/2"
    s = re.sub(r'"maschio/femminax(\d+)', r'"x\1', s)                     # 529: Ø1"maschio/femminax20
    s = re.sub(r'xl\.(\d+)', r' l.\1', s)                                # Ø1"xl.70mm
    s = re.sub(r'(?<=[\d"])xm(?=\d)', " m", s)                          # Ø3/8"xm6, Ø244xm16
    if articolo.lower().startswith("195/004"):                           # «Valvola Ritegno Dn18»: Ø del tubo
        s = re.sub(r"\bdn(\d+(?:,\d+)?)\b", r"ø\1", s)
        AMB_LOC.append("«Dn» della valvola di ritegno 195/004: e' il Ø del tubo (DN18, DN35 non esistono; le sorelle 195/003 "
                       "scrivono Ø): preso come Ø")
    neb = re.search(r'dn10/24"', s)
    if neb:
        s = s.replace('dn10/24"', "@NEB@")
        AMB_LOC.append("«DN10/24\"» del nebulizzatore: DN e filetto? Nessun attributo, lasciato nel nome")

    # --- PN, DN -----------------------------------------------------------------------------------------------------------
    mp = re.search(r"\bpn\s?(\d+(?:/\d+)?)\b", s)
    if mp:
        at["pn"] = F("PN" + mp.group(1), num=float(mp.group(1).split("/")[0]), unita="PN")
        s = s[:mp.start()] + "PN" + mp.group(1) + s[mp.end():]
    md = re.search(r"\bdn\s?(\d+)\b", s)
    if md:
        at["dn"] = F("DN" + md.group(1), num=float(md.group(1)), unita="DN")
        s = s[:md.start()] + "DN" + md.group(1) + s[md.end():]

    # --- gruppi Ø ---------------------------------------------------------------------------------------------------------
    tipo_prod = s
    tubo_per = re.search(r"\bper tubo ø(\d+(?:,\d+)?)÷(\d+(?:,\d+)?)(?:\s?mm)?", s)
    gruppi = list(re.finditer(r'ø((?:\d+(?:[.,/]\d+)*(?:"[mf]?)?(?:mm)?)(?:[x÷/-](?:\d+(?:[.,/]\d+)*(?:"[mf]?)?(?:mm)?))*)', s))
    if tubo_per:
        a, b = tubo_per.group(1), tubo_per.group(2)
        at["diametro"] = F("%s÷%s mm" % (a, b), num=numero(a), unita="mm")
    pollici, millimetri = [], []
    nuovo = s
    for i, g in enumerate(gruppi):
        testo = g.group(1)
        unita_mm = testo.endswith("mm")
        t = testo[:-2] if unita_mm else testo
        if tubo_per and g.start() == tubo_per.start() + len("per tubo "):
            nuovo = nuovo.replace(g.group(0), "Ø%s÷%s mm" % (tubo_per.group(1), tubo_per.group(2)), 1)
            continue
        if tubo_per:                                       # collare: vale il campo del tubo, il resto resta nel nome
            nuovo = nuovo.replace(g.group(0), "Ø" + g.group(1), 1)
            continue
        if i > 0 and "diametro" in at and not re.search(r'"', t):
            continue                                       # secondo Ø (flangia del tappo, ecc.): resta nel nome
        rng = re.fullmatch(r"(\d+(?:,\d+)?)([÷/-])(\d+(?:,\d+)?)", t)
        if rng:
            nuovo = nuovo.replace(g.group(0), "Ø" + testo, 1)
            if "diametro" not in at:
                at["diametro"] = F("%s%s%s mm" % (rng.group(1), "÷" if rng.group(2) != "/" else "/", rng.group(3)),
                                   num=numero(rng.group(1)), unita="mm")
            continue
        tok = t.split("x")
        mm_tok, in_tok = [], []
        for k in tok:
            mi = re.fullmatch(r'(%s)([mf])?' % POLL, k)
            if mi:
                in_tok.append((mi.group(1), (mi.group(2) or "").upper()))
            elif re.fullmatch(r"\d+(?:,\d+)?", k):
                mm_tok.append(k)
            else:
                mm_tok = in_tok = None
                break
        if mm_tok is None:
            continue
        disp = []
        for k in tok:
            mi = re.fullmatch(r'(%s)([mf])?' % POLL, k)
            disp.append(mi.group(1) + (mi.group(2) or "").upper() if mi else k)
        testo_nome = "Ø" + "x".join(disp) + (" mm" if unita_mm else "")
        saldare = racc == "a saldare" or re.search(r"\bsaldat[oa]\b", s)
        if re.match(FILETTATI_LUNGHI, tipo_prod) and in_tok and mm_tok and len(tok) == 2 and tok[0] == in_tok[0][0] + (in_tok[0][1].lower()):
            p, l = in_tok[0]
            at["attacco"] = F(p + (" " + l if l else ""), num=_poll(p), unita='"')
            L = mm_tok[0]
            at["lunghezza"] = F(L + " mm", num=numero(L), unita="mm")
            if not unita_mm:
                AMB_LOC.append("«x%s» del %s senza unita': preso in mm come le sorelle che scrivono «x35mm»" % (L, tipo_prod.split()[0]))
            testo_nome = "Ø" + disp[0] + " lunghezza %s mm" % L
        elif tipo_prod.startswith("tubo") and len(mm_tok) == 2 and not in_tok:
            at["diametro"] = F(mm_tok[0] + " mm", num=numero(mm_tok[0]), unita="mm")
            at["spessore"] = F(mm_tok[1] + " mm", num=numero(mm_tok[1]), unita="mm")
            testo_nome = "Ø%s, spessore %s mm" % (mm_tok[0], mm_tok[1])
        elif not re.match(RACCORDI + r"|^(?:tubo|valvola|fondello|scarpetta|curva sella|flangia|o-ring|guarnizione|"
                          r"compensatore|collare|cavallotto|graffetta|semicollare|bocchello|passaggio stagno|giunto|"
                          r"deviazione|portagomma|controdado|calotta|nipplo|vite doppia|prolunga|ghiera|filtro|"
                          r"attacco|spelatubi|ganascia|ganasce|catena|catene|adattatore|sbavatore|tagliatubi|marcatore|"
                          r"nebulizzatore|tubo flessibile|o-ring)\b", tipo_prod) and mm_tok and len(tok) > 1 and not in_tok:
            # mensole, viti, rondelle, tasselli: solo la prima misura e' un Ø
            at.setdefault("diametro", F(mm_tok[0] + " mm", num=numero(mm_tok[0]), unita="mm"))
            resto = "x".join(tok[1:])
            AMB_LOC.append("«x%s» dopo Ø%s: misura senza unita' (lunghezza? spessore?): lasciata nel nome" % (resto, mm_tok[0]))
            testo_nome = "Ø%s x %s" % (mm_tok[0], " x ".join(tok[1:]))
        else:
            if mm_tok and "diametro" not in at:
                at["diametro"] = F(" x ".join(mm_tok) + " mm", num=numero(mm_tok[0]), unita="mm")
            if in_tok:
                if mm_tok and saldare and not any(l for _, l in in_tok):
                    pass                                   # raccordo a saldare: pollice = misura nominale
                elif not mm_tok and (saldare or re.search(r"/(?:sw|bw)$", articolo.lower())) and not any(l for _, l in in_tok):
                    p = in_tok[0][0]                       # raccordo a saldare, valvola SW/BW: misura nominale
                    at["diametro"] = F(" x ".join(q for q, _ in in_tok) + " (nominale)", num=_poll(p), unita='"')
                elif tipo_prod.startswith("flangia") and not tipo_prod.startswith("flangia filettata") and "dn" in at:
                    pass                                   # flangia: il pollice accanto al DN e' la misura nominale
                elif re.match(r"^(?:collare|cavallotto|semicollare|graffetta|staffa)\b", tipo_prod) and "diametro" not in at:
                    p = in_tok[0][0]
                    at["diametro"] = F(p, num=_poll(p), unita='"')
                    at["diametro"]["_poll"] = True
                elif "attacco" not in at:
                    at["attacco"] = F(" x ".join(p + (" " + l if l else "") for p, l in in_tok), num=_poll(in_tok[0][0]), unita='"')
        nuovo = nuovo.replace(g.group(0), testo_nome, 1)
    s = nuovo
    if "diametro" in at:
        at["diametro"].pop("_poll", None)
    # valvole a sfera SW/BW: estremita' a saldare, pollice nominale
    if re.search(r"/(?:sw|bw|mbw|fbw)$", articolo.lower()) and "attacco" in at and not re.search(r'"[mf]', s, re.I):
        del at["attacco"]
        AMB_LOC.append("Articolo %s (estremita' a saldare SW/BW): il pollice e' la misura nominale, non un filetto: nessun "
                       "attacco" % articolo.upper())

    # --- maschio / femmina --------------------------------------------------------------------------------------------------
    s = re.sub(r"^(\w+ (maschio|femmina)\b.*?)\s+\2$", r"\1", s)
    mf = re.findall(r"\b(maschio|femmina)(?:/(maschio|femmina))?\b", s)
    if len(mf) == 1:
        a, b = mf[0]
        at["maschio_femmina"] = F(a + ("/" + b if b else ""))
    elif not mf:
        lett = re.findall(r'"([MF])\b', s.replace('"m', '"M').replace('"f', '"F'))
        if lett and len(lett) == len(re.findall(r'\d"', s)):
            at["maschio_femmina"] = F("/".join({"M": "maschio", "F": "femmina"}[x] for x in lett))
    s = re.sub(r'(\d")([mf])(?=x|\b|,|$)', lambda m_: m_.group(1) + m_.group(2).upper(), s)

    # --- altre misure -------------------------------------------------------------------------------------------------------
    ms = re.search(r"\bsp\.\s?(\d+(?:,\d+)?)\s?(mm)?(?![\w,])", s)
    if ms:
        at["spessore"] = F(ms.group(1) + " mm", num=numero(ms.group(1)), unita="mm")
        if not ms.group(2) and not (s.startswith(("curva", "tee", "riduzione", "fondello")) and "saldare" in (racc or "")):
            AMB_LOC.append("«Sp.%s» senza unita': preso in mm" % ms.group(1))
        s = s[:ms.start()] + "spessore %s mm" % ms.group(1) + s[ms.end():]
    ml = re.search(r"\bl\.\s?(\d+(?:,\d+)?)\s?(mm|m)?(?![\w,.\-÷x/])", s)
    if ml and "lunghezza" not in at:
        u = ml.group(2) or "mm"
        n = numero(ml.group(1))
        at["lunghezza"] = F("%s %s" % (ml.group(1), u), num=n * (1000 if u == "m" else 1), unita="mm")
        if not ml.group(2):
            AMB_LOC.append("«L.%s» senza unita': preso in mm come le sorelle («L.70mm» dei barilotti 530/I, «L.545mm» delle "
                           "mensole)" % ml.group(1))
        s = s[:ml.start()] + "lunghezza %s %s" % (ml.group(1), u) + s[ml.end():]
    mb = re.search(r"\bbarr[ae] (\d+)\s?m\b", s) or (re.search(r"\b(\d+)m$", s) if s.startswith("profilo") else None)
    if mb:
        at["lunghezza"] = F("barra da %s m" % mb.group(1), num=float(mb.group(1)) * 1000, unita="mm")
        s = s[:mb.start()] + "barra da %s m" % mb.group(1) + s[mb.end():]
    mr = re.search(r"\brotolo (\d+)\s?m\b", s)
    if mr:
        at["confezione"] = F("rotolo da %s m" % mr.group(1))
        s = s[:mr.start()] + "rotolo da %s m" % mr.group(1) + s[mr.end():]
    mi = re.search(r"\binterasse (\d+)[/-](\d+)\s?(mm)?", s)
    if mi:
        at["interasse"] = F("%s÷%s mm" % (mi.group(1), mi.group(2)), num=float(mi.group(1)), unita="mm")
        if not mi.group(3):
            AMB_LOC.append("«interasse %s/%s» senza unita': preso in mm come la staffa 237 («Interasse 180-230mm»)"
                           % (mi.group(1), mi.group(2)))
        s = s[:mi.start()] + "interasse %s÷%s mm" % (mi.group(1), mi.group(2)) + s[mi.end():]
    mg = re.search(r"\b(\d+)\s?gr\b", s)
    if mg:
        at["peso"] = F(mg.group(1) + " g", num=float(mg.group(1)) / 1000, unita="kg")
        s = s[:mg.start()] + mg.group(1) + " g" + s[mg.end():]
    mv = re.search(r"\b(\d+)\s?ml\b", s)
    if mv:
        at["confezione"] = F(mv.group(1) + " ml")
        s = s[:mv.start()] + mv.group(1) + " ml" + s[mv.end():]
    mt = re.search(r"\b(\d+)v\b(/(?=\d))?", s)
    if mt:
        at["tensione"] = F(mt.group(1) + " V", num=float(mt.group(1)), unita="V")
        s = s[:mt.start()] + mt.group(1) + " V" + (", " if mt.group(2) else "") + s[mt.end():]
    # viti, bulloni, dadi «M8x100mm», «M8x6,5mm»: filetto + lunghezza (altezza del dado) con l'unita' scritta
    mvl = re.search(r"\bm(\d{1,2})x(\d+(?:,\d+)?)\s?mm\b", s)
    if mvl:
        k = "altezza" if s.startswith("dado") else "lunghezza"
        at[k] = F(mvl.group(2) + " mm", num=numero(mvl.group(2)), unita="mm")
        s = s[:mvl.start()] + "m%s %s %s mm" % (mvl.group(1), k, mvl.group(2)) + s[mvl.end():]
    s = re.sub(r"\b(\d+(?:,\d+)?)ah\b", r"\1 Ah", s)
    s = re.sub(r"\b(\d+)µm\b", r"\1 µm", s)
    mdm = re.search(r"\b(\d+(?:,\d+)?)\s?x\s?(\d+(?:,\d+)?)(?:\s?x\s?(\d+(?:,\d+)?))?\s?mm\b", s)
    if mdm and "dimensioni" not in at and "diametro" not in at:
        at["dimensioni"] = F(" x ".join(g for g in mdm.groups() if g) + " mm", num=numero(mdm.group(1)), unita="mm")
    mM = re.search(r"\bm(\d{1,2})(?:/m?(\d{1,2}))?(?=x\d|\b)", s)
    if mM and "attacco" not in at:
        v = "M" + mM.group(1) + ("/M" + mM.group(2) if mM.group(2) else "")
        at["attacco"] = F(v, num=float(mM.group(1)), unita="M")
    s = re.sub(r"\bm(\d{1,2})/(\d{1,2})\b", r"M\1/M\2", s)
    s = re.sub(r"\bm(\d{1,2})(?=x\d|/|\b)", r"M\1", s)

    # --- normative, filettature, sigle -------------------------------------------------------------------------------------
    for rx, v in ((r"\buni\s?(\d{4})\b", "UNI %s"), (r"\bdin\s?(\d{4})(?:-iso)?\b", "DIN %s")):
        mn = re.search(rx, s)
        if mn:
            at["normativa"] = F(v % mn.group(1))
            s = s[:mn.start()] + v % mn.group(1) + s[mn.end():]
    if re.search(r"\bfm-ul\b", s):
        at["normativa"] = F("FM-UL")
    if re.search(r"\bansi 150\b", s):
        at["normativa"] = F("ANSI 150")
    if "iso 4144" in serie.lower():
        at["normativa"] = F("ISO 4144")
        s += " ISO 4144"
    if "npt" in variante:
        at["filettatura"] = F("NPT")
    mds = re.search(r"\b(destro|sinistro)$", s)
    if mds:
        v = "filettatura destra" if mds.group(1) == "destro" else "filettatura sinistra"
        at["filettatura"] = F(v)
        s = s[:mds.start()].rstrip() + ", " + v
    mcp = re.search(r"\bper (radiator[ei](?: in)? (?:alluminio|acciaio)|radiator[ei] (?:lamellare|tubolari|alluminio)|"
                    r"profilo \d+(?:/\d+)?)(?![\w/-])", s)
    if mcp:
        at["compatibilita"] = F(mcp.group(1))
    if re.search(r"\bparete cartongesso\b", s):        # supporti autoportanti per sanitari sospesi
        at["installazione"] = F("parete in cartongesso")
        s = re.sub(r"\bparete cartongesso\b", "per parete in cartongesso", s)
    if "attrezzature" in serie.lower() or articolo.lower().startswith("850"):
        mcomp = re.search(r"\bper ((?:[a-z]+\d[\w/.-]*|\d{6,})(?:[ /-][a-z]+\d[\w/.-]*)*|raccordo steelpres)\b", s)
        if mcomp:
            at["compatibilita"] = F(_maiuscole(mcomp.group(1)))
            s = s[:mcomp.start()] + "per " + _maiuscole(mcomp.group(1)) + s[mcomp.end():]

    # --- nome ---------------------------------------------------------------------------------------------------------------
    if neb:
        s = s.replace("@NEB@", 'DN10/24"')
    s = _maiuscole(s.replace("ø", "Ø"))
    s = re.sub(r"\s{2,}", " ", s).strip(" ,")
    nome = s[:1].upper() + s[1:]
    if racc:
        nome += " " + racc
    if mat or fin:
        pezzo = (" in " + mat if mat else "") + (" " + fin if fin else "")
        if fin and not mat:
            pezzo = " " + fin
        nome += pezzo
    if fluido:
        nome += ", per " + fluido
    art = articolo.upper()
    if art and variante:
        art += " " + " ".join(x.upper() for x in variante)
    if gamma and (art or raccordo_gamma or s.lower().startswith("tubo")):
        tb = gamma + (" " + art if art else "")
    elif art:
        tb = "articolo " + art
    else:
        tb = None
    if tb:
        at["tipo_base"] = F(tb)
        nome += ", " + tb
    nome = re.sub(r"\s+,", ",", nome)
    return nome, fonti.integra(cod, at, gamma, variante, serie, raccordo_gamma, nome.lower())


def _maiuscole(s):
    out = []
    for w in s.split(" "):
        lw = w.lower()
        core = lw.strip(",;()")
        if core in SIGLE:
            w = w.lower().replace(core, SIGLE[core])
        elif re.fullmatch(r"[a-z]+\d[\w/.+-]*", core) or re.fullmatch(r"\d+[a-z]{1,3}(?:/[\w-]+)?", core) and not re.search(r"\d(?:mm|m|v|g|ml|ah)$", core):
            w = w.upper()
        out.append(w)
    s = " ".join(out)
    s = re.sub(r"(?<=\d)X(?=\d)", "x", s)
    s = re.sub(r"(?<=\d)MM\b", "mm", s)
    s = re.sub(r"\baisi (\d{3})l\b", r"AISI \1L", s, flags=re.I)
    s = re.sub(r"\bprofilo ([mv])\b", lambda m: "profilo " + m.group(1).upper(), s, flags=re.I)
    s = re.sub(r"\bl\.(?=\d)", "L.", s)
    return s


# --- ambiguita' tra nome e attributi (obbligatorio dal 2026-11-23): l'articolo va anche nella famiglia «Ambiguità» --------
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMBIGUI = [
    (r"\b(S\.S\.|SS)\b", "«%s» del manicotto: sigla non spiegata (senza saldatura? saldato?): lasciata nel nome"),
    (r"\b(EN1092/5)\b", "«%s»: norma EN 1092-1 tipo 05 (flangia cieca)? Nessuna normativa, lasciato nel nome"),
    (r"\b(Ø15-[12])\b", "«%s» dell'attacco nebulizzatore: variante -1/-2 non spiegata, lasciata nel nome"),
    (r"^Tee MF\b", "Tee 189 «maschio/femmina»: non e' scritto quale estremita' e' maschio: lasciato nel nome"),
    (r"^tronchetto\b.*\b(saldato)\b", "«%s» del tronchetto: tubo saldato (non senza saldatura) o estremita' a saldare? "
                                      "Nessun attributo"),
]


def analizza(cod, descr, riga=None):
    nome, at = _analizza(cod, descr, riga)
    loc = list(AMB_LOC) + ([FRASI[cod]] if cod in FRASI else [])
    regole = AMBIGUI + [(lambda c, n, a, t=t: t, "%s") for t in loc]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
