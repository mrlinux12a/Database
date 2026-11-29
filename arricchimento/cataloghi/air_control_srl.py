# -*- coding: utf-8 -*-
"""Catalogo "Air Control SRL": regole di lettura delle descrizioni (parse.py), schede del sito del produttore (sito.py)
e dati di terzi trovati sul web (web.py).  E' il catalogo di riferimento: guardalo per vedere come si fa."""
from .. import parse, web


def prepara(righe):
    parse.registra_codici([cod for cod, _ in righe])


def _analizza_base(cod, descr):
    nome, at = parse.analizza(cod, descr)
    return web.integra(cod, descr, nome, at)


# --- ambiguita' tra nome e attributi (2026-11-23): l'articolo va anche nella famiglia «Ambiguità» (arricchimento/ambiguita.py)
from .. import ambiguita as _amb  # noqa: E402

AMBIGUE = {}
AMBIGUI = [
    (r"\bM-m\b", "«M-m»: sigla che puo' voler dire due cose (non e' maschio-maschio come nei raccordi): lasciata nel nome"),
    (r"\b(L\d{3,4}(?:\s?-\s?L\d{2,4})?)\b", "«%s» senza unita' (lunghezze del plenum?): nessun attributo, lasciato nel nome"),
    (r"\b(UDE \d+ [VH])\b", "«%s»: V/H = verticale/orizzontale, non volt: fa parte del modello del deumidificatore"),
    (r"(\d+/\d+ mm)", "«%s» della griglia: due diametri (quale e' il foro?): nessun diametro, lasciato nel nome"),
]


def analizza(cod, descr):
    nome, at = _analizza_base(cod, descr)
    _amb.registra(AMBIGUE, cod, nome, at, AMBIGUI)
    return nome, at
