# -*- coding: utf-8 -*-
"""Catalogo "Oter" (OTERACCORDI SRL, oggi Oter Srl «Hydraulic & Fixing System», oterspa.it): Linea «Oterfix» = collari per
tubi, staffaggi leggeri/pesanti/antisismici, fissaggi per sanitari, cartongesso, radiatori, tasselli; Linea «Aquaoter» =
raccordi per radiatori, raccordi filettati in acciaio zincato/nero, viti prolungate e tronchetti, raccordi a saldare, flange.
1.325 articoli. I valori vengono dal TESTO della descrizione (origine `descrizione`), dalla Serie del CSV (solo il materiale
delle serie «… Acciaio Inox Aisi 304», stessa origine: e' testo del catalogo) e dalle pagine HTML del produttore in
`oter_fonti.py` (origine `sito`, una pagina per articolo con la tabella dei codici).

Come si legge la descrizione: «<articolo> <tipo> <specifiche> <materiale> <finitura> Ø<misure> …», in Title Case:
  846, 1031, 630-z, 100-b5-42, 849g, 133-e.a, 490-bidet   il primo pezzo e' il NUMERO DI ARTICOLO Oter (sul sito «Cod. 846»
          e la pagina /it/prodotti/846--…; il catalogo stesso scrive «Chiavetta In Nylon Per Art.149») -> tipo_base
          «articolo 846», in fondo al nomeV1 e tolto dal nomeV2. Le lettere dopo il trattino sono la variante
          (-z zincato, -n nero, -i inox, -v verniciato, -vg verniciato con guarnizione…): restano nell'articolo.
          «750/90°», «751/90°-ss» = articolo 750 / 751-SS, curva a 90°. Senza articolo: «Uni 2253 Flangia…» (la norma),
          «Riduttore Verniciato C/incavo…», «Tappo Verniciato X Radiatore», «BARILOTTI ACC.NERO 4-300», «KIT BARRE FILETTATE
          M12», «MENSOLA VERNICIATA X TUBOLARI D.53 L.270».
  Acciaio, Ghisa, Ottone, Nylon, Pvc, Cartoncino, Tessuto, Epdm (la guarnizione stessa)            materiale
  Inox -> «acciaio inox»; Aisi304 / Inox Aisi304 -> «acciaio inox AISI 304»; Inox 316 -> «acciaio inox 316». Le Serie
          «070 Collari Tubi In Acciaio Inox Aisi 304», «120 Staffaggi Leggeri Acciaio Inox AISI 304», «130 Staffaggi Pesanti
          Acciaio Inox Aisi 304» (Linea Oterfix) danno «acciaio inox AISI 304» a tutti i loro articoli (anche a «Dado
          Esagonale M10» che non scrive il materiale). NON materiale: «per radiatori alluminio/ghisa/acciaio» (e' il
          radiatore), «per tubi ferro/rame», «Acciaio/ghisa» (angolare universale: due materiali), «Rame/cromo» (813-c).
  Zincato/a/e, Nero/a, Verniciato/a/e, Cromato/a e «Cromo», Ramato                                      finitura
  Con O-ring Epdm                                                                                      guarnizione EPDM
  A Saldare / Saldare                                                                                  tipo_raccordo
  Ø1/2" Ø1"x1/2" (raccordi, radiatori, viti prolungate, barre, flange «gas», adattatori, mensole per vaso) attacco;
          Ø1/2" Ø10÷11 Ø108-114 Ø203mm (collari, graffette, cavallotti, supporti a rullo, selle) = Ø del tubo -> diametro
          («10-11 mm»); «Dado Ø1/2"» dei collari 1000/1001 -> attacco; Ø56/Ø48/Ø42/Ø34 delle riduzioni e dei tappi per
          radiatore = Ø della flangia -> diametro, il pollice dopo -> attacco
  ff, mf, mm (mmq), m dopo il pollice; Maschio Femmina; Tappo/Tronchetto Maschio, Tappo Femmina        maschio_femmina
  M8, M8/m10, M8/10, 10ma (barre: = M10)                                                              attacco «M8/M10»
  M10x100 (perni, viti, tronchetti, kit, bulloni, barre, tasselli pesanti, fissa sanitari)           attacco + lunghezza
  Ø12x45xm6 (tasselli, vite per calcestruzzo)                     dimensioni «12 x 45 mm» + attacco M6
  Ø10x60, Ø8x40 (tasselli in nylon)                               dimensioni «10 x 60 mm»
  L.1000mm, L.2m, L.10m, L.300                                    lunghezza. «L.» senza unita' (viti prolungate 630/631,
          mensole 406/408/410/415/419, 40803): mm, come le sorelle che la scrivono («415-v … L.170» / «414-v … L.170mm»,
          «632-z … L.150mm»); i metri sono sempre scritti («L.2m», «L.3m», «L.10m»)
  H.8mm, H.300mm -> altezza; Sp.2,6 / Sp.0,5 / sp.1 -> spessore (mm); 30x15x1,5mm, 150x150x100mm -> dimensioni (solo con mm)
  Rondelle «M10 Ø30x2mm»                                         diametro 30 mm + spessore 2 mm (Ø x spessore)
  Dn100, Pn16, Pn6÷16 (-> «PN6/16»); «Uni 2253» -> normativa «UNI 2253»; «Ral 9010» -> colore «RAL 9010»
  Bobina 10m (bandella forata) -> «rotolo da 10 m» (confezione)
Casi lasciati nel nome (ambigui): «Sp.13/19» dei collari 839 (se lo spiega la pagina del sito, vedi oter_fonti), «12x0,8x14»
  della bandella, «60x60x25», «41x41», «20x3», «300x500x20» (misure senza unita'), «10x80», «8x70» dei cancani, «Ø1-ø1.1/4"»
  delle mensole 501/503 (radiatori da 1" a 1.1/4"?), «Ø15/18/22», «1 lastra», «2 lastre 15» degli adattatori 417, «Ø11x50x50mm»,
  «Ø13x107x92mm», «Ø13,5x41», «Ø13x41x21» (foro + misure), «110÷160mm» dei piedini, «35/50 l», «4-300» del barilotto, «D.53»,
  «M6 M8x200» del 859, «M6-m8-m10» del 149-02, «200mm», «120mm», «360mm» (quale misura?), «Ø1"-1/2"-1.1/4"» della chiave 115,
  «Rame/cromo» (813-c), «Acciaio/ghisa», «Senza Amianto», «Con Guarnizione Polietilene Tubo Polietilene» (1001: ripetuto).
  «1 vite M8», «2 viti M8», «2 viti M8/10» dei collari 843/846: la vite di chiusura o l'attacco? (la tabella del sito dice
  M8/M10 per i piccoli 846 e M10 dai 115 mm): nessun attacco. «Ø1"x35» dei collari 839 -> diametro «1" x 35 mm» (sul sito
  le colonne Ø e Ø in mm), «Sp.13/19» resta nel nome (la colonna del sito ha un'icona).
Collari 1000/1030 «Ø203mm … Per Tubo Pe Ø200»: il diametro e' quello del TUBO (200), come nella colonna «Ø» del sito.
Contraddizioni (valore NON inserito): 1000 M00416 «Collare Zincato Ø253mm … Per Tubo Pe Ø200» (le sorelle e il sito: Ø253 =
  tubo Ø250) e M00415 «Ø225mm … Per Tubo Pe Ø250» (M00015 e il sito: tubo Ø220): nessun diametro. Con la colonna «Ø» delle
  tabelle di oterspa.it: 84622 (catalogo Ø123÷128, sito 125÷130), 83423 (131÷135 / 131÷136), 83409 (50÷55 / 50÷56),
  83411 (63÷68 / 63÷70), 17950 rondella M8 (catalogo Ø40, sito Ø32): nessun diametro. Le altre in `oter_fonti.py`.
Correzioni: «882-nrcollare», «881-icollare» (spazio mancante), «Flangiataø56», «1"sp.1», «Ø 6x60», «Ø35÷32» (-> 32÷35),
  «849g … M8/m10 54÷58» (Ø mancante, come le sorelle), «531-z … Ø1/2» (virgolette mancanti), «Scaldabagno10x100», «mmq» (-> mm,
  come le sorelle 245-z), «493-o1» (-> 493-01, come sul sito), «495-cg Ds» (-> 495-CG-DS), «''» (-> ").
"""
import re

