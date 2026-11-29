# Famiglia «Curva / Gomito»: proposta di tipi (2026-11-26)

**Applicata il 2026-11-26** (regole in `arricchimento/tipi/curva_gomito.py`, metodo in CLAUDE.md «Famiglie divise in
tipi»). Differenze rispetto alla prova qui sotto, su richiesta dell'utente («dove sei indeciso tra 2 o più cose inseriscile
ovunque»):
* Safety-Plus Aquatechnik (54) e Effebi Tof Lock / Tof Copper (32): principale «giunzione da precisare», ANCHE in «a
  compressione / meccanico» e «a pressare». Per Safety-Plus le fonti non concordano: un riassunto del catalogo su pinaxo.com
  dice «non avviene per pressatura o serraggio», la [pagina 36](https://www.pinaxo.com/public/8136e3353ee7c26c3cfe36b0a2a86706/aquatechnik-safety-safetyplus/36)
  conta «2 pressature». Le pagine effebi.com rispondono 403 agli script.
* Gomito a muro: sicuro nel suo tipo e ANCHE (in giallo) nel tipo della sua giunzione quando è scritta.
* Indecisi: raccordi girevoli NPT (frigoriferi + filettato), «Raccordo curvo per pompa … x 25» (filettato + Portagomma),
  curve WC/scarico regolabili Tirinnanzi (WC + scarico), «Curva a "s" in PVC» Geberit (da precisare + scarico),
  «Raccordo curvo DN160 isolante» (aria + da precisare).
* I 3 «Gomito attacco caldaia» GBD che erano ANCHE in «Curva / Gomito» ora sono ANCHE in «Gomito per canna fumaria».

Numeri finali (principali; tra parentesi con gli «anche»): a pressare 962 (1.131), filettato 436 (448), a compressione /
meccanico 232 (334), a saldare o brasare 211 (217), PE elettrofusione 118, PP-R 79 (83), innesto rapido 35 (43), flangiata 7,
gomito a muro 126, giunzione da precisare 92 (93), scarico 162 (165), WC 66 (67), condensa 20, frigoriferi 71, aria 83,
canna fumaria 107 (110); la scheda «Curva / Gomito» conta 2.810 articoli diversi. Nessun articolo di altre famiglie
spostato (confronto codice per codice di famiglia, giallo e anche, prima e dopo). Riesportati i 20 cataloghi toccati.

Testo della proposta (prima dell'applicazione). L'elenco articolo per articolo della prova (tipo proposto, giallo sì/no,
perché) è in [curva_gomito_articoli.csv](curva_gomito_articoli.csv) (si apre con Excel, separatore `;`).

## Che cosa c'è dentro oggi

2.809 articoli di 20 cataloghi, 298 nomeV2 diversi, tutti in un solo tipo. Insieme ci sono raccordi a pressare in inox,
gomiti in ghisa filettati, curve di scarico in PP, curve per allacciare il WC, curve dei canali dell'aria, gomiti delle canne
fumarie, curve in rame per i condizionatori e curvette in ottone cromato.

## Che cosa dice la ricerca online

* **ETIM** (classificazione internazionale dei distributori di materiale tecnico) per l'acqua e il gas ha **una sola classe**,
  EC003024 «Fitting with 2 connections», che comprende curve, gomiti e anche i manicotti. La **giunzione** (pressare,
  filettato, saldare, compressione, innesto, elettrofusione) è una caratteristica («Connection 1/2»), non una classe; anche la
  forma (curva / gomito) e l'angolo sono caratteristiche. Per i **canali dell'aria** invece ETIM ha classi sue (EC010056 curva
  per canale rettangolare, EC010919 per canale ovale) nel gruppo «Fittings for flue gas and ventilation ducts».
  Fonti: [EC003024](https://viewer.etim-international.com/class/EC003024?lang=en-GB),
  [EC010056](https://viewer.etim-international.com/class/EC010056?lang=en-GB),
  [EC010919](https://viewer.etim-international.com/class/EC010919?lang=en-GB).
* **Cataloghi dei produttori italiani**: i capitoli sono per **sistema**: raccordi a pressare (divisi per materiale),
  filettati in ghisa, multistrato, PE, scarico, fumisteria. Esempi: il listino 2026 di Conex Bänninger
  ([PDF, non aperto](https://conexbanninger.com/it/wp-content/uploads/sites/15/2024/12/LISTINO-2026_compressed-1.pdf)) e i
  cataloghi di Giacomini e Tecnosystemi trovati con la ricerca (solo titoli e riassunti dei risultati, nessun PDF scaricato).
* **Aquatechnik Safety-Plus** (la giunzione non è scritta nel catalogo): secondo il catalogo Aquatechnik sfogliabile su
  [pinaxo.com](https://www.pinaxo.com/public/8136e3353ee7c26c3cfe36b0a2a86706/aquatechnik-safety-safetyplus/63) il tubo
  è bicchierato e chiuso con una calotta, «non avviene per pressatura o serraggio». È un raccordo meccanico. Va riletto
  sulla pagina prima di usarlo, per questo i 54 Safety-Plus sono in giallo.
* **Effebi Tof Lock / Tof Copper / Tof Cold**: nessuna pagina trovata che dica la giunzione. Restano «da precisare».

**Conclusione**: si divide prima per **impianto** (acqua e gas in pressione, scarico, aria, fumi, frigoriferi). Le tubazioni
in pressione sono l'82% degli articoli (2.298) e si dividono per **giunzione**, come fanno i capitoli dei cataloghi. Forma
(curva / gomito), angolo, raggio, materiale, Ø, maschio/femmina restano **filtri** (attributi), come in ETIM.

## Tipi proposti

| Tipo | Che cos'è | Da che cosa si riconosce (solo testo scritto) | Articoli | Cataloghi |
|---|---|---|---:|---|
| **Curva / gomito a pressare** | raccordo per pressatrice (inox, acciaio, rame, multistrato) | attributo «a pressare» o gamma a pressare (Inoxpres, Steelpres, FlowFit, TECEflex, Multipinza, E-Press, Serie «a pressare») | 962 | Raccorderie Metalliche 700, Tece 74, Giacomini 68, Geberit 62, Effebi 53, Eurotis 5 |
| **Curva / gomito filettato** | filetto gas su tutti i lati (ghisa, ottone, bronzo, inox, PP) | pollici maschio/femmina e nessun'altra giunzione; Serie «filettata»; ghisa | 436 (4 gialli) | Georg Fischer 230, Raccorderie Metalliche 96, Effebi 54, Tirinnanzi 25, Piana 22, Plasson 9 |
| **Curva / gomito a compressione / meccanico** | a stringere con dado: bicono, ogiva, O-ring, raccordi per PE, eurocono, Safety-Plus | attributo «a compressione»/«eurocono»; «bicono», «ogiva», «O-ring», «per polietilene»; Serie «compressione», «meccanici», «Deca» | 286 (54 gialli) | Plasson 114, Aquatechnik 54, Caleffi 53, Effebi 46, Giacomini 13, Tirinnanzi 6 |
| **Curva / gomito a saldare o brasare (acciaio, rame)** | curve a saldare in acciaio, raccordi in rame a brasare | attributo «a saldare» su metallo; Serie «a saldare» | 211 | Raccorderie Metalliche 117, Effebi 83, Oter 11 |
| **Curva / gomito in PE a elettrofusione / testa a testa** | reti in polietilene (acqua, gas, geotermia) | attributo «a elettrofusione» / «testa/testa»; Linea «Elettrofusione» | 118 | Plasson 118 |
| **Curva / gomito in PP-R a saldare (polifusione)** | impianti in PP-R | «a saldare» + PP-R; Linea Fusio-Technik, Giacogreen | 79 | Aquatechnik 67, Giacomini 12 |
| **Curva / gomito a innesto rapido** | si infila il tubo senza attrezzi | attributo «a innesto rapido»; TECElogo, Fastec | 35 | Tece 30, Teco 5 |
| **Curva flangiata** | curva con flange PN per reti | «flangiata» + PN/DN | 7 | Plasson 7 |
| **Gomito a muro / con placca di fissaggio** | gomito con flangia, placca, alette o staffa da fissare al muro (attacco di rubinetti e sanitari) | «con flangia» (non PN), «flangiato», «placca», «alette di fissaggio», «applique», «terminale a parete», «con staffa», «incasso» | 126 (5 gialli) | Raccorderie Metalliche 29, Tece 22, Effebi 21, Geberit 20, Giacomini 12, Aquatechnik 8, altri 14 |
| **Curva / gomito (giunzione da precisare)** | tubazioni in pressione, ma nessun testo dice la giunzione | il resto | 38 | Effebi 32 (Tof Lock/Copper/Cold), Caleffi 2, Geberit 2, Bampi 1, Giacomini 1 |
| **Curva di scarico** | scarichi in PP, PE, PVC e pezzi di sifone | Linea/Serie Silent-PP, Bamplast, PE di Geberit, accessori scarico; «scarico», «sifone», «troppopieno» | 162 | Geberit 97, Bampi 51, Ghidini 10, Tirinnanzi 4 |
| **Curva tecnica per WC** | curva per allacciare il vaso | «WC», «vaso sospeso», «a cigno», «traslazione», «curva tecnica» (non FlowFit, non sifone) | 66 (2 gialli) | Geberit 30, Bampi 28, Tirinnanzi 6, Tece 2 |
| **Curva per scarico condensa** | tubi della condensa dei condizionatori e delle pompe | Serie «Scarico condensa», TCR, «per tubo Ø4x6», pompe con serbatoio | 20 | Tecnosystemi 13, Tecnogas 7 |
| **Curva / gomito per impianti frigoriferi** | raccorderia in rame, a cartella (SAE), di inversione dei climatizzatori | Tecnogas e Tecnosystemi (Linea Condizionamento / Smart Clima / Toolsplit) | 71 (7 gialli) | Tecnogas 44, Tecnosystemi 27 |
| **Curva per canali dell'aria / VMC** | canali dell'aria, VMC, tubi corrugati | Air Control; «per VMC», «Air-Flow» | 83 (1 giallo) | Air Control 75, Tecnogas 7, Giacomini 1 |
| **Gomito per canna fumaria** | fumisteria inox, PP, coassiale | catalogo GBD | 107 | GBD SPA 107 |

Fuori da «Curva / Gomito»: la **«Curva giratubo»** di Giacomini (2 articoli) non è un raccordo ma una guida per curvare il
tubo, come la «Guida a gomito» di Tece. Va nella famiglia «Supporto curva 90°».

## In giallo (da confermare)

* 54 Aquatechnik Safety-Plus: «meccanico» dal catalogo su pinaxo.com, da rileggere sulla pagina.
* 7 frigoriferi: raccordi girevoli NPT della Serie «Attrezzature vuoto/carico» e raccordi di inversione della Serie
  «Utensili» (sono raccordi o accessori degli attrezzi?).
* 5 gomiti a muro: «Unità di fissaggio» Tece, «Kit raccordo 90° gas incasso» Teco, «Gomito per cassetta incasso» FlowFit.
* 4 Tirinnanzi «Raccordo curvo per pompa … da Ø1" x 25»: il «x 25» non è spiegato (portagomma?).
* 2 curve WC Tirinnanzi «regolabili» e il «Raccordo curvo DN160 isolante» Giacomini (canale VMC?).

## Lasciati come sono (stesse parole, prodotto diverso)

«Curva per canalina» (coprifili dei condizionatori), «Curva di rivestimento» K-Flex (rivestimento dell'isolante),
«Presa acqua / curvetta di raccordo» e «Curvetta sottolavabo» (rubinetteria), «Tubo di cacciata» (curve in PVC delle
cassette Geberit), «Bocchettone» 90° a 3 pezzi Effebi, «Portagomma» 90° Effebi, «Raccordo 90° per allacciamento radiatore»
PushFit di Geberit (in «Raccordo adattatore»), «Attacco caldaia» GBD, «Attacco rapido» SAE di Tecnosystemi.

## Da decidere

1. **I tipi vanno bene così?** In particolare:
   * frigoriferi separati (oppure rame a brasare dentro «a saldare» e solo i pezzi a cartella a parte);
   * «Curva tecnica per WC» separata da «Curva di scarico»;
   * «Gomito a muro» è un tipo per funzione: un gomito a muro a pressare sta lì e non in «a pressare». Proposta: metterlo
     **anche** (`ANCHE`, in giallo) nel tipo della sua giunzione quando è scritta.
2. **Come si salvano i due livelli.** La proposta è il cambio più piccolo: i tipi diventano famiglie normali (come oggi) e
   ognuna ha una **famiglia madre** («Curva / Gomito»), scritta in una tabella in `famiglie_comuni.py`. La pagina web
   raggruppa per famiglia madre quando c'è, e per la prima parola come oggi quando non c'è. Esportazione e importazione non
   cambiano: portano il tipo, e la madre si ricava dal codice condiviso.
