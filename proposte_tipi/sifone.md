# Famiglia «Sifone»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/sifone.py` (in `MODULI`). Come è andata:
* 358 sifoni di 12 cataloghi nei tipi qui sotto, più 5 «Scarico sifonato … per lavatrice» Tirinnanzi portati dentro da
  «Raccordo per lavatrice e lavastoviglie» (restano anche lì); 1 pezzo Tirinnanzi esce («Sifone con comando catenella», in
  «Valvola di scarico WC», giallo): la scheda conta **362 articoli in 10 tipi**;
* `famiglie_comuni.py`: tolto il giallo dove il dubbio era «è un sifone?» (corpi sifone, vaschette, anelli di centraggio,
  flange, cestelli, gancio di rimozione TECE: ora nel tipo «Parte di ricambio per sifone»; membrane e tappi antiodore TECE;
  sifone del gruppo di sicurezza Caleffi 319 / Watts SIF; «Urinal trap»); nuova regola per gli scarichi sifonati
  Tirinnanzi; `tubo.py` manda i tubi ad immersione Geberit nella madre senza giallo;
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i sifoni, i 5 scarichi sifonati (e i sedili WC, divisi
  nello stesso giro), 0 articoli fuori dalle due madri; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno
  spostamento»; `prova_ricerca.py` invariato (32 frasi su 33);
* riesportati i 12 cataloghi toccati (Bampi, Caleffi, Ercos - Ponsi, Geberit, Ghidini Faustino Bosco, Giuseppe Tirinnanzi,
  Lira SPA, Piana, Tece, Tecnogas, Tecnosystemi, Watts).

L'elenco articolo per articolo è in [sifone_articoli.csv](sifone_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

358 articoli, 228 nomeV2 diversi: Ghidini 124, Geberit 75, Lira 71, Tirinnanzi 30, Tece 18, Tecnosystemi 14, Bampi 9, Ercos
7, Tecnogas 5, Piana 3, Caleffi 1, Watts 1. Sifoni per lavabo / bidet (a bottiglia, a S, tubolari, salvaspazio, di design
Ghidini Fashion e Ercos), per lavello (Spazio Lira, a 1-2-3 vie Ghidini), per lavatrice (a incasso, esterni), per vasca e
piatto doccia, per orinatoio, a pavimento e chiusure antiodore per pozzetti TECEdrainline / drainpoint S, sifoni della rete
di scarico (Firenze Bampi, per turca, piovana e PE Geberit), sifoni per lo scarico condensa dei climatizzatori
(Tecnosystemi, Tecnogas) e del gruppo di sicurezza (Caleffi 319, Watts SIF), ricambi Geberit (corpi sifone, tubi ad
immersione, vaschette, flange, anelli di centraggio).

## Che cosa dice la ricerca online

