# -*- coding: utf-8 -*-
"""Catalogo "K-Flex" (L'Isolante K-Flex SpA: isolanti elastomerici per tubazioni). 511 articoli:
  * tubi isolanti K-Flex ST (Linea 001, Serie «Tubi»), ST/SK adesivizzati, Solar HT (anche in rotolo), ST Plus;
  * lastre ST (rotolo, placca, adesive) e Solar HT;
  * Twin Solar System / Slim (tubi per impianti solari) e i loro accessori (raccordi a innesto rapido e acciaio-rame, ogive,
    dadi, O-ring, rondelle, collarini ovali, kit estensione, cartellatrice, dima, sbobinatrice, devolgitore);
  * finiture e accessori: curve 90° in PVC (Pack CA 200 W, SE 90 3S), tee preformati in PVC, curve e tubi in alluminio Blech
    (CU501 / MT500), lamine (Pack RS 590, R 200), nastri (alluminio AA/AR/Black CW, Cloth Duct, anticondensa ST/Eco/Color/Solar HT,
    PVC AT 070, butilico, bituminoso), bende, colle K 414 / K 420, sigillante K 400, diluente, dosatore, vernici, terminali in
    alluminio, chiodini, K-Fix, punteruolo, guarnizione PE.
I valori vengono dal TESTO della descrizione (origine `descrizione`), dal codice (solo tubi ST scritti «60-076» / «25x102»,
origine `codice`) e dalle pagine HTML kflex.com in `k_flex_fonti.py` (origine `sito`, per famiglia).

Come si legge la descrizione (Title Case, «K-f» / «K-flex» = marchio, tolto):
  K-f St Tubo Isolante Sp.19 Ø76mm L.2m      -> «Tubo isolante spessore 19 mm, Ø76 mm, lunghezza 2 m, K-Flex ST»
      Sp. senza unita' = mm (le pagine del sito danno gli spessori in mm, le lastre del catalogo scrivono «Sp.13mm»);
      Ø = diametro del tubo da isolare; L.2m = lunghezza della barra.
  Tubo K-flex 60-076 St / Isolante Gomma St 25-15 Mm / 25x102 Mm
      spessore-Ø come nel codice (60076005508: 2 cifre di spessore + 3 di Ø, uguale in tutti i 140 tubi «Sp.X ØY»): valori presi
      dal CODICE solo se i numeri della descrizione sono gli stessi; «Isolante gomma» -> «Tubo isolante in gomma» (Serie «Tubi»).
  Isolante Gomma St Plus 02-35 60mt          «02» non torna col codice (13035…), «60mt» non si sa che cosa sia: nessun numero.
  K-f St-sk … Adesivizzato                   gamma «K-Flex ST/SK» (tubo adesivizzato); K-f Solar Ht Tubo (Isol.) … Rotolo
  K-f St Lastra (Adesiva) Sp.40 H.1500mm Rotolo / Placca 32m2   H. = altezza del rotolo; «Placca 32m2» -> confezione
  Lastra Rotolo St (Non) Adesiva Sp.13mm H.1mt 14   il numero finale e' senza unita' (le lastre Solar HT dello stesso spessore
      scrivono «14m2»): lasciato nel nome, ambiguita'.
  K-f Twin Solar (Slim) Tubo Sp.9 Ø22mmx100m Dn16 Bobina / L.25m 2fili
  K-f Pack Ca 200 W Curva 90° Pvc Sp.20 Ø21mm / Se 90 3s Curva 90° Isolante Pvc …  curve in PVC di finitura (gamma in fondo)
  K-f Tee Preformato Pvc Ø108x108mm; Blech Cu501 Curva 90° / Mt500 Tubo Alluminio Sp.0,6 Ø100mm (Sp.0,6 senza unita': resta)
  nastri «H.50mm L.50m / Rot.15m»: H. = altezza (larghezza del nastro), L./Rot. = lunghezza del rotolo.
Correzioni: Isol. -> isolante, Largh. -> larghezza, Rot. -> rotolo, Lt / lt -> l, m2 -> m², Ad -> adesivo (solo «Ad Carta»).
Gamma (`tipo_base`) in fondo al nomeV1: K-Flex ST, ST/SK, ST Plus, Solar HT, Twin Solar, Twin Solar Slim, Pack CA 200 W, SE 90 3S,
  Blech CU501 / MT500, Alu AA 130 (Plus) (PE) CW, Alu AR 107 CW, Alu Black (PE) CW, Cloth Duct 1604H / 1804H, AT 070, Al Clad,
  K 400 / K 414 / K 420, R 200, Pack RS 590, Guttagena, K-Fix; dalla Serie del CSV (`VUOLE_RIGA`): nastri anticondensa «ST»,
  vernice «K-Finish».
"""
import re

