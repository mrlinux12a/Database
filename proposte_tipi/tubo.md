# Famiglia «Tubo»: proposta di tipi (2026-11-27)

**Applicata il 2026-11-27** con le 4 scelte consigliate qui sotto (risposta dell'utente: «Sì, applica»). Regole in
`arricchimento/tipi/tubo.py` (in `MODULI`), metodo in CLAUDE.md «Famiglie divise in tipi». Come è andata:
* tipi e numeri come nella tabella qui sotto; canne fumarie e canali dell'aria un tipo ciascuno (rigido / flessibile resta
  un filtro); i 124 pezzi che non sono tubi da impianto nelle famiglie che c'erano già;
* `famiglie_comuni.py`: `^(?:kit )?tubi? di cacciata` → `tub[oi]` (6 tubi di cacciata Bampi) e la regola dei tubi di carica
  con `rubinett[oi]`, `r410a`, `r32` (11 Tecnosystemi Toolsplit); provate prima su tutti gli articoli: spostano solo questi 17;
* controllo: fotografia codice|famiglia|giallo/anche di tutti i 44.372 articoli prima e dopo: cambiano solo i 1.354
  articoli di «Tubo» e i 4 flessibili gas Teco RTD (da «anche Tubo» ad «anche Tubo per gas»); secondo giro di
  `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` invariato (32 frasi su 33);
* pagina web: la scheda «Tubo» raccoglie i 15 tipi e, come fa «Tappo» con «Tappo per piletta», anche le famiglie senza
  madre che cominciano con «Tubo» (Tubo isolante, Tubo di cacciata, Tubo per lavatrice, Tubo flessibile per vuoto e carico…):
  23 schede, 1.727 articoli;
* riesportati i 18 cataloghi toccati.

