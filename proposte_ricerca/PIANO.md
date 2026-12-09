# Piano dei lavori della ricerca (scritto il 2026-12-08)

**Scopo:** un idraulico trova il pezzo che gli serve partendo dalla pagina **Categorie**: scrive il tipo, sceglie la
scheda, restringe con i filtri e arriva al pezzo «normale» senza scorrere.

**Come si usa questo file**
- Si lavora un passo alla volta, nell'ordine della tabella. I passi «A parte» si possono fare quando si vuole, anche in
  un'altra sessione.
- A ogni passo finito: segnare ✅ e la data nella tabella, scrivere i numeri della prova prima e dopo, e aggiornare
  CLAUDE.md («Le due ricerche della pagina web») se cambia il modo di lavorare.
- Dopo `/clear` si riparte da qui. I dettagli delle analisi sono anche nella memoria:
  «analisi-ricerca-categoria-tre-problemi», «analisi-pdf-filtri-attributi», «analisi-ricerca-lentezze-errori».
- Tutti gli esempi sono stati provati l'8/12 sul database `db_serio_finale` (44.372 articoli).

## Ordine dei passi

| # | Passo | Lavoro | Stato |
|---|---|---|---|
| 1 | Prova automatica della pagina Categorie | piccolo (gli script ci sono già) | ✅ 2026-12-08 |
| 2 | Numeri letti giusti e slot, prima versione | medio | ✅ 2026-12-08 |
| 3 | Dentro il tipo: filtri giusti e prima i pezzi normali | medio | ✅ 2026-12-08 |
| 4 | Le parole degli idraulici (pagina Categorie + errori della ricerca per nome) | medio | ✅ 2026-12-09 (resta «jolly») |
| 5 | Dati nuovi per i tipi più cercati (misure per uscita, forma, tubo, angolo, sistemi) | grande | ✅ 2026-12-09 (resta la giunzione dei Safety-Plus) |
| 6 | Slot completi (tre misure del tee, tubo, angolo) | medio, dopo il 5 | ✅ 2026-12-09 (stampino per 5 madri) |
| 7 | Pezzo normale prima, versione completa, e domande in cima | medio, dopo il 5 | da fare |
| 8 | Per l'idraulico: vista pulita, «Non l'ho trovato», marca ricordata | piccolo-medio | da fare |
| 9 | Vista per forme e foto per forma | da decidere | da decidere |
| A parte | Famiglie ancora da dividere in tipi | medio | in sospeso |
| Sempre | Registro delle ricerche ogni settimana | piccolo | sempre |

**Perché quest'ordine**
- **Passo 1, la prova:** è breve e serve a misurare tutti gli altri passi. Senza, non sappiamo se un cambio migliora o
  peggiora.
- **Passo 2, i numeri:** oggi sbagliano senza che l'idraulico se ne accorga («tee 16» diventa 16 bar). E «tipo + misura»
  è la ricerca che si fa di più: nel registro le frasi più rifatte sono «valvola a sfera mezzo pollice m/f» e
  «tee 16 / tee 16mm / t 16».
- **Passo 3, dentro il tipo:** è il problema che per te conta di più («il normale non è in cima»).
- **Passo 4, le parole:** viene dopo perché una scheda che non esce almeno si vede, mentre un numero letto male inganna.
- **Passi 5-7, i dati nuovi:** sono il lavoro più lungo. Servono per le tre misure del tee e per il pezzo normale
  completo, ma i passi 2 e 3 danno già buona parte del risultato con i dati di oggi.

## Da dove vengono i passi

- I tre problemi che hai segnalato l'8/12: il pezzo normale dentro il tipo, «tee 16» letto come pressione, cose trovate
  per nome ma non per categoria. Più la tua idea degli slot.
- Il PDF del 7/12 `C:\Users\SAMSUNG\Downloads\Catalogo materiali – Analisi filtri e struttura attributi.pdf`, con
  l'analisi fatta l'8/12 (memoria «analisi-pdf-filtri-attributi»). Le sue fasi sono tutte dentro questo piano:

  | Fase del PDF | Passo |
  |---|---|
  | Filtri della pagina | 3 |
  | Regole di ricerca | 2 (numeri) e 4 (parole) |
  | Dizionario del mestiere | 4 |
  | Tabelle di conversione, tabella dei sistemi, nuovi attributi (tubo compatibile, ganascia, angolo, forma) | 5 |
  | Dati per uscita | 5 e 6 |
  | «Ambiguità» visibile agli idraulici | 8 |
  | Ambito → forma (~250 forme), foto per forma | 9 |

- Gli errori della ricerca per nome rimasti l'8/12 (memoria «analisi-ricerca-lentezze-errori»): sono nei passi 2 e 4.

---

## 1. Prova automatica della pagina Categorie (piccolo)

**Oggi:** le prove automatiche (`prova_lettura.py`, `prova_ricerca.py`, `prova_raggiungibili.py`) misurano solo la
ricerca per nome. Per la pagina Categorie non c'è niente: quando la cambiamo non sappiamo se va meglio o peggio.

**Cosa cambia:** un file di frasi, ognuna con la risposta giusta, e uno script `prova_categorie.py` che rifà la strada
della pagina: schede, tipo, filtri. Per ogni frase dice:
- se il tipo giusto è nelle prime 3 schede;
- se il numero è stato letto come la misura giusta;
- se il pezzo giusto è nella prima schermata del tipo.

**Le frasi:**
- le 55 provate l'8/12 (`bozze/punto2b.py`);
- le frasi vere del registro (`log/ricerche.jsonl`): «valvola a sfera mezzo pollice mf», «tee 16mm», «t 16», «rosone mezzo»…;
- le 64 ricerche del PDF (`bozze/ricerche_pdf_64.txt`);
- il file «Test ricerca catalogo - 220 casi.csv» del PDF, se lo ritrovi: in Download non c'è.

**Da dove si parte:** gli script in `proposte_ricerca/bozze/`. `cat_vs_nome.py` rifà in Python la pagina Categorie e la
confronta con la ricerca per nome.

**Numeri di partenza dell'8/12** (2.500 prodotti cercati con le parole del loro catalogo):

| | Risultato |
|---|---|
| Tipo giusto nelle prime 8 schede, pagina Categorie | 64,2% |
| Tipo giusto nelle prime 8 schede, ricerca per nome | 94,2% |
| Prodotti trovati solo per nome | 32% |
| Frasi con nessuna scheda | 8,5% |

**Fatto quando:** lo script gira in meno di un minuto e scrive i numeri da confrontare prima e dopo ogni passo.