* **ETIM** ha una classe per i sifoni degli apparecchi:
  [EC010195 «P, S, beaker siphon»](https://viewer.etim-international.com/class/EC010195?lang=en-GB) (gruppo «Inlet and
  outlet fittings»; sinonimi bidet trap, sink trap, washer trap, cup siphon, P-trap, S-trap, water trap). Le caratteristiche
  dicono che cosa resta filtro: **«Shape»** (Cup / P / S / P/S-siphon), materiale, superficie, colore, **«Type of odour
  seal»** (Water / Mechanical / Membrane), DN, misure, «With extra hose socket connection» (l'attacco lavatrice), «With drain
  plug». Gli scarichi a pavimento hanno una classe loro (EC010284 «Floor drain», con «With siphon»).
* **Geberit** (catalog.geberit.it, «Allacciamenti apparecchi»): sifoni per lavabo, per bidet, per lavello, per lavatrice,
  per piatti doccia, per vasche, per orinatoi.
* **Lira** (Linee del CSV): «Sifoni Spazio per lavelli», «Sifoni Spazio Bagno per lavabo», «Sifoni per lavabi e bidet»,
  «Sifoni per lavabo disabili», «Spazio NT Clima».
* **Ghidini** (ghidini-sifoni.it, compatibilità lette per il catalogo): lavabo, bidet, lavabo/bidet, lavello, lavatrice,
  vasca, doccia.

**Conclusione**: per **apparecchio / impianto** (come i produttori); forma (bottiglia, S, tubolare, salvaspazio), 1/2/3 vie,
attacco lavatrice, piletta, materiale, finitura restano filtri (ETIM: caratteristiche).

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Sifone per lavabo / bidet** | sifoni sotto lavabo e bidet: a bottiglia, a S, tubolari, salvaspazio | «lavab», «bidet», «per colonna», Linee Lira «Spazio Bagno» / «lavabi e bidet» / «lavabo disabili», Serie Ercos «Complementi Lavabi»; forme senza apparecchio in giallo | 159 | Ghidini 79, Lira 37, Geberit 18, Tirinnanzi 16, Ercos 6, Piana 3 |
| **Sifone per lavello** | sifoni per lavelli di cucina, 1-2-3 vasche, anche con attacco lavatrice | «lavell», «vasche», Linea Lira «per lavelli» / «Spazio NT», compatibilità «lavello» | 66 (+1) | Lira 33, Ghidini 22, Geberit 9, Tirinnanzi 2 |
| **Sifone per lavatrice / lavastoviglie** | sifoni a incasso o esterni per lo scarico di lavatrice, lavastoviglie, asciugatrice | «lavatric», «lavastovigl», «asciugatric» (non «attacco lavatrice») | 20 (+1) | Ghidini 7, Geberit 6, Tirinnanzi 6, Lira 1 |
| **Sifone per vasca / doccia** | sifoni per piatto doccia e vasca | «doccia», «vasca» (non quella del lavello Lira) | 21 | Geberit 10, Ghidini 9, Ercos 1, Tirinnanzi 1 |
| **Sifone per orinatoio** | sifoni (anche ad aspirazione, con sensori) per orinatoi | «orinat», «orinale», «urinal», compatibilità Geberit «Orinatoi» | 6 | Geberit 5, Tece 1 |
| **Sifone a pavimento / antiodore per pozzetto** | sifoni a pavimento e chiusure antiodore (membrana, tappo, bicchiere) dei pozzetti | «sifone a pavimento», «pozzett», «canalina», «membrana cattura odori», «tappo antiodor», TECEdrain | 18 | Tece 16, Geberit 1, Ghidini 1 |
| **Sifone per WC alla turca e rete di scarico (Firenze, pluviale)** | sifoni sulle tubazioni di scarico: Firenze, per turca, piovana, PE | «Firenze», «turca», «piovana», «pluvial», Linea Geberit «105 PE» | 18 | Bampi 9, Geberit 8, Tirinnanzi 1 |
| **Sifone per scarico condensa / di impianto** | sifoni (anche a secco, anti-odore, anti-insetto) per la condensa e per lo scarico del gruppo di sicurezza | «condensa», «gruppo (di) sicurezza», Linee «Scarico condensa» / «Sifoni antiodore split» | 25 | Tecnosystemi 14, Tecnogas 5, Ghidini 2, Tirinnanzi 2, Caleffi 1, Watts 1 |
| **Parte di ricambio per sifone** | corpi, tubi ad immersione, vaschette, flange, anelli, cestelli, parti a incasso | «corpo sifone», «tubo (ad) immersione», «vaschetta», «flangia», «anello di centraggio», «ricambio cestello», «sifone interno per art.», «parti incasso», «gancio di rimozione» | 22 | Geberit 18, Ghidini 2, Tirinnanzi 1, Tece 1 |
| **Sifone (da precisare)** | sifoni senza apparecchio né forma scritti | — | 7 | Tirinnanzi 5, Ghidini 2 |

## Scelte fatte (senza chiedere)

1. **Per apparecchio**, non per forma: la forma (bottiglia, S, tubolare, salvaspazio) è una caratteristica ETIM («Shape») e
   resta nel nome / filtro; lavabo e bidet insieme (molti sifoni Ghidini sono «per lavabo/bidet», ETIM li tiene nella stessa
   classe).
2. **Forme senza apparecchio** (a bottiglia, a S, tubolare, salvaspazio, «crea spazio», «visual», tondo / quadrato, con
   tappo laterale / posteriore): nel tipo lavabo / bidet **in giallo** (sono le forme dei sifoni da lavabo, ma l'apparecchio
   non è scritto).
3. **L'attacco lavatrice di un sifone da lavello** resta una caratteristica (ETIM «With extra hose socket connection»): i
   sifoni Ghidini «1/2 vie attacco lavatrice» con compatibilità «lavello» stanno nel lavello, sicuri.
4. **Gli scarichi a pavimento veri** (Geberit Varino, «sifone per docce a filo pavimento», piletta a pavimento Ghidini)
   restano in «Pozzetto / piletta a pavimento» (ETIM «Floor drain», classe diversa); qui solo i sifoni e le chiusure
   antiodore che vanno dentro un pozzetto o una canalina.
5. **Rete di scarico** insieme al WC alla turca: sono sifoni di tubazione (Ø110, PE, Firenze), non sotto un apparecchio da
   bagno.
6. **Condensa e gruppo di sicurezza** insieme: sifoni di impianto (climatizzatori, caldaie, scaldacqua), non di un
   sanitario. Il «Sifone raccogli condensa» GBD della canna fumaria resta in «Scarico condensa per canna fumaria» (regola
   che c'era).
7. **Parti** in un tipo loro: non si montano come un sifone (corpi, tubi ad immersione, flange…); prima erano nella madre in
   giallo («è un sifone?»), ora sicure nel loro tipo.
8. **Restano fuori** (famiglie loro): «Piletta» (pilette sifonate), «Pozzetto / piletta a pavimento», «Adattatore per
   scarico», «Curva di scarico», «Dado per sifone», «Rosone», «Tappo per piletta», «Prolunga per scarico», «Guarnizione per
   scarichi…» (ricambi che nominano il sifone), «Scatola da incasso per climatizzatore» (predisposizioni con sifone),
   «Imbuto di scarico».

## Gialli e «anche»

* **Tirinnanzi** «Sifone con comando catenella senza blocco» (Linea «Ricambi cassette»): è il sifone di scarico di una
  cassetta WC → «Valvola di scarico WC», giallo.
* **Tirinnanzi** «Scarico sifonato …» (5): sifone per lavatrice, anche «Raccordo per lavatrice e lavastoviglie» (dove
  stavano); quello «con doppio portagomma» non scrive «lavatrice».
* **Ghidini** «Sifone a tubo in polipropilene 2 vie con attacco lavatrice» (nessun apparecchio scritto): lavello in giallo,
  anche lavatrice.
* **Lira** «Sifone, soluzione per vasca doppia, Spazio Bagno NT» (Linea «per lavabo disabili»): lavabo in giallo, anche
  lavello; «Sifone bianco 40 + Basket Mini, Spazio 1 NT Evolution» (Linea «Spazio NT», nessuna compatibilità): lavello in
  giallo.
* **Lira** «Scarico per lavabo disabili, uscita Ø40, non tappabile»: lavabo, giallo (regola che c'era: è uno scarico, non
  scrive sifone).
* **Geberit** «Sifone due bacinelle Ø1.1/2"x40»: lavello in giallo («lavello» non è scritto); salvaspazio Ø40 senza
  apparecchio (5): lavabo in giallo.
* **Ghidini** sifoni a bottiglia «modello Ghidini» senza compatibilità (3), **Tirinnanzi** sifoni a bottiglia (5),
  **Piana** (3): lavabo in giallo.
* **Ghidini** «Filtro e sifone per canalina doccia»: a pavimento, giallo; **Tecnosystemi** «Terminale antiscarafaggio da
  esterno»: condensa, giallo (regole che c'erano).

## Da rivedere

* «Sifone (da precisare)» (7): Tirinnanzi «Sifone a membrana Ø1.1/2"/1.1/4" femmina», «Sifone ABS con valvola
  antirisucchio», «Sifone doppio estraibile con placca», «Sifurbo completo»; Ghidini «Sifone a tubo con imbuto» (2). Con le
  schede del sito si potrebbe dire l'apparecchio.
* Il tipo lavabo / bidet (159) si potrebbe dividere per forma, ma è una caratteristica: meglio un attributo (candidato
  «forma del sifone»: bottiglia, S, tubolare, salvaspazio), oggi scritto nel nomeV2.
