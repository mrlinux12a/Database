# -*- coding: utf-8 -*-
"""Dati di famiglia di Teco letti sulle pagine HTML del produttore https://www.tecosrl.it/catalogo/<serie> (origine `sito`, con
la pagina come fonte). Letto il 2026-11-23, solo pagine HTML (nessun PDF: schede e capitolati in PDF non aperti); ogni frase
usata e' stata riletta una seconda volta (citazione letterale). www.teco.it ha un certificato di un altro sito: non usato.

Come si collega un codice a una pagina (regola 3 di CLAUDE.md): per GAMMA scritta all'inizio della descrizione (tipo_base:
Fastec, K4.0, K4.1, K4E, K4.2, K4.3, K4CC, K-Bloc CK2/CK3, 164, Ultra, T4, T4E, E100, K2.0/K2.1/K2.2, G2 Punto Arancio,
Firebag, GST), e solo per il prodotto della pagina (i rubinetti, non i rosoni o le placche della stessa serie).

Letto e usato (frasi della pagina):
  Fastec (fastec-store): «Per acqua potabile fredda e calda», norme «KTW-BWGL / ACS / PZH» + bollino WRAS, «Pressione max di
    esercizio della connessione 16 bar» (capitolato: «PN16 (16 bar) – Pressione massima: 50 bar»: 16 bar in tutti e due),
    «+5 °C ÷ +95 °C». Pagina multistrato: titolo «Valsir PEXAL BRASS» (la descrizione scrive «Va Pexal Brass»).
  K4.0 / K4.1: norme «DIN EN 13828 / W570-1 / KTW-BWGL / ACS / PZH», «PN 10 (10 bar)», «+5 °C ÷ +65 °C (90 °C x 60') MAX
    95 °C»; K4.0 «Corpo in ottone». K4.0: connessioni «FASTEC®, Filetto R/Rp EN 10226-1, Eurokonus» (-> «ek» = eurocono).
  K4E, T4E, CK3: stesse norme, «PN 10 (10 bar)», «+5 °C ÷ +95 °C». CK2: «KTW-BWGL», «PN 16 (16 bar)», «+5 °C ÷ +95 °C».
  K4.2: norme, PN10, «corpo in ottone». K4.3: norme, PN10, corpo «Ottone Stampato e sabbiato CW617N», guarnizioni «VMQ»,
    «OR EPDM». K4CC Mono/Duo: norme, PN10, «Temperatura di esercizio +65 °C + (90 °C x60')».
  164: norme, «PN 10 (10 bar)», «+5 °C ÷ +95 °C» (la «Versione PP-R +70 °C» non e' nel catalogo), «Filetto R/Rp EN 10226-1»
    (solo ai rubinetti filettati). Ultra: norme, «PN 10 (10 bar)» («Pressione massima 10 bar» nel capitolato).
  T4: «EN 13547:2013 Series B», «-20 °C ÷ +90 °C», «Filetto R/Rp EN 10226-1», «Finitura cromata-sabbiata» (solo le T4
    filettate «Valvola a sfera intercettazione diritta»).
  E100: «Alimentazione AC 110 - 230V / AC/DC 24V», «50/60 Hz», «Assorbimento in funzione 2,3 W», «… in mantenimento 0,9 W»,
    «-30 °C ÷ 50 °C» (ambiente), «IEC/EN 60730».
  K2.0, K2.1 (e K2.2): «DIN EN 331», «MOP 5 (5 bar)», «-20 °C ÷ +60 °C», gas «(Metano, Butano, Propano)»; K2.0/K2.1 corpo
    «Ottone CW617».
  G2 Punto Arancio: «DIN EN 331», «Ottone CW617N», sedi «PTFE», «MOP 5 (5 bar)», «-20 °C ÷ +60 °C».
  Firebag: «DIN 3586», «MOP 5 (5 bar)», «-20 °C ÷ +80 °C», «Tempo di intervento Firebag® 100 °C - 5K», corpo «Acciaio zincato».
  GST: «Valvola di eccesso di flusso», «DIN 30652-1», «DVGW TRGI 2018», «Pressione esercizio 15 ÷ 100 hPa», «-20 °C ÷ +60 °C»,
    «Filetto R/Rp EN 10226-1»; tabella «VGAS 2,5 m³/h», «VGAS 16 m³/h» («Portata nominale del dispositivo») -> portata dei GST
    «Gas 2,5» / «Gas 16».
Letto e NON usato:
  Ultra «+5 °C ÷ +95 °C» contro il capitolato «Temperatura massima d'esercizio 70 °C»; K4.2 «+5 °C ÷ +95 °C» contro il
  capitolato «+65 °C» (contraddizioni: nessuna temperatura); K4.3 temperature (parte della pagina letta solo riassunta); T4
  pressione per DN (le descrizioni T4 non scrivono il DN); G2 Punto Arancio filetti («R/Rp EN 10226-1» e «G ISO 228-1»: non si sa
  quale ha ciascun codice); K4.1 «Sfera in tecnopolimero» e connessioni (non c'e' Eurokonus, ma il catalogo ha una K4.1 «ek»:
  il nome resta com'e'). Non trovati: «Sefra» (refuso di sfera), «E-ready», «Duplex», «Spst», «Micro 20"», K7, K2.3/K2.4, K164,
  RK, SK, G4, G5, G6, G2 per apparecchi, R2, R4, RTD (pagine non lette o senza dati).
"""
from ..comuni import F