**✅ Fatto il 2026-12-08.**
- **`prova_categorie.py`** (nella cartella del progetto) usa il codice VERO della pagina: le funzioni delle schede di
  `web/index.html`, eseguite con node, e le funzioni di `web/server.py`, chiamate senza passare dal sito. Per questo la
  logica delle schede ora è in una funzione sola, `schedePerFrase` (con `serveCorrezione` e `fraseCorretta`), usata sia
  dalla pagina sia dalla prova. Provato sulla pagina: «tee 16», «valvla sfera 1/2» e «valvola a sfera 1/2» dentro
  «Raccordi» danno le stesse schede di prima.
- **Le frasi** sono in **`prove_categorie.json`**: 164 frasi (39 del registro, 49 dell'8/12, 56 del PDF, più 20 «da
  confermare» contate a parte), ognuna con il tipo giusto e, dove serve, la misura giusta e il pezzo normale. Le risposte
  giuste le ho scritte io: vanno corrette se un idraulico dice altro. Il file «220 casi» del PDF non c'è.
- **Uso:** `py -3.15 prova_categorie.py` (circa 60 s; salva in `proposte_ricerca/prove/`), `--errori` stampa le frasi
  sbagliate, `--solo "tee 16" --mostra` una frase sola, `--confronta PRIMA.json DOPO.json` dice che cosa è migliorato e
  che cosa è peggiorato.
