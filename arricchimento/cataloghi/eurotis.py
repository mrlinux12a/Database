# -*- coding: utf-8 -*-
"""Catalogo "Eurotis" (Eurotis SRL: tubi corrugati CSST in acciaio inox per acqua, gas e pompe di calore, raccorderia in
ottone a cartella e a pressare «E-Press», guarnizioni piane, kit di allacciamento). 303 articoli. I valori vengono dal TESTO
della descrizione (origine `descrizione`), dalle colonne Linea/Serie del CSV (`VUOLE_RIGA`: fluidi «gas» dei tubi Eurogas e dei
raccordi E-Press gas, gamma «E-Press») e dalle pagine del produttore in `eurotis_fonti.py` (origine `sito`).

Come si legge la descrizione (Title Case, molto regolare; un tipo di articolo per Serie):
  Eurowater / Eurogas / Euroklima Tubo Csst …   gamma del tubo -> tipo_base, in fondo al nomeV1 e tolta dal nomeV2
  Dn12 Ø1/2"                                    DN del tubo; il pollice e' la misura di connessione del tubo (la tabella
                                                «Filett. connessione» del catalogo Eurotis: DN20 1", DN25 1" 1/4) -> attacco
  L.25m  1,5m  3 METRI  «Ldpel.5m» (= LDPE L.5m) lunghezza (num in mm)
  Aisi304 / Aisi316l                            materiale «acciaio inox AISI 304 / 316L»
  W-1p  1p  R-1p                                sigle NON spiegate dal sito ne' dal catalogo: restano nel nome (W-1P, 1P, R-1P)
  Rivestito Epe, Con Rivestimento Ldpe / Stellare restano nel nome (rivestimento del tubo, non e' il materiale del tubo)
  Fg 1" Mr 1"  Fg Frp                           terminali delle tubazioni Euroklima: F/M = femmina/maschio (-> maschio_femmina),
                                                g / r / rp non spiegati (G o girevole?): restano nel nome «Fg/Mr»
  Ottone (Nichelato)                            materiale (+ finitura «nichelato»)
  Con Guarnizione Klingersil / Nbr / Epdm / Hnbr guarnizione (materiale)
  Ø3/4"mx1/2"mx3/4"m  Ø1"gx1"r  Ø1.1/4"gx1"rp   attacco; m/f -> maschio_femmina; g/r/rp -> filettatura (G, R, Rp)
  Per Tubo Dn10, Per Tfg/Tfa Dn12, Per Dado Ø3/4"   compatibilita' (TFA / TFG non spiegati: restano come scritti)
  Timo/70, Klingersil C4324, Afm34, Centellen Ws 3820   nome commerciale della guarnizione -> tipo_base
  Dn32x25x32 (tee ridotti), Dn32x1" (raccordi filettati E-Press)   DN del lato a pressare (+ attacco in pollici)
  Water/solar, Water, Gas                       variante E-Press: tipo_base «E-Press Water/Solar»; Water -> fluidi «acqua»
Casi lasciati nel nome / non usati (ambigui):
  E-Press «Dn32x1/4"» maschio, «Dn25x1/4"» maschio e femmina (A03-0002-09031, A03-0005-07409, A03-0005-07410): 1/4" su un DN32
  o DN25 e' quasi certamente 1.1/4" troncato, ma non e' scritto -> niente attacco, il testo resta nel nome. «Conico» dopo R.
  «Ø25» del giunto corrugato = 25 mm (Ø senza unita', come negli altri cataloghi).
Correzioni: «Ridoto» -> ridotto, «Maschiio» -> maschio, «Arammidiche» -> aramidiche, «Pressare Pressare» una volta,
  «Fg 11/4» -> Fg 1.1/4", «Ldpel.5m» -> LDPE L.5m.
"""
import re

from ..comuni import F, it, numero
from . import eurotis_fonti

VUOLE_RIGA = True

POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'
FIL = {"g": "G", "r": "R", "rp": "Rp"}
GEN = {"m": "maschio", "f": "femmina"}


