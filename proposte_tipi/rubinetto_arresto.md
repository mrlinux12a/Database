# «Rubinetto di arresto» divisa in tipi (2026-12-07, applicata)

Prima: 142 articoli di 9 cataloghi (Piana 84, Aquatechnik 31, Tirinnanzi 11, Geberit 7, Bampi 3, Tece 2, Effebi, Giacomini,
Neoperl 1) + due famiglie dello stesso prodotto che diventano TIPI con il loro nome: «Rubinetto per lavatrice» (22) e
«Valvola da incasso» (56). Totale 212 articoli (+9 valvole a sfera FlowFit da incasso che restano ANCHE in «Valvola da
incasso»). Modulo: `arricchimento/tipi/rubinetto_arresto.py`. Elenco articolo per articolo: `rubinetto_arresto_articoli.csv`.

## Fonti

* ETIM EC010058 «Shut down valve (tap water)» (https://viewer.etim-international.com/class/EC010058?lang=en-US): una
  classe sola, sinonimi stop valve / shut-off valve; l'angolo dello stelo è una caratteristica.
* Capitoli dei cataloghi (Linea / Serie del CSV): Piana «Rubinetti sottolavabo», «Rubinetti sottolavabo e per lavatrice»,
  «Rubinetti e completi per cassetta WC»; Tirinnanzi «Squadrette e rubinetti sottolavabo»; Teco «Rubinetti a sfera 164 /
  Ultra», «Sistema modulare K4»; Effebi «Incas».

Criterio: per USO / posa scritta, poi le tubazioni. Sfera / vitone, filtro, snodo, calotta, maniglia, maschio / femmina,
fluido restano filtri.

## Tipi

| Tipo | Articoli | Gialli | Che cosa | Si riconosce da |
|---|---:|---:|---|---|
| Rubinetto di arresto sottolavabo / squadretta | 68 | 4 | rubinetti sottolavabo, squadrette, valvole angolari | «sottolavabo», «squadretta», «a squadra», snodo, calotta; Serie «sottolavabo» |
| Rubinetto di arresto combinato sottolavabo e lavatrice | 14 | 13 | Piana combinati, Tirinnanzi «con attacco lavatrice» | «combinato per sottolavabo e lavatrice»; ANCHE «Rubinetto per lavatrice» |
| Rubinetto per lavatrice | 22 (+14 anche) | 0 | famiglia che c'era | «lavatrice» |
| Rubinetto di arresto per cassetta WC / orinatoio | 23 | 0 | Piana rubinetti e completi per cassetta WC, Bampi, ricambi Geberit | «cassetta», «cass est», «orinatoio», «WC»; compatibilità; Linea «Risciacquo WC» |
| Valvola da incasso | 70 (+9 anche) | 26 | famiglia che c'era + Aquatechnik Fusio-Technik «incasso» | «incasso», «Incas», kit stelo/sfera; Serie Teco K4 / K2 / 164 / Ultra |
| Rubinetto di arresto per tubazioni | 20 | 3 | Safety-Plus, Giacomini H173B, Neoperl gas, Tirinnanzi per contatori | Ø del tubo in mm, «per gas», «per contatori», monoblocco |
| Rubinetto di arresto (da precisare) | 3 | 3 | ricambi Geberit senza uso scritto | anche «per cassetta WC / orinatoio» in giallo |

## Scelte fatte

* «Rubinetto per lavatrice» e «Valvola da incasso» diventano tipi della madre (stesso prodotto: rubinetti di arresto per un
  uso / una posa); nome, regole e articoli restano. I gialli di «Valvola da incasso» sono quelli che c'erano (regole
  `INCERTO` dei kit Teco, Effebi, Tirinnanzi).
* I combinati sono nel tipo combinato e ANCHE in «Rubinetto per lavatrice» (giallo, come la regola di prima).
* TECEone «Valvole angolari» / «Ricambio valvola ad angolo»: valvole ad angolo = squadrette, ma l'uso (attacco del WC bidet)
  non è scritto: sottolavabo in giallo.
* Safety-Plus «con cappuccio / maniglia» senza «incasso» scritto: per tubazioni (regola 1: niente posa dedotta). I
  Fusio-Technik scrivono «incasso» (anche quelli «per esterno»): Valvola da incasso.
* Effebi Star 1722..C3 «Rubinetto sottolavabo»: tolto il giallo della regola (era incerto solo perché mancava un tipo).
* `web/categorie.py`: la madre resta in «Valvole e rubinetti»; i tipi sottolavabo, combinato e per cassetta WC anche in
  «Bagno e rubinetteria sanitaria».

## Da rivedere

* «Rubinetto di intercettazione» (24: Caleffi automatici per vasi d'espansione e solari, ricambi Geberit delle cassette da
  incasso, Giacomini RM173) resta fuori: mescolata, si guarda a parte. Giacomini RM173 «Rubinetto intercettazione con
  volantino Ø16/2» è lo stesso prodotto dei rubinetti per tubazioni.
* Geberit «Rubinetto d'arresto 1/2 per art. 110400/700»: articolo Geberit non trovato nel catalogo, uso non scritto.

## Controllo

Fotografia prima / dopo: 0 articoli cambiati fuori dalla madre e dai suoi tipi; secondo giro di `unisci_famiglie.py`
«Nessuno spostamento»; `prova_ricerca.py` 60 su 60.
