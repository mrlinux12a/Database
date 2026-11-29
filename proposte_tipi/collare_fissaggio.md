# Famiglia «Collare di fissaggio»: proposta di tipi (2026-11-27)

**Applicata il 2026-11-27** con le 3 scelte consigliate (in fondo, «Da decidere»: tipi così, un solo tipo «standard» con la
guarnizione come filtro, collare Pluvia portato dentro). Dalla risposta dell'utente («non proporre più, applica e basta ogni
volta») le divisioni si applicano subito con le scelte consigliate. Regole in `arricchimento/tipi/collare_fissaggio.py` (in
`MODULI`). Come è andata:
* tipi e numeri come nella tabella qui sotto; in più il Geberit «Collare acciaio zincato Ø250 mm M16, Pluvia» (regola nuova
  in `famiglie_comuni.py`, prima di `^collare$`) nel tipo scarico: la scheda conta 1.125 articoli;
* controllo: fotografia codice|famiglia|giallo/anche di tutti i 44.372 articoli prima e dopo: cambiano solo i 1.124
  collari e il collare Pluvia; secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»;
  `prova_ricerca.py` invariato (32 frasi su 33);
* il controllo ha trovato un errore di `unisci_famiglie.py`: un articolo senza regola in `famiglie_comuni.py` che sta già in un
  TIPO (non nella madre) non veniva ridiviso, e al giro dopo la divisione perdeva giallo e «anche» (4 ricambi Tece in «Tubo
  per scarico»). Corretto: ora si ridivide dalla sua madre; nessun altro articolo cambiava;
* riesportati i 10 cataloghi toccati.

L'elenco articolo per articolo della prova (tipo, giallo sì/no, «anche») è in
[collare_fissaggio_articoli.csv](collare_fissaggio_articoli.csv) (si apre con Excel, separatore `;`). Testo della proposta:

## Che cosa c'è dentro oggi

1.124 articoli di 10 cataloghi, 154 nomeV2 diversi, tutti in un solo tipo: Oter 364, Raccorderie Metalliche 342, Fischer
227, Geberit 71, Air Control 32, GBD 32, Tecnogas 25, Tirinnanzi 21, Tecnosystemi 7, Bampi 3. Insieme ci sono: collari per
tubi in acciaio e rame con e senza guarnizione (la grande maggioranza), collari per tubi in PE / PVC e di scarico (Oter
serie 1000-2000, Geberit PE / Silent-PP / Pluvia), collari a parete delle canne fumarie, collari dei canali dell'aria,
collari per i tubi isolati dei condizionatori, collari sprinkler, punti fissi, collari in nylon o in rame per i tubi rame,
collari per profilato.

## Che cosa dice la ricerca online