def _poll(t):
    t = t.rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _mat(low):
    m = re.search(r"aisi\s?(304|316)(l?)(?:/(316)(l?))?", low)
    if not m:
        return None, ""
    if m.group(3):
        t = "AISI %s/%s%s" % (m.group(1), m.group(3), m.group(4).upper())
    else:
        t = "AISI %s%s" % (m.group(1), m.group(2).upper())
    return "acciaio inox " + t, t


def _lung(low):
    """lunghezza in metri o mm -> (testo, mm)"""
    m = re.search(r"(?:\bl\.|ldpel\.|\s)(\d+(?:,\d+)?)\s*(m|mm|metri)\b", low)
    if not m:
        return None
    v = numero(m.group(1))
    if m.group(2) == "mm":
        return it(v) + " mm", v
    return it(v) + " m", v * 1000


class _At(dict):
    def metti(self, k, v, num=None, unita=None):
        self.setdefault(k, F(v, "descrizione", num, unita))


def _gruppo_od(corpo):
    """«3/4"mx1/2"mx3/4"m» / «1"gx1"r» -> (testo per il nome, [pollici], [generi], [filetti])"""
    parti = re.findall(r'(%s)(rp|m|f|g|r)?' % POLL, corpo)
    testi, poll, gen, fil = [], [], [], []
    for p, l in parti:
        testi.append(p + (FIL.get(l) or l.upper()))
        poll.append(p)
        if l in GEN:
            gen.append(GEN[l])
        elif l:
            fil.append(FIL[l])
    return "Ø" + "x".join(testi), poll, gen, fil


def _tubo(s, low, at, riga):
    gamma = re.match(r"(eurowater|eurogas|euroklima)\b", low).group(1).capitalize()
    at.metti("tipo_base", gamma)
    tipo = "Tubazione" if "tubazione" in low else "Tubo"
    pezzi = [tipo + " CSST" + (" corrugato" if "corrugato" in low else "")]
    dn = re.search(r"\bdn(\d+)", low)
    pezzi[0] += " DN" + dn.group(1)
    at.metti("dn", "DN" + dn.group(1), float(dn.group(1)), "DN")
    mp = re.search(r'ø(%s)' % POLL, low)
    if mp:
        pezzi[0] += " Ø" + mp.group(1)
        at.metti("attacco", mp.group(1), _poll(mp.group(1)), '"')
    mat, sigla = _mat(low)
    pezzi[0] += " in " + mat
    at.metti("materiale", mat)
    if "rivestito epe" in low:
        pezzi[0] += " rivestito EPE"
    m = re.search(r"con rivestimento (ldpe|stellare)", low)
    if m:
        pezzi[0] += " con rivestimento " + ("LDPE" if m.group(1) == "ldpe" else "stellare")
    if re.search(r"\bnero\b", low):
        pezzi.append("nero")
        at.metti("colore", "nero")
    lu = _lung(low)
    pezzi.append("lunghezza " + lu[0])
    at.metti("lunghezza", lu[0], lu[1], "mm")
    mt = re.search(r"-\s*f([a-z]+)\s+(%s|11/4)\s+([fm])([a-z]+)\s+(%s)" % (POLL, POLL), low)
    if mt:
        p1 = '1.1/4"' if mt.group(2) == "11/4" else mt.group(2)
        pezzi.append('Ø%sx%s F%s/%s%s' % (p1, mt.group(5), mt.group(1), mt.group(3).upper(), mt.group(4)))
        at.metti("attacco", "%s x %s" % (p1, mt.group(5)), _poll(p1), '"')
        at.metti("maschio_femmina", "femmina/" + GEN[mt.group(3)])
    ms = re.search(r"\b((?:w|r)-1p|1p)$", low)
    if ms:
        pezzi.append(ms.group(1).upper())
    if gamma == "Eurogas" or "gas" in (riga.get("linea") or "").lower():
        at.metti("fluidi", "gas")
    return ", ".join(pezzi) + ", " + gamma


