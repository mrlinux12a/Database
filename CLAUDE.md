# CLAUDE.md — come lavorare un catalogo in questo progetto

Questo progetto trasforma i cataloghi dei fornitori (un CSV ciascuno) in dati ordinati in PostgreSQL:
per ogni articolo un **nomeV1**, un **nomeV2** e un insieme di **attributi**. Lo scopo finale è cercare gli articoli
**per famiglia** (prima si sceglie la famiglia, poi si filtra per attributi) fino a trovare l'articolo giusto.
Tu lavori su **un catalogo** e consegni un file; non tocchi il database di nessun altro.
Leggi anche `README.md` (struttura, tabelle, esempio completo con Air Control).

## Che cosa si produce per ogni articolo

| Campo | Cosa è |
|---|---|
| **nomeV1** | Il nome più semplice e completo: descrizione del catalogo ripulita (abbreviazioni sciolte, refusi corretti, maiuscole giuste, modelli in maiuscolo) che **contiene anche le specifiche**. Es. `Plenum bocchetta PSF 1000x30 mm, 1 attacco Ø150 posteriore, per cartongesso`. |
| **attributi** | Una riga in `materiale_attributo` per ogni valore **trovato** (elenco in `arricchimento/attributi.py`, ~50 attributi: pressione, temperatura, tensione, materiale, dimensioni, Ø, DN, PN, colore, normativa, grado IP, compatibilità, EAN, …). |
| **nomeV2** | nomeV1 **senza** le informazioni che l'articolo ha già come attributo (lo calcola `arricchimento/v2.py`, non a mano). Articoli con nomeV2 uguale = stessa famiglia candidata. |
| **famiglia** | Tipo di prodotto (`famiglia`, lista **controllata e condivisa tra cataloghi**: «Griglia di ripresa», «Plenum», …). Si propone da nomeV2 con `proponi_famiglie.py`; la decide una persona. |
| **attributo candidato** | Testo che resta nel nomeV2 e si ripete su molti articoli = possibile nuovo attributo (poi nomeV3). Lo propone `proponi_attributi.py`; lo approva una persona. |

## Regole che non si discutono

1. **Mai inventare.** Un valore entra solo se è scritto nella descrizione, nel codice o in una fonte che hai davvero letto.
   Se non lo trovi: **nessuna riga** (niente NULL, niente «n.d.», niente valori «probabili»). Se due fonti si contraddicono, non inserire il valore e segnalalo.
2. **Ogni valore ha la sua origine** (`comuni.ORIGINI`): `descrizione` (testo del catalogo), `codice` (lettere/cifre del codice),
   `sito` (scheda del produttore, vale per la famiglia), `web` (scheda di un costruttore terzo). Per `sito` e `web` è obbligatoria la `fonte` = indirizzo della pagina in cui hai letto il valore.
3. **Ricerca per famiglia, non per codice.** Cercare online ogni singolo codice rende poco e costa molto. Meglio: leggere bene descrizione e schema dei codici, trovare le pagine/schede di famiglia del produttore (HTML), e collegare i codici alle famiglie.
   Un valore di scheda vale per il codice solo se la scheda lo dice per quella famiglia (es. «senza A finale = bianco standard», non «tutte le griglie sono bianche»).
