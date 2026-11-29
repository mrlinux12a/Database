# Famiglia «Flessibile»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/flessibile.py` (in `MODULI`). Come è andata:
* 541 flessibili di 9 cataloghi nei tipi qui sotto, più le famiglie **«Tubo flessibile per vuoto e carico»** (59, Tecnogas /
  Tecnosystemi) e **«Raccordo flessibile di scarico»** (38, Tirinnanzi) che diventano tipi della madre senza cambiare nome né
  articoli, più 5 flessibili Tirinnanzi che stavano in «Galleggiante per cassetta WC» (3) e «Tubo (da precisare)» (2); 2 tubi
  dell'aria Geberit escono in «Pulsante di scarico WC»: la scheda conta **641 articoli in 9 tipi** (il tipo «da precisare»
  è vuoto);
* corretto `arricchimento/tipi/__init__.py`: quando una madre manda un articolo in una famiglia che è a sua volta una madre
  divisa (la madre «Tubo» manda i flessibili Geberit «Tubo flessibile corazzato» / «Tubo flex DN13» in «Flessibile»), ora si
  divide anche lì (prima restavano nella madre «Flessibile», che non ha più articoli suoi);
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i flessibili e i 5 + 2 articoli detti, 0 articoli fuori
  dalla madre; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` invariato
  (32 frasi su 33);
* riesportati i 9 cataloghi toccati (Bampi, Ercos - Ponsi, Geberit, Tirinnanzi, Neoperl, Piana, Tece, Tecnosystemi, Teco).

L'elenco articolo per articolo è in [flessibile_articoli.csv](flessibile_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

541 articoli, 121 nomeV2 diversi: Neoperl 361, Piana 51, Tirinnanzi 46, Tecnosystemi 40, Geberit 28, Tece 5, Ercos 4, Teco 4,
Bampi 2. Flessibili di collegamento per rubinetteria e sanitari (Neoperl Flexcore / Parinox / Lavinox / Mixinox, Piana
DN10-DN15), tubi doccia (Neoperl Chromalux / Silver Metallic, Tirinnanzi, Ercos), flessibili gas (Neoperl Supergas, SIM-G, per
contatori; Tecnosystemi Showgas per caldaia; Teco RTD per valvole di apparecchi gas), per gasolio / bruciatore (Neoperl ST),
per l'acqua della caldaia (Tecnosystemi), antivibranti (Neoperl AVC-I, Piana), flessibili delle cassette WC (ricambi Geberit,
Tece, Bampi, Tirinnanzi).

## Che cosa dice la ricerca online

* **ETIM** separa i flessibili per uso:
  [EC011399 «Flexible metal connecting hose»](https://viewer.etim-international.com/class/EC011399?lang=en-GB) (gruppo
  «Hoses and hose cabinets»; sinonimi water connection hose, heating hose, oil hose; adatto ad acqua potabile / calda / di
  riscaldamento / olio, treccia, attacchi, lunghezza sono caratteristiche),
  [EC011535 «Shower hose»](https://viewer.etim-international.com/class/EC011535?lang=en-GB) (gruppo «Sanitary showers»:
  estensibile, attacco conico, girevole, colore sono caratteristiche),
  [EC010443 «Corrugated metal hose»](https://viewer.etim-international.com/class/EC010443?lang=en-GB) (CSST).
* I **cataloghi** dividono per impianto: Neoperl «Acqua / Tubi per passaggio acqua», «Tubi doccia», «Gas», «Gasolio»; Piana
  «Attacchi flessibili per impianti idrosanitari» e «antivibranti»; Tecnosystemi Showgas «Flessibili, valvole gas e
  raccordi»; Tirinnanzi «Doccette / flessibili», «Rubinetti a galleggiante», «Ricambi cassette».

**Conclusione**: per **uso / impianto**; materiale, treccia, attacchi, lunghezza, estensibile restano filtri.

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Flessibile di collegamento per acqua (rubinetteria, sanitari)** | attacchi flessibili per rubinetti, monoforo, sanitari, orinatoi | Neoperl «Tubi per passaggio acqua», Piana «Attacchi flessibili per impianti idrosanitari», «monoforo»; Geberit con compatibilità rubinetterie / orinatoi | 354 (+9) | Neoperl 304, Piana 44, Geberit 5, Tirinnanzi 1 |
| **Tubo flessibile per vuoto e carico** | tubi di carica per gas refrigerante | la famiglia che c'era | 59 | Tecnogas 31, Tecnosystemi 28 |
| **Flessibile doccia / doccetta** | tubi doccia, anche della doccetta da cucina | Neoperl «Tubi doccia», Ercos «Complementi doccia», «doccia»; Tirinnanzi Serie «Doccette / flessibili» in giallo | 56 | Tirinnanzi 37, Neoperl 15, Ercos 4 |
| **Flessibile per gas** | gas metano / GPL, contatori, caldaia, valvole di apparecchi gas | «gas», Neoperl Linea «Gas» | 49 | Neoperl 28, Tecnosystemi 17, Teco 4 |
| **Flessibile per cassetta WC / WC bidet** | flessibili delle cassette, dei galleggianti, dei WC bidet | compatibilità Geberit (cassette, rubinetti a galleggiante, AquaClean), «cassetta», «Octa», «TECEone»; Serie Tirinnanzi «Ricambi cassette»; Bampi «Risciacquo WC» | 41 | Geberit 21, Tirinnanzi 13, Tece 5, Bampi 2 |
| **Raccordo flessibile di scarico** | flessibili di scarico WC e lavelli | la famiglia che c'era | 38 | Tirinnanzi 38 |
| **Flessibile per allacciamento caldaia** | flessibili estensibili per l'acqua della caldaia | «caldaia» (senza «gas») | 23 (+16) | Tecnosystemi 23 |
| **Flessibile antivibrante** | flessibili antivibranti per pompe e macchine | «antivibrante», Piana «Attacchi flessibili antivibranti» | 17 | Neoperl 10, Piana 7 |
| **Flessibile per gasolio / bruciatore** | flessibili per bruciatori a gasolio | Neoperl Linea «Gasolio», «bruciatore» | 4 | Neoperl 4 |

## Scelte fatte (senza chiedere)

1. **Due famiglie di flessibili dentro la madre** come tipi («Tubo flessibile per vuoto e carico», «Raccordo flessibile di
   scarico»): i cataloghi li chiamano flessibili. Restano fuori le cannucce (sono canne di rubinetto), i compensatori di
   dilatazione, i tubi flessibili per canali dell'aria e canne fumarie (tipi della madre «Tubo»), il tubo flessibile di
   protezione.
2. **Flessibili dei galleggianti e delle cassette Tirinnanzi** (Angel/Rios, Coes, «di collegamento galleggiante rubinetto»;
   «Tubo flessibile Unibox», «2004/2012») portati tra i flessibili per cassetta WC; i primi tre anche in «Galleggiante per
   cassetta WC».
3. **Tubi dell'aria Geberit** («Doppio tubo aria per tipo70», «Doppio tubo per l'aria»): in «Pulsante di scarico WC» in giallo,
   come i «Tubo pneumatico» della madre «Tubo».
4. **Gialli tolti** dove il dubbio era «è un flessibile?» (ricambi Geberit delle cassette, Ercos doppia graffatura /
   Silverflex): ora hanno il loro tipo.

## Gialli e «anche»

* **Tirinnanzi** Serie «Doccette / flessibili»: «Flessibile cromato lunghezza 150 cm … M15x1», «doppia graffatura», «inox
  estensibile 150÷200 cm», «"Tedeschi" con cono» (18): doccia in giallo («doccia» non è scritto).
* **Neoperl Kitchen-flex** (3): doccia / doccetta in giallo, anche collegamento acqua.
* **Tirinnanzi** Serie «Rubinetti a galleggiante / galleggianti» (flessibili acciaio / inox bicono, 6): cassetta WC in giallo,
  anche collegamento acqua; «Tubo flessibile Unibox», «Tubo flessibile 2004/2012»: cassetta WC in giallo.
* **Geberit** «Flessibile completo Sigma70 / Tipo70 per Sigma12» (compatibilità placche Sigma70, comandi a distanza tipo 70):
  cassetta WC in giallo, anche «Pulsante di scarico WC»; «Flessibile rivestimento PVC» senza compatibilità: cassetta WC in
  giallo; «Tubo flessibile corazzato attacchi 1/2" / 3/4"» (il primo per i sifoni della vasca con erogazione dal troppopieno):
  collegamento acqua in giallo.
* **Tecnosystemi** «Flessibile estensibile gas per allacciamento caldaia»: gas, anche caldaia; «Flessibile trecciato per
  centraline» (Showgas, Serie regolatori): gas in giallo; «Kit allacciamento caldaie»: caldaia in giallo.
* **Teco RTD** «Tubo flessibile inox … per valvole per apparecchi gas»: gas, anche «Tubo per gas» (regola di prima).
* **Antivibranti** Neoperl AVC-I e Piana: antivibrante, anche «Giunto antivibrante» (regole di prima, in giallo).

## Falsi amici (restano nelle loro famiglie)

«Cannuccia flessibile» (canne di rubinetto con aeratore / doccetta), «Compensatore di dilatazione» (RM «Tubo flessibile
omega / rettilineo»), «Tubo per canali dell'aria / VMC» e «Tubo per canna fumaria» (tubi flessibili Air Control e GBD),
«Tubo flessibile di protezione per tubazioni», «Accessorio per WC bidet» (Geberit «Tubo flessibile per cassetta incasso …,
AquaClean»), «Pressatrice» (RM «Tubo flessibile alta pressione»), «Kit lavaggio impianti» (manichette), «Curva per scarico
condensa» (Tecnosystemi «Raccordo flessibile a gomito / a S» in gomma).

## Da rivedere

* Geberit «Tubo flessibile per cassetta incasso … AquaClean» (3) stanno in «Accessorio per WC bidet»: potrebbero stare anche
  tra i flessibili per cassetta WC / WC bidet (come «Set flessibile AquaClean Mera»).
* I tubi doccia Tirinnanzi in giallo: con le pagine tirinnanzi.com (già lette, `fonti/tirinnanzi_com/pagine.json`) si potrebbe
  confermare l'uso dove la scheda lo dice.