def _guaina(s, low, at):
    nome = "Guaina termoretraibile nera" + (" con adesivo" if "adesivo" in low else "")
    at.metti("colore", "nero")
    dn = re.search(r"\bdn(\d+)", low)
    nome += " DN" + dn.group(1)
    at.metti("dn", "DN" + dn.group(1), float(dn.group(1)), "DN")
    lu = _lung(low)
    nome += ", lunghezza " + lu[0]
    at.metti("lunghezza", lu[0], lu[1], "mm")
    mc = re.search(r"(\d+)\s*pezzi", low)
    if mc:
        nome += ", %s pezzi" % mc.group(1)
        at.metti("confezione", "%s pezzi" % mc.group(1), float(mc.group(1)), "pz")
    return nome


def _giunto(s, low, at):
    mat, _ = _mat(low)
    at.metti("materiale", mat)
    m = re.search(r"ø(\d+)", low)
    v = float(m.group(1))
    at.metti("diametro", it(v) + " mm", v, "mm")
    lu = _lung(low)
    at.metti("lunghezza", lu[0], lu[1], "mm")
    at.metti("fluidi", "acqua, gas")
    return "Giunto corrugato Ø%s in %s, lunghezza %s, per acqua e gas" % (m.group(1), mat, lu[0])


def _dado_vite(s, low, at):
    vite = low.startswith("vite")
    nome = "Vite semplice" if vite else ("Dado ridotto" if re.match(r"dado ridott?o", low) else "Dado")
    mg = re.search(r"\b(femmina|maschio)\b", low)
    if mg:
        nome += " " + mg.group(1)
        at.metti("maschio_femmina", mg.group(1))
    mp = re.search(r'ø(%s)' % POLL, low)
    nome += " Ø" + mp.group(1)
    at.metti("attacco", mp.group(1), _poll(mp.group(1)), '"')
    if "ottone" in low:
        nome += " in ottone"
        at.metti("materiale", "ottone")
        if "nichelato" in low:
            nome += " nichelato"
            at.metti("finitura", "nichelato")
    ms = re.search(r"sede speciale (aisi\s?\S+)", low)
    if ms:
        nome += ", sede speciale " + _mat(ms.group(1))[1]
    mg2 = re.search(r"con guarnizione(?: (klingersil|nbr))?", low)
    if mg2:
        if mg2.group(1):
            g = "Klingersil" if mg2.group(1) == "klingersil" else "NBR"
            nome += " con guarnizione " + g
            at.metti("guarnizione", g)
        else:
            nome += " con guarnizione"
    elif "senza guarnizione" in low:
        nome += ", senza guarnizione"
    mc = re.search(r"\bper (tubo|tfg|tfa)(?: (aisi\s?\S+))? dn(\d+)", low)
    if mc:
        comp = ("tubo" if mc.group(1) == "tubo" else mc.group(1).upper())
        if mc.group(2):
            comp += " " + _mat(mc.group(2))[1]
        comp += " DN" + mc.group(3)
        nome += ", per " + comp
        at.metti("compatibilita", comp)
    return nome


def _corpo_cartella(s, low, at):
    m = re.match(r"corpo raccordo cartella (tee|gomito 90°|diritto)( ridotto)?", low)
    nome = "Corpo raccordo a cartella " + m.group(1) + (m.group(2) or "")
    at.metti("tipo_raccordo", "a cartella")
    mg = re.search(r"\b(maschi?io|maschio/femmina|maschio/maschio)\b", low)
    if mg:
        g = "maschio" if mg.group(1).startswith("maschi") and "/" not in mg.group(1) else mg.group(1)
        nome += " " + g
        at.metti("maschio_femmina", g)
    if "con flangia" in low:
        nome += " con flangia"
    mo = re.search(r'ø((?:%s(?:rp|m|f|g|r)?x?)+)' % POLL, low)
    testo, poll, gen, fil = _gruppo_od(mo.group(1))
    nome += " " + testo
    at.metti("attacco", " x ".join(poll), _poll(poll[0]), '"')
    if gen and "maschio_femmina" not in at:
        at.metti("maschio_femmina", "/".join(gen))
    if fil:
        at.metti("filettatura", ", ".join(dict.fromkeys(fil)))
    if "conico" in low:
        nome += " conico"
    if "ottone" in low:
        nome += " in ottone" + (" nichelato" if "nichelato" in low else "")
        at.metti("materiale", "ottone")
        if "nichelato" in low:
            at.metti("finitura", "nichelato")
    return nome


