# -*- coding: utf-8 -*-
"""Famiglie MADRE divise in TIPI (dal 2026-11-26; metodo in CLAUDE.md, «Famiglie divise in tipi»).

Una famiglia troppo grande e mescolata («Curva / Gomito»: 2.809 articoli di 20 cataloghi) diventa una famiglia MADRE con i
suoi TIPI: la madre non ha piu' articoli suoi, i tipi sono famiglie normali (tabella famiglia, esportazione, importazione come
prima) con la colonna famiglia.madre. La pagina web raggruppa i tipi nella scheda della madre.

Ogni madre e' un oggetto (o un modulo) con:
  MADRE = "Curva / Gomito"
  TIPI  = [...]                                  # i nomi dei tipi, in ordine
  dividi(art) -> (tipo, incerto, (altri tipi))   # art = {catalogo, linea, serie, nomev1, nomev2, attr: {chiave: valore}}
I raccordi usano la classe Madre di raccordi.py (regole comuni: impianto, giunzione, indecisi). unisci_famiglie.py chiama
dividi() per ogni articolo che famiglie_comuni.classifica() mette nella madre (anche come ANCHE) e per quelli che sono gia'
nella madre senza una regola. Indecisi = in TUTTI i tipi possibili (il primo principale, gli altri ANCHE), in giallo.
«altri tipi» (e il tipo stesso) puo' essere anche una famiglia che non e' un tipo della madre (es. «Portagomma»).
"""
from . import (curva_gomito, raccordi_madri, valvola_sfera, tubo, collare_fissaggio, guarnizione, collettore, flessibile,
               placca_wc, sifone, sedile_wc, collare_derivazione, rosone, tubo_isolante, manometro,
               termometro, cassetta_wc, fissaggi, prolunga, canotto, piletta, vitone, giunto, aeratore,
               portagomma, rubinetto_arresto, defangatore)

MODULI = [curva_gomito] + raccordi_madri.MADRI + [valvola_sfera, tubo, collare_fissaggio, guarnizione, collettore, flessibile,
                                                 placca_wc, sifone, sedile_wc, collare_derivazione, rosone, tubo_isolante,
                                                 manometro, termometro] + cassetta_wc.MADRI + fissaggi.MADRI + [prolunga, canotto, piletta, vitone, giunto, aeratore,
                                                                                           portagomma, rubinetto_arresto, defangatore]
DIVISE = {m.MADRE: m for m in MODULI}                           # madre -> modulo / oggetto
MADRE_DI = {t: m.MADRE for m in MODULI for t in m.TIPI}         # tipo -> madre
TIPI = [t for m in MODULI for t in m.TIPI]
CHIAVI = ("tipo_raccordo", "materiale", "tipo_base", "fluidi", "vie", "compatibilita")  # attributi che dividi() guarda


def dividi(madre, art, _giro=0):
    """-> (tipo, incerto, (altri tipi)) se la madre e' divisa in tipi, altrimenti None.
    Se il tipo (o un «anche») che la madre restituisce e' a sua volta una MADRE divisa (un falso amico mandato in una famiglia
    che poi e' stata divisa: la madre «Tubo» manda i flessibili Geberit in «Flessibile», divisa il 2026-11-27), si divide
    anche quella; prima restavano nella madre, che non ha piu' articoli suoi."""
    m = DIVISE.get(madre)
    if not m:
        return None
    tipo, incerto, anche = m.dividi(art)
    if _giro < 3 and tipo in DIVISE and tipo != madre:
        t2, i2, a2 = dividi(tipo, art, _giro + 1)
        tipo, incerto, anche = t2, incerto or i2, tuple(anche) + tuple(a2)
    altri = []
    for x in anche:
        if _giro < 3 and x in DIVISE and x != madre:
            d = dividi(x, art, _giro + 1)
            altri += [d[0]] + list(d[2])
        else:
            altri.append(x)
    return tipo, incerto, tuple(dict.fromkeys(x for x in altri if x != tipo))
