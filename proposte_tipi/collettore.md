# Famiglia «Collettore»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/collettore.py` (in `MODULI`). Come è andata:
* 816 collettori di 8 cataloghi nei tipi qui sotto, più la famiglia **«Collettore / derivazione per gas refrigerante»** (13,
  Tecnogas / Tecnosystemi) che diventa un tipo della madre senza cambiare nome né articoli, più 11 articoli portati dentro
  da famiglie di un catalogo solo o senza famiglia (Caleffi «Cassetta con collettore» serie 359: 4; Aquatechnik «Corpo
  collettore Multirapid»: 6; Caleffi «Kit collettore con by-pass … per 671»: 1); 5 pezzi Geberit escono (placche e
  manopole dell'unità Compact in «Placca» e «Maniglia»): la scheda conta **835 articoli in 10 tipi**;
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i collettori e gli 11 + 5 articoli detti, 0 articoli fuori
  dalla madre; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` invariato
  (32 frasi su 33);
* riesportati gli 8 cataloghi toccati (Air Control, Aquatechnik, Caleffi, Geberit, Giacomini, Tece, Teco, Watts).

L'elenco articolo per articolo è in [collettore_articoli.csv](collettore_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

816 articoli, 138 nomeV2 diversi: Giacomini 387, Caleffi 292, Aquatechnik 43, Tece 32, Air Control 20, Teco 19, Geberit 15,
Watts 8. Collettori di distribuzione dell'acqua (semplici, in barra, complanari, componibili, premontati con valvole,
detentori, flussimetri, gruppi e coppie di collettori), collettori di centrale termica e portastrumenti, collettori per
pannelli radianti e sonde geotermiche, collettori sanitari acqua calda / fredda, collettori gas (Teco K2), collettori VMC
(Air Control), pezzi dell'unità Compact Geberit.

## Che cosa dice la ricerca online

* **ETIM** ha una classe sola per i collettori dell'acqua:
  [EC010292 «Manifold for hydronic circuits»](https://viewer.etim-international.com/class/EC010292?lang=en-GB) (gruppo
  EG015410 «Distribution systems and components»; sinonimi manifold for underfloor heating, distributor for surface
  heating, heat distributor / collector for snow melting systems) e tiene come **caratteristiche** materiale, valvole sul
  primario, «Expandable» (componibile), numero di gruppi, misura di portata (flussimetro), bilanciamento statico / dinamico,
  termometro, cassetta («With casing»).
* I **cataloghi** dividono per impianto e per costruzione: Caleffi «Componenti per centrali termiche», «Collettori e cassette
  di ispezione», «Collettori con valvole di intercettazione / preregolazione», «Collettori di distribuzione», «Collettori
  distribuzione impianti a pannelli», «Collettori per impianti idrosanitari», «Componenti impianti geotermici»; Giacomini
  «Collettori premontati», «Collettori componibili e modulari», «Altri collettori in barra», «Ricambi»; Teco «Sistema
  distribuzione sottotraccia K2» (gas) e «Sistema modulare K4 / K-Bloc» (acqua).

**Conclusione**: prima l'**impianto** quando è scritto, poi per i collettori di distribuzione dell'acqua che non dicono
l'impianto (radiatori? sanitario? il testo non lo dice) la **costruzione**, come i capitoli Caleffi / Giacomini; materiale,
derivazioni, flussimetro, coibentazione restano filtri.

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Collettore con valvole / premontato** | collettori con valvole di intercettazione, detentori, flussimetri, premontati, gruppi e coppie | «premontato», «intercettazione», «valvola», «detentore», «flussometro», «misuratore di portata», «contalitri»; Serie Giacomini «Collettori premontati» | 357 | Giacomini 201, Caleffi 145, Tece 7, Aquatechnik 4 |
| **Collettore semplice / in barra** | barre senza valvole, ciechi, complanari, monoblocco, lineari, a 2-3 vie | «semplice», «cieco», «barra», «complanare», «monoblocco», «lineare», «N vie», «partenze»; Serie Giacomini «Altri collettori in barra» | 213 (+9) | Giacomini 107, Caleffi 88, Aquatechnik 8, Tece 6, Geberit 4 |
| **Collettore componibile / modulare** | collettori a moduli che si uniscono | «componibile», «modulare», «Multirapid»; Serie Giacomini «Componibili e modulari» | 79 | Giacomini 51, Aquatechnik 28 |
| **Collettore per pannelli radianti / circuiti geotermici** | collettori dei pannelli radianti e delle sonde geotermiche | «pannelli», «radiante», «Geo», «TECEfloor», «circuiti di riscaldamento»; Serie Caleffi «Impianti pannelli», «Impianti geotermici»; Linea Giacomini «Climatizzazione radiante» | 67 | Giacomini 27, Caleffi 23, Tece 17 |
| **Collettore per centrale termica / portastrumenti** | collettori di centrale termica, per gruppi di rilancio / circolatori, portastrumenti | «centrale termica», «portastrumenti», «circolatori», «gruppi rilancio»; Serie Caleffi «Componenti per centrali termiche»; Watts | 47 | Caleffi 28, Aquatechnik 9, Watts 8, Tece 2 |
| **Collettore per impianti idrosanitari** | collettori acqua calda / fredda, unità Compact | «sanitario», «calda/fredda», Serie Caleffi «Impianti idrosanitari»; fluidi «acqua potabile» | 32 (+12) | Caleffi 13, Teco 13, Geberit 6 |
| **Collettore per VMC / canali dell'aria** | collettori dell'aria (plenum di distribuzione) | Air Control, «VMC» | 20 | Air Control 20 |
| **Collettore / derivazione per gas refrigerante** | collettori e derivazioni a Y in rame per multisplit | la famiglia che c'era | 13 | Tecnosystemi 7, Tecnogas 6 |
| **Collettore per gas** | collettori gas sottotraccia | «gas», Linea Teco «Indice Gas» | 6 | Teco 6 |
| **Collettore (da precisare)** | | Giacomini «Collettore 1" X3/4"E /6 R588Z inox, modello R553FSX146» | 1 | Giacomini 1 |

Totale 835 nella scheda (gli «anche» una volta).

## Scelte fatte (senza chiedere)

1. **Costruzione per i collettori che non dicono l'impianto** (650): «per radiatori» non è mai scritto; molti collettori
   Caleffi / Giacomini servono a radiatori, pannelli e sanitario insieme. I tre tipi di costruzione sono quelli dei capitoli
   dei cataloghi.
2. **Un solo tipo «con valvole / premontato»** (357): il flussimetro (indice dei collettori per pannelli) resta nel nome e si
   trova cercando; se servisse, si divide in «con flussimetri» e «con valvole / detentori».
3. **Famiglia «Collettore / derivazione per gas refrigerante» dentro la madre** come tipo (come «O-ring» in «Guarnizione»).
4. **Portati dentro**: Caleffi «Cassetta con collettore … acqua calda / fredda, serie 359» (idrosanitari), Aquatechnik «Corpo
   collettore Multirapid» (componibile), Caleffi «Kit collettore con by-pass … per 671» (pannelli in giallo: il 671 è nella
   Serie «Collettori distribuzione impianti a pannelli»).
5. **Fuori**: placche e manopole dell'unità Compact Geberit in «Placca» e «Maniglia» (dove sono già le altre placche Compact).
6. **«Gruppo collettore» non più giallo** (la regola di `famiglie_comuni.py` lo era perché non era sicuro che fosse un
   collettore: lo è, con valvole o premontato).

## Gialli e «anche»

* **Tece TECEflex / TECElogo** «Collettore a 2 / 3 vie Ø16x3/4"» e **Geberit** «Collettore 2 / 3 partenze … SiBr», «FlowFit 3
  vie»: fluidi «acqua potabile» e «riscaldamento» (dal sito): tipo di costruzione, anche idrosanitari.
* **Teco K-Bloc CK2 / CK3** (Linea «Indice Acqua»; il sito dà le norme KTW di acqua potabile ma «sanitario» non è scritto
  come nei K4): idrosanitari in giallo.
* **Geberit** «Duplex Compact», «Raccordo doppio per collettore Compact», «Ricambio corpo valvola collettore Compact»:
  idrosanitari in giallo (pezzi dell'unità collettore Compact).
* **Aquatechnik** Fusio-Technik «collettore distribuzione SDR … Ø125 … uscite» (Serie «Kit centrale termica, collettori e
  pezzi speciali»): centrale termica in giallo, anche semplice; Safety-Plus «collettore a croce / a sorpasso / di
  derivazione Ø20x16x20» (pezzi di distribuzione chiamati collettore): semplice in giallo; «Jolly in cassetta»: con valvole
  in giallo.
* **Caleffi** Serie «Collettori e cassette di ispezione» senza parole di valvole («Collettore coibentato interasse … derivazioni»,
  «Collettore 3/4X3 1/2M-13»): semplice in giallo («semplice» non è scritto).
* **Giacomini** «Collettore 580 3/4 3 att R580CY063» (Serie «Collettori premontati», nessuna parola di valvole): con valvole
  in giallo.

## Falsi amici (restano nelle loro famiglie)

«Separatore idraulico» (Caleffi Sepcoll «Separatore esterno … derivazioni»), «Separatore d'aria», «Ripartitore di calore»,
«Modulo di collegamento termostati» (Caleffi «Barra di comando», Tece «Distributore di regolazione»), «Barra filettata»,
«Raccordo a Y» (Piana «Distributore 3 vie a Y»). Restano nelle loro famiglie anche gli accessori: «Cassetta per collettori»,
«Supporto per collettori», «Modulo per collettore», «Terminale per collettore», «Kit collegamento collettore/separatore
idraulico», e i tipi delle altre madri «Valvola a sfera per collettore», «Tappo per collettore».

## Da rivedere

* Senza famiglia, non portati dentro (accessori, non collettori): Air Control «Accoppiamento collettore VMC Ø90»,
  Aquatechnik «Rubinetto per collettore Multirapid» (2), Caleffi «Kit assemblaggio collettore, serie 110», «Ricambio guscio
  collettore 3 attacchi per 650732».
* «Collettore con valvole / premontato» è grande (357): si può dividere con il flussimetro se serve.
