# -*- coding: utf-8 -*-
"""Regole COMUNI per dividere in tipi le famiglie dei RACCORDI (curva/gomito, tee, manicotto, riduzione, raccordo diritto,
tappo, bocchettone, nipplo, raccordo adattatore). Metodo in CLAUDE.md «Famiglie divise in tipi».

Criterio (ricerca del 2026-11-26, vedi proposte_tipi/curva_gomito.md e proposte_tipi/raccordi.md): ETIM tiene questi
raccordi dell'acqua e del gas in poche classi (EC003024 «Fitting with 2 connections» per curve, manicotti, riduzioni,
nippli...) e la GIUNZIONE e' una caratteristica; i cataloghi dei produttori hanno i capitoli per SISTEMA. -> prima
l'IMPIANTO (canna fumaria, canali dell'aria, scarico condensa, impianti frigoriferi, scarico), poi alcuni tipi per FUNZIONE
(gomito a muro, tappo di prova...), poi per le tubazioni in pressione la GIUNZIONE. Forma, angolo, misura, materiale,
maschio/femmina restano attributi.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea/Serie del CSV, attributi (tipo_raccordo, materiale, tipo_base, fluidi).
Indecisi tra due o piu' tipi: in TUTTI (il primo principale, gli altri ANCHE, in giallo).
  * Aquatechnik Safety-Plus: giunzione non scritta e fonti in disaccordo (pinaxo.com: «non avviene per pressatura o
    serraggio» / pagina 36 «2 pressature») -> «giunzione da precisare» + ANCHE meccanico e a pressare.
  * Effebi Tof Lock / Tof Copper: pagine effebi.com in 403, giunzione non scritta -> come sopra (con «eurocono» = meccanico).
  * «per tubo rame / multistrato / plastica…» senza altra giunzione scritta (adattatori Caleffi, Giacomini) -> «giunzione da
    precisare» + ANCHE meccanico (di solito a stringere, ma non e' scritto).
  * solo il pollice («Manicotto cromato Ø3/4"x1"») -> filettato, in giallo.
  * «rapido» (Giacomini RC… «Tee rapido», «Raccordo diritto rapido») -> a innesto rapido, in giallo.
  * un tipo per funzione (gomito a muro, tappo per collettore...) e' sicuro nel suo tipo e sta ANCHE nel tipo della sua
    giunzione quando e' scritta; il flangiato ANCHE nella giunzione solo se scritta (pressare, innesto, saldare...).
  * «a bocchettone», «3 pezzi» fuori dalla madre Bocchettone -> ANCHE nel Bocchettone della stessa giunzione;
    «portagomma» -> ANCHE nella famiglia «Portagomma»; «lavatrice / lavastoviglie» -> ANCHE in «Raccordo per lavatrice e
    lavastoviglie» (in giallo).
"""
import re

PRESS, FIL, COMP, SALD, PE, PPR, INN, FLAN, NO = "PRESS", "FIL", "COMP", "SALD", "PE", "PPR", "INN", "FLAN", "NO"
SCAR, COND, FRIGO, ARIA, FUMI = "SCAR", "COND", "FRIGO", "ARIA", "FUMI"
SCRITTE = (PRESS, INN, PE, PPR, SALD, COMP)            # giunzioni scritte (non dedotte dal materiale)

POLL = r"(?:ø\d(?:\.\d)?(?:/\d+)?|\d(?:\.\d)?/\d+)\""  # un attacco in pollici («Ø1"», «Ø1.1/4"», «x1/2"»)
GAMME_PRESS = r"flowfit|inoxpres|steelpres|aespres|marinepres|teceflex|multipinza|e-press|\bprestabo"
FILETTO = (r"filettat|" + POLL + r"(?:m|f)?\s*(?:maschio|femmina)|" + POLL + r"[mf](?:x|\b)|maschio/femmina|femmina/maschio|"
           r"femmina/femmina|maschio/maschio|maschio femmina|\b[mf]x[mf]\b|\bm\d+(?:[.,]\d+)?x1\b|\b\d+ x 1 mm")
COMPRESSIONE = (r"bicon[oi]|ogiva|monocono|calotta conica|a compressione|a stringere|per polietilene|eurocono|"
                r"o-ring\b.*\bper (?:rame|ferro|tubo|multistrato|polietilene|plastica)")
LAVATRICE = "Raccordo per lavatrice e lavastoviglie"     # famiglia che c'e' gia' (Tirinnanzi)


def nomi(madre, femminile=False):
    """Nomi dei tipi di una madre di raccordi: «Tee a pressare», «Riduzione filettata»..."""
    o = "a" if femminile else "o"
    return {PRESS: madre + " a pressare", FIL: madre + " filettat" + o,
            COMP: madre + " a compressione / meccanico", SALD: madre + " a saldare o brasare (acciaio, rame)",
            PE: madre + " in PE a elettrofusione / testa a testa", PPR: madre + " in PP-R a saldare (polifusione)",
            INN: madre + " a innesto rapido", FLAN: madre + " flangiat" + o, NO: madre + " (giunzione da precisare)",
            SCAR: madre + " per scarico", COND: madre + " per scarico condensa", FRIGO: madre + " per impianti frigoriferi",
            ARIA: madre + " per canali dell'aria / VMC", FUMI: madre + " per canna fumaria"}


