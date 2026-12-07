# -*- coding: utf-8 -*-
"""Prova della LETTURA della frase di chi cerca (web/motore.py), senza database: per ogni modo di scrivere una misura o
una sigla, quali gettoni deve dare. Dura un secondo: si lancia dopo ogni modifica a motore.py.

  py -3.15 prova_lettura.py            tutte le prove; stampa solo quelle che non vanno (uscita 1 se ce ne sono)
  py -3.15 prova_lettura.py -v         stampa anche come e' stata letta ogni frase

Ogni prova: (frase, gettoni attesi, parole attese). I gettoni sono quelli di motore.misure (p:1/2 = 1/2", d:20 = Ø20,
dn:20, sx:ff = femmina/femmina, g:90 = 90°, bar:3 ...): ognuno deve essere tra le alternative (qualita' 1) di una
condizione. «parole» = le parole che restano da cercare come testo (radici): None = non si controlla.
Le frasi sono scritte come le scriverebbe un idraulico: aggiungere qui ogni modo nuovo sentito davvero.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "web"))
import motore  # noqa: E402

PROVE = [
    # ---- mezzo pollice in tutti i modi -----------------------------------------------------------------------------
    ("valvola a sfera 1/2", ["p:1/2"], ["valvol", "sfer"]),
    ('valvola a sfera 1/2"', ["p:1/2"], None),
    ("valvola a sfera 1/2''", ["p:1/2"], None),
    ("valvola a sfera 1/2’’", ["p:1/2"], None),
    ("valvola a sfera 1/2”", ["p:1/2"], None),
    ("valvola a sfera 1/2'", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera ½", ["p:1/2"], None),
    ("valvola a sfera 1/2 pollice", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 pollici", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 di pollice", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 poll", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 poll.", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2pol", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 pp", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2pp", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 1/2 inch", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera mezzo pollice", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera un mezzo", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera da mezzo", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera mezzo", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola a sfera 0,5 pollici", ["p:1/2"], None),
    ('valvola a sfera 0.5"', ["p:1/2"], None),
    ("valvola a sfera 0,5 pp", ["p:1/2"], None),
    ("valvola a sfera G1/2", ["p:1/2"], None),
    ("valvola a sfera g 1/2", ["p:1/2"], None),
    ("valvola a sfera Rp 1/2", ["p:1/2"], None),
    ("valvola a sfera dn 1/2", ["p:1/2"], ["valvol", "sfer"]),
    ("valvola sfera 1/2 pollice", ["p:1/2"], ["valvol", "sfer"]),        # frase vera dell'utente (2026-11-30)
    # ---- tre quarti, un quarto, ottavi -------------------------------------------------------------------------------
    ("valvola tre quarti", ["p:3/4"], ["valvol"]),
    ("valvola trequarti", ["p:3/4"], ["valvol"]),
    ("valvola 3 quarti", ["p:3/4"], ["valvol"]),
    ("valvola tre quarti di pollice", ["p:3/4"], ["valvol"]),
    ("valvola 0,75 pollici", ["p:3/4"], None),
    ("valvola 3/4 poll", ["p:3/4"], ["valvol"]),
    ("raccordo un quarto", ["p:1/4"], ["raccord"]),
    ("raccordo 1/4''", ["p:1/4"], None),
    ("raccordo tre ottavi", ["p:3/8"], ["raccord"]),
    ("raccordo treottavi", ["p:3/8"], ["raccord"]),
    ("raccordo 3/8 pp", ["p:3/8"], ["raccord"]),
    # ---- pollici interi -----------------------------------------------------------------------------------------------
    ("valvola un pollice", ["p:1"], ["valvol"]),
    ("valvola 1 pollice", ["p:1"], ["valvol"]),
    ('valvola 1"', ["p:1"], ["valvol"]),
    ("valvola 1''", ["p:1"], ["valvol"]),
    ("valvola 1 poll", ["p:1"], ["valvol"]),
    ("valvola 1pp", ["p:1"], ["valvol"]),
    ("valvola pollice", ["p:1"], ["valvol"]),
    ("valvola due pollici", ["p:2"], ["valvol"]),
    ("valvola 2 pollici", ["p:2"], ["valvol"]),
    ("valvola 2''", ["p:2"], ["valvol"]),
    ("cartuccia 10 pollici", ["p:10"], ["cartucc"]),
    ('cartuccia 20"', ["p:20"], ["cartucc"]),
    # ---- pollice e qualcosa ------------------------------------------------------------------------------------------
    ("valvola 1 1/4", ["p:1.1/4"], ["valvol"]),
    ("valvola 1.1/4", ["p:1.1/4"], ["valvol"]),
    ("valvola 1-1/4", ["p:1.1/4"], ["valvol"]),
    ('valvola 1"1/4', ["p:1.1/4"], ["valvol"]),
    ("valvola 11/4", ["p:1.1/4"], ["valvol"]),
    ("valvola 1 e 1/4", ["p:1.1/4"], ["valvol"]),
    ("valvola 1 1/4poll", ["p:1.1/4"], ["valvol"]),                    # come scrive RS Components
    ("valvola 1 1-4''", ["p:1.1/4"], ["valvol"]),
    ("valvola pollice e un quarto", ["p:1.1/4"], ["valvol"]),
    ("valvola pollice e quarto", ["p:1.1/4"], ["valvol"]),
    ("valvola uno e un quarto", ["p:1.1/4"], ["valvol"]),
    ("valvola 5/4", ["p:1.1/4"], ["valvol"]),
    ('valvola 5/4"', ["p:1.1/4"], ["valvol"]),
    ("valvola cinque quarti", ["p:1.1/4"], ["valvol"]),
    ('valvola 1,25"', ["p:1.1/4"], ["valvol"]),
    ("valvola 1 1/2", ["p:1.1/2"], ["valvol"]),
    ("valvola 11/2", ["p:1.1/2"], ["valvol"]),
    ("valvola pollice e mezzo", ["p:1.1/2"], ["valvol"]),
    ("valvola un pollice e mezzo", ["p:1.1/2"], ["valvol"]),
    ("valvola 1 pollice e mezzo", ["p:1.1/2"], ["valvol"]),
    ('valvola 1" e mezzo', ["p:1.1/2"], ["valvol"]),
    ("valvola 1 pollice e 1/2", ["p:1.1/2"], ["valvol"]),
    ("valvola uno e mezzo", ["p:1.1/2"], ["valvol"]),
    ("valvola 6/4", ["p:1.1/2"], ["valvol"]),
    ("valvola sei quarti", ["p:1.1/2"], ["valvol"]),
    ("valvola 1,5 pollici", ["p:1.1/2"], ["valvol"]),
    ("valvola 2 1/2", ["p:2.1/2"], ["valvol"]),
    ('valvola 2"1/2', ["p:2.1/2"], ["valvol"]),
    ("valvola due e mezzo", ["p:2.1/2"], ["valvol"]),
    ("valvola due pollici e mezzo", ["p:2.1/2"], ["valvol"]),
    ("valvola otto quarti", ["p:2"], ["valvol"]),
    # ---- due misure ---------------------------------------------------------------------------------------------------
    ("riduzione 3/4x1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione 3/4 x 1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione 3/4-1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione 3/4 1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione da 3/4 a 1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione 3/4 per 1/2", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione tre quarti mezzo", ["p:3/4", "p:1/2"], ["riduzion"]),
    ("riduzione 1x3/4", ["p:1", "p:3/4"], ["riduzion"]),
    ("riduzione 3/4x1", ["p:3/4", "p:1"], ["riduzion"]),
    ("tee ridotto 1x3/4x1", ["p:1", "p:3/4"], ["tee", "ridott"]),
    ("valvola 3/4 e 1/2", ["p:3/4", "p:1/2"], None),                    # non 4"1/2
    ("raccordo pressare 16x1/2", ["p:1/2"], ["raccord", "pressar", "n:16"]),
    ("flessibile m10x1/2", ["m:10", "p:1/2"], ["flessibil"]),
    ('flessibile M10x1/2"F', ["m:10", "p:1/2", "sx:f"], ["flessibil"]),
    # ---- maschio / femmina --------------------------------------------------------------------------------------------
    ("valvola 3/4 ff", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 f/f", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 f-f", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 fxf", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 f.f.", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola fxf 3/4", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 femmina femmina", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 doppia femmina", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 mf", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 m/f", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 m-f", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 mxf", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 m x f", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 maschio femmina", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 maschio-femmina", ["p:3/4", "sx:mf"], ["valvol"]),
    # con lo spazio e una lettera sola (registro, 2026-12-07: «valvola a sfera mezzo pollice mascio f» trovava meno di «mf»)
    ("valvola 3/4 m f", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 maschio f", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 m femmina", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 f maschio", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola 3/4 maschio x femmina", ["p:3/4", "sx:mf"], ["valvol"]),
    ("valvola a sfera mezzo pollice m f", ["p:1/2", "sx:mf"], ["valvol", "sfer"]),
    ("valvola a sfera mezzo pollice maschio f", ["p:1/2", "sx:mf"], ["valvol", "sfer"]),
    ("valvola a sfera mezzo pollice f f", ["p:1/2", "sx:ff"], ["valvol", "sfer"]),
    ("nipplo mezzo pollice m m", ["p:1/2", "sx:mm"], ["nippl"]),
    ("valvola maschio filettata 1/2", ["p:1/2", "sx:m"], ["valvol", "filettat"]),
    ("nipplo 1/2 mm", ["p:1/2", "sx:mm"], ["nippl"]),
    ("nipplo 1/2 m/m", ["p:1/2", "sx:mm"], ["nippl"]),
    ("nipplo 1/2 mxm", ["p:1/2", "sx:mm"], ["nippl"]),
    ("nipplo bimaschio 1/2", ["p:1/2", "sx:mm"], ["nippl"]),
    ("nipplo doppio maschio 1/2", ["p:1/2", "sx:mm"], ["nippl"]),
    ("manicotto 1/2 f", ["p:1/2", "sx:f"], ["manicott"]),
    ("manicotto 1/2f", ["p:1/2", "sx:f"], ["manicott"]),
    ("manicotto 1/2 fem", ["p:1/2", "sx:f"], ["manicott"]),
    ("manicotto 1/2 femm.", ["p:1/2", "sx:f"], ["manicott"]),
    ("manicotto 1/2 femmina", ["p:1/2", "sx:f"], ["manicott"]),
    ("nipplo 1/2 masc", ["p:1/2", "sx:m"], ["nippl"]),
    ("nipplo 1/2 m", ["p:1/2", "sx:m"], ["nippl"]),
    # ---- diametri, DN, PN, filetti metrici -----------------------------------------------------------------------------
    ("tubo multistrato Ø20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato d20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato diametro 20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato diametro esterno 20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato Ø est. 20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato fi 20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato fi20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato φ20", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato 20 mm", ["d:20"], ["tub", "multistrat"]),
    ("tubo multistrato 16x2", [], ["tub", "multistrat", "n:16", "n:2"]),
    ("tubo multistrato sedici per due", [], ["tub", "multistrat", "n:16", "n:2"]),
    ("valvola dn20", ["dn:20"], ["valvol"]),
    ("valvola DN 20", ["dn:20"], ["valvol"]),
    ("flangia pn16", ["pn:16"], ["flang"]),
    ("barra filettata m8", ["m:8"], ["barr", "filettat"]),
    # ---- altre grandezze --------------------------------------------------------------------------------------------
    ("curva 90°", ["g:90"], ["curv"]),
    ("curva 90 gradi", ["g:90"], ["curv"]),
    ("curva novanta gradi", ["g:90"], ["curv"]),
    ("curva a novanta", [], ["curv", "n:90"]),
    ("valvola di sicurezza 3 bar", ["bar:3"], None),
    ("valvola di sicurezza 3bar", ["bar:3"], None),
    ("valvola 16 atm", ["bar:16"], ["valvol"]),
    ("valvola a tre vie", ["vie:3"], ["valvol"]),
    ("valvola 3 vie", ["vie:3"], ["valvol"]),
    ("vaso espansione 8 litri", ["l:8"], None),
    ("vaso espansione 24 lt", ["l:24"], None),
    ("flessibile 30 cm", ["mm:300"], ["flessibil"]),
    ("tubo mezzo metro", ["mm:500"], ["tub"]),
    ("tubo un metro e mezzo", ["mm:1500"], ["tub"]),
    ("tubo 2 metri e mezzo", ["mm:2500"], ["tub"]),
    ("circolatore 230 v", ["v:230"], ["circolator"]),
    # ---- scritte male (le parole delle misure si correggono prima di leggere la frase) ---------------------------------
    ("valvola 1/2 polici", ["p:1/2"], ["valvol"]),
    ("valvola 1/2 pollico", ["p:1/2"], ["valvol"]),
    ("valvola 1/2 polll", ["p:1/2"], ["valvol"]),
    ("valvola 1 polo", ["p:1"], ["valvol"]),
    ("valvola tequarti", ["p:3/4"], ["valvol"]),
    ("valvola tre quatri", ["p:3/4"], ["valvol"]),
    ("valvola mezo pollice", ["p:1/2"], ["valvol"]),
    ("valvola 3/4 dopia femmina", ["p:3/4", "sx:ff"], ["valvol"]),
    ("valvola 3/4 femmian", ["p:3/4", "sx:f"], ["valvol"]),
    ("valvola 3/4 masciho", ["p:3/4", "sx:m"], ["valvol"]),
    ("tubo 1/2 polietilene", ["p:1/2"], ["tub", "polietilen"]),        # polietilene non e' «pollici»
    # ---- chi scrive come parla ------------------------------------------------------------------------------------
    ("mi serve una valvola a sfera da mezzo pollice", ["p:1/2"], ["valvol", "sfer"]),
    ("cerco un rubinetto a sfera 3/4", ["p:3/4"], None),
    ("avete la valvola di sicurezza 3 bar?", ["bar:3"], None),
    ("c'è la valvola dell'acqua da 1/2", ["p:1/2"], ["valvol", "acqu"]),
    # ---- cose che NON sono misure -----------------------------------------------------------------------------------
    ("mezzo manicotto", [], ["mezz", "manicott"]),
    ("tubo pp 20", [], ["tub", "pp", "n:20"]),                          # pp prima del numero = polipropilene
    ("tubo 20 pp", [], ["tub", "n:20", "pp"]),
    ("raccordo pp 1/2", ["p:1/2"], ["raccord", "pp"]),
]


def capisci(q):
    """(insieme dei gettoni di qualita' 1 delle condizioni di misura, parole che restano) con un indice vuoto: niente
    correzioni ne' completamenti, solo la lettura."""
    ix = motore.Indice()
    ix.vere, ix.vere_rad, ix.cancellazioni, ix.post, ix.vocab, ix.forme = {}, {}, {}, {}, [], {}
    conds = motore.capisci(q, ix)
    gettoni, parole = set(), []
    for c in conds:
        if c.tipo == "misura":
            gettoni |= {g for g, qq in c.alternative if qq >= 1.0}
        elif c.tipo == "numero":
            parole.append("n:" + motore.numero(c.testo))
        elif c.tipo in ("parola", "sigla", "corretta", "completata"):
            parole.append(c.alternative[0][0] if c.alternative else c.testo)
        elif c.tipo == "alias":
            parole.append("«" + c.testo + "»")
    return gettoni, parole, conds


def main():
    v = "-v" in sys.argv
    errori = 0
    for q, attesi, parole_attese in PROVE:
        gettoni, parole, conds = capisci(q)
        mancano = [g for g in attesi if g not in gettoni]
        # sx:ff / sx:mf / sx:mm: il gettone della coppia deve essere quello di qualita' 1
        male = bool(mancano) or (parole_attese is not None and sorted(parole) != sorted(parole_attese))
        if male or v:
            print("%s %-48s gettoni %s   parole %s" % ("NO " if male else "ok ", q, sorted(gettoni), parole))
            if male:
                if mancano:
                    print("      mancano:", mancano)
                if parole_attese is not None and sorted(parole) != sorted(parole_attese):
                    print("      parole attese:", parole_attese)
        errori += male
    print("\n%d prove, %d non vanno" % (len(PROVE), errori))
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