from ..comuni import F, it, numero
from . import oter_fonti

VUOLE_RIGA = True

RISCRITTE = {
    "Riduttore Verniciato C/incavo E Guarnizione": "Riduzione Verniciata Con Incavo E Guarnizione",
    "Tappo Verniciato X Radiatore": "Tappo Verniciato Per Radiatore",
    "BARILOTTI ACC.NERO 4-300": "Barilotto Acciaio Nero 4-300",
    "KIT BARRE FILETTATE M12": "Kit Barre Filettate M12",
    "MENSOLA VERNICIATA X TUBOLARI D.53 L.270": "Mensola Verniciata Per Tubolari D.53 L.270",
    '531-z Vite Semplice Acciaio Zincato Ø1/2': '531-z Vite Semplice Acciaio Zincato Ø1/2"',
    '495-cg Ds Supporto Lavabo "ticino" Per Disabili': '495-cg-ds Supporto Lavabo "ticino" Per Disabili',
    "493-o1 Supp. Cassetta Scarico Acqua": "493-01 Supporto Cassetta Scarico Acqua",
    "849g Collare Isofonico Sgancio M8/m10 54÷58": "849g Collare Isofonico Sgancio M8/m10 Ø54÷58",
    "848 Collare Zincato M8/m10 Ø35÷32 Con Perno E Tassello": "848 Collare Zincato M8/m10 Ø32÷35 Con Perno E Tassello",
}
# Ø contraddetto: M00415/M00416 dalle sorelle (vedi sopra); gli altri dalla colonna «Ø» della tabella di oterspa.it
_NO_D = ": diametro non inserito, il Ø del catalogo resta nel nome"
CONTRADDIZIONI_DIAMETRO = {
    "M00415": "Ø: collare Ø225 «per tubo PE Ø250», ma la sorella M00015 (Ø225) e il sito dicono tubo Ø220" + _NO_D,
    "M00416": "Ø: collare Ø253 «per tubo PE Ø200», ma la sorella M00016 (Ø253) e il sito dicono tubo Ø250" + _NO_D,
    "84622": "Ø: catalogo Ø123÷128, tabella del sito 125÷130" + _NO_D,
    "83423": "Ø: catalogo Ø131÷135, tabella del sito 131÷136" + _NO_D,
    "83409": "Ø: catalogo Ø50÷55, tabella del sito 50÷56" + _NO_D,
    "83411": "Ø: catalogo Ø63÷68, tabella del sito 63÷70" + _NO_D,
    "17950": "Ø: catalogo «M8 Ø40», tabella del sito «M8 -Ø32»" + _NO_D,
}
# ambiguita' tra nome e attributi, per codice fornitore (letto da arricchisci.py -> famiglia «Ambiguità», vedi ambiguita.py)
AMBIGUE = {}
# casi precisi lasciati nel nome (regex sul nomeV1 in minuscolo -> frase)
AMBIGUI_NEL_NOME = [
    (r"\bsp\.(1[39])\b", "«Sp.%s»: spessore dell'isolante del tubo? (la colonna del sito ha un'icona, non un nome): lasciato nel nome"),
    (r"ø1-ø1\.1/4\"", "«Ø1-Ø1.1/4\"»: radiatori con attacco da 1\" a 1.1/4\"? Nessun attributo, lasciato nel nome"),
    (r"chiave in nylon per radiatori", "«Ø1\"-1/2\"-1.1/4\"»: misure dei pezzi per cui va la chiave (il sito: sede per gli art. 145, "
     "146, 149, 150), non della chiave: nessun attributo, lasciato nel nome"),
    (r"coppia adattatori", "«Ø15/Ø18/Ø22», «1 lastra», «2 lastre 15/22»: diametro o spessore della parete di cartongesso? "
     "Nessun attributo, lasciato nel nome"),
    (r"\bd\.53\b","«D.53»: Ø del radiatore tubolare? (il sito: «radiatori tubolari Ø53»): lasciato nel nome"),
    (r"\b110÷160mm\b", "«110÷160mm»: altezza regolabile dei piedini? Nessun attributo, lasciato nel nome"),
    (r"\b4-300\b", "«4-300»: 4\" e lunghezza 300 mm? Nessun attributo, lasciato nel nome"),
    (r"\bm6 m8x200\b", "«M6 M8x200»: due filetti, quale e' l'attacco? Nessun attacco, lasciato nel nome"),
    (r"\bm6-m8-m10\b", "«M6-M8-M10»: manicotto multi filetto (il sito: per unire barre di sezioni diverse): nessun attacco"),
    (r"\brame/cromo\b", "«Rame/cromo»: collare in rame cromato (cosi' il sito: materiale e finitura dal sito) o per tubi in rame "
     "cromato? Lasciato nel nome"),
    (r"\bacciaio/ghisa\b", "«Acciaio/ghisa»: due materiali (il sito: supporto in ghisa malleabile, perno e dado in acciaio): "
     "nessun materiale"),
    (r"\bguarnizione polietilene tubo polietilene\b", "«Con guarnizione polietilene tubo polietilene»: «polietilene» e' il "
     "materiale della guarnizione o il tubo? Il sito dice «rivestimento interno in PVC»: guarnizione non inserita"),
]

