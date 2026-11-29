# Famiglia «Sedile WC»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/sedile_wc.py` (in `MODULI`). Come è andata:
* 336 sedili di 4 cataloghi nei tipi qui sotto, nessun articolo entrato o uscito: la scheda conta **336 articoli in 6
  tipi**;
* `famiglie_comuni.py` non cambia (le tre regole dei sedili mandano nella madre, `dividi()` sceglie il tipo);
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i sedili (e i sifoni, divisi nello stesso giro), 0
  articoli fuori dalle due madri; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»;
  `prova_ricerca.py` invariato (32 frasi su 33);
* riesportati i 4 cataloghi toccati (Ercos - Ponsi, Geberit, Giuseppe Tirinnanzi, Tece).

L'elenco articolo per articolo è in [sedile_wc_articoli.csv](sedile_wc_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

336 articoli, 82 nomeV2 diversi: Ercos - Ponsi 285, Geberit 46, Tirinnanzi 3, Tece 2. Sedili Ponsi Platinum / Gold / Gold
Plus / Silver / Smart / Top «per» un modello di vaso (Ideal Standard Tesi, Dolomite Clodia, Pozzi Ginori Easy…) o con il
codice di compatibilità (IS01, CE09, PG41, TER1…), sedili universali, sedili per comunità (aperti, anticontatto, per
diversamente abili, con coperchio grande), sedili Geberit per le serie di vasi (Selnova, Acanto, Geberit ONE, Colibrì,
Fantasia, Easy.02, Bambini…) e per i WC bidet AquaClean (Sela, Tuma, Alba, 4000, 8000), sedili TECEone / TECEneo, tre
sedili generici Tirinnanzi.

## Che cosa dice la ricerca online

* **ETIM** ha una classe sola:
  [EC011196 «Toilet seat»](https://viewer.etim-international.com/class/EC011196?lang=en-GB) (gruppo «Sanitary components and
  accessories»; sinonimi Baby toilet seat, Closet seat, WC-seat). Caratteristiche: «With cover lid», **«Suitable for shower
  toilet»**, **«Interrupted seat ring (non contact)»** (sedile aperto), **«Elevated» / «Raised seat»** (rialzato), «Delaying
  hinge» (soft close), «Removable for cleaning purposes» (sgancio rapido), materiale, colore, forma, misure: soft close,
  sgancio rapido, coperchio, forma, materiale restano filtri.
* **Ponsi / Ercos** (Linea «040 Sedili» del CSV, come il catalogo ercos.it): «Compatibilità per Casa Ceramica», «Sedili
  dedicati», «Sedili universali», «Sedili comunità e rialzati».
* **Geberit** (catalog.geberit.it): i sedili stanno con la serie del vaso (Selnova, Acanto, ONE, Bambini…); quelli AquaClean
  tra gli «Elementi aggiuntivi» del WC bidet.

**Conclusione**: per **uso e montaggio** (come Ponsi; i tipi per uso sono le caratteristiche ETIM «shower toilet», «non
contact», «elevated», «baby seat»): dedicato a un modello di vaso, universale, per comunità / disabili, per bambini, per WC
bidet.

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Sedile WC dedicato (per un modello di vaso)** | sedili fatti per una serie / un modello di vaso | Serie Ponsi «Compatibilità per Casa Ceramica» / «Sedili dedicati», «per <modello>» con la compatibilità, «tipo <modello>»; Geberit con la serie del vaso (tipo_base, compatibilità «Vasi …», Q3 / 500 / Join); TECEneo / TECEone | 284 (+19) | Ercos 258, Geberit 24, Tece 2 |
| **Sedile WC universale** | sedili da montare su vasi di forma comune | «universale», Serie Ponsi «Sedili universali» | 9 (+3) | Ercos 9 |
| **Sedile WC per comunità / disabili** | sedili aperti, anticontatto, rialzati, per diversamente abili, con coperchio grande | Serie Ponsi «Comunità e rialzati», «aperto», «anticontatto», «disabili», «rialzat» | 18 | Ercos 18 |
| **Sedile WC per bambini** | sedili per i vasi per bambini | «Bambini» (tipo_base / compatibilità Geberit) | 11 | Geberit 11 |
| **Sedile per WC bidet** | sedili dei WC con funzione bidet | «AquaClean» (nome, gamma, compatibilità), «Easybidet» | 12 (+3) | Geberit 11, Tirinnanzi 1 |
| **Sedile WC (da precisare)** | sedili generici senza vaso, uso o «universale» scritto | — | 2 | Tirinnanzi 2 |

## Scelte fatte (senza chiedere)

1. **Dedicato / universale** come tipi e non come filtri: chi cerca un sedile parte dal vaso che ha; ETIM ha un'unica classe
   ma Ponsi divide così il catalogo. Soft close, sgancio rapido, coperchio, materiale, colore restano filtri.
2. **Si segue la Serie Ponsi** quando c'è: i codici «IS01», «CE09», «TER1»… nella Serie «Compatibilità per Casa Ceramica»
   sono dedicati; «PG41», «SM12» nella Serie «Sedili universali» sono universali (lo stesso codice compare nelle due Serie
   in versioni Gold / Gold Plus).
3. **Comunità / disabili e bambini** sono tipi per uso: sicuri nel loro tipo e **anche** nel tipo del montaggio quando è
   scritto (dedicato «per Tesi», universale), come i gomiti a muro.
4. **WC bidet**: i sedili AquaClean sono ricambi del WC bidet (non vanno su un vaso normale); i sedili TECEneo / TECEone sono
   dedicati e anche WC bidet (il TECEone è un WC bidet, il TECEneo no).
5. **Restano fuori** (famiglie loro): «Cerniera per sedile WC», «Gommino / blocchetto per sedile WC», «Kit di fissaggio»
   (viti per sedili), «Accessorio per WC bidet» (cover, adattatori AquaClean), «Vaso WC» (vasi venduti con il sedile).

## Gialli e «anche»

* **Ercos** «Sedile per Keramag Flow 300/Pg/Fast, Gold» (Serie «Sedili universali» ma scritto «per» un vaso): universale in
  giallo, anche dedicato; «Sedile con doccetta, Platinum» (Serie comunità): per comunità, anche WC bidet; i sedili per
  comunità «per Tesi / Conca / Esedra / Petra / Duccio» (6): anche dedicato; «Sedile universale (con coperchio), Top» e
  «Sedile aperto con cerniera ad espansione» (Serie universali): per comunità, anche universale.
* **Geberit** sedili «Bambini» (11): per bambini, anche dedicato; «500 sedile termoindurente» (nessuna compatibilità, il
  «500» è la serie Pozzi Ginori) e «Cover per sedile vaso, Geberit One» (è la copertura del sedile): dedicato in giallo.
* **Tece** sedili «classic» / «slim» TECEneo / TECEone (2): dedicato, anche WC bidet.

## Da rivedere

* Il tipo dedicato è grande (284, quasi tutto Ponsi): si filtra con la compatibilità (marca e modello del vaso) e la gamma
  (Platinum, Gold…); dividerlo per marca del vaso non serve (è la compatibilità).
* I codici di compatibilità Ponsi (IS01, CE09, TER1…) non sono spiegati dal catalogo: restano nel nome (sono già nelle
  ambiguità di Ercos).
