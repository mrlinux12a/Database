# -*- coding: utf-8 -*-
"""Dati di Bampi letti sulle pagine HTML del produttore https://www.bampi.it/prodotto/<prodotto>/ (origine `sito`, con la pagina
come fonte). Letti il 2026-11-23, solo pagine HTML (il listino 01/2026 e le schede tecniche sono PDF: NON aperti). Ogni fatto
usato e' stato letto due volte (due letture separate con domande diverse, frase citata).

Come si collega un codice a una pagina (regola 3 di CLAUDE.md): le pagine NON hanno la tabella dei codici (unici codici scritti:
CPUDUTOBI / CPUDUTOCR sulla pagina Vela e CMULTYCH, che non e' nel catalogo). Un fatto vale per la FAMIGLIA che la pagina nomina:
la gamma scritta nella descrizione (Bamplast PP-tech, Vela, Multy, Siry, Luna, Bsilent, Uniqua, Ti, Flow, Wave, Tess, Trix,
Blind) o la Serie del CSV («020 Sistemi Tagliafuoco», «010 Fonodbam», «015 Fonoecodbam», «005 Valvole Antiriflusso»).
bampi.py decide la chiave di famiglia; qui ci sono solo i fatti.

Letto e usato:
  bamplast-pp-tech: «Tubi in PP-H/MD/PP-H e raccordi in PP-H/MC» (polipropilene), «colore grigio RAL 7037», conforme alla EN 1451-1
    in Classe B (dentro il fabbricato), reazione al fuoco «Classe D-s2, d2» (EN 13501-1), 95 °C nel lungo periodo e 98 °C per un
    breve periodo, «giunzione con innesto, assicurata da guarnizione elastomerica». Diametri 32, 40, 50, 75, 90, 110, 125, 160 mm
    (danno l'unita' ai Ø del catalogo scritti senza «mm»); «tubo Ø 110 mm. da 1 bicchiere della lunghezza di 1 metro» = TEM111000
    «L.1000» (le lunghezze del catalogo sono in mm). Le sigle HT.. NON sono sulla pagina.
  valvole-antiriflusso: «omologata in accordo alla norma europea EN 13564-1:2003»; piattello in acciaio inox (non usato: il catalogo
    scrive gia' «Inox» sul piattello di ricambio; il materiale del corpo, ABS, viene dalla descrizione).
  manicotto-tagliafuoco: «manicotto tagliafuoco EI 180 (EN 1366-3)», «bracciale di lamiera in acciaio zincato» con materiale
    intumescente, per «tubazione di materiale plastico tipo PP / PE-HD / PVC / ABS»; diametri 32, 40, 50, 63, 75, 90, 100, 110,
    125, 140, 160, 200, 250, 315 mm = gli stessi 14 del catalogo (UO0A0032…UO0A0315). L'altezza NON e' scritta.
  banda-tagliafuoco: «banda termo espandente EI 180 (EN 1366-3)», tubazioni PP / PE-HD / PVC / ABS.
  sacchetto-tagliafuoco: «Il sacchetto tagliafuoco EI 180 (EN 1366-3)», tubazioni PP / PE-HD / PVC / ABS.
  fonodbam: «guaina antivibrante in polietilene monostrato» (a rotoli) -> solo le «Guaina isolante» della Serie Fonodbam.
  fonecodbam: «lastra isolante stratificata in polietilene e gomma pesante» -> solo la lastra FOECLA10.
  vela-cassetta-bassa-media-posizione: «Costruita in ABS bianco brillante anti-ingiallimento», «Dimensioni cassetta in mm:
    L445xH400xP135», 6/3 litri (UNI EN 816 / UNI EN 15091; non usate: riguardano il settaggio).
  multy-cassetta-bassa-media-posizione e multy-cassetta-alta-posizione: ABS, «L415xH360xP135» (la pagina bassa/media parla anche
    del comando pneumatico; il monoblocco solo come compatibilita': ai 2 monoblocco solo il materiale).
  siry-…: ABS, «L440xH345xP120»; luna-…: ABS, «L440xH310xP115».
  bsilent / uniqua: «Casetta in PE-HD a soffiaggio» -> materiale PE-HD.
  heavy-telai / comby-telai: «Per WC sospesi con quote secondo EN33:2011» -> normativa EN 33 solo dei telai per WC (non bidet/lavabo).
  wfm-telaio-wc: «Telaio WFM colore RAL 5014 POLO-KAL NG» -> colore RAL 5014.
  ti-placca-meccanica: «L258xH165xP12», «accompagna le cassette incasso wc modelli BSILENT e ANDROMEDA PLUS».
  flow-placca-meccanica: «L245xH165xP12», «si abbina esclusivamente alla cassetta incasso wc BSILENT».
  queen-placca-meccanica: «L245xH165xP25» (compatibilita' NON usata: una lettura dice solo BSILENT, l'altra anche ANDROMEDA PLUS).
  wave-placca-elettronica-no-touch: vetro temperato, «L264xH171xP4», «tensione di esercizio di 6V DC (grado di protezione IP 54)»,
    «Per cassette BSILENT, ANDROMEDA PLUS e di produttori terzi».
  tess-placca-elettronica-ir: «Realizzata in acciaio spazzolato», «L264xH171xP2», 6V DC, IP 54, stesse cassette di Wave.
  trix-placca-pneumatica: vetro temperato, «L264xH171xP2», «Per cassette BSILENT e ANDROMEDA PLUS».
  blind-placca-di-copertura: acciaio «L264xH171xP2», ABS «L258xH165xP12», «esclusivamente alle cassette incasso wc modelli BSILENT
    e ANDROMEDA PLUS».
Letto e NON usato: SN4 (EN 1401), coefficiente di dilatazione, UNI EN 12056 (dimensionamento), potere fonoimpedente 25 dB e
  4 kg/m² di Fonecodbam (nessun attributo), 10 dB del galleggiante Magnetic, 400 kg dei telai Heavy, DPCM 5/12/1997, Pulsar
  («MAX 6 litri», legge sul bonus idrico), «Pilette e sifoni» (pagina generica: «polipropilene, polietilene e ABS» senza dire quale).
Pagine non trovate: Vega, Iota, Zeta, Blanka, Andromeda Plus, sifone Firenze, curve di transizione.
"""
from ..comuni import F