def _raccordo_rame(s, low, at):
    m = re.search(r"ø esterno (\d+) csst dn(\d+)", low)
    v = float(m.group(1))
    at.metti("materiale", "ottone")
    at.metti("diametro", it(v) + " mm", v, "mm")
    at.metti("dn", "DN" + m.group(2), float(m.group(2)), "DN")
    return "Raccordo diritto in ottone per collegamento rame Ø esterno %s mm - CSST DN%s" % (m.group(1), m.group(2))


MARCHI_GUARN = [("timo/70", "Timo/70"), ("klingersil c4324", "Klingersil C4324"), ("afm34", "AFM34"),
                ("centellen ws 3820", "Centellen WS 3820")]
MAT_GUARN = [("fibre sintetiche", "fibre sintetiche"), ("fibre arammidiche", "fibre aramidiche"),
             ("fibre aramidiche", "fibre aramidiche"), ("grafite pura", "grafite pura"), ("epdm", "EPDM"), ("nbr", "NBR")]


def _guarnizione(s, low, at):
    marchio = next((t for k, t in MARCHI_GUARN if low.startswith(k)), None)
    nome = "Guarnizione" + (" piana" if " piana " in low else "")
    mat = next((t for k, t in MAT_GUARN if k in low), None)
    nome += " in " + mat
    at.metti("materiale", mat)
    if re.search(r"\ben 682\b", low):
        nome += ", EN 682"
        at.metti("normativa", "EN 682")
    gas = bool(re.search(r"\bgas\b", low))
    if gas:
        at.metti("fluidi", "gas")
    mp = re.search(r'per (dado(?:/vite)?) ø(%s)' % POLL, low)
    comp = "%s Ø%s" % (mp.group(1), mp.group(2))
    nome += ", per " + comp
    at.metti("compatibilita", comp)
    if gas:
        nome += ", per gas"
    if marchio:
        nome += ", " + marchio
        at.metti("tipo_base", marchio)
    return nome


TIPI_EPRESS = r"(diritto con girello|diritto maschio|diritto femmina|diritto intermedio|tee ridotto intermedio|tee intermedio|" \
              r"manicotto ridotto maschio/femmina|gomito 90° femmina|gomito 90° maschio)"


def _epress(s, low, at, riga):
    m = re.match(r"raccordo %s" % TIPI_EPRESS, low)
    tipo = m.group(1)
    nome = "Raccordo " + tipo + (" con girello" if "girello" in low and "girello" not in tipo else "") + " a pressare"
    at.metti("tipo_raccordo", "a pressare")
    md = re.search(r'\bdn(\d+(?:x\d+(?![\d./"]))*)(?:x(%s))?' % POLL, low)
    dns = md.group(1)
    nome += " DN" + dns
    at.metti("dn", "DN" + dns, float(dns.split("x")[0]), "DN")
    gen = re.search(r"\b(maschio/femmina|maschio|femmina)\b", low)
    if md.group(2):
        p = md.group(2)
        mgp = re.search(r'%s\s+(maschio|femmina)\b' % re.escape(md.group(0)), low)
        lettera = mgp.group(1)[0].upper() if mgp else ""
        nome += ', Ø' + p + lettera
        if p != '1/4"':                     # «Dn32x1/4"»: 1/4" su DN25/32 non torna (1.1/4" troncato?): niente attacco
            at.metti("attacco", p, _poll(p), '"')
    if gen:
        at.metti("maschio_femmina", gen.group(1))
    if "ottone" in low:
        nome += " in ottone"
        at.metti("materiale", "ottone")
    mg = re.search(r"guarnizione (epdm|hnbr)", low)
    if mg:
        nome += ", con guarnizione " + mg.group(1).upper()
        at.metti("guarnizione", mg.group(1).upper())
    else:
        nome += ", con guarnizione"
    serie = (riga.get("serie") or "").lower()
    if re.search(r"\bgas\b", low) or "gas" in serie:
        nome += ", per gas"
        at.metti("fluidi", "gas")
        gamma = "E-Press"
    elif "water" in low:
        at.metti("fluidi", "acqua")
        gamma = "E-Press Water/Solar" if "water/solar" in low else "E-Press Water"
    else:
        gamma = "E-Press"
    at.metti("tipo_base", gamma)
    return nome + ", " + gamma


