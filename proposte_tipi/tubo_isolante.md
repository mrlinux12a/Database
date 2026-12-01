# Famiglia «Tubo isolante»: tipi (2026-11-30)

**Applicata il 2026-11-30** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/tubo_isolante.py` (in `MODULI`). Come è andata:
* 265 articoli di 5 cataloghi + 2 famiglie che sono isolamento di tubi = **290 articoli in 6 tipi**:
  * «Isolante spessore» (12 isolanti in lana di vetro Air Control per canali; il nome della famiglia era un resto del
    nomeV2) entra nel tipo dei canali dell'aria: nuova regola in `famiglie_comuni.py`;
  * «Coppella isolante» (13 GBD per canne fumarie) diventa un tipo della madre con il suo nome (come «O-ring» in
    «Guarnizione»): regole e articoli invariati;
* `famiglie_comuni.py`: tolto il giallo («INCERTO») delle regole delle guaine Geberit «disaccoppiante», Bampi «Fonodbam»
  e Air Control «Guaina isolante Ø75/Ø90 rotolo» (si dubitava che fossero tubi isolanti: ora hanno il loro tipo);
* `web/categorie.py`: i tipi «… per canaline e tubi del condizionamento» (Rosone) e «… per tubi rame del condizionamento»
  anche in «Climatizzazione e refrigerazione»;
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i tubi isolanti e i 12 isolanti Air Control, **0
  articoli fuori dalla madre**; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»;
  `prova_ricerca.py` 34 frasi su 34; `web/categorie.py` 0 famiglie in «Altro»;
* riesportati K-Flex, Tecnosystemi, Bampi, Geberit, Air Control, GBD.

L'elenco articolo per articolo è in [tubo_isolante_articoli.csv](tubo_isolante_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

265 articoli, 8 nomeV2 diversi: K-Flex 248 (ST in barre 174 compresi 2 ST Plus in rotolo e l'Ø168/170, ST/SK adesivizzati
49, Solar HT 25), Tecnosystemi 7 («Isolante per tubo rame», Linea Smart Clima), Bampi 4 (guaina Fonodbam per tubi DN50-125),
Geberit 4 (guaina isolante disaccoppiante in polietilene, Linea «105 PE»), Air Control 2 (guaina isolante Ø75 / Ø90 in
rotolo, Linea «Distribuzione aeraulica»).

Fuori dalla famiglia: «Isolante spessore» e «Coppella isolante» (portate dentro, vedi sopra); lasciati fuori i tubi
PREISOLATI (TECEflex, Geberit ML, Giacomini PE-RT, Fastpipe, Twin Solar: sono tubi con l'isolante, nella madre «Tubo»), il
«Guscio isolante» Watts / Caleffi (gusci per valvole e collettori, non per tubi), le «Lastra isolante» K-Flex (lastre, non
tubi), la «Coppella metallico» Geberit (collare per punto fisso).

## Che cosa dice la ricerca online

* **ETIM** ha una classe sola, **EC010258 «Pipe insulation»**: così i distributori classificano i tubi elastomerici
  ([onninen.fi, Armacell AF](https://www.onninen.fi/en/armacell-insulation-tube-af-af-10mm-ea/p/AIX204),
  [Armaflex XG](https://www.onninen.fi/en/armacell-solukumieristekieppi-armaflex-xg-13x012/p/ABY528),
  [Armaflex Ultima adesivo](https://www.onninen.fi/en/armacell-rorisolering-armaflex-ultima-09x060-sjalvhaftande/p/AMS407)),
  con «isolamento termico» / «isolamento acustico», tipo di prodotto (tubo…), autoadesivo come caratteristiche.
* **K-Flex** (pagine già lette per il catalogo, `k_flex_fonti.py`): ST per riscaldamento / raffrescamento, ST/SK adesivo,
  Solar HT per alte temperature e solare termico.
* **Bampi / Geberit**: le guaine stanno con gli scarichi (Fonodbam «guaina antivibrante in polietilene»; Geberit Linea PE).
  **GBD** tiene le coppelle con le canne fumarie, **Air Control** l'isolante con i canali.

**Conclusione**: per **impianto / uso** (termico, alte temperature, condizionamento, acustico per scarichi, canali
dell'aria, canna fumaria); adesivo, spessore, diametro, in rotolo / barre, materiale restano filtri (ETIM:
caratteristiche).

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli | Cataloghi |
|---|---|---|---:|---|
| **Tubo isolante termico (riscaldamento / raffrescamento)** | tubi elastomerici per tubazioni di riscaldamento e raffrescamento | tipo_base / Linea «K-Flex ST» (ST, ST/SK, ST Plus) | 223 | K-Flex 223 |
| **Tubo isolante per alte temperature (solare termico)** | tubi elastomerici per alte temperature | «Solar HT» | 25 | K-Flex 25 |
| **Isolante per tubi rame del condizionamento** | isolante per le linee frigorifere dei climatizzatori | «per tubo rame», Linea «Smart Clima» | 7 | Tecnosystemi 7 |
| **Guaina isolante acustica per tubi di scarico** | guaine fonoisolanti / disaccoppianti per scarichi | «Fonodbam», «disaccoppiante» | 8 | Bampi 4, Geberit 4 |
| **Isolante per canali dell'aria / VMC** | isolanti tubolari per canali dell'aria | Linea «Distribuzione aeraulica» (Air Control) | 14 | Air Control 14 |
| **Coppella isolante** (famiglia che c'era) | coppelle in feltro / lana minerale e materasso per canne fumarie | «coppella», «materasso», GBD | 13 (1 giallo) | GBD 13 |

Il tipo «Tubo isolante (uso da precisare)» c'è nel modulo ma oggi è vuoto.

## Scelte fatte (senza chiedere)

1. **ST/SK adesivo nello stesso tipo dell'ST**: per ETIM «autoadesivo» è una caratteristica; resta un filtro (tipo_base).
2. **Solar HT a parte**: è la gamma per alte temperature (solare), diversa per uso dall'ST.
3. **Isolante per tubo rame Tecnosystemi a parte** dai tubi K-Flex: è scritto per il condizionamento (Linea Smart Clima).
4. **Coppella isolante GBD dentro la madre** con il suo nome: è isolamento di tubi (canne fumarie) e ETIM la tiene nella
   stessa classe; il «Materasso FVAT+alu» resta giallo (è un materassino, non una coppella).
5. **Isolante in lana di vetro Air Control** nel tipo dei canali dell'aria insieme alle due guaine Air Control.

## Da rivedere

* Nulla di dubbio oltre al materasso GBD (giallo).