L'elenco articolo per articolo della prova (tipo proposto, giallo sì/no, «anche») è in [tubo_articoli.csv](tubo_articoli.csv)
(si apre con Excel, separatore `;`). Testo della proposta (prima dell'applicazione):

## Che cosa c'è dentro oggi

1.354 articoli di 18 cataloghi, 191 nomeV2 diversi, tutti in un solo tipo (più 4 flessibili gas Teco che ci stanno
«anche»). Il catalogo più grande ha solo il 15%: GBD SPA 207, Geberit 172, Aquatechnik 149, Giacomini 113, Eurotis 99, Air
Control 98, Raccorderie Metalliche 95, Bampi 92, Tece 91, Tecnosystemi 85, Ghidini 61, Tecnogas 37, K-Flex 25, Tirinnanzi
14, Effebi 11, Piana 3, Fischer 1, Lira 1.

Insieme ci sono: elementi e tubazioni delle canne fumarie, canali dell'aria (Spyro e flessibili), tubi di scarico in PP e
PE, tubi della condensa, tubi in rame per i condizionatori, multistrato, PE-X / PE-RT per il radiante, PP-R, inox / acciaio
zincato / cupronichel a pressare, CSST, tubi preisolati per il solare, tubi per il gas, e circa 125 pezzi che **non sono
tubi da impianto**: canotti dei sifoni, tubi di cacciata, tubi ad immersione dei sifoni, tronchetti filettati, tubi di
carica per i condizionatori, ricambi Geberit.

## Che cosa dice la ricerca online

* **ETIM** tiene i tubi nel gruppo «Pipes» (EG015530) e li divide per **materiale**:
  [EC010882 «Plastic pipe, smooth»](https://viewer.etim-international.com/class/EC010882?lang=en-GB) (PE, PP, PP-R, PE-X,
  PVC; tra i sinonimi anche «drainage pipe», «sewer pipe», «heating pipes», «PPR pipe»),
  [EC010225 «Multi-layered pipe, smooth»](https://viewer.etim-international.com/class/EC010225?lang=en-GB),
  [EC011386 «Steel pipe»](https://viewer.etim-international.com/class/EC011386),
  [EC010950 «Stainless steel pipe»](https://viewer.etim-international.com/class/EC010950?lang=en-US),
  [EC011533 «Copper pipe»](https://viewer.etim-international.com/class/EC011533),
  [EC011303 «Cast-iron pipe»](https://viewer.etim-international.com/class/EC011303?lang=en-GB),
  [EC011704 «Pre-insulated plastic pipe»](https://viewer.etim-international.com/class/EC011704?lang=en-GB) (sinonimo «tube
  system for solar appliance»), [EC010851 «Drainage-/infiltration pipe»](https://viewer.etim-international.com/class/EC010851?lang=en-GB)
  (tubi forati di drenaggio). Diametro, spessore, SDR, colore, isolamento, pressione, temperatura sono **caratteristiche**.
* Le **canne fumarie** e i **canali dell'aria** sono in un altro gruppo: [EC011299 «Single-walled flue gas pipe»](https://viewer.etim-international.com/class/EC011299),
  [EC010899 «Concentric flue gas/air supply pipe»](https://viewer.etim-international.com/class/EC010899),
  [EC011444 «Round air duct»](https://viewer.etim-international.com/class/EC011444?lang=en-US) (sinonimo «spiral pipe»).
  Non c'è una classe ETIM per il CSST né per il «tubo per gas» (il gas è una certificazione, SVGW / DVGW).
* I **cataloghi** dividono per sistema (Linee del CSV: «Tubazioni per distribuzione idraulica», «Sistema Giacogreen in PP-R»,
  «Inoxpres Tubo», «Steelpres Tubo», «Tubi CSST Eurogas», «Tubi rame isolati», «Tubo scarico condensa», «Silent-PP»…).
* **Aquatechnik Multi-Calor**: il catalogo non scrive il materiale; la pagina HTML del catalogo Aquatechnik
  ([pinaxo, Safety / Safety-Plus pag. 8 «Materiali di base»](https://bertani.pinaxo.com/public/5bd03bc1be395e5374c346374e81a5fa/aquatechnik-safety-safetyplus/8))
  dice «multilayer multi-calor and multi-eco pipes», con lo strato intermedio in alluminio → **multistrato** (anche Isoline /
  Isoline-Plus, che il catalogo scrive «Multi-Calor Isoline tubo»). Il **Multi-Gas** non è descritto in nessuna pagina letta:
  va solo nel tipo «per gas».

**Conclusione**: come per i raccordi e le valvole, prima l'**impianto** (canna fumaria, canali dell'aria, scarico, condensa,
impianti frigoriferi, solare, gas), poi per le tubazioni dell'acqua il **materiale / sistema** come ETIM. Un tubo di
impianto con il materiale scritto sta **anche** nel tipo del materiale (gas multistrato, rame per i condizionatori, Twin
Solar in inox corrugato). I pezzi che non sono tubi da impianto vanno nelle **famiglie che ci sono già**.

## Tipi proposti

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli | Cataloghi |
|---|---|---|---:|---|
| **Tubo per canna fumaria** | elementi diritti e regolabili, tubazioni flessibili per intubamento, coassiali | catalogo GBD, Linee monoparete / doppia parete / coassiali | 207 (14 gialli) | GBD 207 |
| **Tubo per canali dell'aria / VMC** | Spyro zincato, flessibili PVC / alluminio / isolati, EPP / EPS | Linea «Distribuzione aeraulica», «per VMC» | 99 | Air Control 98, Giacomini 1 |
| **Tubo per scarico** | tubi a 1 / 2 bicchieri in PP, Silent-PP, PE-HD per acque reflue | Linee Bamplast PP-tech, Silent-PP, «105 PE»; fluidi «reflue»; «tubo di scarico» | 196 (6 gialli) | Geberit 105, Bampi 85, Tece 6 |
| **Tubo per scarico condensa** | tubi della condensa dei condizionatori, tubi Ø4x6 delle pompe | Serie «scarico condensa», «pompe con serbatoio», «condensa» nel nome | 50 | Tecnosystemi 32, Tecnogas 18 |
| **Tubo per impianti frigoriferi** | rame isolato singolo / accoppiato, verghe crude, Fastpipe | Linee Condizionamento / Smart Clima | 59 (+40 anche in rame) | Tecnosystemi 40, Tecnogas 19 |
| **Tubo preisolato per solare termico** | doppio tubo inox corrugato preisolato con cavo (Twin Solar), tubo inox accoppiato | «solar» nel nome o nella Linea | 27 (1 giallo; +25 anche CSST) | K-Flex 25, Tecnosystemi 2 |
| **Tubo per gas** | multistrato gas giallo, CSST Eurogas, PVC per metano / GPL UNI-CIG 7140 | fluidi «gas», Multi-Gas, Eurogas, «per gas / metano / GPL» | 54 (+5 anche) | Eurotis 28, Aquatechnik 13, Tece 9, Tirinnanzi 4 |
| **Tubo multistrato** | PE-RT / Al / PE-RT, PEX-Al-PEX, nudi, isolati, in guaina | «multistrato», materiale «…/Al/…», Multi-Calor | 188 (+9 anche: i TECEflex gas) | Tece 59, Geberit 47, Giacomini 42, Aquatechnik 40 |
| **Tubo in PE-X / PE-RT** | radiante e distribuzione, con barriera EVOH, in guaina, preisolati | PE-X, PEX, PE-RT nel nome o nel materiale | 72 | Giacomini 55, Tece 17 |
| **Tubo in PP-R (polifusione)** | PP-R, PP-RCT fibrorinforzati (Faser), Fires, Rain-Water | PP-R / PP-RCT / polipropilene random; Fusio-Technik, Giacogreen | 105 | Aquatechnik 96, Giacomini 9 |
| **Tubo corrugato in acciaio inox (CSST)** | CSST nudi, rivestiti, tubazioni pronte Euroklima | «CSST», «giunto corrugato» | 71 (1 giallo; +53 anche) | Eurotis 71 |
| **Tubo in acciaio inox** | Inoxpres 316L / 304L / ferritico | materiale acciaio inox, gamma Inoxpres | 55 | Raccorderie Metalliche 55 |
| **Tubo in acciaio al carbonio / zincato** | Steelpres zincato, zincato VdS, rivestito PP | gamma Steelpres | 30 | Raccorderie Metalliche 30 |
| **Tubo in rame / cupronichel** | Marinepres cupronichel; anche i rami per condizionatori e i rotoli in rame | «rame», «cupronichel» | 10 (+44 anche) | Raccorderie Metalliche 10 |
| **Tubo (da precisare)** | il testo non dice che tubo è | il resto | 7 | Geberit 3, Tirinnanzi 3, Giacomini 1 |

Totale nei tipi 1.230; gli altri 124 vanno nelle famiglie che ci sono già (sotto). Forma (rigido / flessibile), barra /
rotolo, isolato / nudo, misura, SDR, colore restano filtri.

## Falsi amici: nelle famiglie che ci sono già (124 articoli)

| Va in | Articoli | Che cosa sono | Perché |
|---|---:|---|---|
| **Canotto per scarico** | 64 (15 gialli) | Ghidini «Tubo con battente / a squadra / curvo / eccentrico / ottone cromato» Ø26-40, Pipeflex e flessibili (giallo); Geberit «Tubo d'uscita / ingresso per sifone» (giallo); Lira «Tubo in ottone 40 x 90» (giallo) | sono i tubi dei sifoni, come i «Tubo squadra / a gomito» di Piana che sono già lì |
| **Tubo di cacciata** | 15 (2 gialli) | Bampi «Tubo di cacciata WC / alto» (6), Tirinnanzi «Tubo bianco / cromato … per cassette», «per turca», «telescopico 45°» (7), Geberit «Tubo PVC con manicotto Ø44» (giallo), Ghidini «Tubo scarico cassetta 55°» (giallo, anche canotto) | Bampi: la regola `tubi? di cacciata` di `famiglie_comuni.py` prende solo «tubi», non «tubo» (errore da correggere); Tirinnanzi: la regola cerca «tubo bianco» nel nomeV2, che è solo «Tubo» |
| **Tubo flessibile per vuoto e carico** | 11 | Tecnosystemi Toolsplit «Tubo flessibile singolo blu … per gas R410A, R32» | gli stessi con R407C sono già lì; la regola cerca «rubinetto» (non «rubinetti») e «R22» (da correggere: `rubinett[oi]`, `r410a`, `r32`) |
| **Vite prolungata / tronchetto** | 11 (gialli) | Effebi «Tubo filettato lunghezza 40 mm», Tof Link 283 / B3531A | sono tronchetti filettati, come Oter 650-N e RM 600 |
| **Tubetto di collegamento** | 8 (5 gialli) | Piana «Rotolo tubo in rame cromato Ø10-14», Giacomini R194 / R541N «Tubo collegamento cromato» (giallo) | come «Tubetto in rotoli» e «Tubetto rame cromato» di Tirinnanzi; R541N e Piana anche in «Tubo in rame» |
| **Sifone** | 7 (gialli) | Geberit «Tubo (ad) immersione per sifone doccia / scarico a pavimento» | ricambi dei sifoni (la compatibilità del sito: «Sifoni doccia d90»…) |
| **Flessibile** | 4 | Geberit «Tubo flessibile corazzato attacchi 1/2», «Tubo flex DN13 dado 1/2"» | flessibili di collegamento |
| **Pulsante di scarico WC** | 2 (gialli) | Bampi «Tubo pneumatico 210 cm», Geberit «Tubo di protezione» (compatibilità: comandi WC pneumatici) | come Tirinnanzi «Tubo per pulsanti pneumatici» |
| **Valvola di scarico WC** | 1 (giallo) | Geberit «Tubo del troppopieno telescopico … Tipo290» | come i «Tubo troppopieno» Tirinnanzi |
| **Barra filettata** | 1 (giallo) | Fischer «Tubo filettato G 1/2", lunghezza 2 m» | come «Barra filettata G» Fischer e «Barra filettata Ø1/2"» Piana |

Restano «da precisare» (il testo non basta): Geberit «Tubo di collegamento completo», «Tubo per aria mt 3», «Tubo vuoto ac
doppio universale Sigma8 e Sigma12»; Tirinnanzi «Tubo con protezione eps», «Tubo flessibile 2004/2012», «Tubo flessibile
Unibox» (la scheda del sito dice solo «Per cassette: Unibox, PVC»); Giacomini «Tubo di ricambio Ø8x1 mm lunghezza 800 mm».

Lasciati come sono (famiglie loro, nessun cambio): «Tubo isolante» K-Flex (guaine isolanti), «Tubo di rivestimento» (Blech),
«Tubo flessibile di protezione per tubazioni», «Tubo per lavatrice», «Tubo sfioratore», «Compensatore di dilatazione»,
«Canale per VMC» (canali piatti: ETIM li tiene a parte dai tondi).

## Indecisi e doppi (in giallo / «anche»)

* **Gas**: i TECEflex gas (multistrato) e i CSST Eurogas sono nel tipo per gas e **anche** nel tipo del materiale; il
  Multi-Gas Aquatechnik solo nel gas (materiale non scritto); il giunto corrugato Eurotis «per acqua e gas» è CSST in giallo,
  anche gas; i 4 flessibili gas Teco RTD restano in «Flessibile» e stanno anche nel tipo per gas (oggi stanno anche in Tubo).
* **Rame per condizionatori** (Tecnosystemi, rame scritto): impianti frigoriferi, anche rame. I Fastpipe Tecnogas (materiale
  non scritto) solo nei frigoriferi.
* **Twin Solar K-Flex** («tubo anulare flessibile in acciaio inox»): solare, anche CSST.
* **Tece «Ricambio tubo di scarico con estrazione odori DN50 / DN70»** (TECEbox): scarico in giallo (ricambi del modulo WC).
* **Elementi regolabili GBD**: restano gialli come oggi (regola di `famiglie_comuni.py`).

## Da decidere

1. **I tipi vanno bene così?** Prima l'impianto, poi il materiale (come ETIM); il gas a parte con «anche» nel materiale.
2. **I 124 pezzi che non sono tubi da impianto** vanno nelle famiglie che ci sono già (tabella sopra)? In particolare i 64
   tubi dei sifoni Ghidini in «Canotto per scarico».
3. **Canna fumaria e canali dell'aria**: un tipo ciascuno (proposta: rigido / flessibile resta un filtro) o divisi in due?
   Canne fumarie 161 rigidi + 46 flessibili per intubamento; canali dell'aria 38 rigidi (Spyro, EPP/EPS) + 61 flessibili.
4. **Correggere due regole di `famiglie_comuni.py`** che oggi sbagliano (proposta: sì): `^(?:kit )?tubi? di cacciata` →
   `tub[oi]` (prende i tubi di cacciata Bampi) e la regola dei tubi di carica Tecnogas/Tecnosystemi (`rubinett[oi]`,
   `r410a`, `r32`). Con le due correzioni e il modulo cambiano solo gli articoli di «Tubo» (si controlla con la fotografia
   codice|famiglia|giallo di tutti gli articoli prima e dopo).
