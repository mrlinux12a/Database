# Famiglia «Collare di derivazione»: tipi (2026-11-30)

**Applicata il 2026-11-30** senza chiedere (richiesta dell'utente: «non proporre più, applica e basta»), con le scelte
consigliate scritte in fondo. Regole in `arricchimento/tipi/collare_derivazione.py` (in `MODULI`). Come è andata:
* 302 articoli di 4 cataloghi nei tipi qui sotto, nessun articolo entrato o uscito: la scheda conta **302 articoli in 5
  tipi**;
* `famiglie_comuni.py`: tolto il giallo («INCERTO») della regola di ghigliottine e collare per pallone otturatore di Plasson
  (prima si dubitava che fossero collari di derivazione; ora hanno il loro tipo / «anche»);
* controllo (`prova_tipi.py --foto` / `--confronta`): cambiano solo i 302 collari, **0 articoli fuori dalla madre**; secondo
  giro di `unisci_famiglie.py --prova --cambi` = «Nessuno spostamento»; `prova_ricerca.py` 34 frasi su 34; `web/categorie.py`
  0 famiglie in «Altro»;
* riesportati i 4 cataloghi toccati (Plasson, Effebi, Giuseppe Tirinnanzi, Raccorderie Metalliche).

L'elenco articolo per articolo è in [collare_derivazione_articoli.csv](collare_derivazione_articoli.csv) (Excel, separatore `;`).

## Che cosa c'era dentro

302 articoli, 28 nomeV2 diversi: Plasson 277, Effebi 15, Tirinnanzi 7, Raccorderie Metalliche 3.
* Plasson, Linea «Ef-Elettrofusione» (112): collare a tronchetto (53), collare presa in carico (25 + 4 HV), collare con
  valvola (4), collare di transizione (16), sella grande diametro a tronchetto (4), collare per pallone otturatore (2), presa
  manometrica filettata in ottone (3), «Collari presa 60-1» (1);
* Plasson, Linea «Pp-Compressione» (95): staffe in polipropilene 2B / 4B / 6B, con rinforzo inox, sfuse, Plassaddle,
  Plassaddle Tapper;
* Plasson, Linea «Ghisa» (70): collare di presa in ghisa (37), collare di derivazione per acciaio/ghisa (27), ghigliottina
  per presa in carico (2), adattatore ghigliottina in carico (4);
* Effebi Tof/C (15): collare di derivazione in ghisa per tubo polietilene;
* Tirinnanzi (7): «Collare derivazione 72-80 / 88-104 / Ø40÷50 mm presa laterale», «Presa a staffa 16 bar Ø interno
  50 / 63 / 75 mm»;
* Raccorderie Metalliche (3): «Collare di presa con derivazione femmina Ø108x54, Inoxpres 171/P».

Fuori dalla famiglia non c'era niente da portare dentro (cercati «collare / presa / sella / staffa … derivazione / presa /
carico»): la «Sella SL-100» di Oter è un supporto scorrevole, la «Presa scarico … con valvola» Tirinnanzi è un raccordo per
lavatrice (falsi amici, restano dove sono).

## Che cosa dice la ricerca online

