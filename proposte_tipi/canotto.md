# Canotto per scarico divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/canotto.py`. L'elenco articolo per articolo è in `canotto_articoli.csv` (uscita di
`prova_tipi.py "Canotto per scarico"`).

Prima c'era un solo tipo con 231 articoli di 5 cataloghi: Giuseppe Tirinnanzi 103, Piana 63, Ghidini Faustino Bosco 60,
Geberit 4, Lira SPA 1. Sono i tubi che vanno dal sifone al muro / allo scarico (Ø24-40 mm) e i pezzi per unirli.

## Fonti

* ETIM: nessuna classe trovata per il canotto (le ricerche danno solo i sifoni completi).
* Capitoli dei cataloghi (Linea / Serie del CSV e nomi):
  * Piana «Canotti - Rosoni - Retrogruppi / Canotti»: liscio, con cartella, con ghiera, con portagomma, rigato, curvo,
    eccentrico, telescopico (corto, doppio, ridotto), tubo a gomito, tubo squadra.
  * Tirinnanzi «Complementi per impianti igienico-sanitari / Canotti e curve in ottone cromato» (canotti, curve a 90° / a
    pipa / 45°, canotti a «S», giunzioni, bicchieri, «Ti per canotti») e «Raccordi flessibili di scarico Easyflex».
  * Ghidini «Ottone» / «Plastica»: tubi diritti con / senza battente, a squadra, flessibili Pipeflex, pieghevoli in rame.

## Tipi

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Canotto diritto (liscio, con battente, cartella o ghiera) | 123 | 2 | «canotto», «kit canotti», «tubo …» senza forma curva / flessibile / telescopica |
| Canotto curvo / a squadra / eccentrico | 45 | 0 | «curva», «squadra», «a gomito», «curvo», «eccentrico», «a "S"», «pipa», un angolo «55°» |
| Canotto telescopico | 17 | 0 | «telescopico» (Piana) |
| Canotto flessibile / pieghevole | 15 | 0 | «Pipeflex», «flessibile», «pieghevole», «Bellow», Serie «Easyflex» |
| Canotto per scarico lavatrice / lavastoviglie | 13 | 0 | «lavatrice», «lavastoviglie»; ANCHE in «Raccordo per lavatrice e lavastoviglie» |
| Giunzione / raccordo per canotti | 18 | 0 | «giunzione», «bicchiere», «Ti per canotti»; ANCHE in «Manicotto / Riduzione / Tee per scarico» |
| Canotto per scarico (da precisare) | 0 | 0 | — |

ANCHE fuori dalla madre: giunzioni «per canotti» -> «Manicotto per scarico», bicchieri ridotti -> «Riduzione per
scarico», «Ti per canotti» -> «Tee per scarico» (tipi delle madri dei raccordi).

## Scelte fatte

* Per FORMA, come i capitoli Piana / Tirinnanzi: battente, cartella, flangia, ghiera, rosone, portagomma, rigato,
  nervato, materiale, finitura, Ø e lunghezza restano filtri del canotto diritto.
* Telescopici «ridotti» (Ø26x32 maschio / femmina) restano telescopici, senza ANCHE nelle riduzioni.
* Canotti «con curva … scarico lavatrice» vanno nel tipo lavatrice, non nei curvi (è il loro uso).
* Tolti i gialli che c'erano solo perché la famiglia era unica: `tubo.py` (Geberit tubo d'uscita / d'ingresso del sifone,
  Ghidini Pipeflex / flessibili / attacco lavatrice) e due regole di `famiglie_comuni.py` («Tubo a gomito / squadra Ø…»
  Piana, «Cannotto entrata» Geberit).
* Il tubo Ghidini 12748815 «Tubo scarico cassetta 55°» resta in «Tubo di cacciata» (giallo) e ANCHE nei canotti curvi.

## Da rivedere (gialli)

* Lira 17878504 «Tubo in ottone 40 x 90 mm, spessore 3 mm» (Ricambi e griglie): canotto o pezzo di piletta?
* Tirinnanzi 77569573 «Canotto Ø30x300 confez. con morsetto WC … e rosone conico»: anche in «Canotto per WC».
