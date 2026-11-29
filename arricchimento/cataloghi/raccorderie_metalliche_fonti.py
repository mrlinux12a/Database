# -*- coding: utf-8 -*-
"""Dati di FAMIGLIA dalle pagine HTML di www.racmet.com (Raccorderie Metalliche S.p.A.) per il catalogo «Raccorderie
Metalliche». Origine `sito`, fonte = pagina in cui il fatto e' scritto. Testo letto con fonti/scrape_racmet.py
(fonti/racmet_com/pagine.json, 23 pagine, 2026-11-25) e riletto due volte (citazioni letterali qui sotto). Nessun PDF.

NON usato: il catalogo online catalog.racmet.com, che ha le tabelle con i codici articolo (De, L, Z, peso, materiale e O-ring
per codice), perche' il suo robots.txt dice «User-agent: * / Disallow: /». I dati qui sotto valgono quindi per GAMMA (la gamma
viene dalla Serie del CSV e dalla sigla dell'articolo), mai per codice, e solo per i RACCORDI della gamma (non tubi,
attrezzature, O-ring sciolti, benda):

  inoxPRES (316L, acqua)  pagina di sistema: «Sistema di raccordi a pressare in acciaio inossidabile austenitico altolegato
      Cr-Ni-Mo 1.4404 (AISI 316L). Gamma completa di tubi e raccordi dal Ø15 al Ø168mm con O-Ring EPDM nero per acqua potabile,
      certificati PN16.»  inoxpres-acciaio-inox: «L'O-Ring ha un range di utilizzo da -20/+120 °C e con pressione massima di
      16bar»; «camera toroidale a 'profilo M'».   -> guarnizione «O-ring EPDM nero», fluidi «acqua potabile», temperatura
      «-20÷120 °C», pressione «16 bar», compatibilita' «attrezzature a profilo M».
  inoxPRES UNIKO (316L) e UNIKO 304L: «L'O-Ring ha un range di utilizzo da -20/+120 °C e con pressione massima di 16bar»; «La
      gamma con profilo UNIKO ha il grande vantaggio di poter essere pressata sia con attrezzature a profilo M che V» (sulla
      pagina «pro lo»: legatura persa). Il colore/mescola dell'O-ring NON e' scritto -> nessuna guarnizione.
  inoxPRES 304L: «-20/+120 °C … 16bar», profilo M; O-ring non descritto.
  inoxPRES GAS: «per tutte le applicazioni di gas naturale, Gpl e idrogeno», «O-Ring HNBR giallo»; temperatura e pressione
      NON scritte.   inoxPRES STEAM: «O-Ring bianco» (mescola non detta), «Impianti di vapore saturo».
  inoxPRES HT: «O-Ring FKM verde»; «ideali per il trasporto di ossigeno industriale, ozono e olio/gasolio»; temperatura non
      scritta.
  steelPRES: «I raccordi sono realizzati in acciaio E195 non legato a cui e' applicato galvanicamente uno strato di zinco»;
      pagina di sistema «acciaio non legato E195 … con O-Ring EPDM nero, certificati PN16»; «-20/+120 °C … 16bar»; profilo M.
  aesPRES (rame): «-20/+120 °C … 16bar», profilo M; pagina di sistema «con O-Ring EPDM nero». Materiale «Rame Cu-DHP 99.9
      /Bronzo CuSn5Zn5Pb2»: rame O bronzo secondo il pezzo -> NON usato (il materiale resta quello della descrizione).
  aesPRES GAS e aesPRES UNIKO GAS: «L'O-Ring giallo ha un range di utilizzo da -20/+70°C e con pressione massima di 5bar
      PN5/GT1»; mescola HNBR; GAS «applicazioni di gas naturali», UNIKO GAS «gas metano, GPL e idrogeno».
  aesPRES UNIKO (acqua): profilo UNIKO; O-ring, temperatura e pressione non scritti.
  marinePRES: «O-Ring verde in FKM … range di utilizzo -20/+220°C e pressione massima di 16bar»; «Cupronichel 90/10».
  Raccordi FILETTATI inox (Serie «Raccorderia Filettata» e «… Iso 4144»): «Gamma completa di raccordi filettati in AISI 304 –
      3016 [sic] conformi alla norma EN10226-1 (ISO 7/1 ed ISO 228)»; «Di classe 150psi, il range di temperatura va da
      -20/+200°C». -> filettatura, pressione «classe 150 psi», temperatura.
  Raccordi A SALDARE inox: «Curve, Riduzioni concentriche, Fondelli e Tee con estremita' a saldare di testa, disponibili in
      AISI 304L e 316L, in 2 e 3 mm di spessore. Conformi alla norma EN10253-3 (DIN2605)» -> normativa (e conferma che lo
      «Sp.2» delle descrizioni e' in mm).
  Flange inox: «Flange Piane, a Collarino e Cieche, 'forgiate' in AISI 304 – AISI 316 conformi alla norma EN 1092-1»; «Flange
      Piane … 'microfuse' in AISI 304 conformi alla norma UNI 2277/2278» (Serie «Flange Microfuse»). La flangia LIBERA
      (423, «Din2642») non e' tra queste: niente.
  Acciaio al carbonio: «Raccordi Filettati conformi alla norma ISO 7/1 e d ISO 228 nella versione nera e zincata»; «Flange
      forgiate Piane, a Collarino, Filettate e Cieche conformi alla norma EN 1092-1». Le flange che scrivono una norma UNI
      (Uni6091, Uni2253) tengono quella della descrizione (niente EN 1092-1: potrebbe essere una contraddizione).
  Tappi e riduzioni per radiatori: «Tappi e riduzioni in acciaio per radiatori in acciaio, ghisa ed alluminio verniciati
      bianchi RAL 9010» -> materiale «acciaio» (non per quelli in ottone cromato) e colore «bianco RAL 9010» dove la
      descrizione dice «bianco».
Non usati: certificazioni (la pagina elenca enti e Paesi, non una norma per codice), applicazioni generiche («riscaldamento,
raffrescamento, aria compressa»), collari PratiKO (DIN 4109: non si sa quali codici sono PratiKO).
"""
import re

