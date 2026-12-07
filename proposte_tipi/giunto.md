# Giunto divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/giunto.py`. L'elenco articolo per articolo è in `giunto_articoli.csv` (uscita di
`prova_tipi.py "Giunto" --extra "Giunto estensibile" --extra "Giunto antivibrante" --extra "Giunto per canalina"`).

Prima c'era un solo tipo con 180 articoli di 11 cataloghi: Plasson 78, Aquatechnik 48, Geberit 14, Tecnosystemi 14,
Raccorderie Metalliche 7, Tecnogas 5, Air Control 4, Teco 4, Giacomini 3, Tirinnanzi 2, Lira 1. Erano giunti veri (Plasson)
e molti raccordi che il catalogo chiama «giunto». Accanto c'erano «Giunto estensibile» (48), «Giunto antivibrante» (37) e
«Giunto per canalina» (77): diventano tipi della madre con il loro nome (articoli e regole invariati).

## Fonti

* ETIM: i giunti universali / di riparazione per tubi (antisfilamento, flangia come caratteristiche), compensatori e
  antivibranti sono classi a parte; i raccordi chiamati «giunto» sono manicotti e adattatori (EC003024 «Fitting with 2
  connections»).
* Plasson (Linea «Ghisa»): «Giunti universali», «Giunti universali antisfilamento», «Giunti universali flangiati», Neo.
* I cataloghi dei raccordi chiamano «giunto» manicotti e adattatori: Geberit FlowFit «giunto collegamento tubo-tubo /
  scorrevole / lungo riparazione» (manicotti), Aquatechnik Fusio-Technik «giunto a saldare femmina PP-R Ø1/2"M»
  (adattatori PP-R / filetto), RM Steelpres 375 (adattatori pressare / saldare), Tecnosystemi Toolsplit doppie cartelle.

## Tipi della madre

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Giunto universale / antisfilamento (per tubi di vario materiale) | 48 | 1 | Plasson non flangiati (anche Neo); i «Dentini di aggraffaggio» gialli, ANCHE flangiato |
| Giunto universale flangiato | 30 | 0 | Plasson «flangiato» |
| Giunto estensibile | 50 | 7 | famiglia che c'era (TAM, Parigas GD, serie 841) + Teco Fastec «Giunto telescopico Extender» |
| Giunto antivibrante | 37 | 23 | famiglia che c'era (ZKT / ZKB gialli: «antivibrante» non è scritto; serie 842; antivibranti a saldare) |
| Giunto di dilatazione / frazionamento | 1 | 0 | Giacomini R872U |
| Giunto per canalina | 77 | 1 | famiglia che c'era (Tecnosystemi, Tecnogas) |
| Giunto (da precisare) | 2 | 2 | Teco K4CC «Giunto di collegamento lunghezza 80 / 110 mm» |

## Mandati nelle madri dei raccordi e in famiglie che c'erano

| Dove | Articoli | Che cosa |
|---|---:|---|
| Raccordo adattatore in PP-R a saldare (polifusione) | 45 | Aquatechnik Fusio-Technik / Fires «giunto (diritto) a saldare femmina / maschio PP-R Ø…"M/F x … mm» |
| Manicotto a pressare | 14 | Geberit FlowFit giunti tubo-tubo, scorrevoli, lunghi di riparazione |
| Raccordo diritto per impianti frigoriferi | 10 | Tecnosystemi doppia cartella M/M, a saldare M/F |
| Manicotto per canali dell'aria / VMC | 8 | Air Control giunti VMC / per tubo rigido, Tecnogas Air-Flow |
| Raccordo adattatore a pressare | 7 | RM Steelpres 375 «Giunto a Ø… a saldare» |
| Manicotto per scarico condensa | 5 | Tecnosystemi «Giunto maschio/maschio 14-20» (Serie scarico condensa), Tecnogas «giunto spostato per tubo spiralato» |
| Giunzione / raccordo per canotti | 2 | Tirinnanzi «Giunto bianco con ghiere … per canotti» (ANCHE Manicotto per scarico) |
| Curva / gomito, Raccordo adattatore (giunzione da precisare) | 3 | Aquatechnik Safety-Plus «giunto cromato (curvo)» |
| Piastra di giunzione / collegamento per profilati | 2 | Giacomini giunti per profilo primario / secondario del soffitto in cartongesso (gialli) |
| Manicotto per scarico | 1 | Lira «Giunto doppio Ø1.1/2"Fx1.1/2"F» |

## Scelte fatte

* La madre tiene solo i GIUNTI; i raccordi chiamati «giunto» vanno nelle madri dei raccordi, che scelgono la giunzione
  come per tutti gli altri raccordi.
* Antisfilamento resta un filtro del giunto universale (nome), il flangiato ha un tipo suo (Plasson lo tiene a parte ed
  è un pezzo diverso: un lato a flangia).
* Le famiglie «Giunto estensibile / antivibrante / per canalina» entrano come tipi: la scheda «Giunto» della pagina le
  raccoglie tutte.
* `web/categorie.py`: tutti i giunti tranne quelli per canalina in «Raccordi» (prima «giunto$»).

## Da rivedere (gialli)

* Teco K4CC «Giunto di collegamento» (2): che cosa collega non è scritto.
* Aquatechnik Safety-Plus «giunto cromato Ø1/2"Mx14 mm» e «curvo Ø14x16 mm»: giunzione sul lato del tubo non scritta.
* Giacomini giunti dei profili del cartongesso: in «Connettore per profilati» (giallo).
