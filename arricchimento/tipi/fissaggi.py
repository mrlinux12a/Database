# -*- coding: utf-8 -*-
"""Tre famiglie madre dei fissaggi divise in TIPI (2026-12-07; scelte in proposte_tipi/fissaggi.md): «Tassello», «Vite»,
«Connettore per profilati». Insieme perche' sono gli stessi cataloghi (Fischer, Oter, Raccorderie Metalliche) e gli stessi
sistemi (tasselli e ancoranti, viti dei profili di montaggio, connettori dei profili).

Prima (2026-12-07): Tassello 196 (Fischer 153, Oter 23, Raccorderie Metalliche 6, Giacomini 2, Tecnogas 2, Tecnosystemi 1),
Vite 141 (Fischer 49, Raccorderie Metalliche 46, Oter 24, Geberit 8, Tirinnanzi 7, Bampi 2, Caleffi 2, Giacomini 1, Tece 1),
Connettore per profilati 133 (Oter 64, Fischer 48, Raccorderie Metalliche 21, Tecnogas 5). Accanto c'erano gia' le famiglie
Fischer «Ancorante metallico» (98), «Ancorante chimico» (9), «Tassello a rete» (12), «Tassello per cartongesso» (6),
«Tassello prolungato» (21), «Tassello a chiodo» (5) e «Vite per calcestruzzo» (33): diventano TIPI delle madri (nome
invariato).

Criterio (ricerca del 2026-12-07): ETIM separa, nel gruppo dei fissaggi, gli ancoranti metallici, i tasselli in plastica, i
tasselli per cavita' (cartongesso), gli ancoranti chimici, i tasselli isolanti, le viti per calcestruzzo, e tiene materiale,
testa, misura come caratteristiche. Fischer (Linee del CSV, come il catalogo fischer.it) divide «Ancoranti metallici ad alte
prestazioni», «Ancoranti chimici», «Fissaggi universali», «Fissaggi leggeri», «Fissaggi per lastre e soffitti»,
«Fissaggi per isolamento», «Fissaggi prolungati», «SaMontec» (profili di montaggio e accessori). Oter: «Tasselli di
fissaggio», «Staffaggi leggeri / pesanti», «Antisismico». I nomi di prodotto delle sigle Fischer senza tipo sono quelli
delle pagine HTML di fischer.it lette il 2026-11-26 (commento del raggruppamento in famiglie_comuni.py): PFAF «Staffa
angolare ad innesto rapido», MW «Staffa angolare universale», FUF «Mensola ad omega», SF L «Mensola a sella», WK / PWK
«Mensola angolare», VB / PVB «ad angolo variabile», SV «Connettore»; FAF / FFF «Staffe FAF e FFF», PUWS / PSF / PFUF senza
altro nome restano da precisare.
-> Tassello per USO / costruzione (come Fischer ed ETIM): per murature (universale), metallico, chimico, a rete, per
cartongesso / cavita', prolungato, a chiodo, isolante. Vite per USO: per profilati di montaggio, a doppia filettatura /
ferro-legno, per calcestruzzo, per cartongesso / lamiera, bullone per flange, vite di ricambio di apparecchi. Connettore per
FORMA: angolare, piastra di giunzione / collegamento, mensola / base, elemento sismico. Materiale, misura, testa, gancio /
occhiolo restano filtri.

Si guarda SOLO cio' che e' scritto: nomeV1, Linea / Serie del CSV, tipo_base, materiale.
"""
import re

from .raccordi import prepara, traduci

DATA = "2026-12-07"
PROPOSTA = "proposte_tipi/fissaggi.md"


# ---------------------------------------------------------------------------------------------------------------------------
class _Tassello:
    MADRE = "Tassello"
    DATA, PROPOSTA = DATA, PROPOSTA
    UNI, MET, CHIM, RETE, CART, PROL, CHIO, ISO, NO = "UNI", "MET", "CHIM", "RETE", "CART", "PROL", "CHIO", "ISO", "NO"
    NOMI = {UNI: "Tassello per murature (universale)",
            MET: "Ancorante metallico",                 # famiglie che c'erano (Fischer): nome invariato
            CHIM: "Ancorante chimico",
            RETE: "Tassello a rete",
            CART: "Tassello per cartongesso",
            PROL: "Tassello prolungato",
            CHIO: "Tassello a chiodo",
            ISO: "Tassello isolante (per cappotto)",
            NO: "Tassello (da precisare)"}
    TIPI = list(NOMI.values())
    SANITARI = "Fissaggio per sanitari"

    def dividi(self, art):
        a = prepara(art)
        n1, ls, mat, cat = a["n1"], a["ls"], a["mat"], a["cat"]
        if re.search(r"ancorante chimico", n1):
            r = self.CHIM, False, ()
        elif re.search(r"a rete|a calza|bussola a rete", n1):
            r = self.RETE, False, ()
        elif re.search(r"a chiodo", n1):
            r = self.CHIO, False, ()
        elif re.search(r"prolungat", n1 + " " + ls):
            r = self.PROL, False, ()
        elif re.search(r"isolament|cappotto|\bfid\b", n1 + " " + ls):
            r = self.ISO, False, ()
        elif re.search(r"cartongesso|lastre e soffitti|per cavit", n1 + " " + ls):
            r = self.CART, False, ()
        elif re.search(r"idrotermosanitari", ls):
            r = self.SANITARI, True, (self.UNI,)          # Fischer WDS con cancano (fischer.it: fissaggio per cassetta)
        elif re.search(r"ancoranti metallici", ls) or re.search(r"acciaio|ottone|ghisa", mat) or \
                re.search(r"^tassello pesante|^ancorante", n1):
            r = self.MET, False, ()
        elif re.search(r"fissaggi universali|fissaggi leggeri|generica", ls) or re.search(r"nylon|plastica", mat):
            r = self.UNI, False, ()
        else:
            r = self.NO, True, ()                         # Tecnogas / Tecnosystemi: tassello con vite, tipo non scritto
        return traduci(r, self.NOMI)


