# -*- coding: utf-8 -*-
"""Dati di famiglia dal sito del produttore per il catalogo «Piana» (origine `sito`, fonte = indirizzo della pagina).

Sito: www.pianagozzano.it (Piana s.n.c. di Paolo Piana, Gozzano NO). Lette le 94 pagine HTML «catalogo_articoli.php?…
articolo=articoloNNNNita» con fonti/scrape_piana.py (pausa 0,7 s, nessun PDF: ogni articolo ha anche un PDF e c'e' il catalogo
«Catalogo_PIANA_2021.1_SITO.pdf», NON aperti). Ogni pagina ha dei riquadri «Art. 0070 C» + una riga di descrizione
(«Canotto con cartella in ottone cromato»): nessuna tabella di misure. I dati sono in piana_fonti_dati.py (generato da
fonti/genera_piana_dati.py).

Collegamento codice -> Art.: il codice fornitore comincia con il numero d'articolo senza spazi (0070C2620CR = Art. 0070 C,
0160SB400CR = Art. 0160 S B, 0093FF44150 = Art. 0093FF, 2071TB00CR = Art. 2071 TB). Si prende la chiave PIU' LUNGA con cui
comincia il codice e dopo la quale nel codice viene una CIFRA (0350S40ECR non e' l'Art. 0350: «S» non e' sul sito; 0093FFG…
«con guarnizione» non e' l'Art. 0093FF). Se un Art. compare in piu' pagine (raccorderia gialla / cromata, 0500 sottolavabo e
per cassetta WC) vale solo cio' che dicono tutte le righe. Le varianti «SB» (giallo sabbiato) e «NI» (nichelato) del sito
si usano per i codici che finiscono con SB / NI.

Che cosa si prende (riletto due volte sulle righe del sito):
  * materiale dell'ARTICOLO: «in ottone», «in rame», «di rame», «in acciaio inox», «in PVC», «in ABS», «in alluminio», «in
    gomma» nella prima parte della riga (prima di «(» e di « - »); NON se viene dopo «con riduzione…» / «con filtro…» (e' il
    materiale della riduzione: «Aeratore cromato con riduzione filetto GAS femmina in ottone») ne' i materiali tra parentesi
    (rosone scorrevole in acciaio inox / ottone cromato, tubetti in rame dei raccordi per scaldacqua: sono parti);
  * flessibili: «treccia acciaio inox AISI 304» -> materiale «acciaio inox, treccia AISI 304» (il catalogo dice «Inox»);
  * Art. 0906 «Raccordo per scaldacqua a gas» -> fluidi «gas»;
  * Art. 0630 «Rosone tondo diametro esterno 58 mm» -> diametro «58 mm (esterno)»; Art. 0622 «Rosone diametro 70» -> 70 mm.
Non usati: diametri esterni dei rosoni giganti (0657 110 mm, 0658 105 mm: il catalogo scrive il Ø del foro, Ø26/Ø28…),
inclinazioni 60°/65°/90° delle curvette e uscite (nessun attributo «angolo»), chiusura a sfera/vitone (gia' nel nome),
«per gas metano o G.P.L.» dei portagomma 0430-0437 (non nel catalogo), dati dei PDF.
Contraddizioni catalogo/sito: vedi CONTRADDIZIONI (nessun valore inserito, frase di ambiguita').
"""
import re

from ..comuni import F
from .piana_fonti_dati import ART

MATERIALI = [(r"\btreccia acciaio inox aisi 304\b", "acciaio inox, treccia AISI 304"), (r"\b(?:in|di) (?:tubo di )?rame\b", "rame"),
             (r"\b(?:in )?ottone\b", "ottone"), (r"\bin acciaio inox\b", "acciaio inox"), (r"\bin pvc\b", "PVC"),
             (r"\bin abs\b", "ABS"), (r"\bin alluminio\b", "alluminio"), (r"\bin gomma\b", "gomma")]
# nomi diversi tra catalogo e sito (stesso Art.): frase di ambiguita', nessun dato del sito
NOMI_DIVERSI = {
    "0526B": "Il sito chiama l'Art. 0526 B «Rubinetto maschio per cassetta WC prolungato pesante», il catalogo lo mette nei "
             "rubinetti sottolavabo («Rubinetto S/filtro Mm 70 … Cal.bassa»): lasciato il nome del catalogo, nessun dato del sito",
    "0527B": "Il sito chiama l'Art. 0527 B «Rubinetto maschio per cassetta WC prolungato pesante», il catalogo lo mette nei "
             "rubinetti sottolavabo («Rubinetto S/filtro Mm 100 … Cal.bassa»): lasciato il nome del catalogo, nessun dato del sito",
    "0645": "Il sito chiama l'Art. 0645 «Borchia per scarico acqua», il catalogo «Rosone foro Ø… per scarico acqua»: lasciato il "
            "nome del catalogo",
}


def _chiave(cod):
    c = cod.upper()
    best = None
    for k in ART:
        if c.startswith(k) and len(c) > len(k) and c[len(k)].isdigit() and (best is None or len(k) > len(best)):
            best = k
    return best


def _materiale(testo):
    t = testo.lower()
    t = re.split(r"\(| - ", t)[0]
    t = re.split(r"\bcon (?:riduzione|filtro)\b", t)[0]
    for rx, v in MATERIALI:
        if re.search(rx, t):
            return v
    return None


def integra(cod, nome, at, amb):
    k = _chiave(cod)
    if not k:
        return nome, at
    if k in NOMI_DIVERSI:
        amb.append(NOMI_DIVERSI[k])
        if k != "0645":
            return nome, at
    righe = ART[k]
    fin = cod[-2:].upper()
    scelte = [r for r in righe if r[2] == fin] or [r for r in righe if not r[2]] or righe
    url = scelte[0][1]
    mats = {_materiale(r[0]) for r in scelte}
    if len(mats) == 1 and None not in mats:
        mat = mats.pop()
        vecchio = at.get("materiale", {}).get("valore")
        if vecchio is None:
            at["materiale"] = F(mat, "sito", fonte=url)
        elif vecchio == "acciaio inox" and mat.startswith("acciaio inox"):
            at["materiale"] = F(mat, "sito", fonte=url)
        elif vecchio in ("NBR", "EPDM") and mat == "gomma":
            pass                                   # NBR/EPDM sono gomme: il catalogo e' piu' preciso
        elif vecchio != mat:
            del at["materiale"]
            amb.append("Materiale: il catalogo dice «%s», il sito (Art. %s) «%s»: nessun materiale inserito" % (vecchio, k, mat))
    if k == "0906":
        at["fluidi"] = F("gas", "sito", fonte=url)
    if k == "0630" and "diametro" not in at:
        at["diametro"] = F("58 mm (esterno)", "sito", 58.0, "mm", url)
    if k == "0622" and "diametro" not in at:
        at["diametro"] = F("70 mm", "sito", 70.0, "mm", url)
    return nome, at
