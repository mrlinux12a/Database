# -*- coding: utf-8 -*-
"""Dati di K-Flex letti sulle pagine HTML del produttore https://kflex.com/it/products/<categoria>/<prodotto> (origine `sito`,
con la pagina come fonte). Letti il 2026-11-23, solo pagine HTML (i PDF delle DoP, delle schede di sicurezza, del listino e del
catalogo generale NON sono stati aperti); ogni frase usata e' stata letta due volte (testo estratto dalla pagina salvata).

Come si collega un codice a una pagina (regola 3 di CLAUDE.md): le pagine non hanno la tabella dei codici; un fatto vale per la
FAMIGLIA che la pagina nomina (gamma scritta nella descrizione o nella Serie del CSV) e, dove la pagina distingue, per il tipo
(«K-FLEX ST tubo», «K-FLEX ST lastra», «K-FLEX ST/SK tubo»). `analizza` di k_flex.py decide la chiave di famiglia; qui ci sono solo
i fatti.

Letto e usato:
  K-FLEX ST (fef/k-flex-st): «K-FLEX ST tubo: da -165 °C a +110 °C», «K-FLEX ST lastra: da -165 °C a +85 °C», «K-FLEX ST/SK tubo:
    da -40 °C a +85 °C»; reazione al fuoco «K-FLEX ST tubo: Euroclasse BL-s2,d0», «K-FLEX ST lastra: Euroclasse B-s3,d0»,
    «K-FLEX ST AD lastra: Euroclasse B-s3,d0», «K-FLEX ST/SK tubo: Euroclasse BL-s2,d0». Le lastre ADESIVE del catalogo prendono
    solo la reazione al fuoco (B-s3,d0, uguale per «ST lastra» e «ST AD lastra»): la temperatura e' diversa tra le due
    («ST AD lastra: da -40 °C a +85 °C») e la pagina non dice che AD = adesiva.
  K-FLEX SOLAR HT (fef/k-flex-solar-ht): «tubo: da -40 °C a +150 °C», «lastra: da -40 °C a +150 °C», Euroclasse E (tubo e lastra).
  K-FLEX TWIN SOLAR SYSTEM e SLIM (finiture/…): «Protezione in PVC coestrusa con isolamento elastomerico e tubo anulare flessibile
    in acciaio inox»; «Euroclasse E». NON usata la temperatura: la pagina scrive «da 50 °C a +150 °C» (manca il segno? non si sa).
  Adesivo K-414: «Colla monocomponente (Adesivo Policloroprene)», colori «marrone», «TEMPERATURA DI SERVIZIO 0 - 110°C».
  Adesivo K-420: «(Adesivo Policloroprene)», colori «giallo», «TEMPERATURA DI SERVIZIO -40 - 110°C».
  Diluente speciale: «completamento dell'adesivo K 414, K 420 o K 425» -> compatibilita'.
  Benda Guttagena PVC: «presentata unicamente in colore grigio chiaro», «SPESSORI 0,2 mm».
  Alu goffrato R 200: «Lamina di protezione goffrata in alluminio puro al 99,5%», «Spessore lamina 0,1 e 0,2 mm» (da' l'unita'
    allo «Sp.0,1» / «Sp.0,2» del catalogo).
  Pack RS 590: «BASE PVC rigido», «COLORI standard grigio chiaro».
  K-FIX (articoli di fissaggio): «Supporti di acciaio zincato», «min/max +10 °C/ +80 °C (K-FLEX K-FIX)».
  Guarnizione isolante PE: «Guarnizione in PE espanso reticolato a celle chiuse, adesivizzato».
  Nastro Alu AA CW: «TEMPERATURA DI SERVIZIO -35 ~ +120 °C»; Alu AR CW: «-30 ~ +120 °C»; Alu Black/White CW: «-35 ~ +120 °C».
  Nastro butilico: «ALTEZZA 50 - 100 mm», «LUNGHEZZA 10 m», «SPESSORE STANDARD 0,6 mm» (spiegano il «050-0,6-10» / «100-0,6-10»
    del catalogo), «TEMPERATURA DI SERVIZIO - 30 °C / + 90 °C».
  Nastro ST anticondensa: «Elastomerico espanso a cellule chiuse (FEF)», «SPESSORI 3mm», «TEMPERATURA MASSIMA DI SERVIZIO 85°C»,
    «MINIMA -40°C», «FUOCO EN 13501 B-s2,d0». Eco anticondensa: stessi testi con «FUOCO EN 13501 E», «SPESSORI 3 mm».
    Solar HT nastro: FEF, «SPESSORI 3 mm» (unita' dello «Sp.3»), 85 °C / -40 °C, «E». Color anticondensa: FEF (spessori «3 - 6 mm»:
    non si sa quale, non usato).
  Nastro in conglomerato bituminoso: «TEMPERATURA DI SERVIZIO 70°C», «TEMPERATURA MASSIMA DI SERVIZIO 80°C».
  Nastro PVC 070 adesivo: «Nastro in PVC plastificato», «ALTEZZA 25 - 38 - -50 mm» (unita' dell'«H.25/38/50»), «TEMPERATURA DI
    SERVIZIO 80 °C».
  Vernice K-Finish: «per finiture su installazioni interne ed esterne» -> uso.
  Sbobinatrice: «Dimensioni: 2370mm x 1200mm x 1350mm».
Letto e NON usato:
  conducibilita' termica, permeabilita' al vapore, pH, tempi di incollaggio, viscosita', forza d'adesione, carichi di rottura
  (nessun attributo: candidati possibili «conducibilita' termica»); spessori in micron dei nastri alluminio (il catalogo scrive
  «Sp.25m», «Sp.30m», «Sp. 18»: lasciati nel nome); nastro Duct (la pagina parla di DT-STRONG / DT-EXTREME, il catalogo di Cloth
  Duct 1604H/1804H: nomi diversi); Blech MT-CU «spessori 0,6 e 0,8» senza unita'; curve PVC 200 W / SE 90 3S (diametri e spessori
  della gamma, niente che il catalogo non scriva gia'); Benda vinilica «SPESSORI 0,1 mm» (il catalogo scrive «Sp.10mm»:
  contraddizione, nessuno spessore); K-FLEX ST PLUS (pagina senza dati); terminali in alluminio («Ø INTERNO/ESTERNO 18x32…»:
  usato solo per scrivere «interno x esterno» nel docstring del modulo); Dima multidiametro (altro prodotto).
"""
from ..comuni import F

