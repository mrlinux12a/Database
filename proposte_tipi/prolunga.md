# Prolunga divisa in tipi (2026-12-07, applicata)

Modulo: `arricchimento/tipi/prolunga.py`. L'elenco articolo per articolo è in `prolunga_articoli.csv` (uscita di
`prova_tipi.py "Prolunga"`).

Prima c'era un solo tipo con 244 articoli di 10 cataloghi: Effebi 128, Piana 44, Giuseppe Tirinnanzi 41, Raccorderie
Metalliche 16, Tecnogas 7, Giacomini 4, Aquatechnik 1, Caleffi 1, Geberit 1, Tece 1.

Le prolunghe che sono un altro prodotto stavano già nelle loro famiglie e restano lì: «Prolunga per scarico» (Geberit,
Ghidini, Tirinnanzi, Lira), «Prolunga per vitone», «Prolunga stelo / leva per valvola» (Effebi), «Prolunga per miscelatore
da incasso» (Ercos), «Prolunga per galleggiante» (Bampi), «Prolunga telescopica» (Air Control), le prolunghe di leve,
pozzetti, canaline doccia, telecamere, moduli per collettore.

## Fonti

* ETIM: le prolunghe filettate sono raccordi filettati con 2 attacchi (EC003024 «Fitting with 2 connections»); la forma
  «prolunga» è una caratteristica, come materiale e misura.
* Capitoli dei cataloghi (Linea / Serie del CSV):
  * Effebi «Raccordi ottone e bronzo / Tof Link» (B3242A, 528, 529, 530).
  * Piana «Raccorderia gialla», «Raccorderia cromata», e a parte «Canotti - rosoni - retrogruppi / Prolunghe retrogruppo
    ed eccentrici».
  * Raccorderie Metalliche «Raccordi a saldare e filettati in inox» (articolo 529).
  * Giacomini «Valvole / componenti per radiatori / Accessori e ricambi» (R176P «con dado prigioniero»).
  * Caleffi «Valvole e accessori corpi scaldanti» (serie 936, «Prolunga collegamento raccordo 933»).
  * Tecnogas «Condizionamento / Raccorderia» e «Attrezzature vuoto / carico» (SAE, tubo in rame ODS).

## Tipi

| Tipo | Articoli | Gialli | Riconosciuto da |
|---|---:|---:|---|
| Prolunga filettata (maschio / femmina) | 218 | 5 | pollici, «maschio / femmina», Tof Link, articolo RM, Safety-Plus |
| Prolunga per retrogruppo / gruppo da incasso | 10 | 0 | «retrogruppo», «per gruppi», «forata / non forata / senza foro», «dado girevole», «presa laterale» |
| Prolunga per valvole e raccordi di radiatori | 5 | 0 | «dado prigioniero» (Giacomini R176P), Caleffi 936; Linee dei corpi scaldanti / radiatori |
| Prolunga per impianti frigoriferi (SAE) | 6 | 0 | «SAE», «ODS», Tecnogas condizionamento |
| Prolunga (da precisare) | 1 | 1 | TECElogo «Espansione prolunga sotto traccia» |

Mandati nelle famiglie che c'erano:

| Famiglia | Articoli | Perché |
|---|---:|---|
| Prolunga per scarico | 3 | Geberit 57114516 (compatibilità del sito «Sifoni a incasso per apparecchi»); Tirinnanzi «Prolunga da 32 x 250 mm» (Serie «Canotti e curve in ottone cromato»); Tirinnanzi «con attacco per scarico lavatrice» (anche in «Raccordo per lavatrice e lavastoviglie») |
| Accessorio per idropulitrice | 1 | Tecnogas «Prolunga per idropulitrici Jet Pack» (con gli ugelli e la pistola Jet Pack) |

## Scelte fatte

* «Ridotta», «pesante», bronzo / ottone / inox, cromato / giallo / grezzo restano filtri: sono la stessa prolunga filettata
  (ETIM: caratteristiche). Un tipo «ridotta» avrebbe diviso le stesse Serie Effebi e Piana.
* Retrogruppo: prolunghe e distanziatori per i gruppi da incasso, scritti come tali; sicuri nel loro tipo, senza ANCHE
  nel filettato (sono filettati tutti, il tipo dice a che cosa servono).
* Tolto il giallo (INCERTO) alle regole di `famiglie_comuni.py` di «Coppia di retrogruppo / Distanziatore», «Raccordo
  prolunga», «Prolunga tubo ODS», «Prolunga 1"» (Geberit): erano gialli solo perché la famiglia era unica; il giallo lo
  decide ora `dividi()`.
* `web/categorie.py`: il tipo dei radiatori anche in «Riscaldamento e centrale termica» (come Tappo / Nipplo per
  radiatore); il tipo SAE è già anche in «Climatizzazione e refrigerazione».

## Da rivedere (gialli)

* Tirinnanzi «Distanziatore Ø1/2" x 6 / 8 / 10 cromato», «Distanziatore Ø1/2"x4"» (4): prolunghe corte filettate?
  Il catalogo non dice maschio / femmina né l'uso.
* Tirinnanzi 12686990 «Prolunga rame cromato da Ø3/8" x 10x300» (Serie «Squadrette e rubinetti sottolavabo»): forse un
  tubetto in rame da 10 mm con attacco 3/8"; anche in «Tubetto di collegamento».
* Tece 12573005 «Espansione prolunga sotto traccia, lunghezza 23 mm» (TECElogo): non è scritto che cosa prolunga.
