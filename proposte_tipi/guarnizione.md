# Famiglia «Guarnizione»: tipi (2026-11-27)

**Applicata il 2026-11-27** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo («Scelte fatte», «Da rivedere»). Regole in `arricchimento/tipi/guarnizione.py` (in `MODULI`);
`tipi.CHIAVI` ora carica anche `compatibilita` (serve per i ricambi Geberit). Come è andata:
* 889 guarnizioni di 19 cataloghi nei tipi qui sotto, più la famiglia **«O-ring»** (112 articoli di 14 cataloghi) che diventa
  un tipo della madre senza cambiare nome né articoli, più 2 articoli che erano senza famiglia (Geberit «Anello in gomma 2"»,
  Tirinnanzi «Gommatela nera spessore 5 mm con due tele inserite»): la scheda conta **1.003 articoli in 13 tipi**;
* controllo: fotografia codice|famiglia|giallo/anche di tutti i 44.372 articoli prima e dopo (`prova_tipi.py --foto` /
  `--confronta`): cambiano solo le 889 guarnizioni e i 2 articoli nuovi, 0 articoli fuori dalla madre; secondo giro di
  `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` invariato (32 frasi su 33);
  `controlla_regressione.py`: nessuna differenza (nomi e attributi non toccati);
* riesportati i 19 cataloghi toccati.

L'elenco articolo per articolo (tipo, giallo sì/no, «anche») è in [guarnizione_articoli.csv](guarnizione_articoli.csv) (si
apre con Excel, separatore `;`).

## Che cosa c'era dentro

889 articoli, 347 nomeV2 diversi, tutti in un solo tipo: Tirinnanzi 512, Geberit 85, Raccorderie Metalliche 53, Ghidini 43,
Effebi 37, Plasson 25, Eurotis 19, Oter 19, Bampi 18, GBD 18, Tecnogas 18, Neoperl 11, Lira 9, Tecnosystemi 7, Tece 6,
Caleffi 3, Piana 3, Teco 2, K-Flex 1. Guarnizioni per flange (PN / DN), piane e coniche per raccordi e bocchettoni (fibra,
gomma, PTFE, rame, alluminio; per acqua e per gas), per radiatori, dischetti e scodellini per le sedi dei rubinetti,
sottopiletta / sottorubinetto, per sifoni, pilette e tubi di scarico (a labbro, lamellari), per cassette WC (campane,
batterie, bacinelle), per canne fumarie, ricambi di valvole industriali (sedi in PTFE), assortimenti e giuntura in fogli.
Accanto c'era la famiglia «O-ring» (112: anelli per raccordi a pressare RM / Effebi, ricambi Caleffi, Tirinnanzi, Tece…).

## Che cosa dice la ricerca online