from ..comuni import F, it, numero
from . import k_flex_fonti as fonti

VUOLE_RIGA = True
N = r"(\d+(?:[.,]\d+)?)"

CORREZIONI = [
    (r"\bk-flex\b|\bk-f\b|\bkfl\b", " "), (r"\bisol\.", "isolante"), (r"\blargh\.\s*", "larghezza "),
    (r"\brot\.\s*", "rotolo "), (r"(\d)\s*m2\b", r"\1 m²"), (r"\s+", " "),
]
_CORR = [(re.compile(a), b) for a, b in CORREZIONI]

AMBIGUE = {}


def _num(t):
    return numero(t)


def _mm(t, origine="descrizione", fonte=None):
    v = _num(t)
    return F("%s mm" % it(v), origine, v, "mm", fonte)


def _m(t, origine="descrizione", fonte=None):
    v = _num(t)
    return F("%s m" % it(v), origine, v * 1000, "mm", fonte)


def _l(t):
    v = _num(t)
    return F("%s l" % it(v), "descrizione", v, "l")


def _pz(n):
    return F("%s pz" % n, "descrizione", float(n), "pz")


def _amb(cod, frase):
    AMBIGUE.setdefault(cod, []).append(frase)


# ---------------------------------------------------------------- tubi e lastre isolanti
def _tubo(cod, s, riga):
    """Tubi ST, ST/SK, Solar HT, ST Plus. -> (nome, at, famiglia delle fonti) o None"""
    if "twin solar" in s or not re.search(r"\btubo\b|\bisolante gomma\b", s):
        return None
    at, parti = {}, []
    if "st-sk" in s:
        gamma, fam = "K-Flex ST/SK", "stsk_tubo"
    elif "solar ht" in s:
        gamma, fam = "K-Flex Solar HT", "solar_tubo"
    elif re.search(r"\bst plus\b", s):
        gamma, fam = "K-Flex ST Plus", None
    elif re.search(r"\bst\b", s):
        gamma, fam = "K-Flex ST", "st_tubo"
    else:
        return None
    gomma = "isolante gomma" in s
    # «K-f Solar Ht Tubo Sp.19 Ø15mm Rotolo» e «Tubo K-flex 60-076 St»: «isolante» non scritto, ma i tubi fratelli della stessa
    # gamma sono «Tubo isolante» (tipo dagli articoli fratelli, come in Fischer)
    tipo = "Tubo isolante in gomma" if gomma else "Tubo isolante"
    m_sp = re.search(r"\bsp\.\s?" + N + r"(mm)?", s)
    m_d = re.search(r"ø" + N + r"(mm)?", s)
    if m_sp and m_d:
        at["spessore"] = _mm(m_sp.group(1))
        at["diametro"] = _mm(m_d.group(1))
        parti.append("spessore %s mm" % it(_num(m_sp.group(1))))
        parti.append("Ø%s mm" % it(_num(m_d.group(1))))
        if not m_d.group(2):
            _amb(cod, "«Ø%s» senza unita': presa in mm come i tubi fratelli («Ø76mm»)" % m_d.group(1))
    else:                                    # «60-076», «25-15 mm», «25x102 mm», «60-168/170», «02-35»
        m = re.search(r"\b(\d{1,2})\s*[-x]\s*(\d{2,3})(/\d{3})?\b", s)
        if m:
            sp, d = int(m.group(1)), int(m.group(2))
            csp, cd = (int(cod[:2]), int(cod[2:5])) if re.fullmatch(r"\d{11}", cod) else (None, None)
            if gamma == "K-Flex ST Plus":
                parti.append("%s-%s" % (m.group(1), m.group(2)))
                _amb(cod, "«%s-%s»: il codice %s scrive spessore %d e Ø%d, «%s» non e' uno spessore che torna; «%s» non si sa se e' "
                          "la lunghezza o la quantita' nella scatola: nessun numero preso, lasciato nel nome"
                     % (m.group(1), m.group(2), cod, csp or 0, cd or 0, m.group(1), re.search(r"\d+\s*mt\b", s).group(0)
                        if re.search(r"\d+\s*mt\b", s) else ""))
            elif csp == sp:
                at["spessore"] = F("%d mm" % sp, "codice", float(sp), "mm")
                parti.append("spessore %d mm" % sp)
                if m.group(3):
                    parti.append("Ø%d%s" % (d, m.group(3)))
                    _amb(cod, "«Ø%d%s»: due diametri (il codice scrive %d), unita' non scritta: lasciato nel nome, nessun Ø"
                         % (d, m.group(3), cd))
                elif cd == d:
                    at["diametro"] = F("%d mm" % d, "codice", float(d), "mm")
                    parti.append("Ø%d mm" % d)
            else:
                parti.append(m.group(0))
                _amb(cod, "«%s» non torna con il codice: nessun numero preso, lasciato nel nome" % m.group(0))
    m_l = re.search(r"\bl\." + N + r"\s?m\b", s)
    if m_l:
        at["lunghezza"] = _m(m_l.group(1))
        parti.append("lunghezza %s m" % it(_num(m_l.group(1))))
    m_mt = re.search(r"\b(\d+)\s*mt\b", s)
    if m_mt and gamma == "K-Flex ST Plus":
        parti.append("%s m" % m_mt.group(1))
    if re.search(r"\brotolo\b", s):
        at["confezione"] = F("in rotolo", "descrizione")
        parti.append("in rotolo")
    nome = tipo + (" adesivizzato" if "adesivizzato" in s else "")
    if gomma:
        at["materiale"] = F("gomma", "descrizione")
    nome = ", ".join([nome + " " + parti[0]] + parti[1:]) if parti else nome
    at["tipo_base"] = F(gamma, "descrizione")
    return nome + ", " + gamma, at, fam


