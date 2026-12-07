# -*- coding: utf-8 -*-
"""Le MACRO-CATEGORIE della ricerca per categorie (2026-11-29): il primo livello della pagina «Sfoglia per categoria».

  Macro-categoria (Raccordi, Valvole, Scarico, WC…)  ->  categoria (la madre divisa in tipi, o la prima parola: «Curva / Gomito»,
  «Valvola»)  ->  tipo / famiglia  ->  articoli + filtri

Una famiglia sta in TUTTE le macro-categorie le cui regole la prendono: «Curva / gomito per canna fumaria» sta in Raccordi e
in Canne fumarie, «Valvola a sfera per gas» in Valvole e in Gas. Le regole guardano il NOME della famiglia e della sua madre
(regex sul testo minuscolo), non gli articoli: sono un modo di navigare, non cambiano le famiglie.
Una famiglia che nessuna regola prende va in «Altro» (la pagina la mostra in fondo): `py -3.15 web/categorie.py` elenca
quali sono, per aggiungere le regole che mancano.
"""
import re

# (nome, icona della pagina, [regex sul nome della famiglia / della madre])
MACRO = [
    ("Raccordi", "attacco", [
        r"^(collare di derivazione|prolunga$|boccola di rinforzo|scarpetta|riccio ammortizzatore)",
        r"^(curva / gomito|curva$|tee$|manicotto$|riduzione$|raccordo diritto|raccordo adattatore|tappo$|bocchettone|nipplo)",  # madri
        r"^(curva|gomito|tee|manicotto|riduzione|nipplo|bocchettone|portagomma|barilotto|controdado|calotta$|ogiva|pezzo folle|"
        r"cartella / bocchello|corpo raccordo|innesto|boccola a pressare|anello / bussola|bussola con ghiera|sorpasso|stacco|"
        r"attacco a sella|attacco rapido|spina filettata|cappuccio$|anima di rinforzo|compensatore di dilatazione|kit eccentrico|"
        r"raccordo|vite prolungata|tronchetto$|giunto(?! per canalina)|adattatore$|codolo$|ghiera$|"
        r"dado$|dado per bocchettone|flangia(?! per (collare|piletta))|set collegamento|kit raccordi|presa acqua)",
        r"^tappo (filettato|a pressare|a saldare|in pe|in pp-r|a compressione|a innesto|\(giunzione|di prova|copriforo|per collettore|per radiatore)",
    ]),
    ("Tubi e flessibili", "lista", [
        r"^(tubo(?! isolante| di cacciata| di rivestimento| flessibile di protezione)|flessibile|tubetto|cannuccia flessibile|"
        r"raccordo flessibile|guaina corrugata|tubo flessibile di protezione)",
    ]),
    ("Valvole e rubinetti", "cursori", [
        r"^(leva$|rialzo|campana$|idrantino)",
        r"^(valvola a sfera|valvol(?!a di scarico wc|ina$)|saracinesca|rubinetto (di arresto|di intercettazione|di scarico|"
        r"portamanometro|per gas refrigerante|a galleggiante|a sfera)|detentore|elettrovalvola|disconnettore|riduttore di "
        r"(pressione(?! per azoto)|flusso)|riduttore manuale|regolatore di (pressione|flusso)|stabilizzatore di portata|"
        r"coppia valvola|corpo valvola|kit valvola|farfalla di manovra|asta di manovra|ritegno|valvolina di carica|"
        r"prolunga stelo|dispositivo di bloccaggio per valvola|filtro a y|ammortizzatore colpo|sfera per rubinetto)",
    ]),
    ("Riscaldamento e centrale termica", "manometro", [
        r"^(fondo$|kit di montaggio per caldaia)",
        r"^(collettore(?! per vmc| / derivazione per gas)|circolatore|vaso di espansione|defangatore|degasatore|disaeratore|"
        r"separatore (d'aria|idraulico)|gruppo (?!di pressurizzazione)|testa termostatica|comando elettrotermico|attuatore|"
        r"servocomando|servomotore$|termostato|cronotermostato|cronotermoumidostato|centralina|regolatore (climatico|digitale|"
        r"termostatico|di pressione differenziale|doppia membrana)|satellite|modulo d'utenza|modulo per collettore|modulo di "
        r"collegamento|funzione per modulo|cassetta per (collettori|modulo)|supporto per collettori|terminale per collettore|"
        r"kit centrale|contatore di calore|ripartitore|pannello (radiante|isolante per pavimento)|tacker|scambiatore|"
        r"integratore|interfaccia (a filo|per pompa di calore)|kit (di collegamento solare|mix|collegamento collettore|"
        r"di distribuzione|termostato|espansione|di connessione per attuatore|comandi)|miscelatore (termostatico|"
        r"antilegionella)|legioflow|valvola (miscelatrice|deviatrice|di zona|termostatica|monotubo|di bilanciamento|di sfogo|"
        r"anticondensa|di sicurezza|di sovrapressione|manuale|motorizzata|di regolazione|di intercettazione per vaso)|"
        r"detentore|mensola per (radiatori|vaso)|piedino per radiatore|fissaggio per radiatori|kit raccordi per radiatore|"
        r"dispositivo di sicurezza termica|neutralizzatore di condensa|trade disaeratore|comando master|gateway|ripetitore|"
        r"ricevitore|sonda|accessorio per (attuatore|circolatore)|gruppo termostatizzabile|kit valvola|regolatore di tiraggio)",
        r"^(nipplo|tappo) per radiatore", r"^guarnizione per radiatori",
        r"^manometro per riscaldamento|^termomanometro$",                     # tipi di Manometro (2026-11-30)
        r"^termometro (per impianti termici|a contatto|per fumi|industriale)",  # tipi di Termometro (2026-12-06)
        r"^prolunga per valvole e raccordi di radiatori",                     # tipo di Prolunga (2026-12-07)
        r"^vitone per (valvole di radiatori|collettori)",                     # tipi di Vitone (2026-12-07)
    ]),
    ("Scarico", "freccia_giu", [
        r"^(sifone|piletta(?! per valvola di scarico wc)|braga|pozzetto|canotto per scarico|prolunga per scarico|"
        r"(tappo|griglia|cestello|ghiera|flangia|coperchio|distanziale|vite) per piletta|dado per sifone|tronchetto per sifone|"
        r"piastra per sifone|morsetto per scarico|codolo per scarico|imbuto|canalina doccia|griglia per canalina doccia|"
        r"colonna di scarico|troppopieno|adattatore per scarico|ispezione per tubo di scarico|valvola (antiriflusso|di aerazione|"
        r"antiallagamento|rompivuoto)|asta per saltarello|tubo sfioratore|disotturante|sturatore|canale portante per pluviale|"
        r"piedino di montaggio per drenaggio|dispositivo antiristagno|spargiacqua per turca|piletta passaparete)",
        r"per scarico($| condensa| \()|di scarico$|^curva di scarico|^tubo per scarico|^guarnizione per scarichi",
    ]),
    ("WC, cassette e placche", "scatola", [
        r"^(cassetta di scarico wc|placca|pulsante di scarico|valvola di scarico wc|galleggiante per cassetta|leva di scarico|"
        r"campana di scarico|coperchio (per cassetta|cassetta)|sedile|cerniera per sedile|gommino|vaso wc|bidet|orinatoio|"
        r"telaio per sanitari|staffa per sanitari|fissaggio per sanitari|modulo sanitario|tubo di cacciata|curva tecnica per wc|"
        r"manicotto per wc|canotto per wc|kit (prolunga per cassetta|trasformazione per cassetta)|cestello per valvola di scarico|"
        r"piletta per valvola di scarico|sollevatore per cassetta|servomotore per placca|accessorio per (placca|wc bidet)|"
        r"cornice / telaio per placca|lastra in cristallo|flussometro / passo rapido|aspiratore wc|idroscopino|"
        r"materassino disaccoppiante|castello completo|membrana per galleggiante|prolunga per galleggiante|catenella|"
        r"flessibile per cassetta wc|guarnizione per cassette)",
    ]),
    ("Bagno e rubinetteria sanitaria", "etichetta", [
        r"^(miscelatore (lavabo|bidet|doccia|vasca|lavello)|rubinetto di arresto (sottolavabo|combinato|per cassetta)|"
        r"rubinetto (di erogazione|elettronico|per lavatrice|per sistemi "
        r"sottolavello)|doccetta|soffione|braccio doccia|colonna doccia|asta doccia|kit doccia|supporto per doccetta|"
        r"flessibile (doccia|di collegamento per acqua)|aeratore|assortimento di aeratori|rompigetto universale|cartuccia per (aeratore|miscelatore)|snodo per aeratore|"
        r"rompigetto|vitone|prolunga per vitone|beccuccio|canna per rubinetto|leva / maniglia per miscelatore|maniglia|manopola|"
        r"volantino|corpo (incasso|rubinetto)|parte esterna per miscelatore|prolunga per miscelatore|deviatore per miscelatore|"
        r"curvetta sottolavabo|presa acqua|rosone|cappuccio con rosone|canotto$|canotto - innesto|piatto doccia|box doccia|"
        r"accessorio per box doccia|kit riparazione piatto doccia|vasca da bagno|lavabo|mobile bagno|specchio bagno|"
        r"accessorio bagno|mensola per lavabo|raccordo per (lavatrice|scaldacqua)|tubo per lavatrice|kit allacciamento cucine|"
        r"doccetta per cucina|troppopieno per lavabo|guarnizione per rubinetteria|rubinetto a galleggiante|resistenza per "
        r"scaldabagno|anodo di magnesio|gancio per scaldabagno|termocoppia)",
    ]),
    ("Aria e ventilazione", "strati", [
        r"^(controtelaio|prolunga telescopica|nebulizzatore)",
        r"^(plenum|griglia(?! per (piletta|canalina doccia))|bocchetta|diffusore|portabocchetta|serranda|canale (microforato|per vmc)|"
        r"cavalletto per diffusore|silenziatore|filtro ripresa|valvola (mandata|ripresa) con collarino|valvola di non ritorno per "
        r"vmc|vmc|terminale (di ventilazione|esterno per vmc)|telecomando per vmc|adattatore per canale vmc|equalizzatore|"
        r"anelli, tessile|barriera d'aria|deflettore|purificatore|deumidificatore|accessorio per deumidificatore|regolatore di "
        r"portata|pannello (preisolato per canali|filtrante)|canotto, per plenum|kit cablaggio serrande|piastra di esalazione|"
        r"collettore per vmc)",
        r"canali dell'aria|/ vmc|per vmc",
    ]),
    ("Climatizzazione e refrigerazione", "fulmine", [
        r"^(canalina(?! doccia)|(curva|angolo|giunto|derivazione|riduzione|terminale|supporto|passaggio a muro) per canalina|"
        r"cutter taglia canalina|staffa per unità esterna|supporto a pavimento per unità esterna|antivibrante per unità esterna|"
        r"gabbia di protezione|cappottina|coprirubinetto|sollevatore per unità esterna|bacinella raccogli condensa|pompa scarico "
        r"condensa|pipetta scarico condensa|scatola da incasso per climatizzatore|telecomando per climatizzatore|detergente per "
        r"climatizzatori|kit (vuoto e carico|prova impianti con azoto|alette|predisposizione)|pompa per vuoto|stazione di "
        r"recupero|ricambio per pompa per vuoto|vacuometro|bombola|adattatore per bombola|riduttore di pressione per azoto|"
        r"cercafughe|additivo turafalle|olio per impianti frigoriferi|filtro disidratatore|indicatore di liquido|rubinetto per gas "
        r"refrigerante|toglivalvole|valvolina di carica|(dado|vite) per raccordo a cartella|cartellatrice|pettine per alette|"
        r"raccordo per fastpipe|utensile per raccordi fastpipe|box copricaldaia|collettore / derivazione per gas)",
        r"impianti frigoriferi|scarico condensa",
        r"per canaline e tubi del condizionamento|per tubi rame del condizionamento",   # tipi di Rosone / Tubo isolante
        r"^termometro digitale|^termoigrometro$",                              # strumenti del condizionamento
    ]),
    ("Canne fumarie e fumi", "freccia_su", [
        r"canna fumaria|tubi fumo|condotto fumi|^prelievo fumi|^regolatore di tiraggio|^coppella isolante|^passaggio a tetto|"
        r"^tegola|^piastra di esalazione|^pulitore lato fumi",
    ]),
    ("Gas", "fulmine", [
        r"^(kit teco control|canaletta per tubi)",
        r"per gas($| )|^valvola gas|^regolatore di pressione per gas|^rivelatore di gas|^rilevatore con elettrovalvola|"
        r"^valvola di eccesso di flusso|^valvola per apparecchi gas|^presa rapida gas|^valvola di intercettazione combustibile|"
        r"^kit allacciamento cucine|per gasolio",
    ]),
    ("Pompe", "manometro", [
        r"^(pompa(?! scarico condensa| per vuoto| di lavaggio| dosatrice)|circolatore|motore|parte idraulica|inverter|quadro "
        r"elettrico per pompe|stazione di sollevamento|gruppo di pressurizzazione|soccorritore|controllore di pressione|controllo "
        r"remoto per pompe|sensore per pompe|galleggiante per pompa|prefiltro per pompa|kit controflange|cavo elettrico per pompe|"
        r"accessorio per (pompa sommers|pompa sommergibil|esybox|circolatore)|allarme per quadro pompe|raccordo multivia per "
        r"autoclave|valvola di fondo|pressostato|flussostato|gruppo ricircolo anticondensa pompa)",
    ]),
    ("Trattamento acqua", "scudo", [
        r"^(addolcitore|filtro(?! ripresa| per gas| a y| disidratatore)|dosatore(?! per colla)|cartuccia$|chiarificatore|"
        r"dearsenificatore|deferrizzatore|decloratore|debatterizzatore|lampada uv|impianto a osmosi|membrana per osmosi|prodotto "
        r"per osmosi|resina|by-pass per addolcitore|kit addolcimento|anticalcare|inibitore|condizionante|biocida|igienizzante|"
        r"disinfettante|pulitore per impianti|sigillante liquido per impianti|antigelo|neutralizzante|disincrostante|detergente "
        r"per resine|test per l'acqua|kit di analisi|materiale filtrante|vaso di ricambio per filtro|ricambio filtro|serbatoio "
        r"per reagenti|stazione di dosaggio|ricarica per dosatore|generatore di|produttore di cloro|kit (salvacaldaia|filtro e "
        r"additivo|lavaggio impianti)|pompa di lavaggio impianti|pompa dosatrice|accessorio per pompa (dosatrice|di lavaggio)|"
        r"riduttore del rumore|additivo$|refrigeratore gasatore|rubinetto per sistemi sottolavello|cestello raccogli polvere|"
        r"eiettore|separatore di flusso|contenitore)",
    ]),
    ("Fissaggi e staffaggi", "righello", [
        r"^morsetto$",
        r"^(collare di fissaggio|collare$|tassello|ancorante|ancora per soffitti|vite(?! prolungata| per piletta| per raccordo)|"
        r"barra filettata|dado$|rosetta|profilo(?! coprifuga)|connettore per profilati|mensola a sbalzo|staffa$|"
        r"supporto(?! per (canalina|canna|collettori|doccetta)| a pavimento)|piastra( di base)?$|piastra di montaggio|"
        r"bandella forata|cavallotto|clip reggitubo|graffetta|gaffetta|fissatubo|binario fissatubo|chiodo|chiodino|catena e "
        r"accessori|kit di ancoraggio|kit di fissaggio|kit tirante|tiranti|occhiolo|controvento|manicotto per barra filettata|"
        r"tappo di copertura|flangia per collare|adattatore per collare|guaina per collare|profilo antivibrazione|angolare|"
        r"piastrina|rete elettrosaldata|fissaggio per cappotto|telaio per cartongesso|supporto curva|collarino ovale|"
        r"fascette$|kit estensione|kit di bloccaggio|kit di continuità|bandella in tessuto)",
    ]),
    ("Isolamento", "strati", [
        r"^(tubo isolante|lastra isolante|coppella|guscio isolante|gusci coibentati|guscio copritubo|isolante spessore|"
        r"coibentazione|kit coibentazione|nastro (anticondensa|isolante)|benda per tubi isolati|terminale per tubi isolati|"
        r"(curva|tee|tubo|lamina) di rivestimento|supporto per isolante|foglio barriera|fascia perimetrale|adesivo|diluente|"
        r"vernice|schiuma poliuretanica|isolante)",
    ]),
    ("Guarnizioni, sigillanti e antincendio", "scudo", [
        r"^(guarnizione|o-ring|assortimento di guarnizioni|nastro ptfe|sigillante$|silicone|stucco|lubrificante|nastro adesivo|"
        r"guaina (termoretraibile|impermeabilizzante)|banda tagliafuoco|sacchetto tagliafuoco|collare antincendio|"
        r"fascia di riparazione|passaggio stagno|profilo coprifuga|sigillo antimanomissione|guscio antimanomissione|"
        r"kit antimanomissione|kit tenuta)",
    ]),
    ("Attrezzi e utensili", "codici", [
        r"^(molla$|protezione$)",
        r"^(pressatrice|pinza|tagliatubi|curvatubi|molla curvatubi|chiave|fresa|punta$|saldatrice|polifusore|matrice|"
        r"calibratore|raschiatubo|smussatore|espansore|estrattore per espansore|allargatubi|bicchieratrice|cartellatrice|cesoia|"
        r"disco da taglio|lama$|scalpello|percussore|punteruolo|punzone|inserto per avvitatore|valigetta|carica batteria|"
        r"torretta per saldatrice|allineatore|schiacciatubi|sbobinatrice|dosatore per colla|pistola erogatrice|cannello|dima|"
        r"controdima|marcatore|tacker|idropulitrice|accessorio per idropulitrice|telecamera di ispezione|specchio di ispezione|"
        r"bilancia elettronica|materiale per saldatura|liquido pulitore per saldatura|pulisci tubi|devolgitore|"
        r"utensile per raccordi|cutter)",
    ]),
    ("Strumenti, controllo ed elettrico", "fulmine", [
        r"^(kit volumetrico|ricciolo / serpentina)",
        r"^(manometro|termometro|termomanometro|gruppo manometrico|sonda|vacuometro|multimetro|fonometro|termoanemometro|"
        r"termoigrometro|misuratore|contatore|flussometro$|ricambio flussimetro|sensore|rivelatore|rilevatore|cercafughe|"
        r"pressostato|flussostato|segnalatore|orologio programmatore|cronotermoumidostato|interfaccia|software|modulo di "
        r"comunicazione|presa di pressione|attacco multi strumento|rubinetto portamanometro|termocoppia|termofusibile|"
        r"alimentatore|batteria$|cavo scaldante|fascia termoelettrica|elettronica|bobina|elettromagnete|convertitore|"
        r"fissacavo|fascetta per cablaggio|gateway|ripetitore|ricevitore|centralina|regolatore digitale|"
        r"cassetta (custodia|d'ispezione)|armadietto copricontatore|portello con telaio|gruppo controllo temperatura)",
    ]),
]
_MACRO = [(nome, icona, [re.compile(r) for r in regole]) for nome, icona, regole in MACRO]
ALTRO = "Altro"
ICONE = {nome: icona for nome, icona, _ in MACRO}
ICONE[ALTRO] = "punto"


