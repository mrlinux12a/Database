# -*- coding: utf-8 -*-
"""Catalogo "Lira SPA" (sifoni, pilette, prolunghe, raccordi e ricambi per scarichi di lavelli, lavabi, bidet e lavatrici;
valvole di aerazione Durgo e antigorgoglio Glu-glu Stop). 247 articoli.

Le descrizioni sono brevi, piene di abbreviazioni e spesso TRONCATE a 40-50 caratteri («Uscita P», «(gold Li», «Bia»), con
pollici scritti in quattro modi (11/2, 1""1/2, 1-1/2, 1.1/2): per questo il nomeV1 e' scritto codice per codice nella
tabella NOMI, solo con il testo della descrizione (abbreviazioni sciolte, refusi corretti), e gli attributi si leggono
dal nome con poche regole (origine `descrizione`). Le parole tolte dal nome: il marchio «Lira» (e' il catalogo), il codice
ripetuto in testa («A.1115.1 Sif…», «8.028402 Guarnizione…», «A827426 Lira…»), i nomi inglesi troncati tra parentesi
(«(gold Li», «(anthr», «(iron Brigh»: ripetono il colore gia' scritto in italiano).

Come si legge la descrizione:
  Spazio 1/2/3, Spazio 1/35, 2/35, 2/S, New Spazio 2, Spazio 2 New Silenzio, Spazio 1NT Evolution, Spazio 2 NT, Spazio Bagno
  (NT, NT Flexa, Flex), Spazio NT Clima, 1511, 1533, Basket (Mini, 2), Salterello (2), Gattinara, Jolly, Pratica, Durgo
  (Plus), Glu-glu Stop                              -> tipo_base (gamma), in fondo al nomeV1, tolta dal nomeV2
  Tp / T.p. / tr. pieno / troppo pieno              -> troppopieno; «C/tp» con, «S/tp» senza; «Rett.» rettangolare
  Tpr / Tpt                                         -> troppopieno rettangolare / tondo (come le sorelle «Tp Rett.»,
                                                       «Tp Tondo»: scritto nelle AMBIGUE)
  D.40, Dm40, Dn40, D40, d.40                       -> Ø40 (diametro dell'uscita / del tubo)  -> diametro
  «Uscita Pp 40», «Tubo Ottone 32» (numero senza D.) -> Ø come le sorelle che scrivono «D.40» (scritto nelle AMBIGUE)
  F1½", 11/2, 1""1/2, 1-1/2, 1.1/2f                  -> Ø1.1/2"F  -> attacco (pollici) + maschio_femmina
  Bco/Bca/Bia/B.c?/Bianc O, gr./Griio, Nera, Arancio -> colore (B.c e Bn restano nel nome: non sicuri)
  Metal./Metallizzato, Cromo, PVD lucido/satinato…   -> finitura (Bronzo, Oro Lira, Oro 24k, Antracite, Nero, Rame,
                                                       English Bronze, Satin Nickel, Cromo Bright, ±PVD)
  Pp / Polipropilene / Abs / Pvc / Ottone / Inox / Aisi 304 / Gomma / Moplen  -> materiale, solo quando e' il materiale
                                                       dell'articolo (non «sifone con tubo in ottone»: e' il tubo)
  x / X / P/ / per                                   -> per (compatibilita' quando dice a che cosa va: lavello, lavabo,
                                                       piletta Basket, sifone Spazio Bagno…)
Dati del sito lira.com codice per codice (Ø, attacco, colore, EN 274, foro Ø90, ABS dei Durgo): `lira_spa_fonti.py`,
che spiega anche le troncature sciolte con il sito («A/acid» = antiacido, «Per Lav» = lavello, «Basket 2» = uscita 2") e le
contraddizioni lasciate fuori (viti per Basket, Glu-glu Stop 40-50, Spazio 2 «40-50»).
Il tipo di prodotto non scritto viene dalla Linea del CSV quando la descrizione comincia con la gamma: «Spazio2 Bianco…»
(Linea «Sifoni Spazio Per Lavelli») -> «Sifone …»; «Basket Universale…» (Linea «Pilette Universali», e «Piletta Basket»
nelle sorelle) -> «Piletta universale …»; «Jolly Curva…» (Linea «Prolunga», «Prolunga Jolly Curva» nelle sorelle);
«Valvola Durgo D.32» (Linea «Valvole Di Aerazione», «Valvola Di Aerazione … Durgo» nella sorella).
Lasciati nel nome (AMBIGUE): «1 gas» (1" o 1.1/4"?), «F1» / «F1/1» troncati, il «40» dopo la gamma (Spazio 2 New Silenzio
40: Ø o versione?), misure senza unita' (L230, 40x230, 40-250, H55, 6x100, foro 60, flangia 70), «(20)», «Str», «B»,
«Bn», «B.c», «Met», «Or», «A/acid», «dist.», «cond./att.».
"""
import re

from ..comuni import F, it, numero
from . import lira_spa_fonti

# (codice fornitore, nomeV1, extra)  extra: tb = gamma (tipo_base), mat = materiale, fin = finitura, comp = compatibilita',
#   d = Ø quando non e' scritto «Ø…» davanti, l / h = lunghezza / altezza in mm, dim = dimensioni, sp = spessore, vie,
#   ds = Ø o unita' presi dalle sorelle (-> AMBIGUE), amb = frasi di ambiguita' del singolo articolo
VITI = ("Contraddizione: il sito (1945 Basket, «Viti») da' per %s la misura «%s», il catalogo «%s»: nessun valore, "
        "lasciato nel nome")
