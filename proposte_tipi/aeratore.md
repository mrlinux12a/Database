# Aeratore divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/aeratore.py`. L'elenco articolo per articolo è in `aeratore_articoli.csv` (uscita di
`prova_tipi.py "Aeratore" --extra "Cartuccia per aeratore" --extra "Snodo per aeratore"`).

Prima c'era un solo tipo con 165 articoli di 5 cataloghi: Neoperl 90, Giuseppe Tirinnanzi 59, Piana 13, Ercos - Ponsi 2,
Effebi 1. Accanto c'erano «Cartuccia per aeratore» (18) e «Snodo per aeratore» (6): diventano tipi della madre con il loro
nome (articoli e regole invariati). Totale 189 articoli.

Restano nelle loro famiglie: canne e cannucce «con aeratore / rompigetto», chiavi per aeratori, guarnizioni per aeratori,
deviatori, riduzioni per aeratori, i rompigetto Caleffi delle valvole 348 / 455 (altro prodotto), i disaeratori, l'aeratore
sommerso DAB Novair (senza famiglia: è per laghetti / vasche).

## Fonti

* ETIM: nessuna classe per l'aeratore; è la caratteristica «With aerator» (EF020972) del rubinetto (EC011375,
  https://viewer.etim-international.com/class/EC011375).
* Neoperl (https://www.neoperl.com/global/en/home/products/faucet-aerators/aerator-overviews): «Threaded aerators» = CACHÉ
  (nascosti, anche Coin Slot, «assembled and removed using simply a coin»), «Aerators with housings» (Perlator /
  Honeycomb, Honeycomb Clinic, Neostrahl Clinic), «Special designs» (rettangolari); PCA = regolazione della portata
  compensata in pressione.
* Capitoli dei cataloghi: Tirinnanzi «Aereatori ed accessori» / «Rompigetto», Piana «Aeratori e rompigetto» / «Risparmio
  acqua».

## Tipi

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Aeratore a vite (standard, M16-M28) | 62 | 4 | il resto: M16-M28 maschio / femmina, Perlator, Honeycomb, frangigetto; rompigetto filettati e «con raccordo» Piana gialli |
| Aeratore nascosto (Caché / Coin Slot) | 12 | 0 | «cache», «coin slot» (+6 ANCHE dal risparmio d'acqua: Cache … PCA) |
| Aeratore orientabile / a snodo | 16 | 1 | «snodo», «nodo sferico» (+2 ANCHE) |
| Aeratore rettangolare | 6 | 0 | «rettangolare» |
| Aeratore a risparmio d'acqua / portata limitata | 43 | 0 | «PCA», «Econom», «portata limitata / costante», «ECO 6 litri», «max … l/min», Serie Piana «Risparmio acqua» |
| Aeratore per strutture sanitarie (Clinic) | 17 | 0 | «Clinic» (Honeycomb / Neostrahl Clinic) |
| Rompigetto universale (a fascetta) | 2 | 0 | Tirinnanzi «rompigetto regolabile con fascette stringitubo» |
| Assortimento di aeratori | 3 | 0 | «assortimento», «scatola aeratori servizio» |
| Cartuccia per aeratore | 18 | 0 | famiglia che c'era (cartucce interne Neoperl, interno Piana, filtro Tirinnanzi) |
| Snodo per aeratore | 6 | 0 | famiglia che c'era |
| Aeratore (da precisare) | 1 | 1 | Tirinnanzi «Rompigetto rubinetto artistico» |

In «Cannuccia flessibile» (famiglia che c'era, dove c'era già la cannuccia «Spring» con aeratore): Tirinnanzi «Aeratore
spiralato F22X1», Neoperl «Aeratore con flessibile», Tirinnanzi «Rompigetto 15 cm … con aeratore» (giallo).

## Scelte fatte

* Prima la FUNZIONE scritta (risparmio d'acqua, strutture sanitarie), poi la FORMA. Un aeratore a risparmio o Clinic con
  una forma che non è quella a vite sta ANCHE nel tipo della forma (Cache PCA, Cascade SLC AC con snodo).
* Neoperl Coin Slot = Caché (lo dice il sito Neoperl), non «a vite».
* «Laminar», «Spray», «Safety» (antivandalo), filetto, maschio / femmina, finitura, colore restano filtri.
* Tolto `INCERTO` dalle regole di `famiglie_comuni.py` per rompigetto, filtro aeratori, rompigetto a snodo Piana, scatola
  aeratori Neoperl, snodo per bidet Neoperl, attacco rapido Sky Effebi (gialli solo perché la famiglia era unica); il
  giallo dei rompigetto filettati lo decide ora `dividi()`.
* `web/categorie.py`: assortimenti e rompigetto universali in «Bagno e rubinetteria sanitaria».

## Da rivedere (gialli)

* Rompigetto Tirinnanzi filettati M22x1 «con aeratore a due getti» (2) e Piana «Rompigetto a snodo … per incasso»: sono
  aeratori? Messi con la forma, gialli.
* Piana «Aeratore con raccordo Ø3/4" / Ø3/8" femmina» (2): forse terminali per canna.
* Tirinnanzi «Rompigetto rubinetto artistico».
