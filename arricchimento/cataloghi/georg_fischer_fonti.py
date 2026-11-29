# -*- coding: utf-8 -*-
"""Dati di famiglia di Georg Fischer (+GF+) letti su pagine HTML (origine `sito` = gfps.com, `web` = scheda di terzi), letti il
2026-11-23, nessun PDF aperto; ogni frase usata e' stata riletta una seconda volta con un'altra domanda (citazione letterale).

Il codice fornitore (770FFFTSS) e' il numero d'articolo +GF+ (le pagine prodotto gfps.com hanno /770130105.html), ma le pagine
del singolo codice e gli elenchi di figura caricano i dati con JavaScript: nel testo c'e' solo il menu. Quindi niente dati per
codice: solo la pagina di sistema.

Letto e usato:
  gfps.com, pagina «Raccordi in ghisa malleabile» (vale per TUTTI i raccordi in ghisa malleabile, quindi solo per gli articoli
  con materiale «ghisa» scritto nella descrizione; non per quelli in acciaio, che la pagina non tratta):
    «progettati secondo la norma EN 10242 e sono disponibili nell'esecuzione zincata a caldo e colore nero» -> normativa EN 10242
    «La filettatura è conforme alla norma EN 10226-1»                                                         -> filettatura
  uponor.com, scheda «GF malleable fittings 340 union taper seat galvanized» (rivenditore, origine `web`; vale per la figura 340
  zincata, l'unica scheda di figura che si e' letta: le pagine 341 e 331 rimandano all'elenco generico):
    «Max. pressure 25 bar up to 120 degrees» e «Max. 20bar at 300 degrees» -> pressione 25 bar, temperatura max 300 °C
Letto e NON usato:
  «ghisa malleabile a cuore bianco» / «EN-GJMW-400-5» (Uponor): il materiale resta «ghisa» come scritto nella descrizione.
  «zinco ad alta purezza idoneo per acqua potabile»: riguarda lo zinco della zincatura, non dice che il raccordo e' per acqua
  potabile -> nessun attributo di compatibilita'/fluidi. Applicazioni della scheda Uponor 340 (gas combustibili, vapore, aria
  compressa, sprinkler…): elenco del rivenditore per il sistema, non usato. Figura 340 nera: scheda non letta.
"""
from ..comuni import F

U_SISTEMA = "https://www.gfps.com/it-ch/products-solutions/systems/malleable-cast-iron-fittings.html"
U_340_ZINCATO = ("https://www.uponor.com/en-gb/catalogue/multipurpose-applications/piping-systems/malleable-cast-iron-fittings/"
                 "malleable-fittings/gf-malleable-fittings-340-union-taper-seat-galvanized")


def integra(cod, at):
    if at.get("materiale", {}).get("valore") == "ghisa":
        at.setdefault("normativa", F("EN 10242", "sito", fonte=U_SISTEMA))
        at.setdefault("filettatura", F("EN 10226-1", "sito", fonte=U_SISTEMA))
        if at.get("tipo_base", {}).get("valore") == "figura 340" and at.get("finitura", {}).get("valore") == "zincato":
            at.setdefault("pressione", F("25 bar (fino a 120 °C; 20 bar a 300 °C)", "web", 25.0, "bar", U_340_ZINCATO))
            at.setdefault("temperatura", F("max 300 °C", "web", 300.0, "°C", U_340_ZINCATO))
    return at