NOMI = [
    # --- 001 Sifoni Spazio per lavelli ------------------------------------------------------------------------------
    ("9.1273.04", "Sifone con tubo in ottone Ø40 bianco, Spazio 3", {"tb": "Spazio 3"}),
    ("9.1275.02", "Sifone, Spazio 2", {"tb": "Spazio 2"}),
    ("9.1275.03", "Sifone con tubo in ottone Ø40 metallizzato, Spazio 2", {"tb": "Spazio 2"}),
    ("9.1275.07", "Sifone 1 gas bianco, uscita PP Ø40-50, Spazio 2", {"tb": "Spazio 2", "gas": 1, "nod": 1, "amb": ["«Uscita Pp 40-50» nel catalogo, «Polypropylene Ø50» nella tabella del sito: Ø non inserito, lasciato nel nome"]}),
    ("9.1275.09", "Sifone 40 per due vasche F1 uscita, Spazio 2/35", {"tb": "Spazio 2/35", "n40": 1, "f1": "F1"}),
    ("9.1275.17", "Sifone 1 gas bianco, uscita PP Ø40-50, Spazio 2 New", {"tb": "Spazio 2 New", "gas": 1, "nod": 1, "amb": ["«Uscita Pp 40-50» nel catalogo, «Polypropylene Ø50» nella tabella del sito: Ø non inserito, lasciato nel nome"]}),
    ("9.1275.18", "Sifone con tubo PP Ø40 12 cm bianco, Spazio 2", {"tb": "Spazio 2"}),
    ("9.1275.19", "Sifone con tubo PP Ø40 12 cm metallizzato, Spazio 2", {"tb": "Spazio 2"}),
    ("9.1275.30", "Sifone bianco, uscita a pavimento Ø40, Spazio 2/S",
     {"tb": "Spazio 2/S", "amb": ["Descrizione troncata «Uscita A Pavimento 40-»: preso Ø40, il resto non si legge"]}),
    ("9.1275.50", "Sifone, Spazio 2 New", {"tb": "Spazio 2 New"}),
    ("9.1275.52", "Sifone per lavello a 2 vasche in polipropilene Ø40, Spazio 2 New/35",
     {"tb": "Spazio 2 New/35", "mat": "polipropilene", "comp": "lavello a 2 vasche"}),
    ("9.1275.68", "Sifone con tubo PP Ø40 12 cm bianco, Spazio 2 New", {"tb": "Spazio 2 New"}),
    ("9.1275.B17", "Sifone 40, uscita PP Ø40 bianco, Spazio 2 New/35", {"tb": "Spazio 2 New/35", "ds": "40", "n40": 1}),
    ("9.1275.S30", 'Sifone 40 Ø1.1/2"F, uscita PP Ø40 bianco, Spazio 2 New Silenzio',
     {"tb": "Spazio 2 New Silenzio", "ds": "40", "n40": 1}),
    ("9.1275.S31", 'Sifone 40 Ø1.1/2"F, uscita PP Ø40 metallizzato, Spazio 2 New Silenzio',
     {"tb": "Spazio 2 New Silenzio", "ds": "40", "n40": 1}),
    ("9.1279.06", "Sifone, Spazio 1", {"tb": "Spazio 1"}),
    ("9.1279.07", "Sifone con tubo in ottone Ø40 metallizzato, Spazio 1", {"tb": "Spazio 1"}),
    ("9.1279.09", "Sifone con curva PP Ø40 bianco, Spazio 1/35", {"tb": "Spazio 1/35"}),
    ("9.1279.18", "Sifone in polipropilene Ø40 bianco, Spazio 1", {"tb": "Spazio 1", "mat": "polipropilene"}),
    ("9.1279.19", "Sifone con tubo PP Ø40 12 cm metallizzato, Spazio 1", {"tb": "Spazio 1"}),
    ("9.1279.85", "Sifone Ø40-50 bianco, Spazio 1/35", {"tb": "Spazio 1/35"}),
    ("9.1279.B21", "Sifone 40 per una vasca F1 uscita P, Spazio 1/35", {"tb": "Spazio 1/35", "n40": 1, "f1": "F1"}),
    ("9.1279.B22", "Sifone 40 per una vasca F1 uscita P, Spazio 1/35", {"tb": "Spazio 1/35", "n40": 1, "f1": "F1"}),
    ("9.1279.S30", 'Sifone 40 Ø1.1/2"F, uscita PP Ø40 bianco, Spazio 1 Silenzio',
     {"tb": "Spazio 1 Silenzio", "ds": "40", "n40": 1}),
    ("9.1279.S31", 'Sifone 40 Ø1.1/2"F, uscita PP Ø40 metallizzato, Spazio 1 Silenzio',
     {"tb": "Spazio 1 Silenzio", "ds": "40", "n40": 1}),
    ("A.1115.35", "Sifone", {}),
    # --- 010 Sifoni Spazio NT ----------------------------------------------------------------------------------------
    ("9.1285.01", "Sifone ispezionabile per lavello a 2 vasche Ø40, Spazio 2 NT",
     {"tb": "Spazio 2 NT", "comp": "lavello a 2 vasche"}),
    ("9.1285.02", "Sifone metallizzato (20), Spazio 2 NT",
     {"tb": "Spazio 2 NT", "amb": ["«(20)» non spiegato (pezzi per confezione?): lasciato nel nome, nessun attributo"]}),
    ("9.1285.30", "Sifone 40 per due vasche F1, uscita PP 4, Spazio 2 NT",
     {"tb": "Spazio 2 NT", "n40": 1, "f1": "F1",
      "amb": ["Descrizione troncata «Uscita Pp 4»: nessun Ø dell'uscita, lasciato nel nome"]}),
    ("9.1290.01", "Sifone per lavello bianco, Spazio 1 NT Evolution", {"tb": "Spazio 1 NT Evolution", "comp": "lavello"}),
    ("9.1290.02", "Sifone per lavello grigio, Spazio 1 NT Evolution", {"tb": "Spazio 1 NT Evolution", "comp": "lavello"}),
    ("9.1290.09", "Sifone per lavello nero, Spazio 1 NT Evolution", {"tb": "Spazio 1 NT Evolution", "comp": "lavello"}),
    ("9.1290.13", "Sifone bianco 40 + Basket Mini, Spazio 1 NT Evolution", {"tb": "Spazio 1 NT Evolution", "n40": 1}),
    # --- 030 Sifoni Spazio Bagno per lavabi ---------------------------------------------------------------------------
    ("A.0011.01", 'Sifone a bottiglia Ø1"-1.1/4", Spazio Bagno', {"tb": "Spazio Bagno"}),
    ("A.1115.01", "Sifone, Spazio Bagno", {"tb": "Spazio Bagno"}),
    ("A.1115.02", 'Sifone Ø1"-1.1/4", uscita Ø32-40 con/8 e, Spazio Bagno',
     {"tb": "Spazio Bagno", "amb": ["«D.3240» letto Ø32-40 come la sorella A.1115.12 / A.8274.04 (uscita 32-40)",
                                    "Descrizione troncata «Con/8 E»: lasciato nel nome"]}),
    ("A.1115.12", 'Sifone Ø1"-1.1/4", uscita Ø32-40 metallizzato, Spazio Bagno',
     {"tb": "Spazio Bagno", "amb": ["«D.3240» letto Ø32-40 come A.8274.04 (uscita 32-40)"]}),
    ("A.1115.32", 'Sifone disassato Ø1"-1.1/4", Spazio Bagno', {"tb": "Spazio Bagno"}),
    ("A.1115.68", "Sifone con uscita UK 34 metallizzato, Spazio Bagno",
     {"tb": "Spazio Bagno", "amb": ["«Uscita UK 34»: 34 senza unita' (Ø?), lasciato nel nome"]}),
    ("A.1115.69", "Sifone per doppio lavabo Ø32/40 bianco, Spazio Bagno", {"tb": "Spazio Bagno", "comp": "doppio lavabo"}),
    ("A.1115.76", 'Sifone doppio Ø1"-1.1/4", uscita Ø32-40 grigio, Spazio Bagno',
     {"tb": "Spazio Bagno", "amb": ["«gr.» letto grigio (come «Griio» di A.8274.16)"]}),
    ("A.1115.83", "Sifone 32 per lavabo F1/1 uscita, Spazio Bagno",
     {"tb": "Spazio Bagno", "comp": "lavabo",
      "amb": ["«32» dopo la gamma senza Ø/unita' e «F1/1 Uscita» troncato: lasciati nel nome; attacco 1\"/1¼\" e uscita "
              "Ø32-Ø40 presi dalla tabella Spazio Bagno del sito"]}),
    ("A.3200.01", "Piletta bagno bassa con tappo a fungo", {}),
    ("A.3200.03", "Kit sifone Spazio Bagno + piletta bassa", {"tb": "Spazio Bagno"}),
    ("A.8115.01", "Sifone bianco a flusso avviato, Spazio Bagno", {"tb": "Spazio Bagno"}),
    ("A.8213.01", "Sifone S 1 gas Flex Floor Exit Ø32-40", {"gas": 1, "ds": "32-40"}),
    ("A.8213.04", "Sifone S 1 gas Flex Floor Exit Ø32-40 + L Bask Cro",
     {"gas": 1, "ds": "32-40", "amb": ["Descrizione troncata «+ L Bask Cro» (Basket cromo?): lasciato nel nome"]}),
    ("A.8213.06", "Sifone S 1 gas doppio Flex Floor Exit Ø32", {"gas": 1, "ds": "32"}),
    ("A.8274.01", "Sifone ispezionabile, Spazio Bagno NT", {"tb": "Spazio Bagno NT"}),
    ("A.8274.04", "Sifone con uscita Ø32-40 B + Basket bagno bassa, Spazio Bagno NT",
     {"tb": "Spazio Bagno NT", "ds": "32-40", "amb": ["«B» prima di «+bsk» (bianco?): lasciato nel nome, nessun colore"]}),
    ("A.8274.16", 'Sifone Ø1"-1.1/4" gas, Ø32-40 grigio, Spazio Bagno NT', {"tb": "Spazio Bagno NT"}),
    ("A.8274.26", 'Sifone Ø1"-1.1/4", Dn2-40 nero, Spazio Bagno NT',
     {"tb": "Spazio Bagno NT", "amb": ["«Dn2-40» (32-40 con un refuso?) lasciato nel nome; Ø32-40 preso dalla tabella "
                                       "Spazio Bagno NT del sito"]}),
    # --- 050 Sifoni Spazio NT Clima ----------------------------------------------------------------------------------
    ("A.8500.01", "Sifone per lavatrice bianco, Spazio NT Clima", {"tb": "Spazio NT Clima", "comp": "lavatrice"}),
    # --- 100 Sifoni per lavabi e bidet --------------------------------------------------------------------------------
    ("1511.001", "Sifone con tubo in ottone Ø32 bianco, modello 1511", {"tb": "modello 1511", "ds": "32"}),
    ("1511.009", "Sifone con tubo PP Ø32 bianco, modello 1511", {"tb": "modello 1511", "ds": "32"}),
    ("1511.013", "Sifone a bottiglia Ø32 bianco, piletta 45x63 tappo M", {"ds": "32",
     "amb": ["Descrizione troncata «Tappo M»: lasciato nel nome"]}),
    ("1533.002", "Sifone 1 con tubo in ottone Ø32 bianco, modello 1533", {"tb": "modello 1533", "ds": "32", "uno": 1}),
    ("1533.003", "Sifone 1 con tubo in ottone Ø32 bianco, modello 1533", {"tb": "modello 1533", "ds": "32", "uno": 1}),
    ("1533.009", "Sifone 1 bianco, modello 1533/41", {"tb": "modello 1533/41", "uno": 1}),
    ("1533.014", "Sifone 1 Str bianco, modello 1533",
     {"tb": "modello 1533", "uno": 1, "amb": ["«Str» non spiegato: lasciato nel nome"]}),
    ("1533.041", "Sifone con raccordo lungo 002644 1 tubo PP, modello 1533/L", {"tb": "modello 1533/L", "uno": 1}),
    ("1533.043", "Sifone 1 con tubo PP Ø32 bianco, modello 1533", {"tb": "modello 1533", "ds": "32", "uno": 1}),
    ("1533.044", "Sifone a bottiglia 32 per lavabo F1, uscita PP", {"comp": "lavabo", "f1": "F1",
     "amb": ["«32» senza Ø/unita': lasciato nel nome"]}),
    ("1643.001", 'Sifone per lavabo/bidet Ø1"-1.1/4"x32/40', {"comp": "lavabo/bidet", "d": "32/40"}),
    ("1643.019", "Sifone per bidet eccentrico, giunto fisso, bianco", {"comp": "bidet"}),
    # --- 120 Sifoni per lavabo disabili -------------------------------------------------------------------------------
    ("9.6205.06", 'Sifone per disabili Ø1.1/4"-1.1/2"x40 senza piletta, Spazio 1', {"tb": "Spazio 1", "d": "40"}),
    ("9.6205.07", "Scarico per lavabo disabili, uscita Ø40, non tappabile", {"comp": "lavabo disabili", "ds": "40"}),
    ("A.1115.36", "Sifone, soluzione per lavabo disabili, Spazio Bagno Flex",
     {"tb": "Spazio Bagno Flex"}),
    ("A.3200.28", "Piletta bagno bassa con tappo a fungo tappabile, CP Spa",
     {"amb": ["Descrizione troncata «Cp Spa» (per Spazio Bagno?): lasciato nel nome"]}),
    ("A.3200.33", "Piletta bagno bassa con griglia 70, CP Spazio Bagno Fl",
     {"amb": ["«Griglia 70» senza unita' e «Cp Spazio Bagno Fl» troncato: lasciati nel nome"]}),
    ("A.8274.50", "Sifone con tubo flex bianco, Spazio Bagno NT Flexa", {"tb": "Spazio Bagno NT Flexa"}),
    ("A.8274.51", "Sifone con Basket bagno bassa e tubo, Spazio Bagno NT Flexa", {"tb": "Spazio Bagno NT Flexa"}),
    ("A.8274.53", "Sifone con tubo flex Ø40 bianco, Spazio Bagno NT Flexa", {"tb": "Spazio Bagno NT Flexa", "ds": "40"}),
    ("A.8274.92", "Sifone, soluzione per vasca doppia, bianco, Spazio Bagno NT",
     {"tb": "Spazio Bagno NT"}),
    # --- 130 Pilette universali ---------------------------------------------------------------------------------------
    ("1711.008", "Piletta 1 via con troppopieno", {}),
    ("1712.000", "Piletta con troppopieno rettangolare e griglia estraibile per lavello inox", {"comp": "lavello inox"}),
    ("1745.009", "Piletta universale con troppopieno rettangolare, bronzo lucido PVD, box, Basket",
     {"tb": "Basket", "fin": "bronzo lucido PVD"}),
    ("1745.029", "Piletta universale con troppopieno rettangolare in AISI 304 satinato B, Basket",
     {"tb": "Basket", "mat": "AISI 304", "fin": "satinato",
      "amb": ["Descrizione troncata «Satin B» (box?): lasciato nel nome"]}),
    ("1745.040", 'Piletta Ø1.1/2" con troppopieno rettangolare, Basket', {"tb": "Basket", "poll": 1}),
    ("1745.049", "Piletta universale con troppopieno rettangolare, oro Lira lucido, Basket",
     {"tb": "Basket", "fin": "oro Lira lucido"}),
    ("1745.050", "Piletta universale con troppopieno rettangolare, oro Lira satinato PVD, box, Basket",
     {"tb": "Basket", "fin": "oro Lira satinato PVD"}),
    ("1745.067", "Piletta universale con troppopieno rettangolare, oro Lira perlato sabbiato, Basket",
     {"tb": "Basket", "fin": "oro Lira perlato sabbiato"}),
    ("1745.077", "Piletta universale con troppopieno rettangolare, bronzo perlato sabbiato, Basket",
     {"tb": "Basket", "fin": "bronzo perlato sabbiato"}),
    ("1745.079", "Piletta universale con troppopieno rettangolare, bronzo satinato PVD, Basket",
     {"tb": "Basket", "fin": "bronzo satinato PVD", "tpr": "Tpr"}),
    ("1745.080", 'Piletta Ø1.1/2" con troppopieno tondo, Basket', {"tb": "Basket", "poll": 1}),
    ("1745.080.CB", "Piletta universale con troppopieno tondo, cromo bright PVD, box, Basket",
     {"tb": "Basket", "fin": "cromo bright PVD"}),
    ("1745.081", "Piletta universale con troppopieno tondo, oro Lira lucido PVD, box, Basket",
     {"tb": "Basket", "fin": "oro Lira lucido PVD"}),
    ("1745.131", "Piletta universale con troppopieno rettangolare, oro 24k satinato, Basket",
     {"tb": "Basket", "fin": "oro 24k satinato"}),
    ("1745.204", "Piletta universale con troppopieno per lavello, oro spazzolato, Basket",
     {"tb": "Basket", "fin": "oro spazzolato", "comp": "lavello"}),
    ("1745.370", "Piletta universale con troppopieno tondo, antracite lucido, Basket",
     {"tb": "Basket", "fin": "antracite lucido"}),
    ("1745.371", "Piletta universale con troppopieno rettangolare, antracite satinato, Basket",
     {"tb": "Basket", "fin": "antracite satinato"}),
    ("1745.372", "Piletta universale con troppopieno tondo, antracite satinato, Basket",
     {"tb": "Basket", "fin": "antracite satinato"}),
    ("1745.440", "Piletta universale bassa salvaspazio con troppopieno rettangolare, Basket", {"tb": "Basket"}),
    ("1745.440.WGS", "Piletta universale salvaspazio con troppopieno rettangolare, uscita curva 1, Basket",
     {"tb": "Basket", "tpr": "Tpr", "amb": ["Descrizione troncata «Uscita Curva 1»: lasciato nel nome"]}),
    ("1745.480", "Piletta universale salvaspazio con troppopieno, Basket", {"tb": "Basket"}),
    ("1745.480.CB", "Piletta universale bassa con troppopieno tondo, cromo bright PVD, Basket",
     {"tb": "Basket", "fin": "cromo bright PVD", "tpr": "Tpt"}),
    ("1745.673", "Piletta universale con troppopieno rettangolare, nero satinato PVD, Basket",
     {"tb": "Basket", "fin": "nero satinato PVD"}),
    ("1745.727", "Piletta universale con troppopieno tondo, nero satinato PVD, Basket",
     {"tb": "Basket", "fin": "nero satinato PVD"}),
    ("1745.840", "Piletta universale con troppopieno rettangolare, nero perlato, Basket",
     {"tb": "Basket", "fin": "nero perlato"}),
    ("1745.842", "Piletta universale con troppopieno rettangolare, nero lucido, Basket",
     {"tb": "Basket", "fin": "nero lucido"}),
    ("1745.843", "Piletta universale con troppopieno tondo, nero lucido PVD, Basket",
     {"tb": "Basket", "fin": "nero lucido PVD"}),
    ("1754.002", "Piletta con troppopieno rettangolare per lavello inox, Basket Mini",
     {"tb": "Basket Mini", "comp": "lavello inox"}),
    ("1754.015", "Piletta Ø60 salvaspazio con troppopieno rettangolare, Basket Mini", {"tb": "Basket Mini"}),
    ("1755.070", 'Piletta con salterello e troppopieno rettangolare Ø1.1/2"', {}),
    ("1755.270", "Piletta universale con troppopieno tondo, box, Salterello", {"tb": "Salterello"}),
    ("1755.500", "Piletta universale salvaspazio con troppopieno rettangolare, Salterello", {"tb": "Salterello"}),
    ("1755.510", "Piletta universale salvaspazio con troppopieno tondo, Salterello", {"tb": "Salterello"}),
    ("1755.672", "Piletta con troppopieno rettangolare e salterello remoto, cromo", {"fin": "cromo"}),
    ("1755.793", "Piletta universale 2 con troppopieno tondo, box, Salterello",
     {"tb": "Salterello", "amb": ["«Salterello 2»: uscita 2\" come 1955.377? Il codice non e' nelle tabelle lette del sito: "
                                  "lasciato nel nome"]}),
    ("1911.005", 'Piletta Ø1.1/2" per lavello inox', {"comp": "lavello inox"}),
    ("1912.000", 'Piletta con griglia estraibile senza troppopieno Ø1.1/2" metallizzata', {}),
    ("1945.019", "Piletta universale senza troppopieno, rame satinato PVD, Basket",
     {"tb": "Basket", "fin": "rame satinato PVD"}),
    ("1945.022", "Piletta universale senza troppopieno, rame lucido PVD, box, vite 42, Basket",
     {"tb": "Basket", "fin": "rame lucido PVD", "amb": ["«Vite 42» senza unita': lasciato nel nome"]}),
    ("1945.040", "Piletta senza troppopieno, Basket", {"tb": "Basket"}),
    ("1945.040.IB", "Piletta universale senza troppopieno, nero lucido PVD, Basket",
     {"tb": "Basket", "fin": "nero lucido PVD"}),
    ("1945.053", "Piletta universale senza troppopieno, bronzo satinato, Basket", {"tb": "Basket", "fin": "bronzo satinato"}),
    ("1945.060", "Piletta universale senza troppopieno, oro Lira satinato PVD, box, Basket",
     {"tb": "Basket", "fin": "oro Lira satinato PVD"}),
    ("1945.130", "Piletta universale senza troppopieno per lavello, oro spazzolato, Basket",
     {"tb": "Basket", "fin": "oro spazzolato", "comp": "lavello"}),
    ("1945.132", "Piletta universale senza troppopieno, Satin Nickel PVD, box, Basket",
     {"tb": "Basket", "fin": "Satin Nickel PVD"}),
    ("1945.133", "Piletta senza troppopieno, cromo satinato, Basket", {"tb": "Basket", "fin": "cromo satinato"}),
    ("1945.140", "Piletta universale senza troppopieno, oro 24k lucido PVD, box, Basket",
     {"tb": "Basket", "fin": "oro 24k lucido PVD"}),
    ("1945.141", "Piletta, oro 24k, Basket", {"tb": "Basket", "fin": "oro 24k"}),
    ("1945.186", "Piletta senza troppopieno, vite 61 mm, oro Lira satinato PVD, box, Basket",
     {"tb": "Basket", "fin": "oro Lira satinato PVD"}),
    ("1945.240", 'Piletta universale Ø2" senza troppopieno, box, Basket',
     {"tb": "Basket", "amb": ["«Basket 2»: il 2 e' l'uscita 2\" (tabella 1945 Basket del sito, EXIT 2\")"]}),
    ("1945.383", "Piletta senza troppopieno, English Bronze PVD, Basket", {"tb": "Basket", "fin": "English Bronze PVD"}),
    ("1945.383.EBS", "Piletta universale senza troppopieno, English Bronze Satin PVD, Basket",
     {"tb": "Basket", "fin": "English Bronze Satin PVD"}),
    ("1945.428", "Piletta universale senza troppopieno, nero perlato PVD, Basket", {"tb": "Basket", "fin": "nero perlato PVD"}),
    ("1945.440", "Piletta universale bassa salvaspazio senza troppopieno, box, Basket", {"tb": "Basket"}),
    ("1954.002", "Piletta bassa, foro 60, flangia 70, uscita cu, Basket Mini",
     {"tb": "Basket Mini", "amb": ["«Foro 60» e «Flangia 70» senza unita' e «Uscita Cu» troncato: lasciati nel nome"]}),
    ("1954.007", "Piletta senza troppopieno Ø60, Basket Mini", {"tb": "Basket Mini"}),
    ("1955.040", 'Piletta universale senza troppopieno Ø1.1/2" Ø90', {"d": "90",
     "amb": ["«D.90» dopo l'attacco 1.1/2\": Ø di che cosa (flangia?) non detto; preso come Ø della piletta"]}),
    ("1955.377", 'Piletta universale Ø2" senza troppopieno, box, Salterello',
     {"tb": "Salterello", "amb": ["«Salterello Universale 2»: il 2 e' l'uscita 2\" (tabella 1955 del sito, EXIT 2\")"]}),
    ("1955.500", "Piletta universale salvaspazio senza troppopieno, Salterello", {"tb": "Salterello"}),
    ("2011.000", 'Piletta Ø1.1/2"', {}),
    ("2012.000", "Piletta con griglia estraibile per lavello in ceramica, Gattinara",
     {"tb": "Gattinara", "comp": "lavello in ceramica"}),
    ("2054.001", 'Piletta Ø1.1/2" cromo, Gattinara', {"tb": "Gattinara", "fin": "cromo", "poll": 1}),
    ("2054.003", "Piletta bassa con tubo, Basket Mini", {"tb": "Basket Mini"}),
    ("A.8083.02", "Piletta con troppopieno tondo per ceramica/marmo/pietra", {"comp": "ceramica/marmo/pietra", "tpr": "Tpt"}),
    # --- 200 Ricambi pilette ------------------------------------------------------------------------------------------
    ("8.0000.24", "Tubo sfioratore in polipropilene 170 mm bianco", {"mat": "polipropilene", "l": 170}),
    ("8.0000.31", "Tubo sfioratore inox 170 mm", {"mat": "inox", "l": 170}),
    ("8.0000.41", "Tubo sfioratore inox 240 mm", {"mat": "inox", "l": 240}),
    ("8.0001.24", "Vite a taglio moneta cromata M12x1, lunghezza sottotesta 63",
     {"fin": "cromato", "amb": ["«Lungh. Sottotesta 63 C» troncato: 63 senza unita', lasciato nel nome"]}),
    ("8.0001.26", "Tubo sfioratore inox 570 mm", {"mat": "inox", "l": 570}),
    ("8.0001.57", "Tubo sfioratore inox 220 mm", {"mat": "inox", "l": 220}),
    ("8.0001.65", "Tubo sfioratore inox 370 mm con catena 25 cm e a",
     {"mat": "inox", "l": 370, "amb": ["Descrizione troncata «Con Catena Cm 25 E A»: catena di 25 cm lasciata nel nome"]}),
    ("8.0100.02", "Vite per piletta 6x100", {"comp": "piletta"}),
    ("8.0100.20", "Vite a taglio moneta 15x26/29,7 mm tutto filetto",
     {"amb": ["Misure «15x26/29,7 mm» (quali?): nessun attributo, lasciate nel nome"]}),
    ("8.0100.32", "Vite a taglio moneta H 61 mm per piletta Basket", {"comp": "piletta Basket",
     "amb": [VITI % ("8.0100.32", "52", "H Mm61")]}),
    ("8.0100.35", "Vite a taglio moneta 42 mm per piletta Basket", {"comp": "piletta Basket",
     "amb": [VITI % ("8.0100.35", "32", "Mm42")]}),
    ("8.0100.52", "Vite a taglio moneta 85 mm per piletta Basket", {"comp": "piletta Basket",
     "amb": [VITI % ("8.0100.52", "(Min 39) 76", "Mm85")]}),
    ("8.0252.03", "Guarnizione di ricambio per griglia di piletta Basket", {"comp": "griglia di piletta Basket"}),
    ("8.0252.06", "Guarnizione antiacido per griglia Basket", {"comp": "griglia Basket"}),   # «A/acid»: «Anti acidi» sul sito
    ("8.0295.02", "Guarnizione in PVC nera 00295B", {"mat": "PVC"}),
    ("8.0645.02", "Tappo a maniglia Ø45 arancio", {}),
    ("8.0646.06", "Tappo a maniglia Ø50,5 arancione", {}),
    ("8.0646.07", "Tappo a maniglia", {}),
    ("8.8445.01", "Griglia per piletta Basket", {"comp": "piletta Basket"}),
    ("8.8445.20", "Griglia asportabile 2012/1912/1712, Pratica", {"tb": "Pratica", "comp": "2012/1912/1712"}),
    ("9.1971.41", "Tappo per salterello inox satinato + dist. 8x34 mm + dist. 7x", {"mat": "inox", "fin": "satinato",
     "comp": "salterello", "amb": ["«dist.» (distanziale?) e «7x» troncato: lasciati nel nome"]}),
    ("A.3200.00", "Tappo di ricambio per piletta bagno bassa, Or", {"comp": "piletta bagno bassa",
     "amb": ["Descrizione troncata «Ricambio Or» (oro? O-ring?): lasciato nel nome"]}),
    # --- 210 Raccordi per lavastoviglie e lavatrici -------------------------------------------------------------------
    ("8.0240.01", 'Tronchetto Ø1.1/4"x40', {"d": "40"}),
    ("8.0240.03", 'Tronchetto Ø1.1/2"x40', {"d": "40"}),
    ("8.2404.03", "Attacco per lavatrice", {}),
    ("8.2407.05", 'Raccordo Ø1.1/2"F con attacco per lavatrice/lavastoviglie', {"comp": "lavatrice/lavastoviglie"}),
    ("8.2408.03", "Tee per sifone Ø40", {"comp": "sifone"}),
    ("8.2410.01", 'Raccordo 2 vie Ø1.1/2"F bianco', {"vie": 2}),
    ("8.2429.04", "Raccordo 2 vie Ø40 bianco per lavatrici/lavastoviglie", {"vie": 2, "comp": "lavatrici/lavastoviglie"}),
    ("8.2429.12", "Raccordo /8 40x230 a 2 vie con portagomma Clim", {"vie": 2,
     "amb": ["«/8» non spiegato e «Clim» troncato: lasciati nel nome"]}),
    ("8.2461.06", "Tee con scarichi cond./att. lavatrice", {"comp": "lavatrice",
     "amb": ["«Cond.att» (condensa? condizionatore? attacco?) non sicuro: lasciato nel nome"]}),
    ("8.2643.02", "Raccordo 2 vie Ø32 per lavastoviglie/lavatrice", {"vie": 2, "comp": "lavastoviglie/lavatrice",
     "amb": ["«Lavastoviglie/lava» troncato: letto lavatrice come 8.2429.04 (lavatrici-lavastoviglie)"]}),
    ("8.2643.07", "Raccordo /8 32x230 a 2 vie con portagomma Clim", {"vie": 2,
     "amb": ["«/8» non spiegato e «Clim» troncato: lasciati nel nome"]}),
    ("8.4442.02", "Portagomma Ø8-12-14-16 con dado bianco", {}),
    ("8.4442.03", "Raccordo 1-1 per portagomma 8-12-14-16 grigio", {"comp": "portagomma 8-12-14-16",
     "amb": ["«1-1» non spiegato: lasciato nel nome"]}),
    # --- 230 Prolunga -------------------------------------------------------------------------------------------------
    ("8.2424.07", 'Prolunga Jolly curva con dado e guarnizione Ø1.1/2"x40 L230 bianca', {"tb": "Jolly", "d": "40", "L": 1}),
    ("8.2424.08", "Prolunga Jolly curva 002424 40x230 (1) grigia", {"tb": "Jolly", "L": 1}),
    ("8.2428.01", 'Prolunga Jolly curva Ø1.1/2"x40 L250 bianca', {"tb": "Jolly", "d": "40", "L": 1}),
    ("8.2431.01", 'Prolunga Jolly curva con girello Ø1.1/2"x40 L280 bianca', {"tb": "Jolly", "d": "40", "L": 1}),
    ("8.2442.07", "Prolunga Jolly 40-250", {"tb": "Jolly", "L": 1}),
    ("8.2444.03", 'Prolunga Jolly tubo PP con girello Ø1.1/2"x40 L350 bianca', {"tb": "Jolly", "d": "40", "L": 1}),
    ("8.2444.04", "Prolunga Jolly Ø40x350 grigia", {"tb": "Jolly", "L": 1}),
    ("8.2452.02", "Prolunga Jolly 40-240", {"tb": "Jolly", "L": 1}),
    ("8.2457.01", "Prolunga Jolly curva 002457 45 con OR 40x225 bianca", {"tb": "Jolly", "L": 1,
     "amb": ["«45» (45°?) e «Or» (O-ring?) non spiegati: lasciati nel nome"]}),
    ("8.2502.01", "Prolunga telescopica 002502 30x155 met. PP + OR 41", {
     "amb": ["Misure «30x155» senza unita', «Met» (metallizzata?) e «Or 41» non spiegati: lasciati nel nome"]}),
    ("8.2624.03", "Prolunga Jolly curva 002624 Ø32 bianca", {"tb": "Jolly"}),
    ("8.2631.01", 'Prolunga Jolly 002631 Ø1.1/4"F Ø32x280 bianca', {"tb": "Jolly", "L": 1}),
    ("8.2642.02", "Prolunga Jolly 32-180 per sifone Spazio Bagno", {"tb": "Jolly", "comp": "sifone Spazio Bagno", "L": 1}),
    ("8.2644.03", 'Prolunga Jolly tubo PP con girello Ø1.1/4"x32 L280 bianca', {"tb": "Jolly", "d": "32", "L": 1}),
    ("8.2645.01", "Prolunga Jolly 32-235", {"tb": "Jolly", "L": 1}),
    # --- 240 Adattatori / riduzioni / uscite UK-Australia -------------------------------------------------------------
    ("8.0282.07", "Riduzione 00282R 40x35 in PVC morbido nera", {"mat": "PVC morbido"}),
    ("8.0285.04", "Guarnizione per riduzione 00285D", {"comp": "riduzione 00285D"}),
    ("8.2414.01", 'Giunto doppio Ø1.1/2"Fx1.1/2"F', {}),
    ("8.2435.01", 'Adattatore 002435 Ø1.1/2"F x tubo liscio Ø40 bianco', {}),
    ("8.2436.01", 'Prolunga Ø1.1/2"M/F con girello bianca', {}),
    ("8.2436.02", 'Prolunga adattatore 002436 Ø1.1/2"Fx1.1/2"M grigia', {}),
    ("8.2437.01", 'Adattatore 002437 tubo liscio Ø40x1.1/2"M B.c', {"amb": ["«B.c» (bianco?) non sicuro: nessun colore"]}),
    ("8.2438.01", 'Adattatore Ø1.1/2"Mx1.1/2"M Bn', {"amb": ["«Bn» (bianco?) non sicuro: nessun colore"]}),
    ("8.2446.01", "Adattatore Ø40", {}),
    ("8.2458.01", "Adattatore 002458 Ø40 femmina x Ø50 maschio con OR bianco", {"mf": "femmina/maschio"}),
    ("8.2510.01", 'Riduzione Ø2"Fx1.1/2"M in polipropilene', {"mat": "polipropilene"}),
    ("8.2510.03", 'Riduzione filettata 002510 Ø2"Fx1.1/2"M bianca', {}),
    ("8.2627.01", "Eccentrico 32x40", {}),
    ("8.2636.01", 'Adattatore sifone/piletta Ø1.1/4"M/F H55', {"amb": ["«H55» senza unita': lasciato nel nome"]}),
    ("8.2640.02", "Adattatore 002640 Ø32 femmina x Ø40 maschio con OR bianco", {"mf": "femmina/maschio"}),
    ("8.4032.02", "Riduzione in Moplen 40-32", {"mat": "Moplen", "amb": ["«40-32» senza Ø/unita': lasciato nel nome"]}),
    ("8.4410.02", 'Riduzione Ø1.1/4"Fx1.1/2"M', {"poll": 1}),
    ("8.4410.03", 'Riduzione contraria Ø1.1/4"Fx1.1/2"M bianca', {}),
    ("8.4411.02", 'Riduzione contraria Ø1.1/2"Fx2"M bianca', {
     "amb": ["La descrizione comincia con il codice 8.4411.03 (un altro articolo): numero tolto dal nome"]}),
    ("8.4411.03", 'Riduzione filettata 00282L Ø1.1/2"Fx2"M bianca', {}),
    ("8.4412.01", 'Riduzione Ø1"Fx1.1/4"M bianca', {}),
    ("8.4422.05", "Uscita UK completa grigia, Unifit", {"tb": "Unifit"}),
    ("8.5040.02", "Riduzione in Moplen 50-40", {"mat": "Moplen", "amb": ["«50-40» senza Ø/unita': lasciato nel nome"]}),
    ("9.0086.01", 'Riduzione Ø1.1/2"Fx1.1/4"M bianca in polipropilene', {"mat": "polipropilene"}),
    ("9.0086.02", 'Riduzione Ø1.1/2"Fx1.1/4"M', {"poll": 1}),
    # --- 250 Ricambi e griglie ----------------------------------------------------------------------------------------
    ("8.0284.02", 'Guarnizione 44,5x36x3 per raccordo Ø1.1/2"', {}),
    ("8.0284.03", "Guarnizione tronco-conica in polipropilene Ø40", {"mat": "polipropilene"}),
    ("8.0284.08", "Guarnizione piatta in gomma per dado 2 56,9x46,2x", {"mat": "gomma",
     "amb": ["Descrizione troncata «Dado 2 56,9x46,2x»: misure lasciate nel nome"]}),
    ("8.0284.14", 'Guarnizione piatta in gomma per dado Ø1.1/4" 39x30x6', {"mat": "gomma"}),
    ("8.0286.02", "Guarnizione tronco-conica in polipropilene per 32", {"mat": "polipropilene",
     "amb": ["«Per 32» senza Ø/unita': lasciato nel nome"]}),
    ("8.2415.01", 'Dado Ø1.1/2" bianco', {}),
    ("8.2441.55", "Tubo in ottone 40 x 90 mm, spessore 3 mm", {"mat": "ottone", "dim": "40 x 90 mm", "sp": 3}),
    ("8.2453.01", "Rosone quadrato 002453 110 mm 40 in polipropilene bianco", {"mat": "polipropilene",
     "amb": ["«Mm110 40»: 110 mm (lato?) e 40 (Ø del foro?) non detti: lasciati nel nome"]}),
    ("8.2454.01", "Rosone quadrato in polipropilene Ø40 bianco", {"mat": "polipropilene"}),
    ("8.2615.01", "Dado 002615 1 gas bianco", {"gas": 1}),
    ("8.2634.01", "Rosone quadrato 002634 90 x 13 mm 32 bianco", {"dim": "90 x 13 mm",
     "amb": ["«32» dopo le misure (Ø del foro?): lasciato nel nome"]}),
    ("8.2635.01", "Rosone quadrato 002635 90 x 28 mm 32 bianco in polipropilene", {"mat": "polipropilene",
     "dim": "90 x 28 mm", "amb": ["«32» dopo le misure (Ø del foro?): lasciato nel nome"]}),
    ("8.2720.03", "Portagomma 25 per tubi 20/25", {"comp": "tubi 20/25",
     "amb": ["«Portagomma 25» senza Ø/unita': lasciato nel nome"]}),
    ("8.3220.01", "Portagomma 32 per tubi 20/25", {"comp": "tubi 20/25",
     "amb": ["«Portagomma 32» senza Ø/unita': lasciato nel nome"]}),
    ("8.3220.02", "Kit portagomma Ø32 per tubi Ø20/25", {"comp": "tubi Ø20/25"}),
    ("8.3229.01", "Portagomma curvo Ø32 per tubi Ø20/25", {"comp": "tubi Ø20/25"}),
    ("8.4420.01", "Portagomma Ø40", {}),
    ("8.4420.02", "Kit portagomma Ø40", {}),
    ("8.4428.01", "Tappo di chiusura Ø40 arancione in polipropilene", {"mat": "polipropilene"}),
    ("8.4429.01", "Portagomma curvo Ø32-40", {}),
    ("8.5515.02", "Dado 005515 2 gas grigio", {"amb": ["«2gas» (2\"?) senza simbolo del pollice: lasciato nel nome"]}),
    # --- 260 Valvole di aerazione -------------------------------------------------------------------------------------
    ("9.3983.01", "Valvola di aerazione Ø32, Durgo", {"tb": "Durgo"}),
    ("9.3983.02", "Valvola di aerazione Ø40, Durgo", {"tb": "Durgo"}),
    ("9.3983.03", "Valvola di aerazione Ø50, Durgo", {"tb": "Durgo"}),
    ("9.3983.04", "Valvola di aerazione Ø75, Durgo", {"tb": "Durgo"}),
    ("9.3983.05", "Valvola di aerazione Ø90, Durgo", {"tb": "Durgo"}),
    ("9.3983.06", "Valvola di aerazione Ø110, Durgo", {"tb": "Durgo"}),
    ("9.3983.07", "Valvola di aerazione in ABS 140, Durgo", {"tb": "Durgo", "mat": "ABS",
     "amb": ["«Durgo 140» senza D.: lasciato nel nome; Ø140 preso dalla tabella Durgo del sito"]}),
    ("9.3983.50", "Valvola di aerazione decentrata in ABS, Durgo Plus", {"tb": "Durgo Plus", "mat": "ABS"}),
    ("A.1500.01", "Valvola antigorgoglio per lavello, Glu-glu Stop", {"tb": "Glu-glu Stop", "comp": "lavello"}),
    ("A.1500.02", "Valvola antigorgoglio Ø40 per lavello, Glu-glu Stop", {"tb": "Glu-glu Stop", "comp": "lavello"}),
    # «Per Lav» troncato: la pagina Glu-Glu Stop Cucina (A.1500.01-05) dice «Per lavelli da cucina»
    ("A.1500.03", "Valvola antigorgoglio 40-50, Glu-glu Stop", {"tb": "Glu-glu Stop",
     "amb": ["Contraddizione: «Glu-glu Stop 40-50» nel catalogo, Ø50 nella tabella del sito: Ø non inserito, lasciato "
             "nel nome"]}),
    ("A.1500.05", "Kit con valvola di aerazione antigorgoglio 50-, Glu-glu Stop", {"tb": "Glu-glu Stop",
     "amb": ["«50-» e «Ant» troncati (antigorgoglio come le sorelle): «50-» lasciato nel nome"]}),
    ("A.1510.01", "Valvola antigorgoglio per lavabo/bidet, Glu-glu Stop", {"tb": "Glu-glu Stop", "comp": "lavabo/bidet",
     }),   # «Xlav/bidet»: la pagina Glu-Glu Stop Bagno dice «Per lavabo e bidet»
]
_NOMI = {c: (n, x) for c, n, x in NOMI}
assert len(_NOMI) == len(NOMI), "codici ripetuti in NOMI"

