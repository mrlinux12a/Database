# -*- coding: utf-8 -*-
"""Le quattro famiglie madre della cassetta WC e del telaio divise in TIPI (2026-12-07; scelte in
proposte_tipi/cassetta_wc.md): «Pulsante di scarico WC», «Valvola di scarico WC», «Galleggiante per cassetta WC», «Telaio
per sanitari sospesi». Si dividono insieme perche' gli articoli passano dall'una all'altra (palle otturatrici scritte
«galleggiante», batteria pneumatica con galleggiante, flessibili dei galleggianti, ricambi dei comandi pneumatici).

Prima (2026-12-06): Pulsante 204 articoli (Tirinnanzi 73, Geberit 98, Bampi 17, Tece 12), Valvola 168 (Tirinnanzi 132,
Bampi 15, Geberit 12, Tece 9), Galleggiante 132 (Tirinnanzi 102, Geberit 15, Tece 10, Bampi 5), Telaio 128 (Geberit 59,
Tece 48, Bampi 5, Raccorderie Metalliche 4, Fischer 2).

Criterio (ricerca del 2026-12-07): ETIM non ha classi trovate per pulsanti, valvole di scarico e rubinetti a galleggiante
della cassetta (EC010864 «Surface-mounted flushing reservoir» tiene il rubinetto di riempimento come caratteristica della
cassetta; EC010071 «Fill and drain valve» e' un rubinetto di carico/scarico d'impianto) ne' per i telai d'installazione (ha
le classi degli apparecchi: EC011289 vaso, EC011550 lavabo, EC010235 orinatoio). I cataloghi dividono cosi':
  * Geberit (Linee del CSV e catalog.geberit.it): «Rubinetti galleggiante / batterie di scarico» a parte; i comandi del
    risciacquo «con azionamento pneumatico» (Tipo01, Tipo10, Tipo70) a parte dalle placche; i moduli Duofix / Combifix
    divisi per APPARECCHIO («Moduli d'installazione WC / lavabi / bidet / orinatoi / docce») con gli «Accessori» a parte.
  * TECE: TECEflushpoint (comando pneumatico), valvole di scarico (a 2 / 3 / 5, U 1 / U 2 per orinatoio), valvola di
    riempimento F10 e supporti; moduli TECEprofil / TECEbox / TECEbase per WC, bidet, lavabo, orinatoio, maniglioni.
  * Tirinnanzi: Serie «Ricambi cassette», «Rubinetti a galleggiante / galleggianti», «Palle otturatrici per batterie /
    cassette WC» (otturatori della batteria, NON galleggianti di carico: vedi famiglie_comuni.py).
-> pulsante per AZIONAMENTO (comando pneumatico a distanza, a pedale, pulsante sulla cassetta / batteria) piu' i tasti di
ricambio delle placche e i ricambi; valvola: completa meccanica / pneumatica / per orinatoio, otturatori e membrane,
ricambi; galleggiante: rubinetto (valvola di riempimento) completo, galleggiante (boa) di ricambio, ricambi; telaio per
APPARECCHIO (WC, bidet, lavabo, orinatoio, accessori sanitari / nicchie / doccia) e componenti di montaggio. Colore,
finitura, 1 / 2 tasti, incasso / esterno, compatibilita' (marca e modello della cassetta), altezza restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base, compatibilita' (dal sito Geberit / TECE).
"""
import re

from .raccordi import prepara, traduci

DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/cassetta_wc.md"


def _compat(art):
    return ((art.get("attr") or {}).get("compatibilita") or "").lower()


