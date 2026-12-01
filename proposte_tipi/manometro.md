# Famiglia «Manometro»: tipi (2026-11-30)

**Applicata il 2026-11-30** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/manometro.py` (in `MODULI`). Come è andata:
* 246 manometri di 5 cataloghi + 2 famiglie che sono strumenti della stessa classe ETIM = **265 articoli in 9 tipi** (+2
  termometri Watts scritti «Manometro», mandati in «Termometro»):
  * «Termomanometro» (10: Caleffi 503, Watts TIM) diventa un tipo della madre con il suo nome; ci entrano anche i 3 Watts
    TIRM scritti «Manometro» con la scala in bar e in °C (Serie «Termomanometri»); tutti i 13 stanno **anche** in
    «Termometro» (in giallo: misurano anche la temperatura);
  * «Vacuometro» (9: Tecnogas, Tecnosystemi) diventa un tipo della madre con il suo nome (ETIM: il vacuometro è un sinonimo
    della stessa classe);
* `famiglie_comuni.py`: le regole di termomanometri e vacuometri mandano nella madre (`dividi()` sceglie il tipo e l'«anche
  Termometro»); tolto il giallo («INCERTO») degli idrometri Caleffi, della gomma di protezione Tecnogas e della staffa Watts
  (si dubitava che fossero manometri: ora hanno il loro tipo);
* `web/categorie.py`: «Manometro per riscaldamento e centrale termica» e «Termomanometro» anche in «Riscaldamento e centrale
  termica» (il tipo per gas va da solo in «Gas», quello frigorifero in «Climatizzazione e refrigerazione»);
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i manometri, **0 articoli fuori dalla madre** (oltre
  all'«anche Termometro» dei termomanometri); secondo giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»;
  `prova_ricerca.py` 34 frasi su 34; `web/categorie.py` 0 famiglie in «Altro»;
* riesportati Watts, Caleffi, Tecnogas, DAB Pumps, Tecnosystemi.

L'elenco articolo per articolo è in [manometro_articoli.csv](manometro_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

246 articoli: Watts 205 (Serie «4.1 Manometri»: M1-ABS e M3A-ABS in plastica, con «/R» per la centrale termica, M1 in
acciaio, M3F, MG1 / MG3A / MG3B-INOX, MX1 e MXG1 tutto inox, MP1 per gas, MC1 campione, MD1; 2 TB-ABS 51 della Serie
«Termometri» e 3 TIRM della Serie «Termomanometri» scritti «Manometro»; la staffa S INOX 63 per montaggio a pannello; il PV
M1-ABS 63/QG dei dispositivi di sicurezza), Caleffi 23 (557 ISPESL, idrometri 689 INAIL, 8461 per gas in mbar, 5560 prova
vasi, ricambi dei gruppi solari 255 / 278-279 e delle pompe di calore, 557 per riduttori di pressione), Tecnogas 14
(manometri di ricambio dei gruppi manometrici frigoriferi, per recuperatori, wireless; gomma di protezione), DAB Pumps 3
(accessori delle pompe), Tecnosystemi 1 (manometro digitale wireless con pinza).

Lasciati fuori: «Gruppo manometrico» (28, Tecnogas / Tecnosystemi: manifold con valvole e flessibili, un attrezzo a sé),
«Manometro e rubinetto per kit azoto» (ricambio del kit, resta in «Kit prova impianti con azoto»), «Rubinetto
portamanometro», «Ricciolo / serpentina» e «Riccio ammortizzatore» (accessori che hanno la loro famiglia; i due ricci sono
da unire alla fine, con le piccolissime).

## Che cosa dice la ricerca online

* **ETIM** ha una classe sola, [EC011170 «Bourdon tube pressure gauge»](https://viewer.etim-international.com/class/EC011170)
  (sinonimi: manometro, vacuometro), con classe di precisione, unità di pressione, «liquid-damped» (a bagno di liquido),
  scala come caratteristiche.
* **Watts** divide i manometri per uso ([pagina dei manometri](https://www.watts.eu/en/products/eu/pressure-gauges-and-thermometers/pressure-gauges);
  il sito risponde con la verifica anti-bot di Cloudflare: categorie lette dagli indirizzi e dai titoli delle pagine nei
  risultati di ricerca): «per centrale termica» ([M1-ABS 63/R](https://www.watts.eu/en/products/eu/Pressure-gauges-and-thermometers/Pressure-gauges/Pressure-gauges-for-central-heating/m1-abs-63-r),
  [M1-ABS 80/R](https://watts.eu/en/products/eu/pressure-gauges-and-thermometers/pressure-gauges/pressure-gauges-for-central-heating/m1-abs-80-r),
  [M1 80/R](https://watts.eu/en/products/eu/Pressure-gauges-and-thermometers/Pressure-gauges/Pressure-gauges-for-central-heating/m1-80-r),
  [M3A-ABS 50/R](https://www.watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/pressure-gauges-for-central-heating/m3a-abs-50-r):
  i modelli «/R», EN 837-1 e INAIL), «a secco per applicazioni industriali» ([M1-ABS 63](https://www.watts.eu/en/products/eu/Pressure-gauges-and-thermometers/Pressure-gauges/Dry-pressure-gauges-for-industrial-applications/m1-abs-63),
  [M3A-ABS 63](https://watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/dry-pressure-gauges-for-industrial-applications/m3a-abs-63),
  [MX-MXG tutto inox](https://watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/dry-pressure-gauges-for-industrial-applications/mx-mxg-63-100-160):
  «a secco o a bagno di glicerina»), «a bagno di glicerina per applicazioni industriali» ([MG1-INOX 63](https://www.watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/glycerine-filled-pressure-gauges-for-industrial-applications/mg1-inox-63),
  [MG3A-INOX 63](https://watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/glycerine-filled-pressure-gauges-for-industrial-applications/mg3a-inox-63),
  [MG3B-INOX](https://watts.eu/it/products/eu/pressure-gauges-and-thermometers/pressure-gauges/glycerine-filled-pressure-gauges-for-industrial-applications/mg3b-inox-63-100)),
  «per gas» ([MP1 80](https://www.watts.eu/nl/products/eu/pressure-gauges-and-thermometers/pressure-gauges/pressure-gauge-for-gas-application/mp1-80)),
  accessori. MC1 è lo strumento campione per il controllo delle tarature (classe 0,5 - 0,25).
* **Caleffi**: [serie 557](https://www.caleffi.com/en-int/node/6299) per centrale termica, [5560](https://www.caleffi.com/en-int/node/5118)
  per la prova dei vasi d'espansione, 8461 nella Serie «Sicurezza gas».
* **Tecnogas / Tecnosystemi** tengono manometri e vacuometri con le attrezzature per il vuoto e la carica dei climatizzatori.

**Conclusione**: per **uso / impianto** come Watts (centrale termica, uso generale e industriale, a glicerina, gas) più gli
impianti frigoriferi e gli strumenti campione; scala, diametro, attacco radiale / posteriore, classe di precisione, INAIL,
materiale della cassa restano filtri (ETIM: caratteristiche).

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Manometro per riscaldamento e centrale termica** | manometri e idrometri per centrale termica, gruppi solari e pompe di calore | «INAIL», «ISPESL», «idrometro», modello Watts «/R», Serie Caleffi «Componenti per centrali termiche / impianti solari / PdC», Linea Watts «Componenti per centrale termica» | 75 | Watts 58, Caleffi 17 |
| **Manometro per uso generale e industriale** | manometri a secco in plastica o acciaio | modelli Watts M1, M3A, M3F, MX1 senza «/R»; DAB (accessori pompe); Caleffi 557 nella Serie «Riduttori di pressione» | 71 (+8 anche) | Watts 67, DAB 3, Caleffi 1 |
| **Manometro a bagno di glicerina (applicazioni industriali)** | manometri tutto inox a bagno di glicerina | modelli Watts MG1 / MG3A / MG3B-INOX; MXG1 in giallo, anche uso generale | 56 (8 gialli) | Watts 56 |
| **Manometro per gas (basse pressioni)** | manometri a membrana / capsula in mbar | «mbar», modello Watts MP1, Serie Caleffi «Sicurezza gas» | 19 | Watts 15, Caleffi 4 |
| **Manometro campione / di controllo** | strumenti di prova e taratura | «classe di precisione», «prova vasi», modello Watts MC1 | 4 | Watts 3, Caleffi 1 |
| **Manometro per impianti frigoriferi e condizionamento** | manometri di gruppi manometrici, per recuperatori, digitali wireless | Tecnogas, Tecnosystemi, Serie «Attrezzature vuoto/carico», gas refrigeranti (R32, R410A…) | 14 | Tecnogas 13, Tecnosystemi 1 |
| **Termomanometro** (famiglia che c'era) | pressione e temperatura in un quadrante | «termomanometro», Serie «Termomanometri», scala in bar e in °C; anche in «Termometro» | 13 | Watts 9, Caleffi 4 |
| **Vacuometro** (famiglia che c'era) | strumenti per il vuoto | «vacuometro» | 9 | Tecnogas 5, Tecnosystemi 4 |
| **Accessorio per manometri** | staffa per montaggio a pannello, gomma di protezione | «staffa per montaggio», «gomma di protezione» | 2 | Watts 1, Tecnogas 1 |

Il tipo «Manometro (uso da precisare)» c'è nel modulo ma oggi è vuoto. I 2 Watts «Manometro 100÷120 °C» / «Manometro 60
0-120», modello TB-ABS 51 (Serie «Termometri», scala solo in °C) vanno in **«Termometro»**, in giallo.

## Scelte fatte (senza chiedere)

1. **Per uso come Watts**: la «/R» del modello Watts è scritta nel nome e Watts mette tutti i modelli «/R» tra i manometri
   per centrale termica; quelli senza «/R» (M1-ABS 63, M3A-ABS 63 / 80, MX1) sono «a secco per applicazioni industriali».
   Il nome del tipo dice «uso generale e industriale» perché lo stesso tipo raccoglie i manometri delle pompe DAB e il
   Caleffi per riduttori di pressione.
2. **INAIL / ISPESL resta un filtro** (normativa) e serve a riconoscere il tipo della centrale termica; idrometri (scala in
   m c.a.) nello stesso tipo: sono manometri per impianti a vaso aperto, Caleffi li vende con i componenti per centrali.
3. **A bagno di glicerina come tipo** anche se per ETIM è una caratteristica: nei nomi non è scritto (nessun filtro
   possibile) e Watts lo tiene come categoria. MXG1: la pagina «MX-MXG» li mette tra i manometri a secco ma dice «a secco o
   a bagno di glicerina», la scheda MXG1 dice a glicerina: glicerina in giallo, anche uso generale.
4. **Termomanometro e Vacuometro dentro la madre** con il loro nome (stessa classe ETIM per il vacuometro; Watts tiene i
   termomanometri con manometri e termometri); i termomanometri anche in «Termometro» (indecisi = in tutti i tipi).
5. **Frigoriferi a parte**: i manometri Tecnogas / Tecnosystemi sono ricambi di gruppi manometrici o strumenti per il
   condizionamento (scale per gas refrigeranti), non si montano su un impianto d'acqua.
6. **Watts MD1 100 «1+5 bar»** in uso generale, in giallo: modello non trovato sul sito.

## Da rivedere

* Caleffi 255005 «Manometro Ø40 mm 0÷60 bar, serie 255» (Serie «Componenti impianti solari»): la
  [pagina Caleffi](https://www.caleffi.com/en-int/pressure-gauge-255-255005) e la scheda dei gruppi solari 255 / 256 danno la
  scala **0÷6 bar**; il «0÷60» del catalogo è probabilmente un refuso (il nomeV1 non è stato toccato: va corretto nel
  modulo Caleffi, con una frase di ambiguità, se una persona lo conferma).
* I 2 TB-ABS 51 Watts scritti «Manometro»: se una persona conferma che sono termometri, si toglie il giallo.
* «Ricciolo / serpentina» (Watts) e «Riccio ammortizzatore» (Caleffi): stesso accessorio per manometri, da unire con le
  famiglie piccolissime.