def prepara(art):
    at = art.get("attr") or {}
    return {"cat": art.get("catalogo") or "", "n1": (art.get("nomev1") or "").lower(),
            "n2": (art.get("nomev2") or "").lower(),
            "ls": ((art.get("linea") or "") + " / " + (art.get("serie") or "")).lower(),
            "tr": (at.get("tipo_raccordo") or "").lower(), "mat": (at.get("materiale") or "").lower(),
            "tb": (at.get("tipo_base") or "").lower(), "fl": (at.get("fluidi") or "").lower()}


# --- impianti diversi dalle tubazioni in pressione ---------------------------------------------------------------------------
def e_fumi(a):
    return a["cat"] == "GBD SPA" or bool(re.search(r"monop|doppiap|doppia parete|coassial|legna/pellet|fumister|canna fumaria",
                                                   a["ls"]) or re.search(r"canna fumaria|\bcoassiale\b", a["n1"]))


def e_aria(a):
    return bool(re.search(r"aeraulic|ventilazion", a["ls"]) or
                re.search(r"\bvmc\b|air-flow|per canale\b|tubo corrugato|tubo rigido epp|canale in tessuto", a["n1"]))


def e_condensa(a):
    return "scarico condensa" in a["ls"] or "pompe con serbatoio" in a["ls"] or \
        bool(re.search(r"scarico condensa|\btcr-\d|tubo spiralato|ø4x6|tubo flessibile/(?:rigido|flessibile)|rigido-flessibile",
                       a["n1"]))


def frigo(a):
    """-> (incerto, anche) se e' raccorderia per condizionamento / frigoriferi, altrimenti None."""
    if not re.search(r"condizionamento|smart clima|toolsplit|frigorifer", a["ls"]):
        return None
    if "vuoto/carico" in a["ls"]:                    # raccordi girevoli NPT delle attrezzature: raccordo o accessorio?
        return True, (FIL,)
    return "utensili" in a["ls"], ()


def e_scarico(a):
    n1, ls, cat = a["n1"], a["ls"].replace("carico-scarico", ""), a["cat"]
    if re.search(r"\bcarico\b", n1):                     # «per tubi carico lavatrice»: acqua in entrata, non scarico
        return False
    return bool(re.search(r"silent-pp|bamplast|accessori scarico|\bpe\b / \d+ raccordi|^\d+ pe /", ls) or
                "reflue" in a["fl"] or cat in ("Ghidini Faustino Bosco", "Lira SPA") or
                re.search(r"scaric[oh]|sifon|troppopieno|colonna vasca|curve tecniche", n1) or
                (cat == "Giuseppe Tirinnanzi" and (re.search(r"canott|ghier|pilett", n1) or
                                                    (re.search(r"ø1\.1/[24]\".*(?:x|ø)(?:32|40)(?!\d)", n1) and
                                                     not re.search(r"portagomma|pomp", n1)) or
                                                    re.search(r"scarico|sifoni|pilette|easyflex", ls))))


def e_flangiato(a):
    return bool(re.search(r"flangiat", a["n1"]) and re.search(r"\b(?:pn|dn)\s?\d", a["n1"]))


# --- tubazioni in pressione: la giunzione ----------------------------------------------------------------------------------
def giunzione(a):
    """-> (codice, incerto, (codici o nomi di famiglia ANCHE)) secondo la giunzione scritta."""
    n1, ls, tr, mat, tb, cat = a["n1"], a["ls"], a["tr"], a["mat"], a["tb"], a["cat"]
    if re.search(r"safety-plus", n1):
        return NO, True, (COMP, PRESS)
    if re.search(r"tof lock|tof copper", tb) and tr not in ("a compressione", "eurocono"):
        return NO, True, (COMP, PRESS)
    if tr == "a pressare" or re.search(GAMME_PRESS, n1 + " " + tb) or "a pressare" in ls:
        return PRESS, False, ()
    if "innesto" in tr or re.search(r"fastec|tecelogo|pushfit", n1 + " " + tb):
        return INN, False, ()
    if tr in ("a elettrofusione", "testa/testa") or "elettrofusione" in ls:
        return PE, False, ()
    saldare = tr.startswith("a saldare") or bool(re.search(r"\ba saldare\b", n1))
    if (saldare and re.search(r"pp-r|polipropilene random", mat + " " + n1)) or re.search(r"fusio-technik|giacogreen", ls):
        return PPR, False, ()
    if saldare or re.search(r"raccordi a saldare|raccorderia saldare", ls) or re.search(r"per brasatura|da brasare", n1):
        return SALD, False, ()
    if tr in ("a compressione", "eurocono") or re.search(COMPRESSIONE, n1) or \
            re.search(r"compressione|meccanici|racc\.deca", ls):
        if cat == "Plasson" and "sezione c" in ls:           # raccordi in PP filettati nella Linea «Pp-Compressione»
            return FIL, False, ()
        return COMP, False, ()
    if re.search(r"\brapido\b", n1):                      # Giacomini RC… «rapido»: innesto rapido? non e' scritto
        return INN, True, ()
    if mat in ("ghisa", "ottone", "bronzo") or mat.startswith("acciaio inox") or "filettat" in ls or \
            re.search(r"^figura \d", tb) or re.search(FILETTO, n1):
        if "per pomp" in n1:                               # «Raccordo curvo per pompa … da Ø1" x 25»: «x 25» portagomma?
            return FIL, True, ("Portagomma",)
        return FIL, False, ()
    if re.search(r"\bper (?:tubo |tubi )?(?:in )?(?:rame|multistrato|plastica|polietilene|polibutilene|pe-x)\b", n1):
        return NO, True, (COMP,)                         # adattatori «per tubo rame»: di solito a stringere, non scritto
    if re.search(POLL, n1):                              # solo il pollice: filetto gas, ma non e' scritto
        return FIL, True, ()
    return NO, False, ()