# ---------------------------------------------------------------------------------------------------------------------------
class _Vite:
    MADRE = "Vite"
    DATA, PROPOSTA = DATA, PROPOSTA
    PROF, DOPPIA, CALC, CART, FLANGIA, RIC, NO = "PROF", "DOPPIA", "CALC", "CART", "FLANGIA", "RIC", "NO"
    NOMI = {PROF: "Vite / bullone per profilati di montaggio",
            DOPPIA: "Vite a doppia filettatura / ferro-legno",
            CALC: "Vite per calcestruzzo",               # famiglia che c'era (Fischer, Oter)
            CART: "Vite per cartongesso / lamiera",
            FLANGIA: "Bullone per flange",
            RIC: "Vite di ricambio / per accessori",
            NO: "Vite (da precisare)"}
    TIPI = list(NOMI.values())
    PROLUNGATA = "Vite prolungata / tronchetto"

    def dividi(self, art):
        a = prepara(art)
        n1, ls, cat = a["n1"], a["ls"], a["cat"]
        comp = ((art.get("attr") or {}).get("compatibilita") or "").lower()
        if re.search(r"^vite di allungamento", n1):
            r = self.PROLUNGATA, False, ()                # Raccorderie Metalliche 532 (come le 530 / 600)
        elif re.search(r"per calcestruzzo", n1):
            r = self.CALC, False, ()
        elif re.search(r"per flangia|flange", n1 + " " + ls):
            r = self.FLANGIA, False, ()
        elif cat == "Geberit" and re.search(r"con dado e rondelle", n1):
            r = self.FLANGIA, True, ()                    # Geberit PE, accessori: per che cosa non e' scritto
        elif re.search(r"cartongesso|lamiera|lastre e soffitti", n1 + " " + ls):
            r = self.CART, False, ()
        elif re.search(r"samontec|staffaggi|componenti per profili", ls) or \
                re.search(r"testa (?:a )?martello|\bprofilo\b|finta rondella", n1):
            r = self.PROF, False, ()
        elif re.search(r"doppia filettatura|ferro[-/ ]legno|\bsts\b|a battente|con tassello", n1) or \
                re.search(r"idrotermosanitari", ls):
            r = self.DOPPIA, False, ()
        elif re.search(r"thermax", n1):
            r = self.DOPPIA, True, ("Tassello isolante (per cappotto)",)   # Fischer Thermax II, Linea isolamento
        elif comp or cat in ("Bampi", "Caleffi", "Tece", "Giuseppe Tirinnanzi") or re.search(r"ricambio", n1):
            r = self.RIC, False, ()
        else:
            r = self.NO, True, ()                         # Oter 5120 «Vite autofilettante M6» (Serie tasselli)
        return traduci(r, self.NOMI)


# ---------------------------------------------------------------------------------------------------------------------------
class _Connettore:
    MADRE = "Connettore per profilati"
    DATA, PROPOSTA = DATA, PROPOSTA
    ANG, GIUN, MENS, SISM, NO = "ANG", "GIUN", "MENS", "SISM", "NO"
    NOMI = {ANG: "Angolare / staffa angolare per profilati",
            GIUN: "Piastra di giunzione / collegamento per profilati",
            MENS: "Mensola / base per profilati",
            SISM: "Elemento sismico per profilati",
            NO: "Connettore per profilati (da precisare)"}
    TIPI = list(NOMI.values())

    def dividi(self, art):
        a = prepara(art)
        n1, ls, tb = a["n1"], a["ls"], a["tb"]
        ang = re.search(r"angolar|squadr|staffa ad angolo|\d+°|^(?:pfaf|mw|ws) |kit fissaggio 90", n1)
        if re.search(r"sismic|seismic", n1 + " " + ls):
            r = self.SISM, False, ((self.ANG,) if ang else ())
        elif re.search(r"mensola|rinforzo|^(?:fuf|sf l|wk|pwk|vb|staffa vb|piede variabile)\b|per profilo ad angolo s-vb", n1):
            r = self.MENS, False, ()
        elif re.search(r"congiunzion|unione|piastrina|collegament|giunto|connettore|connessione|a ponte|^elemento di "
                       r"collegamento|kit fissaggio m\d", n1):
            r = self.GIUN, bool(re.search(r"^kit fissaggio m\d|^piastrina \d", n1)), ()
        elif ang:
            r = self.ANG, bool(re.search(r"^kit staffa|^ws ", n1)), ()
        elif re.search(r"^kit staffa regolabile", n1):
            r = self.ANG, True, ()
        else:
            r = self.NO, True, ()                         # Fischer FAF / FFF / PUWS / PSF / PFUF, Oter griffa
        return traduci(r, self.NOMI)


TASSELLO, VITE, CONNETTORE = _Tassello(), _Vite(), _Connettore()
MADRI = [TASSELLO, VITE, CONNETTORE]
