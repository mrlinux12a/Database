# -*- coding: utf-8 -*-
"""nomeV2 = nomeV1 senza le informazioni che l'articolo ha gia' come attributo (dimensioni, Ø, attacchi, colore, tensione...).
Si toglie dal nome una informazione SOLO se l'attributo corrispondente esiste per quell'articolo."""
import re

N = r"\d+(?:[.,]\d+)?"
# (attributi che autorizzano la rimozione, espressione da togliere)
PARTE_OD = r'\d+(?:[.,]\d+)?(?:/\d+(?:[.,]\d+)?)*(?:"(?:[MF]/[MF]|(?-i:[a-z]{2,4})(?=[x÷\s,]|$)|[MF]|E(?![a-wyz])|Rp(?![a-wyz])|[GR](?![a-wyz]))?|[MF](?![\w"]))?'   # 63 · 4,2 · 25/3,5 · 1/2" · 2.1/2"M · 1/2"M/F · 23/1,5M · 1/2"G · 3/4"Rp · 1/2"mp, 3/4"cf, 1/2"fgk (sigle minuscole non spiegate, Neoperl)
REGOLE = [
    # filetto metrico fine degli aeratori «M24x1», «M22x1/M24x1», «M24x1 x M24x1» (Neoperl): prima di «M24», o resta «x1»
    ({"attacco"}, r"\bM\d+(?:,\d+)?x1(?:\s*(?:/|x)\s*M\d+(?:,\d+)?x1)?(?!\w|[,.]\d)"),   # non «M30X1,5» (Giacomini)
    # riduzioni per aeratori «Ø1/2"xM22x1», «M24x1xØ1/2"» (Piana): pollice e filetto fine nello stesso gruppo
    ({"attacco"}, r'Ø\d+(?:\.\d+/\d+|/\d+)?"xM\d+x1(?![\w,.])|\bM\d+x1xØ\d+(?:\.\d+/\d+|/\d+)?"'),
    # attacco misto «Ø1/2" x M10», «M10 x M8» (adattatori e riduzioni per collari, Oter): prima del Ø, o resta «x M10»
    ({"attacco"}, r'(?:Ø?\d+(?:\.\d+/\d+|/\d+)?"|\bM[1-9]\d?)\s*x\s*M[1-9]\d?\b'),
    ({"attacco", "n_derivazioni"}, r"\b\d+ attacch?[oi]\b(?:\s*Ø\d+(?:[/-]\d+)?(?![\d\"/.,]))?(?:\s+(?:posteriore|laterale|superiore|inferiore|frontale))?"),
    ({"n_derivazioni"}, r"\b\d+ stacch[io]\b(?:\s*Ø\d+)?"),
    ({"n_derivazioni"}, r"\b\d+(?:[-+]\d+)?\s*(?:uscite|attacchi|derivazion[ei]|circuiti)\b"),
    ({"diametro", "attacco"}, r"\b\d+\s*x\s*Ø\d+"),
    # gruppo Ø intero: Ø63 · Ø63-75 · Ø14÷32 · Ø26x18x26 · Ø1/2"Mx16 · Ø25/3,5 (anche con " mm" dopo)
    ({"diametro", "attacco"}, r"Ø%s(?:[x÷-]%s)*(?:\s?mm\b)?" % (PARTE_OD, PARTE_OD)),
    ({"sdr"}, r"\bSDR\s?\d+(?:[.,]\d+)?"),
    ({"pn"}, r"\bPN\s?\d+(?:/\d+)?\b"),
    ({"lunghezza"}, r"\bbarra da \d+(?:[.,]\d+)? m\b"),
    ({"diametro", "attacco"}, r"Ø\d+(?:[/-]\d+)?"),
    ({"attacco"}, r'\bG\d+(?:\.\d+/\d+|/\d+)?"(?:\s?x\s?G\d+(?:\.\d+/\d+|/\d+)?")*'),   # G3/8" G1/2" (filetto G scritto come attacco); «G3/4" x G1"» (TECE)
    ({"attacco"}, r'(?:(?<![\d/.])\d+(?:\.\d/\d|/\d)?"(?: gas)?\s*/\s*)?\bM[1-9]\d?(?:/M[1-9]\d?)?\b(?!\s*x)'),   # M10 · M8/M10 · 1/2" / M10 (Fischer)
    ({"attacco"}, r"(?:,\s*attacco\s+)?\bSDS[- ](?:Plus|Max)\b"),          # punte e scalpelli SDS
    ({"attacco"}, r'(?:\bFastec\s+)?(?:\b\d+ x )?\bF1[34](?:M|F(?:/F(?:1[34]M)?)?)?(?: x \d+(?:\.\d+/\d+|/\d+)?")?(?![\w"])'),   # connessione Fastec F13/F14 (Teco)
    ({"lunghezza"}, r"\blunghezza\s+%s(?:\s*÷\s*%s)?\s*(?:mm|cm|m)\b" % (N, N)),   # prima della misura sola, o resta «lunghezza»; «130÷220 mm» (giunti estensibili Neoperl)
    ({"lunghezza"}, r"\b%s\s*mm\s+utili\b" % N),                           # canne fumarie «Elemento diritto 450 mm utili» (GBD)
    ({"campo_regolazione"}, r"\b%s\s*÷\s*%s\s*(?:mm|Pa)\b" % (N, N)),        # staffe «regolabile 30÷55 mm», tiraggio «10÷35 Pa» (GBD)
    ({"spessore"}, r"\bspessore\s+%s\s*(?:mm|micron)\b" % N),              # idem «spessore 2,6 mm», «altezza 8 mm» (Oter); «spessore 30 micron» (nastri Tirinnanzi)
    ({"altezza"}, r"\baltezza(?: di (?:montaggio|installazione))?\s+%s(?:\s*÷\s*%s)?\s*(?:mm|cm|m)\b" % (N, N)),   # anche «altezza 1 m» (lastre K-Flex), «altezza di montaggio 820÷980 mm» (moduli TECE)
    ({"dimensioni"}, r"\blarghezza\s+%s\s*(?:mm|cm|m)\b" % N),             # «larghezza 100 mm» (bende K-Flex)
    ({"lunghezza_cavo"}, r"\b(?:con\s+)?capillare\s+%s\s*mm\b" % N),
    ({"coibentazione"}, r"\bspessore isolante\s+%s\s*mm\b" % N),             # tubi preisolati: «Sp.13mm» (Giacomini)
    # misure con piu' valori separati da «/» «90/110 x 100 x 260 mm», «19 x 6/22,5 mm», «6/8 mm» (scarichi WC, cuscinetti e
    # profili Tirinnanzi): tutta la misura, se no resta «90/» (solo se c'e' una barra fra due cifre)
    ({"dimensioni", "altezza", "lunghezza", "spessore"},
     r"(?<![\w/.,])(?=[\d.,x /]*\d/\d)%s(?:/%s)*(?:\s*x\s*%s(?:/%s)*){0,2}\s*(?:mm|cm)\b" % (N, N, N, N)),
    # misure con la lettera davanti «L.800 x H.400 x P.420 mm», «H.450 x P.520 mm» (staffe e cappottine Tecnogas)
    ({"dimensioni"}, r"\b[LHP]\.\s?%s(?:\s*x\s*[LHP]\.\s?%s){1,2}\s*(?:mm|cm)\b" % (N, N)),
    ({"dimensioni", "altezza", "lunghezza", "spessore"}, r"\b%s\s*x\s*%s(?:\s*x\s*%s)?\s*mm\b" % (N, N, N)),
    ({"dimensioni"}, r"\b%s\s*x\s*%s(?:\s*x\s*%s(?:\s*÷\s*%s)?)?\s*(?:mm|cm|m)\b" % (N, N, N, N)),   # 800 x 650 x 85÷140 mm · 1,2 x 0,6 m
    ({"dimensioni", "altezza", "lunghezza", "spessore"}, r"(?<!lavoro )\b%s\s*mm\b" % N),   # non «lunghezza di lavoro 150 mm» (punte)
    ({"comando"}, r"(?<!\w)comando(?!\w)(?=\s*(?:,|$))"),
    ({"feritoie"}, r"\b\d+ feritoi[ae]\b"),
    ({"colore"}, r"\b(?:bianc[oa]|ner[oa]|grigi[oa])\b(?:\s+(?:chiar|scur|opac)[oa]\b)?(?:\s*RAL\s*\d+)?"),   # «grigio chiaro» (K-Flex), «grigio scuro», «nero opaco» (GBD)
    ({"colore"}, r"\b(?:giall[oa]|verde|blu|ross[oa]|azzurr[oa]|trasparente|testa di moro|arancion[ei]|arancio|rosa|silver (?:grey|steel)|"
                 r"marrone|avorio)\b"                                       # canaline e supporti Tecnogas
                 r"(?:\s+(?:(?:chiar|scur)[oa]|lime)\b)?"),   # arancio (Lira); «blu chiaro», «verde lime», «rosa», «silver grey» (Neoperl)
    ({"colore"}, r"\bRAL\s*\d{4}\b"),                                      # «RAL 9010» senza il nome del colore (Oter)
    ({"reazione_fuoco"}, r"\bclasse B[123]\b"),
    # non il segnale "0-10 V"; «230/12 V» (TECE); «1x230 V», «3x230-400 V», «1x220-240 V» (pompe DAB)
    ({"tensione"}, r"(?<!\d[-–÷])(?:\b[13]x|\b)(?:%s/|\d{3}-)?%s\s*V\b(?:\s*(?:AC/DC|AC|DC))?" % (N, N)),
    ({"dn"}, r'\bDN\s?\d+\s+Ø\d+(?:\.\d+/\d+|/\d+)?"(?![\w"x])'),          # flange «DN15 Ø1/2"»: il pollice e' la misura nominale (Raccorderie Metalliche)
    ({"dn"}, r"\bDN\s?\d+(?:\s*[÷/-]\s*(?:DN)?\s?\d+)*(?:x\d+)*\b(?![\"/.])"),   # DN32x25x32 (tee ridotti, Eurotis); «DN60-65-80» (Plasson)
    ({"dn"}, r"\bDN\s?\d+\b"),
    ({"diametro"}, r"Ø\s?(?:esterno|interno)\s+%s\s*mm\b" % N),            # «rame Ø esterno 14 mm» (Eurotis), «Ø interno 80 mm» (Tecnosystemi)
    ({"pressione", "taratura", "campo_regolazione"}, r"\b%s(?:\s*÷\s*%s)?\s*(?:bar|mbar|kPa|m c\.a\.)(?!\w)" % (N, N)),
    ({"campo_regolazione"}, r"\b%s\s*÷\s*%s\s*°C\b" % (N, N)),
    ({"potenza"}, r"\b%s\s*(?:kW|W|VA|HP)\b" % N),                        # «0,75 HP» (pompe sommerse DAB)
    ({"frequenza"}, r"\b%s(?:/%s)?\s*(?:k|M)?Hz\b" % (N, N)),            # anche «50/60 Hz» (idropulitrici Tecnogas)
    ({"portata"}, r"\b(?:max\.?\s+)?%s(?:\s*÷\s*%s)?\s*(?:l/min|l/h|l/s)(?!\w)(?:\s*\(\s*%s\s*gpm\s*\))?" % (N, N, N)),   # «max 1,89 l/min», «5,7 l/min (1,5 gpm)» (Neoperl)
    ({"volume_acqua"}, r"\b%s(?:/%s)?\s*m?l\b(?![/'])" % (N, N)),        # anche «200 ml» (Sentinel), «6/3 l» (cassette WC Bampi)
    ({"coibentazione"}, r"\b(?:con coibentazione|coibentat[oaie])\b"),
    ({"vie"}, r"\b\d(?:[/-]\d)?\s*vie\b|\b1\s*via\b"),       # anche «1 via» (miscelatori e corpi incasso Ercos)
    ({"interasse"}, r"\binterasse\s+%s(?:\s*[÷/-]\s*%s)?\s*mm\b" % (N, N)),   # «interasse 180÷230 mm» (staffe WC, Raccorderie Metalliche)
    ({"spessore"}, r"\bspessore\s+%s\s*mm\b" % N),
    ({"lunghezza"}, r"\blunghezza\s+%s\s*m?m\b" % N),
    ({"lunghezza_cavo"}, r"\bcavo\s+%s\s*m\b" % N),
    ({"maschio_femmina"}, r"\b(?:maschio|femmina)\s+(?:maschio|femmina)\b"),
    ({"coppia"}, r"\b%s(?:\s*÷\s*%s)?\s*Nm\b" % (N, N)),           # anche il campo «10÷110 Nm» (chiavi dinamometriche)
    ({"corrente"}, r"\b%s\s*A\b(?!\s*\w*[=:])" % N),                    # «switch 7 A», «interruttore 10 A» (Tecnogas)
    ({"peso"}, r"\b%s\s*(?:kg|g)\b" % N),
    ({"temperatura", "taratura"}, r"\b%s\s*°C\b" % N),
    ({"portata"}, r"\b%s(?:\s*[–÷-]\s*%s)?\s*m³/h(?!\w)" % (N, N)),
    ({"validita_ricambio"}, r"\(\s*(?:per (?:i )?profili doccia )?(?:dal|da|fino al|fino a)\s+(?:\d\d/)?\d{4}\s*\)|\(\d{4}\s*-\s*\d{4}\)"),   # ricambi TECE
    ({"confezione"}, r"\(?\s*confezione minima \d+ pz\s*\)?"),
    ({"confezione"}, r"\brotolo da \d+ m\b|\bal metro\b|\(\s*\d+ pz\s*\)"),
]
_REGOLE = [(k, re.compile(r, re.I)) for k, r in REGOLE]