U = "https://www.tecosrl.it/catalogo/%s"
U_MULTISTRATO = U % "fastec-store/raccordi-fastec-per-tubi-multistrato"
NORME_ACQUA = "DIN EN 13828, W570-1, KTW-BWGL, ACS, PZH"


def integra(cod, nome, gamma, at):
    def s(k, v, pagina, num=None, unita=None, sopra=False):
        if sopra or k not in at:
            at[k] = F(v, "sito", num, unita, U % pagina)

    low = nome.lower()
    rubinetto = low.startswith(("rubinetto", "valvola"))
    if gamma == "Fastec" and low.startswith(("raccordo", "tappo", "nipple", "manicotto", "giunto", "barilotto", "diritto",
                                             "gomito")):
        s("fluidi", "acqua potabile fredda e calda", "fastec-store")
        s("normativa", "KTW-BWGL, ACS, PZH, WRAS", "fastec-store")
        s("pressione", "16 bar", "fastec-store", 16.0, "bar")
        s("temperatura", "5÷95 °C", "fastec-store", 95.0, "°C")
    elif gamma in ("K4.0", "K4.1"):
        s("normativa", NORME_ACQUA, gamma.lower().replace(".", "-"))
        s("pn", "PN10", gamma.lower().replace(".", "-"), 10.0, "PN")
        s("temperatura", "5÷65 °C (90 °C per 60'), max 95 °C", gamma.lower().replace(".", "-"), 95.0, "°C")
        if gamma == "K4.0":
            s("materiale", "ottone (corpo)", "k4-0")
    elif gamma in ("K4E", "T4E", "K-Bloc CK3"):
        p = {"K4E": "k4e", "T4E": "t4e", "K-Bloc CK3": "ck-3"}[gamma]
        s("normativa", NORME_ACQUA, p)
        s("pn", "PN10", p, 10.0, "PN")
        s("temperatura", "5÷95 °C", p, 95.0, "°C")
    elif gamma == "K-Bloc CK2":
        s("normativa", "KTW-BWGL", "ck-2")
        s("pn", "PN16", "ck-2", 16.0, "PN")
        s("temperatura", "5÷95 °C", "ck-2", 95.0, "°C")
    elif gamma == "K4.2":
        s("normativa", NORME_ACQUA, "k4-2")
        s("pn", "PN10", "k4-2", 10.0, "PN")
        s("materiale", "ottone (corpo)", "k4-2")
    elif gamma == "K4.3":
        s("normativa", NORME_ACQUA, "k4-3")
        s("pn", "PN10", "k4-3", 10.0, "PN")
        s("materiale", "ottone CW617N (corpo)", "k4-3")
        s("guarnizione", "VMQ, O-ring EPDM", "k4-3")
    elif gamma in ("K4CC Mono", "K4CC Duo"):
        p = "k4cc-" + gamma.split()[1].lower()
        s("normativa", NORME_ACQUA, p)
        s("pn", "PN10", p, 10.0, "PN")
        s("temperatura", "65 °C (90 °C per 60')", p, 65.0, "°C")
    elif gamma in ("164", "164 Multipinza") and rubinetto:
        s("normativa", NORME_ACQUA, "164")
        s("pn", "PN10", "164", 10.0, "PN")
        s("temperatura", "5÷95 °C", "164", 95.0, "°C")
        if gamma == "164":
            s("filettatura", "R/Rp EN 10226-1", "164")
    elif gamma == "Ultra" and rubinetto:
        s("normativa", NORME_ACQUA, "ultra")
        s("pn", "PN10", "ultra", 10.0, "PN")
    elif gamma == "T4" and "valvola a sfera intercettazione" in low:
        s("normativa", "EN 13547:2013 serie B", "t4")
        s("temperatura", "-20÷90 °C", "t4", 90.0, "°C")
        s("filettatura", "R/Rp EN 10226-1", "t4")
        s("finitura", "cromata-sabbiata", "t4")
    elif gamma == "E100" and low.startswith("motore"):
        s("potenza", "2,3 W (in funzione), 0,9 W (mantenimento)", "e100", 2.3, "W")
        s("frequenza", "50/60 Hz", "e100", 50.0, "Hz")
        s("temperatura", "-30÷50 °C (ambiente)", "e100", 50.0, "°C")
        s("normativa", "IEC/EN 60730", "e100")
    elif gamma in ("K2.0", "K2.1", "K2.2"):
        p = gamma.lower().replace(".", "-")
        s("normativa", "DIN EN 331", p)
        s("pressione", "MOP 5 (5 bar)", p, 5.0, "bar")
        s("temperatura", "-20÷60 °C", p, 60.0, "°C")
        s("fluidi", "gas (metano, butano, propano)", p, sopra=True)
        if gamma != "K2.2":
            s("materiale", "ottone CW617 (corpo)", p)
    elif gamma == "G2 Punto Arancio" and rubinetto:
        s("normativa", "DIN EN 331", "g2-punto-arancio")
        s("materiale", "ottone CW617N", "g2-punto-arancio")
        s("guarnizione", "PTFE (sedi)", "g2-punto-arancio")
        s("pressione", "MOP 5 (5 bar)", "g2-punto-arancio", 5.0, "bar")
        s("temperatura", "-20÷60 °C", "g2-punto-arancio", 60.0, "°C")
    elif gamma == "Firebag":
        s("normativa", "DIN 3586", "firebag")
        s("pressione", "MOP 5 (5 bar)", "firebag", 5.0, "bar")
        s("temperatura", "-20÷80 °C", "firebag", 80.0, "°C")
        s("taratura", "intervento a 100 °C", "firebag", 100.0, "°C")
        s("materiale", "acciaio zincato (corpo)", "firebag")
    elif gamma == "GST":
        s("normativa", "DIN 30652-1, DVGW TRGI 2018", "gst")
        s("pressione", "15÷100 hPa", "gst", 0.1, "bar")
        s("temperatura", "-20÷60 °C", "gst", 60.0, "°C")
        s("filettatura", "R/Rp EN 10226-1", "gst")
        for t, v in (("gas 2,5", 2.5), ("gas 16", 16.0)):
            if t in low:
                s("portata", "%s m³/h" % t.split()[1], "gst", v, "m³/h")
    return at