def traduci(r, tipi):
    """(codice, incerto, anche) -> (nome, incerto, anche) con i nomi dei tipi della madre (i nomi veri passano come sono)."""
    c, inc, anche = r
    nome = tipi.get(c, c)
    return nome, inc, tuple(dict.fromkeys(x for x in (tipi.get(y, y) for y in anche) if x != nome))


BOCCHETTONE = nomi("Bocchettone")


class Madre:
    """Una famiglia madre di raccordi divisa in tipi.
      tipi      {codice: nome} (default: nomi(madre, femminile))
      prima     funzione(a) -> (codice o nome, incerto, anche) o None: falsi amici e casi speciali, guardati per primi
      funzioni  [(nome del tipo, regex sul nomeV1, regex «incerto» o None)]: tipi per FUNZIONE (gomito a muro...), dopo
                l'impianto e il flangiato; sicuri nel loro tipo e ANCHE nel tipo della giunzione scritta
      altri     nomi di tipi della madre che restituisce solo `prima` (es. «Curva tecnica per WC»)
      data, proposta   quando e' stata divisa e il file con le scelte (li legge stato_tipi.py)
    I nomi restituiti che non sono tipi della madre sono famiglie normali (es. «Portagomma», «Tappo per piletta»)."""

    def __init__(self, madre, tipi=None, femminile=False, prima=None, funzioni=(), altri=(), data="", proposta=""):
        self.MADRE = madre
        self.DATA, self.PROPOSTA = data, proposta          # quando e' stata divisa e dove sono scritte le scelte
        self.nomi = tipi or nomi(madre, femminile)
        self.prima = prima
        self.funzioni = [(n, re.compile(rx), re.compile(inc) if inc else None) for n, rx, inc in funzioni]
        self.TIPI = list(dict.fromkeys(list(self.nomi.values()) + [n for n, _, _ in self.funzioni] + list(altri)))

    def _giunzione(self, a):
        g = giunzione(a)
        if self.MADRE != "Bocchettone" and re.search(r"a bocchettone|\b3 pezzi\b", a["n1"]):
            g = (g[0], g[1], tuple(g[2]) + (BOCCHETTONE[g[0]],))
        if "portagomma" in a["n1"]:                          # bocchettone / raccordo portagomma: anche nei Portagomma
            g = (g[0], g[1], tuple(g[2]) + ("Portagomma",))
        if re.search(r"lavatrice|lavastoviglie", a["n1"] + " " + a["ls"]):   # raccordi per lavatrice: anche nella loro famiglia
            g = (g[0], True, tuple(g[2]) + (LAVATRICE,))
        return g

    def dividi(self, art):
        a = prepara(art)
        r = self.prima(a) if self.prima else None
        if r:
            return traduci(r, self.nomi)
        if e_fumi(a):
            return self.nomi[FUMI], False, ()
        if e_aria(a):
            return self.nomi[ARIA], False, ()
        if e_condensa(a):
            return self.nomi[COND], False, ()
        f = frigo(a)
        if f:
            return traduci((FRIGO, f[0], f[1]), self.nomi)
        if e_scarico(a):
            return self.nomi[SCAR], False, ()
        g = self._giunzione(a)
        if e_flangiato(a):
            return traduci((FLAN, False, (g[0],) if g[0] in SCRITTE else ()), self.nomi)
        for nome, rx, inc in self.funzioni:
            if rx.search(a["n1"]):
                anche = tuple(x for x in (g[0],) + tuple(g[2]) if x != NO)
                return traduci((nome, bool(inc and inc.search(a["n1"])), anche), self.nomi)
        return traduci(g, self.nomi)