def pulisci(nome, attrs):
    """attrs: {chiave: {"valore": ...}}  ->  nomeV2"""
    s = nome
    # il valore dell'attributo scritto cosi' com'e' nel nome
    for chiave in ("installazione", "compatibilita", "fluidi"):
        v = attrs.get(chiave, {}).get("valore")
        if v:
            s = re.sub(r"\bper\s+" + re.escape(v), "", s, flags=re.I)
    # tipo_base per primo: la gamma/l'articolo puo' contenere un materiale («articolo 133-EPDM», Oter)
    for chiave in ("tipo_base", "finitura", "materiale", "comando", "maschio_femmina", "tipo_raccordo", "installazione",
                   "confezione", "guarnizione", "scarico", "normativa", "fluidi", "filettatura"):
        v = attrs.get(chiave, {}).get("valore")
        if chiave == "tipo_base" and attrs.get(chiave, {}).get("origine") != "descrizione":
            continue                      # la gamma letta dalla scheda del sito e' un nome di prodotto: non si toglie dal nome
        if v:
            # non la virgola decimale: «latta da 2,5 l» (K-Flex); i pezzi piu' lunghi per primi, se no «metallizzato» rovina
            # «nichel metallizzato» (finiture TECE)
            for pezzo in sorted(re.split(r",\s*(?!\d)", v), key=len, reverse=True):
                if len(pezzo) > 2 or (chiave == "tipo_base" and re.fullmatch(r"[A-Z][A-Z0-9]", pezzo)):   # sigle «SB», «TA», «T4», «G2»
                    prima = r"(?:\b(?:in|con|tenuta)\s+)?" if chiave in ("materiale", "guarnizione") else ""
                    if chiave == "normativa":
                        prima = r"(?:\b(?:conforme (?:a|alla)|secondo(?: la)?)\s+)?"   # «conforme a DIN 18040-1» (TECE)
                    rx = re.escape(pezzo)
                    if chiave == "finitura" and re.fullmatch(r"[a-zà-ù]+o", pezzo, re.I):
                        rx = re.escape(pezzo[:-1]) + "[oaie]"      # «zincato» toglie anche «ghisa zincata», «neri», «nere»
                    s = re.sub(prima + r"(?<!\w)" + rx + r"(?!\w)", "", s, flags=re.I if len(pezzo) > 2 else 0)
    for k, rx in _REGOLE:
        if k & attrs.keys():
            s = rx.sub("", s)
    s = re.sub(r"\b(?:in|di|con|e|da|a)\s+(?=(?:per|con|in|di|da)\b)", "", s, flags=re.I)   # preposizione rimasta sola ("in per")
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s+([,;])", r"\1", s)
    s = re.sub(r"([,;])(\s*[,;])+", r"\1", s)
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"^[\s,;+\-–]+|[\s,;+\-–]+$", "", s)
    s = re.sub(r"(?:\s+(?:con|senza|per|di|e|a|da|in|del))+$", "", s, flags=re.I)
    s = re.sub(r"[\s,;+\-–]+$", "", s)
    if not re.search(r"[^\W\d_]{3,}", s):          # non e' rimasto un nome: meglio tenere nomeV1
        return nome
    return s[:1].upper() + s[1:]