COLORI = [(r"\bbianc[oa]\b", "bianco"), (r"\bgrigi[oa]\b", "grigio"), (r"\bner[oa]\b", "nero"),
          (r"\barancio(?:ne)?\b", "arancione")]
POLL = r'(\d+(?:\.\d+/\d+|/\d+)?)"([MF](?:/[MF])?)?'
MF = {"M": "maschio", "F": "femmina"}


def _pollici(t):
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _attacco(nome, x):
    """Il gruppo «Ø…» con i pollici: Ø1.1/2"F · Ø1"-1.1/4" · Ø2"Fx1.1/2"M · Ø1.1/4"M/F · Ø1.1/2"x40"""
    m = re.search(r'Ø\d[^\s,]*"[^\s,]*', nome)
    if not m:
        return {}
    tok = m.group(0)
    parti = re.findall(POLL, tok)
    if not parti:
        return {}
    sep = "-" if re.search(r'"-\d', tok) else " x "
    testo = sep.join(p + '"' + (" " + l if l else "") for p, l in parti)
    out = {"attacco": F(testo, "descrizione", _pollici(parti[0][0]), '"')}
    lettere = [l for _, l in parti if l]
    if lettere:
        if len(lettere) == 1 and "/" in lettere[0]:
            mf = "/".join(MF[c] for c in lettere[0].split("/"))
        else:
            mf = "/".join(MF[l] for l in lettere)
        out["maschio_femmina"] = F(mf, "descrizione")
    return out