U = "https://kflex.com/it/products/"

ST = U + "fef/k-flex-st"
SOLAR = U + "fef/k-flex-solar-ht"
TWIN = U + "finiture/k-flex-twin-solar-system"
TWIN_SLIM = U + "finiture/k-flex-twin-solar-system-slim"
FEF = "elastomero espanso a cellule chiuse (FEF)"
TWIN_MAT = "tubo anulare flessibile in acciaio inox, isolamento elastomerico, protezione in PVC coestrusa"

# chiave di famiglia (decisa da k_flex.analizza) -> (pagina, [(attributo, valore, num, unita)])
FATTI = {
    "st_tubo": (ST, [("temperatura", "da -165 °C a +110 °C", 110.0, "°C"), ("reazione_fuoco", "Euroclasse BL-s2,d0", None, None)]),
    "st_lastra": (ST, [("temperatura", "da -165 °C a +85 °C", 85.0, "°C"), ("reazione_fuoco", "Euroclasse B-s3,d0", None, None)]),
    "st_lastra_adesiva": (ST, [("reazione_fuoco", "Euroclasse B-s3,d0", None, None)]),
    "stsk_tubo": (ST, [("temperatura", "da -40 °C a +85 °C", 85.0, "°C"), ("reazione_fuoco", "Euroclasse BL-s2,d0", None, None)]),
    "solar_tubo": (SOLAR, [("temperatura", "da -40 °C a +150 °C", 150.0, "°C"), ("reazione_fuoco", "Euroclasse E", None, None)]),
    "solar_lastra": (SOLAR, [("temperatura", "da -40 °C a +150 °C", 150.0, "°C"), ("reazione_fuoco", "Euroclasse E", None, None)]),
    "twin": (TWIN, [("materiale", TWIN_MAT, None, None), ("reazione_fuoco", "Euroclasse E", None, None)]),
    "twin_slim": (TWIN_SLIM, [("materiale", TWIN_MAT, None, None), ("reazione_fuoco", "Euroclasse E", None, None)]),
    "k414": (U + "accessori/adesivo-k-flex-k-414", [("materiale", "policloroprene", None, None), ("colore", "marrone", None, None),
                                                   ("temperatura", "0÷110 °C (servizio)", 110.0, "°C")]),
    "k420": (U + "accessori/adesivo-k-flex-k-420", [("materiale", "policloroprene", None, None), ("colore", "giallo", None, None),
                                                   ("temperatura", "-40÷110 °C (servizio)", 110.0, "°C")]),
    "diluente": (U + "accessori/diluente-speciale-adesivi-k-flex", [("compatibilita", "adesivi K 414, K 420, K 425", None, None)]),
    "guttagena": (U + "accessori/k-flex-benda-guttagena-pvc", [("colore", "grigio chiaro", None, None),
                                                              ("spessore", "0,2 mm", 0.2, "mm")]),
    "r200": (U + "accessori/k-flex-alu-goffrato-r-200", [("materiale", "alluminio puro al 99,5%", None, None)]),
    "rs590": (U + "accessori/k-flex-pack-rs-590", [("materiale", "PVC rigido", None, None), ("colore", "grigio chiaro", None, None)]),
    "kfix": (U + "accessori/k-flex-articoli-di-fissaggio-chiodi-punteruoli-e-k-fix",
             [("materiale", "acciaio zincato", None, None), ("temperatura", "+10÷80 °C", 80.0, "°C")]),
    "guarnizione_pe": (U + "accessori/k-flex-guarnizione-isolante-pe", [("materiale", "PE espanso reticolato a celle chiuse", None, None)]),
    "alu_aa": (U + "accessori/nastro-k-flex-alu-aa-cw", [("temperatura", "-35÷120 °C (servizio)", 120.0, "°C")]),
    "alu_ar": (U + "accessori/nastro-k-flex-alu-ar-cw", [("temperatura", "-30÷120 °C (servizio)", 120.0, "°C")]),
    "alu_black": (U + "accessori/nastro-k-flex-alu-blackwhite-cw", [("temperatura", "-35÷120 °C (servizio)", 120.0, "°C")]),
    "butilico": (U + "accessori/nastro-k-flex-butilico", [("temperatura", "-30÷90 °C (servizio)", 90.0, "°C")]),
    "nastro_st": (U + "accessori/nastro-k-flex-st-anticondensa",
                  [("materiale", FEF, None, None), ("spessore", "3 mm", 3.0, "mm"), ("temperatura", "-40÷85 °C (servizio)", 85.0, "°C"),
                   ("reazione_fuoco", "Euroclasse B-s2,d0", None, None)]),
    "nastro_eco": (U + "accessori/nastro-k-flex-eco-anticondensa",
                   [("materiale", FEF, None, None), ("spessore", "3 mm", 3.0, "mm"), ("temperatura", "-40÷85 °C (servizio)", 85.0, "°C"),
                    ("reazione_fuoco", "Euroclasse E", None, None)]),
    "nastro_solar": (U + "accessori/nastro-k-flex-solar-ht",
                     [("materiale", FEF, None, None), ("temperatura", "-40÷85 °C (servizio)", 85.0, "°C"),
                      ("reazione_fuoco", "Euroclasse E", None, None)]),
    "nastro_color": (U + "accessori/nastro-k-flex-color-anticondensa", [("materiale", FEF, None, None)]),
    "bituminoso": (U + "accessori/nastro-k-flex-conglomerato-bituminoso",
                   [("temperatura", "70 °C (servizio), max 80 °C", 80.0, "°C")]),
    "pvc070": (U + "accessori/nastro-k-flex-pvc-070-adesivo", [("materiale", "PVC plastificato", None, None),
                                                              ("temperatura", "80 °C (servizio)", 80.0, "°C")]),
    "kfinish": (U + "accessori/k-flex-vernice-k-finish", [("uso", "interno ed esterno", None, None)]),
    "sbobinatrice": (U + "accessori/sbobinatrice", [("dimensioni", "2370 x 1200 x 1350 mm", None, None)]),
}

# pagine che danno l'UNITA' a un numero scritto senza unita' nella descrizione (il valore prende origine `sito`)
PAGINA_UNITA = {
    "butilico": U + "accessori/nastro-k-flex-butilico",
    "pvc070": U + "accessori/nastro-k-flex-pvc-070-adesivo",
    "r200": U + "accessori/k-flex-alu-goffrato-r-200",
    "nastro_solar": U + "accessori/nastro-k-flex-solar-ht",
}


def integra(fam, at):
    """Aggiunge i fatti della famiglia `fam` che la descrizione non da' gia' (la descrizione ha la precedenza)."""
    if fam not in FATTI:
        return at
    url, fatti = FATTI[fam]
    for k, v, num, u in fatti:
        if k not in at:
            at[k] = F(v, "sito", num, u, url)
    return at
