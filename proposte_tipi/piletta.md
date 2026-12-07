# Piletta divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/piletta.py`. L'elenco articolo per articolo è in `piletta_articoli.csv` (uscita di
`prova_tipi.py "Piletta" --extra "Piletta passaparete"`).

Prima c'era un solo tipo con 230 articoli di 7 cataloghi: Ghidini 68, Lira 67, Tirinnanzi 49, Ercos 18, Geberit 16,
Piana 9, Tecnosystemi 3. Accanto c'era «Piletta passaparete» (23: Effebi Tof Link 21/22, Tirinnanzi «per cassoni»), che
diventa un tipo della madre con il suo nome.

Restano nelle loro famiglie: «Pozzetto / piletta a pavimento», «Piletta per valvola di scarico WC» (Bampi), tappi,
griglie, coperchi, guarnizioni, viti e distanziali per piletta, sifoni con piletta, colonne di scarico per vasca.

## Fonti

* ETIM: nessuna classe trovata per la piletta da sola (EC010195 è il sifone); meccanismo (click clack, saltarello,
  scarico libero) e troppopieno sono caratteristiche.
* Ghidini divide le pilette per APPARECCHIO (lavabo / bidet, lavello, vasca, doccia, lavatoio: attributo
  `compatibilita` dal sito); Lira «Pilette universali» Basket / Salterello per lavelli (foro 90 mm, «lavelli inox,
  sintetici e ceramica» dal sito); Geberit tiene la piletta con il sifone dell'apparecchio (compatibilità del sito);
  Ercos Serie «Complementi lavabi» / «Complementi piatti doccia».

## Tipi

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Piletta per lavabo / bidet | 85 | 8 | «lavabo», «bidet», Serie «lavabi», meccanismi da lavabo (click clack, saltarello, scarico libero, In & Out, Simple Rapid, tappo antifurto) |
| Piletta per lavello | 89 | 4 | «lavello», «cestello», «Fire-clay», Gattinara, Basket, Lira Salterello; Lira «Pilette universali» senza apparecchio (gialli) |
| Piletta per vasca | 8 | 0 | «vasca», compatibilità dei sifoni vasca Geberit |
| Piletta per doccia / piatto doccia | 24 | 0 | «doccia», «sifoide», «piatti doccia» |
| Piletta per lavatoio (pilettone) | 4 | 0 | «lavatoi», «pilettone» |
| Piletta per orinatoio | 1 | 0 | Geberit piletta ibrida |
| Piletta per scarico condensa | 3 | 0 | Tecnosystemi |
| Piletta passaparete | 33 | 0 | «passaparete», «per cassoni», Serie «Raccordi e pilette per cassoni» |
| Piletta (da precisare) | 3 | 3 | Geberit senza apparecchio scritto |

Mandati in una famiglia che c'era: 3 Tirinnanzi della Linea «Ricambi cassette» (piletta estraibile Monolith, Monolith
2011, OLI74 evo OLI80) in «Piletta per valvola di scarico WC», gialli.

## Scelte fatte

* Per APPARECCHIO, come Ghidini e Geberit; click clack, saltarello, scarico libero, troppopieno, griglia, materiale,
  finitura e attacco restano filtri.
* Lira: «Salterello» è una gamma di pilette da lavello (non il saltarello da lavabo); le «Pilette universali» senza
  apparecchio scritto vanno nel lavello in giallo.
* Pilette 1" / 1.1/4" senza apparecchio (Tirinnanzi): lavabo / bidet in giallo, ANCHE «da precisare».
* Ghidini Simplex Ø65 senza apparecchio: lavabo / bidet in giallo (le sorelle Ø65 sono lavabo / bidet, le Ø80 lavello).
* Tolto il giallo di tre regole di `famiglie_comuni.py` (Gattinara Tirinnanzi, «Scarico saltarello» / «Valvola di
  scarico piatti doccia» Ercos, «Scarico automatico con troppopieno» Ghidini): erano gialli solo perché la famiglia era
  unica.
* La piletta della condensa è già anche in «Climatizzazione» (`web/categorie.py`, «scarico condensa»).

## Da rivedere (gialli)

* Geberit 12692408 «Piletta con filetto tondo Ø60x1/8"», 89748526 «Piletta di scarico con vite e guarnizione»,
  12632363 «Piletta per art. 150071»: apparecchio non scritto.
* Tirinnanzi Monolith / OLI74: pilette di cassette o di moduli sanitari?