from ..comuni import F

B = "https://www.racmet.com/it-it/"
U = {k: B + v for k, v in {
    "sistema": "sistemi-di-raccordi-a-pressare-v1.aspx", "inox": "inoxpres-acciaio-inox.aspx",
    "uniko": "inoxpres-uniko-2.aspx", "304": "inoxpres-304l.aspx", "uniko304": "inoxpres-uniko-304l.aspx",
    "ht": "inoxpres-ht.aspx", "gas": "inoxpres-gas.aspx", "steam": "inoxpres-steam.aspx",
    "steel": "steelpres-acciaio-carbonio.aspx", "aes": "aes-pres.aspx", "aesgas": "aes-pres-gas.aspx",
    "aesuniko": "aespres-uniko-v1.aspx", "aesunikogas": "aespres-uniko-gas.aspx", "marine": "marine-pres.aspx",
    "inoxfil": "raccordi-in-acciaio-inossidabile.aspx", "carbonio": "raccordi-in-acciaio-al-carbonio.aspx",
    "radiatori": "tappi-ed-accessori.aspx"}.items()}

T120 = ("-20÷120 °C", -20.0)
P16 = ("16 bar", 16.0)
PROFILO_M = "attrezzature a profilo M"
PROFILO_MV = "attrezzature a profilo M e V"


def _metti(at, chiave, valore, fonte, num=None, unita=None):
    if chiave not in at:
        at[chiave] = F(valore, "sito", num, unita, fonte)


def _temp(at, t, fonte):
    _metti(at, "temperatura", t[0], fonte, t[1], "°C")


def _press(at, p, fonte):
    if "pn" in at:          # raccordo flangiato: la pressione e' quella della flangia (PN della descrizione)
        return
    _metti(at, "pressione", p[0], fonte, p[1], "bar")


