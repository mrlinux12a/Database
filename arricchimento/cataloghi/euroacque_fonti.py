# -*- coding: utf-8 -*-
"""Dati dalle pagine HTML del produttore (www.euroacque.it/prodotto/…, WordPress) per il catalogo Euroacque: origine `sito`,
`fonte` = indirizzo della pagina. Lette il 2026-11-24 con fonti/scrape_euroacque.py (sitemap pubblica, una pagina alla volta,
pausa 0,7 s; 163 pagine su 177: le altre davano errori di rete, quasi tutte prodotti chimici ausiliari: Eurodis, Super Flop,
Sturex, Euroxy, Euroair, WC Splend, Eurogas, Eurosig, River, River/Argento/Pro). Testo grezzo in fonti/euroacque_it/pagine.json.
Nessun PDF: i dati tecnici (portate, dimensioni, pressioni) sono nelle «Schede tecniche» PDF, non aperte (servirebbe il
permesso dell'utente).

Le pagine sono di FAMIGLIA (nessuna tabella di codici): un fatto vale per un codice solo se la pagina parla proprio di quel
prodotto (gamma o modello scritto nella descrizione del catalogo). Fatti usati (rilette le frasi due volte, citate qui):
  * «Filtri in plastica» (5" mini, attacchi ½") e «Filtri in plastica 7/10/20» (attacchi da ¾" a 1"½): «I contenitori non
    devono essere installati in luoghi soggetti a sbalzi di pressione (PN7). Temperatura di utilizzo +1°C / +45°C» -> PN7 e
    temperatura per i «Cont.pl.vuoto» (non per i «Cont. Vuoti … Plus» e il «Cont.vuoto … 3 vie»: non e' scritto «plastica»).
  * «Cartucce filtranti – Filo avvolto (FA)»: «filo di polipropilene cardato» -> materiale delle candele/cartucce FA;
    «Cartucce filtranti antimicrobiche – Filo avvolto» -> materiale delle cartucce antimicrobiche argento.
  * «Nano Brass S»: «Idoneo anche per l'utilizzo con acqua calda (90°C)» -> temperatura.
  * «DX» e «DT» mini dosatori: «PN 16»; «Serie D»: «PN16» (D2, D3); «Serie HD ruotabile»: «PN12»; «Cond»: «Condizionatori a
    cristalli … PN16» (Cond/B, Cond/C; non il Cond/PL, che e' in plastica); «Dosella»: «PN7»; «Ydronet Dos»: «Dosatore in
    plastica … PN16»; «Biophos Junior»: «PN16» e «in base alla norma UNI 8065».
  * «Euro VMF»: «Display LCD IP65» -> grado IP del display.
  * «Conto»: «Dotato di cavo da 2,5 mt.» -> lunghezza del cavo dei contatori lanciaimpulsi.
  * «Euros AL» e «Euros LCD»: «DEBATTERIZZATORI con corpo in Acciaio Inox» -> materiale (del corpo).
  * «Euro/T»: «In Ottone cromato», «CERTIFICAZIONI: TUV; SWGV; CE»; «Eurojolly»: «In Ottone cromato»; «Euro Brass»:
    «Anticalcare magnetico a "tronchetto" in Ottone».
  * «Hippo», «Hippo Stop», «Hippo Stop Ottone»: «Uso riscaldamento/condizionamento (90°C)» -> temperatura.
  * «Nano Hot Mag»: «Attacchi combinati femmina ¾" e maschio 1"», «(90°C)».
  * «Thermomix Chiar»: «Temperatura Max di esercizio 80°C».
  * «D/Big/Mag multicartuccia»: «corpo in acciaio al carbonio» -> materiale (del corpo).
  * «Minineutro»: «Portata max: 3 lt/h»; «Neutral Box»: «La versione PUMP … portata max 440 LT/h – altezza di mandata max
    3,7 m» -> portata e prevalenza del Neutral Box/Pump.
  * «Rubinetti da abbinare»: «Rubinetto optional in Ottone cromato 1 via LED con contalitri» -> RUBKARGE.
Usati solo per sciogliere le abbreviazioni del catalogo (vedi il modulo): «F.a.» = filo avvolto, «Microf. Pp» = microfibra di
polipropilene, «Std 60m» = standard 60 micron (Nylon lavabile), «Autod.» = autodisinfettante (AF/7000, AF/Digit, Ekosoft),
«Liq. Antic.» = liquido anticongelante (Artica SG), «Tratt.disinf.antico» = trattamento sanificante anticorrosivo (Euro
Umidis: «Prodotto per trattamento sanificante anticorrosivo … per impianti di umidificazione post climatizzazione»).
Non usati: pressione minima dei filtri Chiar/Def Piro/Declor (l'attributo e' la massima), «consigliato per caldaie fino a
35/70 kW» (non e' una potenza dell'articolo), gradi di filtrazione in micron (nessun attributo: candidato), materiali di
testa/ghiera/cartuccia dei filtri Lindo, Rotos, Ecofiltro, HF (pezzi diversi, materiali diversi), la pagina «Eurospeed» (mostra
il testo di XS Fanghi: errore del sito).
"""
from ..comuni import F