# --- correzioni del testo minuscolo, in ordine ------------------------------------------------------------------------------
CORREZIONI = [
    (r"''", '"'), (r"ø\s+(?=\d)", "ø"), (r"(\w)ø(?=\d)", r"\1 ø"), (r'(\d)"sp\.', r'\1" sp.'),
    (r"\bc/", "con "), (r"\bx (radiatore|tubolari)\b", r"per \1"), (r"\bsupp\. ", "supporto "),
    (r"\b(\d)(vite|viti|fori|pezzi|lastra|lastre)\b", r"\1 \2"), (r"scaldabagno(?=\d)", "scaldabagno "),
    (r'"mmq\b', '"mm'), (r"\bm(\d+)/(\d+)\b", r"m\1/m\2"), (r"\b(\d+)ma\b", r"m\1"),
    (r'(["\d])x\s*m(\d+)\b', r"\1 x m\2"), (r"\bdado (?=\d)", "dado ø"), (r"(mm) dado\b", r"\1 con dado"),
    (r"\bisofonico sgancio\b", "isofonico a sgancio"), (r"\bd\.(\d+)", r"D.\1"), (r"(\d) bobina\b", r"\1, bobina"),
    (r"\bmaschio femmina\b", "maschio/femmina"), (r"\btub[oi] pe\b", lambda m: m.group(0)[:-2] + "PE"),
    (r"\bpe/pvc\b", "PE/PVC"), (r"\bpvc\b", "PVC"), (r"\bepdm\b", "EPDM"), (r"\buni/iso\b", "UNI/ISO"),
    (r"\b3d\b", "3D"), (r"\bwc\b", "WC"), (r"\boter-(block|bull)\b", lambda m: "Oter-" + m.group(1).capitalize()),
    (r"\bjolly big\b", "Jolly Big"), (r"\b(s|sl)-(\d+)\b", lambda m: m.group(1).upper() + "-" + m.group(2)),
    (r'"(ticino|adda|reno)"', lambda m: '"%s"' % m.group(1).capitalize()), (r"\bart\.(\d+)", r"articolo \1"),
    (r"\bt\b(?=\s*(?:a|$))", "T"), (r'a "t"', 'a "T"'), (r"\ba t\b", "a T"), (r"\bopen-closed\b", "open-closed"),
    (r"\bacc\. ?", "acciaio "), (r"\bbarilotti\b", "barilotto"),
]

