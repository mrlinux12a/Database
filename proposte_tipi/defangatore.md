# «Defangatore» divisa in tipi (2026-12-07, applicata)

Prima: 127 articoli di 5 cataloghi (Caleffi 61, Euroacque 40, Watts 15, Sentinel 7, Aquatechnik 2). Entrano i combinati che
stavano fuori: Caleffi 5461 «Degasatore-defangatore con magneti» (famiglia sua, 5: sparisce), Caleffi 546 «Disaeratore-
defangatore Discaldirt» (12, erano in «Disaeratore»: ora ANCHE lì), il «Tee Dirtmag per lavaggio impianti» (senza famiglia).
Totale 145 articoli in 6 tipi. Modulo: `arricchimento/tipi/defangatore.py`; elenco: `defangatore_articoli.csv`.

## Fonti

* ETIM EC010260 «Air-/dirt separator for central heating/cooling system»
  (https://viewer.etim-international.com/class/EC010260?lang=en-US): il tipo di separatore (aria / impurità / combinato),
  la portata e l'attacco sono caratteristiche.
* Capitoli dei cataloghi: Caleffi «Separazione impurità, sfogo aria» (defangatori per impianti, sottocaldaia, combinati
  defangatore-degasatore), Euroacque «mini defangatori» / «professionali», Watts compatti / filettati / flangiati.

Criterio: prima il combinato e gli accessori, poi la posa / grandezza scritta. Magnete, materiale, filtro, coibentazione,
intercettazione restano filtri.

## Tipi

| Tipo | Articoli | Gialli | Si riconosce da |
|---|---:|---:|---|
| Defangatore sottocaldaia / salvaspazio | 16 | 5 | «sottocaldaia», «salvaspazio», «Slim», «ultracompatto», «mini defangatore», «attacco a squadra»; Caleffi XS in giallo (anche filettato) |
| Defangatore filettato per impianti | 65 | 11 | attacco in pollici (Dirtcal / Dirtmag, HR, HX, WSS, WCS «compatto», Vortex300-700, filtri continui Thermomix/Chiar) |
| Defangatore per centrale termica (DN50 e oltre) | 37 | 2 | DN50-DN300 (Caleffi 5465 / 5466, Watts WBS, D/Big Mag, Thermomix Mag); Aquatechnik Fusio-Technik Ø90 / Ø125 in PP-R (Serie «Kit centrale termica», anche «Separatore idraulico») |
| Defangatore-degasatore (combinato) | 21 | 0 | «degasatore», «disaeratore» (Caleffi 5464, 5461, Discaldirt 546 anche in «Disaeratore») |
| Accessorio e ricambio per defangatore | 4 | 3 | accessorio, magnete di ricambio, kit filtro 5459, Tee Dirtmag |
| Defangatore (da precisare) | 2 | 2 | Euroacque T3 / T4 By-pass (nessuna misura scritta) |

## Scelte fatte

* «Compatto» da solo (Watts WCS) non vuol dire sottocaldaia: filettato. «Caleffi XS» è una grandezza, il sottocaldaia non è
  scritto: sottocaldaia in giallo e anche filettato.
* I gialli dei filtri Sentinel Vortex, dei filtri continui Thermomix e dei kit restano (regole `INCERTO` di prima: il
  dubbio è se il «filtro» sia un defangatore, non il tipo).
* Nuova regola in `famiglie_comuni.py` per degasatore-defangatore / disaeratore-defangatore / Tee Dirtmag: vanno nella madre.

## Da rivedere

* Caleffi 577 «Filtro magnetico XF» (5, famiglia sua) è un filtro magnetico per impianti come i defangatori magnetici:
  lasciato fuori, il catalogo non lo chiama defangatore.
* Euroacque «Vaso defangatore GTS/Click Mini» resta in «Vaso di ricambio per filtro / dosatore»; i kit salvacaldaia con
  defangatore restano in «Kit salvacaldaia».

## Controllo

Fotografia prima / dopo: 0 articoli cambiati fuori dalla madre e dai suoi tipi; secondo giro «Nessuno spostamento»;
`prova_ricerca.py` 60 su 60; nessuna famiglia in «Altro» in `web/categorie.py`.
