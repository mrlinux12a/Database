# Cassetta WC e telaio: quattro famiglie divise in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/cassetta_wc.py` (quattro madri: «Pulsante di scarico WC», «Valvola di scarico WC», «Galleggiante
per cassetta WC», «Telaio per sanitari sospesi»). Elenco articolo per articolo: `cassetta_wc_articoli.csv` (le quattro
uscite di `py -3.15 prova_tipi.py "<madre>"` una dopo l'altra).

Si dividono insieme perché i pezzi passano dall'una all'altra: palle otturatrici scritte «galleggiante in para», batteria
pneumatica con galleggiante, flessibili dei rubinetti a galleggiante, tubi dell'aria dei comandi pneumatici.

Prima: Pulsante 204 (Geberit 98, Tirinnanzi 73, Bampi 17, Tece 12), Valvola 168 (Tirinnanzi 132, Bampi 15, Geberit 12,
Tece 9), Galleggiante 132 (Tirinnanzi 102, Geberit 15, Tece 10, Bampi 5), Telaio 128 (Geberit 59, Tece 48, Bampi 5,
Raccorderie Metalliche 4, Fischer 2).

## Fonti

* ETIM: nessuna classe trovata per pulsante, valvola di scarico, rubinetto a galleggiante o telaio d'installazione.
  [EC010864](https://viewer.etim-international.com/class/EC010864) «Surface-mounted flushing reservoir» tiene il
  rubinetto di riempimento come caratteristica della cassetta.
  [EC010071](https://viewer.etim-international.com/class/EC010071) «Fill and drain valve» è un rubinetto d'impianto.
  Per gli apparecchi ci sono classi separate: [EC011289](https://viewer.etim-international.com/class/EC011289) vaso,
  [EC011550](https://viewer.etim-international.com/class/EC011550) lavabo,
  [EC010235](https://viewer.etim-international.com/class/EC010235) orinatoio.
* Geberit (Linee del CSV e catalog.geberit.it): rubinetti a galleggiante e batterie di scarico a parte; comandi del
  risciacquo «con azionamento pneumatico» (Tipo01, Tipo10, Tipo70) a parte dalle placche; moduli Duofix / Combifix divisi
  per apparecchio (WC, lavabi, bidet, orinatoi, docce) con gli accessori a parte.
* TECE: TECEflushpoint (comando pneumatico), valvole di scarico a 2 / 3 / 5 e U 1 / U 2 (orinatoio), valvola di
  riempimento F10 e supporti; moduli TECEprofil / TECEbox / TECEbase per WC, bidet, lavabo, orinatoio e maniglioni.
* Tirinnanzi: Serie «Ricambi cassette», «Rubinetti a galleggiante / galleggianti», «Palle otturatrici per batterie /
  cassette WC».

## Tipi

| Madre | Tipo | Articoli | Gialli | +anche |
|---|---|---:|---:|---:|
| Pulsante di scarico WC | Comando di scarico WC a distanza (pneumatico) | 79 | 4 | 17 |
| | Comando di scarico WC a pedale | 11 | 0 | 0 |
| | Pulsante per cassetta / batteria di scarico WC | 35 | 5 | 3 |
| | Tasti di ricambio per placca di comando WC | 9 | 1 | 2 |
| | Ricambio per pulsante / comando di scarico WC | 65 | 5 | 2 |
| Valvola di scarico WC | Valvola / batteria di scarico per cassetta WC | 65 | 2 | 0 |
| | Valvola di scarico WC pneumatica | 11 | 0 | 1 |
| | Valvola di scarico per orinatoio | 2 | 0 | 0 |
| | Otturatore / membrana per valvola di scarico WC | 100 | 69 | 0 |
| | Ricambio per valvola / batteria di scarico WC | 54 | 4 | 0 |
| Galleggiante per cassetta WC | Rubinetto a galleggiante / valvola di riempimento per cassetta WC | 69 | 10 | 0 |
| | Galleggiante (boa) di ricambio per cassetta WC | 7 | 0 | 32 |
| | Ricambio per rubinetto a galleggiante | 25 | 0 | 3 |
| Telaio per sanitari sospesi | Modulo / telaio per WC | 38 | 0 | 1 |
| | Modulo / telaio per bidet | 11 | 0 | 1 |
| | Modulo / telaio per lavabo | 20 | 0 | 0 |
| | Modulo / telaio per orinatoio | 7 | 0 | 1 |
| | Modulo per accessori sanitari, nicchie e docce | 5 | 0 | 4 |
| | Accessorio / componente per moduli e telai sanitari | 47 | 0 | 0 |

I tipi «(da precisare)» delle quattro madri sono vuoti.

## Scelte fatte

* **Pulsante: diviso per azionamento.** Pneumatico vuol dire «pneumatic», «Pneu», Tipo01 / Tipo10 / Tipo70 o
  TECEflushpoint nel nome, oppure «pneumatico» nella compatibilità del sito Geberit. Il pedale è un tipo suo; se è
  scritto anche pneumatico, sta anche nel pneumatico. Il pulsante sulla cassetta o sulla batteria è un tipo a parte: per
  Tirinnanzi e Geberit il meccanismo non è scritto. Colore, 1 / 2 tasti, incasso / esterno e compatibilità restano filtri.
* **Pulsanti Bampi.** I Push One / Inc / Metal non dicono l'azionamento: stanno nel pulsante per cassetta, in giallo, e
  anche nel pneumatico. I pulsanti «per Dual Valve / Dualvalv» (la valvola pneumatica Bampi) stanno nel pneumatico, in
  giallo, e anche nel pulsante per cassetta.
* **Tasti di ricambio delle placche.** Sono i tasti con la compatibilità «Placche di comando» o con Sigma / Omega nel
  nome. Il «Tasto di comando AP121» e i tasti Tipo280 / Tipo290 sono della cassetta o della batteria, non di una placca.
* **Pulsante Geberit «colore, cromato».** La compatibilità è il sifone per vasca PushControl: va in «Colonna di scarico per
  vasca», in giallo.
* **Otturatori.** I «Galleggiante in para» della Serie «Palle otturatrici» sono otturatori della batteria (vedi
  `famiglie_comuni.py`), quindi vanno in «Otturatore / membrana per valvola di scarico WC», in giallo perché il nome dice
  galleggiante, e anche in «Galleggiante (boa)». Sono in giallo anche le valvole di chiusura Catis e la valvola gomma
  Elettra.
* **Valvola pneumatica.** Vuol dire «pneumatic», «Pneo», Pulsar, Dualvalv o «air» (Hidrobox air) nel nome o nel modello.
  La batteria pneumatica con galleggiante Dualvalv-All sta nel rubinetto a galleggiante e anche nella valvola pneumatica.
* **Telaio: diviso per apparecchio**, come i capitoli Geberit. Con WC e bidet insieme («Telaio con dima per bidet/WC»)
  sta nel WC e anche nel bidet. I moduli Geberit «con dispositivo antiristagno» stanno nel WC per la cassetta Sigma12 del
  modello. Fischer L Plus / LC Plus (traverse) vanno negli accessori.
* **Regole di `famiglie_comuni.py`.** Ho tolto `INCERTO` da 17 regole che mettevano in giallo i pezzi solo perché non
  avevano un tipo loro: otturatori, tubi del troppopieno, ricambi dei galleggianti, perni / molle / anelli Geberit, ricambi
  TECE, accessori Duofix, supporti autoportanti Raccorderie Metalliche, modulo bidet Bampi. Restano in giallo «Comando
  Tipo70» e «Servovalvola scarico», che `dividi()` segna gialli da sola.

## Da rivedere

* Il «Comando Tipo70» Geberit è nel pneumatico perché il sito Geberit dà per Tipo70 il «doppio tubo aria». La scheda del
  comando non l'ho letta.
* Rubinetti Tirinnanzi «ottone cromato per cassette», «con prolunga per cassette», «arresto line»: sono nella Serie dei
  rubinetti a galleggiante, ma il nome non lo dice. Sono nel rubinetto a galleggiante, in giallo.
* Sono rimaste famiglie piccole a parte: Leva, Campana, Coperchio, Sollevatore, Membrana per galleggiante, Sfera per
  rubinetto a galleggiante, Kit trasformazione. Si possono unire più avanti.

## Controllo

* Fotografia prima e dopo: 635 articoli cambiati, tutti delle quattro madri; fuori dalle madri 0.
* Secondo giro di `unisci_famiglie.py`: «Nessuno spostamento».
* `controlla_regressione.py`: nessuna differenza.
* `prova_ricerca.py`: 60 su 60.
* `web/categorie.py`: 0 famiglie in «Altro».
* Riesportati Geberit, Giuseppe Tirinnanzi, Bampi, Tece, Raccorderie Metalliche, Fischer.