* **ETIM** tiene le guarnizioni nel gruppo «Seals» (EG015910) e le divide per **forma / uso**: guarnizioni per flange
  ([EC010676 «Rubber flange gasket (DIN)»](https://viewer.etim-international.com/class/EC010676?lang=en-GB),
  [EC010704 «Graphite flange gasket (DIN)»](https://viewer.etim-international.com/class/EC010704?lang=en-GB),
  [EC004637 «Fibre flange gasket»](https://viewer.etim-international.com/class/EC004637?lang=en-GB): solo per le flange il
  materiale fa la classe), O-ring ([EC010584 «Rubber O-ring seal»](https://viewer.etim-international.com/class/EC010584?lang=en-GB))
  e guarnizioni piane ([EC001181 «Equipment seal»](https://viewer.etim-international.com/class/EC001181?lang=en-GB): «flat
  gasket used to create a seal between two surfaces», sinonimi fibre washer, copper ring, PTFE ring, sealing washer).
  Materiale, durezza Shore, Ø interno / esterno, spessore, PN, marchi gas / acqua (DVGW, KTW) sono **caratteristiche**.
* Il **catalogo Tirinnanzi** (512 guarnizioni) divide per **uso**: «Guarnizioni per sedi rubinetto», «per sanitari» (sono
  quelle per raccordi), «per bocchettoni ghisa», «per flange», «per termosifoni», «sottorubinetto / sottopiletta», «per
  batterie e cassette WC», «giunti in gomma per scarichi WC», «membrane ed accessori per scaldabagno».
* **Plasson** 911A / 911G «Guarnizione anima acciaio» (pagine plasson.it, Raccordi testa-testa): PN 10-40 / MOP 5, DN, Ø
  interno ed esterno; la parola «flangia» non c'è.

**Conclusione**: per la **parte a cui va** (come Tirinnanzi, e come ETIM per flange / O-ring / piane), con l'O-ring come tipo
suo; materiale, gas / acqua, misure restano filtri.

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Guarnizione per raccordi e bocchettoni** | piane / coniche per raccordi filettati, bocchettoni, dadi, contatori, tubi carico lavatrice; per acqua e gas | «per raccordi», «bocchettoni», «per dado», «contatori»; Serie Tirinnanzi «per sanitari», «bocchettoni ghisa»; Eurotis; Neoperl gas | 246 (+12) | Tirinnanzi 197, Eurotis 19, RM 18, Neoperl 7, Geberit 3, Effebi 2 |
| **Guarnizione per scarichi (sifoni, pilette, tubi)** | sottopiletta, sifoni, pilette, troppopieno, tubi e raccordi di scarico (a labbro, lamellari, anelli) | «sifone», «piletta», «sottopiletta», «troppopieno», «a labbro», «lamellare», «innesti scarico»; Ghidini, Lira; compatibilità Geberit (sifoni, manicotti PE…) | 155 (+13) | Geberit 50, Tirinnanzi 48, Ghidini 36, Lira 9, Bampi 8, Tece 3, Piana 1 |
| **Guarnizione per flange** | guarnizioni da flangia PN / DN | «per flange / flangia», «PN… DN…»; Serie flange (Oter, RM, Tirinnanzi); Plasson «anima in acciaio» in giallo | 144 | Tirinnanzi 77, RM 28, Plasson 21, Oter 12, Geberit 6 |
| **O-ring** | anelli a sezione tonda | «O-ring», «anello OR…» (la famiglia «O-ring» che c'era, + Ghidini «Guarnizione O-ring», anche scarichi) | 119 | RM 36, Tirinnanzi 19, Caleffi 15, Aquatechnik 8, Effebi 7, Ghidini 7, altri 27 |
| **Guarnizione per cassette e scarico WC** | campane, batterie, bacinelle, valvole di scarico, curve tecniche e tubi di cacciata | «cassetta», «WC», «batteria», «campana», «pulsante», «curva tecnica», «valvola di scarico»; Serie Tirinnanzi «cassette WC»; Bampi «Risciacquo WC»; compatibilità Geberit | 98 (+10) | Tirinnanzi 68, Geberit 17, Bampi 10, Tece 3 |
| **Guarnizione per rubinetteria (sedi, vitoni, aeratori)** | dischetti e scodellini per le sedi, vitoni, sottorubinetto, aeratori | Serie «Sedi rubinetto», «Ricambi per rubinetti»; «rubinetto», «sottorubinetto», «aeratore», «cartuccia interna» | 75 (+7) | Tirinnanzi 69, Neoperl 4, Piana 2 |
| **Guarnizione per valvole e apparecchi** | ricambi di valvole (sedi PTFE, valvole a farfalla, saracinesche), pompe, riduttori GPL, scaldabagno | Effebi con compatibilità (Titan/Argos, Gemini, Moon, Artemis/Thesis…), Teco, Plasson saracinesche, «valvole», «pompe», «riduttori», Serie «scaldabagno» | 55 | Effebi 35, Tirinnanzi 12, Plasson 4, Caleffi 2, Teco 2 |
| **Guarnizione per radiatori** | per elementi e tappi dei radiatori | «radiatori», «termosifoni»; Serie RM «Tappi e accessori per radiatori» | 38 | Tirinnanzi 24, Oter 7, RM 7 |
| **Guarnizione per impianti frigoriferi** | rame, PTFE, SAE per raccordi a cartella e tubi di carica | Linee «Condizionamento», «Toolsplit» | 22 | Tecnogas 15, Tecnosystemi 7 |
| **Guarnizione per canna fumaria** | guarnizioni dei condotti fumi | catalogo GBD | 18 | GBD 18 |
| **Assortimento di guarnizioni / giuntura in fogli** | scatole, cofanetti, giuntura e gommatela in fogli | «Scatola…», «Cofanetto», «Assortimento…», «Giuntura … in fogli» | 11 | Tirinnanzi 11 |
| **Guarnizione per canaline e canali dell'aria** | giunto coperchio delle canaline, guarnizione isolante in rotolo | Serie canaline Tecnogas; K-Flex in giallo | 4 | Tecnogas 3, K-Flex 1 |
| **Guarnizione (da precisare)** | il nome non dice dove va | il resto | 18 | Geberit 10, Tirinnanzi 7, Caleffi 1 |

Totale 1.003, ognuno in un solo tipo principale; sulla pagina web la scheda della madre conta gli «anche» una volta.

## Scelte fatte (senza chiedere)

1. **O-ring dentro la madre**: la famiglia «O-ring» è un tipo di «Guarnizione» (ETIM: stesso gruppo «Seals»); nome e
   articoli restano; le regole di `famiglie_comuni.py` continuano a mandarci gli O-ring. Non si divide oltre (ETIM ha una
   sola classe, materiale e misure sono caratteristiche).
2. **Un solo tipo per raccordi e bocchettoni** (246): gas / acqua è un filtro (`fluidi`), come il materiale (fibra, gomma,
   PTFE, rame). I bocchettoni non hanno un tipo loro: per Tirinnanzi sono una Serie, ma la guarnizione è la stessa forma.
3. **Sottopiletta con gli scarichi, sottorubinetto con la rubinetteria**: la Serie Tirinnanzi le tiene insieme; chi non dice
   né l'uno né l'altro («Guarnizione polietilene espanso bianco da 57 x 36,5 x 5 mm») sta negli scarichi in giallo e anche
   nella rubinetteria.
4. **Dischetti «per galleggianti» / «per rubinetto galleggiante»**: rubinetteria (sono nella Serie «Sedi rubinetto») e
   anche cassette WC.
5. **«Raccordi cassoni»** (Serie «Batterie e cassette WC»): cassette WC in giallo, anche raccordi.
6. **Regole di `famiglie_comuni.py`**: serie di guarnizioni, dischetti, scodellini, scatole, cofanetti, assortimenti e
   giuntura non sono più in giallo (il dubbio era «è una guarnizione?»: ora hanno il loro tipo); restano gialle la calotta
   forata in cuoio e la gommatela. Regole nuove per Geberit «Anello in gomma 2"» (da precisare, giallo) e Tirinnanzi
   «Gommatela … con due tele inserite» (assortimento / giuntura, giallo).

## Gialli e «anche»

* **Plasson 911A / 911G** «… con anima in acciaio PN10-40 / MOP 5 bar … DN» (21): per flange in giallo («flangia» non è
  scritto né sul catalogo né sul sito).
* **Raccorderie Metalliche 115** (14 guarnizioni piane della Serie «Attrezzature O-ring rondella» dei raccordi a pressare):
  per raccordi in giallo (l'uso non è scritto).
* **Tirinnanzi «per sanitari» senza «raccordi» nel nome** («Guarnizione rossa Ø1.1/4"», «Redsoflex Ø…», «grafite espansa
  con inserto inox», «tranciata senza amianto»): per raccordi in giallo; «doppio elastomero sezione conica», «filtro
  piatta Ø1/2"» (le sorelle dicono «per raccordi»): giallo.
* **Effebi SGB** «Guarnizione NBR DN…» e «Kit guarnizione laterale/superiore … KITTF / KGUA3T» senza compatibilità: valvole
  in giallo; «Guaritof Ø75»: raccordi in giallo.
* **Geberit** «Guarnizione d'innesto 40/32 mm», «Guarnizione lamellare» (senza Silent-PP): scarichi in giallo;
  «Guarnizione tappo prova impianti Ø15 / Ø18», «Set guarnizioni per tappo prova impianti»: raccordi in giallo;
  «Guarnizione manicotto innesto Ø110» (compatibilità anche «Set di allacciamento per WC") e «per raccordo di scarico»
  (curve tecniche): scarichi, anche cassette WC.
* **Tece** «Anello sigillante di ricambio tra tubo di scarico e set conduttore»: scarichi in giallo, anche WC.
* **Piana** «Guarnizione conica Ø26 per canotto»: scarichi in giallo, anche rubinetteria; «Guarnizione piatta in NBR 60
  20,7x15x3» (Serie «Erogazione acqua / ricambi»): rubinetteria in giallo.
* **Tirinnanzi** «Guarnizione per cestelli», «Guarnizione tappi universale»: scarichi in giallo.
* **K-Flex** «Guarnizione isolante in PE … rotolo»: canali in giallo (il sito dice solo «PE espanso reticolato … adesivizzato»).
* Restano gialli dalle regole di prima: Geberit kit / set di guarnizioni, Tirinnanzi anelli e calotte.

## Falsi amici (restano nelle loro famiglie)

«Anello / bussola per raccordo a compressione» (anelli di serraggio e ancoraggio in ottone / POM: Caleffi, Effebi, Plasson),
«Rosetta» (rondelle metalliche Oter, RM, Tirinnanzi, K-Flex), «Accessorio per box doccia» (Ercos «Guarnizione chiusura
magnetica», profili della porta), «Imbuto per pluviale» (Geberit «Guarnizioni per corpo di fissaggio imbuto Pluvia»),
«Membrana per galleggiante», «Campana di scarico WC» e «Pulsante di scarico WC» (Geberit «Anello di tenuta sollevatore
campana», «Anello tenuta per comando pneumatico»: ricambi messi con il loro pezzo dalle regole di prima), «Adattatore per
scarico» (Geberit «Anello riduzione»), «Sedile WC» («Anello sedile»).

## Da rivedere

* **Guarnizione (da precisare)** (18): Geberit «Guarnizione», «Guarnizione di ricambio», «Guarnizione piatta», «… per
  codolo», «… flangiata 90 mm», «… in gomma 2"», «… piatta universale EPDM Ø110x14», «… piatta materiale composito
  fibrorinforzato Ø24x17x2», «Set guarnizioni Ø40»; Tirinnanzi calotte forate in cuoio, «cuoio rigenerato 17 x 10 x 2», «fibra
  19 mm», «rame 16 x 10 x 1,5»; Caleffi «Ricambio guarnizione 30x20x2,5 EPDM». Il sito o il codice potrebbero dire a che
  cosa vanno (le pagine dei ricambi Geberit lette non hanno la compatibilità per questi).
* **Guarnizione per raccordi e bocchettoni** è grande (246, 197 di Tirinnanzi): se servisse, si può dividere in «per gas»
  (attributo `fluidi`) e il resto.
