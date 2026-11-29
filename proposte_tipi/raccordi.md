# Raccordi divisi in tipi: Tee, Manicotto, Riduzione, Raccordo diritto, Tappo, Bocchettone, Nipplo, Raccordo adattatore (2026-11-27)

Applicato (richiesta dell'utente: «Sì, i raccordi», dopo «Curva / Gomito»). 7.871 articoli di 26 cataloghi. Regole in
`arricchimento/tipi/raccordi.py` (comuni a tutti i raccordi, curve comprese) e `arricchimento/tipi/raccordi_madri.py`
(falsi amici e tipi per funzione di ogni famiglia). Metodo in CLAUDE.md «Famiglie divise in tipi».

## Criterio

Lo stesso delle curve (vedi [curva_gomito.md](curva_gomito.md)): per ETIM curve, manicotti, riduzioni, nippli… sono una
classe con la giunzione come caratteristica; i cataloghi dei produttori hanno i capitoli per sistema. Quindi per ogni
famiglia: prima l'**impianto** (canna fumaria, canali dell'aria / VMC, scarico condensa, impianti frigoriferi, scarico),
poi i tipi per **funzione** dove servono, poi per l'acqua e il gas in pressione la **giunzione** (a pressare, filettato,
a compressione / meccanico, a saldare o brasare, PE a elettrofusione / testa a testa, PP-R a saldare, a innesto rapido,
flangiato, giunzione da precisare). Ogni famiglia ha gli stessi nomi: «Tee a pressare», «Riduzione filettata», «Tappo per
scarico»… Forma, misura, materiale, maschio/femmina restano filtri.

## Numeri (principali; + «anche» in giallo)

| Madre | Tipi | Più grandi |
|---|---:|---|
| Tee | 14 | a pressare 781 (+63), filettato 314, a compressione / meccanico 159 (+64), a saldare 106, PE 87, PP-R 86, da precisare 67, canna fumaria 62, aria 60, innesto 40 |
| Manicotto | 14 | a pressare 695 (+75), filettato 500, scarico 94, PE 75, flangiato 75, a compressione 65, PP-R 44, aria 40 |
| Riduzione | 14 | filettata 383, a pressare 213, scarico 143, a saldare 113, canna fumaria 81, PE 79, aria 74, PP-R 52 |
| Raccordo diritto | 10 | a compressione / meccanico 328 (+126), a pressare 274 (+128), da precisare 133, filettato 60, frigoriferi 44, a saldare 42, innesto 39 |
| Tappo | 17 | filettato 288 (+29), a pressare 80 (+32), scarico 79, aria 70, da precisare 47, a saldare 44, PE 37, per collettore 23, copriforo 15, di prova / collaudo 14, per radiatore 2 |
| Bocchettone | 8 | filettato 341 (+23), a pressare 167, a saldare 67, PP-R 36, da precisare 12 |
| Nipplo | 6 | filettato 389, a compressione 14, per radiatore 4 |
| Raccordo adattatore | 10 | da precisare 105, a pressare 102, filettato 50, a compressione / meccanico 39 (+77) |

## Tipi per funzione (sicuri lì, anche nel tipo della giunzione scritta)

Tappo di prova / collaudo impianti, Tappo per collettore (anche «Tappo di testa con … scarico» di Caleffi), Tappo per
radiatore, Tappo copriforo (lavabo); Nipplo per radiatore.

## Falsi amici mandati nella loro famiglia

* Manicotto «M8/M10» Raccorderie Metalliche art. 220 → **Manicotto per barra filettata** (3).
* Manicotti in gomma Tirinnanzi (cassette WC) → **Manicotto per WC**, in giallo, anche «Manicotto per scarico» (6).
* Tappi con catena per pilette → **Tappo per piletta** (3).
* Tappo per profilo Raccorderie Metalliche art. 209 → **Tappo di copertura**, in giallo (1).

## Indecisi: in tutti i tipi possibili (giallo)

* Aquatechnik Safety-Plus, Effebi Tof Lock / Tof Copper: «giunzione da precisare» + anche a compressione e a pressare.
* Adattatori «per tubo rame / multistrato / plastica» senza altra giunzione (Caleffi Darcal, Giacomini R178/R179):
  «giunzione da precisare» + anche a compressione / meccanico.
* Solo il pollice («Manicotto cromato Ø3/4"x1"»): filettato in giallo. «Rapido» (Giacomini RC): innesto rapido in giallo.
* Riduzioni filettate in plastica Tirinnanzi 1.1/4"-2": filettata + anche per scarico; riduzioni in gomma / coni in PVC:
  scarico in giallo.
* «a bocchettone», «3 pezzi» → anche nel Bocchettone della stessa giunzione; «portagomma» → anche Portagomma;
  «lavatrice» → anche «Raccordo per lavatrice e lavastoviglie».
* Geberit ricambi Ø90/Ø110/polietilene (WC): scarico in giallo.

## Correzioni fatte guardando i campioni

* L'«O-ring» conta come giunzione a compressione solo con «per rame / tubo / multistrato…» (nei bocchettoni è la tenuta
  della sede, non la giunzione).
* Tirinnanzi: lo scarico si riconosce da canotti, ghiere, pilette, Serie di scarico e misure 1.1/4"-1.1/2" con 32/40, non
  dalla Linea «Complementi» (che ha anche riduzioni per aeratori e raccordi per il carico della lavatrice).
* «carico lavatrice» non è scarico; «eurocono», «a stringere», «calotta conica», «monocono» = a compressione; «a saldare» e
  «per brasatura» scritti nel nome = a saldare; filetti «Ø1/2"M», «x1/2"F», «M22x1» = filettato.

## Effetto sulle curve

Le curve usano ora le stesse regole: 4 curve passano da «giunzione da precisare» a «filettato» (Caleffi «Curva di
collegamento Ø3/4"F», Effebi Tof Cold M/M), alcuni gomiti a muro stanno anche nel tipo «filettato», i gomiti a muro
Safety-Plus / Tof non sono più gialli nel loro tipo (lo sono negli «anche»), i 20 gomiti GF «sede conica» stanno anche in
«Bocchettone filettato». Nessun altro articolo cambiato (confronto codice per codice di famiglia, giallo e «anche»).