def _lastra(cod, s, riga):
    if not re.search(r"\blastra\b", s):
        return None
    at, parti = {}, []
    solar = "solar ht" in s
    gamma = "K-Flex Solar HT" if solar else "K-Flex ST"
    adesiva = bool(re.search(r"(?<!non )\badesiva\b", s))
    fam = "solar_lastra" if solar else ("st_lastra_adesiva" if adesiva else "st_lastra")
    m_sp = re.search(r"\bsp\.\s?" + N + r"\s?(mm)?", s)
    if m_sp:
        at["spessore"] = _mm(m_sp.group(1))
        parti.append("spessore %s mm" % it(_num(m_sp.group(1))))
    m_h = re.search(r"\bh\.\s?" + N + r"\s?(mm|mt)\b", s)
    if m_h:
        if m_h.group(2) == "mm":
            at["altezza"] = _mm(m_h.group(1))
            parti.append("altezza %s mm" % it(_num(m_h.group(1))))
        else:
            at["altezza"] = _m(m_h.group(1))
            parti.append("altezza %s m" % it(_num(m_h.group(1))))
    m_pl = re.search(r"\bplacca " + N + r" m²", s)
    m_m2 = re.search(r"\b" + N + r" m²", s)
    if m_pl:
        v = _num(m_pl.group(1))
        at["confezione"] = F("placca %s m²" % it(v), "descrizione", v, "m²")
        parti.append("placca %s m²" % it(v))
    elif "rotolo" in s:
        at["confezione"] = F("in rotolo", "descrizione")
        parti.append("in rotolo")
    elif m_m2:
        v = _num(m_m2.group(1))
        at["confezione"] = F("%s m²" % it(v), "descrizione", v, "m²")
        parti.append("%s m²" % it(v))
    m_fin = re.search(r"\b1\s?mt\s+(\d+)$", s)
    if m_fin:
        parti.append(m_fin.group(1))
        _amb(cod, "Numero finale «%s» senza unita' (le lastre Solar HT dello stesso spessore scrivono «%s m²»): lasciato nel nome"
             % (m_fin.group(1), m_fin.group(1)))
    nome = "Lastra isolante" + (" adesiva" if adesiva else (" non adesiva" if "non adesiva" in s else ""))
    at["tipo_base"] = F(gamma, "descrizione")
    nome = ", ".join([nome + " " + parti[0]] + parti[1:]) if parti else nome
    return nome + ", " + gamma, at, fam