def integra(cod, at, gamma, variante, serie, raccordo, nome):
    """gamma: «Inoxpres», «Inoxpres Uniko», «Steelpres», «Aespres», «Aespres Uniko», «Marinepres» o None;
    variante: sigle dell'articolo in minuscolo (g, gu, st, ht, unw, nw, u, cn, …); raccordo: True se e' un raccordo della gamma;
    nome: nomeV1 in minuscolo."""
    v = set(variante)
    s = serie.lower()
    if nome.startswith("tubo ø"):     # «raccordi e tubi … in qualita' E195 (raccordi) e UNI EN 10305-3 (tubi)»; marinePRES
        if gamma == "Steelpres":      # «raccordi e tubi … CuNi10Fe1.6Mn secondo la norma DIN86019»: solo i tubi
            _metti(at, "normativa", "UNI EN 10305-3", U["steel"])
        elif gamma == "Marinepres":
            _metti(at, "normativa", "DIN 86019", U["marine"])
    if gamma and raccordo:
        gas = "gas" in s or v & {"g", "gu", "ig"}
        if gamma.startswith("Inoxpres"):
            uniko = gamma == "Inoxpres Uniko" or v & {"u", "unw"}
            if "steam" in s or "st" in v:
                _metti(at, "guarnizione", "O-ring bianco", U["steam"])
                _metti(at, "compatibilita", PROFILO_M, U["steam"])
            elif "ht free" in s or "ht" in v:
                _metti(at, "guarnizione", "O-ring FKM verde", U["ht"])
                _metti(at, "fluidi", "ossigeno industriale, ozono, olio/gasolio", U["ht"])
                _metti(at, "compatibilita", PROFILO_M, U["ht"])
            elif gas:
                _metti(at, "guarnizione", "O-ring HNBR giallo", U["gas"])
                _metti(at, "compatibilita", PROFILO_MV if uniko else PROFILO_M, U["uniko" if uniko else "gas"])
            elif uniko:
                f = U["uniko304"] if ("304" in s or "unw" in v) else U["uniko"]
                _temp(at, T120, f)
                _press(at, P16, f)
                _metti(at, "compatibilita", PROFILO_MV, f)
            elif "304l" in s or "nw" in v:
                _temp(at, T120, U["304"])
                _press(at, P16, U["304"])
                _metti(at, "compatibilita", PROFILO_M, U["304"])
            elif "aisi 316l" in nome:
                _metti(at, "guarnizione", "O-ring EPDM nero", U["sistema"])
                _metti(at, "fluidi", "acqua potabile", U["sistema"])
                _temp(at, T120, U["inox"])
                _press(at, P16, U["inox"])
                _metti(at, "compatibilita", PROFILO_M, U["inox"])
        elif gamma == "Steelpres":
            _metti(at, "materiale", "acciaio al carbonio E195", U["steel"])
            _metti(at, "finitura", "zincato", U["steel"])
            _metti(at, "guarnizione", "O-ring EPDM nero", U["sistema"])
            _temp(at, T120, U["steel"])
            _press(at, P16, U["steel"])
            _metti(at, "compatibilita", PROFILO_M, U["steel"])
        elif gamma.startswith("Aespres"):
            uniko = gamma == "Aespres Uniko"
            if gas and uniko:
                _metti(at, "guarnizione", "O-ring HNBR giallo", U["aesunikogas"])
                _temp(at, ("-20÷70 °C", -20.0), U["aesunikogas"])
                _press(at, ("5 bar (PN5/GT1)", 5.0), U["aesunikogas"])
                _metti(at, "compatibilita", PROFILO_MV, U["aesunikogas"])
            elif gas:
                _metti(at, "guarnizione", "O-ring HNBR giallo", U["aesgas"])
                _temp(at, ("-20÷70 °C", -20.0), U["aesgas"])
                _press(at, ("5 bar (PN5/GT1)", 5.0), U["aesgas"])
                _metti(at, "compatibilita", PROFILO_M, U["aesgas"])
            elif uniko:
                _metti(at, "compatibilita", PROFILO_MV, U["aesuniko"])
            else:
                _metti(at, "guarnizione", "O-ring EPDM nero", U["sistema"])
                _temp(at, T120, U["aes"])
                _press(at, P16, U["aes"])
                _metti(at, "compatibilita", PROFILO_M, U["aes"])
        elif gamma == "Marinepres":
            _metti(at, "guarnizione", "O-ring FKM verde", U["marine"])
            _temp(at, ("-20÷220 °C", -20.0), U["marine"])
            _press(at, P16, U["marine"])
            _metti(at, "compatibilita", PROFILO_M, U["marine"])
        return at

    # --- raccordi filettati e a saldare, flange, accessori per radiatori ------------------------------------------------
    if s.startswith(("050 raccorderia filettata a 30", "055 raccorderia filettata iso 4144")):
        _metti(at, "filettatura", "EN 10226-1 (ISO 7/1, ISO 228)", U["inoxfil"])
        _metti(at, "temperatura", "-20÷200 °C", U["inoxfil"], -20.0, "°C")
        _metti(at, "pressione", "classe 150 psi", U["inoxfil"])
    elif s.startswith(("005 raccordi saldare curve inox", "010 raccordi saldare riduzioni conc", "015 raccordi saldare tee",
                       "020 raccordi saldare fondelli")):
        _metti(at, "normativa", "EN 10253-3 (DIN 2605)", U["inoxfil"])
    elif s.startswith("025 flange inox") and re.search(r"^flangia (piana|a collarino|cieca)", nome) and not cod.startswith("441") \
            and "normativa" not in at and "en1092" not in nome:
        _metti(at, "normativa", "EN 1092-1", U["inoxfil"])
    elif s.startswith("035 flange microfuse") and nome.startswith("flangia piana"):
        _metti(at, "normativa", "UNI 2277/2278", U["inoxfil"])
    elif s.startswith(("005 raccorderia filettata manicotti", "010 raccorderia filettata tronchetti",
                       "020 raccorderia filettata barilotti", "030 raccorderia nera e zincata")):
        _metti(at, "filettatura", "ISO 7/1, ISO 228", U["carbonio"])
    elif s.startswith("090 guarnizioni e flange") and re.search(r"^flangia (piana|a collarino|filettata|cieca)", nome):
        _metti(at, "materiale", "acciaio al carbonio", U["carbonio"])      # «Flange forgiate … in acciaio al carbonio»
        if "normativa" not in at:
            _metti(at, "normativa", "EN 1092-1", U["carbonio"])
    elif s.startswith("005 tappi e nippli radiatore") and re.search(r"^(tappo|riduzione)\b", nome) and "ottone" not in nome:
        _metti(at, "materiale", "acciaio", U["radiatori"])
        if at.get("colore", {}).get("valore") == "bianco":
            at["colore"] = F("bianco RAL 9010", "sito", fonte=U["radiatori"])
    return at