U = "https://www.bampi.it/prodotto/"
PP = U + "bamplast-pp-tech/"
TAGLIAFUOCO = "tubi in PP / PE-HD / PVC / ABS"


def _s(valore, url, num=None, unita=None):
    return F(valore, "sito", num, unita, url)


def _dim(url, a, b, c):
    return _s("%d x %d x %d mm" % (a, b, c), url, float(a), "mm")


FATTI = {
    "bamplast": {
        "materiale": _s("polipropilene (PP-H)", PP),
        "colore": _s("grigio RAL 7037", PP),
        "normativa": _s("EN 1451-1 (classe B)", PP),
        "reazione_fuoco": _s("D-s2, d2", PP),
        "temperatura": _s("95 °C (lungo periodo), 98 °C (breve periodo)", PP, 95.0, "°C"),
        "tipo_raccordo": _s("a innesto con guarnizione elastomerica", PP),
    },
    "valvola_antiriflusso": {"normativa": _s("EN 13564-1", U + "valvole-antiriflusso/")},
    "manicotto_tagliafuoco": {
        "normativa": _s("EI 180 (EN 1366-3)", U + "manicotto-tagliafuoco/"),
        "materiale": _s("acciaio zincato con materiale intumescente", U + "manicotto-tagliafuoco/"),
        "compatibilita": _s(TAGLIAFUOCO, U + "manicotto-tagliafuoco/"),
    },
    "banda_tagliafuoco": {
        "normativa": _s("EI 180 (EN 1366-3)", U + "banda-tagliafuoco/"),
        "compatibilita": _s(TAGLIAFUOCO, U + "banda-tagliafuoco/"),
    },
    "sacchetto_tagliafuoco": {
        "normativa": _s("EI 180 (EN 1366-3)", U + "sacchetto-tagliafuoco/"),
        "compatibilita": _s(TAGLIAFUOCO, U + "sacchetto-tagliafuoco/"),
    },
    "fonodbam_guaina": {"materiale": _s("polietilene", U + "fonodbam/")},
    "fonecodbam_lastra": {"materiale": _s("polietilene e gomma pesante", U + "fonecodbam/")},
    "vela": {"materiale": _s("ABS", U + "vela-cassetta-bassa-media-posizione/"),
             "dimensioni": _dim(U + "vela-cassetta-bassa-media-posizione/", 445, 400, 135)},
    "multy": {"materiale": _s("ABS", U + "multy-cassetta-bassa-media-posizione/"),
              "dimensioni": _dim(U + "multy-cassetta-bassa-media-posizione/", 415, 360, 135)},
    "multy_alta": {"materiale": _s("ABS", U + "multy-cassetta-alta-posizione/"),
                   "dimensioni": _dim(U + "multy-cassetta-alta-posizione/", 415, 360, 135)},
    "multy_monoblocco": {"materiale": _s("ABS", U + "multy-cassetta-bassa-media-posizione/")},
    "siry": {"materiale": _s("ABS", U + "siry-cassetta-bassa-media-posizione/"),
             "dimensioni": _dim(U + "siry-cassetta-bassa-media-posizione/", 440, 345, 120)},
    "luna": {"materiale": _s("ABS", U + "luna-cassetta-bassa-media-posizione/"),
             "dimensioni": _dim(U + "luna-cassetta-bassa-media-posizione/", 440, 310, 115)},
    "bsilent": {"materiale": _s("PE-HD", U + "bsilent/")},
    "uniqua": {"materiale": _s("PE-HD", U + "uniqua/")},
    "telaio_heavy_wc": {"normativa": _s("EN 33", U + "heavy-telai/")},
    "telaio_comby_wc": {"normativa": _s("EN 33", U + "comby-telai/")},
    "telaio_wfm": {"colore": _s("RAL 5014", U + "wfm-telaio-wc/")},
    "placca_ti": {"dimensioni": _dim(U + "ti-placca-meccanica/", 258, 165, 12),
                  "compatibilita": _s("Bsilent, Andromeda Plus", U + "ti-placca-meccanica/")},
    "placca_flow": {"dimensioni": _dim(U + "flow-placca-meccanica/", 245, 165, 12),
                    "compatibilita": _s("Bsilent", U + "flow-placca-meccanica/")},
    "placca_queen": {"dimensioni": _dim(U + "queen-placca-meccanica/", 245, 165, 25)},
    "placca_wave": {"dimensioni": _dim(U + "wave-placca-elettronica-no-touch/", 264, 171, 4),
                    "tensione": _s("6 V DC", U + "wave-placca-elettronica-no-touch/", 6.0, "V"),
                    "grado_ip": _s("IP54", U + "wave-placca-elettronica-no-touch/", 54.0, "IP"),
                    "compatibilita": _s("Bsilent, Andromeda Plus, cassette di altri produttori",
                                        U + "wave-placca-elettronica-no-touch/")},
    "placca_tess": {"dimensioni": _dim(U + "tess-placca-elettronica-ir/", 264, 171, 2),
                    "tensione": _s("6 V DC", U + "tess-placca-elettronica-ir/", 6.0, "V"),
                    "grado_ip": _s("IP54", U + "tess-placca-elettronica-ir/", 54.0, "IP"),
                    "compatibilita": _s("Bsilent, Andromeda Plus, cassette di altri produttori",
                                        U + "tess-placca-elettronica-ir/")},
    "placca_trix": {"dimensioni": _dim(U + "trix-placca-pneumatica/", 264, 171, 2),
                    "compatibilita": _s("Bsilent, Andromeda Plus", U + "trix-placca-pneumatica/")},
    "placca_blind_acciaio": {"dimensioni": _dim(U + "blind-placca-di-copertura/", 264, 171, 2),
                             "compatibilita": _s("Bsilent, Andromeda Plus", U + "blind-placca-di-copertura/")},
    "placca_blind_abs": {"dimensioni": _dim(U + "blind-placca-di-copertura/", 258, 165, 12),
                         "compatibilita": _s("Bsilent, Andromeda Plus", U + "blind-placca-di-copertura/")},
}


def integra(famiglia, at):
    """Aggiunge i fatti della famiglia SOLO dove la descrizione non ha gia' un valore (la descrizione vince)."""
    for k, v in FATTI.get(famiglia, {}).items():
        if k not in at:
            at[k] = dict(v)