def _twin_tubo(cod, s, riga):
    m = re.search(r"twin solar (slim )?tubo sp\.(\d+) ø" + N + r"mm\s?(?:x(\d+)m|l\.(\d+)m) ?(?:dn(\d+))? ?(bobina|tubo|2fili)?", s)
    if not m:
        return None
    slim, sp, d, lx, ll, dn, fine = m.groups()
    at = {"spessore": _mm(sp), "diametro": _mm(d), "lunghezza": _m(lx or ll)}
    parti = ["Tubo spessore %s mm" % sp, "Ø%s mm" % it(_num(d)), "lunghezza %s m" % (lx or ll)]
    if dn:
        at["dn"] = F("DN" + dn, "descrizione", float(dn), "DN")
        parti.append("DN" + dn)
    if fine == "bobina":
        at["confezione"] = F("in bobina", "descrizione")
        parti.append("in bobina")
    elif fine == "2fili":
        parti.append("2 fili")
    gamma = "K-Flex Twin Solar Slim" if slim else "K-Flex Twin Solar"
    at["tipo_base"] = F(gamma, "descrizione")
    return ", ".join(parti) + ", " + gamma, at, "twin_slim" if slim else "twin"


# ---------------------------------------------------------------- finiture in PVC e alluminio
def _curva_pvc(cod, s, riga):
    m = re.search(r"^(?:pack ca 200 w|se 90 3s) curva 90° (isolante )?pvc sp\.(\d+) ø(\d+)mm$", s.strip())
    if not m:
        return None
    gamma = "Pack CA 200 W" if s.strip().startswith("pack") else "SE 90 3S"
    at = {"materiale": F("PVC", "descrizione"), "spessore": _mm(m.group(2)), "diametro": _mm(m.group(3)),
          "tipo_base": F(gamma, "descrizione")}
    nome = "Curva 90° %sin PVC spessore %s mm, Ø%s mm, %s" % ("isolante " if m.group(1) else "", m.group(2), m.group(3), gamma)
    return nome, at, None


def _tee_pvc(cod, s, riga):
    m = re.search(r"^tee preformato pvc ø(\d+)x(\d+)mm$", s.strip())
    if not m:
        return None
    at = {"materiale": F("PVC", "descrizione"),
          "diametro": F("%s x %s mm" % (m.group(1), m.group(2)), "descrizione", float(m.group(1)), "mm")}
    return "Tee preformato in PVC Ø%sx%s mm" % (m.group(1), m.group(2)), at, None


def _blech(cod, s, riga):
    m = re.search(r"^blech (cu501 curva 90°|mt500 tubo) alluminio sp\.(0,\d) ø(\d+)mm$", s.strip())
    if not m:
        return None
    curva = m.group(1).startswith("cu")
    gamma = "Blech CU501" if curva else "Blech MT500"
    at = {"materiale": F("alluminio", "descrizione"), "diametro": _mm(m.group(3)), "tipo_base": F(gamma, "descrizione")}
    _amb(cod, "«Sp.%s» senza unita' (anche il sito scrive «spessori 0,6 e 0,8» senza unita'): lasciato nel nome, nessuno spessore"
         % m.group(2))
    nome = "%s in alluminio spessore %s, Ø%s mm, %s" % ("Curva 90°" if curva else "Tubo", m.group(2), m.group(3), gamma)
    return nome, at, None


