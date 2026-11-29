# -*- coding: utf-8 -*-
"""Dati di Sentinel letti sulle pagine HTML del produttore https://sentinelprotects.com/it/catalog/<categoria>/<prodotto>/
groups/g+c+view (origine `sito`, con la pagina come fonte). Letti il 2026-11-23, solo pagine HTML (nessun PDF: le schede in PDF
di sentinelprotects.com e dei rivenditori non sono state aperte); ogni frase usata e' stata letta due volte (citazione letterale).

Come si collega un codice a una pagina (regola 3 di CLAUDE.md): ogni pagina ha la tabella dei codici Sentinel, e il codice
fornitore del catalogo E' il codice Sentinel (X100L-12X1L-EXPB, ELIMV500-GRP1M-EXP, JET-RAPID-EURO...). Un fatto entra solo per
i codici elencati nella tabella della pagina (`PAGINE`); un codice che non c'e' non prende nulla. Unica eccezione: il Vortex150
del catalogo ELIMV150-90D3\\4M-DRA-EXP, che la pagina Eliminator Vortex 150 elenca come «ELIMV150-90D3\\4M» (un solo codice,
stesso raccordo 3/4"(M) e stessi 200 ml della descrizione): i dati della pagina sono di prodotto, non di misura, e valgono.

Letto e usato:
  X100, X200, X500, Sigillante liquido 1 l e Rapid-Dose: «Idoneo per tutti i metalli, compreso l'alluminio.»; X800 «adatto
    all'utilizzo con tutti i metalli e le leghe normalmente usati, compreso l'alluminio» -> compatibilita'.
  HX850: «sicuro da usare su scambiatori in alluminio, rame o acciaio inox» -> compatibilita'.
  X700: «Conforme a BPR UE 528/2012» -> normativa.
  CalSanit: «si raccomanda di non superare i 60°C» -> temperatura «max 60 °C».
  Vortex100: «Corpo e raccordi: Ottone nichelato CW617N», «Pressione massima di esercizio: 6 bar», «Temperatura di esercizio:
    0- 90°C», «Compatibilità con i fluidi: soluzioni di acqua e glicole», «Percentuale massima di glicole: 30%», «KV: 3,81 m3/h»
    (Kv: nessun attributo, non usato).
  Eliminator Vortex150 / Vortex200: «Temperatura d'esercizio: 100°C», «Pressione massima d'esercizio: 3 bar», «Portata massima:
    35 litri al minuto»; altezza x lunghezza 117 x 200 mm (150) e 137 x 213 mm (200).
  Vortex300: «3°C - 95°C», «Pressione d'esercizio massima: 4.5 bar», «Portata massima: 50 litri/min».
  Eliminator Vortex500: «Temperatura d'esercizio: 100°C», «Pressione d'esercizio: 3 bar», «Portata massima: 50 litri al minuto»,
    «Altezza 228 mm, larghezza 88 mm».
  Vortex700: «3°C - 95°C», «Pressione d'esercizio massima: 4.5 bar», «Portata massima: 50 litri/min».
  Jetflush Rapid: «serbatoio in polietilene HD», «massimo 39 litri», «230V, motore monofase 50Hz», «0.5HP», «IP55», «3.0 A»,
    «90 l/min max», temperatura massima 75 °C, «altezza: 69cm / lunghezza: 39cm / larghezza: 44cm», peso vuoto 17 kg.
  Jetflush Rapid+: «Serbatoio LLDPE», «41 litri», «230V, 50Hz», «0,5 HP», «IP55», «3,0 ampere», «90 l/min massimo», «75°C»,
    «Altezza: 91 cm Larghezza: 39 cm Profondità: 58 cm», peso vuoto 22 kg. Elemento riscaldante (stessa pagina, codice
    JET-RAPIDPLUS-HEAT): «220/230 V AC 50Hz», «Potenza elettrica 2000W», «Gamma temperature 30/40/50°C», «Corpo della resistenza
    riscaldante AISI 316».
  Jetflush Filter: «Peso dell'unità: 4,95 kg», «Altezza totale: 475 mm», «Larghezza totale: 215 mm», «Profondità totale: 245 mm».
  SESI 22: «Involucro esterno: Rame», «Materiale degli anodi: Lega di zinco e magnesio», «Collaudato secondo le norme britanniche
    WRAS; certificazione 0107038», «Collegamento: A compressione da 22mm», «Lunghezza: 190mm», «Peso: 0.40kg».
  Condensafe+: «Efficace con caldaie di potenza fino a 70 kW», «caldaie murali».
Letto e NON usato:
  pH, peso specifico, punto di congelamento, aspetto, dosaggi («1%», «1 litro ogni 300 litri»), litri d'acqua trattati: non sono
  attributi (restano qui). X500: «non è adatto ai circuiti di trasferimento del calore dei pannelli collettori a energia solare»
  (negazione: non va in un attributo). CalSanit: «Non va invece usato su superfici zincate» e due frasi diverse sui metalli nelle
  due letture (nessuna compatibilita'). Pressioni nominali delle pompe Jetflush (ricircolo / valvola chiusa: non e' la pressione
  massima di esercizio). Pesi «confezionato» dei filtri. Magneti (Gauss), griglie (800 micron), raccordi superiore femmina /
  posteriore maschio dei Vortex150/200 (il catalogo scrive solo il raccordo maschio del codice). X910C della pagina «Commerciale»
  (codici X910C-4X5L / -20L: non e' l'X910L del catalogo). X100 e X400 Rapid-Dose (codici del sito X100RD-250ML-EXP,
  X400RD-12X300ML-EXP: diversi da quelli del catalogo X100RD-12X250ML-EXP, X400RD-12X250ML-EXP). Tubo di torbidita', Ecoprotection
  Pack (nessun dato tecnico / nessun codice), X100Check (codice del sito X100CHECK-EXP, catalogo X100CHECK: nessun dato usato
  oltre la descrizione).
"""
from ..comuni import F

