# Fissaggi: Tassello, Vite, Connettore per profilati divise in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/fissaggi.py`, con tre madri: «Tassello», «Vite», «Connettore per profilati». L'elenco
articolo per articolo è in `fissaggi_articoli.csv`: sono le tre uscite di `prova_tipi.py`, una dopo l'altra.

Prima c'erano:
* Tassello: 196 articoli (Fischer 153, Oter 23, Raccorderie Metalliche 6, Giacomini 2, Tecnogas 2, Tecnosystemi 1).
* Vite: 141 articoli (Fischer 49, Raccorderie Metalliche 46, Oter 24, Geberit 8, Tirinnanzi 7, altri 6).
* Connettore per profilati: 133 articoli (Oter 64, Fischer 48, Raccorderie Metalliche 21, Tecnogas 5).
* Accanto, alcune famiglie Fischer che ora diventano tipi delle madri e tengono il loro nome: Ancorante metallico (98),
  Ancorante chimico (9), Tassello a rete (12), Tassello per cartongesso (6), Tassello prolungato (21), Tassello a chiodo
  (5), Vite per calcestruzzo (33).

## Fonti

* Fischer: le Linee del CSV seguono i capitoli di fischer.it.
  * Ancoranti metallici ad alte prestazioni
  * Ancoranti chimici
  * Fissaggi universali
  * Fissaggi leggeri
  * Fissaggi per lastre e soffitti
  * Fissaggi per isolamento
  * Fissaggi prolungati
  * Fissaggi per idrotermosanitari
  * SaMontec (profili di montaggio e accessori)
* Nomi di prodotto delle sigle Fischer, presi dalle pagine HTML di fischer.it lette il 2026-11-26 (commento del
  raggruppamento in `famiglie_comuni.py`):

  | Sigla | Nome sul sito |
  |---|---|
  | PFAF | «Staffa angolare ad innesto rapido» |
  | MW | «Staffa angolare universale» |
  | FUF | «Mensola ad omega» |
  | SF L | «Mensola a sella» |
  | WK / PWK | «Mensola angolare» |
  | VB / PVB | «ad angolo variabile» |
  | SV | «Connettore» |
  | FHS Clix / FCS / ZKS / PFCN | viti e bulloni dei profili |
  | FSN-TPB / FPS-FPB | «Vite per cartongesso» |

* Oter: Serie «Tasselli di fissaggio», «Staffaggi leggeri / pesanti», «Antisismico».
* Raccorderie Metalliche: Serie «Componenti per profili», «Collari ferro», «Fissaggi».
* ETIM: per i fissaggi ci sono classi separate per gli ancoranti metallici, i tasselli in plastica, i tasselli per cavità,
  gli ancoranti chimici, i tasselli isolanti e le viti per calcestruzzo. Materiale, testa e misure sono caratteristiche,
  quindi qui restano filtri.

## Tipi