# ---------------------------------------------------------------- accessori Twin Solar
def _twin_acc(cod, s, riga):
    if not (riga or {}).get("linea", "").startswith(("150", "160")):
        return None
    t = s.strip()
    at = {}
    m = re.match(r'raccordo diritto innesto rapido ø(\d+)x(\d+(?:\.\d+)?(?:/\d+)?)"([mf])$', t)
    if m:
        d, poll, mf = m.groups()
        at["attacco"] = F(poll + '"', "descrizione", _poll(poll), '"')
        at["maschio_femmina"] = F("maschio" if mf == "m" else "femmina", "descrizione")
        at["tipo_raccordo"] = F("a innesto rapido", "descrizione")
        at["diametro"] = F(d + " mm", "descrizione", float(d), "mm")
        _amb(cod, "«Ø%s»: misura del tubo Twin Solar (DN%s negli accessori fratelli), unita' non scritta: presa in mm" % (d, d))
        return 'Raccordo diritto a innesto rapido Ø%sx%s"%s' % (d, poll, mf.upper()), at, None
    m = re.match(r"raccordo diritto (innesto rapido|acciaio-rame) ø(\d+)x(\d+(?:/\d+)?)$", t)
    if m:
        tipo, d, d2 = m.groups()
        at["diametro"] = F("%s x %s mm" % (d, d2), "descrizione", float(d), "mm")
        if tipo == "innesto rapido":
            at["tipo_raccordo"] = F("a innesto rapido", "descrizione")
        _amb(cod, "«Ø%sx%s»: misure del tubo Twin Solar (DN%s negli accessori fratelli) e del tubo da collegare, unita' non "
                  "scritta: prese in mm" % (d, d2, d))
        return "Raccordo diritto %s Ø%sx%s mm" % ("a innesto rapido" if tipo == "innesto rapido" else "acciaio-rame", d, d2), at, None
    m = re.match(r"(dado|o-ring|rondella) dn ?(\d+)(?: twin solar)?(?: (\d+)pz)?$", t)
    if m:
        tipo, dn, pz = m.groups()
        at["dn"] = F("DN" + dn, "descrizione", float(dn), "DN")
        nome = {"dado": "Dado", "o-ring": "O-ring", "rondella": "Rondella"}[tipo] + " DN" + dn
        if pz:
            at["confezione"] = _pz(pz)
            nome += ", " + pz + " pz"
        if "twin solar" in t:
            at["compatibilita"] = F("Twin Solar", "descrizione")
            nome += " per Twin Solar"
        return nome, at, None
    m = re.match(r"ogiva per raccordo innesto rapido dn(\d+)$", t)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        at["compatibilita"] = F("raccordo a innesto rapido", "descrizione")
        return "Ogiva per raccordo a innesto rapido DN" + m.group(1), at, None
    m = re.match(r"twin solar kit estensione dn(\d+)$", t)
    if m:
        at["dn"] = F("DN" + m.group(1), "descrizione", float(m.group(1)), "DN")
        at["tipo_base"] = F("K-Flex Twin Solar", "descrizione")
        return "Kit estensione DN%s, K-Flex Twin Solar" % m.group(1), at, None
    m = re.match(r"(cartellatrice per tubi twin solar|dima per tubi) dn(\d+)(?: twin solar system)?$", t)
    if m:
        at["dn"] = F("DN" + m.group(2), "descrizione", float(m.group(2)), "DN")
        at["compatibilita"] = F("tubi Twin Solar", "descrizione")
        return "%s per tubi Twin Solar DN%s" % ("Cartellatrice" if m.group(1).startswith("cart") else "Dima", m.group(2)), at, None
    m = re.match(r"collarino ovale (\d+)x(\d+) dn(\d+(?:/\d+)?) sp\.(\d+(?:/\d+)?)mm$", t)
    if m:
        a, b, dn, sp = m.groups()
        at["dn"] = F("DN" + dn, "descrizione", float(dn.split("/")[0]), "DN")
        if "/" not in sp:
            at["spessore"] = _mm(sp)
        return "Collarino ovale %sx%s, DN%s, spessore %s mm" % (a, b, dn, sp), at, None
    m = re.match(r"twin solar slim (sbobinatrice|devolgitore)$", t)
    if m:
        at["compatibilita"] = F("K-Flex Twin Solar Slim", "descrizione")
        return "%s per K-Flex Twin Solar Slim" % m.group(1).capitalize(), at, ("sbobinatrice" if m.group(1) == "sbobinatrice" else None)
    return None


def _poll(t):
    intero, _, fraz = t.rpartition(".") if "." in t else ("", "", t)
    if "/" in fraz:
        a, b = fraz.split("/")
        return float(intero or 0) + float(a) / float(b)
    return float(fraz)


# ---------------------------------------------------------------- nastri, bende, colle, vernici, varie
def _hl(at, parti, s, unita_sito=None):
    """H.50mm / H.25 (unita' dal sito) / L.50m / rotolo 10m / rotolo 15m"""
    m = re.search(r"\bh\.\s?" + N + r"(mm)?\b", s)
    if m:
        if m.group(2):
            at["altezza"] = _mm(m.group(1))
        elif unita_sito:
            at["altezza"] = _mm(m.group(1), "sito", fonti.PAGINA_UNITA[unita_sito])
        else:
            parti.append("H.%s" % m.group(1))
            m = None
        if m:
            parti.append("altezza %s mm" % it(_num(m.group(1))))
    m = re.search(r"\b(?:l\.|rotolo )" + N + r"\s?m\b", s)
    if m:
        at["lunghezza"] = _m(m.group(1))
        parti.append("lunghezza %s m" % it(_num(m.group(1))))


