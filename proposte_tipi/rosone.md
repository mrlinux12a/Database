# Famiglia «Rosone»: tipi (2026-11-30)

**Applicata il 2026-11-30** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/rosone.py` (in `MODULI`). Come è andata:
* 268 rosoni di 16 cataloghi + 3 portati dentro = **271 articoli in 7 tipi**;
* `famiglie_comuni.py`:
  * portati dentro tre rosoni che stavano altrove: Geberit «Rosetta Ø40, cromata» (rosone del sifone lavabo, era con le
    rondelle Fischer nella famiglia «Rosetta»), Tirinnanzi «Rosone in ottone cromato filetto Ø3/4" per eccentrico» (Serie
    «Rosoni per rubinetti / termosifoni / canotti», la regola dei pulsanti Tirinnanzi lo prendeva per «rosone filetto»),
    Giacomini «Rosone/prolunga/cappuccio per rubinetto H173, modello H174B» (era senza famiglia; il fratello H174A era già
    qui);
  * tolto il giallo («INCERTO») delle regole che dubitavano se fossero rosoni: Geberit (cassette, colonne vasca, sifoni),
    canaline Tecnosystemi / Tecnogas, rosetta apribile di Raccorderie Metalliche, piastre rettangolari, kit rosone Sky: ora
    il tipo lo sceglie `dividi()` (le piastre restano gialle, vedi sotto);
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i rosoni e i 3 portati dentro, **0 articoli fuori dalla
  madre**; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` 34 frasi su 34;
  `web/categorie.py` 0 famiglie in «Altro»;
* riesportati i 16 cataloghi toccati (Tirinnanzi, Piana, GBD, Tecnosystemi, Geberit, Air Control, Ghidini, Giacomini, Lira,
  Teco, Bampi, Tecnogas, Aquatechnik, Effebi, Neoperl, Raccorderie Metalliche).

L'elenco articolo per articolo è in [rosone_articoli.csv](rosone_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

268 articoli, 113 nomeV2 diversi: Tirinnanzi 124 (Serie «Rosoni per rubinetti / termosifoni / canotti»: apribili, a
scatola, foro esagonale / ovale, quadri, borchie copritubo, piastre), Piana 62 («Rosoni e piastre»: rosoni Ø3/8"-1", a
scatola, a campana, apribili, foro esagonale / filettato, giganti, per canotto, piastre rettangolari), GBD 17 (rosoni di
copertura delle canne fumarie), Tecnosystemi 17 (rosoni da muro Excellens, antistrappo, rosoni estetici di protezione dei
tubi del condizionamento), Geberit 15 (ricambi: cassette AP, colonne e sifoni vasca, sifoni lavabo, manicotto WC), Air
Control 8 (canale in acciaio microforato), Ghidini 5, Giacomini 5 (R175 per valvole radiatore, H174A per rubinetto H173),
Lira 4, Teco 3 (rosone e leva / maniglia / tappo del rubinetto da incasso 164), Bampi 2, Tecnogas 2, Aquatechnik, Effebi,
Neoperl, Raccorderie Metalliche.

Falsi amici lasciati fuori: «Rosetta U in acciaio inox» Fischer (rondella), «Copriforo» Tirinnanzi (tappo del foro del
lavello), «Borchia a specchio per troppopieno», rosoni dei pulsanti di cassetta Tirinnanzi («Rosone e boccola pulsante»,
«Rosone pulsante Pucci»: pezzi del pulsante), «Rosone eccentrico bianco» Tirinnanzi (Ricambi cassette, in «Canotto per WC»).

## Che cosa dice la ricerca online