POLL = r'\d+(?:\.\d+/\d+|/\d+)?"'
N = r"\d+(?:,\d+)?"


def _pollici(t):
    t = t.rstrip('"')
    if "/" in t:
        intero, fraz = t.split(".", 1) if "." in t else ("0", t)
        a, b = fraz.split("/")
        return float(intero) + float(a) / float(b)
    return float(t)


def _mm(x):
    return F("%s mm" % it(numero(x)), num=numero(x), unita="mm")


TIPI_TUBO = r"^(?:collare|graffetta|cavallotto|supporto a rullo|sella)\b"     # il Ø e' quello del tubo
LUNGHEZZA_M = r"^(?:perno|vite|tronchetto|kit per collari|bullone|barra|tassello pesante|coppia fissa|set|piastra base " \
              r"zincata con barra|manicotto zincato per barre|coppia viti|dado rapido oter-block con tronchetto)"


def analizza(cod, descr, riga=None):
    d = " ".join(descr.split())
    d = RISCRITTE.get(d, d)
    at = {}
    amb = []                                     # ambiguita' trovate strada facendo (vedi AMBIGUE)

    # --- articolo -----------------------------------------------------------------------------------------------------------
    d = re.sub(r"^(\d+)/(90°)(-\w+)?\s+(curva)\b", r"\1\3 \4 \2", d, flags=re.I)        # 750/90° Curva -> 750 Curva 90°
    d = re.sub(r"^(\d+-(?:nr|i))(collare)\b", r"\1 \2", d, flags=re.I)                    # 882-nrcollare, 881-icollare
    m = re.match(r"(\d{2,4}[a-z]?(?:-[a-z0-9.]+)*)\s+(.*)$", d, re.I)
    articolo, s = (m.group(1).upper(), m.group(2)) if m and not d.lower().startswith("uni ") else ("", d)
    s = s.lower()
    for a, b in CORREZIONI:
        s = re.sub(a, b, s)

    # --- norma (flange UNI 2253…) -------------------------------------------------------------------------------------------
    mn = re.match(r"uni (\d{4}) (.*)$", s)
    if mn:
        at["normativa"] = F("UNI " + mn.group(1))
        s = mn.group(2) + ", UNI " + mn.group(1)

    # --- materiale ------------------------------------------------------------------------------------------------------------
    serie = ((riga or {}).get("serie") or "").lower()
    linea = ((riga or {}).get("linea") or "").lower()
    # 178-01: la Serie dice AISI 304, la pagina del sito AISI 316 (contraddizione, vedi oter_fonti): niente materiale
    inox_serie = "oterfix" in linea and "inox aisi 304" in serie and articolo != "178-01"
    mat = None
    if re.search(r"\binox 316\b", s):
        mat, s = "acciaio inox 316", re.sub(r"\b(?:in )?inox 316\b", "in acciaio inox 316", s)
    elif re.search(r"\baisi ?304\b|\binox\b", s):
        mat = "acciaio inox AISI 304" if (re.search(r"aisi ?304", s) or inox_serie) else "acciaio inox"
        s = re.sub(r"\b(?:in )?(?:inox )?aisi ?304\b|\b(?:in )?inox\b", "in " + mat, s, count=1)
    else:
        mm_ = re.search(r"(?<!radiatori )(?<!radiatore )(?<!tubi )(?<!tubo )(?<!/)\b(acciaio|ghisa|ottone|nylon|cartoncino|tessuto|PVC)\b"
                        r"(?!/)", s)
        if mm_ and not re.search(r"\bacciaio/ghisa\b", s):
            mat = mm_.group(1)
            s = s[:mm_.start()] + ("" if s[:mm_.start()].endswith("in ") else "in ") + s[mm_.start():]
        elif re.match(r"guarnizione per radiatore\b", s) and articolo == "133-EPDM":
            mat = "EPDM"
            s = s.replace("guarnizione per radiatore", "guarnizione in EPDM per radiatore", 1)
        elif inox_serie:
            mat = "acciaio inox AISI 304"
            mt = re.search(r"\s(?=m\d|ø|\d|l\.|$)", s)
            s = (s[:mt.start()] + " in " + mat + s[mt.start():]) if mt else s + " in " + mat
    if mat:
        at["materiale"] = F(mat)

    # --- finitura, guarnizione, tipo di raccordo ----------------------------------------------------------------------------
    fin = re.search(r"(?<!radiatori )(?<!radiatore )\b(zincat[oaie]|ner[oaie]|verniciat[oaie]|cromat[oaie]|cromo|ramat[oaie])\b", s)
    if fin and not re.search(r"\brame/cromo\b", s):
        w = fin.group(1)
        val = {"z": "zincato", "n": "nero", "v": "verniciato", "r": "ramato"}.get(w[0], "cromato")
        at["finitura"] = F(val)
        if w == "cromo":
            s = re.sub(r"\bcromo\b", "cromato", s, count=1)
    if re.search(r"\bo-ring EPDM\b", s):
        at["guarnizione"] = F("EPDM")
        s = s.replace("o-ring EPDM", "O-ring in EPDM")
    if re.search(r"\b(?:a )?saldare\b", s):
        at["tipo_raccordo"] = F("a saldare")
        s = re.sub(r"\b(?:a )?saldare\b", "a saldare", s)

    # --- maschio / femmina -----------------------------------------------------------------------------------------------------
    MF = {"ff": "femmina/femmina", "mf": "maschio/femmina", "mm": "maschio/maschio", "m": "maschio"}
    mf = re.search(r'(%s(?:x%s)*)(ff|mf|mm|m)\b' % (POLL, POLL), s)
    if mf:
        at["maschio_femmina"] = F(MF[mf.group(2)])
        s = s[:mf.start()] + mf.group(1) + " " + MF[mf.group(2)] + s[mf.end():]
    else:
        mw = re.search(r"\b(?:tappo|tronchetto) (maschio|femmina)\b|\b(maschio/femmina)\b", s)
        if mw:
            at["maschio_femmina"] = F(mw.group(1) or mw.group(2))

    # --- Ø: diametro del tubo / della flangia, attacco in pollici ----------------------------------------------------------------
    tubo = re.match(TIPI_TUBO, s) is not None or "tipo_raccordo" in at
    diam = []          # (testo, num, unita)
    att = []
    # pollici
    for mo in re.finditer(r'(dado )?ø(%s(?:x%s)*)(?:x(\d+))?(?![\d,x])' % (POLL, POLL), s):
        testo = " x ".join(mo.group(2).split("x"))
        num = _pollici(mo.group(2).split("x")[0])
        if mo.group(1) or not tubo:
            att.append((testo, num))
        else:
            diam.append((testo + (" x %s mm" % mo.group(3) if mo.group(3) else ""), num, '"'))
            if mo.group(3):
                amb.append("«Ø%sx%s»: %s preso come Ø del tubo in mm (sul sito e' la colonna accanto al pollice, "
                           "intestata con un'icona)" % (mo.group(2), mo.group(3), mo.group(3)))
    # metrici (con o senza intervallo); non quelli seguiti da pollice («Ø48x1"») ne' le misure a 3 pezzi («Ø11x50x50mm»)
    for mo in re.finditer(r'ø(%s)(?:\s*([÷/-])\s*(%s))?(?:x(%s))?(?:x(%s))?\s*(mm)?(?!["\d,./x])' % (N, N, N, N), s):
        if mo.group(5) is not None:
            continue
        a, sep, b, x = mo.group(1), mo.group(2), mo.group(3), mo.group(4)
        if s[mo.end():mo.end() + 1] == '"' or re.match(r'\d', s[mo.end():mo.end() + 1] or " "):
            continue
        if x and re.match(r'(?:\d+(?:\.\d+/\d+|/\d+)?")', s[mo.start() + 1 + len(a) + 1:]):
            continue
        if x and re.match(r"(?:tassell[oi]|vite per calcestruzzo)\b", s):
            continue                                       # Ø12x45 dei tasselli: dimensioni (sotto)
        if x and not re.match(r"rondella", s):
            continue                                       # Ø13,5x41, Ø101,6x76,1 ... vedi sotto
        if sep:
            txt = "%s%s%s mm" % (it(numero(a)), "-" if sep in "÷-" else "/", it(numero(b)))
        else:
            txt = "%s mm" % it(numero(a))
        diam.append((txt, numero(a), "mm"))
        if x and re.match(r"rondella", s):
            at["spessore"] = _mm(x)
    # «Ø48x1"» (guarnizioni per radiatore): Ø della guarnizione x attacco
    for mo in re.finditer(r'ø(\d+)x(%s)' % POLL, s):
        diam.append(("%s mm" % mo.group(1), float(mo.group(1)), "mm"))
        att.append((mo.group(2), _pollici(mo.group(2))))
    # raccordi a saldare: Ø101,6x76,1 (riduzioni concentriche)
    mr = re.search(r"ø(%s)x(%s)(?![x\d])" % (N, N), s)
    if mr and "tipo_raccordo" in at:
        diam.append(("%s x %s mm" % (it(numero(mr.group(1))), it(numero(mr.group(2)))), numero(mr.group(1)), "mm"))
    # tasselli: Ø12x45xm6 / Ø10x60
    mt = re.search(r"ø(%s)x(%s)(?:\s*x\s*m(\d+))?\b" % (N, N), s)
    if mt and re.match(r"(?:tassell[oi]|vite per calcestruzzo)\b", s):
        at["dimensioni"] = F("%s x %s mm" % (it(numero(mt.group(1))), it(numero(mt.group(2)))))
        if mt.group(3):
            at["attacco"] = F("M" + mt.group(3), num=float(mt.group(3)), unita="M")
        s = s[:mt.start()] + "%sx%s mm" % (mt.group(1), mt.group(2)) + (" M" + mt.group(3) if mt.group(3) else "") + s[mt.end():]
    if re.match(r"(?:mensola piatta zincata|mensola zincata|chiave|coppia adattatori)\b", s):
        diam, att = [], []                                  # Ø1-ø1.1/4", Ø1"-1/2"-1.1/4", Ø15/18/22: ambigui
    mtubo = re.search(r"\bper tubo (?:PE|polietilene) ø(\d+)", s)
    if mtubo:                                # collari 1000/1030: «Ø203mm … per tubo PE Ø200» -> il Ø e' quello del tubo
        diam = [("%s mm" % mtubo.group(1), float(mtubo.group(1)), "mm")]
    if diam and cod not in CONTRADDIZIONI_DIAMETRO:
        t, num, u = diam[0]
        at["diametro"] = F(t, num=num, unita=u)
    if att and "attacco" not in at:
        t, num = att[0]
        at["attacco"] = F(t, num=num, unita='"')

    # --- filetti metrici ---------------------------------------------------------------------------------------------------------
    metr = re.findall(r"\bm(\d+)(?:/m(\d+))?(?:x(\d+))?\b(?!-)", s)
    mv = re.search(r"^collare\b.*\b(\d (?:vite|viti) m\d+(?:/m\d+)?)", s)
    if mv:
        amb.append("«%s»: e' la vite di chiusura o l'attacco del collare? (la tabella del sito dice M8/M10 per i piccoli e M10 "
                   "dai 115 mm): attacco non inserito, lasciato nel nome" % mv.group(1).replace("m", "M"))
    if "attacco" not in at and metr and not re.search(r"\bm\d+-m\d+|^collare\b.*\bvit[ei] m\d", s):
        if len({x[0] for x in metr}) == 1 or re.search(r"\bm\d+\s*x\s*m\d+\b|ø\d+/\d+\"x\s*m\d+", s):
            m0 = re.search(r"\bm(\d+)\s*x\s*m(\d+)\b", s)
            if m0:
                at["attacco"] = F("M%s x M%s" % m0.groups(), num=float(m0.group(1)), unita="M")
            else:
                a, b, ln = metr[0]
                at["attacco"] = F("M" + a + ("/M" + b if b else ""), num=float(a), unita="M")
                if ln and re.match(LUNGHEZZA_M, s, re.I):
                    at["lunghezza"] = _mm(ln)
                    s = re.sub(r"\bm%sx%s\b" % (a, ln), "M%s, lunghezza %s mm" % (a, ln), s, count=1)
    ma = re.search(r'ø(%s)\s*x\s*m(\d+)' % POLL, s)                  # adattatore Ø1/2"xm10
    if ma:
        at["attacco"] = F('%s x M%s' % (ma.group(1), ma.group(2)), num=_pollici(ma.group(1)), unita='"')
    s = re.sub(r"\bm(\d+)(?=\b|x)", r"M\1", s)
    s = re.sub(r"(\d)x\s*M(\d+)", r"\1 x M\2", s)

    # --- lunghezza, altezza, spessore, dimensioni --------------------------------------------------------------------------------
    ml = re.search(r"\bl\.(%s)(?:\s*(mm|m)\b)?" % N, s)
    if ml:
        v, u = ml.group(1), ml.group(2) or "mm"
        if not ml.group(2):
            amb.append("«L.%s» senza unita': lunghezza presa in mm come le sorelle che la scrivono (L.150mm, L.170mm…)" % v)
        if u == "m":
            at["lunghezza"] = F("%s m" % it(numero(v)), num=numero(v) * 1000, unita="mm")
        else:
            at["lunghezza"] = _mm(v)
        s = s[:ml.start()] + "lunghezza %s %s" % (v, u) + s[ml.end():]
    mh = re.search(r"\bh\.(%s)\s*mm\b" % N, s)
    if mh:
        at["altezza"] = _mm(mh.group(1))
        s = s[:mh.start()] + "altezza %s mm" % mh.group(1) + s[mh.end():]
    ms = re.search(r"\bsp\.\s*(%s)\b" % N, s)
    if ms and not re.match(r"collare refrigerazione\b", s):
        at["spessore"] = _mm(ms.group(1))
        s = s[:ms.start()] + "spessore %s mm" % ms.group(1) + s[ms.end():]
    md = re.search(r"(?<![ø\d,x])(%s)x(%s)(?:x(%s))?\s*mm\b" % (N, N, N), s)
    if md and "dimensioni" not in at:
        parti = [g for g in md.groups() if g]
        at["dimensioni"] = F(" x ".join(it(numero(g)) for g in parti) + " mm")
        s = s[:md.start()] + "x".join(parti) + " mm" + s[md.end():]
    mb = re.search(r"\bbobina (\d+)m\b", s)
    if mb:
        at["confezione"] = F("rotolo da %s m" % mb.group(1))
        s = s.replace(mb.group(0), "rotolo da %s m" % mb.group(1))

    # --- DN, PN, colore --------------------------------------------------------------------------------------------------------
    mdn = re.search(r"\bdn(\d+)\b", s)
    if mdn:
        at["dn"] = F("DN" + mdn.group(1), num=float(mdn.group(1)), unita="DN")
        s = s.replace(mdn.group(0), "DN" + mdn.group(1))
    mpn = re.search(r"\bpn(\d+)(?:÷(\d+))?\b", s)
    if mpn:
        v = "PN" + mpn.group(1) + ("/" + mpn.group(2) if mpn.group(2) else "")
        at["pn"] = F(v, num=float(mpn.group(2) or mpn.group(1)), unita="PN")
        s = s.replace(mpn.group(0), v)
    mral = re.search(r"\bral (\d{4})\b", s)
    if mral:
        at["colore"] = F("RAL " + mral.group(1))
        s = s.replace(mral.group(0), "RAL " + mral.group(1))

    # --- nome ------------------------------------------------------------------------------------------------------------------
    s = s.replace("ø", "Ø")
    s = re.sub(r'(Ø%s(?:x%s)*)g\b' % (POLL, POLL), r"\1G", s)
    s = re.sub(r"(Ø\d+(?:,\d+)?(?:[÷/-]\d+(?:,\d+)?)?)(?=\s|$|,\s)(?!\s*mm)",lambda m: m.group(1) + (" mm" if re.match(TIPI_TUBO, s) or "tipo_raccordo" in at else ""), s)
    s = re.sub(r"(Ø\d+(?:,\d+)?(?:[÷/-]\d+(?:,\d+)?)?)mm\b", r"\1 mm", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    nome = s[:1].upper() + s[1:]
    if articolo:
        at["tipo_base"] = F("articolo " + articolo)
        nome += ", articolo " + articolo
    at = oter_fonti.integra(cod, articolo, at)
    if re.search(r"\bguarnizione polietilene\b", s):
        at.pop("guarnizione", None)              # catalogo «polietilene» (della guarnizione o del tubo?) / sito «PVC»
    AMBIGUE.pop(cod, None)
    amb += _ambiguita(cod, s, at)
    if amb:
        AMBIGUE[cod] = list(dict.fromkeys(amb))
    return nome, at


def _ambiguita(cod, s, at):
    """Ambiguita' tra nome e attributi rimaste nel nome finale `s` (minuscolo, senza l'articolo), piu' quelle col sito."""
    out = []
    if cod in CONTRADDIZIONI_DIAMETRO:
        out.append(CONTRADDIZIONI_DIAMETRO[cod])
    out += oter_fonti.ambiguita_sito(cod)
    t = s.lower()
    speciali = False
    for rx, frase in AMBIGUI_NEL_NOME:
        m = re.search(rx, t)
        if m:
            out.append(frase % m.groups() if "%s" in frase else frase)
            speciali = True
    # misure senza unita' (non i riferimenti ai profilati «per profilati 30x15» ne' la misura del tassello in dotazione)
    for m in re.finditer(r"(?<![\w,.÷/-])(\d+(?:,\d+)?(?:x\d+(?:,\d+)?)+)(?![\w/]|,\d|\s*mm)", t):
        if not re.search(r"(?:profil\w*|tassell[oi])\s*$", t[:m.start()]):
            out.append("Misure «%s» senza unita' (quale misura e in che unita'?): nessun attributo, lasciate nel nome" % m.group(1))
    for m in re.finditer(r"(?<![\w,x÷.])(\d+)mm\b", t):
        out.append("«%smm»: quale misura (lunghezza, larghezza, altezza)? Nessun attributo, lasciata nel nome" % m.group(1))
    # Ø rimasto nel nome senza un attributo (fori e misure delle piastre, griffe)
    if not speciali and cod not in CONTRADDIZIONI_DIAMETRO and "diametro" not in at and "attacco" not in at:
        for m in re.finditer(r"(?<!vite )ø[\d,./\"x÷-]+(?:\s?mm)?", t):
            out.append("«%s»: foro o misura del pezzo? Nessun attributo, lasciato nel nome" % m.group(0).replace("ø", "Ø"))
    return out