* **ETIM** tiene i collari nel gruppo «Mounting material for ducts and pipes» (EG020077) e li divide per **costruzione**:
  [EC003158 «Two-part bracket square»](https://viewer.etim-international.com/class/EC003158?lang=en-GB) (sinonimi: pipe
  clamp, pipe bracket, screw clamp: il collare a due pezzi con vite), [EC011409 «One-piece bracket»](https://viewer.etim-international.com/class/EC011409?lang=en-US),
  [EC010220 «Cold-bridge-free bracket»](https://viewer.etim-international.com/class/EC010220) (collari per tubi isolati,
  senza ponte termico), [EC010276 «Pipe pendulum suspension»](https://viewer.etim-international.com/class/EC010276); le clip
  in plastica sono [EC000368 «Tube clamp»](https://viewer.etim-international.com/class/EC000368?lang=en-GB) (sinonimo «pipe
  clip»). Materiale, protezione (zincato, inox), attacco (M8, M8/M10, 1/2"), chiusura sono **caratteristiche**.
* La **guarnizione** è già un attributo in 159 articoli (EPDM 88, gomma 40, PVC 20, silicone 11), come materiale (624),
  attacco (294) e finitura (260): resta un filtro.
* I **cataloghi** dividono per uso: Oter «Collari per tubi ferro e rame», «per tubi in polietilene», «tubi in acciaio inox»,
  «per tubi fumo», «sprinkler», «refrigerazione»; Raccorderie Metalliche «Collari ferro / gomma / inox / nylon / rame»;
  Fischer «Collari per tubi», «Fissaggi per condotte di ventilazione», «Punti fissi di scorrimento».

**Conclusione**: prima l'**impianto / la funzione** (canna fumaria, canali dell'aria, punto fisso, tubi isolati, sprinkler,
scarico e PE, profilato, tubi rame), poi tutti gli altri in un tipo «per tubi (standard)», dove guarnizione, leggero /
pesante, materiale e attacco restano filtri.

## Tipi proposti

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli | Cataloghi |
|---|---|---|---:|---|
| **… per canna fumaria / tubi fumo** | collari a parete delle canne fumarie, collari per tubi fumo | catalogo GBD; «per tubi fumo» (Oter 881-I, 883-V, RM 353) | 74 | GBD 32, Oter 31, RM 11 |
| **… per canali dell'aria / VMC** | collari dei condotti circolari, collarini, collari rettangolari Air-Flow | Linea aeraulica / ventilazione; «per VMC», «climatizzazione» | 38 (6 gialli) | Air Control 32, Fischer 4 (LGS), Tecnogas 2 |
| **… per punto fisso / scorrevole** | coppelle e collari per punto fisso, punti fissi di scorrimento | «punto fisso», Linea «Punti fissi di scorrimento» | 13 (2 gialli; +8 anche scarico) | Geberit 11, Fischer 2 |
| **… per tubi isolati / impianti frigoriferi** | collari con supporto isolante per tubi dei condizionatori (ETIM «cold-bridge-free») | «refrigerazione», «frigorifere», «tubi di raffreddamento», «isolato … per tubo rame» | 44 (9 gialli) | Tecnogas 20, Oter 14, Tecnosystemi 7, Fischer 3 |
| **… per impianti sprinkler** | collari per impianti antincendio a pioggia | «sprinkler»; «FM-UL» (giallo, anche standard) | 17 (8 gialli) | Oter 9, RM 8 |
| **… per tubi di scarico e in PE / PVC** | collari per tubi in polietilene / PVC, Silent-PP, Pluvia, braccialetti, Polo-clip | «per tubo PE / polietilene / PVC / pluviali», «Pluvia», «Silent-PP»; Linee Geberit «105 PE»; Oter «Collari per tubi in polietilene» | 176 (12 gialli) | Oter 79, Geberit 60, RM 31, Bampi 3, Tecnogas 3 |
| **… per profilato (ad incastro)** | collari che si agganciano ai profilati / binari | «per profilato», «ad incastro» (Fischer FCI in giallo) | 26 (6 gialli) | Oter 13, RM 7, Fischer 6 |
| **… per tubi rame (in nylon o in rame)** | collari leggeri singoli / doppi in nylon o in rame per tubi rame Ø10-22 | «per tubo rame», «in rame», «nylon», materiale nylon / rame | 70 | Oter 23, RM 21, Fischer 14, Tirinnanzi 12 |
| **… per tubi (standard)** | tutti gli altri: collari a due pezzi, a sgancio, pesanti / leggeri, con o senza guarnizione, zincati o inox | il resto | 666 (+8 anche) | RM 264, Fischer 198, Oter 195, Tirinnanzi 9 |

I nomi completi cominciano tutti con «Collare di fissaggio» («Collare di fissaggio per canna fumaria / tubi fumo»…); sulla
pagina web la scheda della madre mostra la parte dopo. Totale 1.124, ognuno in un solo tipo principale.

## Indecisi e doppi (in giallo / «anche»)

* **Raccorderie Metalliche 272/01 «Collare FM-UL»** (8): le approvazioni FM / UL sono quelle degli impianti sprinkler, ma
  «sprinkler» non è scritto: sprinkler in giallo, anche standard.
* **Fischer KFT 42,4 e 114,3**: la sorella «KFT 64,0 per tubazioni frigorifere» lo scrive, loro no: tubi isolati in giallo.
* **Fischer FCI «Collare ad incastro»** (6): «per profilato» non è scritto: profilato in giallo.
* **Geberit braccialetti di ricambio** dei moduli Combifix / Duofix («Braccialetto curva tecnica per bidet», «di scarico
  telescopico»…), **Bampi Polo-clip** «per tubi Ø125-160» e **Tecnogas «Collare di fissaggio Ø20»** della Serie «Accessori
  scarico condensa»: scarico in giallo (il catalogo non scrive «scarico» o non dice quale tubo).
* **Geberit coppelle e collare «per punto fisso»** delle Linee PE / Pluvia: punto fisso, anche scarico.
* Restano gialli quelli che lo erano già: Air Control «Collarino di fissaggio», Tecnogas «Collare rettangolare per VMC»,
  Tecnosystemi «Collare isolato per tubo rame», Fischer FFP-C.
* La Serie RM «Collari pesanti gommati polietil.» contiene collari pesanti in pollici (363/G, 272/01): la parola della Serie
  non basta per «in PE», conta il nome.

## Falsi amici (restano nelle loro famiglie, nessun cambio)

«Collare antincendio» (Oter 891, Geberit: collari intumescenti per l'attraversamento dei muri, non per sostenere il tubo),
«Collare di derivazione» (prese a staffa), «Collare» (Aquatechnik: collari **a saldare**, raccordi), «Fascia di riparazione»
(«Collare riparazione tubi»), «Clip reggitubo» (clip dei pannelli radianti, VMC e TCR), «Collarino ovale» K-Flex (finitura
dell'isolante), «Supporto per canna fumaria» («Collare per sommità cavedio»).

**Da portare dentro (1 articolo)**: Geberit «Collare acciaio zincato Ø250 mm M16, Pluvia» oggi sta nella famiglia «Collare»
(quella dei collari a saldare Aquatechnik) per la regola `^collare$`; è un collare di fissaggio come i «Collare … per
fissaggio, Pluvia». Una regola in `famiglie_comuni.py` (nomeV2 «Collare» e «Pluvia» nel nomeV1, prima di `^collare$`) lo
mette nel tipo scarico.

## Da decidere

1. **I tipi vanno bene così?** Prima impianto / funzione, poi un tipo «standard» per tutti gli altri.
2. **Il tipo «standard» (666 articoli)** resta uno solo, con guarnizione / leggero-pesante / materiale come filtri (proposta),
   oppure si divide in «con guarnizione» e «senza guarnizione»? La guarnizione è già un attributo in 159 articoli; dividerli
   per quella vorrebbe dire mettere in «senza guarnizione» anche chi semplicemente non la scrive.
3. **Il collare Pluvia Geberit** si porta dentro con la regola nuova (proposta: sì).