| Madre | Tipo | Articoli | Gialli | Riconosciuto da |
|---|---|---:|---:|---|
| Tassello | Tassello per murature (universale) | 101 | 1 | Fischer «Fissaggi universali / leggeri»; nylon / plastica (Oter 5200/5201, RM 252/N, Giacomini) |
| | Ancorante metallico | 164 | 0 | Linea «Ancoranti metallici»; acciaio / ottone / ghisa; Oter «pesante», drop, 5000/5030; RM 252/ACV, 252/OTT |
| | Ancorante chimico | 9 | 0 | famiglia che c'era |
| | Tassello a rete | 14 | 3 | famiglia che c'era (i «a calza» in giallo) |
| | Tassello per cartongesso | 28 | 0 | «cartongesso», «Fissaggi per lastre e soffitti» (DuoTec, HM, DuoHM, GK) |
| | Tassello prolungato | 22 | 0 | famiglia che c'era + Fischer SHR (Linea «Fissaggi prolungati») |
| | Tassello a chiodo | 5 | 0 | famiglia che c'era |
| | Tassello isolante (per cappotto) | 2 | 0 | Fischer FID (Linea «Fissaggi per isolamento»), Tecnogas «per cappotto» |
| | Tassello (da precisare) | 2 | 2 | Tecnogas 10x65 con vite, Tecnosystemi «con vite a testa piatta» |
| Vite | Vite / bullone per profilati di montaggio | 85 | 0 | SaMontec, Oter staffaggi, RM componenti per profili, testa a martello |
| | Vite a doppia filettatura / ferro-legno | 12 | 1 | STS T / STST / Kit STS Plus, Oter 914, RM 216 / 158 / 258 |
| | Vite per calcestruzzo | 33 | 0 | famiglia che c'era |
| | Vite per cartongesso / lamiera | 10 | 0 | «cartongesso», «lamiera», «Fissaggi per lastre e soffitti» |
| | Bullone per flange | 12 | 3 | RM 435 «per flangia»; Geberit PE «con dado e rondelle» (giallo) |
| | Vite di ricambio / per accessori | 14 | 2 | viti con compatibilità; Bampi, Caleffi, Tece, Tirinnanzi |
| | Vite (da precisare) | 1 | 1 | Oter 5120-01 «Vite autofilettante M6» (Serie tasselli) |
| Connettore per profilati | Angolare / staffa angolare per profilati | 50 | 3 | angolare, squadra, «90° / 135°», PFAF, MW, WS |
| | Piastra di giunzione / collegamento per profilati | 29 | 4 | congiunzione, unione, collegamento, giunto, connettore SV, «Elemento di collegamento» |
| | Mensola / base per profilati | 26 | 0 | mensola, rinforzo, FUF, SF L, WK / PWK, VB, PVB |
| | Elemento sismico per profilati | 12 | 0 | «sismic», Serie «Seismic» / «Antisismico» (anche angolare se è una piastra angolare) |
| | Connettore per profilati (da precisare) | 16 | 16 | Fischer FAF, FFF, PUWS, PSF, PFUF senza nome; Oter griffa |

Falsi amici:
* Raccorderie Metalliche «Vite di allungamento» art. 532 → «Vite prolungata / tronchetto» (7), come le 530 / 600.
* Fischer WDS «con cancano» (Linea idrotermosanitari) → «Fissaggio per sanitari», in giallo, e anche «Tassello per
  murature».

## Scelte fatte

* **Tassello:** diviso per uso e costruzione, come i capitoli Fischer. Il materiale è scritto solo in una parte dei
  nomi, quindi «per murature (universale)» non vuol dire «in plastica». Gancio, occhiolo e vite inclusa restano nel nome.
* **Fischer Thermax II** («Vite con riduzione», Linea isolamento): sta nella vite a doppia filettatura, in giallo, e
  anche nel tassello isolante.
* **Gialli tolti:** ho tolto `INCERTO` da 5 regole di `famiglie_comuni.py`:
  * angolari, mensole, squadrette e piastrine di Raccorderie Metalliche;
  * giunto, cerniera sismica e piastrina di Oter;
  * Fischer S-VA / S-VB / S-FAF;
  * Kit STS Plus;
  * Geberit «Viti a testa piatta T25».

  Restano in giallo la griffa Oter, i kit Tecnogas, le viti Bampi «L.72 / L.96», il Fixtainer DuoPower e i tasselli «a
  calza».

## Da rivedere

* Le sigle Fischer FAF / FFF («Staffe FAF e FFF»), PUWS, PSF e PFUF senza «Elemento di collegamento»: il nome del sito
  non dice la forma, quindi sono «da precisare». Si possono spostare leggendo la scheda HTML di ogni sigla.
* La «Griffa» Oter 140-04 potrebbe essere un morsetto per travi: il nome non lo dice.
* Le viti Geberit «acciaio zincato Ø50÷75 / Ø160÷200 / Ø250 con dado e rondelle»: secondo la Linea PE / accessori sono
  per flange, ma il nome non lo dice.

## Controllo

* Hanno cambiato famiglia 470 articoli, tutti delle tre madri, dei loro tipi o dei due falsi amici.
* Secondo giro di `unisci_famiglie.py`: «Nessuno spostamento».
* `controlla_regressione.py`: nessuna differenza.
* `prova_ricerca.py`: 60 frasi su 60.
* `web/categorie.py`: nessuna famiglia in «Altro».
* Riesportati 11 cataloghi.