* **ETIM**: [EC011560 «Pipe rosette»](https://www.onninen.fi/en/faluplast-tackbricka-2-ror-faluplast-12-18mm-40mm-c-c-vit/p/DNT477)
  (così la classifica un distributore: rosone per 2 tubi, con colore, diametro esterno del tubo, numero di tubi, interasse
  come caratteristiche; Viega «Tube rosette» stesso codice:
  [new-heating.com](https://www.new-heating.com/en/products/viega-rozet-60-x-45-x-10-x-15-1079-5)); la piastra a muro è una
  classe diversa, [EC003099 «Wall plate»](https://viewer.etim-international.com/class/EC003099?lang=en-GB). Oventrop
  (dati ETIM dei rosoni in plastica) usa «Type of fastening: clamp around pipe», «Outer pipe diameter», «Distance
  centre-to-centre», «Rosette height».
* **Cataloghi**: Tirinnanzi mette tutto in una Serie «Rosoni per rubinetti / termosifoni / canotti», Piana in «Rosoni e
  piastre»; GBD, Air Control, Tecnosystemi / Tecnogas tengono i rosoni con il loro impianto (canna fumaria, canale
  dell'aria, canalina); Geberit li vende come ricambi del prodotto (compatibilità «Sifoni …», «Cassette …»).

**Conclusione**: prima l'**impianto** (come i cataloghi), poi i **ricambi** di un prodotto preciso; forma (apribile, a
scatola, a campana, quadro), altezza, foro, materiale, colore restano filtri (ETIM: caratteristiche).

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Rosone per tubi di adduzione, rubinetti e radiatori** | rosoni a muro per tubi filettati, rubinetti, termosifoni | misura in pollici (Ø3/8", Ø½", Ø1"…), «per rubinetti», «sottolavabo», «valvola», «foro universale»; in giallo il foro in mm fino a 22 | 124 (+47 anche) | Tirinnanzi 77, Piana 41, Giacomini 4, Neoperl 1, RM 1 |
| **Rosone per scarichi e canotti (sifoni, WC, vasca)** | rosoni per canotti, sifoni, scarichi WC | «canotto», «scarico», «sifone», «WC», «manicotto», «DN…», cataloghi di scarichi (Ghidini, Lira, Bampi) | 30 (+60 anche) | Piana 10, Tirinnanzi 7, Ghidini 5, Lira 4, Bampi 2, Geberit 2 |
| **Rosone per canna fumaria** | rosoni di copertura del foro della canna fumaria | GBD | 17 (+3 anche) | GBD 17 |
| **Rosone per canali dell'aria / VMC** | rosoni dei canali dell'aria | Air Control (canale microforato) | 8 | Air Control 8 |
| **Rosone per canaline e tubi del condizionamento** | rosoni da muro delle canaline, antistrappo, rosoni di protezione dei tubi | «canalina», Excellens / Optima, antistrappo, «protezione tubi» (Tecnogas, Tecnosystemi) | 19 | Tecnosystemi 17, Tecnogas 2 |
| **Rosone di ricambio (rubinetti, cassette WC, colonne vasca)** | rosoni che sono il pezzo di un prodotto preciso | «per cassetta», «premistoppa», «colonna / sifone vasca», «Cimm», «per rubinetto H173 / artist», «rosone giunti», «kit rosone», «rosone e leva / maniglia / tappo / cappuccio», compatibilità Geberit | 24 | Geberit 14, Tirinnanzi 3, Teco 3, Giacomini 2, Aquatechnik 1, Effebi 1 |
| **Rosone (tubo da precisare)** | rosoni che non dicono per che tubo sono | foro in mm da 23 in su senza uso, piastre, universali / doppi / a 2 pezzi senza misura | 49 (tutti gialli) | Tirinnanzi 38, Piana 11 |

## Scelte fatte (senza chiedere)

1. **Pollici = adduzione**: un rosone «Ø½"» è per un tubo filettato da ½" (rubinetti, attacchi, termosifoni); i canotti di
   scarico si misurano in mm (26-40). Non è una deduzione dal nome del prodotto: è la misura scritta.
2. **Foro in mm fino a 22 → adduzione, in giallo** (Ø10…Ø16 Tirinnanzi, rosoni a campana Piana, rosetta apribile Ø12 RM,
   Giacomini T175D Ø12÷18): nessun canotto di scarico è così piccolo, ma l'uso non è scritto.
3. **Foro in mm da 23 in su senza uso → da precisare**, anche per scarichi e per adduzione (gialli): Ø26, Ø32, Ø40 sono le
   misure dei canotti ma anche dei tubi in acciaio da ¾"-1¼"; «Rosone cromato 75 x 26 mm» = esterno x foro.
4. **Ricambi**: un tipo a parte perché chi li cerca parte dal prodotto (cassetta AP123, colonna vasca PushControl,
   rubinetto 164); quelli di sifoni / vasche / canotti sono **anche** per scarichi, il rosone ½" del rubinetto «artist» anche
   per adduzione. «Cimm» è una marca di cassette (`CASS_TIR` in `famiglie_comuni.py`).
5. **Giacomini R175A/B/C** (foro universale, per valvola mono-bitubo) sono rosoni per le valvole dei radiatori, non ricambi
   di un solo prodotto: adduzione.
6. **«Rosone EPDM bianco Ø60 / Ø80 / Ø100»** (Tirinnanzi, Serie «Guarnizioni per termoidraulica»): uso non scritto; da
   precisare, anche per scarichi e per canna fumaria (le misure dei tubi di scarico e dei fumi), gialli.

## Da rivedere

* I 49 «da precisare» (quasi tutti Tirinnanzi e Piana): una persona può dire se i fori Ø26-40 sono per canotti; se sì, una
  regola li sposta tutti in «per scarichi e canotti».
* «Rosone copridado» (acciaio / ottone cromato) Tirinnanzi: probabilmente copre il dado di una valvola, ma non è scritto.