U = "https://sentinelprotects.com/it/catalog/%s/groups/g+c+view"

METALLI = "tutti i metalli, compreso l'alluminio"
# pagina -> (codici della tabella della pagina, [(chiave, valore, num, unita)])
PAGINE = {
    "inibitori/x100-inibitore": (("X100L-12X1L-EXPB", "X100L-2X5L-EXP", "X100L-20L-EXP"),
                                 [("compatibilita", METALLI, None, None)]),
    "assistenza-e-manutenzione/x200-riduttore-del-rumore": (("X200L-12X1L-EXP",), [("compatibilita", METALLI, None, None)]),
    "inibitori/x500-antigelo-con-inibitore": (("X500L-20L-EXP",), [("compatibilita", METALLI, None, None)]),
    "pulitori/x800-pulitore-ultra": (("X800L-12X1L-EXPB", "X800L-2X5L-EXP", "X800L-20L-EXP"),
                                     [("compatibilita", "tutti i metalli e le leghe normalmente usati, compreso l'alluminio",
                                       None, None)]),
    "assistenza-e-manutenzione/sigillante-liquido": (("LS-12X1L-EXPB",), [("compatibilita", METALLI, None, None)]),
    "assistenza-e-manutenzione/sigillante-liquido-rapiddose": (("LS_RD-12X300ML-EXP",), [("compatibilita", METALLI, None, None)]),
    "assistenza-e-manutenzione/hx850-pulitore-lato-fumi": (("HX850SQ-12X1L-EXPA",),
                                                           [("compatibilita", "scambiatori in alluminio, rame o acciaio inox",
                                                             None, None)]),
    "biocidi/x700-biocida": (("X700L-12X1L-EXPB",), [("normativa", "BPR UE 528/2012", None, None)]),
    "acqua-sanitaria/calsanit": (("LR-12X1L-EXP", "LR-4X5L-EXP", "LR-20L-DRUM"),
                                 [("temperatura", "max 60 °C", 60.0, "°C")]),
    "filtri/sentinel-vortex-100": (("VORTEX100-RA-EXPA",), [
        ("materiale", "ottone nichelato CW617N (corpo e raccordi)", None, None),
        ("pressione", "6 bar", 6.0, "bar"), ("temperatura", "0÷90 °C", 90.0, "°C"),
        ("fluidi", "acqua e glicole (max 30%)", None, None)]),
    "filtri/eliminator-vortex-150": (("ELIMV150-90D3\\4M-DRA-EXP", "ELIMV150-90D3\\4M"), [
        ("pressione", "3 bar", 3.0, "bar"), ("temperatura", "100 °C", 100.0, "°C"),
        ("portata", "35 l/min", 2.1, "m³/h"), ("dimensioni", "altezza 117 mm, lunghezza 200 mm", None, None)]),
    "filtri/eliminator-vortex-200": (("ELIMV200-90D3\\4M-EXP",), [
        ("pressione", "3 bar", 3.0, "bar"), ("temperatura", "100 °C", 100.0, "°C"),
        ("portata", "35 l/min", 2.1, "m³/h"), ("dimensioni", "altezza 137 mm, lunghezza 213 mm", None, None)]),
    "filtri/sentinel-vortex300": (("V300-GRP3\\4F-EXP",), [
        ("pressione", "4,5 bar", 4.5, "bar"), ("temperatura", "3÷95 °C", 95.0, "°C"), ("portata", "50 l/min", 3.0, "m³/h")]),
    "filtri/eliminator-vortex-500": (("ELIMV500-GRP1M-EXP", "ELIMV500-GRP3\\4F-EXP"), [
        ("pressione", "3 bar", 3.0, "bar"), ("temperatura", "100 °C", 100.0, "°C"), ("portata", "50 l/min", 3.0, "m³/h"),
        ("dimensioni", "altezza 228 mm, larghezza 88 mm", None, None)]),
    "filtri/sentinel-vortex700": (("ELIMV700-GRP1M-EXP", "ELIMV700-GRP1.25M-EXP"), [
        ("pressione", "4,5 bar", 4.5, "bar"), ("temperatura", "3÷95 °C", 95.0, "°C"), ("portata", "50 l/min", 3.0, "m³/h")]),
    "lavaggio-impianto/jetflush-rapid": (("JET-RAPID-EURO",), [
        ("tensione", "230 V", 230.0, "V"), ("frequenza", "50 Hz", 50.0, "Hz"), ("potenza", "0,5 HP", None, None),
        ("grado_ip", "IP55", 55.0, "IP"), ("corrente", "3 A", 3.0, "A"), ("portata", "90 l/min max", 5.4, "m³/h"),
        ("temperatura", "max 75 °C", 75.0, "°C"), ("materiale", "serbatoio in polietilene HD", None, None),
        ("volume_acqua", "39 l (serbatoio)", 39.0, "l"), ("peso", "17 kg (vuota)", 17.0, "kg"),
        ("dimensioni", "altezza 69 cm, lunghezza 39 cm, larghezza 44 cm", None, None)]),
    "lavaggio-impianto/jetflush-rapid-x200b": (("JET-RAPIDPLUS-EURO",), [
        ("tensione", "230 V", 230.0, "V"), ("frequenza", "50 Hz", 50.0, "Hz"), ("potenza", "0,5 HP", None, None),
        ("grado_ip", "IP55", 55.0, "IP"), ("corrente", "3 A", 3.0, "A"), ("portata", "90 l/min max", 5.4, "m³/h"),
        ("temperatura", "max 75 °C", 75.0, "°C"), ("materiale", "serbatoio in LLDPE", None, None),
        ("volume_acqua", "41 l (serbatoio)", 41.0, "l"), ("peso", "22 kg (vuota)", 22.0, "kg"),
        ("dimensioni", "altezza 91 cm, larghezza 39 cm, profondità 58 cm", None, None)]),
    "lavaggio-impianto/jetflush-rapid-x200b#heat": (("JET-RAPIDPLUS-HEAT",), [
        ("tensione", "220/230 V AC", 230.0, "V"), ("frequenza", "50 Hz", 50.0, "Hz"), ("potenza", "2000 W", 2000.0, "W"),
        ("campo_regolazione", "30/40/50 °C", None, None),
        ("materiale", "acciaio inox AISI 316 (corpo della resistenza)", None, None)]),
    "lavaggio-impianto/jetflush-filter": (("JET-RAPID-FILTER",), [
        ("peso", "4,95 kg", 4.95, "kg"), ("dimensioni", "altezza 475 mm, larghezza 215 mm, profondità 245 mm", None, None)]),
    "acqua-sanitaria/sesi": (("SESI22",), [
        ("materiale", "rame (involucro esterno), anodi in lega di zinco e magnesio", None, None),
        ("normativa", "WRAS (certificazione 0107038)", None, None), ("tipo_raccordo", "a compressione", None, None),
        ("lunghezza", "190 mm", 190.0, "mm"), ("peso", "0,4 kg", 0.4, "kg")]),
    "trattamento-delle-condense/condensafe": (("CONDENSAFE-PLUS-EXP",), [
        ("compatibilita", "caldaie murali fino a 70 kW", None, None)]),
}
PER_CODICE = {}
for _pag, (_cod, _fatti) in PAGINE.items():
    for _c in _cod:
        PER_CODICE.setdefault(_c, []).append((_pag, _fatti))


def url(pagina):
    return U % pagina.split("#")[0]


def integra(cod, at):
    """Aggiunge i fatti del sito per il codice (un valore della descrizione non si sovrascrive)."""
    for pagina, fatti in PER_CODICE.get(cod, []):
        for k, v, num, unita in fatti:
            if k not in at:
                at[k] = F(v, "sito", num, unita, url(pagina))
    return at