def _kit(s, low, at):
    lu = _lung(low)
    at.metti("lunghezza", lu[0], lu[1], "mm")
    if low.startswith("kit unipress"):
        m = re.match(r"kit unipress con (.*?) ø(\d+)x(%s)" % POLL, low)
        at.metti("tipo_base", "Unipress")
        at.metti("attacco", m.group(3), _poll(m.group(3)), '"')
        at.metti("maschio_femmina", "femmina")
        return "Kit Unipress con %s Ø%sx%s, lunghezza %s" % (m.group(1), m.group(2), m.group(3), lu[0])
    m = re.search(r'g(%s)\s*-\s*g(%s)' % (POLL, POLL), low)
    at.metti("attacco", "%s x %s" % (m.group(1), m.group(2)), _poll(m.group(1)), '"')
    at.metti("filettatura", "G")
    return 'Kit allacciamento cucine Ø%sGx%sG, lunghezza %s' % (m.group(1), m.group(2), lu[0])


def analizza(cod, descr, riga=None):
    riga = riga or {}
    s = " ".join(descr.split())
    low = s.lower().replace("pressare pressare", "pressare")
    at = _At()
    if re.match(r"(eurowater|eurogas|euroklima)\b", low):
        nome = _tubo(s, low, at, riga)
    elif low.startswith("guaina termoretraibile"):
        nome = _guaina(s, low, at)
    elif low.startswith("giunto acciaio corrugato"):
        nome = _giunto(s, low, at)
    elif low.startswith(("dado", "vite")):
        nome = _dado_vite(s, low, at)
    elif low.startswith("corpo raccordo cartella"):
        nome = _corpo_cartella(s, low, at)
    elif low.startswith("raccordo diritto ottone per collegamento rame"):
        nome = _raccordo_rame(s, low, at)
    elif "guarnizione" in low.split(" per ")[0] and not low.startswith("raccordo"):
        nome = _guarnizione(s, low, at)
    elif low.startswith("raccordo"):
        nome = _epress(s, low, at, riga)
    elif low.startswith("kit"):
        nome = _kit(s, low, at)
    else:
        nome = s
    return nome, eurotis_fonti.integra(cod, nome, dict(at))


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}


def _dn(at):
    return (at.get("dn") or {}).get("num") or 0


AMBIGUI = [
    (r'\bDN(?:25|32), (Ø1/4"[MF])', "«%s» su un DN25/DN32: quasi certamente 1.1/4\" troncato, ma non e' scritto: nessun attacco, "
                                     "lasciato nel nome"),
    (r"\b(W-1P|R-1P|1P)\b", "«%s»: sigla non spiegata ne' dal sito ne' dal catalogo: lasciata nel nome"),
    (r"\b(F[GR]P?/[FM][GR]P?|[FM][GR]P?)\b(?=,| \d|$)", "«%s»: F/M = femmina/maschio; g, r, rp non spiegati (G? girevole?): "
                                                       "lasciati nel nome"),
    (r"\b(TF[AG])\b", "«%s»: sigla non spiegata (compatibilita'): lasciata come scritta"),
    (r"\bR conico\b", "«Conico» dopo «R»: ripete la filettatura conica R? Lasciato nel nome"),
    (r"^giunto corrugato (Ø25)\b", "«%s» senza unita': preso in mm (25 mm), come negli altri cataloghi"),
    (lambda c, n, at: re.match(r"(?i)tub", n) and _dn(at) >= 32,
     "Spessore: la tabella AISI 304 del catalogo da' 0,35 mm per il DN32, le pagine del sito 0,3 mm: nessuno spessore dal DN32 in su"),
    (lambda c, n, at: "euroklima" in n.lower() and re.match(r"(?i)tub", n),
     "Temperature Euroklima (150/175/-40 °C): nella pagina etichette e valori sono separati, l'abbinamento non e' certo: non inserite"),
]
_analizza_base = analizza


def analizza(cod, descr, *riga):
    nome, at = _analizza_base(cod, descr, *riga)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI, salta=("diametro",))
    return nome, at
