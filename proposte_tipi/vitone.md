# Vitone divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/vitone.py`. L'elenco articolo per articolo è in `vitone_articoli.csv` (uscita di
`prova_tipi.py "Vitone"`).

Prima c'era un solo tipo con 181 articoli di 6 cataloghi: Giuseppe Tirinnanzi 136, Caleffi 21, Aquatechnik 12,
Giacomini 8, Effebi 2, Ercos - Ponsi 2.

Restano nelle loro famiglie: «Prolunga per vitone», chiavi per vitoni, maniglie e manopole per vitoni, guarnizioni per
vitoni, rubinetti sottolavabo / di arresto «a vitone», il modulo di ritorno Giacomini con vitone.

## Fonti

* ETIM: il vitone è una parte di ricambio della rubinetteria e delle valvole, senza classi per uso.
* Capitoli dei cataloghi: Tirinnanzi «Articoli tecnici e ricambi per rubinetti» (vitoni ceramici e tradizionali, passi
  rapidi, incasso); Caleffi «Valvole e accessori corpi scaldanti», «Collettori di distribuzione», «Valvole di zona»;
  Giacomini «Componenti per radiatori / Accessori e ricambi» e vitoni per collettori R553; Aquatechnik vitoni dei
  rubinetti Safety-Plus e Fusio-Technik; Effebi «Ricambi / Ottone incasso».

## Tipi

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Vitone ceramico per rubinetteria | 45 | 0 | «ceramico» (90° / 180°, destro / sinistro) |
| Vitone per rubinetteria (a guarnizione / non scritto) | 61 | 4 | vitoni con broccia / filetto, «tipo Ponsi / Mamoli / Bandini», valvoline esagonali, Ercos «mov. a guarnizione» |
| Vitone per rubinetto da incasso / di arresto | 23 | 0 | «incasso», Effebi Incas, Aquatechnik Safety-Plus / Fusio-Technik, Giacomini H173 |
| Vitone per passo rapido (flussometro WC) | 24 | 0 | «passo rapido», «per flussostati» |
| Vitone per valvole di radiatori e d'impianto | 15 | 0 | «termostatizzabili», «radiatore», «preregolazione», «dinamiche», «monotubo», bilanciamento 7008, valvole di zona 676-678, Serie «corpi scaldanti» |
| Vitone per collettori | 13 | 0 | «collettore», «flussometro», Plurimod, High / Low Flow, Serie «Collettori di distribuzione» |

## Scelte fatte

* Per il PRODOTTO a cui va il vitone, come i capitoli dei cataloghi.
* Nella rubinetteria sanitaria il vitone CERAMICO, quando è scritto, ha un tipo suo (è quello che chiede chi cerca); gli
  altri vanno in «a guarnizione / non scritto»: il catalogo non dice che non sono ceramici (regola 1: niente tipo
  dedotto). Broccia, filetto, asta, destro / sinistro, marca del rubinetto restano filtri.
* Il «Vitone passo rapido incasso» va nei passi rapidi, non nell'incasso.
* Assortimenti Tirinnanzi («Cassetta vitoni 15 pezzi», «Kit vitone universale»): rubinetteria in giallo, ANCHE ceramico.
* Tolto `INCERTO` dalle regole di `famiglie_comuni.py` per il kit 3872 Caleffi e il kit stelo Incas Effebi (erano gialli
  solo perché la famiglia era unica).
* `web/categorie.py`: i tipi dei radiatori e dei collettori anche in «Riscaldamento e centrale termica».

## Da rivedere (gialli)

* Tirinnanzi «Vitone per miscelatori scaldabagno istantaneo» e «Vitone Ø1/2" rubinetto artistico» (Serie gas):
  rubinetteria in giallo.
* Assortimenti Tirinnanzi (2).