# ---------------------------------------------------------------------------------------------------------------------------
class _Pulsante:
    MADRE = "Pulsante di scarico WC"
    DATA, PROPOSTA = DATA, PROPOSTA
    PNEU, PED, MEC, TASTI, PARTI, NO = "PNEU", "PED", "MEC", "TASTI", "PARTI", "NO"
    NOMI = {PNEU: "Comando di scarico WC a distanza (pneumatico)",
            PED: "Comando di scarico WC a pedale",
            MEC: "Pulsante per cassetta / batteria di scarico WC",
            TASTI: "Tasti di ricambio per placca di comando WC",
            PARTI: "Ricambio per pulsante / comando di scarico WC",
            NO: "Pulsante di scarico WC (da precisare)"}
    TIPI = list(NOMI.values())

    R_PARTI = (r"^(?:mol[la]\w*|pern[oi]|set (?:perni|da \d+ pz molle|di adattatori)|boccol\w*|ghiera|rosone|membrana|serie di "
               r"membrana|soffietto|camera d'aria|polmone|ventosa|seeger|gambetto|bullone|pastiglia|imbuto|prolunga|pistoncino|"
               r"blocco|anello|involucro|barra filettat\w*|tubo|doppio tubo|kit molla|cover|flessibile)\b")

    def dividi(self, art):
        a = prepara(art)
        n1, tb, cat = a["n1"], a["tb"], a["cat"]
        comp = _compat(art)
        pneu = re.search(r"pneumatic|\bpneu\b|tipo ?(?:01|10|70)\b|flushpoint", n1 + " " + tb) or "pneumatic" in comp
        if "pushcontrol" in comp:
            # Geberit: tasto del sifone per vasca con comando a pulsante PushControl (non della cassetta WC)
            r = "Colonna di scarico per vasca", True, ()
        elif re.search(r"^kit pneumatico", n1):
            r = self.PARTI, True, (self.PNEU,)
        elif re.search(self.R_PARTI, n1):
            r = self.PARTI, False, ()
        elif "pedale" in n1:
            r = self.PED, False, ((self.PNEU,) if pneu else ())
        elif re.search(r"^ricambio pulsanti", n1) or \
                (re.search(r"^tast", n1) and ("placche di comando" in comp or re.search(r"sigma|omega", n1))):
            r = self.TASTI, False, ()
        elif re.search(r"^tasto e molla .*placca", n1):
            r = self.TASTI, True, (self.MEC,)
        elif pneu:
            # Geberit «Comando manuale» HyTouch / «Comando Tipo70»: pneumatico dal sito, nome corto (giallo)
            r = self.PNEU, bool(re.search(r"^comando (?:manuale$|tipo70$)", n1)), ()
        elif cat == "Bampi" and re.search(r"dual ?valv", comp + " " + n1):
            r = self.PNEU, True, (self.MEC,)      # pulsante della valvola pneumatica Dualvalv
        elif cat == "Bampi" and re.search(r"^push", tb):
            r = self.MEC, True, (self.PNEU,)      # Push One / Inc / Metal: azionamento non scritto
        elif re.search(r"^(?:pulsant|tast|acciaio tasto|serie di pulsante|comando|azionamento|rilascio)", n1):
            r = self.MEC, False, ()
        else:
            r = self.NO, True, ()
        return traduci(r, self.NOMI)


# ---------------------------------------------------------------------------------------------------------------------------
class _Valvola:
    MADRE = "Valvola di scarico WC"
    DATA, PROPOSTA = DATA, PROPOSTA
    MEC, PNEU, ORI, OTT, PARTI, NO = "MEC", "PNEU", "ORI", "OTT", "PARTI", "NO"
    NOMI = {MEC: "Valvola / batteria di scarico per cassetta WC",
            PNEU: "Valvola di scarico WC pneumatica",
            ORI: "Valvola di scarico per orinatoio",
            OTT: "Otturatore / membrana per valvola di scarico WC",
            PARTI: "Ricambio per valvola / batteria di scarico WC",
            NO: "Valvola di scarico WC (da precisare)"}
    TIPI = list(NOMI.values())

    R_OTT = r"^(?:sfera|flap|membrana|piattello|tampone|valvola gomma|galleggiante|valvola (?:mezzasfera|chiusura))\b"
    R_PARTI = (r"^(?:asta|ancorina|telai?o|sede estraibile|tubo|tubetto|forcella|supporto|inserto|staffa|barra|elemento|"
               r"ricambio|bobina|cappellotto|meccanismo|gruppo (?:guida|sollevamento|sfera)|testina|pistone|piletta|"
               r"vaschetta|distr\.|kit (?:asta|telaio))(?!\w)")

    def dividi(self, art):
        a = prepara(art)
        n1, tb, ls = a["n1"], a["tb"], a["ls"]
        pneu = re.search(r"pneumatic|\bpneo\b|pulsar|dualvalv|\bair\b", n1 + " " + tb)
        if re.search(r"orinatoio|\bu \d\b", n1):
            r = self.ORI, False, ()
        elif "palle otturatrici" in ls or re.search(self.R_OTT, n1):
            # «galleggianti in para» della Serie «Palle otturatrici», valvole di chiusura Catis: otturatori della batteria
            r = self.OTT, bool(re.search(r"^(?:galleggiante|valvola)", n1)), ()
        elif re.search(self.R_PARTI, n1):
            r = self.PARTI, bool(re.search(r"^(?:piletta|distr\.|bobina)", n1)), ()
        elif pneu:
            r = self.PNEU, False, ()
        elif re.search(r"^sifone con comando catenella", n1):
            r = self.MEC, True, ()                # sifone di scarico della cassetta (dalla madre «Sifone»)
        elif re.search(r"^servovalvola", n1):
            r = self.MEC, True, ()
        elif re.search(r"^(?:batteria|valvola|kit (?:valvola|aggiornamento)|aggiornamento|gruppo (?:valvola|batteria|comando))",
                       n1):
            r = self.MEC, False, ()
        else:
            r = self.NO, True, ()
        return traduci(r, self.NOMI)