* **ETIM**: la presa sul tubo è una classe sola, **EC011014 «Broaching saddle»** (così i distributori classificano le selle a
  elettrofusione di GF e Pipelife, es.
  [onninen.fi, sella GF 75x63](https://www.onninen.fi/en/georg-fischer-elsvets-sadel-gf-75x63-pn16-vatten/p/AFB037),
  [onninen.fi, Pipelife 110x32](https://www.onninen.fi/en/pipelife-sahkohitsausporasatula-pipelif-110x32-pn10-vesi/p/ADB808));
  giunzione, materiale e misure sono caratteristiche. La pagina della classe nel viewer ETIM non è stata letta.
* **Plasson** (pagine HTML di www.plasson.it già lette con `fonti/scrape_plasson.py`, testo in `fonti/plasson_it/pagine.json`)
  divide per **sistema**: «compressione / prese a staffa» (6076, 6085, 6086, 6176, 6186, 6300 Plassaddle, 6310 Tapper),
  «elettrofusione / collari e selle» (49580 tronchetto, 49630 / 49130 presa in carico e HV, 49540 con valvola, 49380
  transizione, 49380S presa manometrica, 49584 sella grande diametro, 49680 collare per pallone otturatore), «ghisa / collari
  ghisa» con due pagine diverse: **26148. «Collare di presa tubi PE-PVC»** e **26148M. «Collare derivaz. tubi acc-ghisa»**;
  **26148A. «Adattatore con ghigliottina»** è l'accessorio per forare in carico.
* **Effebi** (pagina tof-c): collare di derivazione in ghisa per tubo PE.

**Conclusione**: prima **che cosa è** (accessorio per la presa in carico), poi la **giunzione e il tubo** su cui si monta:
elettrofusione su PE, meccanico su PE / PVC, su tubi metallici. Materiale del collare (PP, ghisa, PE), rinforzo inox, numero
di bulloni (2B / 4B / 6B), valvola, misure restano filtri (ETIM: caratteristiche).

## Tipi

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli (+anche) | Cataloghi |
|---|---|---|---:|---|
| **Collare di derivazione a elettrofusione (tubi PE)** | collari e selle in PE saldati sul tubo PE | tipo_raccordo / nome «a elettrofusione», Linea Plasson «Ef-Elettrofusione» | 112 | Plasson 112 |
| **Collare di derivazione / presa a staffa meccanica (tubi PE / PVC)** | prese a staffa imbullonate su tubi in plastica, in PP o in ghisa | «staffa … polipropilene», «Plassaddle», Linea Plasson «Pp-Compressione», «per tubo polietilene / PE / PVC», «Collare di presa in ghisa» Plasson (pagina 26148. «tubi PE-PVC»), «Presa a staffa» | 150 (+4) | Plasson 132, Effebi 15, Tirinnanzi 3 |
| **Collare di derivazione per tubi metallici (acciaio / ghisa / inox)** | collari di presa per tubi in acciaio, ghisa, inox | «per acciaio/ghisa», «per tubo acciaio / ferro / ghisa», gamma a pressare in metallo (Inoxpres) | 30 (+4) | Plasson 27, Raccorderie Metalliche 3 |
| **Accessorio per presa in carico (ghigliottina, adattatore)** | ghigliottina e adattatore per forare il tubo in pressione | «Ghigliottina per presa in carico», «Adattatore ghigliottina in carico» | 6 (+2) | Plasson 6 |
| **Collare di derivazione (tubo da precisare)** | collari che non dicono su quale tubo vanno | — | 4 | Tirinnanzi 4 |

## Scelte fatte (senza chiedere)

1. **Il tubo su cui si monta** decide il tipo (PE con elettrofusione, PE / PVC meccanico, metallico): chi cerca parte dal tubo
   che ha. Il materiale del collare resta un filtro: il collare di presa in ghisa Plasson e il Tof/C Effebi (in ghisa) stanno
   con le staffe in PP perché vanno su tubi PE / PVC.
2. **Collare di presa in ghisa Plasson = tubi PE / PVC** anche se il nome non lo scrive: lo dice la pagina HTML della sua
   famiglia (26148. «Collare di presa tubi PE-PVC», diversa da 26148M per acciaio / ghisa). Come Multi-Calor di Aquatechnik:
   dato di famiglia letto, non dedotto.
3. **Collare per pallone otturatore**: è una sella a elettrofusione (sicuro nel tipo a elettrofusione) che serve a otturare
   il tubo: **anche** negli accessori per la presa in carico, in giallo.
4. **Presa manometrica filettata in ottone** e **«Collari presa 60-1»**: nella Linea Plasson «Ef-Elettrofusione» (la presa
   manometrica è sulla pagina 49380S «collari e selle»); «Collari presa 60-1» in giallo perché il nome non dice altro.
5. **Raccorderie Metalliche Inoxpres 171/P**: il collare va sul tubo inox del sistema Inoxpres (Ø108): tubi metallici.
6. **Tirinnanzi**: le «Presa a staffa 16 bar Ø interno 50 / 63 / 75 mm» sono prese a staffa meccaniche e le misure sono
   quelle dei tubi PE: meccanico PE / PVC **in giallo** (il tubo non è scritto). I «Collare derivazione 72-80 / 88-104 /
   Ø40÷50 mm presa laterale» non dicono il tubo e le misure vanno bene sia per PE sia per acciaio: **da precisare**, anche nei
   tipi meccanico PE / PVC e metallico (gialli), come vuole la regola «indecisi = in tutti».
7. **Accessori in un tipo della madre** e non in una famiglia a parte: sono solo 6, si usano solo con questi collari.

## Da rivedere

* I 4 collari Tirinnanzi «da precisare»: una persona che conosce il prodotto può dire su che tubo vanno (la scheda del sito
  Tirinnanzi non è stata usata: per i collari 780200FZ72/88 contraddice la descrizione, vedi CLAUDE.md).
* «Collari presa 60-1» (Plasson): nome troppo corto, solo la Linea dice elettrofusione.