- **Numeri di partenza** (`proposte_ricerca/prove/categorie_2026-12-08_partenza.json`):

  | Frasi (144, senza le «da confermare») | Oggi |
  |---|---|
  | Tipo giusto nelle prime 3 schede | 124/144 (86,1%) |
  | Misura letta giusta | 58/80 (72,5%) |
  | Pezzo normale nella prima schermata del tipo (10 prodotti) | 15/18 (83,3%) |
  | Tutte le parole trovate nel tipo giusto (niente «nessuno con …») | 67/88 (76,1%) |
  | Frasi senza nessuna scheda | 8 |

  | Campione: 2.000 prodotti cercati con le parole del loro catalogo | Oggi |
  |---|---|
  | Tipo giusto nelle prime 3 / 8 schede | 55,5% / 63,7% |
  | Tipo giusto tra le schede | 66,3% |
  | Ricerca per nome: tipo giusto nei primi 30 articoli | 94,3% |
  | Trovati solo per nome | 32,3% |
  | Nessuna scheda | 8,5% |

  Con 2.500 prodotti (come l'8/12) i numeri sono quasi uguali a quelli dell'8/12 (63,9% contro 64,2%; 32,0% uguale): la
  prova rifà la pagina come la bozza. Il campione è sceso a 2.000 per restare sotto il minuto.
- **Due problemi nuovi trovati dalla prova** (vanno nel passo 2):
  - un numero da solo trova anche le norme: in «gomito 1 zincato» e «bocchettone 1 diritto ff» il «1» diventa
    «Filettatura EN 10226-1», invece dell'attacco 1";
  - in «raccordo 15 x 1/2 maschio» la «x» resta nel nome del tipo («raccordo x») e la pagina mostra un filtro.

## 2. Numeri letti giusti e slot, prima versione (medio)

**Oggi:**
- **«tee 16»:** a destra nel campo compare «Pressione 16». In «Tee a pressare» escono tee in acciaio da 16 bar e nessun
  tee da 16 mm: «16 bar» c'è in 283 tee di Raccorderie Metalliche, «Ø16» in 53. Lo stesso succede con «curva 16» e
  «valvola a sfera 16».
- **«curva 90»:** diventa Ø90, cioè 3 articoli, invece della curva a 90°. L'angolo è scritto solo nel nome.
- **Più misure insieme:**
  - «tee 16*16*16» e «tee 16 16 16» diventano tre volte «pressione 16»;
  - «tee 16x16x16», «tee 20x16x20», «riduzione 20x16» e «piatto doccia 80x80» non vengono capiti.
- **Altri numeri letti male:**
  - «1 3/4» e «16x2 1/2» diventano 1.3/4" e 2.1/2", poi vengono tolti;
  - «circolatore 25/60» perde il 60;
  - «vaso espansione sanitario 8» toglie l'8, ma i vasi da 8 l ci sono;
  - «gomito 1 zincato», «bocchettone 1 diritto ff»: il «1» diventa la norma «EN 10226-1» (trovato dalla prova del passo 1);
  - «raccordo 15 x 1/2 maschio»: la «x» finisce nel nome del tipo (trovato dalla prova del passo 1).
- Un numero di più di 308 cifre dà un errore del server.

**Cosa cambia:**
- **Numero senza unità:** va sulla misura che si sceglie per quel tipo, cioè quella che cambia tra le varianti dei
  prodotti (la tendina). Nei tee a pressare la tendina del Ø c'è in 24 prodotti su 26, quella della pressione in nessuno.
  Pressione, PN e temperatura valgono solo con l'unità scritta: «16 bar», «PN16», «90 °C».
- **Gli slot:** appena la pagina capisce il tipo, nel campo compaiono le caselle dei 2-3 dati principali di quel tipo:
  - tee: Ø;
  - curva: Ø · angolo;
  - valvola a sfera: attacco · M/F.

  Le caselle si calcolano dalle tendine, e per i tipi più cercati si correggono a mano. I numeri scritti riempiono le
  caselle in ordine; cliccando una casella vuota si vedono i valori che esistono.
- **Più misure insieme:** «16x16x16», «16*16*16» e «16 16 16» sono la stessa cosa. In questa prima versione valgono come
  Ø16; le tre misure separate arrivano col passo 6.
- **Due letture vicine:** se un numero può voler dire due cose (16 = Ø o 16 bar?), la pagina mostra tutte e due.
- **I numeri letti male** dell'elenco sopra: «1 3/4» vale 1" e 3/4" se 1.3/4" non esiste nel tipo; 25/60 resta il
  modello del circolatore.
- Se si riesce, `filtri_tipo` più veloce: oggi ci mette circa 0,6 s.

**File:**
- `web/server.py`: `filtri_tipo`, `_PESO_NUMERO`, `_NUMERO_NO`;
- `web/index.html`: `dividiFrase`, `.capito-input`;
- `web/prodotti.py`: `assi`;
- `web/motore.py`: `misure`.

**Fatto quando:**
- «tee 16» dà il Ø16 in «Tee a pressare» e «curva 90» dà le curve a 90°;
- nella prova del passo 1 le frasi con numeri migliorano e nessuna peggiora;
- `prova_lettura.py`, `prova_ricerca.py` e `prova_raggiungibili.py` restano come prima o migliorano.

**✅ Fatto il 2026-12-08.**
- **`web/server.py`, `filtri_tipo`:**
  - pressione, PN, temperatura e filettatura non prendono più un numero da solo: «tee 16» = Ø16, «gomito 1 zincato» =
    attacco 1" (prima «EN 10226-1»);
  - tra più attributi vince quello che è una **tendina** dei prodotti del tipo (`prodotti.assi`) e la prima casella libera;
  - **angolo:** un numero fino a 180 è l'angolo se nel tipo gli articoli con «90°» nel nome sono più di quelli con
    l'attributo («curva 90» → nel nome «90°»; «curva fumi 80 90» → Ø80 e 90°);
  - **più misure:** «16x16x16», «16*16*16», «16 16 16» = i valori con tutti i numeri 16 (16 mm, 16 x 16 x 16 mm);
    «20x16x20», «80x80» = i valori con quei numeri in quell'ordine (anche ×10 se il valore è in mm: 800 x 800 mm); se non
    ci sono, i numeri sotto 6 in fondo sono lo spessore del tubo («tee 20x2» = Ø20);
  - **«1 3/4»** è 1" e 3/4" se nei tipi gli articoli con 1" e 3/4" nello stesso valore sono più di quelli con 1.3/4";
    dopo «16x» («16x2 1/2») il 2 resta del tubo;
  - «25/60», «2c/5u»: il testo intero dentro il valore o il nome (25/60 non c'è nei circolatori: «nessuno con»);
  - un numero di più di 15 cifre è una parola (prima errore del server);
  - **altre letture:** per ogni numero da solo, quante sono le altre («16 bar» 283, «PN16», «Ø90», «90°»);
  - **slot:** le caselle dei dati principali del primo tipo (e della sua madre), dalle tendine; scritte a mano per Curva /
    Gomito (Ø · angolo), Valvola a sfera (attacco · M/F), Tee (Ø), Manicotto e Riduzione (Ø · attacco) in `_SLOT_A_MANO`;
  - **più veloce:** articoli, attributi e tendine dei tipi restano in memoria finché il database non cambia
    (`firma_liste`): 0,06-0,2 s invece di ~0,6 s.
- **`web/index.html`:** nel campo le caselle («Ø 16», «Attacco ?», «Maschio/femmina ?»), piene o vuote; un clic su una
  vuota mostra i valori che esistono e un clic sul valore lo aggiunge alla frase. Accanto al valore letto le altre letture
  cliccabili («o 16 bar», «o PN16», «o Ø90»): cambiano la parola nella frase. Le caselle compaiono appena c'è il tipo,
  anche senza numeri. «15 x 1/2», «16 * 16»: la x tra due misure non finisce più nel nome del tipo.
- **Prova** (`categorie_2026-12-08_1945.json` contro la partenza): 22 risultati migliorati, 0 peggiorati.

  | Frasi (144) | Prima | Dopo |
  |---|---|---|
  | Tipo giusto nelle prime 3 schede | 124 | 125 |
  | Misura letta giusta (su 80) | 58 | 71 |
  | Pezzo normale nella prima schermata (su 18) | 15 | 17 |
  | Tutte le parole trovate nel tipo giusto | 67/88 | 74/89 |

  Il campione dei 2.000 prodotti non cambia (misura solo il tipo). `prova_lettura.py`, `prova_ricerca.py` e
  `prova_raggiungibili.py` non servono: il motore della ricerca per nome non è cambiato.
- **Rimasti:** le misure sbagliate ancora contate sono quasi tutte di tipo non trovato (passo 4: «raccordo tee 16»,
  «fischer 8», «bussola 3/4 1/2», «rubinetto sottolavello 1/2»…) o di pezzi che non abbiamo (vite prolungata M8: nessun
  articolo con M8; vaso da 24 l). Le risposte giuste di queste due frasi in `prove_categorie.json` sono da correggere.
  Nel menu di una casella i valori «16 x 16 x 16 mm» e «16 mm» sono ancora due voci (passo 3).

## 3. Dentro il tipo: filtri giusti e prima i pezzi normali (medio)

**Oggi:**
- **L'ordine dei prodotti** è alfabetico. In «Tee a pressare» con Ø16 i primi sono «2 raccordi tee disassati con
  staffa» e «Raccordo tee 45°»; i tee normali sono al 7° e all'8° posto.
- **L'ordine dei filtri** è lo stesso per tutti i tipi, cioè quello dell'elenco generale degli attributi: pressione,
  temperatura, tensione, frequenza, potenza, portata, materiale, finitura… e il diametro solo al 13° posto.
  - Sono aperti i primi 4 filtri.
  - Peso, EAN, gamma e normativa compaiono come filtri.
  - Manca la voce «non specificato».
- **Lo stesso tee scritto in due modi:** Tece e Geberit scrivono «16 x 16 x 16 mm», gli altri «16 mm». Nel filtro sono
  due voci diverse, e cliccando «16 mm» Tece e Geberit spariscono. In «Tee a pressare» il filtro del Ø ha 139 voci.

**Cosa cambia:**
- **Ordine dei prodotti:** prima quelli col nome più semplice (solo il tipo: «Tee», «Tee normale»), con più misure e
  presenti in più marche. Le forme speciali (disassati, 45°, con staffa) vanno in fondo. Non è un dato nuovo, è solo un
  ordine.
- **Ordine dei filtri:**
  - prima i dati principali del tipo (gli stessi degli slot), poi gli altri;
  - pressione, temperatura, peso, EAN e normativa in fondo e chiusi;
  - c'è la voce «non specificato».
- **Voci uguali nel filtro:** «16 x 16 x 16 mm» e «16 mm» diventano una voce sola. Si uniscono solo i valori con tutti i
  numeri uguali: «20 x 16 x 20» resta a parte.

**File:**
- `web/server.py`: `cerca` (ordine), `faccette_tutte` (ordine dei filtri);
- `web/index.html`: i filtri aperti, `i < 4`.

**Fatto quando:** con «tee 16» la prima schermata di «Tee a pressare» mostra i tee uguali Ø16 delle diverse marche.

**✅ Fatto il 2026-12-08.**
- **Ordine dei prodotti** (`web/server.py`, `ordina_comuni`, ordine `comune` = «Più comuni prima»): è l'ordine di
  partenza nella pagina di un tipo senza frase (con una frase resta la pertinenza; altrove resta il nome). Un prodotto va
  prima se: (1) non è un kit / set / coppia / ricambio / confezione e non comincia con un numero («2 raccordi…»);
  (2) il nomeV2 ha meno parole oltre al nome del tipo e della madre, a «raccordo» / «t», alle parole vuote e a quelle che
  dicono «normale» (uguale, intermedio, diritto, standard…); (3) la stessa forma c'è in più marche; (4) ha più varianti.
  «tee 16» in «Tee a pressare»: Effebi «Raccordo tee», «Raccordo tee intermedio», Tece «Raccordo a T», Giacomini, Geberit
  «Raccordo tee uguale»; disassati, 45°, con staffa in fondo. ~0,03 s per tipo (tutti gli articoli 0,7 s, solo se scelto).
- **Ordine dei filtri** (`faccette_tutte`): prima le chiavi degli slot del tipo (`_chiavi_slot`, `principale`), poi le
  altre tendine dei prodotti del tipo, poi gli altri; pressione, temperatura, normativa, peso, EAN in fondo
  (`in_fondo`) e chiusi. Aperti i primi 4 (prima erano i primi 4 dell'elenco generale: pressione, temperatura…).
- **«non specificato»** in fondo a ogni filtro con più valori: gli articoli senza quel dato (`f=chiave::`, valore vuoto;
  con altri valori vale «l'uno o gli altri»). Il numero dei prodotti non c'è (solo articoli).
- **Voci uguali** (`valore_unito`, per Ø, attacco, DN): «16 x 16 x 16 mm», «16 x 16 mm» e «16 mm» sono una voce sola
  («16 mm», 33 articoli invece di 25); un clic filtra tutti i valori scritti; anche nel chip e nel menu delle caselle.
  «20 x 16 x 20 mm» resta a parte. Il numero dei prodotti di una voce unita può contare due volte un prodotto che ha
  entrambe le scritture (Tece «Raccordo a T»).
- **Prova** (`categorie_2026-12-08_1959.json` contro `…_1952.json`, partenza del passo): nuova misura «pezzo giusto nei
  primi 3 prodotti»; `prova_categorie.py` apre ora i tipi con l'ordine `comune`, come la pagina, e `--confronta` stampa
  anche i posti del pezzo cambiati.

  | Frasi (144) | Prima | Dopo |
  |---|---|---|
  | Pezzo normale nella prima schermata (su 18) | 17 | 18 |
  | Pezzo normale nei primi 3 prodotti (su 18) | 9 | 17 |
  | Tipo, misura, parole | 125 · 71 · 74 | uguali |

  9 migliorate, 0 peggiorate. Posti: «tee 16» 8 → 1, «valvola a sfera 1/2» 6 → 1, «rosone mezzo» 11 → 1, «tee a
  pressare 20» 7 → 2. L'unico che scende è «gomito 20» (4 → 8), ma lì la pagina apre il tipo sbagliato («Gomito a muro»,
  passo 4) e il «pezzo» contato era un gomito di allacciamento doppio.
- **Rimasti:** la forma vera (uguale / ridotto) e il tubo arrivano col passo 5; in «Tee a pressare» senza filtri il primo
  è «Tee» di Raccorderie Metalliche (acciaio/rame, 210 varianti), giusto ma non sempre quello cercato.

## 4. Le parole degli idraulici (medio)

**Oggi:**
- **La pagina Categorie** confronta la frase solo con i nomi dei tipi:
  - «teflon» non dà nessuna scheda, perché il tipo si chiama «Nastro PTFE»;
  - «kit canotto» dà 41 schede «Kit…» e nessun canotto;
  - «rubinetto a sfera 1/2» non dà nessuna valvola a sfera;
  - «colla» dà 55 schede «Collare…».
- **La ricerca per nome** sbaglia alcune parole:
  - «gomito 20 multistrato» e «termometro bimetallico» perdono la parola del tipo;
  - «miscelatrice termostatica» dà 6 risultati, «miscelatore termostatico» 29;
  - «tubo pe 25 pn16» e «loctite 55» mostrano collari;
  - «teflo» diventa «telo»;
  - «te», «raccordo a L», «bussola», «binario», «sottolavello» e «riabassato» non vengono capiti.

**Cosa cambia:**
- **La pagina Categorie usa il vocabolario della ricerca per nome**, con la regola prudente provata l'8/12 su 55 frasi:
  37 danno le stesse schede di oggi, 18 cambiano. La regola:
  - se i nomi dei tipi bastano, le schede restano quelle di oggi, nello stesso ordine;
  - se la frase intera è un altro nome di un tipo («rubinetto a sfera» = valvola a sfera), escono prima quei tipi;
  - se non c'è nessuna scheda, una parola viene ignorata («kit canotto» → solo «kit») o è solo un pezzo di altre parole
    («t» dentro «tappo»), escono i tipi degli articoli trovati per nome.

  Le schede restano tipi: la ricerca per nome fa solo da vocabolario. Aggiungere sempre i tipi trovati per nome
  sporcherebbe la pagina: «valvola a sfera» passerebbe da 15 a 47 schede.
- **«raccordo tee»:** prima il tipo con la parola più precisa. Oggi, con la regola prudente, i tee escono solo al
  4° posto, dopo «Raccordo di distribuzione» e «Corpo raccordo».
- **Sinonimi:** colla = adesivo, più quelli che si trovano nel registro.
- **Errori della ricerca per nome:**
  - la parola del tipo non si toglie mai per prima;
  - il gergo aggiunge un significato e non toglie quello dei cataloghi (jolly, fascetta, bussola).
- **Prodotti che non abbiamo** (canapa, Loctite, giunto dielettrico, chiave a pappagallo, tubo PE Ø25): la pagina lo
  dice e propone l'alternativa.

**File:**
- `web/index.html`: `vistaFamiglie`, il filtro delle schede, `dividiFrase`;
- `web/server.py`: `suggerisci` restituisce già i tipi trovati per nome;
- `web/motore.py`, `sinonimi_ricerca.json`, `alias_famiglie.json`.

**Fatto quando:**
- nella prova del passo 1 nessuna frase che va bene oggi peggiora;
- «teflon», «kit canotto», «rubinetto a sfera 1/2» e «raccordo tee 16» hanno il tipo giusto nelle prime 3 schede.

**Fatto in parte il 2026-12-09** (richiesta dell'utente: «se il nome non mostra una famiglia ma la ricerca per nome la
trova, mostrala»):
- **Riga «Forse cerchi»** sopra le schede (`forseCerchi` in `web/index.html`), al posto della regola prudente scritta
  sopra. Compare quando nessuna scheda ha davvero tutte le parole scritte (la prima parola nel nome della cosa: «Dosatore
  per colla» non vale per «colla»). Mostra al massimo 5 tipi trovati per nome, tolti quelli già nelle prime 8 schede; non
  compare se la parola non c'è e resta solo un numero («loctite 55»). Un clic apre gli articoli trovati in quel tipo. Le
  schede non cambiano. Nel registro le scelte hanno `dove: "forse"`.
- **«colla» = adesivo:** sinonimo in `sinonimi_ricerca.json` più la voce nuova `intere` («colla», «colle», «collante»:
  non si correggono né si completano in «collare»). Per nome «colla» dava 4.074 articoli (prima i collettori), ora 212
  (prima le colle).
- **Prova** (144 frasi): tipo giusto nelle prime 3 schede 125, uguale; tipo giusto visibile contando «Forse cerchi» 139
  (la riga compare in 23 frasi); 0 peggiorate. `prova_lettura.py`, `prova_ricerca.py` e `prova_raggiungibili.py
  --campione 6000` uguali a prima.

**✅ Finito il 2026-12-09:**
- **La parola del pezzo non si toglie più per prima** (`motore._cerca`, `NON_SOGGETTI`): «gomito 20 multistrato» toglie
  «multistrato» (prima «gomito», e mostrava tubi); «termometro bimetallico» toglie «bimetallico».
- **Riscritture** (`sinonimi_ricerca.json`, voce `riscritture`, usate dal motore e dalla pagina Categorie): «te» = tee,
  «teflo» = teflon, «raccordo a L» = gomito.
- **«miscelatrice termostatica»:** nome alternativo di «Miscelatore termostatico» e di «Valvola miscelatrice».
- **Prodotti che non abbiamo** (voce `non_abbiamo`: loctite, canapa, frenafiletti): la pagina lo dice e propone
  «sigillante» o «nastro ptfe» (le proposte le ho scelte io). L'avviso della pagina Categorie non scrive più «N articoli
  contengono la frase» quando la ricerca ha tolto delle parole.
- **Prova** (144 frasi, contro la partenza del 9/12): tipo nelle prime 3 schede 125 → 126, visibile con «Forse cerchi»
  140, misura 71 → 72 su 80, parole 74/89 → 76/90, 0 peggiorate; le altre prove uguali.
- **Restano:** «jolly» (serve la risposta dell'utente), «fascetta» e «bussola» nella ricerca per nome («bussola 3/4 1/2»
  trova una chiave; le schede sono giuste), «raccordo tee» che nelle schede mostra prima i raccordi (i tee escono in
  «Forse cerchi»). «gomito 20 multistrato» ha bisogno del tubo come dato (passo 5).

## 5. Dati nuovi per i tipi più cercati (grande)

**Oggi** alcune cose che l'idraulico usa per scegliere non sono dati separati:
- **Le misure:** le tre del tee e le due della riduzione sono in un testo solo, scritto in modi diversi dalle marche.
- **La forma** (uguale, ridotto, con filetto, disassato) è solo nel nome.
- **Il tubo su cui va il raccordo** (multistrato 16x2, rame 15) manca:
  - «gomito 20 multistrato» non funziona;
  - i due tee Effebi per tubo 16x2 e 16x2,25 si distinguono solo con la tendina «Codice».
- **L'angolo** è dentro 2.956 nomi.
- **«acciaio» da solo** (1.860 articoli, 21 cataloghi) non si può mettere tra gli «acciaio al carbonio».
- **La giunzione** manca: 232 Safety-Plus sono «da precisare».

**Cosa cambia:** uno script ricalcola una tabella in più, uno strato derivato, per i 20-30 tipi più cercati. Contiene:
- le misure per uscita (tee 16 · 16 · 16), sempre nello stesso ordine;
- la forma;
- il tubo;
- l'angolo;
- il gruppo di materiale, per esempio «acciaio (non specificato)»;
- il sistema o la giunzione, con la fonte.

I moduli dei cataloghi, i nomeV2 e `arricchimento/attributi.py` non si toccano.

**Regole già decise** l'8/12, nell'analisi del PDF:
- i 6 «doppioni» del PDF non sono doppioni;
- «acciaio» non è «acciaio al carbonio»;
- la tabella dei sistemi ha la fonte su ogni riga (regola 2); se due fonti si contraddicono, nessun valore;
- la ganascia non si ricava dal nome della serie;
- l'attributo «uso» esiste già (interno / esterno): quello del PDF ha bisogno di un altro nome.

**Da decidere marca per marca:** nel tee, quale delle tre misure è la derivazione. «Tee 16» = 16x16x16 è una
convenzione: la pagina lo può proporre, ma non diventa un dato.

**Fatto quando:** ogni articolo dei tipi scelti ha misure per uscita, forma e tubo, oppure dice che non le ha; la prova
del passo 1 le usa.

**✅ Fatto il 2026-12-09.** Uno script nuovo, `deriva.py`, scrive la tabella `materiale_derivato`: 45.070 righe per
26.678 articoli. La pagina la legge insieme ai dati del catalogo, attraverso la vista `attributo_tutti`. Sono sei dati
nuovi, ognuno nel suo gruppo di filtri:

| Dato (filtro) | Articoli | Esempio vero |
|---|---|---|
| Misure uscite (Attacchi) | 8.368 | Giacomini RM151 «Ø20/2x16/2x20/2»: prima solo «Ø 20 mm», ora «Ø20 · Ø16 · Ø20» |
| Forma (Attacchi) | 6.010 | con attacco filettato 2.782, ridotto 1.715, uguale 1.513 (4.813 dalle misure, 1.197 scritta nel nome) |
| Tubo (Uso) | 3.165 | TECEflex = multistrato, con il link alla pagina di tece.com; 2.228 da 6 pagine di produttori, 843 dal nome, 93 dalla Serie |
| Tubo Ø x sp. (Dimensioni) | 642 | i due tee Effebi «20x2 · 16x2» e «20x2,25 · 16x2»: prima li distingueva solo la tendina «Codice» |
| Angolo (Dimensioni) | 2.899 | «curva 90» apre il tipo con il filtro «Angolo 90°» (31 prodotti) |
| Gruppo materiale (Materiali) | 23.986 | «acciaio» da solo = «acciaio (non specificato)» (2.477), non va tra gli «acciaio al carbonio» (437) |

**Com'era e com'è ora**, con le frasi della prova:
- **«tee 20x16x20»:** prima 4 prodotti, solo Tece e Geberit, che scrivono «20 x 16 x 20 mm». Ora sono 7: entrano anche
  gli Effebi Tof-Multipinza e i Giacomini RM151 / RM151-G. Lo stesso vale per «tee ridotto 20 16».
- **«tee 16x2,25»:** prima nessun filtro lo leggeva. Ora c'è il filtro «Tubo Ø x sp.», con i 2 prodotti Effebi giusti.
- **«tee 20x2»:** nella scheda «Tee a pressare» diventa «Tubo Ø x sp. 20x2» (7 prodotti). Dove il tubo non è scritto vale
  il Ø20, e il bottone «o Ø20» resta cliccabile.
- **«gomito 20 multistrato», «tee 16 multistrato», «manicotto multistrato 16»:** prima «multistrato» non veniva
  trovato, ora è il tubo. Anche la ricerca per nome lo capisce: «gomito 20 multistrato» prima dava 1.162 articoli
  togliendo «multistrato», ora ne dà 46 senza togliere niente.
- **«curva 90», «gomito 45 rame», «curva 30 fumi»:** l'angolo e il tubo sono letti giusti.

**Più spazio di manovra:**
- **Dettaglio dell'articolo:** ogni dato ricavato dice «ricavato dal nome» e il testo letto, per esempio «misura del tubo
  dal nome: Ø20/2x16/2x20/2». Se il dato viene da una pagina del produttore c'è il link «fonte».
- **Tendine dei prodotti:** usano misure, tubo Ø x sp., angolo, forma e tubo. Il gruppo del materiale resta un filtro e
  non diventa mai una tendina.
- **Controlli:**
  - `deriva.py --scartati misure` dice perché un articolo non ha il dato;
  - `--codice` e `--cerca` mostrano la regola e il testo letto;
  - `--foto` e `--confronta` mostrano che cosa cambia;
  - le correzioni a mano vanno in `derivati_correzioni.json`.
- **Interruttore:** `STRATO_DERIVATO=0` spegne tutto. Con lo strato spento il sito torna come prima: le prove qui sotto
  sono state fatte così.

**Scelte fatte:**
- Le misure per uscita si scrivono solo con 2 uscite o più. Con una sola c'è già il Ø o l'attacco del catalogo.
- Un numero scritto da solo o insieme ad altri («16», «20x16x20») si cerca nelle misure delle uscite solo se sono in mm
  (Ø o DN). Un pollice resta all'attacco: «gomito 1/2» e «gomito 1 zincato» sono attacchi da 1/2" e da 1".
- «20x2» è il tubo (Ø x spessore). L'altra lettura, «Ø20», resta cliccabile.
- Il tubo vale solo se è scritto (nome, Serie, compatibilità) o se lo dice una pagina del produttore che abbiamo letto
  (`SISTEMI`, con indirizzo e frase su ogni riga). Due tubi diversi danno nessun valore.
- Pagine lette e non usate:
  - Geberit FlowFit: la pagina indica due tubi, multistrato ML e monostrato;
  - Giacomini RM151: «tubi in plastica o multistrato»;
  - Effebi Tof Multipinza: la pagina risponde 403;
  - aesPRES: dice il materiale del raccordo, non quello del tubo;
  - Plasson: ha solo tabelle.

**Prove** (le stesse 173 frasi, con lo strato spento e poi acceso):
- misura letta giusta: 74 → 79 su 87;
- tutte le parole trovate: 84 → 88 su 99;
- tipo nelle prime 3 schede (135/153), pezzo giusto (18/18) e campione di 2.000 prodotti: uguali;
- **9 frasi migliorate, 0 peggiorate.** File in `proposte_ricerca/prove/categorie_2026-12-09_passo5_spento.json` e
  `…_acceso.json`;
- 9 frasi nuove in `prove_categorie.json` (fonte «passo5»), tutte giuste. Per «tee 20x16x20» e «tee 20x2» la risposta
  attesa è stata aggiornata;
- `prova_lettura.py` 183 su 183, `prova_ricerca.py` 60 su 60;
- `prova_raggiungibili.py --campione 6000`: identica con lo strato spento e acceso;
- nel browser (istanza di prova sulla porta 8011): schede, filtri, dettaglio con l'origine e link della fonte.

**Rimasti:**
- **Giunzione dei 232 Safety-Plus** (ancora «da precisare»): nessuna pagina letta la dice.
- **Copertura delle misure per uscita:** 73% dei tee, 54% delle curve, 94% delle riduzioni. Molti nomi scrivono una
  misura sola. I motivi si vedono con `deriva.py --prova`: 221 articoli senza Ø né DN, 87 campi «24÷28», 77 con più
  gruppi di misure.
- **Tubo di aesPRES, Geberit FlowFit e Plasson:** serve una pagina che lo dica.
- **Lo strato si rifà a mano:** dopo `import_catalogo.py`, `arricchisci.py`, `importa_risultati.py` o
  `unisci_famiglie.py` va lanciato `py -3.15 deriva.py` (un minuto).
- **VPS:** oltre al codice servono la tabella e la vista nuove, quindi va caricato il database. Senza la vista il sito
  funziona come prima.

## 6. Slot completi (medio, dopo il passo 5)

**Oggi** (dopo il passo 2) ogni tipo ha una casella sola per il Ø: «16x16x16» vale come Ø16 e «20x16x20» non distingue
la derivazione.

**Cosa cambia:**
- **Più caselle:**
  - tee: tre caselle (Ø · Ø · Ø) più il tubo;
  - riduzione: Ø grande · Ø piccolo;
  - curva: Ø · angolo.
- **Un numero solo sul tee** propone il tee uguale (casella tratteggiata) e poi i ridotti.
- **Sul telefono** le caselle vanno sotto il campo.

**✅ Fatto il 2026-12-09.** Le caselle nel campo della pagina Categorie ora seguono uno «stampino» per le madri più
cercate (`_STAMPINI` in `web/server.py`); gli altri tipi hanno le caselle delle tendine, come dopo il passo 2.

| Madre | Caselle |
|---|---|
| Tee | misure (3 celle: Ø · Ø · Ø) · tubo |
| Riduzione, Manicotto | misure (2 celle) · tubo |
| Curva / Gomito | misura (1 cella) · angolo · tubo |
| Valvola a sfera | attacco · maschio/femmina |

**Com'era e com'è ora**, con frasi vere:
- **«tee 16»:** prima una casella «Ø 16» e basta. Ora «Ø 16 · (16) · (16)»: le due celle tratteggiate sono la
  proposta del tee uguale; un clic le riempie e la frase diventa «tee 16x16x16». Il menu della casella mostra prima i
  pezzi con il 16 (l'uguale, poi i ridotti), poi le altre misure, ognuna con quanti prodotti ci sono. La proposta non è
  un dato: resta una cella tratteggiata finché non la si sceglie.
- **«tee 20 16 20»:** prima una casella sola per il Ø, che non diceva quale uscita è la derivazione. Ora tre celle in
  quell'ordine (7 prodotti, Ø20 · Ø16 · Ø20) e l'altro ordine è un bottone «o 20 20 16». Con due numeri diversi («tee
  ridotto 20 16») vale «20 e 16 in qualunque posto»; con lo stesso numero («tee 16 16 16») tutte le uscite.
- **«manicotto 20»:** «Ø 20 · (20)», la proposta del manicotto uguale. **«riduzione 3/4 1/2»:** «Attacco 3/4" · 1/2"».
- **«curva fumi 80 90»:** due caselle, «Ø 80» e «Angolo 90°».
- **«tee»** da solo: le caselle vuote «? · ? · ?» e «Per che tubo?»; la prima è accesa con la sua domanda («Che
  misura?»). Il menu dà solo i valori che esistono, per esempio per il tubo: multistrato 13, rame 4, acciaio inox 4…
- **Casella piena cliccabile (P5):** il menu dice «cambia o togli»; scegliendo un valore la pagina riscrive solo le parole
  di quella casella («valvola a sfera 1/2 ff» → maschio/femmina → «valvola a sfera 1/2" maschio/femmina»: il 1/2 resta).
  «Togli» cancella le parole, «Salta questa domanda» spegne una casella vuota (si riaccende con «Torna a chiederlo»).
- **Il nome della casella è la lettura del tipo (P4):** «Ø», «Attacco», «DN», o «Misure» se la frase mescola mm e
  pollici; la casella vuota prende il nome da come scrivono la misura gli articoli del tipo.
- **Diametro o lunghezza (P1):** comanda la parola o l'unità scritta. «tubo scarico 110 lunghezza 250» = Ø110 e
  lunghezza 250 mm (2 articoli). Un numero da solo segue il tipo: «tubo scarico 250» nella scheda «Tubo per scarico» è la
  lunghezza (16 articoli), con il bottone «o Ø250»; «tubo multistrato 50» è il Ø50, con «o lunghezza 50».
- **Dati che mancano (P2):** una casella vuota si mostra solo se almeno metà degli articoli del tipo ha quel dato (nel
  tubo multistrato niente casella «lunghezza»: 148 su 188 non l'hanno). Con un filtro la scheda dice quanti restano fuori:
  «tee multistrato» → «119 articoli · 368 senza tubo».
- **Sul telefono** (o quando non ci stanno) le caselle vanno sotto il campo.

**Per tenere d'occhio le caselle:** il registro scrive l'evento «casella» (azione valore, proposta, togli, salta, altra) e
`rivedi_ricerche.py` elenca le caselle usate, le domande SALTATE (quella casella non serve per quella frase?) e le altre
letture scelte (un numero letto male: «o 16 bar»).

**Prove:**
- `prova_categorie.py` controlla anche le caselle (`"caselle"` in `prove_categorie.json`, una regex per casella scritta
  «Ø: 16 · (16) · (16)»): 18 su 18 giuste (11 frasi che c'erano e 7 nuove, fonte «passo6»);
- le 173 frasi di prima: **0 migliorate, 0 peggiorate** (il passo cambia le caselle, non le schede né i filtri). Con le 7
  nuove: tipo nelle prime 3 schede 142/160, misura letta giusta 85/93, pezzo giusto 18/18, parole trovate 94/105;
  campione di 2.000 prodotti uguale. File `proposte_ricerca/prove/categorie_2026-12-09_prima_passo6.json` e
  `…_dopo_passo6.json`;
- `prova_lettura.py` 183 su 183, `prova_ricerca.py` 60 su 60;
- nel browser (istanza di prova sulla porta 8011): caselle, celle tratteggiate, menu, togli / salta, telefono 375 px,
  indietro e avanti del browser.

**Da rivedere:**
- **«curva 90 90»** si legge come due misure uguali (Ø 90 x 90, regola del passo 2) e l'angolo si perde.
- **Effebi 12564280 e 12564281** hanno «diametro 1 mm» nei dati del catalogo: nel menu delle curve compare «Ø1».
- **«gomito 1/2 ff»:** le caselle sono quelle della prima scheda, «Gomito a muro / con placca di fissaggio»; la curva
  normale («Curva / gomito filettato») è terza. È l'ordine dei tipi: passo 7.
- **Lo stampino c'è per 5 madri.** Prima di farne altri, farlo usare a un idraulico (vedi l'idea qui sotto).

## 7. Pezzo normale prima, versione completa, e domande in cima (medio, dopo il passo 5)

**Oggi** (dopo il passo 3) l'ordine usa il nome più semplice, quante misure ha e in quante marche c'è.

**Cosa cambia:**
- **Ordine dei prodotti:**
  - prima la forma «uguale»;
  - poi quello che gli idraulici scelgono di più: tipi e articoli aperti, dal registro;
  - poi, se esistono, lo storico degli ordini o le richieste al banco.
- **Domande in cima:** nella pagina del tipo, 2-3 domande con pulsanti grandi («Per che tubo?», «Uguale o ridotto?»).

**Serve da te:** lo storico delle vendite o le richieste scritte degli idraulici (WhatsApp, mail). È la domanda dell'8/12
ancora aperta.

## 8. Per l'idraulico: vista pulita, «Non l'ho trovato», marca ricordata (piccolo-medio)

**Oggi:**
- Gli idraulici vedono anche la famiglia «Ambiguità» (5.104 articoli) e gli strumenti di lavoro.
- Ogni volta si riparte da zero: chi sceglie sempre Giacomini non se lo ritrova in alto.
- Chi non trova un pezzo non ha modo di dirlo.

**Cosa cambia:**
- **Due viste:** una di lavoro e una per l'idraulico.
- **Marche ricordate:** la pagina si ricorda le marche scelte, sul browser dell'idraulico, e le mette prima.
- **Bottone «Non l'ho trovato»:** chiede che cosa cercava e lo scrive nel registro. È poco lavoro: si può anticipare se
  gli idraulici usano già il sito.

## 9. Da decidere: vista per forme e foto per forma

**Vista per forme:** il PDF propone circa 250 «forme», con la giunzione come filtro. Le famiglie divise in tipi non
vanno buttate: la madre è la forma, il tipo è l'impianto o la giunzione. Basta una tabella tipo → (ambito, forma,
giunzione).

**Foto per forma:** una foto vale solo dentro la stessa pagina prodotto (regola delle foto). Per Raccorderie Metalliche,
catalog.racmet.com vieta i robot: le foto vanno chieste al produttore o scaricate da una persona.

La decisione è tua.

## A parte

- **Famiglie da dividere in tipi** (`proposte_tipi/STATO.md`): Staffa per unità esterna, Pinza / inserto per
  pressatrice, Chiave. Poi 34 famiglie grandi da guardare e le piccolissime da unire alla fine. Migliorano anche la
  pagina Categorie, perché ci sono meno schede mescolate.
- **Foto:** c'è un lavoro in corso non salvato in git (`importa_foto.py`, `prepara_pacchetto_foto.py`,
  `strumenti_foto/`).

## Sempre

- **Ogni settimana** `py -3.15 rivedi_ricerche.py`: le frasi senza risultati, riscritte o senza scelte danno sinonimi,
  nomi alternativi e nuove frasi per la prova del passo 1.
- **Dopo ogni passo:**
  - le prove: `prova_lettura.py`, `prova_ricerca.py`, `prova_raggiungibili.py` (se cambia la ricerca per nome) e
    `prova_categorie.py`;
  - se sono cambiati cataloghi, nomi o famiglie: `py -3.15 deriva.py` (strato derivato del passo 5);
  - riavviare il sito sulla porta 8001 e aggiornare la VPS (`deploy/aggiorna_vps.sh`);
  - aggiornare questo file e CLAUDE.md;
  - salvare in git quando lo chiedi tu.

## Problemi da risolvere

Elenco dei problemi notati strada facendo. Quando uno è risolto si segna ✅ con la data.

| # | Segnato il | Problema | Esempio | Idea di soluzione | Passo |
|---|---|---|---|---|---|
| P1 | 2026-12-09 | ✅ 2026-12-09 **Un numero può essere diametro o lunghezza** (segnalato da te). La pagina sceglie il diametro e non propone la lunghezza. Su 1.057 tipi, 48 hanno entrambi i dati e in 18 gli stessi numeri. | Tubo per scarico: 250. Canna fumaria: 50, 100, 180, 200. Multistrato: 50 e 75 (mm o metri) | Uno standard per tipo: l'unità scritta comanda; due numeri seguono l'ordine del tipo (scarico Ø x lunghezza, multistrato Ø x spessore); il numero ambiguo mostra «o lunghezza …» | 6 |
| P2 | 2026-12-09 | ✅ 2026-12-09 Un filtro su un dato che manca fa sparire gli articoli | Tubo multistrato: 148 su 188 senza lunghezza | Mostrare la casella solo se quasi tutti hanno il dato, o scrivere «148 senza lunghezza» | 5, 6 |
| P3 | 2026-12-09 | ✅ 2026-12-09 Le misure del tee ridotto sono salvate in due modi | «tee 20x16x20» non trova Effebi e Giacomini (dato: solo «20 mm») | Misure per uscita: ora 7 prodotti invece di 4 | 5 |
| P4 | 2026-12-09 | ✅ 2026-12-09 La casella nel campo dice «Ø» anche quando una scheda ha letto il numero come lunghezza | «tubo 50» nel corrugato inox (50 m) | Dire la lettura del tipo, non una sola per tutti | 6 |
| P5 | 2026-12-09 | ✅ 2026-12-09 Una casella piena non si può cliccare: per correggere si cancella il testo | | Menu: cambia, togli, salta | 6 |
| P6 | 2026-12-09 | Una risposta giusta della prova è troppo larga | «rubinetto a sfera 1/2» risulta giusta ma la valvola a sfera da 1/2" non compare | Correggere `prove_categorie.json` | 4 |

**Idea in prova (2026-12-09):** lo «stampino»: per ogni tipo caselle in ordine fisso, una accesa con la sua domanda, solo
i valori che esistono, clic per cambiare / togliere / saltare. Prima di farne 30, farne 5 e farli usare a un idraulico.
I primi 5 ci sono dal passo 6 (Tee, Riduzione, Manicotto, Curva / Gomito, Valvola a sfera): ora serve la prova con un
idraulico, e il registro dirà quali domande salta.

## Decisioni già prese (8/12)

- Il passo 4 non trasforma la pagina Categorie in una ricerca per nome: le schede restano tipi (regola prudente).
- La pressione non è mai una casella degli slot. Pressione, PN e temperatura valgono solo con l'unità scritta.
- I dati nuovi vanno in uno strato derivato: nessuna modifica ai moduli dei cataloghi, ai nomeV2 o ad `attributi.py`.
- Le regole del progetto valgono anche qui: niente valori inventati. Il tee 16x16x16 proposto per «tee 16» è una
  proposta della pagina, non un dato.

## Domande aperte per te

- Esistono lo storico degli ordini o le richieste scritte degli idraulici? Servono ai passi 1 e 7.
- Dov'è il file «Test ricerca catalogo - 220 casi.csv» del PDF?
- «rubinetto» da solo vuol dire valvola a sfera? E «jolly» che cosa vuol dire (prolunghe Lira Jolly, collettori
  Safety-Plus, valvola di sfogo aria)?
- Vista per forme (passo 9): sì o no?

## File di lavoro

`proposte_ricerca/bozze/` contiene gli script di prova dell'8/12, copiati dalla cartella temporanea della sessione. Dal
passo 1 la prova vera è `prova_categorie.py` (con `prove_categorie.json`); le bozze restano per le analisi a mano.

| File | Che cosa fa |
|---|---|
| `cat_vs_nome.py` | Rifà in Python la pagina Categorie e la confronta con la ricerca per nome. Opzione `--campione N`. |
| `famiglie.json` | La risposta di `/api/famiglie` dell'8/12. Per aggiornarla: `curl http://127.0.0.1:8001/api/famiglie`. |
| `punto2b.py` | Le 55 frasi con la regola prudente del passo 4. |
| `punto2c.py` | I casi «colla» e «rubinetto a sfera». |
| `frasi_cat.py` | Le schede che escono per una frase. |
| `tee16.py` | Chiama `/api/filtri_tipo` per tutti i tipi di una madre: `py -3.15 tee16.py "Tee" "16"`. |
| `assi_tipo.py` | Le tendine di ogni tipo. |
| `pagina_tipo.py` | I prodotti della pagina di un tipo. |
| `q.py` e `*.sql` | Lanciano le query di controllo. |
| `ricerche_pdf_64.txt` | Le 64 ricerche del PDF con i risultati del 7-8/12. |