def analizza(cod, descr):
    if cod not in _NOMI:                    # articolo nuovo, non ancora nella tabella: descrizione cosi' com'e'
        AMBIGUE[cod] = ["Articolo non ancora nella tabella NOMI del modulo: nome = descrizione, nessun attributo"]
        return " ".join(descr.split()), {}
    nome, x = _NOMI[cod]
    at = {}
    at.update(_attacco(nome, x))
    if "mf" in x:
        at["maschio_femmina"] = F(x["mf"], "descrizione")
    d = x.get("d")
    if not d and not x.get("nod"):
        m = re.search(r"Ø(\d+(?:,\d+)?(?:[-/]\d+(?:,\d+)?)*)(?![\d/\"]|[.,]\d)", nome)
        d = m.group(1) if m else None
    if d:
        at["diametro"] = F(d + " mm", "descrizione", numero(re.split(r"[-/]", d)[0]), "mm")
    for rx, col in COLORI:
        if re.search(rx, nome, re.I) and not re.search(rx, x.get("fin", ""), re.I):
            at["colore"] = F(col, "descrizione")
            break
    fin = x.get("fin")
    if not fin and re.search(r"\bmetallizzat[oa]\b", nome):
        fin = "metallizzato"
    if fin:
        at["finitura"] = F(fin, "descrizione")
    if "mat" in x:
        at["materiale"] = F(x["mat"], "descrizione")
    if "comp" in x:
        at["compatibilita"] = F(x["comp"], "descrizione")
    if "tb" in x:
        at["tipo_base"] = F(x["tb"], "descrizione")
    if "l" in x:
        at["lunghezza"] = F("%d mm" % x["l"], "descrizione", float(x["l"]), "mm")
    if "h" in x:
        at["altezza"] = F("%d mm" % x["h"], "descrizione", float(x["h"]), "mm")
    if "sp" in x:
        at["spessore"] = F("%s mm" % it(x["sp"]), "descrizione", float(x["sp"]), "mm")
    if "dim" in x:
        at["dimensioni"] = F(x["dim"], "descrizione")
    if "vie" in x:
        at["vie"] = F("%d vie" % x["vie"], "descrizione", float(x["vie"]), "vie")
    return nome, lira_spa_fonti.integra(cod, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}