def macro_di(nome, madre=None):
    """Le macro-categorie di una famiglia (anche piu' d'una), o [«Altro»]."""
    testi = [t.lower() for t in (nome, madre) if t]
    out = [m for m, _, regole in _MACRO if any(r.search(t) for r in regole for t in testi)]
    return out or [ALTRO]


if __name__ == "__main__":                      # elenca le famiglie che restano in «Altro» (e quante per macro)
    import collections
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import arricchimento  # noqa: F401  (.env)
    import psycopg2
    cur = psycopg2.connect(dbname=os.environ.get("PGDATABASE", "db_serio_finale"), user=os.environ.get("PGUSER", "postgres"),
                           host=os.environ.get("PGHOST", "localhost"), password=os.environ.get("PGPASSWORD") or None).cursor()
    cur.execute("SELECT f.nome, f.madre, count(m.codice) FROM famiglia f JOIN materiale m ON m.famiglia_id = f.id GROUP BY 1, 2")
    conta, altro, piu = collections.Counter(), [], 0
    for nome, madre, n in cur.fetchall():
        ms = macro_di(nome, madre)
        piu += len(ms) > 1
        for m in ms:
            conta[m] += n
        if ms == [ALTRO]:
            altro.append((n, nome))
    for m, n in conta.most_common():
        print("%6d  %s" % (n, m))
    print("\nFamiglie in piu' macro-categorie:", piu)
    print("In «Altro»: %d famiglie, %d articoli" % (len(altro), sum(n for n, _ in altro)))
    for n, nome in sorted(altro, reverse=True):
        print("  %5d  %s" % (n, nome))