# ---------------------------------------------------------------------------------------------------------------------------
class _Galleggiante:
    MADRE = "Galleggiante per cassetta WC"
    DATA, PROPOSTA = DATA, PROPOSTA
    RUB, BOA, PARTI, NO = "RUB", "BOA", "PARTI", "NO"
    NOMI = {RUB: "Rubinetto a galleggiante / valvola di riempimento per cassetta WC",
            BOA: "Galleggiante (boa) di ricambio per cassetta WC",
            PARTI: "Ricambio per rubinetto a galleggiante",
            NO: "Galleggiante per cassetta WC (da precisare)"}
    TIPI = list(NOMI.values())
    VALVOLA = "Valvola di scarico WC"

    def dividi(self, art):
        a = prepara(art)
        n1, tb, ls = a["n1"], a["tb"], a["ls"]
        if "palle otturatrici" in ls:
            # otturatori della batteria scritti «galleggiante in para» (famiglie_comuni.py): nella Valvola di scarico
            r = self.VALVOLA, True, (self.BOA,)
        elif re.search(r"^(?:flessibile|supporto|alloggiamento|piastra|codolo|adattatore|leva|kit (?:di guarnizioni|montaggio|"
                       r"attacco)|astina|asta livello|membrana|raccordo|set di riduzione|blocco porta|valvola di riempimento f10 set)",
                       n1):
            r = self.PARTI, False, ()
        elif re.search(r"^(?:rubinetto|valvola|batteria|kit (?:galleggiante|aggiornamento|gruppo)|gruppo galleggiante)", n1) or \
                re.search(r"^galleggiante .*(?:attacco|ø3/8\"|tipo383)|codolo", n1) or \
                re.search(r"dualfill|bibox|magik|magnetic|dualvalv|tipo383", tb):
            inc = bool(re.search(r"^rubinetto (?:arresto|ottone cromato per cassette|con prolunga)|^valvola rubinetto|^kit gruppo",
                                 n1))
            r = self.RUB, inc, ()
        elif re.search(r"^(?:galleggiante|sfera galleggiante)", n1):
            r = self.BOA, False, ()
        else:
            r = self.NO, True, ()
        return traduci(r, self.NOMI)


# ---------------------------------------------------------------------------------------------------------------------------
class _Telaio:
    MADRE = "Telaio per sanitari sospesi"
    DATA, PROPOSTA = DATA, PROPOSTA
    WC, BID, LAV, ORI, ALT, ACC, NO = "WC", "BID", "LAV", "ORI", "ALT", "ACC", "NO"
    NOMI = {WC: "Modulo / telaio per WC",
            BID: "Modulo / telaio per bidet",
            LAV: "Modulo / telaio per lavabo",
            ORI: "Modulo / telaio per orinatoio",
            ALT: "Modulo per accessori sanitari, nicchie e docce",
            ACC: "Accessorio / componente per moduli e telai sanitari",
            NO: "Telaio per sanitari sospesi (da precisare)"}
    TIPI = list(NOMI.values())

    def dividi(self, art):
        a = prepara(art)
        n1, tb = a["n1"], a["tb"]
        modulo = re.search(r"^(?:modulo|telaio|supporto autoportante|elemento installazione)", n1)
        if not modulo:
            if re.search(r"maniglion", n1):
                r = self.ACC, False, (self.ALT,)
            elif re.search(r"wc bidet", n1):
                r = self.ACC, False, (self.WC,)
            elif re.search(r"per orinatoio", n1):
                r = self.ACC, False, (self.ORI,)
            else:
                r = self.ACC, False, ()
        elif re.search(r"maniglion|nicchia|accessori|doccia", n1):
            r = self.ALT, False, ()
        elif re.search(r"orinatoio", n1):
            r = self.ORI, False, ()
        elif re.search(r"bidet", n1):
            r = (self.WC, False, (self.BID,)) if re.search(r"\bwc\b", n1) else (self.BID, False, ())
        elif re.search(r"lavabo|lavell", n1):
            r = self.LAV, False, ()
        elif re.search(r"\bwc\b|\bvaso\b|cassetta|antiristagno", n1) or re.search(r"sigma|omega", tb):
            r = self.WC, False, ()
        else:
            r = self.NO, True, ()
        return traduci(r, self.NOMI)


PULSANTE, VALVOLA, GALLEGGIANTE, TELAIO = _Pulsante(), _Valvola(), _Galleggiante(), _Telaio()
MADRI = [PULSANTE, VALVOLA, GALLEGGIANTE, TELAIO]
