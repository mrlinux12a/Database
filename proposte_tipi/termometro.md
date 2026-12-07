# «Termometro» divisa in tipi (2026-12-06, applicata)

Modulo: `arricchimento/tipi/termometro.py`. Elenco articolo per articolo: `termometro_articoli.csv` (scritto da
`py -3.15 prova_tipi.py "Termometro" --extra "Termoigrometro"`).

Prima: un solo tipo con 159 articoli di 5 cataloghi (Watts 121, Caleffi 23, Tecnosystemi 8, Tecnogas 7, Tece 2), più la
famiglia «Termoigrometro» (5) e i 13 termomanometri che stavano ANCHE in «Termometro».

## Fonti

* ETIM: nessuna classe trovata per i termometri a quadrante (il viewer dà EC011173 «Contact thermostat», che è un
  termostato). Norma dei termometri a quadrante: EN 13190 (classe di precisione = caratteristica, resta filtro).
* Watts (watts.eu/it, categorie «pressure-gauges-and-thermometers / thermometers» e schede tecniche HTML/testo):
  bimetallici per impianti di riscaldamento (TB-63 «ad attacco posteriore … per impianti di riscaldamento completo di
  pozzetto»), a contatto (TCF-63 «a contatto sulla superficie posteriore»), per fumi (TB-63 FUMI «per impianti termici,
  canne fumarie, forni … 0-500 °C»), industriali a immersione (TID, TIS) e in vetro (TV).
* Tecnogas / Tecnosystemi: termometri e termoigrometri digitali tra gli strumenti di misura del condizionamento.

## Tipi

| Tipo | Articoli | Gialli | +anche | Cataloghi | Si riconosce da |
|---|---:|---:|---:|---|---|
| Termometro per impianti termici (a quadrante) | 125 | 3 | 14 | Watts 102, Caleffi 21, Tece 2 | Watts TB/TBX/TBR/TBC/TB ABS, Caleffi 687/688 e ricambi di gruppi, TECEfloor |
| Termometro a contatto (per tubazioni) | 4 | 0 | 0 | Watts 4 | «contatto», modelli TCF / TCM |
| Termometro per fumi (alte temperature) | 4 | 0 | 0 | Watts 4 | modello «…/FUMI» |
| Termometro industriale a immersione / in vetro | 8 | 1 | 0 | Watts 7, Caleffi 1 | modelli TID, TIS, TV; «in custodia» (giallo) |
| Termometro digitale / portatile | 15 | 0 | 0 | Tecnosystemi 8, Tecnogas 7 | digitale, infrarossi, sonda, puntale; Tecnogas / Tecnosystemi |
| Termoigrometro | 5 | 0 | 0 | Tecnogas 4, Tecnosystemi 1 | famiglia che c'era, ora tipo della madre (nome invariato) |
| Accessorio per termometri | 3 | 0 | 0 | Watts 2, Caleffi 1 | molle clips MCL / MC, «Accessorio termometro» serie 116 |

I 13 termomanometri (Caleffi 503, Watts TIM / TIRM) restano nel tipo «Termomanometro» della madre «Manometro» e stanno
ANCHE in «Termometro per impianti termici».

## Scelte fatte

* Divisione per COSTRUZIONE / USO come Watts; scala, diametro della cassa, attacco radiale / posteriore, lunghezza del
  gambo («capillare» nel catalogo Watts), classe restano filtri. Nessuna divisione riscaldamento / raffrescamento (la scala
  basta: 0÷60, -30÷+50).
* I TB 63 / TB 80 con scala 0÷500 °C ma senza «FUMI» restano nei termometri per impianti: la scala da sola non dice l'uso.
* Watts TB-ABS 51 scritti «Manometro … °C» (Serie «Termometri»): li manda qui la madre Manometro, in giallo nei termometri
  per impianti.
* Caleffi 693 «a bulbo»: giallo nei termometri per impianti.
* Caleffi 692 «in custodia con pozzetto»: industriale (come i Watts «in custodia») in giallo, anche per impianti.
* Le molle clips Watts e l'accessorio Caleffi serie 116 non sono più in giallo (hanno il loro tipo): tolto `INCERTO` dalle
  due regole di `famiglie_comuni.py`.
* `web/categorie.py`: i tipi per impianti / contatto / fumi / industriale anche in «Riscaldamento e centrale termica», i
  digitali e il termoigrometro anche in «Climatizzazione».

## Da rivedere

* Watts TCM-63: il catalogo scrive «contatto posteriore», la scheda trovata non lo conferma (solo EN 13190).
* Rimasti fuori (sono altri prodotti con un termometro): coppie di valvole a sfera con termometro (Caleffi 391, Giacomini
  R269T / R287M, TECEfloor), raccordi portatermometro, regolatori termostatici, prelievi fumi GBD, pozzetti, sonde.

## Controllo

`prova_tipi.py --confronta`: 159 articoli spostati nei tipi, fuori dalla madre 0; secondo giro di `unisci_famiglie.py`:
«Nessuno spostamento»; `controlla_regressione.py`: nessuna differenza; `prova_ricerca.py`: 60 su 60; `web/categorie.py`:
0 famiglie in «Altro».