B = "https://www.euroacque.it/prodotto/"
P = {
    "pl5": B + "filtri-in-plastica/", "pl20": B + "filtri-in-plastica-10-20/", "fa": B + "cartucce-filtranti-filo-avvolto/",
    "am": B + "cartucce-filtranti-antimicrobiche/", "nbs": B + "nano-brass-s/", "dx": B + "dx-mini-dosatore/",
    "dt": B + "dt-mini-dosatore/", "d": B + "serie-d/", "hd": B + "serie-hd-ruotabile/", "cond": B + "cond/",
    "dosella": B + "dosella/", "ydro": B + "ydronet-dos/", "bio": B + "biophos-junior/", "vmf": B + "euro-vmf/",
    "conto": B + "conto/", "al": B + "euros-al/", "lcd": B + "euros-lcd/", "eurot": B + "euro-t/",
    "jolly": B + "eurojolly/", "brass": B + "euro-brass/", "hippo": B + "hippo/", "hstop": B + "hippo-stop/",
    "hott": B + "hippo-stop-ottone/", "nhm": B + "nano-hot-mag/", "tchiar": B + "thermomix-chiar/",
    "dbig": B + "d-big-mag-multicartuccia/", "mini": B + "minineutro/", "box": B + "neutral-box/",
    "rub": B + "rubinetti-da-abbinare/",
}


def _pn(n):
    return ("pn", lambda: F("PN%d" % n, "sito", float(n), "PN"))


TEMP_PL = ("temperatura", lambda: F("da +1 a +45 °C", "sito", 45.0, "°C"))
T90 = ("temperatura", lambda: F("90 °C", "sito", 90.0, "°C"))
PP = ("materiale", lambda: F("polipropilene", "sito"))
INOX = ("materiale", lambda: F("acciaio inox (corpo)", "sito"))
OTT = ("materiale", lambda: F("ottone", "sito"))
CROM = ("finitura", lambda: F("cromato", "sito"))
CAVO = ("lunghezza_cavo", lambda: F("2,5 m", "sito", 2500.0, "mm"))

# codice -> (pagina, [(chiave, fatto)])
FATTI = {}


def _metti(pagina, codici, *fatti):
    for c in codici:
        FATTI.setdefault(c, []).append((pagina, list(fatti)))


_metti("pl5", ["CFP00725N"], _pn(7), TEMP_PL)
_metti("pl20", ["CFP00721", "CFP00722", "CFP00726", "CFP00729", "CFP00821", "CFP00822", "CFP01110"], _pn(7), TEMP_PL)
_metti("fa", ["CFP00712", "CFP00713", "CFP00717", "CFP0071B"], PP)
_metti("am", ["CFPAR712", "CFPAR713", "CFPAR71B"], PP)
_metti("nbs", ["NANOBS34"], T90)
_metti("dx", ["D000000X"], _pn(16))
_metti("dt", ["D000000T"], _pn(16))
_metti("d", ["D2000002", "D3000003"], _pn(16))
_metti("hd", ["HD000001", "HD000014", "HD000034"], _pn(12))
_metti("cond", ["CONDB002", "CONDC004"], _pn(16))
_metti("dosella", ["DOSELLA0"], _pn(7))
_metti("ydro", ["YDRONETD"], _pn(16), ("materiale", lambda: F("plastica", "sito")))
_metti("bio", ["BIOPHOSJ"], _pn(16), ("normativa", lambda: F("UNI 8065", "sito")))
_metti("vmf", ["PDPA4VMF", "PDPPOVMF", "PDPR6VMF"], ("grado_ip", lambda: F("IP65 (display)", "sito", 65.0, "IP")))
_metti("conto", ["CONTO10%d" % i for i in range(1, 10)], CAVO)
_metti("al", ["EUROS4A2", "EUROS4A3", "EUROS4A5"], INOX)
_metti("lcd", ["EUROS4L2", "EUROS4L5", "EUROS550", "EUROS802", "EUROS803", "EUROS450"], INOX)
_metti("eurot", ["EUOTT00N", "EUOTT112", "EUOTT200"], OTT, CROM,
       ("normativa", lambda: F("TUV, SWGV, CE", "sito")))
_metti("jolly", ["EUROJOL1", "EUROJOL3"], OTT, CROM)
_metti("brass", ["EUROBN24"], OTT)
_metti("hippo", ["HIPPOBL1", "HIPPOWH1"], T90)
_metti("hstop", ["HIPPOBLS", "HIPPOWHS"], T90)
_metti("hott", ["HIPPOOTT"], T90)
_metti("nhm", ["NANOFHMG"], T90, ("maschio_femmina", lambda: F("femmina 3/4\", maschio 1\"", "sito")))
_metti("tchiar", ["EUCICH12", "EUCICL25", "EUCICL50"], ("temperatura", lambda: F("max 80 °C", "sito", 80.0, "°C")))
_metti("dbig", ["DFM00002", "DFM00112", "DFMDN065", "DFMDN080", "DFMDN100", "DFMDN125", "DFMDN150", "DFMDN200"],
       ("materiale", lambda: F("acciaio al carbonio (corpo)", "sito")))
_metti("mini", ["NEWMAN01"], ("portata", lambda: F("max 3 l/h", "sito", 0.003, "m³/h")))
_metti("box", ["NEUTPUMP"], ("portata", lambda: F("max 440 l/h", "sito", 0.44, "m³/h")),
       ("prevalenza", lambda: F("max 3,7 m", "sito", 3.7, "m")))
_metti("rub", ["RUBKARGE"], OTT, CROM)


def integra(cod, at):
    """Aggiunge i fatti del sito che la descrizione non dice gia' (un valore della descrizione non si sostituisce)."""
    for pagina, fatti in FATTI.get(cod, []):
        for chiave, f in fatti:
            if chiave not in at:
                v = f()
                v["fonte"] = P[pagina]
                at[chiave] = v
    return at


def ambiguita(cod):
    return []