def _x(chiave):
    return lambda c, n, at: (_NOMI.get(c, ("", {}))[1].get(chiave))


AMBIGUI = [
    (_x("ds"), "«%s» scritto senza «D.» (es. «Uscita Pp 40», «Tubo Ottone 32»): preso come Ø come le sorelle che scrivono "
               "«D.40» / «Uscita D.3240»"),
    (_x("gas"), "«1 gas» / «2gas»: misura del filetto senza il simbolo del pollice (1\"? 1.1/4\"?), lasciata nel nome"),
    (_x("n40"), "«40» subito dopo la gamma (es. «Spazio 2 New Silenzio 40»): Ø dell'uscita o versione? Lasciato nel nome"),
    (_x("f1"), "Descrizione troncata «%s» (F1½\"?): nessun attacco, lasciato nel nome"),
    (_x("uno"), "«1» dopo il modello (1533 1 …): pollice? versione? Lasciato nel nome"),
    (_x("tpr"), "«%s» letto troppopieno rettangolare / tondo come le sorelle «Tp Rett.» / «Tp Tondo»"),
    (_x("L"), "Lunghezza senza unita' («L230», «40x230», «40-250»: probabilmente Ø40 e lunghezza in mm come le sorelle "
              "«…x40 L230»): nessun attributo di lunghezza, lasciata nel nome"),
    (_x("poll"), "Pollici scritti senza simbolo («11/2», «1.1/4f»): presi come pollici, come le sorelle con «\"»"),
]


def _ambigue_articolo(cod, nome, at):
    return _NOMI.get(cod, ("", {}))[1].get("amb", [])


_analizza_base = analizza


def analizza(cod, descr):
    nome, at = _analizza_base(cod, descr)
    if cod not in _NOMI:
        return nome, at
    regole = AMBIGUI + [(lambda c, n, a: True, t) for t in _ambigue_articolo(cod, nome, at)]
    _amb.registra(AMBIGUE, cod, nome, at, regole)
    return nome, at