4. **Non lasciare che un attributo venga inferito dal nome del prodotto** (es. non dedurre il materiale da «tubo flessibile» se non c'è scritto).
5. **Ambiguo = lascialo com'è nel nome** e non farne un attributo (es. «M-m» che può voler dire due cose, numeri finali senza unità).
   **E scrivi l'ambiguità** (richiesta dell'utente, dal 2026-11-23, per ogni catalogo): il modulo ha un dizionario
   `AMBIGUE = {cod_fornitore: ["frase", ...]}` che `analizza` riempie per OGNI ambiguità tra nome e attributi — misure o
   sigle lasciate nel nome perché non si sa che cosa sono, unità prese per buone dalle sorelle, contraddizioni (catalogo/sito,
   catalogo/sorelle) con il valore non inserito, nomi diversi tra catalogo e sito. Una frase dice che cosa è ambiguo e che cosa
   si è fatto («lasciato nel nome», «valore non inserito», «preso in mm come le sorelle»). `arricchisci.py` le scrive nella
   tabella `ambiguita` e l'articolo va **anche** nella famiglia «Ambiguità» (resta nel suo tipo; `arricchimento/ambiguita.py`);
   la pagina web mostra il testo in giallo sulla scheda e nel dettaglio (la vista a tabella è stata tolta il 2026-12-08: i
   risultati sono solo a schede); l'esportazione le porta con sé.
   Esempio completo: `cataloghi/oter.py` (`AMBIGUE`, `AMBIGUI_NEL_NOME`, `_ambiguita`) e `oter_fonti.ambiguita_sito`.
   Il modo piu' semplice (usato dal 2026-11-23 in tutti gli altri 10 moduli): in fondo al modulo un blocco con
   `AMBIGUI = [(regex sul nomeV1 | funzione(cod, nome, at), "frase con %s"), ...]` e un `analizza` che chiama quello vecchio e
   poi `ambiguita.registra(AMBIGUE, cod, nome, at, AMBIGUI)`. `registra` aggiunge da sola le **regole comuni** sul nomeV2:
   misure «AxB» senza unità, «L./H./Sp./D.» senza unità, Ø rimasti senza attributo, grandezze con unità rimaste nel nome (non
   quelle con il nome davanti: «profondità 30 cm», «lunghezza di lavoro 100 mm», «Kv 3,9 m³/h»); `ambiguita.SCALA` = scale
   degli strumenti; `testi={"diametro": "…"}` per dire meglio che cosa sono i Ø del catalogo (ricambi Effebi, accessori
   Giacomini); `salta=("diametro",)` per non usare una regola comune. Prova senza scrivere: `arricchisci.py --prova` stampa
   quanti articoli/frasi. Totale al 2026-11-23: 2.415 articoli in «Ambiguità», 3.018 frasi (Watts 669, Effebi 399, Fischer 359,
   Oter 325, Air Control 310, Giacomini 298, Caleffi 221, Eurotis 156, Lira 142, Teco 69, Aquatechnik 55, Georg Fischer 11, Sentinel 4); poi K-Flex 89 articoli, Bampi 76 articoli (91 frasi), Neoperl 200 articoli (201 frasi), Euroacque 58 articoli (59 frasi), Piana 58 articoli (60 frasi), GBD SPA 161 articoli (163 frasi), Ercos - Ponsi 129 articoli (135 frasi), Raccorderie Metalliche 421 articoli (445 frasi), Tecnogas 195 articoli (219 frasi), Tece 50 articoli (53 frasi), Tecnosystemi 140 articoli (149 frasi), Plasson 118 articoli (120 frasi), DAB Pumps 73 articoli (75 frasi), Geberit 219 articoli (232 frasi) e Giuseppe Tirinnanzi 677 articoli (805 frasi).
   Frasi che si scoprono solo dentro `analizza` (es. quali sigle non spiegate ha quell'articolo): `neoperl.py` le mette in una
   lista `AMB_LOC` svuotata a ogni articolo e le passa a `registra` come regole-funzione.
6. **Nessun download di file senza il permesso dell'utente** (PDF, listini, cataloghi): chiedi prima, dicendo nome, fonte e dimensione. Pagine HTML e ricerche sì. Scraping educato: pausa tra le richieste (≥0,5 s), User-Agent generico, rispetta robots.txt.
7. **Niente dati personali o commerciali nelle richieste esterne** e niente prezzi/sconti nei file che consegni.
8. **Non modificare `arricchimento/attributi.py`** (la lista condivisa degli attributi) né i moduli di altri cataloghi. Un attributo che manca lo proponi (vedi sotto), non lo aggiungi.

## Stato del progetto (aggiornare a ogni catalogo finito)

* Fatto: **Air Control SRL** (modulo di riferimento `cataloghi/air_control_srl.py` + `parse.py`, `sito.py`, `web.py`).
* Fatto: **Aquatechnik** (2026-11-18, 1.408 articoli, 1.407 con almeno un attributo; modulo `cataloghi/aquatechnik.py` + dati di famiglia dal sito in `cataloghi/aquatechnik_fonti.py`). Per i cataloghi i cui nomi non hanno virgole, `proponi_attributi.py --parole` propone parole e coppie di parole (solo quelle che distinguono articoli con lo stesso nome base; rilanciandolo toglie i vecchi candidati ancora «proposto» non più validi). Sulla pagina web il filtro per valore (faccette) permette di restringere per attributo dopo la famiglia. Il modulo riceve anche Linea/Serie del CSV (`VUOLE_RIGA = True`): la gamma (tipo_base) viene dalla Linea.
* Fatto: **Caleffi** (2026-11-18, 3.860 articoli, 3.768 con almeno un attributo, 11.862 valori, 286 famiglie provvisorie; modulo `cataloghi/caleffi.py` + dati dal sito in `cataloghi/caleffi_fonti.py`). Il numero iniziale della descrizione è la serie Caleffi → `tipo_base` «serie 127» (in fondo al nomeV1, tolta dal nomeV2); i nomi di gamma (Solar, Autoflow, Dynamical…) vanno dopo il tipo di prodotto. Le pagine it-it di caleffi.com davano 502: usate le pagine en-int, un fatto vale solo per i codici elencati nella pagina. `v2.py` esteso (DN, bar/mbar, °C e l/min a intervallo, VA, Hz, vie, interasse, litri, coibentato, derivazioni): ha cambiato 15 nomeV2 di Air Control (miglioramenti, applicati il 2026-11-18 con famiglie rifatte: stessi totali, 162 famiglie).
* Fatto: **Watts** (2026-11-19, 703 articoli, 1.881 valori, 688 con famiglia; modulo `cataloghi/watts.py` + `watts_fonti.py` con i dati di VST e MG1-INOX 63 dalle pagine watts.eu/it). La sigla iniziale è il **modello** Watts → `tipo_base` «modello SV» in fondo al nomeV1; le scale di manometri/termometri restano nel nome (manca un attributo «campo di misura»: proposto, come «attacco radiale/posteriore»). Primo catalogo smistato con `smista_famiglie.py` (A 210 articoli in tipi esistenti, B tipi nuovi in famiglie che c'erano, C famiglie nuove) e segnato con `segna_nuove.py`: 24 famiglie/tipi nuovi con la barretta rossa (Manometro, Termometro, Termomanometro, Sonda, Pressostato, Cronotermostato raccolgono anche gli articoli di Caleffi che erano senza famiglia). `v2.py`: «lunghezza N mm/cm/m» prima della misura sola, capillare, G3/8", MHz (applicato anche a Caleffi e Aquatechnik: 21 nomeV2 migliorati, regressione 0).
* Fatto: **Giacomini** (2026-11-20, 1.758 articoli, 6.764 valori di cui 431 dal sito, 1.649 con famiglia in 61 famiglie, 173 candidati; modulo `cataloghi/giacomini.py` + `giacomini_fonti.py` con i dati di R250D, R910, R850, R999, R553FK, R18, R551, R978 dalle pagine HTML it.giacomini.com/prodotto/…, nessun PDF). La prima parola (R553fk, Rm154-g, 315) è il **modello** → `tipo_base` «modello R553FK»; «Ø3/4"e» = eurocono (nel nome «Ø3/4"E», `tipo_raccordo` «eurocono»); «a compressione», «a pressare» e «per gas» anche dalla colonna Serie (`VUOLE_RIGA`). `v2.py`: «E» dopo il pollice, «1 derivazione», «spessore isolante N mm», dimensioni con intervallo e in cm/m (regressione 0). Famiglie: 24 nuove con barretta rossa (pannelli isolanti / radianti in cartongesso, cassette e supporti per collettori, «Testa termostatica / comando termostatico» che raccoglie anche i comandi termostatici di Caleffi…). Contraddizione lasciata fuori: lunghezza di R999GY140/150/163 («Barra 25m» nella descrizione, «barre da 5 m» sul sito).
* Fatto: **Effebi** (2026-11-23, 2.811 articoli, 2.805 con almeno un attributo, 17.907 valori di cui 5.487 dal sito, 2.741 con famiglia in 43 famiglie, 153 candidati; modulo `cataloghi/effebi.py` + `effebi_fonti.py` con i dati di famiglia dalle pagine HTML **effebi.com**/ita/prodotti/… — effebi.it è solo la pagina predefinita di Apache con certificato non valido). Prima di Valvola/Raccordo/Gomito… c'è **gamma + modello** («Total 0121», «Tof Link 529/OT», «Effebi-Solder HR5131») → `tipo_base` in fondo al nomeV1. «Con Leva Alluminio Nera» → comando «leva in alluminio» + colore (della leva, non materiale della valvola). Le pagine valvole elencano gli «Art.»: il codice ci entra solo se comincia con l'Art. **e** la gamma della descrizione è quella della pagina (01020004P Tof Push non è l'Art. 0102 Total; Aster 1079R… non è la Venus 1079); i raccordi per gamma. `v2.py`: filetto `1/2"G`/`"R` dopo il pollice e `filettatura` tolta dal nome (regressione 0). Famiglie: regole Effebi in cima a `COMUNI` (Barilotto, Portagomma, Nipplo, Prolunga ≠ «Prolunga stelo / leva per valvola», Riduttore manuale per valvola ≠ Riduttore di pressione, Guarnizione, Kit di connessione per attuatore…); 3 attrezzi Aquatechnik «prolunga lega/matrice» in `ESCLUSI`. Contraddizione lasciata fuori: la pagina Galaxy elenca anche gli Art. 1041/1042/1051/1052 della Venus (temperature diverse).
* Fatto: **Fischer** (2026-11-23, 1.292 articoli, 1.283 con almeno un valore (840 oltre alla gamma), 2.647 valori di cui 199 dal sito, 1.071 con famiglia in 46 famiglie, 22 «famiglie da approvare» (100 articoli), 16 candidati; modulo `cataloghi/fischer.py` + `fischer_fonti.py` con i dati delle tabelle HTML di fischer.it per **Art.-Nr.** = codice fornitore senza zeri: punte Quattric II / SDS Plus II Pointer V, ancoranti FAZ II Plus e FBN II). Catalogo di fissaggi, non idraulico: la descrizione e' quasi solo la **sigla** (SX Plus, FBN II, FRS…) → `tipo_base`; il tipo di prodotto non scritto viene da una tabella di sigle (tipo scritto negli articoli fratelli o Serie/Linea del CSV). «M10», «M8/M10» → `attacco` (nuova regola in `v2.py`, anche «1/2" / M10» e «SDS Plus»); sigle di 2 lettere maiuscole di `tipo_base` ora tolte dal nomeV2 (`v2.py`, sensibile alle maiuscole). Falsi amici in `famiglie_comuni.py` (blocco Fischer in cima): Collare → «Collare di fissaggio» (con Air Control, non il collare a saldare di Aquatechnik), Manicotto RD/VM → «Manicotto per barra filettata», Tappo TTP/AK/FEC → «Tappo di copertura», Dado, Profilo FUS, Flangia, Pistola. Contraddizioni lasciate fuori: Quattric II 549922/549929/549927 (lunghezza totale 160/260/310 nel catalogo, 165/265/315 sul sito); Bn 3,6x150 «Transparent» nella Serie «Fascette Bn Bianche» (nessun colore).
* Fatto: **Eurotis** (2026-11-23, 303 articoli, tutti con almeno un attributo, 2.016 valori di cui 430 dal sito, 303 con famiglia in 11 famiglie, 5 candidati; modulo `cataloghi/eurotis.py` + `eurotis_fonti.py` con i dati di famiglia dalle pagine HTML eurotis.it e dal catalogo Eurotis 2025 sfogliabile su pinaxo.com, nessun PDF). Tubi CSST inox (Eurowater/Eurogas/Euroklima → `tipo_base`), raccordi a cartella e a pressare E-Press (gamma dalla Serie del CSV, `VUOLE_RIGA`), guarnizioni piane (Klingersil C4324, AFM34, Centellen… → `tipo_base`). Il kit Unipress ha sul sito la tabella dei codici (DN12, G 1/2). `v2.py`: «Rp» dopo il pollice, «DN32x25x32», «Ø esterno 14 mm» (regressione 0). Famiglie: regole Eurotis in cima a `COMUNI` (falsi amici: Dado/Vite del sistema a cartella ≠ bulloneria Fischer; Guaina termoretraibile ≠ pozzetto Watts); 4 tipi nuovi con barretta rossa. Lasciati nel nome: sigle W-1P/1P/R-1P, Fg/Mr/Frp, TFA/TFG (non spiegate dal sito); E-Press «Dn32x1/4"», «Dn25x1/4"» (3 codici: probabile 1.1/4" troncato, niente attacco). Non usati: spessore dal DN32 in su (tabella 0,35 mm contro «0,3 mm» delle pagine), temperature Euroklima (etichette non certe).
* Fatto: **Teco** (2026-11-23, 276 articoli, 249 con almeno un attributo (i 27 senza sono ricambi senza dati: placche manutenzione, kit Teco-control, chiavi, moduli), 1.349 valori di cui 538 dal sito, 272 con famiglia in 37 famiglie, 0 candidati; modulo `cataloghi/teco.py` + `teco_fonti.py` con i dati di famiglia dalle pagine HTML **tecosrl.it**/catalogo/… — www.teco.it ha il certificato di un altro sito). La gamma all'inizio della descrizione (Fastec, K4.0, K4CC Mono, K-Bloc CK3, 164, Ultra, T4, T4E, E100, K2.2, G2 Punto Arancio, G4, Firebag, GST, RK…) → `tipo_base` in fondo al nomeV1; F13/F14 = connessione Fastec → `attacco` (il sito non dice a che misura corrisponde); «ek» = Eurokonus → eurocono (connessioni della pagina K4.0); «Va Pexal Brass» = Valsir (pagina Fastec multistrato). `v2.py`: sigle di gamma di 2 caratteri lettera+cifra (T4, G2, K2) tolte dal nomeV2, connessione «Fastec F13M x 1/2"» (regressione 0). Famiglie: regole Teco in cima a `COMUNI` (falsi amici: valvole G5/G6 bitubo/monotubo gas ≠ valvole per radiatori; «Kit comando filomuro» Ultra ≠ «Kit comandi» Air Control; raccordi Firebag → «Dispositivo di sicurezza termica», raccordi GST → «Valvola di eccesso di flusso»; rubinetti 164/Ultra → «Valvola da incasso», kit K4/K2 in giallo); 10 famiglie/tipi nuovi con barretta rossa; 4 articoli senza famiglia (Twin, serratura Key-Click, kit unione valvole, kit utensili). Contraddizioni lasciate fuori: temperatura Ultra (pagina 5÷95 °C, capitolato 70 °C) e K4.2 (95 contro 65 °C). Lasciati nel nome: «Ø16mx1,8» (m = mm o maschio?), «Micro 20"» del motore E100 (il sito dice 24 s/90°), misure delle placche senza unità.
* Fatto: **Georg Fischer** (2026-11-23, 990 articoli, tutti con attributi, 6.824 valori di cui 1.910 da sito/web, 990 con famiglia in 15 famiglie, 16 candidati; modulo `cataloghi/georg_fischer.py` + `georg_fischer_fonti.py`). Raccordi filettati +GF+ in ghisa malleabile (e pochi in acciaio): il numero iniziale è la **figura** +GF+ → `tipo_base` «figura 130R»; «Zincato/Nera» → `finitura`; il codice 770FFFTSS (= numero d'articolo +GF+) dà finitura e misura solo dove la descrizione non le scrive. Le pagine gfps.com del singolo codice caricano i dati con JavaScript: usata solo la pagina di sistema «Raccordi in ghisa malleabile» (EN 10242, filettatura EN 10226-1, solo per gli articoli in ghisa) e la scheda Uponor del 340 zincato (25 bar fino a 120 °C, max 300 °C, origine `web`). «Raccordo tee/croce/nipple/a manicotto» → «Tee», «Croce»… (come le figure sorelle). `v2.py`: la `finitura` toglie anche il femminile/plurale («ghisa zincata», «nera»; ha migliorato 20 nomeV2 di Giacomini, applicati, famiglie invariate). Famiglie: regole Georg Fischer in cima a `COMUNI` (falsi amici: Dado fig. 374 = «Dado per bocchettone», giallo, con il Girello e il dado di Giacomini; «Flangia filettata» ≠ flange di Air Control/Fischer; «Gomito … sede conica» fig. 96 anche in Bocchettone); 4 tipi nuovi con barretta rossa (Pezzo folle, Dado per bocchettone, Flangia filettata, Raccordo di distribuzione). Lasciati nel nome: «L.70/L.100» della figura 526 (lunghezza senza unità), «2/4 fori» delle flange, sede piana/conica, angoli (candidati). Non usati: «zinco idoneo per acqua potabile» (riguarda lo zinco, non il raccordo), «ghisa malleabile a cuore bianco» (il materiale resta «ghisa» come nella descrizione).
* Fatto: **Oter** (2026-11-23, 1.325 articoli, tutti con attributi (1.314 oltre all'articolo), 6.377 valori di cui 1.665 dal sito, 1.324 con famiglia in 52 famiglie, 124 candidati; modulo `cataloghi/oter.py` + `oter_fonti.py` + `oter_fonti_dati.py` generato dalle 354 pagine HTML **oterspa.it**/it/prodotti/… — www.oter.it reindirizza lì). Collari e staffaggi Oterfix, raccordi Aquaoter. Il numero iniziale è l'**articolo** Oter → `tipo_base` «articolo 846» in fondo al nomeV1; la Serie «… Acciaio Inox Aisi 304» dà il materiale (`VUOLE_RIGA`). Ogni pagina del sito ha la **tabella dei codici fornitore** (1.313 su 1.325): materiale, rivestimento interno EPDM/PVC, temperature, filettatura ISO 228/1, norme si collegano codice per codice; le intestazioni delle colonne sono icone (usate solo «Ø», per controllare, e «RAL»). `v2.py`: «spessore N mm»/«altezza N mm» tolti interi (miglioravano anche 49 nomeV2 di Air Control e 5 di Caleffi: applicati e riesportati, famiglie invariate), «RAL 9010», attacco misto «Ø1/2" x M10»/«M10 x M8», `tipo_base` tolto per primo («articolo 133-EPDM»). Famiglie: regole Oter in cima a `COMUNI` (falsi amici: «Vite prolungata»/«Tronchetto» 650-N = tubo filettato, non la vite Fischer né il tronchetto INAIL Watts; «Giunto» 154-01 = connettore per profilati; «Guaina antivibrazione» ≠ pozzetto; «Bandella in tessuto» ≠ bandella forata (preso anche il GWB di Fischer); «Flangia fissaggio parete» = flangia per collare come la CPE di Fischer); 18 famiglie/tipi nuovi con barretta rossa; senza famiglia solo il punzone 806-02. Contraddizioni lasciate fuori: Ø di 84622, 83423, 83409, 83411, 17950 (catalogo ≠ tabella del sito), M00415/M00416 (tubo Ø250/Ø200 contro le sorelle e il sito), finitura 100-C (cromata / nichelata) e 414-415 V (verniciate / plastificate), materiale 178-01 (Serie AISI 304 / sito AISI 316), dati del sito per C1207 (vite autofilettante / vite per calcestruzzo). Nomi diversi dal sito lasciati: 144-06 orizzontale/verticale, 121-03 3 bulloni/4 asole, 406-V telescopiche/schiacciata. Primo catalogo con le **ambiguità scritte**: 304 articoli (325 frasi) anche nella famiglia «Ambiguità»; tolta la guarnizione «PVC» del sito agli 11 collari 1001 «con guarnizione polietilene» (contraddizione): 6.366 valori.
* Fatto: **Sentinel** (2026-11-23, 40 articoli, 38 con almeno un attributo (senza: tubo di torbidità, «Pack box»), 165 valori di cui 75 dal sito, 39 con famiglia in 16 famiglie, 1 candidato da scartare (frase di presentazione); modulo `cataloghi/sentinel.py` + `sentinel_fonti.py` con i dati delle pagine HTML **sentinelprotects.com**/it/catalog/… collegati **codice per codice** (il codice fornitore è il codice Sentinel della tabella della pagina), nessun PDF). Trattamento dell'acqua degli impianti: il modello all'inizio (X100, HX850, Eliminator Vortex500, Jetflush Rapidplus, Calsanit Limescale Remover…) → `tipo_base`; «Bottiglia 1lt / Tanica 20lt / Rapid Dose 250ml» → `confezione`; nei filtri «200ml 3/4" Passo Gas M» → `volume_acqua` (capacità del serbatoio filtrante, dal sito), attacco, maschio/femmina, filettatura «passo gas». La frase di presentazione del catalogo resta nel nomeV1 dopo una virgola. `v2.py`: `volume_acqua` toglie anche «200 ml» (regressione 0). Famiglie: regole Sentinel in cima a `COMUNI` (falsi amici: «Sigillante liquido» per l'acqua dell'impianto ≠ sigillanti Fischer/Aquatechnik; «Tubo di torbidità» = test, non tubo; «Pompa di lavaggio» Jetflush ≠ circolatori; «Riduttore del rumore» = additivo); filtri Vortex in «Defangatore» in giallo; 15 famiglie/tipi nuovi con barretta rossa; senza famiglia il «Pack box Sentinel» (contenuto non scritto). Non usati: dati chimici (pH, dosaggi, punto di congelamento), X910C del sito (altro prodotto), pagine Rapid-Dose (codici diversi dal catalogo), negazioni (X500 non per solare, CalSanit non su zincato).
* Fatto: **Lira SPA** (2026-11-23, 247 articoli, 237 con almeno un attributo (215 oltre alla gamma), 632 valori di cui 137 dal sito, tutti con famiglia in 20 famiglie, 2 candidati («box», «uscita pp»); modulo `cataloghi/lira_spa.py` + `lira_spa_fonti.py` con le tabelle HTML di **lira.com**/index.php/it/prodotti-it/… collegate **codice per codice** (il codice fornitore e' l'«Art.» del sito), nessun PDF). Sifoni Spazio, pilette Basket/Salterello, prolunghe Jolly, raccordi per lavatrice, valvole Durgo/Glu-glu Stop. Descrizioni cortissime e **troncate**, pollici in 4 grafie: il nomeV1 e' scritto **codice per codice** nella tabella `NOMI` (solo testo della descrizione, abbreviazioni sciolte; il tipo non scritto dalla Linea del CSV) e gli attributi si leggono dal nome; la gamma (Spazio 2 New, Spazio Bagno NT, Basket, Jolly, Durgo…) → `tipo_base`. Dal sito: Ø uscita, attacco (colonna «A»), colore (solo dal nome dell'icona, mai dove il catalogo dice «metallizzato»), EN 274 (colonna d'acqua) degli Spazio, foro Ø90 di Basket/Salterello, ABS dei Durgo; sciolti col sito «A/acid» = antiacido, «Per Lav» = lavello, «Basket 2»/«Salterello 2» = uscita 2". `v2.py`: colore «arancio/arancione» (regressione 0). Famiglie: regole Lira in cima a `COMUNI` (falsi amici: Prolunga Jolly ≠ prolunga Effebi, Tappo/Vite per piletta, Tronchetto per sifone ≠ INAIL Watts, Dado per sifone, Valvola di aerazione ≠ sfogo aria, Adattatore per scarico); presi in giallo i sifoni di scarico del gruppo di sicurezza di Caleffi (319) e Watts (SIF); 12 famiglie/tipi nuovi con barretta rossa. Contraddizioni lasciate fuori: viti per Basket (catalogo 42/61/85, sito 32/52/76), Glu-glu Stop A.1500.03 e Spazio 2 9.1275.07/17 (catalogo «40-50», sito Ø50). Lasciati nel nome: «1 gas», «F1» troncati, il «40» dopo la gamma, lunghezze delle prolunghe senza unita' (L230, 40x230: anche sul sito senza unita').
* Fatto: **K-Flex** (2026-11-23, 510 articoli, 508 con almeno un attributo (senza: punteruolo, dosatore), 2.542 valori di cui 708 dal sito e 49 dal codice, tutti con famiglia in 31 famiglie (22 nuove), 1 candidato («2 fili» dei tubi Twin Solar), 89 articoli in «Ambiguità»; modulo `cataloghi/k_flex.py` + `k_flex_fonti.py` con i dati di famiglia dalle pagine HTML **kflex.com**/it/products/… (www.k-flex.com ha il certificato di un altro sito), nessun PDF). Isolanti elastomerici: tubi ST, ST/SK adesivizzati, Solar HT, lastre, Twin Solar (tubi inox preisolati per il solare) e accessori, curve/tee di finitura in PVC, Blech in alluminio, nastri, colle. La gamma (K-Flex ST, ST/SK, Solar HT, Twin Solar, Pack CA 200 W, SE 90 3S, Blech MT500, Alu AA 130 CW, AT 070, K 414…) → `tipo_base` in fondo al nomeV1; «Sp.19» senza unità = mm (sito e lastre «Sp.13mm»); i tubi scritti «60-076» / «25x102 mm» prendono spessore e Ø dal **codice** (2 cifre di spessore + 3 di Ø, uguale nei 140 tubi «Sp.X ØY») solo se i numeri coincidono. Dal sito, per tipo: temperature e Euroclasse di ST tubo / ST lastra / ST-SK / Solar HT (le lastre adesive solo la reazione al fuoco: il sito dice «ST AD», non «adesiva»), materiale Twin Solar, colle K 414/K 420 (policloroprene, colore, temperatura), nastri (FEF, 3 mm, temperature), unità di «H.25» (AT 070), «Sp.0,1» (R 200), «050-0,6-10» (butilico). `v2.py`: «altezza 1 m», «larghezza N mm» (con `dimensioni`), «grigio chiaro», i valori con la virgola decimale non si spezzano più («latta da 2,5 l»; regressione 0). Famiglie: regole K-Flex in cima a `COMUNI` (falsi amici: «Tubo isolante» = guaina isolante ≠ Tubo; curve e tee in PVC/alluminio = «Curva / Tee di rivestimento» ≠ Curva / Gomito e Tee; Blech MT500 = «Tubo di rivestimento»; «Fascia isolante bituminosa» = nastro anticondensa ≠ fascia perimetrale; «Terminale per tubi isolati» ≠ terminale per collettore; «Chiodino in plastica» ≠ chiodi Fischer/Oter); i tubi Twin Solar restano in «Tubo»; presi anche Air Control «Guaina isolante» Ø75/Ø90 (giallo), colle per profili, nastro in alluminio, «Isolina anticondensa» (giallo) e Aquatechnik vernice (giallo) e diluente Safety-Plus. Contraddizione lasciata fuori: spessore della benda vinilica (catalogo «Sp.10mm», sito 0,1 mm). Lasciati nel nome: «Sp.0,6» del Blech (anche il sito senza unità), numero finale delle lastre «H.1mt 14» (m²?), «02-35 60mt» degli ST Plus, «50x50 Sp.25m» dei nastri alluminio (micron?), «Ø168/170». Non usate: temperatura Twin Solar («da 50 °C a +150 °C», segno mancante?), nastri Duct (nomi del sito diversi), conducibilità termica (nessun attributo: candidato possibile).
* Fatto: **Bampi** (2026-11-23, 556 articoli, 539 con almeno un attributo (523 oltre alla gamma), 2.896 valori di cui 1.729 dal sito, 552 con famiglia in 57 famiglie, 17 candidati (angoli, 1/2 bicchieri, lato dell'attacco, esterna/incasso, meccanica/pneumatica, tasti), 76 articoli (91 frasi) in «Ambiguità»; modulo `cataloghi/bampi.py` + `bampi_fonti.py` con i dati di famiglia dalle pagine HTML **bampi.it**/prodotto/… (nessuna pagina ha i codici del catalogo; listino e schede sono PDF, non aperti)). Tre Linee: Bamplast PP-tech (266, regole: la sigla in testa Htb/Htea/Htem… è il **modello** → `tipo_base` «Bamplast PP-tech HTB»; Ø e «L.1000» senza unità = mm perché il sito elenca i diametri in mm e parla del «tubo Ø 110 da 1 bicchiere lunghezza 1 metro»), accessori di scarico (regole per gruppo) e risciacquo WC (tabella `NOMI` codice per codice, come Lira: modello in testa → `tipo_base`, «Per Andromeda/crux» → compatibilità). Dal sito per famiglia: PP-tech (polipropilene PP-H, grigio RAL 7037, EN 1451-1, D-s2 d2, 95/98 °C, guarnizione elastomerica), tagliafuoco (EI 180 EN 1366-3, tubi PP/PE-HD/PVC/ABS: i 14 Ø del manicotto sono quelli del catalogo), EN 13564-1 delle antiriflusso, materiale/dimensioni delle cassette Vela/Multy/Siry/Luna, PE-HD di Bsilent/Uniqua, EN 33 dei telai Heavy/Comby, dimensioni/compatibilità/6 V DC/IP54 delle placche. `v2.py`: volume «6/3 l» (regressione 0). Famiglie: regole Bampi in cima a `COMUNI` (nuove: Braga, Cassetta di scarico WC, Placca di comando WC, Pulsante/Valvola/Leva/Galleggiante… di scarico WC, Telaio per sanitari sospesi, Tubo di cacciata, Manicotto per WC, Morsetto per scarico, Canotto per WC, Banda tagliafuoco, Lubrificante, Smussatore…; falsi amici nel commento del blocco: manicotto spegnifiamma = «Collare antincendio» di Oter, Polo-clip = «Collare di fissaggio», morsetto in gomma ≠ morsetto per travi, canotto WC ≠ canotto del plenum, leva/coperchio/cestello/piletta/campana/servomotore della cassetta WC ≠ quelli di valvole e collettori, «Batteria pneumatica con galleggiante» ≠ batteria). Presi dagli altri cataloghi: lubrificante e grasso per o-ring (giallo) di Aquatechnik in «Lubrificante», sbavatore Aquatechnik in «Smussatore» (giallo), membrana antirumore Fischer in «Materassino disaccoppiante per sanitari» (giallo); Aquatechnik e Fischer riesportati. Senza famiglia: viti di comando, kit adattatore pulsante, distanziali con dado, blocco centrale (pezzi unici). Contraddizioni/ambiguità lasciate nel nome: «REI 180» (catalogo) / «EI 180» (sito), «H.50» dei manicotti tagliafuoco, misure dei tubi di cacciata e delle controplacche senza unità, «H.100» del kit CTUBMA32 (il fratello scrive H.1000), «67°» di BBO090067, «Pneo», «laterale e inferiore» delle Multy, «Braga scagno», «Push Total» (catalogo) / «Push Total Dual» (sito). Non usate: compatibilità della Queen (le due letture del sito non concordano), dati Pulsar e «Pilette e sifoni» (generici).
* Fatto: **Neoperl** (2026-11-23, 565 articoli, 562 con almeno un attributo (559 oltre alla gamma; senza: chiavi PL-RC Y/Z, «Kit Watersaving 50%»), 2.978 valori di cui 918 da sito/web, 564 con famiglia in 14 famiglie (6 nuove), 0 candidati, 200 articoli (201 frasi) in «Ambiguità»; modulo `cataloghi/neoperl.py` + `neoperl_fonti.py`). Neoperl Italia = ex **Parigi Industry**: il sito neoperl.com non ha schede di questi codici, i dati di famiglia vengono dal catalogo flessibili NEOPERL sfogliabile su bertani.pinaxo.com (Flexcore DN8 = codici CX87…: EN 13618, 70 °C, 10 bar, PE-RT/treccia inox; Chromalux Supreme: EN 1113, -5÷60 °C, 3 bar), dalle schede aziendali Parigi su **expoclima.net** (Supergas EN 14800 e AISI 316L/304, SIM-G UNI 11353, TAM e Parigas GD in inox, flange UNI 2223 PN16, ST treccia zincata, Lavinox DN10) e da neoperl.com per i PCW (max 65 °C). Flessibili «Ø1/2"mx3/8"f»: attacco «1/2" x 3/8"», maschio/femmina solo se i lati sono m/f; le altre sigle (mp, mg, cf, fc, fk, fgk, fe, ff, fp, fl, tz) non hanno legenda → restano nel nome in minuscolo (AMBIGUE); «Ø10/1mok», «Ø10mdb», «ØM15/1» nessun attacco. «L.400» = mm (le sorelle Dn10 scrivono «L.200mm» e il codice lo conferma: CX8757202001, Parinox …U00 = 1000). Aeratori: «M24x1» → attacco (unità «M»), «M22/M24» di cartucce/chiavi → compatibilità, «Std/m24x1» Cache → «M24x1 (STD)». `v2.py`: filetto fine «M24x1» (non «M30X1,5»), sigle minuscole dopo il pollice, «lunghezza 130÷220 mm», colori «chiaro/scuro/lime», «rosa», «silver grey/steel», «max 1,89 l/min», «(1,5 gpm)» (1 nomeV2 di Aquatechnik migliorato e applicato, regressione 0). Famiglie: regole Neoperl in cima a `COMUNI` (nuove: Aeratore, Cartuccia per aeratore, Doccetta per cucina, Snodo per aeratore, Pulisci tubi, Kit di montaggio per caldaia; falsi amici: «Regolatore di portata» d'acqua → «Regolatore di flusso» come Caleffi 534, non quello dell'aria di Air Control; «Cartuccia interna» dell'aeratore ≠ cartucce Caleffi; TAM «Giunto flessibile» → «Giunto estensibile», Parigas GD in giallo; AVC-I anche in «Giunto antivibrante»). Presi dagli altri: Effebi «Aeratore a snodo Sky» (era senza famiglia) in Aeratore; Teco «Tubo flessibile inox per valvole per apparecchi» gas RTD in Flessibile e anche in Tubo; riesportati Aquatechnik, Effebi, Teco. Contraddizione lasciata fuori: TAM nella Linea «Gas» del catalogo, «water network» sulla scheda (nessun fluido). Lasciati nel nome: «L.230/400», «L.145/230» degli RC, «L.300» del pulisci tubi, numero dopo AVC-I (forse diametro nominale), «0,5 gpm», «plastica Supreme», «Cascade SCL» (refuso?).
* Fatto: **Ghidini Faustino Bosco** (2026-11-23, 394 articoli, 393 con almeno un attributo (senza: griglia universale 382), 1.624 valori di cui 979 dal sito, tutti con famiglia in 30 famiglie (12 tipi nuovi), 0 candidati, 25 articoli in «Ambiguità»; modulo `cataloghi/ghidini_faustino_bosco.py` + `ghidini_faustino_bosco_fonti.py` + `ghidini_faustino_bosco_fonti_dati.py` generato da `fonti/genera_ghidini_dati.py` dalle 384 pagine HTML **www.ghidini-sifoni.it**/prodotto/… lette con `fonti/scrape_ghidini.py` (www.ghidini.it e' un'altra azienda, di illuminazione). Sifoni, pilette e accessori di scarico. Ogni pagina ha la **tabella dei codici** «ART. | Descrizione | Misura»: 393 codici su 394 collegati codice per codice (manca 2368114F; i codici nero/bianco opaco hanno «●/○» dopo il codice sul sito). Descrizioni abbreviate sciolte con regole (`SCIOGLI`: Sif., Pil., C/, S/, Ctp/Stp, «T/25» = tubo di uscita 25 cm, «M/concord» = modello Concord → `tipo_base` in fondo al nomeV1) + 50 nomi scritti a mano (`FIX`), alcuni sciolti con la riga del sito («Comp.» = completo, «R/nich.» = rosetta nichelata, «D/pp» = dado in PP, «Sif.lav.m/rapido» = sifone per LAVATRICE). «PP» scritto «in polipropilene» nel nome (cosi' `v2` lo toglie con il materiale). Dal sito: attacco in pollici (colonna Misura), Ø con la sua parte («80 mm (piletta)», «40 mm (uscita)»), lunghezza del tubo di uscita e dei tubi, dimensioni con unita', materiale (riga che comincia con il nome dell'articolo, prima di « CON »; poi testo della pagina «Sifone … in polipropilene»; poi tag Ottone Cromato/Colorato), finitura, compatibilita' «PER ART. …». Famiglie: regole Ghidini in cima a `COMUNI` (falsi amici: «Pozzetto a pavimento» ≠ pozzetto portasonda Watts/Caleffi, «Guaina adesiva impermeabilizzante» ≠ guaina-pozzetto, «Vitone» per art. 333/334 = «Vite per piletta» di Lira, «Codolo» di scarico ≠ codolo dei raccordi, prolunga/dado/ghiera di sifoni con quelli di Lira; Pipeflex in «Tubo»); nessun articolo degli altri cataloghi spostato (diff codice per codice vuoto). Contraddizioni lasciate fuori: tubo di uscita di 156P e 310114P (catalogo PP, sito ottone), materiale delle ghiere 2397363/SSC (polipropilene / policarbonato), compatibilita' di 2364S (art. 115/120/121 / 105/107/115), materiale dei sifoni tubolari 560 (pagina «acciaio cromato», tag «Ottone Cromato»), griglia 2355100 (ottone / tag Acciaio); nomi diversi dal sito: 2395370, 2395CAN, 2396C4050. Lasciati nel nome: «h 15.5» (altezza del dado), «H.70» delle 623 (anche il sito senza unita'), «75 mm» del codolo 1858S1, «gall.» di 8452040P. `ambiguita.NOMINATA`: «regolabile 12 cm» non e' piu' un'ambiguita'; quando si rilancia Watts cade anche la frase di 12652671 «Kit fissaggio regolabile 650÷850 mm» (e' il campo di regolazione, non una misura senza nome); nomi e attributi degli altri cataloghi invariati.
* Fatto: **Euroacque** (2026-11-24, 527 articoli, 435 con almeno un attributo (322 oltre alla gamma), 759 valori di cui 94 dal sito, 515 con famiglia in 57 famiglie (36 tipi nuovi), 3 candidati («3 pezzi», «grado di filtrazione (micron)», «classe di pericolo (UN …)»), 58 articoli (59 frasi) in «Ambiguità»; modulo `cataloghi/euroacque.py` + `euroacque_fonti.py` con i dati delle pagine HTML **euroacque.it**/prodotto/… lette con `fonti/scrape_euroacque.py` (163 pagine su 177: errori DNS sulle altre; testo in `fonti/euroacque_it/pagine.json`; nessun PDF: le schede tecniche sono PDF). Trattamento acque: filtri autopulenti (Lindo, HF, Rotos, Gigant, Cyclon), contenitori e cartucce, addolcitori, dosatori di polifosfati e pompette, anticalcari, kit salvacaldaia, defangatori, prodotti chimici, pompe dosatrici, debatterizzatori UV, osmosi, test kit. Descrizioni molto abbreviate e disomogenee: nomeV1 **codice per codice** nella tabella `NOMI` (come Lira/Bampi, anche sopra i 300 articoli), gamma/modello in fondo → `tipo_base`; il «Ø» si scrive solo davanti agli attacchi (non davanti alle misure delle cartucce 10"/20"). Sciolte con il sito: «F.a.» = filo avvolto, «Liq. Antic.» = liquido anticongelante (Artica SG), «Autod.» = autodisinfettante, «Std 60m» = 60 micron, «Tratt.disinf.antico» = anticorrosivo (Euro Umidis). Dal sito (pagine di famiglia, nessuna tabella di codici): PN dei dosatori e dei contenitori in plastica, temperature (Hippo, Nano, Thermomix Chiar, contenitori +1/+45 °C), materiale del corpo (Euros AL/LCD inox, D/Big Mag acciaio al carbonio, Euro/T e Eurojolly ottone cromato), cavo 2,5 m dei contatori, IP65 del display VMF, portate Minineutro/Neutral Box Pump. Famiglie: blocco Euroacque in cima a `COMUNI` (falsi amici nel commento: «Vaso» = bicchiere di filtri/dosatori, «Serbatoio» per reagenti, «Rubinetto» per sottolavello ≠ rubinetto di erogazione Giacomini, protettivi filmanti = «Inibitore di corrosione» di Sentinel in giallo, contatori lanciaimpulsi = «Contatore volumetrico» Caleffi); presi dagli altri: Caleffi 5459/5377/5709 (XS defangatore, XP dosatore, sacchetto polifosfato, anticalcare a magnete, C7 biocida, bicchiere per cartuccia) e Giacomini K375 (liquido protettivo, giallo); Caleffi e Giacomini riesportati. Lasciati nel nome (AMBIGUE): «Ant.mod.»/«Prot. Mod.» (tolti, tipo dalla frase dopo il trattino), «Dis.» dei filtri FC, «Std. 100m» (sito: 60 micron), «40x30x22 H», «H 250», «3-5», «12x2 1/2», «6 Lt-bar», «Solo» del by-pass, «1" Dn80» dei Thermomix Mag, SERPD250 = «Pd/verticale/220», pollici senza simbolo presi come le sorelle. Senza famiglia 12 pezzi unici (valvola extra flusso, kit flange/bocchettoni Gigant, saracinesca multifunzione, testa «S», Euro MP 6/9, Eurorapid…).
* Fatto: **Piana** (2026-11-24, 646 articoli, 643 con almeno un attributo (senza: 3 rubinetti/snodo scritti senza misure), 2.465 valori di cui 308 dal sito, 643 con famiglia in 42 famiglie (9 tipi nuovi), 10 candidati scelti a mano, 58 articoli (60 frasi) in «Ambiguità»; modulo `cataloghi/piana.py` + `piana_fonti.py` + `piana_fonti_dati.py` generato da `fonti/genera_piana_dati.py` dalle 94 pagine HTML **www.pianagozzano.it**/catalogo_articoli.php lette con `fonti/scrape_piana.py` (nessun PDF: ogni articolo ha un PDF, non aperto). Minuteria idrosanitaria in ottone (aeratori, canne, cannucce, curvette, rubinetti sottolavabo/lavatrice/cassetta WC, canotti, rosoni, eccentrici, raccorderia gialla e cromata, tubetti in rame, flessibili inox). Descrizioni regolari: regole (non tabella `NOMI`) + `FIX` per 14 descrizioni in maiuscolo/troncate. Pollici senza «"» («3/8», «1"1/4», «1 1/4») -> «Ø3/8"», «Ø1.1/4"»; gruppo con il Ø del tubo «Ø1/2"x10»; maschio/femmina in parole solo se tutti i lati hanno la lettera; filetti degli aeratori «24x1 M» -> «M24x1» (il sito dice «filetto maschio 24x1»); «Man. Ott./3p Zama» -> `comando` (maniglia); tipo non scritto dalla Serie (`VUOLE_RIGA`: «Rubinetto A Sfera» -> «Rubinetto sottolavabo a sfera»). Il **codice fornitore comincia con l'«Art.»** del sito (0070C2620CR = Art. 0070 C): dal sito solo il materiale dell'articolo (prima di «(», « - », «con riduzione/filtro»), la treccia AISI 304 dei flessibili, il gas dell'Art. 0906, il Ø esterno 58 dei rosoni 0630 e 70 del 0622. `v2.py`: attacco misto «Ø1/2"xM22x1» / «M24x1xØ1/2"» (riduzioni per aeratori; regressione 0). Famiglie: blocco Piana in cima a `COMUNI` (nuovi: Canotto per scarico, Curvetta sottolavabo, Presa acqua / curvetta di raccordo, Canna per rubinetto, Cannuccia flessibile, Raccordo per scaldacqua, Raccordo eccentrico, Raccordo a Y, Tubetto di collegamento; falsi amici nel commento: canotti Ø26-40 ≠ canotto plenum Air Control / canotto WC Bampi, vite doppia/tuttofiletto = Nipplo ≠ viti Fischer, barra filettata in ottone in giallo, rompigetto ≠ rompigetto Caleffi, eccentrico ≠ riduzione eccentrica di scarico); rubinetti sottolavabo e per cassetta WC in «Rubinetto di arresto» come Effebi Star e Bampi. Presi dagli altri (erano senza famiglia): Effebi «Raccordo "Y"» Tof Link 136/OT in «Raccordo a Y», Caleffi «Coppia codoli eccentrici» (3, giallo) in «Raccordo eccentrico», Giacomini «Calotta e guarnizione modulo ingresso» (giallo) in «Calotta»; riesportati Effebi, Caleffi, Giacomini. Senza famiglia: snodini 6.2 x 6.2, snodo 22/19. Lasciati nel nome (AMBIGUE): mm degli eccentrici (lunghezza o eccentricità?), «H.10» dei rosoni a scatola e piastre, «D.65 H.35», «Ø60x48 H.31» dei distanziali, «6.2 x 6.2», «1/2" x 10» senza Ø, «22/19», «NBR 60», Ø40/Ø10 presi dalle sorelle in 2 codici. Nomi diversi dal sito: Art. 0526 B/0527 B (sito: rubinetto per cassetta WC prolungato pesante; catalogo: sottolavabo, nessun dato del sito), Art. 0645 (borchia/rosone).
* Fatto: **GBD SPA** (2026-11-24, 998 articoli, 994 con almeno un attributo oltre alla serie, 4.627 valori di cui 1.391 dal sito, 997 con famiglia in 26 famiglie (13 tipi nuovi), 8 candidati scelti a mano, 161 articoli (163 frasi) in «Ambiguità»; modulo `cataloghi/gbd_spa.py` + `gbd_spa_fonti.py` con i dati delle 42 pagine HTML **www.gbd.it**/prodotti/… lette con `fonti/scrape_gbd.py` (testo in `fonti/gbd_it/pagine.json`; nessun PDF). Canne fumarie: monoparete inox PL (bianco B/PL, color rame CRM/PL, nero per pellet N/PL), doppia parete N/CA, flessibili FO (inox) e PF/PF Easy (PP), rigidi PP PR, coassiali PC/CB, acciaio porcellanato SP/LS. La **sigla della serie** all'inizio della descrizione → `tipo_base` «serie PL» in fondo al nomeV1; il numero dopo la sigla è il Ø (in mm come i diametri del sito; «60/100» = coassiale), confrontato con il numero finale del codice. Descrizioni = **40 caratteri + coda troncata** di una seconda riga (vedi trabocchetti): la coda si usa solo se è in `CODA`. Dal sito, **per serie e solo per gli elementi della canna** (non coppelle, guarnizioni, nastri…): normativa UNI EN 1856-1/1856-2/14471, T fumi max (B/PL 200, CRM/PL 120, PR/PF/PC/CB 120, N/PL e N/CA 200, SP 250 °C; PL/FO/LS hanno solo le classi T200…T600: nessuna temperatura), colore (CRM = rame martellato, B/PL = bianco RAL 9016, N/PL e N/CA nero opaco, CB bianco azzurrato), materiale di PC/CB (parete interna/esterna), doppia parete con camera d'aria (N/CA), smalto porcellanato (SP/LS). `v2.py`: «450 mm utili» (lunghezza), «30÷55 mm» / «10÷35 Pa» (campo_regolazione), «nero opaco» (colore; ha migliorato 1 nomeV2 di Euroacque, applicato e riesportato, famiglia invariata). Famiglie: blocco GBD in cima a `COMUNI`; come i canali dell'aria di Air Control gli elementi vanno nei tipi comuni (elemento diritto/tubazione flessibile → Tubo, elemento regolabile in giallo; elemento a T → Tee; gomito → Curva / Gomito; aumento → Riduzione; collare a parete → Collare di fissaggio; rosone di copertura → Rosone); tipi nuovi per i pezzi delle canne fumarie (Terminale per canna fumaria con le cappe, Adattatore per canna fumaria, Fascia coprigiunto per canna fumaria, Scarico condensa per canna fumaria, Ispezione per canna fumaria, Supporto per canna fumaria, Prelievo fumi, Distanziatore per canna fumaria, Coppella isolante, Attacco caldaia per condotto fumi, Raccordo a muro per canna fumaria, Piastra di esalazione / ventilazione, Regolatore di tiraggio). Falsi amici nel commento: fascia di sicurezza ≠ Fascia perimetrale, ispezione della canna ≠ ispezione del tubo di scarico Bampi, adattatore flex-rigido ≠ Adattatore idraulico, terminale/comignolo ≠ terminale per collettore. Preso dagli altri: Caleffi 529 «Regolatore di tiraggio» (era senza famiglia, in giallo: termostatico per caldaie a legna), Caleffi riesportato. Senza famiglia: forbici Flexomega. Lasciati nel nome (AMBIGUE): «Rr» in fondo a 119 descrizioni (quasi tutte le CRM/PL; non spiegato da catalogo né sito, scritto «RR»), «ml»/«lm» dei lati di 9 aumenti/riduzioni (maschio liscio?), «T600-G90» delle coppelle, «H=250», «M.»/«F.» di giunzioni ed elementi a T, «1100gr» e «FVAT+alu» del materasso, «60» dello sportello da murare, «Pl80»/«Fo050» davanti a nastro e silicone, «70-730 mm» (le sorelle 70-370), adattatore PCAD «60/105» contro la sigla 60/100 (nessun Ø). Code buttate che scrivono un D.xx diverso dal Ø: frase di ambiguità.
* Fatto: **Ercos - Ponsi** (2026-11-25, 1.017 articoli, 979 con almeno un attributo (965 oltre alla linea), 3.512 valori di cui 1.161 dal sito, 1.016 con famiglia in 41 famiglie (34 tipi nuovi), 11 candidati scelti a mano, 129 articoli (135 frasi) in «Ambiguità»; modulo `cataloghi/ercos_ponsi.py` + `ercos_ponsi_fonti.py` + `ercos_ponsi_fonti_dati.py` generato da `fonti/genera_ercos_dati.py` dalle pagine HTML **www.ercos.it**/it/prodotto/… lette con `fonti/scrape_ercos.py` (279 prodotti + 52 trovati con la ricerca del sito; nessun PDF; www.ponsi.it ha il certificato scaduto). Arredo bagno: sedili WC Ponsi (Platinum/Gold/Silver/Smart/Top) e ricambi, piatti doccia Stone/RocQ/Runa/Solilux, box doccia Gold/Gold Plus/Rex, miscelatori Stilox/Viktor/Versilia/Italia R/Ecostyle, corpi incasso, colonne, soffioni, doccette, sanitari Kite/Surf/Wave, lavabi, mobili Vito/Teo/Smile, specchi, vasche. Regole + `FIX` (descrizioni abbreviate «Mix Lav.», «Set.est.lav.par.», «Pia Doc Stone Ret … B.co Tagliato»): la **linea** in testa → `tipo_base` in fondo al nomeV1; la **finitura** in fondo («bianco Europa», «champagne», «grafite opaco», «cromato», «inox spazzolato» = acciaio inox + spazzolato) → `finitura` (il sito la chiama così); sedili «Sedile Ideal Standard Tesi» → `compatibilita` «Ideal Standard Tesi» («Sedile per …»). Il **codice fornitore è il codice della variante** del sito: dal sito, codice per codice, le UNITÀ delle misure senza unità («70x160» dei piatti = cm perché il sito dà 700x1600 mm; «L.700» dei box = lunghezza nominale + `campo_regolazione` «670÷690 mm» + altezza; «L.600» dei mobili = misura nominale, sul sito 595 mm: tolleranza 2% solo per mobili e lavabi, dimensioni = «Misure/Ingombro» del sito), materiale (non per i box: «Alluminio» è il profilo), attacco 1/2" G, installazione e foro Ø90 dei piatti, potenza e IP44 degli specchi. `v2.py`: «1 via» tolto come «2 vie» (ha migliorato 14 nomeV2 di Ghidini, applicati e riesportati). Famiglie: blocco Ercos in cima a `COMUNI` (falsi amici nel commento: «Miscelatore termostatico» di Caleffi = valvola d'impianto, «Leva» di Effebi = leva di valvola, «Cartuccia» di Caleffi/Euroacque = cartuccia filtrante e le cartucce dei miscelatori Caleffi 5230 restano lì, «Canalina guscio», «Colonna di scarico per vasca»); uniti: presa acqua tonda = quella di Piana, griglie copripiletta in «Griglia per piletta» (giallo), flessibili doccia in «Flessibile» (giallo), scarico saltarello in «Piletta» (giallo); famiglie degli altri cataloghi invariate (diff codice per codice vuoto). Senza famiglia: «Basetta per lavabo/bidet». Contraddizioni lasciate fuori: materiale di BNDOCKDO75 (catalogo ottone, sito ABS); il sito si contraddice sul numero di funzioni delle doccette (titolo «3 funzioni», scheda «Funzioni: 2») e copia le schede tra varianti (Stone grafite con «Finitura: Sabbia Opaco»): finitura e funzioni del sito non usate. Lasciati nel nome (AMBIGUE): «L.110/L.80» dei top Teo e «L.400» delle staffe (non sul sito o misura diversa), «250x250» dei soffioni dei kit doccia, sigle dei sedili Gold «IS01/PG41/CE09…» e «TER1…», «Termop.», «2 piastre R.», «ITR/ITF/VER», «45» del miscelatore Italia R, «Europa» senza «bianco», materiale «ABS/ottone» dei kit doccia (è della doccetta), «Ø225x300mm». Non sul sito: sedili dedicati (solo listino PDF) e ricambi.
* Fatto: **Raccorderie Metalliche** (2026-11-25, 5.069 articoli, 5.060 con almeno un attributo (5.047 oltre alla gamma/articolo), 33.487 valori di cui 11.007 dal sito, 5.062 con famiglia in 77 famiglie (12 tipi nuovi), 9 candidati scelti a mano, 421 articoli (445 frasi) in «Ambiguità»; modulo `cataloghi/raccorderie_metalliche.py` + `raccorderie_metalliche_fonti.py` con i dati di FAMIGLIA delle 23 pagine HTML **www.racmet.com**/it-it/… lette con `fonti/scrape_racmet.py` (testo in `fonti/racmet_com/pagine.json`; nessun PDF). Il catalogo online **catalog.racmet.com** ha le tabelle con i codici (De, L, peso, materiale, O-ring per codice) ma il suo robots.txt dice «Disallow: /»: NON usato. Raccordi a pressare inoxPRES (316L/304L, varianti G gas, St steam, Ht FKM, U/Unw Uniko, Nw 304L), steelPRES, aesPRES (anche «Racc.Rame … Acq/Gas», descrizioni «Gomito Rame 90 28f-3/4f» riscritte come le sorelle), marinePRES; raccordi filettati e a saldare inox e al carbonio, flange, collari e staffaggio, accessori radiatori, attrezzature Klauke/Novopress. Il numero iniziale è l'**articolo** RM con le sigle di variante → `tipo_base` = gamma (dalla Serie del CSV, `VUOLE_RIGA`) + articolo: «Inoxpres 181/450 G», «Steelpres 381/450», «articolo 268/Z». Ø dei raccordi a pressare = Ø del tubo in mm; pollici → attacco con M/F; tipo_raccordo «a pressare» per i raccordi delle Serie «Raccordi …» della Linea a pressare (tranne 269, non si sa). Pollici NOMINALI (raccordi a saldare «Ø3/4"x26,9» → diametro 26,9; «Ø5"» da solo, valvole /SW /BW → diametro «5" (nominale)»; flange «DN15 Ø1/2"» → nessun attacco, solo le filettate). «L.100» di viti di allungamento/tronchetti/barilotti preso in mm come le sorelle 530/I e 600/I che scrivono «mm» (frase di ambiguità). Dal sito, **per gamma e solo per i raccordi**: O-ring (EPDM nero / HNBR giallo / FKM verde / bianco steam), temperatura e pressione dell'O-ring (-20÷120 °C 16 bar; aesPRES gas -20÷70 °C 5 bar PN5/GT1; marinePRES -20÷220 °C), fluidi (acqua potabile, gas naturale/GPL/idrogeno, ossigeno/ozono/olio per HT), compatibilità «attrezzature a profilo M» o «M e V» (Uniko), acciaio E195 zincato degli steelPRES; filettati inox EN 10226-1, classe 150 psi, -20÷200 °C; raccordi a saldare inox EN 10253-3 (conferma «Sp.2» = mm); flange EN 1092-1 / UNI 2277/2278 (microfuse), materiale «acciaio al carbonio» delle flange forgiate; tubi steelPRES UNI EN 10305-3, marinePRES DIN 86019; tappi/riduzioni radiatori in acciaio bianco RAL 9010. Non usati: rame/bronzo degli aesPRES (dipende dal pezzo), certificazioni (per Paese, non per codice), PratiKO DIN 4109 (non si sa quali collari). `v2.py`: «DN15 Ø1/2"» (pollice nominale accanto al DN) e «interasse 180÷230 mm» (regressione 0). Famiglie: blocco Raccorderie Metalliche in cima a `COMUNI` (falsi amici nel commento: vite di allungamento/tronchetto 600 = «Vite prolungata / tronchetto» di Oter, NON «Vite» né il tronchetto INAIL di Watts; «Giunto 3 pezzi» ISO 4144 = Bocchettone; «Calotta esagonale» 300L = Tappo; «Ghiera esagonale» 310 = Controdado; «Rosetta apribile» = Rosone; angolari/squadrette/mensole per profili = «Connettore per profilati» di Oter; ganasce e catene = «Pinza / inserto per pressatrice» di Giacomini, NON la catena genovese); tipi nuovi: Flangia cieca, Flangia libera / scorrevole, Cartella / bocchello per flangia libera, Compensatore di dilatazione, Pressatrice, Staffa per sanitari sospesi, Staffa per unità esterna, Nebulizzatore, Nastro PTFE, Scarpetta, Passaggio stagno, Attacco multi strumento. Presi dagli altri: Giacomini RP200-1 «Utensile per pressatura» in «Pressatrice», Fischer «Staffa per vasi d'espansione» VE in «Mensola per vaso di espansione» (erano senza famiglia / da approvare); Fischer e Giacomini riesportati. Senza famiglia: catena genovese, gancio a S, tenditore, impugnatura e chiodi, marcatore, benda butilica (pezzi unici). Lasciati nel nome (AMBIGUE): «S.S./SS» dei manicotti 268L e 168L, «saldato» dei tronchetti 600L, «Dn10/24"» e «-1/-2» dei nebulizzatori, «EN1092/5», misure senza unità di profili/angolari/staffe/mensole radiatore («Ø8,8x245»), colore rosso/blu delle valvole 982/F (della leva?), tee 189 MF (quale lato è maschio), «Dn» delle valvole di ritegno 195/004 preso come Ø del tubo.
* Fatto: **Tecnogas** (2026-11-25, 1.090 articoli, 1.010 con almeno un attributo (958 oltre alla gamma), 2.508 valori di cui 501 dal sito, 1.052 con famiglia in 113 famiglie (61 tipi nuovi), 3 candidati («per VMC», «altezza regolabile», «con telecomando»), 195 articoli (219 frasi) in «Ambiguità»; modulo `cataloghi/tecnogas.py` + `tecnogas_fonti.py` + `tecnogas_fonti_dati.py` generato da `fonti/genera_tecnogas_dati.py` dalle 560 pagine HTML **www.tecnogas.net**/prodotto/… lette con `fonti/scrape_tecnogas.py` (solo le categorie Condizionamento e Ventilazione: 512 pagine invece delle 1.476 della sitemap; nessun PDF). Accessori per climatizzatori: Fastpipe, staffe e supporti per unità esterne, attrezzature per vuoto e carico, raccorderia frigorifera in rame (a saldare) e ottone (SAE), utensili, bombole, cercafughe, lavaggio, strumenti, canaline Eva/Sonia/Venere/Art-Eco/Afrika, scarico condensa, Air-Flow per VMC, barriere d'aria Tecnobreeze, VMC puntuale. Descrizioni troncate a 50/80 caratteri e molto abbreviate: regole + tabella `NOMI` scritta a mano per 722 codici (troncamenti non ricostruiti, frase di ambiguità). Il **codice fornitore è lo sku** del sito (00000012510 = 12510): 999 codici su 1.090 collegati codice per codice; dal sito l'UNITÀ delle misure scritte senza unità (solo se la riga della variante ha gli stessi numeri + mm), filetto SAE/NPT dalla riga della variante, tabelle per codice (barriere d'aria: tensione, portata, peso) e fatti di pagina (materiale, colore, temperatura, IP, pressione) solo se la pagina parla dello stesso tipo di prodotto; portata/potenza/peso/tensione di pagina solo se la pagina ha una variante; pagine divise in sezioni (Stormy 4X: modalità COOL/HOT/STEAM) non usate. `v2.py`: misure con la lettera «L.800 x H.400 x P.420 mm», corrente «7 A», coppia «10÷110 Nm», frequenza «50/60 Hz», colori «marrone/avorio» (regressione 0). Famiglie: blocco Tecnogas in cima a `COMUNI` con il nomeV1 per non prendere gli altri cataloghi (falsi amici nel commento: il «Bocchettone» Tecnogas è il dado del raccordo a cartella → «Dado per raccordo a cartella» di Eurotis; rubinetti premivalvola/per bombola ≠ rubinetto sottolavello; collettore in rame per multisplit ≠ collettore dell'acqua; riduttore per azoto ≠ riduttore di pressione; accessori delle canaline con tipi loro, non curve/tee/giunti di tubi). Presi dagli altri: Caleffi rivelatori di fughe/metano in «Rivelatore di gas», Aquatechnik spray rilevatore perdite in «Cercafughe» (giallo) e molle curvatubi esterne in «Molla curvatubi interna» (giallo); doppione Bampi «Tagliatubo» → «Tagliatubi»; riesportati Bampi, Caleffi, Aquatechnik. Contraddizioni catalogo/sito lasciate fuori: misure delle bacinelle 11835/11836/11836R, Slot-In 12229, antivibranti 11214, colore 12203 (avorio/bianco), canalina 11763 (bianca / avorio RAL 9001). Senza famiglia 38 pezzi unici (utensili Fastpipe, telecomandi: «famiglie da approvare»).
* Fatto: **Tece** (2026-11-26, 1.293 articoli, 1.195 con almeno un attributo (1.084 oltre alla gamma; i senza sono quasi tutti ricambi di attrezzi e cassette), 4.501 valori di cui 1.246 dal sito, 1.259 con famiglia in 97 famiglie (7 tipi nuovi), 13 candidati, 50 articoli (53 frasi) in «Ambiguità»; modulo `cataloghi/tece.py` + `tece_fonti.py` con i dati di FAMIGLIA delle 91 pagine HTML **www.tece.com/it** lette con `fonti/scrape_tece.py` (testo in `fonti/tece_com/pagine.json`; il sito non ha pagine per numero d'articolo: fatti per gamma e tipo di pezzo; nessun PDF). Placche WC/orinatoio, moduli d'installazione, cassette Uni/Octa, WC bidet TECEone/TECEneo, drenaggi TECEdrainline/drainprofile/drainpoint S, multistrato TECEflex (a pressare) e TECElogo (a innesto), radiante TECEfloor, attrezzi. La **gamma** in testa (Tecesquare Ii Metallo, Tecedrainline "basic", Tecelogo-push…) → `tipo_base` scritto come TECE (TECEsquare II Metallo) in fondo al nomeV1; le parti dopo la virgola fatte solo di parole di finitura («Cristallo Bianco», «Tasti Cromati Lucidi», «Gold Optic Spazzolato (con Trattamento Antimpronta)») → `finitura` (più parti unite con la virgola), un colore da solo → `colore`. «Dim. 16 X 1/2" Fi» = Ø del tubo in mm (il sito: «dal 16 al 63 mm»; il catalogo stesso «Diametro 16 Mm» = «Dim. 16») → «Ø16x1/2"F», Fi/Fe = F/M; «8 Cm» delle cassette Octa = profondità d'installazione (sito) → scritto «profondità 8 cm»; «(dal 2021)», «(2003-2020)» → `validita_ricambio` (primo catalogo che lo usa). Dal sito: fluidi, «a pressare» e «senza O-ring» dei raccordi TECEflex, «a innesto rapido» e D.M. 174/2004 di TECElogo, UNI/TS 11344 e 100 mbar del tubo gas, materiale delle placche per gamma (TECEloop/TECEnow orinatoio/TECEbase plastica, TECEsolid/TECEplanus/TECEsquare Metallo acciaio inox, TECEvelvet FENIX NTM), acciaio inox di canalette/profili, plastica dei pozzetti TECEdrainpoint S, griglie 100 x 100 / 150 x 150 mm, DIN 18534 dei set Seal System, IP54 del servomotore SLQ TA 2.0, DIN EN 14124/4109 della valvola di riempimento F10, 10 bar / 5 l/min / 12 V del modulo con risciacquo igienico. `v2.py`: «altezza di montaggio 820÷980 mm», «230/12 V», portata «l/s», «conforme a / secondo» davanti alla normativa, `validita_ricambio` tra parentesi, «G3/4" x G1"», «Ø12/14/16/17/20 mm», e i pezzi di un valore con le virgole tolti **dal più lungo** (prima «metallizzato» rovinava «nichel metallizzato»): regressione 0 su tutti gli altri cataloghi. Famiglie: blocco Tece in cima a `COMUNI` (falsi amici nel commento: «Pozzetto di drenaggio» = «Pozzetto / piletta a pavimento» di Ghidini, NON il pozzetto portasonda Caleffi/Watts; manicotto/guaina/nastro/membrana Seal System = «Guaina impermeabilizzante»; «Cornice distanziatrice» ≠ «Placca» di Teco/Caleffi; «Modulo» = «Telaio per sanitari sospesi» come Bampi; «Innesto» = Manicotto, «Innesto ridotto» = Riduzione; «Terminale a parete» = Curva / Gomito come il gomito con flangia Effebi; clip e ganci a spillo = «Clip reggitubo», NON le graffette Oter; dilatatrice = «Espansore» di Aquatechnik, NON l'allargatubi Tecnogas; «Valvola di riempimento» = «Galleggiante per cassetta WC»); tipi nuovi: Placca di comando orinatoio (anche TECEfilo), Cornice / telaio per placca WC, Accessorio per placca WC, Lastra in cristallo per modulo WC, Griglia per canalina doccia, Boccola a pressare, Tacker per pannelli radianti. Nessun articolo degli altri cataloghi spostato (diff codice per codice vuoto) né entrato nei tipi nuovi. Senza famiglia: 34 ricambi e accessori unici (4 «Piedini» in «Famiglie da approvare»). Contraddizioni lasciate fuori: portata dei pozzetti TECEdrainline piatto/normale/maxi (catalogo 0,7/0,8/1,2 l/s, tabella del sito 0,8/0,9/1,4; l'ultrapiatto 0,5 coincide ed è inserito), piedini «maxi» 139-187 mm (sito 139-182), TECEplanus «rete da 12 V» (sito 230 V). Lasciati nel nome (AMBIGUE): «H107,5»/«H112» dei moduli TECEbox/TECEbase, «Interm.» dei raccordi TECEflex in maiuscolo, «2x/3x» dei collettori universali, «4 x 1"»/«2 x 1"» (quanti attacchi?), «dim. 16» dei tubi a strappo 15 x 1,5 mm, canotto «Al», lama «dimensione 12», Klimaboden «10,5x1,25 mm», XPS «300 kPa» e spessori senza conferma, «10/150» della fascia perimetrale.
* Fatto: **Tecnosystemi** (2026-11-26, 1.551 articoli, 1.394 con almeno un attributo (1.317 oltre alla gamma), 3.548 valori di cui 903 dal sito, 1.550 con famiglia in 112 famiglie (15 tipi nuovi), 5 candidati scelti a mano, 140 articoli (149 frasi) in «Ambiguità»; modulo `cataloghi/tecnosystemi.py` + `tecnosystemi_fonti.py` + `tecnosystemi_fonti_dati.py` generato da `fonti/genera_tecnosystemi_dati.py` dalle 820 pagine HTML **www.tecnosystemi.com**/prodotti/… dei marchi Smart Clima, Toolsplit, Showgas lette con `fonti/scrape_tecnosystemi.py` (nessun PDF). Canaline Excellens/Optima/Refline e accessori, raccorderia in rame e SAE, antivibranti e basi, bacinelle, pompe condensa, predisposizioni, coperture TS-Cover, staffe e mensole, attrezzi Toolsplit, flessibili e regolatori Showgas. Regole + `FIX` (4): sigla del modello delle canaline «Ca 100-exc» -> «CA 100-EXC» con gamma e versione in fondo -> `tipo_base` «Excellens CA 100-EXC Black Line»; «White/Black/Grey/Ivory/Brown» da soli = colore, le «… Line» sono versioni; pollici «1"1/4», «Cu 3/4», «1/4 - 1/2» -> «Ø1.1/4"», gruppi «Ø1/4"-1/2"»; diametro per i pezzi a saldare/tubi/utensili, attacco per la raccorderia SAE; virgola decimale persa «(25 40mm)», «Sp. 1 25mm»; kg di staffe e mensole = portata (nessun attributo). Il **codice fornitore è il codice del modello** del sito: 1.038 codici collegati; dal sito l'UNITÀ delle misure senza unità (stessi numeri nelle colonne «[mm]» della riga: «Mensola … L.430» -> «lunghezza 430 mm», «Guscio H1120» -> «altezza 1120 mm», «Piedino SPK 70x70x60» -> mm), sezione A x B delle canaline, colore, peso, spessore; fatti della pagina solo se ce n'è uno (temperatura di esercizio, materiale, alimentazione per i pezzi elettrici, EN 12735-1 del tubo in rame). Famiglie: blocco Tecnosystemi in cima a `COMUNI`, appoggiato ai tipi di Tecnogas (Canalina, Curva/Giunto/Derivazione/Terminale/Supporto per canalina, Staffa e Supporto a pavimento per unità esterna, Gabbia e Cappottina, Scatola da incasso, Pompa scarico condensa, Rubinetto per gas refrigerante, Dado per raccordo a cartella…); falsi amici nel commento del blocco (manicotti e tappi delle canaline, galleggiante per pompa ≠ cassetta WC, specchio da ispezione ≠ specchio bagno, fascia adesiva = nastro anticondensa, guaina spiralata = guaina corrugata). Senza famiglia: «Supporto per montaggio split». Lasciati nel nome (AMBIGUE): «Eco Line» (sito «EKON LINE»), misure senza unità che il sito non conferma (box copricaldaia «100x54», bacinelle Infinity, «L.80-120» dei flessibili, «3x50» delle fasce), «2C/5U» dei collettori, «M.T.G.».
* Fatto: **Plasson** (2026-11-26, 1.763 articoli, 1.753 con almeno un attributo, 9.719 valori di cui 4.062 dal sito, 1.758 con famiglia in 36 famiglie (10 tipi nuovi), 5 candidati scelti a mano, 118 articoli (120 frasi) in «Ambiguità»; modulo `cataloghi/plasson.py` + `plasson_fonti.py` + `plasson_fonti_dati.py` generato da `fonti/genera_plasson_dati.py` dalle 249 pagine di famiglia HTML **www.plasson.it** lette con `fonti/scrape_plasson.py`). Raccordi a compressione in PP (Uno, G-Plass, Ecofit, Irrifit, Bianco & Nero), a elettrofusione e testa/testa in PE/PE100, transizioni, collari e prese, flange, ghisa, giunti universali, fasce di riparazione, saracinesche, attrezzi. Regole + `FIX` (8): abbreviazioni sciolte (anche con il nome della famiglia sul sito: «Gd» = grande diametro, «1b/3b» = 1/3 bulloni, «Ind.ap» = indicatore di apertura), misura in fondo «20x1/2» -> «Ø20x1/2"», campi «46-76», «117/147» -> «Ø117÷147» (il sito: «Dmin-Dmax 117÷147»), gamma -> `tipo_base`, materiale «in polipropilene / polietilene / PE100» (scritto per esteso perché `v2` toglie solo i materiali di 3+ lettere), tipo di giunzione dalla Linea/Serie (`VUOLE_RIGA`). «Cod. Mistral» del sito = codice fornitore: 1.728 codici collegati; dal sito solo la TABELLA DIMENSIONI visibile (PN, SDR di un numero solo, MOP gas, peso, DN, lettera del filetto R/Rp/G, controllo del Ø; serie «P7 - Bianco & Nero» per i raccordi standard in PP), NON le schede nel commento HTML (segnaposto, vedi trabocchetti). Famiglie: blocco Plasson in cima a `COMUNI` (tipi nuovi: Fascia di riparazione, Raccordo di transizione, Anello / bussola per raccordo a compressione, Asta di manovra per saracinesca, Valvola a globo, Valvola a sede inclinata, Idrantino, Allineatore per saldatura, Saldatrice per elettrofusione, Schiacciatubi; prese e collari in «Collare di derivazione», cartelle in «Cartella / bocchello per flangia libera» di Raccorderie Metalliche). Presi dagli altri: 4 «Anello serraggio» Caleffi, 2 allineatori e 1 elettrosaldatrice Aquatechnik. Contraddizioni lasciate fuori: Ø di 26030060 (catalogo 60-68, sito 64÷70), giunto Neo 29600208 (186-208 / 188-208), flangia 60/65/75. Lasciati nel nome: «2B/4B/6B» delle prese a staffa, «HV», «Ot.m», «Ni» della lente, «0-24»/«0-12» dei gomiti orientabili.
* Fatto: **DAB Pumps** (2026-11-26, 1.824 articoli, 1.632 con almeno un attributo (1.467 oltre al modello), 5.249 valori di cui 1.165 dal sito, 1.803 con famiglia in 36 famiglie (28 tipi nuovi), 5 candidati scelti a mano, 73 articoli (75 frasi) in «Ambiguità»; modulo `cataloghi/dab_pumps.py` + `dab_pumps_fonti.py` con i dati di GAMMA delle 229 pagine HTML **www.dabpumps.com**/it_it/prodotti/catalogo/… lette con `fonti/scrape_dab.py` (nessun codice sul sito, nessun PDF). Circolatori, pompe in linea, di superficie, sommerse e sommergibili, motori, parti idrauliche, stazioni di sollevamento, quadri, inverter, accessori. Il tipo di prodotto scritto in fondo va davanti, il modello in fondo -> `tipo_base` («Circolatore elettronico Ø1" 1x230 V, Evosta 2 40-70/130»); tensione «1x230 V», «3x230-400 V», frequenza, potenza kW/HP, attacco, DN, PN, Ø nominale delle pompe sommerse, fluidi «per acque chiare/grigie/cariche», materiale del corpo; IE2/IE3/IE5 restano nel nome (candidato). Dal sito per gamma (tabella regex -> pagina): temperatura del liquido, pressione di esercizio, grado IP, classe di isolamento. Famiglie: blocco DAB in cima a `COMUNI` (Circolatore, Pompa in linea / autoadescante / multistadio / centrifuga / sommersa / sommergibile, Parte idraulica, Motore sommerso, Gruppo di pressurizzazione, Stazione di sollevamento, Quadro elettrico per pompe, Inverter, accessori…); falsi amici: galleggiante (interruttore) ≠ galleggiante WC, serbatoio a membrana in giallo nel Vaso di espansione. Presi dagli altri: Caleffi circolatori UPM3/HE (giallo) e interruttori a galleggiante, Tecnogas telecomando split e pettine per alette, Euroacque saracinesca multifunzione (giallo). Senza famiglia 21 pezzi unici (kit filtro, kit riduzione, condensatore, «Doc68 gas», tenute…). Lasciati nel nome: sigle del Soccorrer «1p+2b45+kit+sup», lunghezza «60m» delle Micra HS, lettere dei modelli (M/T, A/NA, 40TH, 10H05).
* Fatto: **Geberit** (2026-11-26, 3.229 articoli, 3.109 con almeno un attributo (3.037 oltre a gamma ed EAN), 13.659 valori
  di cui 7.590 dal sito, 3.126 con famiglia in 120 famiglie (13 tipi nuovi), 561 articoli in giallo/anche, 3 «famiglie da
  approvare» (10 articoli), 1 candidato («profondità 12 cm» delle cassette), 219 articoli (232 frasi) in «Ambiguità»; modulo
  `cataloghi/geberit.py` + `geberit_fonti.py` + `geberit_fonti_dati.py` generato da `fonti/genera_geberit_dati.py` dalle
  2.289 pagine HTML di **catalog.geberit.it** (1.659 prodotti + 630 gruppi di ricambi, sitemap; robots.txt vieta solo le
  ricerche) lette con `fonti/scrape_geberit.py` (~45 minuti; nessun PDF). Moduli Duofix/Combifix, cassette Sigma/Omega/AP,
  placche Sigma/Omega/Kappa e comandi per orinatoi, AquaClean, sifoni e colonne vasca, FlowFit/ML/PushFit, Silent-PP, PE
  e Pluvia, attrezzi (pressatrici, saldatrici), mobili Icon/Acanto/Selnova e 992 ricambi in MAIUSCOLO (due righe di 40
  caratteri, vedi trabocchetti). La gamma in testa (Sigma20 Round, Omega60 Square, Tipo40, Duofix Sigma12, FlowFit,
  Silent-PP, AquaClean Sela, AP123, Tipo383...) -> `tipo_base` in fondo al nomeV1; la finitura in fondo («bianco opaco/
  cromato/bianco opaco», «vetro sabbia», «lava», «acciaio inox spazzolato» = materiale + finitura) -> `finitura`/`colore`;
  FlowFit «Ø25-3/4"m» -> «Ø25x3/4"M»; «Sigma 12 cm» -> «profondità 12 cm». Il **codice fornitore è il numero d'articolo
  Geberit**: 2.223 codici collegati come articoli (EAN per tutti, attributi tecnici dell'articolo e dati tecnici della
  pagina: diametro/spessore/PN/attacco solo se mancano, materiale, temperatura, IP, tensione, frequenza, lunghezza del cavo,
  fluidi dalle «Destinazioni d'uso», unita' delle misure senza unita' del nome se il numero coincide: «130 cm» dei moduli ->
  «altezza 130 cm»), 1.312 come posizioni dei gruppi di ricambi (compatibilita' = gruppo «Pezzi di ricambio per: ...» se al
  massimo 3, validita' = anni di produzione dei prodotti); 84 codici senza dati. Famiglie: blocco Geberit in cima a
  `COMUNI` (falsi amici nel commento: bacinella della campana ≠ bacinella della condensa, specchio per saldare ≠ specchio
  bagno, imbuto Pluvia ≠ imbuto di scarico delle valvole, leve/galleggianti/campane delle cassette ≠ quelli di valvole e
  pompe, curve «per cassetta» = tubi di cacciata); riusati i tipi di Bampi/Tece/Ercos (Telaio per sanitari sospesi,
  Cassetta di scarico WC, Placca di comando WC/orinatoio, Pulsante/Leva/Campana/Galleggiante/Coperchio... WC, Vaso WC,
  Sedile WC, Mobile bagno, Sifone, Colonna di scarico per vasca...); tipi nuovi: Placca cieca / di protezione per cassetta
  WC, Sollevatore per cassetta WC, Modulo sanitario (Monolith), Accessorio per WC bidet (AquaClean), Orinatoio, Rubinetto
  elettronico per lavabo, Imbuto per pluviale, Canale portante per pluviale, Terminale di ventilazione, Fascia
  termoelettrica, Saldatrice di testa, Dispositivo antiristagno. Presi dagli altri (erano senza famiglia): Aquatechnik 2
  batterie e 1 trasformatore, Caleffi 1 trasformatore (Batteria/Alimentatore), Fischer 2 traverse per sanitari (Telaio per
  sanitari sospesi, giallo); riesportati Aquatechnik, Caleffi, Fischer; nomi e attributi degli altri cataloghi invariati
  (`controlla_regressione.py`: 0). Contraddizioni lasciate fuori: Ø di 7 raccordi FlowFit/PE (620.231-234, 620.832,
  619.472, 367.876: catalogo ≠ sito per lo stesso numero d'articolo), lunghezza del set 152.422 («L.16,5» / sito 18,5 cm),
  lettera «m» dopo il pollice delle 8 curve FlowFit «filettato femmina» (presa la parola). Lasciati nel nome: «L.200»,
  «L.17», «H.82» che il sito non conferma, parole tronche dei ricambi, misure in cm dei mobili Icon non confermate.
* Fatto: **Giuseppe Tirinnanzi** (2026-11-26, 3.314 articoli, tutti con almeno un attributo (2.944 oltre a EAN e
  confezione), 13.824 valori di cui 7.945 dal sito, 3.274 con famiglia in 138 famiglie (17 tipi nuovi), 367 articoli in
  giallo/anche, 0 «famiglie da approvare», 1 candidato (Ø del canotto dei morsetti), 677 articoli (805 frasi) in
  «Ambiguità»; modulo `cataloghi/giuseppe_tirinnanzi.py` + `giuseppe_tirinnanzi_fonti.py` con l'elenco e le pagine HTML di
  **www.tirinnanzi.com** lette con `fonti/scrape_tirinnanzi.py` (`fonti/tirinnanzi_com/elenco.json`: 10.830 prodotti per
  categoria; `pagine.json`: 3.303 pagine /prodotto/<EAN> dei codici del catalogo, ~2 ore con la ripresa; prezzi non salvati,
  nessun PDF). Ricambi e minuteria GTL: guarnizioni, ricambi per rubinetti e cassette WC di molte marche, raccorderia in
  ottone, canotti, rosoni, pilette, aeratori, doccette, accessori per lavatrice e scaldabagno, fissaggi, attrezzi. Descrizioni
  al PLURALE e molto abbreviate: `ABBREV` (oltre 200 regole) + `FIX`, nome e aggettivi al singolare (`TESTA`/`AGG`/`_agg`,
  vedi trabocchetti), pollici in 4 grafie («1"1/4», «11/4», «1 1/4»), filetti fini «22/1» -> «M22x1», gruppi di attacchi con
  M/F; il numero dopo l'attacco («Ø1/2"x10») e' il Ø del tubo per biconi/ogive/calotte, del portagomma per i portagomma,
  altrimenti resta nel nome con la frase; marca/modello a cui va il ricambio (Pucci, Catis, Dora, Mamoli, Zucchetti, Paini,
  Nobili…) -> `compatibilita` (417). Il **«cod.» del sito e' il codice fornitore** (3.303 su 3.314): EAN per tutti, pezzi per
  confezione, e dalla SCHEDA (solo se una misura combacia e nessuna contraddice: le schede copiate da altri prodotti restano
  fuori, 23 con la frase) Ø esterno/interno/foro, «per tubi Ø 8-12 mm» delle fascette, spessore, altezza (conferma «H.20» del
  nome), materiale, colore, peso, temperatura. `v2.py`: misure con «/» («90/110 x 100 x 260 mm») e «spessore 30 micron»
  (regressione 0). Famiglie: blocco Tirinnanzi in cima a `COMUNI` (179 regole, quasi tutte con il nomeV1: marche e modelli
  delle cassette in `CASS_TIR`); falsi amici nel commento (la «Batteria» e' quella di scarico della cassetta WC -> «Valvola
  di scarico WC»; i galleggianti in para delle «palle otturatrici» sono otturatori; catena a perline ≠ catena delle
  pressatrici; morsetti in gomma per scarico = quelli di Bampi; cartucce ceramiche ≠ cartucce filtranti; tubi scarico
  lavatrice ≠ scarico condensa). Tipi nuovi: Rubinetto a galleggiante per serbatoi, Sfera per rubinetto a galleggiante,
  Catenella, Raccordo flessibile di scarico, Tubo per lavatrice, Valvola antiallagamento, Resistenza per scaldabagno, Anodo di
  magnesio, Termocoppia, Flussometro / passo rapido, Prolunga per vitone, Asta per saltarello, Supporto per doccetta,
  Sturatore / disotturatore, Raccordo per contatore, Spargiacqua per turca, Materiale per saldatura. Presi dagli altri (erano
  senza famiglia): Bampi 62683056 (Pulsante di scarico WC), Caleffi 3 decapanti/polveri e Tecnogas 1 (Materiale per
  saldatura, giallo), Giacomini prolunga asta/vitone e Aquatechnik allungamento per vitone (giallo) (Prolunga per vitone),
  Giacomini 2 R37 (Raccordo per contatore), Geberit catenella (Catenella); riesportati Aquatechnik, Bampi, Caleffi, Geberit,
  Giacomini, Tecnogas; il diff codice|famiglia e tipo_incerto degli altri cataloghi mostra solo questi 11. Senza famiglia 40
  pezzi unici (centrale bidet, completo scaldabagno, pistola a stelo, provafiletti, frese per sedi…). Contraddizioni catalogo/
  sito lasciate fuori (scheda non usata): collari di derivazione 780200FZ72/88 (presa F 3/4", sito 1"), presa acqua
  780100OL1 (per tubi 1", sito 3/4"), rosone apribile 435400PB (Ø70, sito 67), sfere in rame 649900RL (nottolino 1/4", sito
  altri pollici), fascette stringitubo 12-20 / 16-25 / 32-50 / 130-150 (sito 12-18, 12-22, 35-50, 140-165), guarnizioni per
  flange e bocchettoni con schede di altri pezzi; confezione diversa dal sito: vale la descrizione. Lasciati nel nome
  (AMBIGUE): «N atm» delle valvole, filetti «22/18», «x 19» dopo l'attacco, «Ø26x250» dei canotti (lunghezza senza unita'),
  Ø con tre misure («Ø90x54x24»), «H.15» senza conferma del sito, «31 inter.», misure con il nome dei morsetti («foro 48 mm,
  canotti 30 mm»), parole tronche.
* Fatto: **raggruppamento dei senza famiglia** (2026-11-26, tutti i cataloghi): da 1.024 a 299 articoli senza famiglia (725
  sistemati: Caleffi 211, Fischer 194, Effebi 63, Giacomini 60, Air Control 55, Geberit 46, Aquatechnik 29, Tirinnanzi 15,
  Tece 13, Tecnogas 13, Watts 11, altri 15), circa 280 in giallo. Regole in un blocco in fondo a `COMUNI` (priorità più bassa,
  quasi tutte con il nomeV1 del catalogo; il commento del blocco elenca fonti e falsi amici); 42 tipi nuovi (Cassetta per
  modulo d'utenza, Controvento sismico, Comando master / slave, Ripartitore di calore, Ripetitore / antenna radio, Sigillo
  antimanomissione, Marcatore per tubi, Terminale esterno per VMC…); unite famiglie doppie (Cavalletto per diffusore DLF + DLN,
  Anima di rinforzo S5 + Anima rinforzo, le due «Funzione», Cappuccio lega/ABS con rosone, Cassetta per Plurimod). Fischer: il
  tipo delle sigle viene dal NOME DI PRODOTTO delle pagine di categoria HTML di fischer.it (FAF/PFAF/PUWS/SF L… = Connettore per
  profilati, FHS Clix/FCS = Vite, WD/WST/WB = Fissaggio per sanitari, KLIMA = Staffa per unità esterna, FC/FML/FM = Fresa…);
  le sigle non trovate sul sito (WIS, WIC, PFM, TZA, BUAK, FIAM, PUR 500) restano senza famiglia. Gli altri rimasti sono pezzi
  unici o di tipo non chiaro (ricambi Caleffi «per 545950», «Gruppo motorizzato con dima», coperchi e flange Geberit generici).
  Nessun articolo che aveva una famiglia si è spostato (diff codice|famiglia e tipo_incerto), regressione 0; riesportati 16
  cataloghi; «Famiglie da approvare» rifatte: 2 (Anello Geberit, Pinza Fischer).
* Fatto: **«Curva / Gomito» divisa in tipi** (2026-11-26, prima famiglia col metodo «Famiglie divise in tipi» qui sotto):
  2.809 articoli di 20 cataloghi in 16 tipi (a pressare 962, filettato 436, a compressione / meccanico 232, a saldare o
  brasare 211, PE elettrofusione 118, PP-R 79, innesto rapido 35, flangiata 7, gomito a muro 126, giunzione da precisare 92,
  scarico 162, curva tecnica WC 66, scarico condensa 20, frigoriferi 71, aria / VMC 83, canna fumaria 107); 2 «Curva
  giratubo» Giacomini in «Supporto curva 90°». Regole in `arricchimento/tipi/curva_gomito.py`, proposta e fonti in
  `proposte_tipi/curva_gomito.md`. Nessun articolo di altre famiglie spostato; riesportati i 20 cataloghi.
* Fatto: **gli altri 8 raccordi divisi in tipi** (2026-11-27): Tee 14 tipi, Manicotto 14, Riduzione 14, Raccordo diritto 10,
  Tappo 17, Bocchettone 8, Nipplo 6, Raccordo adattatore 10 (7.871 articoli di 26 cataloghi), con gli stessi nomi delle
  curve («Tee a pressare», «Riduzione filettata», «Tappo per scarico»…) e alcuni tipi per funzione (Tappo di prova /
  collaudo, per collettore, per radiatore, copriforo; Nipplo per radiatore). Regole comuni a TUTTI i raccordi (curve
  comprese) in `arricchimento/tipi/raccordi.py` (classe `Madre`), falsi amici in `raccordi_madri.py`: Manicotto M8 →
  Manicotto per barra filettata, manicotti in gomma Tirinnanzi → Manicotto per WC, tappi con catena → Tappo per piletta,
  tappo per profilo → Tappo di copertura. Proposta e numeri in `proposte_tipi/raccordi.md`. Fuori dai raccordi cambiano solo
  gli «anche» (i gomiti GF «sede conica» ora anche in «Bocchettone filettato») e 4 curve da «giunzione da precisare» a
  «filettato»; riesportati 26 cataloghi.
* Fatto: **«Valvola a sfera» divisa in tipi** (2026-11-27): 1.415 articoli di 12 cataloghi in 15 tipi. Prima l'impianto
  (per gas 227, per impianti frigoriferi 18: ETIM ha una classe «Gas valve» a parte), poi le funzioni (motorizzata / per
  attuatore 61, a 3 vie 29, per collettore 55, per contatore 13, rubinetto a sfera di erogazione / portagomma 23), poi la
  giunzione (filettata 839, a pressare 50, PP-R 38, flangiata 20, PE 10, innesto 7, compressione 5, da precisare 20); ritegno,
  filtro, scarico, termometro, a squadra, passaggio totale restano nel nome (caratteristiche ETIM). Regole in
  `arricchimento/tipi/valvola_sfera.py` (modulo suo, con `prepara`/`giunzione` di `raccordi.py`; `tipi.CHIAVI` ora ha anche
  «vie»), proposta e numeri in `proposte_tipi/valvola_sfera.md`. Fuori dalla madre: i 39 Caleffi «Valvola di zona a sfera» /
  «Valvola a sfera deviatrice» motorizzati stanno anche (giallo) nel tipo motorizzata; la regola `^rubinetto a sfera` dà
  «anche Rubinetto di scarico» solo al Caleffi 603. Ricerca: gli alias di una madre valgono per i suoi tipi (`web/server.py`),
  `prova_ricerca.py` conta i tipi di una madre attesa. Riesportati i 12 cataloghi.
* Fatto: **«Tubo» divisa in tipi** (2026-11-27): 1.354 articoli di 18 cataloghi. Come ETIM (gruppo «Pipes» diviso per
  materiale; canne fumarie e canali dell'aria a parte) prima l'impianto: canna fumaria 207, canali dell'aria / VMC 99,
  scarico 196, scarico condensa 50, impianti frigoriferi 59, preisolato per solare termico 27, gas 54; poi il materiale:
  multistrato 188, PE-X / PE-RT 72, PP-R 105, CSST 71, acciaio inox 55, acciaio al carbonio / zincato 30, rame / cupronichel
  10, da precisare 7. Un tubo di impianto con il materiale scritto sta ANCHE nel tipo del materiale (TECEflex gas e CSST
  Eurogas, rame per condizionatori, Twin Solar). Aquatechnik Multi-Calor = multistrato dalla pagina HTML pinaxo «Materiali
  di base» (il catalogo non lo scrive); Multi-Gas solo gas. I 124 pezzi che non sono tubi da impianto vanno nelle famiglie che
  c'erano: canotti dei sifoni Ghidini / Geberit / Lira in «Canotto per scarico» (64), «Tubo di cacciata» (15), «Tubo
  flessibile per vuoto e carico» (11), tronchetti Effebi in «Vite prolungata / tronchetto» (11), «Tubetto di collegamento»
  (8), tubi ad immersione Geberit in «Sifone» (7), «Flessibile» (4), «Pulsante di scarico WC» (2), «Valvola di scarico WC»
  (1), «Barra filettata» (1). Corrette due regole di `famiglie_comuni.py` (`tubi? di cacciata` non prendeva «tubo»; tubi di
  carica R410A/R32). Modulo `arricchimento/tipi/tubo.py` (suo `e_aria`: quello di `raccordi.py` prende «tubo corrugato»),
  proposta e numeri in `proposte_tipi/tubo.md`. Fuori da «Tubo» cambiano solo i 4 flessibili gas Teco (anche «Tubo per gas»);
  riesportati i 18 cataloghi. Nella pagina web la scheda «Tubo» raccoglie anche le famiglie «Tubo …» senza madre (isolante,
  di cacciata, per lavatrice…), come «Tappo» con «Tappo per piletta».
* Fatto: **«Collare di fissaggio» divisa in tipi** (2026-11-27, prima applicata senza chiedere): 1.124 articoli di 10
  cataloghi in 9 tipi. ETIM (gruppo «Mounting material for ducts and pipes») divide per costruzione e tiene materiale,
  protezione, attacco come caratteristiche; la guarnizione e' gia' un attributo. Prima impianto / funzione: canna fumaria /
  tubi fumo 74, canali dell'aria / VMC 38, punto fisso / scorrevole 13, tubi isolati / impianti frigoriferi 44, sprinkler 17
  (RM «FM-UL» in giallo), tubi di scarico e in PE / PVC 176, profilato (ad incastro) 26, tubi rame (in nylon o in rame) 70;
  poi «per tubi (standard)» 666 (guarnizione, leggero / pesante, materiale restano filtri). Portato dentro il Geberit
  «Collare … Pluvia» Ø250 che stava tra i collari a saldare Aquatechnik. Corretto `unisci_famiglie.py`: un articolo senza
  regola gia' in un TIPO ora si ridivide dalla madre (prima perdeva giallo e «anche» al giro dopo la divisione: 4 ricambi
  Tece). Modulo `arricchimento/tipi/collare_fissaggio.py`, scelte in `proposte_tipi/collare_fissaggio.md`; riesportati i 10
  cataloghi.
* Fatto: **«Guarnizione» divisa in tipi** (2026-11-27, applicata senza chiedere): 889 guarnizioni di 19 cataloghi + la
  famiglia «O-ring» (112, diventa un tipo della madre con lo stesso nome) + 2 senza famiglia = 1.003 articoli in 13 tipi.
  ETIM (gruppo «Seals») separa guarnizioni per flange, O-ring e guarnizioni piane; Tirinnanzi (512) divide per uso. Tipi
  per la parte a cui va: raccordi e bocchettoni 246, scarichi (sifoni, pilette, tubi) 155, flange 144 (Plasson «anima in
  acciaio» in giallo), O-ring 119, cassette e scarico WC 98, rubinetteria (sedi, vitoni, aeratori) 75, valvole e apparecchi
  55, radiatori 38, impianti frigoriferi 22, canna fumaria 18, assortimento / giuntura in fogli 11, canaline e canali 4, da
  precisare 18; materiale, gas / acqua e misure restano filtri. `tipi.CHIAVI` carica anche `compatibilita` (i ricambi
  Geberit «Guarnizione» e basta si dividono con la compatibilita' del sito). Tolto il giallo delle regole di
  `famiglie_comuni.py` per serie / dischetti / scodellini / assortimenti / giuntura (ora hanno il loro tipo). Nuovo
  `prova_tipi.py` (prova con CSV, fotografia e confronto: vedi il metodo). Modulo `arricchimento/tipi/guarnizione.py`,
  scelte in `proposte_tipi/guarnizione.md`; 0 articoli cambiati fuori dalla madre; riesportati i 19 cataloghi.
* Fatto: **«Collettore» divisa in tipi** (2026-11-27, applicata senza chiedere): 816 collettori di 8 cataloghi + la famiglia
  «Collettore / derivazione per gas refrigerante» (13, diventa un tipo) + 11 portati dentro (Caleffi «Cassetta con
  collettore» 359, Aquatechnik «Corpo collettore Multirapid», Caleffi «Kit collettore con by-pass … per 671») - 5 pezzi
  Geberit Compact (placche e manopole in «Placca» / «Maniglia») = 835 articoli in 10 tipi. ETIM ha una classe sola
  (EC010292 «Manifold for hydronic circuits»: valvole, componibile, flussimetro, cassetta sono caratteristiche); i cataloghi
  dividono per impianto e costruzione. Prima l'impianto quando e' scritto: pannelli radianti / circuiti geotermici 67,
  centrale termica / portastrumenti 47, idrosanitari 32 (+12 anche: TECEflex/TECElogo e Geberit con fluidi acqua potabile E
  riscaldamento), VMC 20, gas refrigerante 13, gas 6; poi la costruzione come i capitoli Caleffi / Giacomini: con valvole /
  premontato 357, semplice / in barra 213, componibile / modulare 79, da precisare 1. Trabocchetto: la Linea Caleffi
  «Idrotermosanitario» contiene «sanitari» (usare `\bsanitari|idrosanitari`). Modulo `arricchimento/tipi/collettore.py`,
  scelte in `proposte_tipi/collettore.md`; 0 articoli cambiati fuori dalla madre; riesportati gli 8 cataloghi.
* Fatto: **«Flessibile» divisa in tipi** (2026-11-27, applicata senza chiedere): 541 flessibili di 9 cataloghi + le famiglie
  «Tubo flessibile per vuoto e carico» (59) e «Raccordo flessibile di scarico» (38) come tipi + 5 flessibili Tirinnanzi di
  galleggianti e cassette (erano in «Galleggiante per cassetta WC» e «Tubo (da precisare)») - 2 tubi dell'aria Geberit (in
  «Pulsante di scarico WC») = 641 articoli in 9 tipi. ETIM separa «Flexible metal connecting hose» (EC011399), «Shower hose»
  (EC011535), «Corrugated metal hose»; per uso / impianto: collegamento acqua (rubinetteria, sanitari) 354, doccia / doccetta
  56 (Tirinnanzi senza «doccia» in giallo), gas 49, cassetta WC / WC bidet 41 (compatibilita' Geberit dal sito), caldaia 23
  (+16 gas per caldaia), antivibrante 17, gasolio / bruciatore 4. Corretto `arricchimento/tipi/__init__.py` (`dividi`): se una
  madre manda un falso amico in una famiglia che e' a sua volta una madre divisa («Tubo» -> «Flessibile»), si divide anche
  li' (prima restava nella madre vuota). Modulo `arricchimento/tipi/flessibile.py`, scelte in
  `proposte_tipi/flessibile.md`; 0 articoli cambiati fuori dalla madre; riesportati i 9 cataloghi.
* Fatto: **«Placca di comando WC» divisa in tipi** (2026-11-27, applicata senza chiedere): 431 placche di 4 cataloghi + la
  famiglia «Placca cieca / di protezione per cassetta WC» (32, diventa un tipo) + 3 controplacche Tirinnanzi da «Cornice /
  telaio per placca WC» (anche lì) = 467 articoli in 6 tipi. ETIM ha una classe sola (EC010063 «Actuator plate for flushing
  system»: «Type of actuation» elettronica / meccanica / pneumatica, «Operation» cieca / senza contatto / 1-2 tasti); Geberit
  divide placche, comandi elettronici, comandi pneumatici. Per AZIONAMENTO: a tasti 360 (meccanica o non scritta: per
  Geberit e Tirinnanzi il meccanismo non è scritto, quindi non «meccanica»), elettronica / senza contatto 38 (Sigma80 dal
  tipo_base), pneumatica 3; poi cieca / di protezione 37 (Bampi Blind dal sito), placca interna / controplacca 13, da
  esposizione 15 (Geberit «expo», «solo per esposizione»; i nomi tronchi «solo,» in giallo). 1 / 2 tasti, start/stop,
  finitura, compatibilità restano filtri. Le regole delle placche cieche in `famiglie_comuni.py` ora mandano nella madre
  (`dividi()` sceglie tipo e giallo); tolti i gialli «è una placca?». Modulo `arricchimento/tipi/placca_wc.py`, scelte in
  `proposte_tipi/placca_wc.md`; 0 articoli cambiati fuori dalla madre; riesportati Bampi, Geberit, Tirinnanzi, Tece.
* Fatto: **«Sifone» divisa in tipi** (2026-11-27, applicata senza chiedere): 358 sifoni di 12 cataloghi + 5 «Scarico
  sifonato … per lavatrice» Tirinnanzi portati dentro (anche in «Raccordo per lavatrice e lavastoviglie») - 1 «Sifone con
  comando catenella» Tirinnanzi (è il sifone di scarico della cassetta WC: in «Valvola di scarico WC», giallo) = 362
  articoli in 10 tipi. ETIM EC010195 «P, S, beaker siphon» tiene forma (bottiglia, S, P), tipo di chiusura antiodore e
  attacco lavatrice come caratteristiche; Geberit, Lira e Ghidini dividono per APPARECCHIO: lavabo / bidet 159 (forme senza
  apparecchio scritto in giallo), lavello 66 (l'«attacco lavatrice» di un sifone da lavello resta caratteristica), lavatrice
  / lavastoviglie 20, vasca / doccia 21, orinatoio 6, a pavimento / antiodore per pozzetto 18 (membrane e tappi TECE),
  WC alla turca e rete di scarico 18 (Firenze, piovana, PE), scarico condensa / di impianto 25 (anche gruppo di sicurezza
  Caleffi 319 / Watts SIF), parte di ricambio 22 (corpi, tubi ad immersione, vaschette, flange), da precisare 7. Trabocchetto:
  in Lira la «vasca» è la vasca del lavello («lavello a una vasca»). Tolti da `famiglie_comuni.py` i gialli «è un sifone?»
  (parti, membrane, gruppo di sicurezza); `tubo.py` manda i tubi ad immersione Geberit nella madre senza giallo. Modulo
  `arricchimento/tipi/sifone.py`, scelte in `proposte_tipi/sifone.md`.
* Fatto: **«Sedile WC» divisa in tipi** (2026-11-27, applicata senza chiedere): 336 sedili di 4 cataloghi in 6 tipi. ETIM
  EC011196 «Toilet seat» (una classe; «shower toilet», «non contact», «elevated» sono caratteristiche), Ponsi divide
  dedicati / universali / comunità: dedicato a un modello di vaso 284 (Serie Ponsi «Compatibilità per Casa Ceramica» /
  «Sedili dedicati», «per <modello>», serie del vaso Geberit), universale 9, per comunità / disabili 18 (anche dedicato o
  universale quando è scritto), per bambini 11 (Geberit Bambini, anche dedicato), per WC bidet 12 (AquaClean, Easybidet;
  TECEneo / TECEone dedicati e anche WC bidet), da precisare 2. Modulo `arricchimento/tipi/sedile_wc.py`, scelte in
  `proposte_tipi/sedile_wc.md`. Controllo delle due insieme: 0 articoli cambiati fuori dalle due madri (a parte i 5 + 1
  detti), secondo giro «Nessuno spostamento», `prova_ricerca.py` invariato; riesportati 12 cataloghi.
* Fatto: **«Collare di derivazione» divisa in tipi** (2026-11-30, applicata senza chiedere): 302 articoli di 4 cataloghi
  (Plasson 277) in 5 tipi. ETIM ha una classe sola (EC011014 «Broaching saddle»); Plasson divide per sistema (prese a staffa
  in PP, collari e selle a elettrofusione, collari in ghisa con due pagine: 26148. «tubi PE-PVC» e 26148M «tubi acc-ghisa").
  Per il TUBO su cui si monta: a elettrofusione (tubi PE) 112, presa a staffa meccanica (tubi PE / PVC: PP, ghisa Plasson
  26148., Tof/C Effebi) 150, per tubi metallici (acciaio / ghisa / inox: Plasson 26148M, Inoxpres 171/P) 30, accessorio per
  presa in carico (ghigliottine) 6 (+2 anche: collari per pallone otturatore), tubo da precisare 4 (Tirinnanzi «72-80 mm
  presa laterale», anche PE e metallico in giallo); materiale, bulloni 2B/4B/6B, rinforzo inox, valvola restano filtri. Tolto
  il giallo della regola Plasson di ghigliottine / pallone in `famiglie_comuni.py`. Modulo
  `arricchimento/tipi/collare_derivazione.py`, scelte in `proposte_tipi/collare_derivazione.md`; 0 articoli cambiati fuori
  dalla madre; riesportati Plasson, Effebi, Tirinnanzi, Raccorderie Metalliche.
* Fatto: **«Rosone» divisa in tipi** (2026-11-30, applicata senza chiedere): 268 rosoni di 16 cataloghi + 3 portati dentro
  = 271 articoli in 7 tipi. ETIM EC011560 «Pipe rosette» (diametro del tubo, numero di tubi, interasse, altezza come
  caratteristiche); i cataloghi tengono i rosoni con il loro impianto. Per IMPIANTO: tubi di adduzione, rubinetti e radiatori
  124 (misura in POLLICI = tubo filettato; foro in mm fino a 22 in giallo), scarichi e canotti 30, canna fumaria 17 (GBD),
  canali dell'aria 8 (Air Control), canaline del condizionamento 19 (Tecnosystemi, Tecnogas), poi i ricambi di un prodotto
  preciso 24 (cassette Geberit AP, colonne vasca, Teco 164, Giacomini H174, «Cimm» = marca di cassette; anche scarichi se di
  sifoni / vasche), da precisare 49 (foro Ø26-40 senza uso: canotti o tubi d'acciaio ¾"-1¼", anche scarichi e adduzione in
  giallo; EPDM Ø60-100 anche canna fumaria). Portati dentro: Geberit «Rosetta Ø40» (era con le rondelle Fischer), Tirinnanzi
  rosone «per eccentrico» (la regola dei pulsanti Tirinnanzi prendeva «rosone filetto»: ora `filetto(?! per eccentrico)`),
  Giacomini H174B (senza famiglia). Tolti i gialli delle regole Rosone di Geberit, canaline, RM, kit Sky. Modulo
  `arricchimento/tipi/rosone.py`, scelte in `proposte_tipi/rosone.md`; 0 articoli cambiati fuori dalla madre oltre ai 3;
  riesportati i 16 cataloghi.
* Fatto: **«Tubo isolante» divisa in tipi** (2026-11-30, applicata senza chiedere): 265 articoli (K-Flex 248) + le famiglie
  «Isolante spessore» (12 isolanti in lana di vetro Air Control, nuova regola) e «Coppella isolante» (13 GBD, diventa un tipo
  con il suo nome) = 290 articoli in 6 tipi. ETIM EC010258 «Pipe insulation» (termico / acustico, adesivo, tubo / coppella
  come caratteristiche). Per IMPIANTO / USO: termico per riscaldamento / raffrescamento 223 (K-Flex ST, ST/SK, ST Plus),
  alte temperature / solare 25 (Solar HT), tubi rame del condizionamento 7 (Tecnosystemi), acustico per scarichi 8 (Bampi
  Fonodbam, Geberit disaccoppiante), canali dell'aria 14 (Air Control), coppella isolante 13 (GBD); tubi PREISOLATI e gusci
  per valvole restano fuori. Tolti i gialli delle regole guaine Geberit / Bampi / Air Control. `web/categorie.py`: i tipi
  «… del condizionamento» (Rosone, Tubo isolante) anche in Climatizzazione. Modulo `arricchimento/tipi/tubo_isolante.py`,
  scelte in `proposte_tipi/tubo_isolante.md`; 0 articoli cambiati fuori dalla madre; riesportati K-Flex, Tecnosystemi,
  Bampi, Geberit, Air Control, GBD.
* Fatto: **«Manometro» divisa in tipi** (2026-11-30, applicata senza chiedere): 246 manometri di 5 cataloghi (Watts 205)
  + le famiglie «Termomanometro» (10) e «Vacuometro» (9), che diventano tipi con il loro nome = 265 articoli in 9 tipi.
  ETIM EC011170 «Bourdon tube pressure gauge» (sinonimi manometro, vacuometro; classe, unita', «liquid-damped», scala come
  caratteristiche); Watts divide per uso (per centrale termica = i modelli «/R», a secco per applicazioni industriali, a bagno
  di glicerina, per gas): il sito watts.eu risponde con la verifica anti-bot di Cloudflare, categorie lette dagli indirizzi
  delle pagine nei risultati di ricerca. Tipi: riscaldamento e centrale termica 75 (INAIL / ISPESL, idrometri, «/R», Serie
  Caleffi delle centrali / solari / PdC), uso generale e industriale 71 (Watts senza «/R», DAB, Caleffi per riduttori),
  a bagno di glicerina 56 (MG-INOX; MXG1 in giallo, anche uso generale), gas 19 (mbar, MP1, Serie «Sicurezza gas»),
  campione / di controllo 4 (MC1, prova vasi), impianti frigoriferi 14 (Tecnogas, Tecnosystemi), Termomanometro 13 (anche
  in «Termometro»; ci entrano i Watts TIRM scritti «Manometro» con scala in bar e °C), Vacuometro 9, accessori 2; i 2 Watts
  TB-ABS 51 «Manometro 100÷120 °C» (Serie «Termometri») vanno in «Termometro», gialli. Le regole di termomanometri e
  vacuometri in `famiglie_comuni.py` mandano nella madre; tolti i gialli di idrometri, staffa e gomma di protezione.
  `web/categorie.py`: tipo della centrale termica e Termomanometro anche in Riscaldamento. Da rivedere: Caleffi 255005
  «0÷60 bar» (il sito Caleffi dice 0÷6 bar). Modulo `arricchimento/tipi/manometro.py`, scelte in
  `proposte_tipi/manometro.md`; 0 articoli cambiati fuori dalla madre; riesportati Watts, Caleffi, Tecnogas, DAB Pumps,
  Tecnosystemi.
* Fatto: **«Termometro» divisa in tipi** (2026-12-06, applicata senza chiedere): 159 termometri di 5 cataloghi (Watts
  121) + la famiglia «Termoigrometro» (5, diventa un tipo con il suo nome) = 164 articoli in 7 tipi (+13 termomanometri
  ANCHE). ETIM non ha una classe trovata per i termometri a quadrante (norma EN 13190, classe = caratteristica); Watts
  divide per costruzione / uso: per impianti termici a quadrante 125 (Watts TB/TBX/TBR/TBC/TB ABS, Caleffi 687/688 e
  ricambi dei gruppi, TECEfloor; i 2 TB-ABS 51 scritti «Manometro» e il Caleffi 693 «a bulbo» in giallo), a contatto 4
  (TCF/TCM), per fumi 4 (TB 63/FUMI; i 0÷500 °C senza «FUMI» restano per impianti), industriale a immersione / in vetro 8
  (TID, TIS, TV; Caleffi 692 «in custodia» in giallo), digitale / portatile 15 (Tecnogas, Tecnosystemi), Termoigrometro 5,
  accessori 3 (molle clips Watts, accessorio Caleffi 116: tolto il giallo in `famiglie_comuni.py`). I termomanometri restano
  nel tipo «Termomanometro» della madre «Manometro» e stanno ANCHE nei termometri per impianti (`dividi()` li riconosce
  quando arrivano dalla madre Manometro). `web/categorie.py`: tipi per impianti anche in Riscaldamento, digitali e
  termoigrometro anche in Climatizzazione. Modulo `arricchimento/tipi/termometro.py`, scelte in
  `proposte_tipi/termometro.md`; 0 articoli cambiati fuori dalla madre; riesportati Watts, Caleffi, Tece, Tecnogas,
  Tecnosystemi.
* Fatto: **cassetta WC e telaio, quattro famiglie divise in tipi** (2026-12-07, applicata senza chiedere): «Pulsante di
  scarico WC» (204), «Valvola di scarico WC» (168), «Galleggiante per cassetta WC» (132), «Telaio per sanitari sospesi»
  (128), insieme perche' i pezzi passano dall'una all'altra (palle otturatrici scritte «galleggiante in para», batteria
  pneumatica con galleggiante, flessibili dei galleggianti). ETIM non ha classi per questi pezzi (EC010864 tiene il
  rubinetto di riempimento come caratteristica della cassetta); Geberit e TECE dividono comandi pneumatici, batterie /
  valvole, rubinetti a galleggiante e moduli per apparecchio. Pulsante per AZIONAMENTO: comando a distanza pneumatico 79
  (pneumatic / Tipo01-10-70 / TECEflushpoint o compatibilita' «pneumatico» del sito Geberit), a pedale 11, pulsante per
  cassetta / batteria 35 (meccanismo non scritto: Bampi Push in giallo, anche pneumatico), tasti di ricambio per placca 9
  (compatibilita' «Placche di comando» o Sigma / Omega), ricambi 65; il tasto Geberit del sifone PushControl in «Colonna di
  scarico per vasca» (giallo). Valvola: completa 65, pneumatica 11, per orinatoio 2, otturatore / membrana 100 (anche le
  32 palle otturatrici «galleggiante in para» Tirinnanzi, gialle e anche «Galleggiante (boa)»), ricambi 54. Galleggiante:
  rubinetto a galleggiante / valvola di riempimento 69, galleggiante (boa) 7, ricambi 25. Telaio per APPARECCHIO: WC 38,
  bidet 11, lavabo 20, orinatoio 7, accessori sanitari / nicchie / docce 5, accessori e componenti 47. Tolto `INCERTO` da 17
  regole di `famiglie_comuni.py` (pezzi gialli solo perche' non avevano un tipo). Modulo `arricchimento/tipi/cassetta_wc.py`
  (quattro oggetti in `MADRI`), scelte in `proposte_tipi/cassetta_wc.md`; 0 articoli cambiati fuori dalle quattro madri;
  riesportati Geberit, Tirinnanzi, Bampi, Tece, Raccorderie Metalliche, Fischer. Trabocchetto: `prova_tipi.py --confronta`
  con una madre sola conta come «fuori» gli articoli delle altre madri cambiate nello stesso giro: confrontare le madri
  insieme (codice cambiato e nessuna delle famiglie prima / dopo tra madri e tipi).
* Fatto: **fissaggi, tre famiglie divise in tipi** (2026-12-07, applicata senza chiedere): «Tassello» (196), «Vite» (141),
  «Connettore per profilati» (133), con le famiglie Fischer che c'erano come TIPI (nome invariato): Ancorante metallico,
  Ancorante chimico, Tassello a rete / per cartongesso / prolungato / a chiodo, Vite per calcestruzzo. Criterio = capitoli
  Fischer (Linee del CSV) ed ETIM: Tassello per USO / costruzione (per murature (universale) 101, ancorante metallico 164,
  chimico 9, a rete 14, per cartongesso 28, prolungato 22, a chiodo 5, isolante per cappotto 2; il materiale e' scritto solo
  in parte: «universale» non vuol dire «in plastica»); Vite per USO (per profilati di montaggio 85, doppia filettatura /
  ferro-legno 12, per calcestruzzo 33, per cartongesso / lamiera 10, bullone per flange 12, di ricambio 14); Connettore per
  FORMA con i nomi di fischer.it delle sigle (angolare 50, giunzione / collegamento 29, mensola / base 26, elemento sismico
  12; FAF / FFF / PUWS / PSF / PFUF senza nome e la griffa Oter «da precisare» 16, gialli). Falsi amici: RM «Vite di
  allungamento» 532 in «Vite prolungata / tronchetto», Fischer WDS con cancano in «Fissaggio per sanitari» (giallo). Tolto
  `INCERTO` da 5 regole. Modulo `arricchimento/tipi/fissaggi.py` (tre oggetti in `MADRI`), scelte in
  `proposte_tipi/fissaggi.md`; 470 articoli cambiati, tutti delle tre madri; riesportati 11 cataloghi. Trabocchetto: nel
  controllo «fuori dalle madri» confrontare i NOMI esatti delle famiglie (il nome «Vite» e' dentro «Vite prolungata …»).
* Fatto: **«Prolunga» divisa in tipi** (2026-12-07, applicata senza chiedere): 244 prolunghe di 10 cataloghi (Effebi 128)
  in 5 tipi. ETIM tiene le prolunghe filettate tra i raccordi a 2 attacchi (EC003024, forma come caratteristica); i
  cataloghi le hanno nei capitoli dei raccordi o con l'apparecchio a cui vanno. Per USO: filettata (maschio / femmina) 218
  (Tof Link, Piana, Tirinnanzi, RM inox 529, Safety-Plus; distanziatori Tirinnanzi in giallo), per retrogruppo / gruppo da
  incasso 10, per valvole e raccordi di radiatori 5 (Giacomini R176P, Caleffi 936), per impianti frigoriferi SAE 6
  (Tecnogas), da precisare 1 (TECElogo «espansione prolunga sotto traccia»); «ridotta», «pesante», materiale, finitura
  restano filtri. In famiglie che c'erano: 3 in «Prolunga per scarico» (Geberit 1" dei sifoni a incasso, Tirinnanzi 32 x 250
  dei canotti e quella «per scarico lavatrice», anche in «Raccordo per lavatrice e lavastoviglie»), 1 in «Accessorio per
  idropulitrice» (Jet Pack). Le altre prolunghe (per scarico, vitone, stelo / leva, miscelatore, galleggiante) erano gia'
  nelle loro famiglie. Tolto `INCERTO` da 4 regole di `famiglie_comuni.py`. `web/categorie.py`: il tipo dei radiatori anche
  in Riscaldamento. Modulo `arricchimento/tipi/prolunga.py`, scelte in `proposte_tipi/prolunga.md`; 0 articoli cambiati
  fuori dalla madre, secondo giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati i 10 cataloghi.
* Fatto: **«Canotto per scarico» divisa in tipi** (2026-12-07, applicata senza chiedere): 231 canotti di 5 cataloghi
  (Tirinnanzi 103, Piana 63, Ghidini 60) in 6 tipi. Nessuna classe ETIM trovata; i cataloghi dividono per FORMA (Piana
  «Canotti», Tirinnanzi «Canotti e curve in ottone cromato» / «Easyflex», tubi Ghidini): diritto (liscio, battente,
  cartella, ghiera) 123, curvo / a squadra / eccentrico 45 (anche il tubo di cacciata Ghidini «55°» ANCHE), telescopico 17,
  flessibile / pieghevole 15, per scarico lavatrice / lavastoviglie 13 (anche «Raccordo per lavatrice»), giunzione /
  raccordo per canotti 18 (ANCHE «Manicotto / Riduzione / Tee per scarico»). Tolti i gialli di `tubo.py` (Geberit, Ghidini)
  e di due regole di `famiglie_comuni.py`; restano gialli Lira «Tubo in ottone 40 x 90» e il canotto Tirinnanzi con
  morsetto WC (anche «Canotto per WC»). Modulo `arricchimento/tipi/canotto.py`, scelte in `proposte_tipi/canotto.md`;
  0 articoli cambiati fuori dalla madre, secondo giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati
  Tirinnanzi, Piana, Ghidini, Geberit, Lira.
* Fatto: **«Piletta» divisa in tipi** (2026-12-07, applicata senza chiedere): 230 pilette di 7 cataloghi + la famiglia
  «Piletta passaparete» (23, diventa un tipo con il suo nome) = 253 articoli in 9 tipi. ETIM non ha una classe per la
  piletta sola (meccanismo e troppopieno sono caratteristiche); Ghidini, Lira e Geberit dividono per APPARECCHIO: lavabo /
  bidet 85 (meccanismi da lavabo: click clack, saltarello, scarico libero, In & Out; 1" / 1.1/4" senza apparecchio e
  Simplex Ø65 in giallo), lavello 89 (Lira Basket / Salterello: «Salterello» Lira è una gamma da lavello; «Pilette
  universali» senza apparecchio in giallo), vasca 8, doccia / piatto doccia 24, lavatoio (pilettone) 4, orinatoio 1,
  scarico condensa 3, passaparete 33 (anche «per cassoni» Tirinnanzi), da precisare 3 (Geberit). 3 ricambi Tirinnanzi
  Monolith / OLI74 in «Piletta per valvola di scarico WC» (gialli). Tolto `INCERTO` da 3 regole di `famiglie_comuni.py`.
  Modulo `arricchimento/tipi/piletta.py`, scelte in `proposte_tipi/piletta.md`; 0 articoli cambiati fuori dalla madre,
  secondo giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati Ghidini, Lira, Tirinnanzi, Ercos,
  Geberit, Piana, Tecnosystemi, Effebi.
* Fatto: **«Vitone» divisa in tipi** (2026-12-07, applicata senza chiedere): 181 vitoni di 6 cataloghi (Tirinnanzi 136)
  in 6 tipi, per il PRODOTTO a cui vanno (come i capitoli Tirinnanzi / Caleffi / Giacomini; ETIM non ha classi per uso):
  ceramico per rubinetteria 45 (solo se «ceramico» è scritto), per rubinetteria a guarnizione / non scritto 61, per
  rubinetto da incasso / di arresto 23 (Safety-Plus, Fusio-Technik, Incas, H173), per passo rapido (flussometro WC) 24,
  per valvole di radiatori e d'impianto 15 (anche valvole di zona 676-678, bilanciamento 7008), per collettori 13. Tolto
  `INCERTO` da 2 regole di `famiglie_comuni.py`; `web/categorie.py`: radiatori e collettori anche in Riscaldamento. Modulo
  `arricchimento/tipi/vitone.py`, scelte in `proposte_tipi/vitone.md`; 0 articoli cambiati fuori dalla madre, secondo
  giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati Tirinnanzi, Caleffi, Aquatechnik, Giacomini,
  Effebi, Ercos.
* Fatto: **«Giunto» divisa in tipi** (2026-12-07, applicata senza chiedere): 180 «giunti» di 11 cataloghi + le famiglie
  «Giunto estensibile» (50 con il Teco Extender), «Giunto antivibrante» (37) e «Giunto per canalina» (77), che diventano
  tipi con il loro nome. ETIM separa i giunti universali / di riparazione (antisfilamento e flangia come caratteristiche),
  compensatori e antivibranti; i raccordi chiamati «giunto» sono manicotti e adattatori (EC003024). La madre tiene solo i
  GIUNTI: universale / antisfilamento 48 (Plasson; dentini gialli, anche flangiato), universale flangiato 30, estensibile
  50, antivibrante 37 (ZKT / ZKB gialli), di dilatazione / frazionamento 1 (Giacomini R872U), per canalina 77, da precisare
  2 (Teco K4CC). I RACCORDI chiamati «giunto» vanno nelle madri dei raccordi, che scelgono la giunzione: Aquatechnik
  Fusio-Technik in «Raccordo adattatore in PP-R» (45), Geberit FlowFit in «Manicotto a pressare» (14), Tecnosystemi doppie
  cartelle in «Raccordo diritto per impianti frigoriferi» (10), VMC in «Manicotto per canali dell'aria» (8), Steelpres 375
  in «Raccordo adattatore a pressare» (7), condensa (5), Safety-Plus (3, giunzione da precisare), giunti per canotti
  Tirinnanzi (2), Lira giunto doppio (1); Giacomini giunti dei profili del cartongesso in «Connettore per profilati»
  (gialli). `web/categorie.py`: tutti i giunti tranne quelli per canalina in «Raccordi». Modulo
  `arricchimento/tipi/giunto.py`, scelte in `proposte_tipi/giunto.md`; 0 articoli cambiati fuori dalla madre, secondo
  giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati Plasson, Aquatechnik, Geberit, Tecnosystemi, RM,
  Tecnogas, Air Control, Teco, Giacomini, Tirinnanzi, Lira, Neoperl, Caleffi, Watts.
* Fatto: **«Aeratore» divisa in tipi** (2026-12-07, applicata senza chiedere): 165 aeratori di 5 cataloghi (Neoperl 90,
  Tirinnanzi 59) + le famiglie «Cartuccia per aeratore» (18) e «Snodo per aeratore» (6), che diventano tipi con il loro
  nome = 189 articoli. ETIM non ha una classe (caratteristica «With aerator» del rubinetto EC011375); Neoperl divide
  CACHÉ (nascosti, anche Coin Slot), «with housings» (Perlator / Honeycomb / Clinic), «special designs» (rettangolari).
  Prima la FUNZIONE scritta, poi la FORMA: risparmio d'acqua / portata limitata 43 (PCA, Econom, «portata limitata /
  costante», ECO 6 litri, «max … l/min», Serie Piana «Risparmio acqua»; ANCHE nascosto o a snodo), strutture sanitarie
  (Clinic) 17, a vite (standard, M16-M28) 62, nascosto 12, orientabile / a snodo 16, rettangolare 6, rompigetto
  universale a fascetta 2, assortimenti 3, da precisare 1; aeratori spiralati / con flessibile in «Cannuccia flessibile».
  Laminar, Spray, Safety, filetto, finitura restano filtri. Tolto `INCERTO` da 6 regole di `famiglie_comuni.py`;
  `web/categorie.py`: assortimenti e rompigetto universali in Bagno. Modulo `arricchimento/tipi/aeratore.py`, scelte in
  `proposte_tipi/aeratore.md`; 0 articoli cambiati fuori dalla madre, secondo giro «Nessuno spostamento»,
  `prova_ricerca.py` 60 su 60; riesportati Neoperl, Tirinnanzi, Piana, Ercos, Effebi.
* Fatto: **«Portagomma» divisa in tipi** (2026-12-07, applicata senza chiedere): 145 portagomma di 7 cataloghi (Effebi 70,
  Tirinnanzi 40, RM 18) + 21 ANCHE (bocchettoni portagomma e raccordi curvi per pompa Tirinnanzi) in 6 tipi. ETIM tiene i
  portagomma nel gruppo «Hose couplings» (EG015520, diviso per sistema: DSP, Storz, a punta), che non sono i nostri; i
  cataloghi li mettono con l'IMPIANTO. Prima l'uso scritto: per gas UNI 7141 / GPL / metano 8, per pompe / tipo Excelsior 13
  (+4 anche), per scarico e lavatrice 15 (Lira, Geberit; doppi portagomma ABS Tirinnanzi e dado Ghidini gialli), per
  rubinetti con girello / dado girevole 10 (Effebi K002 Sky / Viva, kit Star, Piana con ghiera); poi filettato maschio /
  femmina 99 (+17 bocchettoni anche); da precisare 0. Forma, filetto, materiale restano filtri. Modulo
  `arricchimento/tipi/portagomma.py`, scelte in `proposte_tipi/portagomma.md`; 0 articoli cambiati fuori dalla madre,
  secondo giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati Effebi, Tirinnanzi, RM, Lira, Piana,
  Geberit, Ghidini.
* Fatto: **«Rubinetto di arresto» divisa in tipi** (2026-12-07, applicata senza chiedere): 142 rubinetti di 9 cataloghi
  (Piana 84, Aquatechnik 31) + le famiglie «Rubinetto per lavatrice» (22) e «Valvola da incasso» (56), che diventano tipi con
  il loro nome = 212 articoli in 7 tipi (+9 valvole a sfera FlowFit ANCHE da incasso). ETIM ha una classe sola (EC010058
  «Shut down valve (tap water)», l'angolo e' una caratteristica); Piana e Tirinnanzi dividono per USO. Per USO / posa scritta:
  sottolavabo / squadretta 68 (TECEone «valvole angolari» in giallo), combinato sottolavabo e lavatrice 14 (anche «Rubinetto
  per lavatrice»), per lavatrice 22, per cassetta WC / orinatoio 23, da incasso 70 (Fusio-Technik «incasso» portati dentro),
  per tubazioni 20 (Safety-Plus senza «incasso» scritto, Giacomini H173B, Neoperl gas, Tirinnanzi per contatori), da
  precisare 3 (ricambi Geberit, anche cassetta WC). Tolto `INCERTO` dalla regola Effebi Star 1722..C3; `web/categorie.py`:
  sottolavabo, combinato e cassetta WC anche in Bagno. «Rubinetto di intercettazione» (24, mescolata) resta fuori, da
  guardare. Modulo `arricchimento/tipi/rubinetto_arresto.py`, scelte in `proposte_tipi/rubinetto_arresto.md`; 0 articoli
  cambiati fuori dalla madre, secondo giro «Nessuno spostamento», `prova_ricerca.py` 60 su 60; riesportati Piana,
  Aquatechnik, Tirinnanzi, Geberit, Bampi, Tece, Effebi, Giacomini, Neoperl, Teco.
* Fatto: **«Defangatore» divisa in tipi** (2026-12-07, applicata senza chiedere): 127 defangatori di 5 cataloghi (Caleffi
  61, Euroacque 40) + i combinati che stavano fuori (Caleffi 5461 «Degasatore-defangatore con magneti», famiglia tolta; 546
  Discaldirt da «Disaeratore», ora ANCHE lì; Tee Dirtmag per lavaggio, senza famiglia; nuova regola in
  `famiglie_comuni.py`) = 145 articoli in 6 tipi. ETIM EC010260 «Air-/dirt separator» (tipo aria / impurita' / combinato
  come caratteristica); Caleffi, Euroacque, Watts dividono per posa e grandezza. Tipi: sottocaldaia / salvaspazio 16
  («compatto» Watts da solo NON e' sottocaldaia; Caleffi XS in giallo, anche filettato), filettato per impianti 65, per
  centrale termica (DN50 e oltre) 37 (anche Fusio-Technik Ø90 / Ø125 in PP-R della Serie «centrale termica»),
  defangatore-degasatore 21, accessori e ricambi 4, da precisare 2 (Euroacque T3 / T4 By-pass). Caleffi 577 «Filtro
  magnetico XF» lasciato fuori (non si chiama defangatore). Modulo `arricchimento/tipi/defangatore.py`, scelte in
  `proposte_tipi/defangatore.md`; 0 articoli cambiati fuori dalla madre, secondo giro «Nessuno spostamento»,
  `prova_ricerca.py` 60 su 60; riesportati Caleffi, Euroacque, Watts, Sentinel, Aquatechnik.
* **Famiglie fatte e da fare** (divisione in tipi): elenco sempre aggiornato in `proposte_tipi/STATO.md`
  (`py -3.15 stato_tipi.py`). Al 2026-12-07: 39 fatte (22.782 articoli), 3 da dividere (
  Staffa per unità esterna, Pinza / inserto per pressatrice, Chiave), 34 grandi di 1-3 cataloghi da guardare, piccolissime da unire alla fine.
* Gli altri cataloghi si lavorano uno per volta con la procedura sotto; la lista delle famiglie è condivisa tra cataloghi.
* Chi consegna un catalogo aggiorna questa lista (nome, data, n. articoli, copertura) nel messaggio di consegna.

## Come si parte

L'utente ti dà **solo il nome di un file** (es. «Caleffi» o «Caleffi.csv»): è un catalogo **già filtrato**, nella cartella indicata da
`CARTELLA_CATALOGHI` nel file `.env`. Non servono Excel né brand. Non chiedere altro: parti dal punto 1 con
`py -3.15 import_catalogo.py --csv "Nome" --tutto` (su Mac/Linux `python3.15`, e percorsi con `/`) e prosegui fino alla consegna (punto 8).
Chiedi all'utente solo quando una regola qui sotto lo prevede (permesso per scaricare file, valori contraddittori, scelte di famiglia).

## Procedura per un catalogo nuovo

Prerequisiti: PostgreSQL acceso, Python 3.15 con `psycopg2-binary openpyxl requests`.
Il database di lavoro è `db_serio_finale` sul PC locale (o un altro nome con la variabile `PGDATABASE`; vedi README).
Lancia gli script **senza** `-I` (non troverebbe il pacchetto `arricchimento`) e con `PYTHONIOENCODING=utf-8` se stampi testo con Ø, °, ³.

1. **Importa il catalogo** (file già filtrato: `--tutto`; nella versione con Excel, che dice quali linee tenere, si usa `--excel` e `--brand`):
   `py -3.15 import_catalogo.py --csv "…\Nome.csv" --excel "…\Flash_Delivery_Linee_per_Brand.xlsx" --brand "NOME NELL'EXCEL"`
   (`--prova` per vedere cosa entrerebbe). Il nome del catalogo = nome del file CSV senza `.csv`.
2. **Capisci il catalogo**: guarda 200+ descrizioni a campione, le colonne del CSV, lo schema dei codici (prefissi, misure nel codice, suffissi). Elenca abbreviazioni, refusi, unità, tipi di prodotto.
3. **Crea il modulo del catalogo**: copia `arricchimento/cataloghi/_modello.py` in `arricchimento/cataloghi/<nome>.py`
   (nome = catalogo in minuscolo, non alfanumerici → `_`: «Acme SRL» → `acme_srl.py`). Parti da `cataloghi/generico.py` (misure, Ø, DN, PN, V, W, bar, kg, °C, portate) e aggiungi le regole del catalogo.
   Riferimento completo: `cataloghi/air_control_srl.py` + `parse.py` + `sito.py` + `web.py`.
4. **Prova senza scrivere**: `py -3.15 arricchisci.py --catalogo "Nome" --prova` → statistiche per attributo e origine. Poi scrivi: stesso comando senza `--prova`.
5. **Controlla a campione** (almeno 50 articoli di famiglie diverse, più tutti i casi strani): nome sensato? numeri giusti? nessun attributo inventato? Senza scrivere: `py -3.15 anteprima.py --catalogo "Nome" [--ambigue] [--descrizione] [--cerca "^piletta"] [--senza]` (una riga per articolo: nomeV2 | attributi, `*` = dal sito/web, `#` = dal codice). Nel database: `select nomev1, nomev2 from materiale where catalogo = '…'` e `materiale_attributo`. Ripeti 3–4 si finché i residui sono pochi.
6. **Ricerca online per famiglia** per i dati che la descrizione non ha (materiale, normative, IP, temperature, pesi, compatibilità…): pagine HTML del produttore e schede di terzi, con la regola 2 (origine + fonte). Metti i fatti nel modulo (come `sito.py` / `web.py`): un fatto per famiglia o per codice, con l'URL.
7. **Smistamento** (dal 2026-11-19, prima di creare le famiglie): `py -3.15 smista_famiglie.py --catalogo "Nome"` (non scrive) divide i nomeV2 in **A** = tipo che c'è già (regola di `famiglie_comuni.py`; «A?» = proposta per prefisso da confermare: falsi amici), **B** = la famiglia/categoria c'è (prima parola: Valvola, Gruppo…) ma il tipo no → si crea un tipo abbastanza specifico con una regola («Valvola di sovrapressione»), da unire poi con gli altri tipi, **C** = famiglia nuova. Le regole del catalogo vanno in cima a `COMUNI` con le parole del catalogo (sicuro / `INCERTO` = giallo / `ANCHE`); controlla con `unisci_famiglie.py --prova` (prima e dopo, `diff`) che gli altri cataloghi cambino solo dove vuoi. **Niente barrette** (richiesta dell'utente, 2026-11-23): la pagina web non mostra più barrette rosse/verdi/azzurre su famiglie e categorie; non lanciare più `segna_nuove.py` né `registra_lavoro.py` (`famiglie_nuove.json` e `lavori_raggruppamento.json` restano com'erano: il primo dà solo la scritta «Tipo nuovo (…), da approvare» sotto il titolo dei tipi già segnati, il secondo il riquadro «Famiglie raggruppate in questo tipo»).
   **Proposte**: `py -3.15 proponi_famiglie.py --catalogo "Nome"` (elenca i gruppi; `--assegna` crea le famiglie provvisorie) e `py -3.15 proponi_attributi.py --catalogo "Nome"` (testi ripetuti nel nomeV2). Poi `py -3.15 unisci_famiglie.py --prova` e senza `--prova`: mette nella stessa famiglia i tipi di prodotto che i cataloghi chiamano in modo diverso (Tee, Curva / Gomito, Riduzione, Tappo, Manicotto, Giunto, Tubo, Collettore e i **tipi di valvola**: a sfera, di sicurezza, di zona, termostatica, miscelatrice, di bilanciamento, di sfogo aria, di ritegno, di regolazione…, e i **tipi di raccordo**: diritto, adattatore, meccanico, bicono, a pressare…; regole in `arricchimento/famiglie_comuni.py`, ripetibile). Una voce di `COMUNI` può avere un terzo elemento, una regex sul nomeV1 (serve quando il tipo è scritto nella descrizione ma è un attributo e quindi non è più nel nomeV2: «bicono», «a pressare», «per gas»), e in fondo `INCERTO` (l'articolo va nel tipo più vicino ma non è sicuro) o `ANCHE("Tipo B")` (indecisi tra due o più tipi: sta nel primo e anche negli altri). `unisci_famiglie.py` li scrive nella tabella `tipo_incerto` (si rifà a ogni giro; `--prova --dubbi` li elenca) e la pagina li mostra **in giallo** nel riquadro «Famiglie raggruppate in questo tipo»; gli articoli «anche» si vedono e si contano in tutti i loro tipi. L'esportazione porta solo la famiglia principale: dopo `importa_risultati.py` rilancia `unisci_famiglie.py`. Dal 2026-11-19 tutte le categorie (prima parola in comune) sono raggruppate per tipo: 420 → 214 famiglie. La famiglia è il TIPO di prodotto: gamma (Solar, Dynamical), forma, azionamento, Kv non fanno famiglia. Nella pagina web le famiglie che cominciano con la stessa parola (almeno 3) si raccolgono in una scheda «categoria» (es. «Valvola»). Se nel tuo catalogo c'è un tipo di prodotto che c'è anche in un altro, **aggiungi una voce** a quella lista solo se sono davvero lo stesso prodotto (i falsi amici come «Collare» o «Valvola» sono elencati nel docstring: non unirli). Infine `py -3.15 assegna_per_prefisso.py --prova` e senza `--prova`: gli articoli rimasti senza famiglia il cui nomeV2 comincia con il nome di una famiglia del loro catalogo (es. «Comando elettrotermico con microinterruttore» → «Comando elettrotermico») entrano in quella famiglia; guarda l'elenco della prova e aggiungi a `ESCLUSI` nello script quelli che sono un altro prodotto. **Ultimo passo** (dal 2026-11-20): `py -3.15 proponi_famiglie.py --catalogo "Nome" --prefisso` (e poi con `--salva`) raggruppa per le **prime parole** del nomeV2 gli articoli rimasti senza famiglia perché il loro nomeV2 è unico (il modello o una variante resta nel nome: «Attuatore LF24-SR», «Bicchieratrice a batteria BBS 32»): una parola sola se non è generica (Kit, Ricambio, Coppia…) né già una categoria (Valvola, Raccordo, Cassetta…), altrimenti due. Un nome che è già una famiglia di un altro catalogo («Attuatore», «Dima», «Rosone») non lo assegna: lo segna «da confermare» (falsi amici). I gruppi **non diventano famiglie**: `--salva` li scrive nella tabella `famiglia_proposta`, gli articoli restano «Senza famiglia» e la pagina web li mostra nella sezione **«Famiglie da approvare»** (sotto le famiglie). Una persona li approva con `proponi_famiglie.py --approva "Nome" [--catalogo "…"]` (o scrive una regola in `famiglie_comuni.py`). Le proposte non vanno nell'esportazione: dopo `importa_risultati.py` si rilancia `--prefisso --salva`. **Ricambi**: «Ricambio X» non è un tipo, va nel tipo di X (`classifica` in `famiglie_comuni.py` e `assegna_per_prefisso.py`: «Ricambio pompa UPM3» → Pompa; eccezioni in `NON_DA_RICAMBIO`). **Controllo delle regole nuove**: `py -3.15 unisci_famiglie.py --prova --cambi` elenca per catalogo gli spostamenti (famiglia di adesso → nuova), così si vede subito se una regola del tuo catalogo prende articoli degli altri (prima si faceva il `diff` a mano di due `--prova`). Le famiglie e i candidati finali li approva una persona. Gli articoli che le regole mettono in una **famiglia madre divisa in tipi** (oggi i 9 raccordi: Curva / Gomito, Tee, Manicotto, Riduzione, Raccordo diritto, Tappo, Bocchettone, Nipplo, Raccordo adattatore; vedi «Famiglie divise in tipi») `unisci_famiglie.py` li porta da solo nel tipo giusto: con `--prova --cambi` guarda che non finiscano in «… (giunzione da precisare)» quando il testo dice il sistema (se sì, estendi `dividi()` del modulo in `arricchimento/tipi/`). Nella pagina di un tipo con articoli in giallo (o con un vecchio lavoro registrato) un riquadro elenca le famiglie che vi sono confluite (dalla nota «Nata dall'unione di», scritta da `unisci_famiglie.py`).
7bis. **Lezioni e famiglie in attesa** (richiesta dell'utente, dal 2026-11-23, passo fisso prima della consegna): (a) chiediti che cosa questo catalogo ha insegnato sul processo (uno script che hai riscritto a mano, una regola di `v2.py` che servirebbe a tutti, un trabocchetto nuovo): se sei **certo** che aiuta, cambialo subito (con `controlla_regressione.py` e `unisci_famiglie.py --prova --cambi` prima e dopo) e scrivilo qui; se non sei certo, proponilo. (b) Per ogni famiglia/tipo **nuovo** che hai creato guarda le «Famiglie da approvare» (`select fp.nome, m.catalogo, m.nomev2 from famiglia_proposta fp join materiale m using(codice)`) e gli articoli senza famiglia degli altri cataloghi: quelli che ci rientrano li metti dentro con una regola in `famiglie_comuni.py` (`INCERTO` se non sicuro), poi `unisci_famiglie.py` e `proponi_famiglie.py --catalogo "…" --prefisso --salva` per i cataloghi toccati. Nel messaggio di consegna scrivi che cosa hai cambiato e spostato.
8. **Consegna**: `py -3.15 esporta.py --catalogo "Nome"` → `esportazioni/<nome>.json.gz` (nomi, famiglia, attributi con origine e fonte, ambiguità, candidati; **niente prezzi**) + il file `arricchimento/cataloghi/<nome>.py` e gli eventuali dati di fonte. Scrivi nel messaggio di consegna: statistiche di copertura, scelte fatte, casi ambigui lasciati, valori contraddittori non inseriti.

Chi riceve controlla con `py -3.15 importa_risultati.py esportazioni/<nome>.json.gz --prova` e poi senza `--prova`.

## Famiglie divise in tipi (metodo dal 2026-11-26, da usare per le prossime famiglie)

Le famiglie nate catalogo per catalogo sono spesso troppo grandi e mescolate («Curva / Gomito»: 2.809 articoli di 20
cataloghi, dai raccordi a pressare alle canne fumarie). Richiesta dell'utente: **una famiglia alla volta**, la si divide
dall'alto in TIPI. Si comincia dalle famiglie grandi (più di 100 articoli, misti tra cataloghi); quelle piccolissime vanno
invece unite in una famiglia più grande.

1. **Guarda che cosa c'è dentro**: tutti gli articoli della famiglia con catalogo, Linea/Serie, nomeV1, nomeV2 e gli attributi
   che dicono il sistema (`tipo_raccordo`, `materiale`, `fluidi`, `tipo_base`); conta per catalogo e per Linea/Serie. Guarda
   anche le curve/valvole/… che stanno in ALTRE famiglie (`nomev2 ~* '^(curva|gomito)'`): falsi amici o pezzi da portare dentro.
2. **Cerca online come la dividono gli altri**: ETIM (https://viewer.etim-international.com/class/<EC…>, la classe e le sue
   caratteristiche: quello che ETIM tiene come caratteristica resta un attributo) e i capitoli dei cataloghi dei produttori.
   Cerca anche i dati che mancano per decidere (la giunzione di una gamma non scritta): solo pagine HTML, regola 2.
3. **Scegli i tipi**: prima l'impianto / la funzione, poi (se un tipo resta troppo grande) il sistema; forma, angolo, misura,
   materiale, maschio/femmina restano filtri. Ogni tipo ha: nome, che cos'è, da che cosa si riconosce nel TESTO scritto,
   falsi amici. Un tipo «… (… da precisare)» raccoglie chi non dice abbastanza (regola 1: niente tipo dedotto).
4. **Prova senza scrivere**: scritto il modulo (punto 5) e messo in `MODULI`, `py -3.15 prova_tipi.py "Madre"` (`--extra
   "Famiglia"` per contare anche una famiglia che entra come tipo) dà il tipo a ogni articolo come `unisci_famiglie.py`,
   stampa i numeri per tipo e scrive `proposte_tipi/<proposta>_articoli.csv` (tipo, giallo, anche) +
   `proposte_tipi/<famiglia>.md` (tipi, numeri, fonti, gialli, falsi amici, decisioni). **Non chiedere l'approvazione**
   (richiesta dell'utente, 2026-11-27: «non proporre più, applica e basta ogni volta»): per ogni dubbio scegli l'opzione
   consigliata, scrivila nel file della proposta (sezione «Scelte fatte» / «Da rivedere») e passa subito al punto 5.
5. **Applica**: un modulo `arricchimento/tipi/<famiglia>.py` con `MADRE`, `TIPI`, `dividi(art)` (esempio:
   `curva_gomito.py`), aggiunto a `MODULI` in `arricchimento/tipi/__init__.py`. Per i RACCORDI non si riscrive niente: basta
   `Madre("Nome", femminile=…, prima=<falsi amici>, funzioni=[(tipo, regex, regex_incerto)])` in `raccordi_madri.py` (regole
   comuni di impianto e giunzione in `raccordi.py`; una correzione lì vale per tutti i raccordi, curve comprese: dopo,
   confronta tutte le famiglie). Una famiglia che non è un raccordo ha un modulo suo che riusa `prepara`, `giunzione`,
   `traduci` di `raccordi.py` (esempio: `valvola_sfera.py`); un attributo in più guardato da `dividi()` va aggiunto a
   `tipi.CHIAVI` («vie»), se no `unisci_famiglie.py` non lo carica. Un tipo o un «anche» può essere una famiglia che c'è già e non è della madre
   («Portagomma», «Tappo per piletta»): così si mandano i falsi amici nella loro famiglia. Al contrario una famiglia che c'è
   già può diventare un TIPO della madre mettendo il suo nome in `TIPI` («O-ring» in «Guarnizione»): nome, regole e articoli
   restano, `unisci_famiglie.py` le scrive `famiglia.madre` e la pagina la mostra nella scheda; `dividi()` deve saperla
   riconoscere (gli articoli senza regola si ridividono dalla madre). Prima di dividere una famiglia cerca chi ci manda
   articoli dai `dividi()` delle madri gia' fatte (`grep -n '"Nome"' arricchimento/tipi/*.py`): `tipi.dividi` li ridivide da
   solo, ma il nuovo modulo deve riconoscerli (es. i flessibili Geberit che arrivano da «Tubo»). Le regole di `famiglie_comuni.py` continuano a
   mettere gli articoli nella madre (una madre che non è un raccordo e ha falsi amici, come «Tubo», li manda nelle loro
   famiglie dentro `dividi()`, prima di guardare impianto e materiale: canotti, tubi di cacciata, tronchetti…); `unisci_famiglie.py` li porta nei tipi (anche quelli ANCHE nella madre e quelli già nella
   madre senza regola), toglie la madre (resta senza articoli) e scrive `famiglia.madre` dei tipi. La pagina web raggruppa i
   tipi nella scheda della madre (sempre, anche se sono meno di 3), con il numero di articoli DIVERSI, e mette la madre nel
   percorso della pagina del tipo; «gomito» trova anche i tipi della madre. Esportazione e importazione non cambiano (portano
   il tipo; dopo `importa_risultati.py` si rilancia `unisci_famiglie.py`, che rimette la madre).
6. **Indecisi tra due o più tipi → in TUTTI** (richiesta dell'utente, 2026-11-26): il principale e gli altri con ANCHE (in
   giallo). Un tipo per funzione (gomito a muro) è sicuro nel suo tipo e ANCHE nel tipo della sua giunzione quando è scritta.
7. **Controlla**: fotografia `codice|catalogo|famiglia|tipo_incerto` di tutti gli articoli prima e dopo
   (`prova_tipi.py --foto prima.txt` prima di `unisci_famiglie.py`, `--foto dopo.txt` dopo, `--confronta prima.txt dopo.txt
   "Madre"`): devono cambiare solo gli articoli della madre (e chi era ANCHE nella madre), «fuori dalla madre: 0»; `unisci_famiglie.py --prova --cambi` al secondo giro
   = «Nessuno spostamento»; pagina web (scheda della madre, un tipo con gialli); `prova_ricerca.py`. Poi riesporta i cataloghi
   toccati e scrivi qui lo stato.
8. **Elenco fatte / da fare**: `py -3.15 stato_tipi.py` riscrive `proposte_tipi/STATO.md` dal database (famiglie già divise
   con data e file delle scelte; da dividere = 100+ articoli e 4+ cataloghi; da guardare; piccolissime da unire alla fine).
   Si rilancia dopo ogni famiglia divisa; la madre nuova ci entra da sola se il suo modulo/oggetto ha `DATA` e `PROPOSTA`.

## Come si scrive un buon modulo

* Funzione `analizza(cod_fornitore, descrizione) -> (nomev1, {chiave: valore})` con valore = `comuni.F(testo, origine, num, unita, fonte)`.
  `valore_num`/`unita` servono per filtrare: misure sempre in **mm**, tensioni in **V**, pressioni in **bar**, portate in **m³/h**, potenze in **W/kW**, peso in **kg**.
* Il testo dei valori è italiano, con la virgola decimale (`2,5 kg`) e le unità col simbolo (`150 mm`, `24 V`, `Ø150`).
* Lavora per **regole su testo minuscolo**, con una lista di abbreviazioni/refusi del catalogo; i modelli (lettere+cifre) tornano in maiuscolo.
* Ogni regola nuova: provala su tutto il catalogo (`--prova`), guarda i casi che cambia e i «residui» (parole del nome che non hai capito).
* Il **nomeV2** non lo scrivi tu: si calcola da nomeV1 + attributi (`v2.pulisci`). Se un'informazione resta nel nomeV2 e non dovrebbe, vuol dire che manca l'attributo, o che la regola di `v2.py` non la riconosce (estendila lì, in modo generale).
* Il nomeV1 deve **contenere** le specifiche: sono gli attributi che si tolgono dopo, non prima.

## Trabocchetti già incontrati (Windows)

* In Bash, passare codice Python con regex dentro un heredoc rovina gli escape (`\b`, `\s`): scrivi i file con lo strumento di scrittura/modifica, non con `cat <<EOF` o `python -c`. Anche `py -c "…\\b…"` (2026-11-27): nel file e' finito un carattere di controllo 0x08 al posto di `\b`, la regex non combaciava piu' e nessun errore lo diceva; per correggere un file usa uno script scritto con lo strumento di scrittura. Di nuovo il 2026-12-09: in uno script passato con heredoc una barra rovesciata a fine riga ha unito due righe e `\\\\D` e' diventato altro (assert fallito): anche gli script di correzione con barre rovesciate vanno scritti con lo strumento di scrittura.
* Il terminale può mostrare `�` per Ø, –, °, ³: è solo la visualizzazione; i dati sono UTF-8 corretti (verifica con `PYTHONIOENCODING=utf-8`).
* `import_catalogo.py` cancella e reinserisce le righe del catalogo: dopo ogni import rilancia `arricchisci.py` (nomi, attributi e famiglie dell'import precedente vanno persi; i risultati esportati si rimettono con `importa_risultati.py`).
* Le descrizioni dei cataloghi sono spesso **troncate** (`All` = Alluminio, `Bco` = Bianco): sciogli solo dove inequivocabile.
* Lo stesso numero finale può avere significati diversi (`75` Ø, `75` altezza): decidi con i codici fratelli e, se resta dubbio, lascialo nel nome.
* `sed` mangia le barre rovesciate dei percorsi Windows (`C:\Users\…`): per scrivere o correggere il `.env` usa lo strumento di scrittura. Un `CARTELLA_CATALOGHI` rovinato faceva importare il CSV non filtrato; ora con `--tutto` `import_catalogo.py` cerca **solo** lì e si ferma con un errore se la cartella non esiste. Dopo l'import controlla che il numero di articoli sia quello del CSV filtrato.
* I **moduli e `v2.py` sono condivisi**: una regola nuova in `v2.py` può cambiare i cataloghi già consegnati. Prima e dopo ogni modifica ai file condivisi lancia `py -3.15 controlla_regressione.py` (non scrive nulla; con `--mostra N` stampa le differenze, uscita 1 se ce ne sono). Differenze volute (es. i 29 nomeV2 di Air Control che migliorarono con le regole nuove, applicati il 2026-11-18) si controllano e si applicano rilanciando `arricchisci.py` di proposito; poi si rifanno le famiglie: azzera `famiglia_id` del catalogo, `proponi_famiglie.py --assegna`, `unisci_famiglie.py`, `assegna_per_prefisso.py`.
* Il valore di un attributo trovato **solo in una colonna del CSV** (Linea, Serie) non è nella descrizione: il modulo lo riceve se dichiara `VUOLE_RIGA = True` (`analizza(cod, descr, riga)`). Un suffisso di codice che «sembra» dare un valore (es. `U` = SDR 11) va provato su **tutti** gli articoli prima di usarlo: in Aquatechnik il suffisso→SDR regge sui raccordi ma non sui tubi Fiber-T, quindi non è una regola.
* Le pagine HTML dei produttori si leggono con un riassuntore: **rileggi due volte** i fatti che entrano nel modulo (stessa pagina, prompt diverso, citazione letterale) e annota nel docstring cosa hai letto e cosa no (tabelle grafiche, pagine senza dati). Una negazione («NON IDONEO ad acqua potabile») non va in un attributo di compatibilità: finisce nel docstring.

* **Prima della ricerca online guarda se il codice fornitore è il numero d'articolo del produttore** (Fischer: 00549922 = Art.-Nr. 549922). Se sì, le tabelle delle pagine di famiglia danno i dati **codice per codice** (collegamento esatto, niente regole per prefisso); un codice che non è nella tabella non prende nulla. Confronta comunque i numeri del catalogo con quelli della tabella: il sito può contraddire il catalogo e perfino sé stesso (designazione «12/110/160» con lunghezza 165 mm in tabella).
* **Cataloghi con descrizioni cortissime e troncate** (Lira SPA: «Basket Universale Tp Rett.oro Lira Lucido (gold Li», pollici in 4 grafie, tipo non scritto): invece di decine di regole, una tabella `NOMI = [(cod_fornitore, nomeV1, {extra})]` scritta codice per codice con il solo testo della descrizione (abbreviazioni sciolte, troncamenti lasciati), e attributi letti dal nome con poche regole + gli `extra` (gamma, materiale, compatibilità, ambiguità dell'articolo). Conviene sotto i ~300 articoli; un codice nuovo che non è nella tabella prende la descrizione così com'è e una frase di ambiguità. Esempio: `cataloghi/lira_spa.py`.
* **Marchio comprato da un gruppo** (Neoperl Italia = ex Parigi Industry): se il sito del gruppo non ha le schede dei codici del
  catalogo, cerca le schede aziendali su **expoclima.net** (`/en/aziende/<id>/<nome>/prodotti`, testo libero; i PDF sono dietro login)
  e i cataloghi del gruppo sfogliabili su **pinaxo.com** (anche ospitati da distributori: origine `web`). Un fatto vale solo per la
  gamma del paragrafo in cui e' scritto (sulla pagina TAM-SIMG la UNI 11353 e' nel paragrafo del SIM-G, non del TAM).
* **Sigle senza legenda attaccate alle misure** («Ø1/2"mpx3/8"f»): prendi la misura certa (attacco in pollici), lascia la sigla nel
  nome in minuscolo (ora `v2.py` la toglie insieme al pollice) e scrivi l'ambiguita'; maschio/femmina solo per «m»/«f» semplici.
* **Cataloghi fatti solo di sigle** («Fbn Ii 10/10», «Frs 25-30»): il tipo di prodotto non scritto si prende da una tabella sigla → tipo, compilata con il tipo che il catalogo scrive per gli articoli fratelli o con la Serie/Linea del CSV. Una sigla di cui il catalogo non dice il tipo resta senza tipo: niente tipi «noti a memoria».
* **Virgola decimale** (K-Flex, 2026-11-23): un valore come «latta da 2,5 l» o un nome come «spessore 0,6» non va spezzato sulla virgola. `v2.pulisci` e `proponi_attributi.py` ora spezzano solo le virgole non seguite da una cifra (prima davano nomeV2 «Vernice, 2» e il candidato «6»). Se scrivi codice che divide un nome «a virgole», usa `re.split(r",(?!\d)", …)`.
* **psql e caratteri speciali** (Bampi, 2026-11-23): su Windows `psql -c "… '15°' …"` dà «sequenza di byte non valida 0xb0»; le query con °, Ø, ³ vanno scritte in un file UTF-8 (strumento di scrittura) e lanciate con `psql -f file.sql` (con `PGCLIENTENCODING=UTF8`).
* **`proponi_attributi.py --parole` scrive** (Bampi): lanciato su un catalogo con le virgole riempie `attributo_candidato` di parole singole («completo», «firenze», «h.50»); usalo solo per i cataloghi senza virgole, altrimenti togli a mano le righe «proposto» che non servono.
* **Scaricare molte pagine** (Ghidini, 2026-11-23): il sito rispondeva in ~4 s a pagina e a meta' lettura sono arrivati errori DNS (46 pagine su 384). Lo script di lettura deve **riprendere** dal file gia' scritto e rileggere solo le pagine mancanti (`fonti/scrape_ghidini.py` fa cosi': rilancialo finche' «da leggere 0»); lancialo in sottofondo (384 pagine ≈ 30 minuti con la pausa di 0,7 s). Tieni il file grezzo (`fonti/<sito>/pagine.json`) separato dal file di dati del modulo, generato con le sole righe dei codici del catalogo.
* **La stessa colonna del sito puo' misurare cose diverse** (Ghidini «Misura»: «D. 80» = Ø della piletta nei sifoni con piletta, Ø del tubo nei tubi, «D. 13×30» = due misure): scrivi la parte nel valore («80 mm (piletta)», «40 mm (uscita)») e non segnare come contraddizione due Ø di parti diverse.
* **Materiale dalla riga del sito**: vale per l'articolo solo se la riga comincia con il nome dell'articolo e solo prima di « CON » («CODOLO PEHD CON DADO IN OTTONE»: l'ottone e' del dado); un tag generico della pagina («Gomma», «Plastica», «Acciaio») non basta per dire che il catalogo si contraddice.
* **Sigla del materiale nel nome** (proposta, non fatta): `v2` toglie il materiale solo se il testo coincide; con valore «polipropilene» e nome «PP» il «PP» resta. In Ghidini il nome scrive «in polipropilene»; una tabella sigla→materiale in `v2.py` (PP, PE, PVC-U…) servirebbe a tutti ma va provata con `controlla_regressione.py` su tutti i cataloghi.
* **Tabella `NOMI` e testi che `v2` deve togliere** (Euroacque, 2026-11-24): `tipo_base`, `confezione`, `compatibilita` si tolgono dal nomeV2 solo se il loro testo è scritto **uguale** nel nomeV1. In `euroacque.py` `analizza` si ferma con un errore se non lo è (un refuso nella tabella si vede subito). Non dare `tipo_base` quando la gamma è l'unico nome del prodotto («Timerwash con elettrovalvola», «Dosella - il salvalavatrice», «Spring/River 30 C»): il nomeV2 resterebbe «Con elettrovalvola». E la preposizione davanti a un valore tolto resta sola («in sacchetto da 500 ml» → «in»): scrivi il valore dopo una virgola («…, sacchetto da 500 ml»).
* **Classi di pericolo nel nome** (Euroacque): «(UN 1760, sodio nitrito, 8, III)» viene spezzato da `proponi_attributi.py` in candidati senza senso («8», «iii)», «(un 1760»): toglili e scrivi un candidato solo («classe di pericolo»).
* **Controllo delle famiglie degli altri cataloghi**: oltre a `unisci_famiglie.py --prova --cambi`, il controllo più sicuro è salvare `codice|famiglia` (e `tipo_incerto`) degli ALTRI cataloghi prima e dopo `unisci_famiglie.py` e fare il `diff`: si vede codice per codice che cosa la regola nuova ha preso.
* **Descrizione = 40 caratteri + coda di una seconda riga** (GBD SPA, 2026-11-24): se molte descrizioni sono più lunghe di 40
  caratteri, guarda `descrizione[40:]` per tutto il catalogo (`collections.Counter`). In GBD la prima riga era riempita di
  spazi fino a 40 caratteri e la seconda era quasi sempre la CODA TRONCATA di un testo più lungo («… A Botte          100»,
  «… Con Tappo   Op D.100», «Ilazione», «6l/ti»): non va attaccata al nome. Fai una tabella `CODA` delle sole code che sono
  testi interi («X Pellet Nero Opaco», «Eccentrico», «Immergas») e butta le altre; se una coda buttata scrive un dato
  diverso dall'articolo (D.xx ≠ Ø), scrivi l'ambiguità. Attenzione anche alla parola spezzata al 40° carattere («… Pressione D»
  + «.80», «Monopare» + «te»): `FIX` o una regola per il caso.
* **Siti con varianti caricate dalla pagina** (Ercos, 2026-11-25): se il codice cambia scegliendo finitura/misura, guarda il
  JavaScript della pagina: in ercos.it (October CMS) la scelta e' un POST alla pagina stessa con l'intestazione
  `X-OCTOBER-REQUEST-HANDLER: onSelectAttribute` che risponde in JSON con `variant.code` e la scheda. Tre trabocchetti: (1) la
  pagina mostra solo le finiture disponibili per la misura scelta: raccogli i valori nuovi da ogni risposta
  (`scrape_ercos.py` lo fa); (2) gli elenchi non mostrano tutti i prodotti (le versioni nero opaco dei miscelatori): cerca i
  codici mancanti con la ricerca del sito (`--cerca`); (3) le schede delle varianti sono copiate tra loro: usa i valori del
  SELETTORE (misura, finitura), non il testo libero, e non fidarti dei numeri di funzioni/getti. Una combinazione che non
  esiste risponde con una lista vuota (non e' un errore). Molte varianti = lettura lunga (~1 ora per 279 prodotti): in
  sottofondo, con ripresa.
* **Misura nominale e misura reale** (Ercos): «L.600» del mobile e' 595 mm sul sito, «L.700» del box e' «670-690 mm»: non e'
  una contraddizione; si accetta con una tolleranza piccola (2%) solo dove e' normale (mobili, lavabi) e il valore
  dell'attributo e' quello del sito; per i box la misura del nome resta la nominale e il campo va in `campo_regolazione`.
* **Il materiale scritto dopo un componente** («Miscelatore … con doccetta in ABS», «Kit doccia … Abs»): e' del componente,
  non dell'articolo; il sito lo conferma («doccetta flat in ABS»). Lasciarlo nel nome, niente `materiale`.
* **Codice = «Art.» + misure** (Piana, 2026-11-24): quando il sito elenca articoli «Art. 0070 C» senza i codici completi,
  collega il codice alla chiave PIU' LUNGA con cui comincia **e dopo la quale nel codice viene una cifra** (0350S40ECR non e'
  l'Art. 0350: la «S» non c'e' sul sito). Se lo stesso Art. compare in piu' pagine con testi diversi (raccorderia gialla e
  cromata, 0500 sottolavabo e per cassetta WC) vale solo cio' che dicono tutte le righe. Esempio: `cataloghi/piana_fonti.py`.
* **`\b` dopo «°»** (Piana): una regola di `famiglie_comuni.py` come `r"^(?:raccordo a 90°)\b"` non combacia mai alla fine del
  nome («°» non e' un carattere di parola): usa `(?!\w)`. Lo stesso per «Ø26x32» con `ø\d\d\b` (la «x» e' un carattere di
  parola): usa `ø\d\d(?!\d)`.
* **Correzioni ripetute ai punti** (Piana): sciogliere «Esag.3/8» con una regola che inserisce lo spazio dopo il punto la
  applica anche a «1.1/4"» se non controlli che prima del punto ci sia una lettera (`(?<=[a-z])\.(?=\d)`); e «Dn8 3/8» non e'
  «8.3/8"» (la regola «1 1/4» -> «1.1/4"» vuole una cifra sola NON preceduta da una lettera).
* **robots.txt di OGNI sottodominio** (Raccorderie Metalliche, 2026-11-25): www.racmet.com permette le pagine di famiglia,
  catalog.racmet.com (tabelle con i codici articolo) dice «Disallow: /». Si legge solo cio' che robots.txt permette, anche
  se l'altro sottodominio darebbe i dati codice per codice; i fatti di famiglia valgono per gamma e solo per i pezzi di cui
  parla la pagina (raccordi, non tubi/attrezzi/O-ring sciolti).
* **Pollici nominali** (cataloghi di acciaio): in «Ø3/4"x26,9» di un raccordo A SALDARE il pollice e' la misura nominale e
  26,9 il Ø esterno (diametro 26,9 mm, nessun attacco); «Ø5"» da solo di un tee a saldare, le valvole /SW /BW e le flange
  «DN15 Ø1/2"» non hanno filetto: attacco solo se il pezzo e' filettato (flangia filettata, lettera M/F, «filettato»).
* **`smista_famiglie.py` e i gruppi misti**: guarda un nomeV1 per nomeV2 (`min(nomev1)`), quindi un nomeV2 che raccoglie
  pezzi diversi («Adattatore» rame a pressare + adattatore 1/2"-M8 per collari + adattatore per catene) compare come «A?»
  anche se le regole con il nomeV1 lo dividono bene. La prova vera e' `unisci_famiglie.py --prova --cambi` + il diff
  codice|famiglia degli altri cataloghi.
* **Materiale dopo «per tubo»** («Collare Ø28 Per Tubo Rame», «Per Radiatori In Alluminio»): e' del tubo/radiatore a cui il
  pezzo va, non del pezzo; il modulo salta il materiale scritto subito dopo «per tubo/tubi/radiatori/raccordo».
* **Siti WooCommerce lenti** (Tecnogas, 2026-11-25): la sitemap aveva 1.476 pagine prodotto italiane (~8-12 s l'una = ore);
  le pagine di CATEGORIA (dal `product_cat-sitemap.xml`, con /page/N/) elencano i prodotti di un ramo: leggere solo i rami
  del catalogo (Condizionamento, Ventilazione) ha dimezzato le pagine. Lo sku delle varianti sta in `<tr id="00000012510">`.
* **Non leggere il file che lo scraper sta scrivendo** (Tecnogas): su Windows `os.replace` fallisce con «Accesso negato» se un
  altro processo ha il file aperto (lo script di generazione lanciato a metà lettura). `scrape_tecnogas.py` ora ritenta; se
  resta il `.tmp`, rinominalo a mano dopo aver controllato che abbia piu' pagine.
* **Unità confermata dal sito, codice per codice** (Tecnogas): «L.800 x P.265 x H.540» o «790x390x30» senza unità prendono
  «mm» solo se la riga della variante del sito ha gli STESSI numeri seguiti da mm (in qualunque ordine); numeri diversi =
  contraddizione, misura lasciata nel nome con la frase di ambiguità. Il meccanismo (`tecnogas_fonti._unita`) si può copiare.
* **Lo strumento di modifica toglie gli spazi in fondo** a `old_string`/`new_string`: un `replace("X = ", …)` successivo non
  trova piu' «X = » (resta «X ="»). Negli script di correzione usa `assert a in s` (si ferma subito) come in Tecnogas.
* **Finiture riconosciute dalle parole** (Tece, 2026-11-26): quando la finitura è una parte del nome dopo la virgola
  («…, Cristallo Bianco, Tasti Cromati Lucidi»), invece di elencare le combinazioni basta un vocabolario di parole di
  finitura (`FIN_WORDS` in `cataloghi/tece.py`): una parte fatta solo di quelle parole è finitura; i materiali veri
  («Bronzo Al Silicio», «Ottone Standard») si controllano PRIMA, perché «bronzo» o «ottone» da soli sono anche finiture
  («Ottone Metallizzato», «Bronzo Spazzolato»).
* **«Dim.» non è sempre il Ø** (Tece): nei sistemi multistrato «Dim. 16» è il Ø del tubo in mm (il sito lo dice), ma il tubo
  a strappo TECEfloor scrive «Dim. 16 (15 X 1,5 Mm)»: la dimensione è quella dei raccordi, il tubo misura 15 mm. Si prende la
  misura scritta in mm e si scrive l'ambiguità.
* **Una tabella del sito che contraddice il catalogo in più righe** (Tece, portate dei pozzetti): non si usa nessun valore di
  quella tabella (nemmeno quelli che il catalogo non ha), si inseriscono solo i valori su cui catalogo e sito coincidono.
* **Siti lenti con molte pagine prodotto** (Tecnosystemi, 2026-11-26): 1.432 pagine a ~6 s l'una = ore. L'elenco
  /prodotti/page/N/ (10 schede a pagina) porta su ogni scheda le classi del marchio (`brands-smart-clima`): leggi prima
  l'elenco, tieni solo i marchi delle Linee del catalogo (820 pagine) e poi le pagine prodotto (`fonti/scrape_tecnosystemi.py`,
  `elenco.json` + ripresa). Anche cosi' ~2 ore: lancialo per primo e lavora intanto al modulo (e agli altri cataloghi).
* **Schede nascoste in un commento HTML** (Plasson, 2026-11-26): le pagine di plasson.it hanno per ogni codice una «scheda»
  (Materiale, SDR, Pack, D. Nom.) dentro `<!-- … -->`, NON mostrata e con gli STESSI valori per prodotti diversi (segnaposto:
  «PE100», «Pack 440», «D. Nom. 20»). Si usa solo la tabella visibile. Gli script di lettura devono togliere i commenti
  (`<!--.*?-->`, come `fonti/scrape_dab.py`); se il testo e' gia' salvato, leggi solo le righe della tabella.
* **PN «compatibili» non sono contraddizioni** (Plasson): catalogo «PN16» e sito «PN10-16» (foratura per i due) o catalogo
  «PN10-16» e sito «PN16» si sovrappongono: si tiene il catalogo; contraddizione solo se gli insiemi non hanno valori comuni.
* **Pompe con il tipo in fondo** (DAB Pumps, 2026-11-26): «Evosta 2 40-70/130 (1") 1x230 Circolatore Elettronico» -> tipo
  davanti, dati con unita' in mezzo, modello in fondo (tipo_base). `v2.py` ora toglie la tensione «1x230 V», «3x230-400 V»,
  «1x220-240 V» e la potenza in «HP» (num convertito in kW). Il sito dabpumps.com non ha codici: dati di GAMMA (temperatura
  del liquido, pressione, IP, classe di isolamento) con una tabella regex sul nomeV1 -> pagina (`dab_pumps_fonti.PAGINE`).
* **`\b` in fondo a un gruppo di alternative** (famiglie DAB, 2026-11-26): `r"^(?:kit cavo \dgx|sensore di flusso f3h|kit curva 90°)\b"`
  non combacia mai con «kit cavo 4gx1,5…», «sensore di flusso F3H15», «kit curva 90° gas»: dopo una cifra/lettera serve un'altra
  lettera-cifra per il confine, dopo «°» non c'e' confine. Togli il `\b` finale o usa `(?!\w)` solo dove serve; prova ogni
  regola nuova con `classifica()` sui nomeV2 veri prima di `unisci_famiglie.py`.
* **Righe da 40 caratteri unite con uno spazio** (Geberit, ricambi in MAIUSCOLO, 2026-11-26): «CASS ETTA», «S OLLEVAMENTO»,
  «LA VABO» = spazio inserito al 41° carattere. Si toglie quando la parola unita c'e' nel vocabolario del catalogo (raccolto
  in `prepara`), si lascia dopo un punto/virgola e fra due parole vere («SIGMA8 E SIGMA12»); fra cifre si unisce («UP32 0»,
  «2 018»). Le descrizioni piene (70 caratteri) hanno l'ultima parola tronca: frase di ambiguita'. Esempio:
  `cataloghi/geberit.py` (`_riunisci`, `_tronca`).
* **Siti Next.js** (catalog.geberit.it): i dati degli articoli (numero, EAN, attributi con unita') sono nel payload React
  della pagina (`self.__next_f.push(...)`): si estraggono con `json.JSONDecoder().raw_decode` partendo da ogni
  `{"href":".../articles/<id>"`, senza chiamare l'API del sito; si tengono solo gli id elencati in `productArticlesData`
  (gli altri sono «Altri prodotti» della stessa pagina). Esempio: `fonti/scrape_geberit.py`.
* **Regole generiche in `famiglie_comuni.py`** (Geberit): per parole che altri cataloghi usano per altro (Leva, Galleggiante,
  Bacinella, Campana, Griglia, Coperchio, Dado, Sollevatore) serve il contesto sul nomeV1 (sigma/omega/cassetta/AP123...);
  per escludere un catalogo intero: `r"^(?!.*\btece)"`. E attenzione a `tasti?` (non prende «tasto»: `tast[oi]`).
* `v2.py` (2026-11-26): «Ø interno 80 mm» come «Ø esterno»; DN con piu' valori «DN60-65-80» (ha migliorato 1 nomeV2 di
  Caleffi: F31674 «Pozzetto -100» -> «Pozzetto»).
* `v2.py` (Tirinnanzi, 2026-11-26): misure con piu' valori separati da «/» («90/110 x 100 x 260 mm», «19 x 6/22,5 mm», «6/8 mm»)
  tolte intere: prima restava «90/» (regressione 0 sugli altri cataloghi).
* **Nomi al plurale** (Tirinnanzi: «Guarnizioni», «Canotti Cromati», «Tappi Neri»): si porta al singolare la prima parola e gli
  aggettivi che la seguono, saltando materiale e colore («Guarn. Pvc Rettangolari» -> «Guarnizione PVC rettangolare»), con due
  tabelle (testa plurale -> singolare + genere, aggettivi con `_agg`); «Coppie X», «Serie X» restano «Coppia di X». Le famiglie
  sono al singolare: senza questo passo nessuna regola di `famiglie_comuni.py` combacia. Esempio: `cataloghi/giuseppe_tirinnanzi.py`.
* **Schede del sito copiate da altri prodotti** (tirinnanzi.com): la guarnizione per flange DN50 ha «Diametro foro vaso mm.52»,
  quella per bocchettoni «Filetto 1/2", Broccia mm.9x18». Una scheda codice per codice si usa solo se almeno una misura combacia
  con la descrizione (stesso pollice, stesso DN, stesso numero >= 5) e nessuna la contraddice; se no frase di ambiguita'
  (`giuseppe_tirinnanzi_fonti.integra`). I numeri piccoli (1, 2, 3) non bastano come prova.
* **Numeri letti con una regex che si accorcia** (tirinnanzi.com): `diametro mm\.(\d+(?:,\d+)?)(?!\s*x)` su «Diametro
  mm.21x21» prende «2» (il numero si accorcia per evitare la «x»), «Diametro interno 1/2"» dava «1», «mm.8-12» dava «8».
  Dopo il numero metti sempre `(?![\d.,/"-])` e poi il controllo sulla «x»; e prova la lettura su TUTTE le schede prima di
  usarla (qui faceva scartare 10 schede buone e dava Ø di 1-3 mm).
* **Singolare e plurale nelle regex** (raggruppamento, 2026-11-26): `bocchettoni?\b` NON prende «bocchettone» (dopo
  «bocchetton» viene una «e», niente confine); per i nomi in -e/-i scrivi `bocchetton[ei]\b`. E `fcs n?\b` vuole lo spazio
  dopo «fcs»: per «FCS, M10» serve `fcs(?: n)?\b`. Dopo `unisci_famiglie.py --prova --cambi` guarda anche chi è RIMASTO senza
  famiglia: le regole che non combaciano si vedono solo lì.
* **`unisci_famiglie.py` non toglie le famiglie**: se in un giro una regola troppo larga ha messo in un tipo articoli di altri
  cataloghi e poi la restringi, quelli restano li' (nessuna regola li riguarda piu'). Confronta `codice|famiglia` con il file
  salvato PRIMA del primo giro e riportali a mano com'erano (Tirinnanzi: 4 articoli di Geberit/Caleffi/Giacomini/Aquatechnik).
* **Regole per un catalogo di ricambi generici** (Tirinnanzi: «Placca», «Pulsante», «Rosone», «Tappo», «Rubinetto»...): le
  parole sono le stesse degli altri cataloghi, quindi quasi ogni regola ha il nomeV1 con le parole del catalogo (marche e modelli
  delle cassette `CASS_TIR`, «gomma», «Ø26x250», «lavatrice»). Oltre alla famiglia cambia anche il GIALLO: una regola sicura messa
  in cima toglie il giallo a un articolo che un'altra regola metteva incerto nello stesso tipo. Il controllo e' il diff di
  `codice|famiglia` E di `tipo_incerto` prima/dopo (vedi «Controllo delle famiglie degli altri cataloghi»).
* **`\r` nei nomi letti da un file scritto da Python** (raccordi, 2026-11-27): su Windows `print` scrive righe con `\r\n`;
  un ciclo Bash `while read c; do esporta.py --catalogo "$c"` passa «Geberit\r», `esporta.py` trova 0 articoli e
  SOVRASCRIVE `esportazioni/geberit.json.gz` con un file vuoto. Togli i `\r` (`tr -d '\r'`) e dopo un'esportazione in serie
  controlla che nessun file di `esportazioni/` sia piccolo (< 1 KB).
* **Nei raccordi l'«O-ring» non e' sempre la giunzione**: «Gomito con O-ring per rame» e' a compressione, «Bocchettone 3
  pezzi con O-ring» no (e' la tenuta della sede). E nei Tirinnanzi la Linea «Complementi per impianti igienico-sanitari» ha
  scarichi, riduzioni per aeratori e raccordi per il CARICO della lavatrice: lo scarico si riconosce dal nome e dalla Serie.
* `v2.pulisci` restituisce il **nomeV1 intero** se dopo la pulizia non resta una parola di almeno 3 lettere («FCS, M10, lunghezza 30 mm»): per questo `proponi_attributi.py` può proporre candidati senza senso («5», «0», «m10»). Vanno scartati, non approvati.
* **Foto scaricate in blocco**: `scarica_foto.py <csv> <catalogo>` (una richiesta alla volta, pausa 0,5 s, UA generico, nessun trucco contro i blocchi: un 403 resta da scaricare a mano) scrive `foto/<Catalogo>/_file/` + `mappa.json`; la pagina web ha il menu «Foto» (senza foto / qualità bassa / da verificare) e `/api/foto` con i conteggi.
* **Cartelle di foto consegnate** (2026-11-24): prima di usarle `py -3.15 controlla_foto.py ["Catalogo"] --famiglie` (non
  scrive). Problemi trovati: codici della mappa diversi dal CSV (Geberit senza punti), TIFF con nome .jpg, foto «solo serie»
  date ad altri tipi di prodotto (tolte e scritte in `senza_foto.txt`), progetti estranei dentro `foto/`. «solo serie» vuol
  dire altra misura/colore dello STESSO prodotto, non la foto del tubo su curve e terminali.
* **Foto degli articoli** (`foto/<Catalogo>/<cod_fornitore>.jpg`, vedi `foto/LEGGIMI.txt`): una foto del produttore vale per i codici elencati nella tabella della **stessa pagina prodotto**, non per tutti i codici con le stesse prime 3-4 cifre. In Caleffi la serie 513 ha due pagine e due foto (5134xx / 5136-7xx), il 592 maschio e il 592 femmina hanno foto diverse, il 5360 AUS e il 5360 PN40 non sono il 5360 normale. Codice senza pagina = nessuna foto. caleffi.com risponde 403 ai download da script: i file li scarica una persona dai link (non cambiare lo user-agent per aggirarlo).
* **Ricerca per come parla l'idraulico** (prova su valvole e raccordi, 2026-11-19): `alias_famiglie.json` dà a ogni famiglia i **nomi alternativi** con cui si cerca («rubinetto a sfera», «clapet», «sfiato», «pressfitting»…). Servono solo a *trovare* la famiglia: non sono attributi, non entrano nel nomeV1 né si mostrano come dati del prodotto (regola 1). «alias» = usati; «da_confermare» = dubbi, non usati finché una persona non li sposta in «alias». Non aggiungere alias per parole già scritte nel testo del catalogo, né per pezzi diversi (la «Valvola a sfera» non è la «saracinesca»; «jolly» è un collettore Safety-Plus, non uno sfiato). Le regole di lettura della frase (mezzo pollice → 1/2, tre vie → 3 vie, dritto = diritto, plurali, `1/2` che non trova `1.1/2`) stanno in `web/ricerca.py`; `RICERCA_SEMPLICE=1` torna alla ricerca di prima. `py -3.15 prova_ricerca.py` misura prima/dopo con le frasi di `prove_ricerca.json` (aggiungici frasi VERE sentite da idraulici: quelle scritte da Claude non bastano) e controlla che i nomi in `alias_famiglie.json` siano famiglie esistenti. Il file va in git: sulla VPS arriva con il codice.

## Le due ricerche della pagina web (dal 2026-11-29)

* **Piano dei lavori della ricerca** (dal 2026-12-08): `proposte_ricerca/PIANO.md` dà l'ordine dei passi perché un
  idraulico trovi il pezzo dalla pagina Categorie: prova automatica, numeri e slot, filtri e pezzo normale dentro il
  tipo, parole, dati nuovi per i tipi più cercati… Contiene anche stato, decisioni prese e domande aperte, e le fasi del
  PDF del 7/12. Si riparte da lì e lo si aggiorna a ogni passo finito. Gli script di prova dell'8/12 sono in
  `proposte_ricerca/bozze/`.
* **Prova della pagina Categorie** (passo 1 del piano, 2026-12-08): `py -3.15 prova_categorie.py` (~60 s, non scrive nel
  database) rifà la strada della pagina per le frasi di `prove_categorie.json` (registro, 8/12, PDF: tipo giusto, misura
  giusta, pezzo normale) e per un campione di 2.000 prodotti; salva in `proposte_ricerca/prove/` e `--confronta PRIMA DOPO`
  elenca le frasi migliorate e peggiorate (partenza: `categorie_2026-12-08_partenza.json`). Usa il codice VERO della
  pagina: legge da `web/index.html` il blocco da «/* ===== FAMIGLIE» a «// == fine della logica delle schede» e lo esegue
  con node (serve node), poi chiama le funzioni di `web/server.py` direttamente. Quindi la logica delle schede deve restare
  in quel blocco, in funzioni pure (`schedePerFrase`, `serveCorrezione`, `fraseCorretta`, `dividiFrase`, `vicinanza`): se
  `vistaFamiglie` cambia come sceglie le schede, il cambio va lì dentro, se no la prova misura un'altra pagina. Dopo ogni
  cambio della ricerca: prova prima, prova dopo, `--confronta`; nessuna frase deve peggiorare.
* **Numeri e caselle della pagina Categorie** (passo 2 del piano, 2026-12-08, `filtri_tipo` in `web/server.py`): un numero
  da solo non è mai pressione, PN, temperatura o filettatura (servono «16 bar», «PN16», «90 °C»); tra gli attributi vince
  la TENDINA dei prodotti del tipo e la prima casella libera; fino a 180 è l'angolo se nel tipo più nomi hanno «N°»;
  «16x16x16» / «16 16 16» = valori con tutti 16, «20x16x20» / «80x80» = quei numeri in ordine (×10 se in mm), «20x2» = Ø20;
  «1 3/4» = 1" e 3/4" se nel tipo ce ne sono più di 1.3/4". La risposta ha anche `altre` (le altre letture, la pagina le
  mostra «o 16 bar» cliccabili) e `slot` (le caselle: dalle tendine, a mano in `_SLOT_A_MANO`); la pagina chiede
  `/api/filtri_tipo` appena c'è il tipo, anche senza numeri. I dati dei tipi restano in memoria (`_CACHE_FT`, rifatti
  quando cambia `firma_liste`).
* **Dentro il tipo** (passo 3 del piano, 2026-12-08, `web/server.py`): l'ordine di partenza della pagina di un tipo senza
  frase è `comune` («Più comuni prima», `ordina_comuni`: prima chi non è kit/ricambio/confezione, poi meno parole del nomeV2
  oltre al nome del tipo e alle parole «normali» — uguale, intermedio, diritto —, poi la stessa forma in più marche, poi più
  varianti); con una frase resta la pertinenza, altrove il nome. I filtri (`faccette_tutte`): prima le chiavi degli slot
  (`_chiavi_slot`, `principale`), poi le tendine del tipo, poi gli altri; pressione, temperatura, normativa, peso, EAN in
  fondo e chiusi (`_FILTRI_IN_FONDO`); in fondo a ogni filtro «non specificato» (valore `""`, `f=chiave::`: articoli senza
  quel dato, `NON_SPECIFICATO` in `condizioni`); per Ø, attacco e DN i valori fatti dello stesso numero ripetuto sono una
  voce sola (`valore_unito`: «16 x 16 x 16 mm» = «16 mm», campo `uniti` = i valori scritti da filtrare insieme; anche nei
  chip, `valoreUnito` in `web/index.html`, e nelle caselle). `prova_categorie.py` misura anche «pezzo giusto nei primi 3».
* **Cerca per nome** (pagina iniziale `#/home`, risultati `#/cerca?q=…`): `web/motore.py` costruisce all'avvio del sito un
  indice in memoria (~10-20 s, in sottofondo; si rifà da solo quando il database cambia) e legge la frase come la scrive una
  persona: misure in tutte le grafie (1/2, 1/2", 1/2 pollice, ½, mezzo pollice, G1/2, 0,5", 0.5 pollici, 1.1/4, 1 1/4,
  1"1/4, 11/4, 1,25", pollice e un quarto ·
  Ø20, d20, diametro 20, 20 mm · DN20 · PN16 · M10 · ff, f/f, mf, maschio/femmina, femmina · 3 bar, 230 V, 90°, tre vie), un
  numero da solo vale per tutte le misure possibili, plurali e femminili (radice), `sinonimi_ricerca.json`, nomi alternativi
  delle famiglie (`alias_famiglie.json`), completamento (press → pressare) e correzione (valvla → valvola), codici (anche
  senza zeri davanti, con spazi, a metà). Tutte le parole in E; se insieme non danno niente se ne toglie una e si dice quale.
  Ordine per pertinenza (famiglia > nomeV2 > nomeV1 > attributi > descrizione). La pagina mostra «Ho capito: …», i tipi di
  prodotto trovati (un clic restringe) e i filtri. `RICERCA_SEMPLICE=1` torna alla ricerca di prima (`web/ricerca.py`).
* **Sfoglia per categoria** (`#/famiglie`): macro-categoria (`web/categorie.py`, regole sul NOME della famiglia; una famiglia
  può stare in più macro) → categoria (madre o prima parola) → tipo → articoli con i filtri.
* **Ricerca nella pagina delle categorie** (2026-12-07): a ogni lettera un menu dei tipi piu' vicini (in `web/index.html`,
  `vicinanza`/`menuTipi`, senza server: «gom» -> gomiti, «valvola a sfe» -> valvole a sfera). Le parole DOPO il nome del
  tipo («canotto da 90 geberit»: il nome si ferma alla prima parola con una cifra, `dividiFrase`) le legge
  `/api/filtri_tipo` (`filtri_tipo` in `web/server.py`): per ogni tipo, negli articoli del tipo, la marca (nome del
  catalogo) poi misure (come `motore.misure`), numeri da soli (valore scritto o campo «25-30 mm», mai temperatura /
  compatibilita'), parole (inizio di una parola del valore); ogni parola restringe gli articoli rimasti; se piu' attributi
  hanno il valore vince quello con piu' articoli (pesi `_PESO_NUMERO`, `_PESO_PAROLA`). Il tipo si apre con i filtri
  (`f=chiave::valore`, catalogo = la marca); menu e schede dicono quanti articoli restano o «nessuno con «90»». Prima di scegliere il tipo, in cima al
  menu e sopra le schede, «Ho capito: Attacco 1/2" · Marca Geberit» (le misure scritte come i cataloghi:
  `motore._etichetta_misura`); la categoria scelta dal menu porta con se' la frase, quindi anche i suoi tipi si aprono filtrati.
  Corretto il 2026-12-07: le parole delle misure valgono DOVUNQUE siano scritte («1/2 valvola sfera», «valvola 1/2 a
  sfera»; `RX_MISURA` in `dividiFrase`), i refusi del nome del tipo si correggono con le correzioni di `/api/suggerisci`,
  `filtri_tipo` corregge le parole delle misure («mezza pollice») e usa le equivalenti (DN15 = 1/2"); una parola o un numero
  che nessun attributo ha ma che e' nei nomi («90» delle curve) restringe per nome e va nella ricerca della pagina del tipo
  (`info.testo` -> `q=`); i valori di una misura fanno un chip solo («Attacco: 1/2" (10 valori)», `chipFiltri`).
  Corretto il 2026-12-08 (segnalato dall'utente): dentro una macro-categoria la frase si cercava solo tra i suoi tipi, e
  «valvola a sfera 1/2» scritta in «Raccordi» prendeva «valvola» come «Prolunga per valvole…» e diceva «nessuno con
  «sfera»». Ora se fuori dalla macro c'e' un tipo piu' vicino alla frase (`miglioreVicinanza`) si cerca tra tutti i tipi,
  a pari vicinanza prima quelli della macro, e la barra dice «cercate in tutte le categorie, non solo in «…»»; la macro resta
  nei link solo per i suoi tipi (`macroDi`). «gomito 1/2» in «Raccordi» resta in «Raccordi».
* **«Forse cerchi» nella pagina delle categorie** (2026-12-09, richiesta dell'utente: un nome che non mostra la famiglia ma
  che la ricerca per nome trova): `forseCerchi` in `web/index.html` (nel blocco delle funzioni pure, la prova la usa). Se
  NESSUNA scheda ha davvero tutte le parole (parole intere, non pezzi; la prima parola nel nome della cosa, prima di «per /
  di / a / con»; delle parole rimaste fuori contano quelle che aprono il nome di un tipo), sopra le schede escono al massimo
  5 tipi di `famiglie_trovate` di `/api/articoli` non gia' tra le prime 8 schede; non esce se e' stata tolta la parola e
  resta solo un numero («loctite 55»). Le schede non cambiano. Perche' funzioni la ricerca per nome deve capire la parola:
  se «Forse cerchi» propone cose sbagliate, di solito manca un sinonimo. La voce `intere` di `sinonimi_ricerca.json`
  (`motore.intere`) serve per le parole che sembrano l'inizio o l'errore di un'altra: «colla» dava 4.074 collari e
  collettori e «collante» diventava «collare» (il solo sinonimo non bastava). `prova_categorie.py` conta anche «tipo giusto
  nelle prime 3 schede o in Forse cerchi» (140 su 144 il 2026-12-09).
* **Parole degli idraulici, resto del passo 4** (2026-12-09): `sinonimi_ricerca.json` ha anche `riscritture` (parola o
  frase scritta -> come si legge: «te» = tee, «teflo» = teflon, «raccordo a l» = gomito; vale per motore E pagina Categorie,
  che le riceve con `/api/famiglie`) e `non_abbiamo` (loctite, canapa… -> che cosa proporre: le due pagine dicono che non
  c'e', solo se la parola non trova niente). Quando nessun articolo ha tutte le parole il motore non toglie per prima la
  parola del pezzo (la prima della frase che e' nel nome di una famiglia, non «kit» / «raccordo»: `NON_SOGGETTI`): prima
  «gomito 20 multistrato» toglieva «gomito» e mostrava tubi.
* **Strato derivato** (passo 5 del piano, 2026-12-09): `py -3.15 deriva.py` ricava dai nomeV1, da Linea / Serie e dagli
  attributi sei dati in piu' per cercare e filtrare, nella tabella `materiale_derivato` (45.070 righe, 26.678 articoli):
  `misure` (le misure di OGNI uscita, solo con 2 uscite o piu': «Ø20 · Ø16 · Ø20» del Giacomini «Ø20/2x16/2x20/2»),
  `forma` (uguale / ridotto / con attacco filettato), `tubo` (materiale del tubo, solo se scritto nel nome, nella Serie,
  nella compatibilita' o detto da una pagina del produttore letta: `SISTEMI`, indirizzo e frase su ogni riga; due tubi =
  niente), `tubo_misura` («20x2,25 · 16x2»), `angolo`, `materiale_gruppo` («acciaio» da solo = «acciaio (non
  specificato)», non al carbonio). Moduli, nomeV2 e `attributi.py` non si toccano; i dati NON vanno nell'esportazione:
  **dopo `import_catalogo.py`, `arricchisci.py`, `importa_risultati.py` o `unisci_famiglie.py` rilanciare `deriva.py`**
  (un minuto). La pagina li legge con la vista `attributo_tutti` (materiale_attributo + materiale_derivato, `ta()` in
  `web/server.py`; il motore legge `tubo` e la forma uguale / ridotto) e li mostra con l'origine «ricavato dal nome», il
  testo letto e il link «fonte»; il gruppo del materiale non e' mai una tendina (`prodotti.MAI`). `STRATO_DERIVATO=0`
  spegne tutto (sito e motore). Controlli: `--prova`, `--codice`, `--cerca`, `--scartati misure` (perche' un articolo non ha
  il dato), `--foto` / `--confronta`; correzioni a mano in `derivati_correzioni.json`. Nella frase della pagina Categorie
  (`combacia` in `filtri_tipo`): le misure delle uscite valgono solo per numeri in mm (Ø, DN), un pollice resta all'attacco
  («gomito 1 zincato» = 1", `_uscite_mm`); «20x16x20» passa alle misure se trovano tutti i tee del Ø e altri; «20x2» = tubo
  con «o Ø20»; «curva 90» = filtro «Angolo 90°». Sulla VPS servono anche la tabella e la vista (caricare il database);
  senza la vista il sito va come prima. Numeri e scelte in `proposte_ricerca/PIANO.md`, passo 5.
* **Caselle della pagina Categorie** (passo 6 del piano, 2026-12-09; `filtri_tipo` in `web/server.py`, `capitoCaselle` e
  `menuCasella` in `web/index.html`): per le madri più cercate le caselle nel campo seguono uno «stampino» fisso
  (`_STAMPINI`: Tee = misure in 3 celle + tubo, Riduzione e Manicotto = 2 celle + tubo, Curva / Gomito = 1 cella + angolo
  + tubo, Valvola a sfera = attacco + maschio/femmina); gli altri tipi hanno le caselle delle tendine (passo 2). Si
  mostrano le caselle del primo tipo con articoli (`guida`). Un numero solo su tee e manicotto (`_UGUALE`) propone il
  pezzo uguale con celle tratteggiate («tee 16» -> «16 · (16) · (16)»; un clic scrive «tee 16x16x16»: proposta della
  pagina, non un dato); tre numeri sono le uscite in quell'ordine (l'altro ordine va in `altre`, «o 20 20 16»), due
  numeri diversi valgono in qualunque posto, lo stesso numero ripetuto per tutte le uscite. Il nome della casella è la
  lettura del tipo («Ø», «Attacco», «DN», «Misure»; P4). «lunghezza 250», «h 50», «sp. 2» riempiono quella casella
  (`_RX_DATO`) e un numero solo ha l'altra lettura «o lunghezza …» / «o Ø…» (P1); una casella vuota si mostra solo se
  almeno metà degli articoli del tipo ha il dato (`_COPERTURA`) e con un filtro la scheda scrive «N senza <dato>» (P2).
  Ogni casella porta `valori` (solo quelli che esistono con le altre parole, con il numero di prodotti; prima quelli con
  il numero scritto), `domanda` («Che misura?», «Per che tubo?»: la prima casella vuota è accesa), `scritta` + `occ` (le
  parole della frase da riscrivere: la pagina le ritrova anche scritte in un altro modo, `trovaScritta` /
  `sostituisciScritta` nel blocco delle funzioni pure) e `prima` / `dopo` (le altre parole scritte insieme: in «1/2 ff»
  cambiando l'attacco «ff» resta). Clic su una casella: menu cambia / togli / «Salta questa domanda» (P5). Sul telefono,
  o se non ci stanno, le caselle vanno sotto il campo. Il registro scrive l'evento «casella» (azione valore, proposta,
  togli, salta, altra) e `rivedi_ricerche.py` elenca caselle usate, domande saltate e altre letture scelte.
  `prova_categorie.py` controlla anche le caselle (`"caselle"` in `prove_categorie.json`, una regex per casella scritta
  «Ø: 16 · (16) · (16)», «angolo: 90°», «tubo: ?» = vuota). Per uno stampino nuovo: frasi con le caselle attese, prova
  prima e dopo, browser anche a 375 px. Trabocchetto: il campo della frase si riscrive dall'indirizzo (indietro / avanti,
  un clic su una casella) solo se l'indirizzo non viene da ciò che si sta scrivendo (`input.dataset.q`); prima, cambiando
  l'indirizzo da fuori, restava la frase vecchia e le caselle non si disegnavano.
* **Dopo un catalogo nuovo**: `py -3.15 web/categorie.py` (le famiglie rimaste in «Altro»: aggiungere una regola) e
  `py -3.15 prova_raggiungibili.py --catalogo "Nome" --elenco persi.txt` (per ogni articolo: lo trova il codice, il nome, la
  frase «parlata» con le misure scritte in un altro modo, il nomeV1?). Al 2026-11-29 su 44.372 articoli: codice 100%,
  nome 99,9% (98,1% primo), parlato 100% trovati (64% nei primi 10, 94% al massimo 10 risultati dopo i filtri), nomeV1 100%.
  I «lontani» sono articoli senza attributi che li distinguono (il tipo detto da solo, «piletta»): serve scrivere il modello.
  `py -3.15 prova_ricerca.py` (frasi scritte a mano): 33 su 33 trovano il tipo giusto (prima 9).
* **«1/2 pollice» e pollici con i decimali** (segnalato dall'utente, 2026-11-30): «pollice» da solo vale 1", ma la regola
  prendeva anche il «pollice» di «1/2 pollice»: la frase cercava 1/2" E 1", non trovava niente, toglieva il 1/2 e mostrava
  le valvole da 1". Ora «pollice» vale 1" solo se davanti non c'e' una misura (`_DETTE` in `web/motore.py`), e i pollici
  scritti con i decimali (0,5" · 0.5 pollici · 0,75" · 1,25" · 1.5 pollici · 0,375") diventano le frazioni dei cataloghi
  (`_m_pollice_decimale`). Prova veloce senza riavviare il sito: costruire `motore.Indice()` in un processo a parte (come
  `prova_raggiungibili.py`) e chiamare `motore.cerca`. Il sito (porta 8001) va riavviato per usare il codice nuovo.
* **Errori di battitura in ogni parola** (richiesta dell'utente, 2026-11-29): si corregge sulle PAROLE INTERE dei nomi, dei
  valori e delle famiglie (`Indice.vere`, non sulle radici: «docciaa» → doccia), a distanza 1 (2 dalle 6 lettere in su), prima
  la lettera doppia/scempia (bare → barre, manicoto → manicotto), poi il tasto vicino, poi la parola più usata; la prima
  lettera cambia solo a distanza 1. Le parole delle MISURE si correggono prima di leggere la frase (`correggi_chiavi`: police,
  femnina, mezzp, dizmetro, «tre quatri» = tre quarti, «e un quatto» = e un quarto), ma solo se nessuna parola vera è più
  vicina. Una parola che esiste ma quasi solo come errore di catalogo (cuva, lina) prende anche la parola giusta; se la frase
  intera non trova niente si prova a correggere la parola più rara (`riserva`); due parole attaccate si staccano
  (valvolasfera) e due parole staccate che nei nomi sono una sola si uniscono (dal 2026-11-29, `_unisci_staccate`: «porta
  gomma» = portagomma, anche «porta goma»; «sotto lavello», «mano metro», «troppo pieno»; la condizione vale anche per chi ha
  le due parole staccate, con lo stesso punteggio di prima; non si uniscono due parole di un nome alternativo, «anti gelo»);
  i nomi alternativi si riconoscono anche scritti male (clappet = clapet). Una parola vera che forse è un'altra
  scritta male (grigia/griglia) non si cambia: la pagina propone «Forse cercavi …». Prova: `prova_raggiungibili.py` fa anche la
  frase «errori» (un errore in ogni parola di 4+ lettere): su tutti i 44.372 articoli 99,9% trovati (58 persi), primi 10
  63,8% (senza errori 63,9%); «Forse cercavi» su frasi giuste: 1 su 2.000.
* **Come scrive un idraulico** (richiesta dell'utente, 2026-11-30: «1/2 o un mezzo, pollice o pp o altro»). `web/motore.py`
  legge anche: unità dei pollici attaccate o staccate (1/2 pp, 1/2pp, 1/2 poll., 1 1/4poll come RS Components, 1/2 pol,
  1/2 inch, 1/2'' ’’ ”; `_UNITA_POLLICE`: «pp» e «pol» solo dopo una frazione o un numero da 0 a 6, «tubo 20 pp» resta
  polipropilene) · quarti «impropri» 5/4 = 1"1/4, 6/4 = 1"1/2, 8/4 = 2" (negli articoli solo con il segno ": Geberit
  «Ø5/4"»), «cinque / sei quarti» · pollici misti («pollice e mezzo», «1" e 1/2», «2 pollici e mezzo»; «un metro e mezzo» =
  1500 mm) · due misure con la «x» (3/4x1/2; «1x3/4» = 1" x 3/4"; anche negli ARTICOLI «M10x1/2"F», «Ø3/4"Mx1/2"F»,
  «Ø1/2"mx3/8"f»: prima il pollice dopo la «x» si perdeva, `_PRIMA_POLL`) · maschio/femmina fxf, f-f, f.f., mxf, m-f,
  m x f, mxm, bimaschio, bifemmina, fem/femm, masc/masch, «1/2 mm» = maschio/maschio; dal 2026-12-07 (registro) anche
  staccate e con una lettera sola: «m f», «f f», «m m», «maschio f», «m femmina», «f maschio», «maschio x femmina» = la
  coppia (`_m_mf`, `_m_mf_staccate` solo nella domanda: negli articoli «m» può essere metri; negli articoli cambiano solo 3
  testi «femmina x maschio», ora letti come coppia) · Ø: «fi 20», φ20, «diametro esterno
  20», «Ø est. 20» · «16 atm» = bar · numeri a parole da 2 a 999 («curva a novanta gradi», «sedici per due»; non
  un/uno/una, `_numeri_a_parole`) · «mi serve», «cerco», «avete», «c'è» non si cercano (STOP; prima «serve» diventava
  «serie» e «cerco» «cercafughe») · «codice 549922», «cod.», «rif.», «ean» davanti al codice.
  Misure equivalenti, solo per TROVARE e dopo chi le scrive come la frase: 3/4" ≈ DN20 ≈ Ø26,9 del tubo d'acciaio
  (`POLLICE_DN`, `POLLICE_OD`, EN 10255); un decimale da solo può essere un pollice («valvola 1,25»). Intervalli: un valore
  dentro il campo di un attributo («collare 28» trova i collari 25-30 mm e 25-28, «riduttore 3 bar» il campo 1÷6 bar,
  `_intervalli_attributo`; la temperatura solo se si scrive °C, mai per «90 gradi», che può essere un angolo).
  Correzioni: le parole di «conosciute» in `sinonimi_ricerca.json` non si correggono (canapa diventava «canna» e trovava
  2.038 canne fumarie, ricotto → «ridotto», chiusino → «chiuso», marche che non vendiamo): se non trovano niente si tolgono e
  la pagina lo dice; una parola non è un errore se c'è in un'altra forma (pozzo / pozzi, `Indice.vere_rad`); le parole col
  trattino contano anche unite (o-ring → «oring» non diventa più «ring»). Quando la frase intera non trova niente si toglie
  prima la parola corretta o completata, poi quella trovata solo nella descrizione, poi le misure e le parole che non sono un
  tipo di prodotto (prima si toglieva la più comune, spesso «valvola»: «manicotto 1/2 femm» toglieva il 1/2).
  Nomi alternativi nuovi (`alias_famiglie.json`): telefono doccia, doccino, tavoletta / copriwater / asse wc, armaflex,
  mannesmann / tubo ferro / tubo zincato, tubo stufa / fumi, comignolo, staffa radiatore, collettore pavimento, testina
  termostatica, pompa pozzo / drenaggio / ricircolo, autoclave, saldatrice polifusione, flessibile miscelatore, rubinetto
  giardino; un nome alternativo vale la famiglia, ma mette prima chi ha anche le parole scritte. Sinonimi nuovi: stufa →
  fumaria, cabina → box, muffola → manicotto, alpex → multistrato, t → tee, sanitario → idrosanitario, clic/clac.
  Dopo una misura valgono anche le unita' scritte male (polll, polo, polici, pollico; non polietilene) e si correggono
  trequarti, doppia/doppio, masc; le abbreviazioni di 3 lettere rare nei nomi si completano («rac», «rid», «gom», «man»,
  «nip», «rub», «val» = raccordo, riduzione, gomito, manicotto…; prima «rac» diventava «rav»); «cr», «ott», «nich» =
  cromato/cromo, ottone, nichelato.
  Prove: `py -3.15 prova_lettura.py` (183 modi di scrivere misure e sigle con il risultato atteso, senza database, un
  secondo; col motore di prima 61 non andavano) e `prova_ricerca.py` (60 frasi, tutte col tipo giusto; la ricerca semplice
  ne trova 15). La frase «parlata» di `prova_raggiungibili.py` usa anche le grafie nuove (1/2 pp, 5/4, sei quarti, fxf,
  bimaschio, fi 20). Confronto sullo stesso campione (`--campione 6000`, frasi nuove), motore di prima → nuovo: parlato
  trovati 93,8% → 100%, primi 10 58,8% → 62,7%, al massimo 10 con i filtri 87,9% → 94,0%; con un errore in ogni parola
  trovati 92,2% → 99,3%, primi 10 57,5% → 62,1%; codice, nome e nomeV1 invariati (100%).
  **Velocità** (trabocchetto, 2026-11-30): `alias()`, `sinonimi()` e `parole_extra()` si calcolano una volta per versione
  del file JSON (`_da_file`). Prima `alias()` rileggeva tutte le frasi del file (con `misure()`) a ogni parola cercata: con
  la lettura più ricca una ricerca era passata da ~7 a ~47 ms. Dopo una modifica al motore misurare anche il tempo (mediana
  di una ricerca ~6 ms, indice ~20 s all'avvio): `prova_raggiungibili.py` che dura molto più del solito è il segnale.
* **Registro delle ricerche** (2026-11-30, rifatto il 2026-12-07): la PAGINA manda gli eventi a `POST /api/registra`
  (`registra_evento` in `web/server.py`: solo campi noti, testi corti, al massimo 8 KB) e il server li scrive in
  `log/ricerche.jsonl` (non va su git; niente indirizzi né dati di chi cerca; `RICERCA_REGISTRO=0` lo spegne; oltre 5 MB
  diventa `.1`; un'istanza di prova scrive in un altro file con `--registro log/ricerche_prova.jsonl`, come fa
  «db-serio-web-prova» in `.claude/launch.json`: le prove non sporcano il registro vero). Eventi (`REG`, `regRicerca`,
  `regScelta` in `web/index.html`): «cerca» = una ricerca FINITA (il risultato o il menu resta 2 secondi sullo schermo, o si
  sceglie qualcosa, o si lascia la pagina; «dove» = menu, cerca, categorie, famiglia; n, np, parole tolte e corrette, «forse
  cercavi», i primi 3 tipi come sono SULLO SCHERMO; la stessa frase scritta nel menu e poi cercata con Invio si scrive una
  volta), poi le scelte: «tipo» (con il posto del tipo scelto), «filtro», «apre» (con il posto del prodotto), «tendina»,
  «sugg» (voce del menu), «forse»; «s» = un numero a caso della scheda del browser (sessionStorage) che lega ricerche e
  scelte. Fino al 2026-12-07 si scriveva una riga per richiesta, anche a metà parola (righe senza «ev»: valgono come
  ricerche). `py -3.15 rivedi_ricerche.py [--da AAAA-MM-GG] [--file …]` elenca: frasi senza risultati, parole tolte e
  corrette, «forse cercavi», frasi che trovano qualcosa ma dopo NESSUNA scelta, frasi RISCRITTE subito dopo (frase -> frase
  nuova: che parola mancava?), tipo scelto per frase e in che posto era (oltre il 3° = ordine dei tipi da guardare), filtri e
  tendine usati per tipo, posto degli articoli aperti; le pause mentre si scrive («valvola a» e poi «valvola a sfera») non
  si contano. Sono le frasi VERE degli idraulici: da qui sinonimi, nomi alternativi, «conosciute», frasi per
  `prove_ricerca.json`. Sulla VPS il registro è nella cartella del progetto. Il primo giorno ha già mostrato un difetto:
  «maschio f» / «m f» si leggevano come maschio E femmina (60 valvole invece delle 221 di «mf»): corretto.
* **Ordine dei tipi trovati** (2026-12-07, `motore.ordina_tipi`: schede «Tipi di prodotto» dei risultati e menu mentre si
  scrive): prima i tipi la cui TESTA del nome (le parole prima di «per / di / a / con / ( / ,», `parole_testa`) ha la PRIMA
  parola della frase, in ordine di scrittura (solo parole e nomi alternativi, non misure né numeri); poi quante parole della
  frase ci sono nel nome del tipo o della madre; poi la famiglia di un nome alternativo, la testa del nome proprio, la testa
  della madre; in fondo «da precisare», ricambi, accessori, assortimenti; poi quanti articoli FORTI (punteggio vicino al
  migliore senza il premio del nome corto, `FORTE`), il punteggio migliore, il posto del primo articolo. Prima l'ordine era
  quello del primo articolo trovato: «bocchettone 3/4» metteva prima la guarnizione per bocchettoni, «piletta» griglie e
  coperchi, «tee 16» il tee «da precisare». Prova su 5.000 frasi «parlate» di articoli a caso: tipo giusto per primo 65,3% →
  73,2%, nei primi 3 82,1% → 88,6%, nei primi 8 94,9% → 97,1%; frasi di `prove_ricerca.json` col tipo giusto per primo 58 →
  60 su 63; ~0,02 ms. L'ordine degli ARTICOLI non è cambiato (nei risultati di «bocchettone 3/4» le guarnizioni vengono
  ancora prima dei bocchettoni: da guardare con il registro).
* **Prodotti con le tendine** (richiesta dell'utente, 2026-12-07): gli articoli dello STESSO CATALOGO con lo STESSO nomeV2
  (senza badare alle maiuscole) sono un prodotto solo; la pagina ne mostra uno per riga/scheda con una tendina per ogni
  attributo che cambia, e scegliendo un valore passa al codice giusto (le scelte che non esistono con le altre stanno in
  «Con altre scelte»). Regole in `web/prodotti.py` (`CHIAVE_SQL`/`chiave`, `assi`): le tendine si provano nell'ordine
  `PRIMA` (gamma, misure, attacco, finitura, colore, materiale…) ed entra solo un attributo che separa ancora varianti
  (cosi' peso, temperatura del modello e simili restano valori della variante); EAN e peso mai; «Codice» solo se due
  articoli hanno nome e attributi uguali. La famiglia NON e' nella chiave (dentro una famiglia/ricerca contano solo gli
  articoli filtrati; tra i tipi di una madre lo stesso nome e' lo stesso prodotto). Al 2026-12-07: 44.372 articoli =
  13.365 prodotti (9.263 senza varianti, 110 con la tendina «Codice»). `/api/articoli?unisci=1` pagina per prodotti
  (`totale_p`, `prodotti` = {righe, assi, n, nome}); la pagina li usa sempre, «Articoli» nella barra (`art=1` nell'indirizzo)
  torna a un codice per riga. Ovunque c'era un numero di articoli c'e' anche quello dei prodotti (`np` in /api/famiglie,
  macro, madri_p, proposte, faccette «articoli / prodotti», tipi trovati, suggerimenti con `motore.Indice.prodotti`). Se un
  prodotto mescola cose diverse, il problema e' il nomeV2 (manca un attributo o resta qualcosa nel nome), non la pagina.
  Lo stesso giorno l'utente ha fatto TOGLIERE dalla pagina del tipo il riquadro «Famiglie raggruppate in questo tipo»
  (famiglie confluite e gialli): non gli serve. `/api/varianti` resta sul server ma la pagina non lo chiama piu'; i gialli
  si vedono ancora con `unisci_famiglie.py --prova --dubbi`.
* Una parola nuova di chi cerca (sinonimo) va in `sinonimi_ricerca.json`; un nome alternativo di una famiglia in
  `alias_famiglie.json`; una parola giusta che i cataloghi non hanno (da non correggere) in «conosciute». Non sono attributi
  (regola 1). Dopo ogni modifica a `web/motore.py`: `prova_lettura.py`, poi `prova_ricerca.py` e `prova_raggiungibili.py`.
* **Copertine** (richiesta dell'utente, 2026-12-07): ogni tipo, categoria e macro-categoria ha UNA foto, la piu' generale e
  che rende meglio l'idea, scelta GUARDANDO le foto degli articoli: `copertine.json` (`famiglie`, `categorie`, `macro`;
  percorsi dentro `foto/`, si corregge a mano). `scegli_copertine.py --fogli CARTELLA` prepara i fogli con le candidate,
  `--scrivi CARTELLA` scrive le scelte, `--mancanti` elenca i tipi senza. Al 2026-12-07: 919 tipi su 1.057, 18 macro,
  88 categorie. Dopo un catalogo, una famiglia divisa in tipi o un nome di famiglia cambiato: `--mancanti` e scegliere le
  nuove (le copertine sono legate al NOME della famiglia). Un tipo senza foto adatta resta con le iniziali.
* **Velocità del sito** (2026-12-08, `web/server.py`; prova: le risposte di 74 chiamate tipiche identiche a prima, tempo
  totale 34,5 → 5,8 s). (1) Foto: la cartella `foto/` si ricontrolla ogni 15 s IN SOTTOFONDO (`_rileggi_foto`, un
  `listdir` per cartella: 887 → ~120 ms); le ricerche usano l'indice che c'è e non aspettano (prima pause di 1,4-1,9 s ogni
  15 s); si aspetta solo la prima lettura. (2) Famiglia con gli articoli «anche»: `(m.famiglia_id = X OR m.codice =
  ANY('{…}'::text[]))` con i codici letti prima (`anche_sql`, senza ORDER BY), NON `OR EXISTS (SELECT … tipo_incerto)`:
  PostgreSQL stimava meta' degli articoli e i filtri di una famiglia leggevano tutti gli attributi (1,3-1,6 s → 0,04-0,3
  s). Scartate anche `IN (… UNION ALL …)` (con «senza foto» fino a 58 s) e `= ANY(ARRAY(SELECT …))` (elenco scorso a ogni
  riga). (3) Gli elenchi lunghi (codici del motore, articoli «anche», codici con foto) si passano come UN testo
  `'{"a","b"}'::text[]` (`elenco_sql`): una lista Python diventa `ARRAY['a',…]`, lenta da scrivere e da leggere; oltre
  1.000 codici si confronta `m.codice COLLATE "C" = ANY(…)` (`colonna_codice`: stesso risultato perche' la collazione del
  database e' deterministica, ma l'elenco non si ordina con la collazione italiana, lenta su Windows; «rubinetto» 415 →
  270 ms). (4) Risposte compresse (gzip livello 5) se il browser le accetta e sono di almeno 1 KB: «a pressare» 1,6 MB →
  72 KB, elenco famiglie 617 → 83 KB, pagina 126 → 35 KB; le foto no. (5) Avvio: la porta si apre PER PRIMA, poi il
  controllo del database e l'indice (~13-20 s; intanto `/salute` risponde e la ricerca usa quella semplice). Una seconda
  copia sulla stessa porta si ferma subito («porta gia' occupata»): su Windows `SO_REUSEADDR` lasciava aprire la stessa
  porta a DUE copie (le richieste andavano a caso alla vecchia), quindi `allow_reuse_address` solo fuori da Windows; coda
  di 128 connessioni. Per misurare con curl su Windows usa `127.0.0.1`: con `localhost` prova prima ::1 e aggiunge ~200 ms
  a ogni connessione (il browser no). (6) Le liste chieste a ogni apertura della pagina, `/api/cataloghi` e
  `/api/famiglie` (0,6-1,6 s, `count(DISTINCT …)` su tutti gli attributi), restano pronte in memoria (`lista_pronta`, anche
  compresse; ora 3-30 ms) e si preparano all'avvio. Si ricalcolano quando cambia `firma_liste`: contatori di PostgreSQL delle
  tabelle in `_TABELLE_LISTE` (entro ~1 s dalla modifica) e date dei file JSON delle famiglie. Una tabella o un file nuovo
  letto da quelle due liste va aggiunto lì, se no la pagina mostra numeri vecchi.

## File principali

`schema.sql` (tabelle) · `import_catalogo.py` · `arricchisci.py` (nomi + attributi di un catalogo) · `anteprima.py` (controllo riga per riga senza scrivere) · `arricchimento/` (`attributi.py` elenco attributi, `comuni.py`, `v2.py`, `cataloghi/` un modulo per catalogo, `tipi/` famiglie madre divise in tipi, `parse.py`/`sito.py`/`web.py`/`famiglie.py` = Air Control) · `proposte_tipi/` (proposte delle famiglie divise in tipi; `STATO.md` = fatte e da fare, lo scrive `stato_tipi.py`) ·
`smista_famiglie.py` · `proponi_famiglie.py` · `unisci_famiglie.py` · `prova_tipi.py` (prova / fotografia / confronto di una madre divisa in tipi) · `assegna_per_prefisso.py` · `segna_nuove.py` (+ `famiglie_nuove.json`, non più usati) · `proponi_attributi.py` (`--parole`) · `controlla_regressione.py` · `esporta.py` · `importa_risultati.py` · `alias_famiglie.json` · `sinonimi_ricerca.json` · `prova_ricerca.py` (+ `prove_ricerca.json`) · `prova_raggiungibili.py` (ogni articolo si trova?) · `prova_lettura.py` (come si leggono le misure scritte dagli idraulici, senza database) · `prova_categorie.py` (+ `prove_categorie.json`: la pagina Categorie trova tipo, misura e pezzo giusti?) · `deriva.py` (strato derivato della ricerca: misure per uscita, forma, tubo, angolo, gruppo del materiale; + `derivati_correzioni.json`) · `rivedi_ricerche.py` (che cosa cercano davvero sulla pagina: `log/ricerche.jsonl`) · `web/` (pagina di consultazione, `avvia_web.bat`, porta 8001; `motore.py` = ricerca per nome, `categorie.py` = macro-categorie, `ricerca.py` = ricerca semplice di prima).
