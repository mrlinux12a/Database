# Famiglia «Valvola a sfera»: proposta di tipi (2026-11-27)

**Applicata il 2026-11-27** con le 4 scelte consigliate qui sotto (risposta dell'utente: «Sì, applica»). Regole in
`arricchimento/tipi/valvola_sfera.py` (in `MODULI`; «vie» aggiunto a `tipi.CHIAVI`), metodo in CLAUDE.md «Famiglie divise in
tipi». Come è andata:
* tipi e numeri come nella tabella qui sotto; un tipo per funzione sta anche nella giunzione solo se non è il filetto;
* `famiglie_comuni.py`: «Rubinetto di scarico» resta «anche» solo per il Caleffi 603 (antigelo); tolto ai rubinetti a sfera
  Effebi (Viva, Silver, Sky), Giacomini (R608, R609) e Tirinnanzi, che ora sono nel tipo rubinetto (anche «Rubinetto di
  erogazione») o nella filettata (R609);
* i 39 Caleffi «Valvola di zona a sfera» / «Valvola a sfera deviatrice» con «motorizzata» o la tensione scritta restano
  nelle loro famiglie (non gialli lì) e stanno anche, in giallo, in «Valvola a sfera motorizzata / per attuatore» (24 anche
  in «a 3 vie»): la scheda «Valvola a sfera» conta 1.454 articoli diversi;
* controllo: fotografia codice|famiglia|giallo/anche di tutti i 44.372 articoli prima e dopo: cambiano solo i 1.415
  articoli della madre e i 39 motorizzati Caleffi; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno
  spostamento»;
* ricerca: gli alias di una famiglia madre (qui «rubinetto a sfera», «rubinetto») ora valgono per i suoi tipi (`web/server.py`)
  e `prova_ricerca.py` conta i tipi di una madre attesa: 32 frasi su 33 trovano la famiglia giusta (prima 26: anche le due
  di «Raccordo diritto», rotte dalla divisione dei raccordi);
* riesportati i 12 cataloghi toccati.

L'elenco articolo per articolo della prova (tipo proposto, giallo sì/no, «anche») è in
[valvola_sfera_articoli.csv](valvola_sfera_articoli.csv) (si apre con Excel, separatore `;`). Testo della proposta (prima
dell'applicazione):

## Che cosa c'è dentro oggi

1.415 articoli di 12 cataloghi, 143 nomeV2 diversi, tutti in un solo tipo. Effebi da sola ne ha 913 (64%), poi Giacomini
157, Caleffi 101, Raccorderie Metalliche 72, Aquatechnik 60, Teco 38, Plasson 22, Geberit 18, Tirinnanzi 12, Tecnogas 9,
Tecnosystemi 9, Tece 4. Insieme ci sono: valvole in ottone filettate (la grande maggioranza), valvole per il gas, valvole
motorizzate e per attuatore, valvole a 3 vie, valvole per collettore e per contatore, rubinetti a sfera con portagomma,
valvole in PP-R e in PE, valvole a pressare, valvole in rame per i condizionatori.

## Che cosa dice la ricerca online

* **ETIM** ha una classe «Ball valve» ([EC011343](https://viewer.etim-international.com/class/EC011343?lang=en-GB)) e
  una classe **a parte** per il gas, «Gas valve» ([EC011015](https://viewer.etim-international.com/class/EC011015?lang=en-GB)),
  che ha «Ball valve» tra i sinonimi e le sue caratteristiche (marcatura EN 331, con dispositivo di sicurezza, con presa di
  prova). Nella classe «Ball valve» sono **caratteristiche** (quindi filtri, non tipi): la giunzione («Connection 1/2»:
  filetti, press, compressione, saldare, flangia, PE, wafer…), la forma («Model»: diritta / a squadra), il comando
  («Operation»: leva, farfalla, motore…), «Full bore», «With drain valve», «With non-return valve», «With filter», «With
  thermometer», «With insulation shell». Il numero di vie non c'è. I rubinetti di riempimento e scarico sono un'altra
  classe («Fill and drain valve», [EC010071](https://viewer.etim-international.com/class/EC010071)).
* **Cataloghi dei produttori**: dividono per **fluido** e per uso. Effebi ha le Linee «Valvole sfera ottone», «Valvole sfera
  gas», «Rubinetti sfera acqua» (colonna Linea del CSV); Giacomini le Serie «Valvole acqua x idrocarburi/gas», «Valvole per
  gas pericolosi», «Valvole specifiche per acqua sanitaria», «Rubinetti acqua» (capitolo 10 del catalogo IC2026, visto solo
  nel titolo dei risultati di ricerca, PDF non aperto). Caleffi mette le valvole a sfera motorizzate a 3 vie (serie 638)
  con le valvole di zona.
* La Serie Giacomini «Valvole acqua x idrocarburi/gas» **non** è per il gas: la pagina R250D dice «Per impianti idraulici e
  idrocarburi liquidi» (già letta per il catalogo Giacomini, `giacomini_fonti.py`).

**Conclusione**: prima l'**impianto** (gas, impianti frigoriferi), poi i tipi per **funzione** che sono un prodotto diverso
e che l'idraulico cerca così (motorizzata, a 3 vie, per collettore, per contatore, rubinetto con portagomma), poi tutte le
altre per **giunzione**, come i raccordi. Con ritegno, con filtro, con scarico, con termometro, a squadra, passaggio
totale, lucchettabile, con prolunga, test restano nel nome (in ETIM sono caratteristiche).

## Tipi proposti

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli | Cataloghi |
|---|---|---|---:|---|
| **Valvola a sfera per gas** | valvole per la rete del gas (EN 331, gialle, con sicurezza, per contatore gas, test) | Linea/Serie «Valvole sfera gas» (Effebi), «Indice gas» (Teco), «Gas pericolosi» (Giacomini), «per gas» (Tirinnanzi); fluidi «gas» (non «gas inerti»); «EN 331» nel nome | 227 (+9 anche, 13 gialli) | Effebi 198, Teco 19, Giacomini 5, Tirinnanzi 5 |
| **Valvola a sfera per impianti frigoriferi** | valvole in rame per i condizionatori | Linea Condizionamento / Smart Clima | 18 | Tecnogas 9, Tecnosystemi 9 |
| **Valvola a sfera motorizzata / per attuatore** | con motore 230 V o predisposta per l'attuatore | «motorizzata», «per attuatore» | 61 | Caleffi 50, Effebi 11 |
| **Valvola a sfera a 3 vie** | deviatrici a L / a T | attributo vie = 3, «3 vie», «a L», «a T», «foratura a T» | 29 (+45 anche) | Effebi 29 (+ le motorizzate a 3 vie Caleffi, Effebi) |
| **Valvola a sfera per collettore** | valvole con girello per attaccare il collettore, coppie mandata/ritorno con termometro | «collettore» nel nome o nella Serie (Effebi «Collettore O/M/A/K/Squadra», Caleffi «Collettori…», TECEfloor collettori, Giacomini accessori per collettori) | 55 (7 gialli) | Effebi 39, Caleffi 10, Tece 4, Giacomini 2 |
| **Valvola a sfera per contatore** | valvole per il contatore dell'acqua (con girello / bocchettone) | «contatore» nel nome o nella Serie | 13 (+9 anche: quelle del gas) | Effebi 8, Giacomini 5 |
| **Rubinetto a sfera di erogazione / portagomma** | rubinetti con portagomma, da giardino, Sky / Viva / Silver | «Rubinetto…» (non «d'intercettazione», non «taglio a cacciavite»), «portagomma» per l'acqua, Linea «Rubinetti sfera acqua» | 23 (+5 anche, 18 gialli) | Effebi 18, Giacomini 2, Tirinnanzi 2, Caleffi 1 |
| **Valvola a sfera filettata** | tutte le altre con filetto gas (ottone, inox, PP) | M/F, pollici, materiale ottone/inox, Serie filettata | 839 (22 gialli) | Effebi 593, Giacomini 136, Raccorderie Metalliche 51, Caleffi 31, Teco 10, Plasson 8, Aquatechnik 5, Tirinnanzi 5 |
| **Valvola a sfera a pressare** | per pressatrice | «a pressare», Presstige, Press Isol T, Inoxpres, Marinepres, FlowFit, Multipinza | 50 (+11 anche) | Geberit 18, Raccorderie Metalliche 15, Effebi 8, Giacomini 7, Teco 2 |
| **Valvola a sfera a compressione / meccanica** | a stringere | Linea Pp-Compressione (Sezione B), «Racc. Deca» | 5 (+12 anche, 4 gialli) | Plasson 4, Caleffi 1 |
| **Valvola a sfera in PE a elettrofusione / testa a testa** | reti in PE100 | Linea Elettrofusione | 10 | Plasson 10 |
| **Valvola a sfera in PP-R a saldare (polifusione)** | impianti in PP-R | Fusio-Technik «a saldare», PP-R, PP | 38 | Aquatechnik 38 |
| **Valvola a sfera a innesto rapido** | Fastec | Fastec F13 | 7 | Teco 7 |
| **Valvola a sfera flangiata** | con flange, flange mobili, wafer | «flangiata», «flange mobili», «wafer» | 20 (6 gialli) | Effebi 8, Aquatechnik 6, Raccorderie Metalliche 6 |
| **Valvola a sfera (giunzione da precisare)** | il testo non dice la giunzione | il resto | 20 (12 gialli) | Aquatechnik 11 (Safety-Plus), Caleffi 8, Effebi 1 |

Totale 1.415 (ognuno in un solo tipo principale), 112 articoli anche in un secondo tipo.

## Indecisi e doppi (in giallo / «anche»)

* **Motorizzate a 3 vie** (Caleffi 638 foratura a L/T, 6443; Effebi Triflux/Delta per attuatore): motorizzata, anche a 3 vie.
* **Gas per contatore** (Effebi Venus «con staffa femmina», Serie «Venus contatore gas»): gas, anche per contatore.
* **PE100 Plasson «gas/acqua»**: PE, anche per gas.
* **Tirinnanzi «Rubinetto idranti / portagomma»** nella Serie «Rubinetti/raccordi/accessori per gas»: gas in giallo, anche
  rubinetto di erogazione (idranti è acqua, la Serie dice gas).
* **Teco «Valvola Fastec tee»**: a innesto rapido, anche a 3 vie in giallo (è a T, non è scritto se devia).
* **Safety-Plus** (Aquatechnik): giunzione da precisare, anche a compressione e a pressare (come i raccordi).
* **Effebi Isis «per tubo rame Ø15»**: da precisare, anche a compressione.
* **Geberit FlowFit «incasso»** (9): a pressare, anche nella famiglia «Valvola da incasso» (dove ci sono i rubinetti a sfera
  da incasso Teco).
* **Caleffi 5580 «per intercettazione vasi espansione»** (5): filettata, anche «Valvola di intercettazione per vaso di
  espansione» (Watts 296).
* **Rubinetti a sfera per l'acqua**: anche nella famiglia «Rubinetto di erogazione» (dove c'è il Giacomini R620 con
  portagomma). Le valvole Venus «con portagomma UNI 7141» restano nel gas: il portagomma è per il tubo della cucina a gas.
* Restano gialli gli articoli che erano già incerti per le regole di `famiglie_comuni.py` (Venus 1076 senza «sfera» nel
  nome, Aster 2048 «Valvola per collettore», Plasson QTV, wafer, Giacomini R269T…).

## Lasciati fuori (famiglie loro, nessun cambio)

«Stabilizzatore Autoflow con valvola a sfera» (Caleffi 121), «Rubinetto sottolavabo a sfera» (Piana, in «Rubinetto di
arresto»), «Rubinetto a sfera incasso» (Teco, in «Valvola da incasso»), rubinetti a sfera per i tubi di carica dei
condizionatori (in «Rubinetto per gas refrigerante»), kit stelo/sfera Incas Extra (Effebi, in «Valvola da incasso»), sfere
dei rubinetti a galleggiante e delle cassette WC, leve e motori di ricambio.

## Da decidere

1. **I tipi vanno bene così?** In particolare: gas a parte (come ETIM); i 5 tipi per funzione (motorizzata, 3 vie,
   collettore, contatore, rubinetto di erogazione); ritegno / filtro / scarico / termometro che restano nel nome.
2. **Un tipo per funzione va anche nella giunzione?** Proposta: **anche** solo quando la giunzione scritta non è il filetto
   (a pressare, a innesto, PE…): oggi sono pochissimi. Altrimenti, come il gomito a muro delle curve, anche nella
   «filettata»: +180 articoli in giallo nella «Valvola a sfera filettata» (quasi tutte le valvole per collettore, a 3 vie,
   motorizzate, per contatore, che hanno il filetto o solo il pollice).
3. **Correggere una regola troppo larga** in `famiglie_comuni.py`: `^rubinetto a sfera` mette **tutti** i rubinetti a sfera
   anche in «Rubinetto di scarico» (il commento dice che serviva solo per il Caleffi 603 «con portagomma e antigelo»). Oggi
   ci sono dentro anche 13 Effebi (Viva, Silver, Sky), 5 Giacomini (R608, R609), 2 Tirinnanzi. Proposta: lasciarlo solo al
   603; gli altri vanno in «Rubinetto a sfera di erogazione / portagomma» (anche «Rubinetto di erogazione»), il R609
   «con taglio a cacciavite» nella filettata.
4. **Le valvole a sfera motorizzate degli altri tipi Caleffi**: «Valvola di zona a sfera» 6442 / 6443-3BY / 6444 e
   «Valvola a sfera deviatrice» 6445 / 6400 (circa 39 con «motorizzata» o 230 V scritti) restano nelle loro famiglie; si
   possono mettere **anche** (in giallo) in «Valvola a sfera motorizzata / per attuatore» (e a 3 vie quelle a 3 vie), così
   chi cerca una valvola a sfera motorizzata le trova tutte.