def _varie(cod, s, riga):
    t = s.strip()
    serie = (riga or {}).get("serie", "")
    at, parti = {}, []

    m = re.match(r"benda (guttagena|vinilica) pvc (.*)$", t)
    if m:
        resto = m.group(2)
        at["materiale"] = F("PVC", "descrizione")
        ml = re.search(r"larghezza (\d+)mm", resto)
        if ml:
            parti.append("larghezza %s mm" % ml.group(1))
            at["dimensioni"] = F("larghezza %s mm" % ml.group(1), "descrizione", float(ml.group(1)), "mm")
        ms = re.search(r"sp\.(\d+)mm", resto)
        if ms:
            parti.append("spessore %s mm" % ms.group(1))
            _amb(cod, "«Sp.%smm»: il sito scrive «SPESSORI 0,1 mm» per la benda vinilica: contraddizione, nessuno spessore, "
                      "lasciato nel nome" % ms.group(1))
        _hl(at, parti, resto)
        mc = re.search(r"\b(bianco|grigio chiaro|grigio|nero)$", resto)
        if mc:
            at["colore"] = F(mc.group(1), "descrizione")
            parti.append(mc.group(1))
        g = m.group(1)
        if g == "guttagena":
            at["tipo_base"] = F("Guttagena", "descrizione")
        return ("Benda %s in PVC " % ("Guttagena" if g == "guttagena" else "vinilica") + ", ".join(parti)
                .replace(", Guttagena", "")), at, ("guttagena" if g == "guttagena" else None)

    # nastri in alluminio
    m = re.match(r"(aa130(?: plus)?(?: pe)? cw|alu ar 107 cw|alu aa 130 pe cw) nastro adesivo alu (.*)$", t)
    if m:
        g = {"aa130 cw": "Alu AA 130 CW", "aa130 plus pe cw": "Alu AA 130 Plus PE CW", "alu ar 107 cw": "Alu AR 107 CW"}[m.group(1)]
        at["materiale"] = F("alluminio", "descrizione")
        _hl(at, parti, m.group(2))
        at["tipo_base"] = F(g, "descrizione")
        return "Nastro adesivo in alluminio " + ", ".join(parti) + ", " + g, at, ("alu_ar" if "ar 107" in m.group(1) else "alu_aa")
    m = re.match(r"(alu aa 130 pe cw|nastro al black cw|nastro alu black pe cw|nastro alu retinato ar107) (50x50) (sp\. ?\d+m?)"
                 r"(?: (ad carta|ad))?(?: (\d+) ?pz(?:/ct)?)?$", t)
    if m:
        g, dim, sp, ad, pz = m.groups()
        sp = "Sp." + sp[3:].strip()
        gamma = {"alu aa 130 pe cw": "Alu AA 130 PE CW", "nastro al black cw": "Alu Black CW",
                 "nastro alu black pe cw": "Alu Black PE CW", "nastro alu retinato ar107": "Alu AR 107"}[g]
        fam = {"Alu AA 130 PE CW": "alu_aa", "Alu Black CW": "alu_black", "Alu Black PE CW": "alu_black", "Alu AR 107": None}[gamma]
        at["materiale"] = F("alluminio", "descrizione")
        if "black" in g:
            at["colore"] = F("nero", "descrizione")
        nome = "Nastro in alluminio" + (" retinato" if "retinato" in g else "") + " " + dim + ", " + sp
        if ad:
            nome += ", adesivo" + (" su carta" if ad == "ad carta" else "")
        if pz:
            at["confezione"] = _pz(pz)
            nome += ", %s pz" % pz
        _amb(cod, "«%s» e «%s» senza unita' (forse altezza x lunghezza in mm x m, e spessore in micron come sul sito): "
                  "lasciati nel nome" % (dim, sp))
        at["tipo_base"] = F(gamma, "descrizione")
        return nome + ", " + gamma, at, fam

    # nastri duct
    m = re.match(r"(?:85ndal50050164r )?cloth duct (?:(1604h|1804h) )?nastro (rosso|grigio|nero)(.*)$", t)
    if m:
        g = "Cloth Duct" + (" " + m.group(1).upper() if m.group(1) else "")
        at["colore"] = F(m.group(2), "descrizione")
        _hl(at, parti, m.group(3))
        at["tipo_base"] = F(g, "descrizione")
        return "Nastro " + m.group(2) + (", " + ", ".join(parti) if parti else "") + ", " + g, at, None
    m = re.match(r"nastro duct 1604h silver (100x50) (sp\. 160) ad (\d+)pz$", t)
    if m:
        at["colore"] = F("argento (silver)", "descrizione")
        at["confezione"] = _pz(m.group(3))
        at["tipo_base"] = F("Duct 1604H", "descrizione")
        _amb(cod, "«100x50» e «Sp. 160» senza unita': lasciati nel nome")
        return "Nastro silver %s, Sp. 160, adesivo, %s pz, Duct 1604H" % (m.group(1), m.group(3)), at, None

    # nastri isolanti / anticondensa
    m = re.match(r"(solar ht |eco |color )?nastro (anticondensa|isolante autoadesivo)(.*)$", t)
    if m:
        g = (m.group(1) or "").strip()
        fam = {"solar ht": "nastro_solar", "eco": "nastro_eco", "color": "nastro_color"}.get(g)
        if not g and "st anticondensa" in serie.lower():
            g, fam = "st", "nastro_st"
        resto = m.group(3)
        ms = re.search(r"\bsp\.(\d+)\b", resto)
        if ms:
            at["spessore"] = _mm(ms.group(1), "sito", fonti.PAGINA_UNITA["nastro_solar"])
            parti.append("spessore %s mm" % ms.group(1))
        _hl(at, parti, resto)
        gamma = {"solar ht": "K-Flex Solar HT", "eco": "K-Flex Eco", "color": "K-Flex Color", "st": "K-Flex ST"}.get(g)
        nome = "Nastro " + m.group(2) + " " + ", ".join(parti)
        if gamma:
            at["tipo_base"] = F(gamma, "descrizione" if g != "st" else "descrizione")
            nome += ", " + gamma
        return nome, at, fam
    m = re.match(r"fascia isolante bituminosa (.*)$", t)
    if m:
        _hl(at, parti, m.group(1))
        at["materiale"] = F("bitume", "descrizione")
        return "Fascia isolante bituminosa " + ", ".join(parti), at, "bituminoso"
    m = re.match(r"at 070 nastro adesivo pvc (.*) (grigio|nero)$", t)
    if m:
        _hl(at, parti, m.group(1), "pvc070")
        at["materiale"] = F("PVC", "descrizione")
        at["colore"] = F(m.group(2), "descrizione")
        at["tipo_base"] = F("AT 070", "descrizione")
        return "Nastro adesivo in PVC %s, %s, AT 070" % (", ".join(parti), m.group(2)), at, "pvc070"
    m = re.match(r"nastro butilico al clad (\d{3})-(0,\d)-(\d+) (\d+)pz$", t)
    if m:
        url = fonti.PAGINA_UNITA["butilico"]
        h, sp, l, pz = m.groups()
        at["altezza"] = _mm(h, "sito", url)
        at["spessore"] = _mm(sp, "sito", url)
        at["lunghezza"] = _m(l, "sito", url)
        at["confezione"] = _pz(pz)
        at["tipo_base"] = F("Al Clad", "descrizione")
        return "Nastro butilico %s-%s-%s, %s pz, Al Clad" % (h, sp, l, pz), at, "butilico"

    # lamine
    m = re.match(r"pack rs 590 lamina pvc sp\.(0,\d+)mm rotolo (\d+) m²$", t)
    if m:
        at["materiale"] = F("PVC", "descrizione")
        at["spessore"] = _mm(m.group(1))
        at["confezione"] = F("rotolo da %s m²" % m.group(2), "descrizione", float(m.group(2)), "m²")
        at["tipo_base"] = F("Pack RS 590", "descrizione")
        return "Lamina in PVC spessore %s mm, rotolo da %s m², Pack RS 590" % (m.group(1), m.group(2)), at, "rs590"
    m = re.match(r"r 200 lamina goffrata alu sp\.(0,\d) rotoli$", t)
    if m:
        at["materiale"] = F("alluminio", "descrizione")
        at["spessore"] = _mm(m.group(1), "sito", fonti.PAGINA_UNITA["r200"])
        at["confezione"] = F("in rotoli", "descrizione")
        at["tipo_base"] = F("R 200", "descrizione")
        return "Lamina goffrata in alluminio spessore %s mm, in rotoli, R 200" % m.group(1), at, "r200"

    # colle, sigillante, diluente, dosatore, vernici
    m = re.match(r"(?:adesivo k 420 lt\.(0,8)|k (414|420) colla latta da (\d+(?:[.,]\d+)?)lt( con pennello)?)$", t)
    if m:
        modello = "420" if m.group(1) else m.group(2)
        lit = (m.group(1) or m.group(3)).replace(".", ",")
        at["confezione"] = F("latta da %s l" % lit, "descrizione", _num(lit), "l")
        at["tipo_base"] = F("K " + modello, "descrizione")
        nome = ("Adesivo" if m.group(1) else "Colla") + " in latta da %s l%s, K %s" % (lit, " con pennello" if m.group(4) else "", modello)
        return nome, at, "k" + modello
    m = re.match(r"k 400 sigillante (\d+)lt (\d+)pz$", t)
    if m:
        at["confezione"] = F("%s l, %s pz" % (m.group(1), m.group(2)), "descrizione", float(m.group(1)), "l")
        at["tipo_base"] = F("K 400", "descrizione")
        return "Sigillante %s l, %s pz, K 400" % (m.group(1), m.group(2)), at, None
    m = re.match(r"diluente speciale per colla latta da (\d+)lt$", t)
    if m:
        at["confezione"] = F("latta da %s l" % m.group(1), "descrizione", float(m.group(1)), "l")
        return "Diluente speciale per colla, latta da %s l" % m.group(1), at, "diluente"
    m = re.match(r"dispenser colla (0,25)lt b11 yellow$", t)
    if m:
        _amb(cod, "«0,25 l»: capacita' del dosatore o dell'adesivo? «B11 Yellow» non spiegato: lasciati nel nome")
        return "Dosatore per colla 0,25 l, B11 yellow", at, None
    m = re.match(r"vernice (pigmentata )?ral (\d{4}) (grigio|bianco) (\d+(?:,\d+)?)lt$", t)
    if m:
        at["colore"] = F("%s RAL %s" % (m.group(3), m.group(2)), "descrizione")
        at["confezione"] = _l(m.group(4))
        nome = "Vernice %sRAL %s %s, %s l" % ("pigmentata " if m.group(1) else "", m.group(2), m.group(3), m.group(4))
        if "k-finish" in serie.lower():
            at["tipo_base"] = F("K-Finish", "descrizione")
            nome += ", K-Finish"
            return nome, at, "kfinish"
        return nome, at, None
    at.pop("confezione", None)

    # terminali, fissaggio, guarnizione
    m = re.match(r"terminale alluminio (\d+)x(\d+)mm rotolo (\d+)m$", t)
    if m:
        at["materiale"] = F("alluminio", "descrizione")
        at["dimensioni"] = F("%s x %s mm" % (m.group(1), m.group(2)), "descrizione")
        at["lunghezza"] = _m(m.group(3))
        at["confezione"] = F("rotolo", "descrizione")
        return "Terminale in alluminio %s x %s mm, rotolo, lunghezza %s m" % (m.group(1), m.group(2), m.group(3)), at, None
    m = re.match(r"chiodino plastica (bianco|grigio) (\d+)pz$", t)
    if m:
        at["materiale"] = F("plastica", "descrizione")
        at["colore"] = F(m.group(1), "descrizione")
        at["confezione"] = _pz(m.group(2))
        return "Chiodino in plastica %s, %s pz" % (m.group(1), m.group(2)), at, None
    m = re.match(r"k-fix supporto adesivizzato l\.(\d+)mm$", t)
    if m:
        at["lunghezza"] = _mm(m.group(1))
        at["tipo_base"] = F("K-Fix", "descrizione")
        return "Supporto adesivizzato lunghezza %s mm, K-Fix" % m.group(1), at, "kfix"
    if t == "punteruolo diritto e angolare":
        return "Punteruolo diritto e angolare", at, None
    m = re.match(r"guarnizione isolante pe h\.(\d+)mm rotolo$", t)
    if m:
        at["materiale"] = F("PE", "descrizione")
        at["altezza"] = _mm(m.group(1))
        at["confezione"] = F("rotolo", "descrizione")
        return "Guarnizione isolante in PE altezza %s mm, rotolo" % m.group(1), at, "guarnizione_pe"
    return None


