# Famiglia «Placca di comando WC»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/placca_wc.py` (in `MODULI`). Come è andata:
* 431 placche di 4 cataloghi nei tipi qui sotto, più la famiglia **«Placca cieca / di protezione per cassetta WC»** (32,
  Geberit) che diventa un tipo della madre senza cambiare nome, più 3 controplacche Tirinnanzi che stavano in «Cornice /
  telaio per placca WC» (restano anche lì): la scheda conta **467 articoli in 6 tipi** (il tipo «da precisare» è vuoto);
* `famiglie_comuni.py`: le regole delle placche cieche / di protezione ora mandano nella madre (`dividi()` sceglie il tipo e
  il giallo); tolto il giallo dove il dubbio era «è una placca?» (Geberit «Placca comando monotasto», «Kappa50 placca»,
  «Placca per art. 110700», placche di protezione, pulsantiera TECEloop); nuova regola per le controplacche Tirinnanzi;
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo le placche e le 3 controplacche, 0 articoli fuori dalla
  madre; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` invariato (32
  frasi su 33);
* riesportati i 4 cataloghi toccati (Bampi, Geberit, Giuseppe Tirinnanzi, Tece).

L'elenco articolo per articolo è in [placca_wc_articoli.csv](placca_wc_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

431 articoli, 154 nomeV2 diversi: Geberit 222, Tece 101, Tirinnanzi 77, Bampi 31. Placche Sigma / Omega / Kappa / Twinline e
dispositivi elettronici Sigma10 / Sigma80 di Geberit (anche ricambi e placche «solo per esposizione»), placche TECEsquare /
TECEsolid / TECEloop / TECEnow / TECEvelvet / TECElux Mini, placche Bampi (Flow, TI, Queen, Vega, Wave, Tess, Trix, Blind,
controplacche Andromeda / Crux), placche di ricambio Tirinnanzi per cassette di molte marche (Pucci, Catis, Dora, Diamante,
Rios, Stir Blitz, Valsir…: placche esterne e interne).

## Che cosa dice la ricerca online

* **ETIM** ha una classe sola:
  [EC010063 «Actuator plate for flushing system»](https://viewer.etim-international.com/class/EC010063?lang=en-GB) (gruppo
  «Sanitary components and accessories»; sinonimi cover plate, front panel, operation panel, toilet flush plate). Le
  caratteristiche dicono come dividere: **«Type of actuation»** (Electronic / Mechanical / Pneumatic) e «Operation» (Blind
  plate/service hatch, Contactless, One button, Two button); materiale, colore, forma del tasto, antivandalo, misure restano
  caratteristiche.
* **Geberit** ([catalog.geberit.it](https://catalog.geberit.it/it-IT/systems/CH2_3291382/products), capitolo «Placche di
  comando e comandi per WC») divide «Placche di comando» (per cassette Sigma / Omega / Twinline / 300T), «Comandi per WC con
  azionamento elettronico del risciacquo» (Sigma10, Sigma80 «senza contatto»), «Comandi per WC con azionamento pneumatico
  del risciacquo».
* **TECE** (pagine di tece.com lette per il catalogo Tece): «tutte le placche di azionamento WC TECE, sia meccaniche che
  elettroniche»; l'azionamento pneumatico è il TECEflushpoint (un pulsante, non una placca).
* **Bampi** (bampi.it): Wave «placca elettronica no touch», Tess «placca elettronica IR», Trix «placca pneumatica», Blind
  «placca di copertura».

**Conclusione**: per **azionamento** (come ETIM e Geberit); la placca cieca (un valore di «Operation» in ETIM) è un tipo;
1 / 2 tasti, start/stop, forma, materiale, finitura, compatibilità restano filtri.

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Placca di comando WC a tasti** | placca da premere (1 o 2 tasti, start/stop), meccanica o con l'azionamento non scritto | «placca», «pulsantiera», nessun «elettronic» / «pneumatic» scritto | 360 (+9) | Geberit 181, Tece 90, Tirinnanzi 68, Bampi 21 |
| **Placca di comando WC elettronica / senza contatto** | placche e dispositivi elettronici, a infrarossi, via radio, a rete o batteria | «elettronic», «senza contatto», «infrarossi», «no touch», «via radio»; Sigma80 (tipo_base) | 38 (+1) | Geberit 24, Tece 11, Bampi 3 |
| **Placca cieca / di protezione per cassetta WC** | placche cieche, di copertura, protezioni da cantiere | la famiglia che c'era; «cieca», «placca (di) protezione», «protezione cantiere», «placca di copertura», Bampi Blind | 37 | Geberit 32, Bampi 3, Tirinnanzi 2 |
| **Placca di comando WC da esposizione** | placche Geberit per esposizione / campioni | «expo», «esposizi», «mockup» | 15 | Geberit 15 |
| **Placca interna / controplacca per cassetta WC** | la placca dietro quella esterna (con leve, nottolini) | «placca interna», «controplacca», «sottoplacca» | 13 (+1) | Tirinnanzi 10, Bampi 3 |
| **Placca di comando WC pneumatica** | placche ad azionamento pneumatico | «pneumatic» | 3 | Geberit 2, Bampi 1 |

## Scelte fatte (senza chiedere)

1. **«a tasti» e non «meccanica»**: per Geberit e Tirinnanzi il meccanismo non è scritto (né sul catalogo né nelle schede
   lette); il tipo dice ciò che si vede (una placca da premere) e lascia a parte solo le pneumatiche e le elettroniche scritte.
2. **Placca cieca dentro la madre** come tipo (ETIM: «Blind plate» è un valore della stessa classe). Ci restano anche le
   protezioni da cantiere / della batteria / per il dispositivo antiristagno, che stavano già lì (in giallo).
3. **Placca interna / controplacca** come tipo: i cataloghi la chiamano placca, ma è il pezzo dietro la placca esterna; le
   controplacche Tirinnanzi portate dentro da «Cornice / telaio per placca WC» restano anche lì.
4. **Placche da esposizione** in un tipo loro: non sono placche da montare; così non si mescolano alle Sigma vere.
5. **Restano fuori** (famiglie loro): «Placca di comando orinatoio», «Cornice / telaio per placca WC», «Accessorio per placca
   WC», «Lastra in cristallo per modulo WC» (la «Lastra con comandi manuali» TECElux era già anche tra le placche: ora anche
   nel tipo a tasti), «Servomotore per placca WC», «Pulsante di scarico WC» (anche i comandi pneumatici Tipo01 / Tipo10 di
   Geberit sono pulsanti: si guarderanno con quella famiglia), «Placca» (placche di collettori e cassette, non WC).

## Gialli e «anche»

* **Geberit** placche col nome tronco «… solo,», «… solo per,», «… solo per e,», «… s,», «sb ex» (5): da esposizione in
  giallo, anche a tasti.
* **Geberit** «Placca di comando con stop e viti, Sigma10 Round» (la compatibilità del sito nomina anche i comandi
  elettronici HyTronic): a tasti in giallo, anche elettronica.
* **Geberit** «Vetro Sigma700 a telaio portaplacca»: a tasti in giallo, anche «Cornice / telaio per placca WC».
* **Geberit** protezioni da cantiere / della batteria / per dispositivo antiristagno, compensatori (6): cieca in giallo; la
  «Placca di protezione cieca per orinatoi»: cieca in giallo, anche «Placca di comando orinatoio».
* **Tece** «Cover di rivestimento per pulsantiera» TECEloop (10): a tasti in giallo (la cover da sola non comanda: con la
  pulsantiera fa la placca); «Ricambio pulsanti» TECEsquare (2): a tasti in giallo, anche «Pulsante di scarico WC».
* **Tirinnanzi** «Placca ispezione Diamante»: cieca in giallo, anche a tasti; «Kit placca porta meccanica»: interna in giallo,
  anche a tasti; «Gruppo placche int.+esterna Jomo»: a tasti, anche interna; «Placca anticondensa» (che cosa sia non è
  scritto): a tasti in giallo; controplacche e sottoplacca (3): interna in giallo, anche cornice / telaio.
* **Bampi** «Placca con leve WC, per Bsilent»: interna in giallo, anche a tasti.

## Da rivedere

* «a tasti» resta grande (360): si potrebbe dividere per **1 / 2 tasti / start-stop** (ETIM «Operation»), ma è una
  caratteristica: meglio un attributo (candidato «numero di tasti»), oggi scritto nel nomeV2.
* Le placche di ricambio Tirinnanzi per cassette di altre marche (68) stanno con le placche di sistema: si filtrano con la
  compatibilità (Pucci, Catis, Dora…).