GRUPPI = [_twin_tubo, _tubo, _lastra, _curva_pvc, _tee_pvc, _blech, _twin_acc, _varie]


def analizza(cod, descr, riga=None):
    AMBIGUE.pop(cod, None)
    s = " " + " ".join(descr.split()).lower() + " "
    for rx, b in _CORR:
        s = rx.sub(b, s)
    s = s.strip()
    for g in GRUPPI:
        r = g(cod, s, riga)
        if r:
            nome, at, fam = r
            nome = re.sub(r"\s+,", ",", re.sub(r"\s{2,}", " ", nome)).strip(" ,")
            nome = nome[:1].upper() + nome[1:]
            if fam:
                fonti.integra(fam, at)
            return nome, at
    _amb(cod, "Descrizione non riconosciuta dalle regole del modulo: nome lasciato com'e', nessun attributo")
    nome = " ".join(descr.split())
    return nome[:1].upper() + nome[1:].lower(), {}


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _ambg  # noqa: E402

_analizza_base = analizza


def analizza(cod, descr, riga=None):  # noqa: F811
    nome, at = _analizza_base(cod, descr, riga)
    proprie = list(AMBIGUE.get(cod, []))
    regole = [(lambda c, n, a, f=f: True, f) for f in proprie]
    _ambg.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
