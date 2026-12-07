# -*- coding: utf-8 -*-
"""Famiglie COMUNI e TIPI: il tipo di prodotto che due cataloghi (o due righe dello stesso catalogo) chiamano in modo diverso
ma e' la stessa cosa (il «Tee» di Aquatechnik e il «Raccordo tee» di Air Control; le 83 famiglie «valvola» in 16 tipi). Lista
controllata e condivisa: si allunga a mano, una voce alla volta, solo quando i prodotti sono davvero dello stesso tipo.

Ogni voce: (nome della famiglia, regex sul nomeV2 in minuscolo [, regex sul nomeV1 in minuscolo] [, INCERTO | ANCHE(...)]).
La prima che combacia vince. Si applica a TUTTI gli articoli con nomeV2 (anche a quelli senza famiglia): e' la prima parola/le
prime parole del nomeV2 a dire che tipo di prodotto e'. «Ricambio X» senza una voce sua si guarda come «X» (classifica). Le varianti (ridotto, intermedio, 45°, 90°, con girello, chiuso,
aperto, modello PSF/DLF/LAF..., gamma Solar/Autoflow/Legiomix...) NON sono famiglie: restano nel nomeV2 e negli attributi.
  * regex sul nomeV1: quando il tipo e' scritto nella descrizione ma e' un attributo e quindi non e' piu' nel nomeV2 («bicono»,
    «a pressare», «per gas», «per diffusori»).
  * INCERTO: l'articolo va nel tipo piu' vicino ma non e' sicuro che sia quello (nella pagina: in giallo nel riquadro «Famiglie
    raggruppate in questo tipo»).
  * ANCHE("Tipo B", ...): indecisi tra due o piu' tipi -> l'articolo sta nel primo (famiglia_id) e ANCHE negli altri
    (tabella tipo_incerto); in giallo in tutti.

Si applica con  py -3.15 unisci_famiglie.py  (dopo proponi_famiglie.py --assegna, ripetibile quando si vuole).

Dubbi / non unite (di proposito)
  * «Collare»: in Aquatechnik sono collari dei sistemi a saldare/a pressare, in Air Control collari di fissaggio dei canali:
    due tipi diversi («Collare» e «Collare di fissaggio»).
  * «Valvola» generica: la valvola a sfera (acqua) non e' la valvola di mandata/ripresa (aria): le valvole sono unite solo per
    TIPO, mai per la sola parola «valvola». Le «Valvola mandata/ripresa con collarino» di Air Control restano come sono.
  * «Attacco a sella» (tubo dell'acqua) e «Stacco a sella» (canale dell'aria): stessa funzione, pezzi diversi.
  * «Kit», «Coppia», «Ricambio», «Gruppo»: parole generiche, non sono tipi; si guarda cosa viene dopo (Coppia collettori =
    Collettore, Coppia bocchettoni = Bocchettone, Ricambio cartuccia = Cartuccia...).
  * «Bocchettone» (raccordo a tre pezzi dell'acqua) e «Bocchetta» (diffusore dell'aria): falsi amici, mai insieme.
  * Caleffi: «Tee di bypass» (con ugello, per valvole di zona), «Tee Dirtmag», «Tee sdoppiatore» sono componenti, non
    raccordi a T; «Giunto antivibrante» e «Giunto estensibile» (per gas) non sono giunti di raccordo.
  * Air Control «Raccordo dritto piatto» (canale VMC tondo/piatto): pezzo dei canali dell'aria, non un raccordo idraulico.
Poco sicure ma unite (da confermare): Giunto (giunto filettato dell'acqua / giunto dei tubi rigidi isolati), Collettore (collettore
dell'acqua / collettore del plenum VMC), Curva e gomito (sono sinonimi: curva per i canali, gomito per i tubi).
"""
import re

INCERTO = {"incerto": True}


def ANCHE(*tipi):
    """Indecisi: l'articolo sta nel tipo della voce e ANCHE in questi."""
    return {"incerto": True, "anche": tipi}


# marche e modelli delle cassette WC nel nomeV1 di Giuseppe Tirinnanzi (servono a non prendere gli altri cataloghi)
CASS_TIR = (r"(?:pucci|catis|dora|aquastop|kariba|biblo|stir ?blitz|rios|angel|medusa|medea|valsir|diamante|topazio|zaffiro|"
            r"turchese|smeraldo|ivory|rubino|giada|river|tropea|winner|hidrobox|hydrobox|unibox|\bits\b|garda|europa|kristall|"
            r"acquastop|fluidmaster|\btrop\b|\beco\b|\bsara\b|\bdal\b|grohedal|slim|serie \"?75|serie 2000|\"2000\"|fidia|coes|\boli\b|oliver|new push|nuova push|p-?80|"
            r"cimm|tago|\bnoe\b|reno|colorado|nilo|marzia|\brex\b|jomo|ramo|tremolada|elettra|mida|export|\bidea\b|superdora|"
            r"pratika|eura|nautilus|eterna|futura|corallo|sorriso|faismilani|schwab|rigas|\bcbm\b|spagna|duo classic)")

COMUNI = [
    # ---- Flessibile divisa in tipi (2026-11-27, arricchimento/tipi/flessibile.py): i flessibili Tirinnanzi dei galleggianti e delle
    # cassette che stavano in «Galleggiante per cassetta WC» e in «Tubo (da precisare)» vanno tra i flessibili (tipo cassetta WC)
    ("Flessibile", r"^flessibile (?:angel|di collegamento galleggiante|per galleggiante)\b", r"^flessibile (?:angel/rios|di "
                   r"collegamento galleggiante rubinetto|per galleggiante \"coes\")", ANCHE("Galleggiante per cassetta WC")),
    ("Flessibile", r"^tubo flessibile (?:unibox|2004/2012)$", INCERTO),
    # ---- Famiglia madre «Curva / Gomito» divisa in tipi (2026-11-26): le regole qui sotto mettono ancora gli articoli in
    # «Curva / Gomito», poi unisci_famiglie.py li porta nei tipi con arricchimento/tipi/curva_gomito.py. La «Curva giratubo»
    # Giacomini R549P non e' un raccordo: e' una guida per curvare il tubo, come la «Guida a gomito» Tece.
    ("Supporto curva 90°", r"^curva giratubo\b"),
    # ---- Giuseppe Tirinnanzi (2026-11-26): ricambi e minuteria GTL (guarnizioni, ricambi per rubinetti e cassette WC di
    # molte marche, raccorderia in ottone, canotti, rosoni, pilette e sifoni, aeratori, doccette e flessibili, accessori per
    # lavatrice e scaldabagno, fissaggi, attrezzi e consumabili). Le regole guardano le parole del catalogo e quasi sempre il
    # nomeV1 (marche e modelli delle cassette: CASS_TIR qui sopra; «gomma», «Ø26x250», «lavatrice»...) per NON prendere gli
    # altri cataloghi (controllato con il diff codice|famiglia). Falsi amici (NON uniti): la «Batteria» Tirinnanzi e' la
    # batteria di SCARICO della cassetta WC (-> Valvola di scarico WC, come le «Batteria 240-333» Geberit), NON la batteria
    # elettrica del tipo «Batteria»; i «Galleggianti in para» della Serie «Palle otturatrici» sono gli otturatori della
    # batteria (giallo in Valvola di scarico WC), NON i galleggianti del rubinetto di carico; la «Catena» a perline/maglia
    # (tappi, pull) NON e' la catena delle pressatrici; i «Morsetti» in gomma per vasi/curve tecniche sono morsetti per
    # scarico (Bampi), NON i morsetti Fischer/Oter; il «Dado» in nylon per tubi lavatrice NON e' la bulloneria; la «Sonda
    # tubi concentrici» NON e' la sonda di temperatura; la «Pipetta» per lavatrice NON e' la pipetta scarico condensa; i
    # «Rubinetti a galleggiante» da 1/2" a 4" per cassoni/abbeveratoi/alte pressioni sono un tipo loro (NON il galleggiante
    # della cassetta WC); le «Cartucce ceramiche» sono di miscelatori/rubinetti (NON cartucce filtranti); il «Rompigetto» e' un
    # terminale come l'aeratore (Piana); i «Tubi scarico lavatrice» NON sono i tubi di scarico condensa (Tecnogas).
    # Tipi nuovi: Rubinetto a galleggiante per serbatoi, Sfera per rubinetto a galleggiante, Catenella, Raccordo flessibile
    # di scarico, Tubo per lavatrice, Valvola antiallagamento, Resistenza per scaldabagno, Anodo di magnesio, Termocoppia,
    # Flussometro / passo rapido, Prolunga per vitone, Asta per saltarello, Supporto per doccetta, Sturatore / disotturatore,
    # Raccordo per contatore, Spargiacqua per turca.
    # cassette WC: placche, pulsanti, leve, galleggianti, batterie/valvole di scarico, coperchi
    ("Placca di comando WC", r"^(?:placca|nuova placca|gruppo placca|gruppo placche|kit placca porta)(?!\w)",
     r"^(?!.*\b(?:orinato|copertura|protezione|murale))(?=.*(?:" + CASS_TIR + r"|anticondensa|2 pulsanti|due tasti|\btasto|"
     r"lucida 2008|sportello per cass|per cassette con kit|interna|esterna|completa))"),
    # controplacche Tirinnanzi: placca interna (tipo della madre «Placca di comando WC», 2026-11-27), anche cornice / telaio
    ("Placca di comando WC", r"^(?:controplacca|sottoplacca)(?!\w)", r"^(?:controplacca con (?:nottolini|viti)|sottoplacca stir)",
     ANCHE("Cornice / telaio per placca WC")),
    ("Cornice / telaio per placca WC", r"^(?:telaio (?:porta ?placca|portaplacca|interno placca|placca)|controplacca|sottoplacca|"
                                       r"supporto porta placca)(?!\w)", r"^(?!.*\b(?:duofresh|con leve l\.))"),
    ("Accessorio per placca WC", r"^(?:fissaggio placca|estensore fissa placca|kit registro placca|vite (?:fissa )?placca|"
                                 r"confezione due pezzi estensori|conf(?:ezione)? 2 pezzi fissaggi controplacca|"
                                 r"coppia viti (?:due principi|fissaggio supporto placca)|raccordo (?:m5|3/16\"?) placca|"
                                 r"squadretta per fissaggio oli|staffa fissaggio its|kit supporto regolazione)", INCERTO),
    ("Kit trasformazione per cassetta WC", r"^kit (?:trasformazione (?:placche|nuova push|serie 2000|aquastop)|rinnova)(?!\w)"),
    ("Pulsante di scarico WC", r"^(?:pulsante|pulsanti|tasto)(?!\w)", r"(?:" + CASS_TIR + r"|^pulsante pneumatico (?:incasso|per cassette|a pedale|compatibile)|\"pneu\"|cromato batteria|con prolunga \d cm|^tasto)"),
    ("Pulsante di scarico WC", r"^(?:comando pneumatico|serie di pulsante|pistoncino|polmone pneumatico|"
                               r"soffietto pulsante|camera d'aria per pulsanti|ventosa per pulsanti|seeger pulsante|molla pulsante|"
                               r"prolunga pulsante|boccol[ae] (?:interna |pulsante)|bullone pulsante|ghiera (?:pulsante|placca stir|dorata)|"
                               r"imbuto per pulsanti|kit molla stir|kit pneumatico oliver|rosone (?:pulsante|filetto(?! per eccentrico)|e boccol[ae]|"
                               r"con guarnizione|cromato \"cimm\"|filettato)|pastiglia|membrana per pulsanti|serie di membrana|"
                               r"tubo per pulsanti|gambett[oi]|blocco (?:pulsante|centrale))(?!\w)",
     r"^(?!.*\b(?:orinato|vasca|riscaldamento|on/off|curvatubo|flussometr|monolith|tipo\d|sigma|omega|geberit|ap1\d\d|twinline|topline|unifix|duofix|kombifix))"),
    ("Leva di scarico WC", r"^(?:leva (?:comando|pulsante|scarico|parziale|totale|per turchese|per cassetta|cassette)|"
                           r"gruppo leve?\b|gruppo supporto leva|blocco (?:leve|movimento leve)|ancoraggio blocco leve|perno leva|"
                           r"pull\b)", r"^(?!.*\b(?:valvola|miscelatore|deviatore|monolith|tipo\d|sigma|omega|geberit|ap1\d\d|twinline|topline|unifix|duofix|kombifix))"),
    ("Galleggiante per cassetta WC", r"^(?:rubinetto a galleggiante|rubinetto galleggiante incasso|rubinetto gall)",
     r"\b(?:cassett[ae]|wc|catis|pucci|dora|ramo|jomo|fluidmaster|stir blitz|kariba|cbm|cimm|coes|garda|reno|tago|noe|nilo|"
     r"colorado|europa|kristall|oli one|rex|serie \"75|jolly|incasso|compact)"),
    ("Galleggiante per cassetta WC", r"^(?:rubinetto (?:arresto line|attacco laterale|laterale|per cassette|con prolunga per cassette)|"
                                     r"gruppo galleggiante|kit (?:galleggiante|aggiornamento galleggiante|gruppo livello|attacco acqua)|"
                                     r"blocco porta galleggiante|supporto galleggiante|flessibile (?:per galleggiante|di collegamento "
                                     r"galleggiante)|asta livello|astina per galleggiante|galleggiante (?:fluidmaster|\"jolly|polistirolo|"
                                     r"\"pucci\"|con astina)|membrana per \"fluidmaster|sfera galleggiante catis|batteria fluidmaster|"
                                     r"valvola di carico|kit gruppo sopravanzo|rubinetto ottone (?:1/2\" con supporto|attacco laterale)|"
                                     r"rubinetto ottone per cassette)",
     r"(?:" + CASS_TIR + r"|t2|attacco acqua \"new|laterale|line|per cassette|^supporto galleggiante$|^astina per galleggiante|"
     r"collegamento galleggiante|polistirolo|supporto politene)"),
    ("Rubinetto a galleggiante per serbatoi", r"^rubinetto a galleggiante\b",
     r"alte pressioni|silenzios|asta piatta|asta regolabile|copiglie|abbeveratoi|sicilia|asta deformabile|inox 304"),
    ("Sfera per rubinetto a galleggiante", r"^(?:sfera|reggisfera)(?!\w)",
     r"^(?:sfera (?:acciaio|in plastica|plastica|rame|moplen|\"kombi\")|reggisfera con vite)"),
    ("Valvola di scarico WC", r"^(?:batteria (?:per cassett|ramo|scarico|pneumatico|\"pucci|catis|export|\"unibox|cassetta alta|"
                              r"piletta|cassette)|gruppo (?:valvola|batteria|guida batteria|comando scarico|sollevamento|sfera)|"
                              r"valvola (?:di scarico|scarico|chiusura|completa|pneumatico|\"sara|tropea|pratika|mezzasfera|"
                              r"universale diamante|eterna|grohedal|per batterie|sc\.)|kit (?:valvola|aggiornamento valvola|asta|"
                              r"telaio valvola)|aggiornamento valvola|servovalvola|pistone per valvola|testina valvola|"
                              r"sed[ei] estraibil[ei]|meccanismo sollevamento|asta (?:sollevamento|fissaggio batteria|e valvola|\"garda\")|"
                              r"sfera (?:con tirante|pucci)|telai?o? guida ?sfera|telai guidasfera|piletta (?:cassetta|oli74)|"
                              r"tubo (?:silenziatore|risciacquamento)|cappellotto sollevamento|forcella e funghetti|ancorina|"
                              r"vaschetta pucci|staffa sostegno|bobina per batterie|inserto (?:inox piletta|vecchie sedi))",
     r"(?:" + CASS_TIR + r"|^valvola di scarico$|per batterie|chiusura pulsante|wc|batteria|incasso \d+ litri|2009/2010|"
     r"cassetta|monoblocco|sopravanzo|sede estraibile|silenziatore|risciacquamento|sollevamento|vecchie sedi|inox piletta)"),
    ("Valvola di scarico WC", r"^(?:galleggiante (?:in para|para)|sfera calibrata|flap|piattello|membrana(?: per batterie|$)|"
                              r"valvola gomma con piattello)",
     r"^(?:galleggiante (?:in )?para|sfera calibrata|flap|piattell\w* para|membrana (?:para|per batterie)|valvola gomma)"),   # tipi/cassetta_wc.py
    ("Valvola di scarico WC", r"^(?:tubo (?:tp|troppo|troppopieno)|tubetto troppopieno|forcella troppopieno)(?!\w)"),   # tipi/cassetta_wc.py
    ("Campana di scarico WC", r"^campana (?:complet[ao] unibox|kariba)(?!\w)"),
    ("Coperchio per cassetta WC", r"^(?:coperchio (?:cassetta corallo|super|superduo|topazio|bianco biblo|\"kariba|\"super|"
                                  r"ispezione per cassetta)|finestra trasparente|sportello (?:completo|pucci|forato|comp)|"
                                  r"saltarello sportello|serie di viti e dadi per sportelli|confezione sara sportello)"),
    ("Flussometro / passo rapido", r"^(?:passo rapido|valvola passo rapido|piastra passo rapido|pistone mamoli|kit trasformazione "
                                   r"(?:passo rapido|flussometro)|pulsante (?:per )?(?:plastica )?.*flussometr)",
     r"passo rapido|flussometr|mamoli"),
    # tubi di cacciata, canotti e raccordi per WC
    ("Tubo di cacciata", r"^(?:tubo (?:bianco|cromato|componibile|scomponibile|cacciata|a \"l\"|per cassetta|esterno per turca|"
                         r"scarico incasso)|tubo telescopico inclinato|raccordo .*orinatoi)",
     r"^(?:tub[oi] (?:bianc|cromat|componibil|scomp|cacciata incasso 40|a \"l\"|per cassetta a zaino|esterni? per turca|scarico incas|"
     r"telescopic)|raccordo .*orinatoi)(?!.*\b(?:monolith|tipo\d|sigma|omega|geberit|ap1\d\d|twinline|topline|unifix|duofix|kombifix))"),
    ("Canotto per WC", r"^(?:canotto (?:concentrico|eccentrico \d\dx|\"pucci\"|prolunga 26|eccentrico bianco|per diffusori)|"
                       r"rosone eccentrico|kit canotto)", r"^(?!.*\b(?:telescopico|prolungato$))", INCERTO),
    ("Morsetto per scarico", r"^morsetto\b(?! (?:ottone|doppio per aste|\"easyroll\"))",
     r"^morsetto (?:gomma|in gomma|bianco|nero|per (?:vasi|curve|turche)|\"mezzoring|maggiorato|wc ideal|universale|conico|"
     r"combinato|medusa|g\. )"),
    ("Manicotto per WC", r"^(?:giunto (?:per scarichi|eccentrico scarico|snodato scarico|regolabile scarico|valvola antitopo|"
                         r"prolungato)|eccentrico wc|scarico wc (?:eccentrico|\"collocigno\")|manicotto (?:eccentrico|antitopo|"
                         r"per scarichi wc|gomma antitopo)|raccordo (?:eccentrico (?:scarico )?wc|diritto scarico wc)|"
                         r"imbuto (?:tipo|doppio foro))(?!\w)",
     r"wc|scarich|braghe|90/110|imbuto (?:para|doppio)"),
    ("Manicotto per WC", r"^manicotto (?:gomma|per scarichi)(?!\w)", r"^manicotto (?:gomma|per scarichi)", INCERTO),
    ("Prolunga per scarico", r"^prolunga (?:per scarich?i?|ridotta eccentrica|\"ti\" per canotti)(?!\w)",
     r"^prolunga (?:gomma|per scaric|ridotta|\"ti\"|plastica)"),
    ("Prolunga per scarico", r"^prolunga x (?:200|90)(?!\w)", r"^prolunga (?:plastica|.*antirisucchio)", INCERTO),
    ("Curva / Gomito", r"^curva (?:wc|scarico 90°|a traslazione)(?!\w)"),
    ("Riduzione", r"^riduzione (?:gomma|in gomma)(?!\w)"),
    ("Raccordo di transizione", r"^giunzione -pvc\b|^giunzione piombo", INCERTO),
    ("Rosone", r"^rosone (?:per scarichi|epdm|materiale plastico)(?!\w)"),
    # rubinetteria: cartucce, vitoni e loro parti, maniglie
    ("Cartuccia per miscelatore", r"^cartuccia (?:ceramica|deviatrica|deviatrice|termostatica)(?!\w)"),
    ("Cartuccia per miscelatore", r"^adattatore (?:zucchetti|da 8)(?!\w)", INCERTO),
    ("Vitone", r"^(?:vitone|valvolina esagon|cassetta vitoni|coppia di vitoni|kit vitone)", r"^(?!.*\bper art\.)(?!valvolina di)"),
    ("Prolunga per vitone", r"^(?:prolunga (?:vitone|per aste|per corpi)|asta (?:passo rapido|brocciata|l\. broccia)|"
                            r"inserto broccia|premistoppa per aste|kit 3 pezzi prolunghe aste)(?!\w)", r"broccia|vitoni|aste|passo rapido"),
    ("Maniglia", r"^(?:maniglia (?:per vitoni|broccia|cristallo|scarico vasca)|maniglietta|kit (?:con )?maniglia|"
                 r"placchetta (?:a graffa|per maniglie)|coppia di anelli)(?!\w)"),
    ("Leva / maniglia per miscelatore", r"^leva per cartucce\b"),
    ("Cappuccio", r"^cappuccio (?:universale|bordo|per rubinetto|f19)", INCERTO),
    # aeratori, rompigetto, doccia
    ("Aeratore", r"^(?:miniaeratore|frangigetto|assortimento (?:miniaeratori|12 aeratori))(?!\w)"),
    ("Aeratore", r"^(?:rompigetto|mini rompigetto)(?!\w)", r"^(?:rompigetto|mini rompigetto) (?!.*\bvalvol)"),
    ("Cartuccia per aeratore", r"^filtro aeratori\b"),
    ("Regolatore di flusso", r"^limitatore flusso\b", INCERTO),
    ("Snodo per aeratore", r"^snodo aeratori\b"),
    ("Riduzione", r"^assortimento 34 riduzioni\b", INCERTO),
    ("Cannuccia flessibile", r"^cannuccia \"spring\""),
    ("Deviatore per miscelatore", r"^(?:deviatore (?:a leva|canne lavello)|valvola deviatore)(?!\w)", INCERTO),
    ("Doccetta per cucina", r"^doccia (?:cucina|verticale per cucina)(?!\w)"),
    ("Doccetta", r"^(?:doccia (?:a pulsante|anticalcare|monogetto|trifunzione|monofunzione|cromata|pulsante)|doccettone|"
                 r"doccetta (?!per cucina|tipo economico)|doccetta$|kit doccetta|kit \"lavatesta\")"),
    ("Soffione doccia", r"^(?:doccia snodata|soffione)(?!\w)"),
    ("Asta doccia / gruppo saliscendi", r"^kit saliscendi\b"),
    ("Supporto per doccetta", r"^(?:supporto (?:a muro|fisso|incasso per doccette|per doccette|per docce|scorrevole)|"
                              r"scorrevole universale|forcella a muro|curva doccetta)(?!\w)", r"^(?!.*\b(?:canalina|tubi|unità))"),
    ("Accessorio bagno", r"^(?:portasapone|portasciugamani|portascopino|scopino|distributore per sapone|rullino portacarta|"
                         r"stendibiancheria|alzawater|reggitenda|pedana doccia|ribaltabile doccia|coprivite)(?!\w)"),
    ("Accessorio per box doccia", r"^(?:profilo (?:per battuta|paragocce|magnetico|verticale|curvo)|coppia di profili magnetici|"
                                  r"kit universale 5 profili|cuscinetto|carrucola|assortimento 110 cuscinetti|tenda doccia)(?!\w)",
     r"box|cuscinett|carrucol|tenda doccia|perno snodato|ricoperto|foro m4"),
    ("Profilo coprifuga", r"^kit (?:bordo-?vasca|angolari e terminali bordo vasca|bordo vasca)(?!\w)", INCERTO),
    ("Materassino disaccoppiante per sanitari", r"^pannello fonoassorbente\b", r"vasi e bidet sospesi"),
    ("Sedile WC", r"^sedile (?:water|copriwater)(?!\w)"),
    ("Cerniera per sedile WC", r"^(?:coppia di cerniere|accessorio (?:per fissaggio cerniere|m[68] per cerniere))(?!\w)"),
    ("Cerniera per sedile WC", r"^(?:coppia di supporti|cono centratura fissaggi)(?!\w)", r"con bulloni|kit di fissaggio|centratura",
     INCERTO),
    ("Gommino / blocchetto per sedile WC", r"^(?:paracolpi|kit paracolpi)(?!\w)"),
    # pilette, sifoni, tappi, griglie, canotti di scarico, rosoni
    ("Tappo per piletta", r"^(?:tappo (?:con catena|confezionato|con rosetta|con anello|con maniglia|universale|saltarello|"
                          r"copripiletta|per salterello|piletta|pilette|\"scattino\")|tapparello|tappomaniglia)",
     r"^(?:tappo (?:bianc|ner|pvc ø52|universale (?:ø|pilette|\"scattino|38-40|pvc)|saltarello|copripiletta|per salterello|pil|con maniglia)|tapparello|tappomaniglia)"),
    ("Catenella", r"^catena (?:perline|a maglia)(?!\w)"),
    ("Cestello per piletta", r"^cestello (?:per (?:lavello|vasche|sifoide)|altezza|inox per)(?!\w)"),
    ("Griglia per piletta", r"^(?:griglia (?:inox|per saltarello|lavello|basket)|griglietta|set griglia)(?!\w)"),
    ("Troppopieno per lavabo", r"^(?:set troppopieno|troppopieno per lavelli|borchia (?:per troppopieno|a specchio))(?!\w)"),
    ("Piletta passaparete", r"^(?:piletta (?:per cassoni|cilindrica)|raccordo (?:per cassoni|plastica bianca per cassoni|pp ff|"
                            r"ad espansione per serbatoi))(?!\w)", r"cassoni|serbatoi|cilindric|pp ff"),
    ("Piletta", r"^(?:piletta (?!passaparete|cassetta|oli74|per valvola|valvola|a pavimento)|saltarello$)",
     r"^(?:piletta|saltarell)(?!.*\b(?:pavimento|valvola))"),
    ("Sifone", r"^(?:sifone|sifurbo|parti incasso \"sifurbo\")(?!\w)", r"^(?!.*\b(?:raccogli condensa|filo pavimento|docce|gruppo sicurezza))"),
    ("Sifone", r"^scarico sifonato\b", ANCHE("Raccordo per lavatrice e lavastoviglie")),   # Tirinnanzi: sifoni per lavatrice
    ("Colonna di scarico per vasca", r"^colonna scarico vasca\b"),
    ("Asta per saltarello", r"^(?:astina|morsetto doppio per aste|morsetto$|manicotto per giunzione aste|nipplo per astine|pomolo)(?!\w)",
     r"^(?:astina|morsetto (?:doppio|ottone cromato)$|morsetto doppio per aste|manicotto per giunzione aste|nipplo .*astine|"
     r"pomolo)(?!.*\bgalleggiante\b)"),
    ("Vite per piletta", r"^vite (?:m6 per saltarelli|65 mm)\b|^vite .*pilette basket", INCERTO),
    ("Distanziale per piletta", r"^distanziale per piletta\b"),
    ("Canotto per scarico", r"^(?:canotto|kit canotti|curva (?:a 90°|a pipa|45°)|giunzione (?:per canotti|curve 90°|cromata|"
                            r"ottone cromato per canotti)|ti per canotti|bicchiere)(?!\w)",
     r"^(?:(?:canotto|kit canotti) .*(?:ø(?:2[4-9]|3\d|40)(?!\d)|\b(?:2[4-9]|3\d|40) ?x ?\d{3}\b|lucidat)|curva (?:a 90° "
     r"ø(?:2[4-9]|3\d|40)x\d{3}|a pipa ø|45° ottone)|giunzion\w* .*canotti|giunzione cromata curve|giunzione ottone cromato ø30|ti per canotti|"
     r"bicchiere (?:ottone|ridotto (?:ottone|ø\d\dx\d\d ottone)))"),
    ("Rosone", r"^(?:rosone|borchia copritubo|piastra (?:rettangolare|tonda)|fermarosone)(?!\w)",
     r"^(?:rosone (?:a scatola|acciaio|apribil|bianc|cromat|ottone|per canotti ø|ø\d+ ottone|plastica bianca per canotti|sottolavabo ø|foro (?:ovale|ø)|quadro|"
     r"\d+ mm|maggiorat|in ottone|universale doppio|2 pezzi|copridado|con alette|epdm|esagonale)(?!.*\b(?:ap1\d\d|manicotto|vasca|sifone|zincato|verniciato|modello))|borchia copritubo|"
     r"piastra (?:rettangolare ø\d\dx\d|tonda cromata)|fermarosone)"),
    ("Tappo", r"^(?:tappo (?:esagonale|femmina|maschio|di prova|con rosone|rosone|per curve|per sifoni|a espansione|ad espansione|"
              r"grigliato)|tappo$|supertappo|copriforo)(?!\w)",
     r"^(?:tappo (?:esagon|femmina|maschio|di prova|ø|con rosone|rosone|per curve|pvc per sifoni|a espansione|ad espansione|"
     r"grigliato|polipropilene)|supertappo|copriforo)"),
    ("Coperchio per piletta", r"^coperchio\b", r"^coperchio (?:acciaio|ottone)", INCERTO),
    # lavatrice
    ("Tubo per lavatrice", r"^tubo (?:carico|scarico|lavatrice|pvc carico|per scarico lavatrice)(?!\w)", r"lavatr"),
    ("Raccordo per lavatrice e lavastoviglie", r"^(?:scarico (?:lavatrice|sifonato|doppio)|raccordo (?:doppio|doppio di carico|rapido abs)|"
                                               r"curva (?:con dado|doppio diametro|180°|ottone cromato con dado|scarico condensa)|"
                                               r"doppio raccordo|portagomma (?:doppio scarico|con dado girevole)|placca .*per sifoni|"
                                               r"piastra .*per scarico|manicotto (?:per canotti con|filettato per tubi scarico)|"
                                               r"dado in nylon|gomito con tappo|prolunga mf|pipetta|raccordo .*per scarico|"
                                               r"nipplo lavatrice)",
     r"lavatrice|lavastoviglie|asciugatrice|lavast|^pipetta ø3/4|portagomma ø8/10 con dado girevole|^curva ø8/16|"
     r"^gomito con tappo abs", INCERTO),
    ("Valvola antiallagamento", r"^valvola .*\bwater block\b|^valvola water block"),
    ("Anticalcare", r"^decalcificatore\b", r"magneti", INCERTO),
    # rubinetti e valvole
    ("Rubinetto per lavatrice", r"^rubinetto (?:per lavatrice|lavatrice|a sfera per lavatrice)(?!\w)"),
    ("Rubinetto di arresto", r"^(?:rubinetto sottolavabo|mini rubinetto a squadra|squadretta (?:curva stampata|sottolavabo|calotta|"
                             r"con flangia))(?!\w)", r"^(?:rubinetto sottolavabo (?:tondo|con attacco)|mini rubinetto|squadretta)"),
    ("Rubinetto di arresto", r"^rubinetto (?:per contatori|a sfera con filtro)(?!\w)", r"contatori acqua|con filtro e snodo|filtro calotta",
     INCERTO),
    ("Rubinetto di scarico", r"^rubinetto scarico caldaia\b"),
    ("Valvola da incasso", r"^rubinetto ad incasso\b", r"con cappuccio", INCERTO),
    ("Valvola a sfera", r"^(?:rubinetto idranti|rubinetto portagomma sfera|doppio rubinetto a sfera)(?!\w)", INCERTO),
    ("Rubinetto di erogazione", r"^(?:rubinetto|bocca (?:erogazione|in bronzo))(?!\w)",
     r"^(?!.*\b(?:scarico|intercettazione|manometro|portamanometro|arresto|incasso|sinistro|destro|premi|refrigerante|elettronico|"
     r"galleggiante|sottolavabo|uscita|manopola|automatico|led|optional|sottolavello|osmosi|new|via|sae|unità|split|carica))"
     r"(?=.*\b(?:collocigno|leva clinica|trieste|bocchello|"
     r"marziano|a squadra|3 vie.*maniglia|due attacchi|doppi[oa]?|inclinat|riempibottiglia|snodo|scaldabagno|girello|terminale stampato|"
     r"chiavetta e portagomma|vitone 1/4|a pulsante|artistic|canna|erogazione vasca|per fontane|ottone cromato ø1/2\"$))", INCERTO),
    ("Miscelatore lavello", r"^(?:gruppo (?:lavello|per lavello|monoforo lavello)|monoforo maniglia unica|miscelatore sottoboiler)(?!\w)",
     INCERTO),
    ("Canna per rubinetto", r"^canna (?:lavello|monoforo|rovesciata|\"s|\"l\"|due pieghe|universale|per lavelli)"),
    ("Gruppo di sicurezza", r"^valvola (?:per scaldabagno|scaldabagno|boiler)(?!\w)", INCERTO),
    ("Valvola di fondo", r"^valvola (?:fondo|tipo fiat)(?!\w)", r"fondo tubolar|tipo fiat"),
    ("Valvola di ritegno", r"^valvola \"novara\"", INCERTO),
    ("Valvola antiriflusso", r"^valvola antiritorno\b", r"^valvola antiritorno ø\d\d$", INCERTO),
    # scaldabagno
    ("Resistenza per scaldabagno", r"^resistenza\b", r"\d+ W\b|scaldabagno|ariston|piegat"),
    ("Anodo di magnesio", r"^anodo\b", r"magnesio"),
    ("Termocoppia", r"^termocoppia universale\b"),
    ("Termostato", r"^termostato (?:\"thermowatt\"|con (?:sicurezza|regolazione)|per scaldabagni)", INCERTO),
    # raccorderia
    ("Raccordo per contatore", r"^raccordo\b", r"^raccord\w* .*\bcontatori (?:acqua|gas)\b|^raccordo contatori"),
    ("Ogiva", r"^bicono\b", r"^bicono ottone"),
    ("Raccordo eccentrico", r"^(?:eccentrico|coppia di eccentrici|coppia di colonnette|colonnetta)(?!\w)",
     r"^(?:eccentrico (?:ø\S+\"x\S+\" x \d|pesante|snodato|ø1/2\" lunghezza|ø1/2\"x2)|coppia di (?:eccentrici|colonnette)|"
     r"colonnetta vasca)"),
    ("Prolunga", r"^(?:coppia di retrogruppo|distanziatore)(?!\w)", r"^(?:coppia di retrogruppo|distanziatore (?:ø1/2\"|ø3/8\"|per gruppi))"),   # tipi/prolunga.py
    ("Tubetto di collegamento", r"^(?:tubetto|attacchino|attacco (?:pieghevole|acciaio esagono|esagono)|squadretta|curvetta tubo|"
                                r"tubo|curva)(?!\w)",
     r"^(?:tubett|attacchin|attacco (?:acciaio esagono|pieghevole)|squadretta (?:\d|con dado)|curvetta tubo rame|tubo rame cromato|"
     r"curva rame)"),
    ("Collare di derivazione", r"^(?:collare derivazione|presa a staffa)(?!\w)"),
    ("Fascia di riparazione", r"^collare riparazione\b", r"riparazione tubi", INCERTO),
    ("Clip reggitubo", r"^fix-ring\b"),
    ("Collare di fissaggio", r"^(?:collare|staffa zincata per tubi)(?!\w)",
     r"^(?:collare (?:nylon|rame|bianco|semplice)|staffa zincata per tubi)"),
    ("Fascette", r"^(?:fascetta|morsetto \"easyroll\")", r"^(?:fascetta (?:stringitubo \d+-\d+$|acciaio ø|zincata ø|\"easyroll)|morsetto \"easyroll)|easyroll"),
    ("Mensola per lavabo", r"^(?:coppia di mensole|busta 4 mensoline|mensolone|rinforzo sottolavello)(?!\w)",
     r"reggilavabo|ferro zincato|mensoline|mensolone|sottolavello"),
    ("Fissaggio per sanitari", r"^(?:mazzetta|bullone m8x75|coppia di bulloni|serie di fissaggio cassette|kit completo vaso muro)(?!\w)"),
    ("Kit tirante", r"^serie \d tirant[ei]\b"),
    ("Presa acqua / curvetta di raccordo", r"^presa acqua\b", r"per tubi|portadoccia"),
    ("Raccordo per lavatrice e lavastoviglie", r"^presa scarico\b", r"presa scarico (?:ottone|\d)", INCERTO),
    ("Spargiacqua per turca", r"^(?:spargiacqua|diffusore (?:pesante )?per turche)(?!\w)"),
    ("Regolatore di pressione per gas", r"^mini centralina gpl\b", INCERTO),
    ("Portagomma", r"^(?:raccordo (?:portagomma|curvo per pompa|diritto per pompe|doppio portagomma)|giunto per portagomma)(?!\w)",
     r"portagomma|per pompe?\b"),
    ("Attacco rapido", r"^raccordo rapido\b", r"^raccordo rapido ottone"),
    ("Raccordo flessibile di scarico", r"^(?:easyflex|flessibile|canotto bellow|braga|raccordo (?:a 95° easyflex|con dado$)|"
                                       r"manicotto (?:bianco|easyflex))",
     r"^(?:easyflex|flessibile (?:per scarich|compattabil|per scarico wc|wc compattab|\"bellow|ø1(?:\.1/[24])?\" x 650|"
     r"cromato dado|di scarico)|canotto bellow|braga .*flessibil|raccordo (?:a 95°|con dado ø1\"$)|manicotto (?:bianco ø40|"
     r"easyflex))"),
    ("Braga", r"^braga\b", r"^braga 90"),
    ("Tee", r"^(?:giunto a \"t\"|raccordo \"t\"|raccordo \"tee\")"),
    ("Raccordo a Y", r"^(?:giunto a \"y\"|y per tubi)(?!\w)"),
    ("Raccordo diritto", r"^giunzione (?:cromata )?calotta conica\b"),
    ("Curva / Gomito", r"^(?:applique|curva|curvetta|gomito|raccordo curvo)(?!\w)",
     r"^(?:applique|curva (?:90° (?:ø1/2|ottone)|ottone|mm|ø1/2\"|con bicono|con sede)|curvetta (?:ottone|cromata|ø1/2\" maschio)|"
     r"gomito (?:ottone|a compressione)|raccordo curvo (?:ottone|zama))(?!.*\b(?:lavatrice|lavastov|asciugatr|condensa))"),
    ("Calotta", r"^(?:dado conico|calotta)(?!\w)", r"^(?:dado conico cromat|calotta ottone cromat)"),
    ("Rosetta", r"^rondella\b", r"^rondella ottone", INCERTO),
    ("Nipplo", r"^nipplo\b(?! lavatrice)", r"^nipplo (?!lavatrice|per astine|nichelato per astine)"),
    ("Codolo per scarico", r"^codolo\b", r"\bpehd\b"),
    # attrezzi, consumabili
    ("Sturatore / disotturatore", r"^(?:sturabagno|sturalavabo|sturalavandino|sturavasi|sturatore|disotturatore|"
                                  r"pompa disotturatrice)(?!\w)"),
    ("Chiave", r"^(?:chiave|chiavetta)(?!\w)", r"^(?:chiave (?:a tubo|universale di montaggio|universale per aeratori m22|"
     r"provabrocce|di montaggio per aeratori rett)|chiavetta (?:quadro|per rubinetto))"),
    ("Tagliatubi", r"^tagliatubi da 3-22\b"),
    ("Smussatore", r"^smussatore tubi 32\b"),
    ("Sigillante", r"^(?:pasta sigillante \"|pasta locher|sigillante per filetti|aquakit|concretekit|stucco per sanitari|"
                   r"lino finissimo)"),
    ("Lubrificante", r"^grasso (?:barattolo|al )", r"^grasso"),
    ("Adesivo", r"^collante pvc per scarichi\b"),
    ("Disincrostante", r"^disincrostante anticalcare barattolo\b"),
    ("Nastro PTFE", r"^nastro\b", r"^nastro ptfe"),
    ("Nastro adesivo", r"^nastro (?:adesivo|segnaletico|fibravetro)(?!\w)", r"^nastro (?:adesivi|segnaletico (?:blu|giallo)|fibravetro 40)", INCERTO),
    ("Guaina corrugata", r"^guaina estens", INCERTO),
    ("Tubo", r"^tubo (?:per metano|per gpl|pvc per)", r"uni-cig"),
    ("Kit riparazione piatto doccia", r"^(?:kit riparazione ceramica|stick ritocchi|spray per riverniciare)(?!\w)", INCERTO),
    # guarnizioni (anche O-ring e assortimenti)
    ("O-ring", r"^(?:anello o-ring|o-ring|scatola (?:mignon|grandi) anelli|scatola o-ring|assortimento o-ring|anello or\d)",
     r"^(?:anello o-ring|o-ring|scatola (?:mignon|grandi) anelli|scatola o-ring|assortimento o-ring|anello or\d)"),
    # 2026-11-27 (Guarnizione divisa in tipi, arricchimento/tipi/guarnizione.py): serie, dischetti, scodellini, assortimenti e
    # giuntura in fogli sono guarnizioni (o il loro tipo «Assortimento di guarnizioni / giuntura in fogli»): non piu' in giallo;
    # restano gialle la calotta forata in cuoio e la gommatela nera (pezzo da tagliare?)
    ("Guarnizione", r"^(?:serie di guarnizioni|dischetto|scodellino|giuntura|scatola (?:di assortimento|assortimento|"
                    r"guarnizioni)|cofanetto|assortimento guarnizioni)(?!\w)",
     r"^(?:serie di guarnizioni|dischetto (?:per rubinetto|gomma)|scodellino|giuntura|scatola|cofanetto|assortimento guarnizioni)"),
    ("Guarnizione", r"^(?:calotta forata|gommatela (?:nera|con due tele))(?!\w)", r"^(?:calotta forata|gommatela nera)", INCERTO),
    ("Guarnizione", r"^anello 2\"$", r"^anello in gomma 2\"$", INCERTO),                # Geberit, ricambio senza compatibilita'
    ("Guarnizione", r"^(?:anello|calotta)(?!\w)", r"^(?:anello (?:gomma|sezione tonda)|calotta (?:in )?para)", INCERTO),
    ("Membrana per galleggiante", r"^membrana (?:per galleggiante|a innesto)(?!\w)", r"^membrana (?:para nera per galleggiante|a innesto)"),
    # coda: pezzi rimasti fuori dalle regole sopra (sempre con il nomeV1 del catalogo)
    ("Flessibile", r"^flessibile(?!\w)", r"^flessibile (?:doccia|cromato lunghezza|lunghezza \d+ cm|inox estensibile|inox m |"
                                         r"\"tedeschi\"|doppia graffatura|bicono|acciaio|con curva|monoforo|inox tubetto)"),
    ("Galleggiante per cassetta WC", r"^(?:flessibile angel|valvola rubinetto galleggiante|rubinetto con supporto|raccordo entrata|"
                                     r"raccordo tubo entrata)"),   # tipi/cassetta_wc.py
    ("Prolunga", r"^prolunga(?!\w)", r"^prolunga (?:ottone (?:cromato|lucido) (?:da )?ø|ø\S+ x \d|ø\S+\"x\S+\" (?:forata|non forata)|cromat[oa] (?:da )?ø|"
                                     r"da ø\S+ x|forat|non forat|"
                                     r"senza foro|cromo|rame cromato)"),
    ("Ghiera", r"^ghiera(?!\w)", r"^(?!.*\btof link)ghiera (?:abs|bronzat|con battuta ø\S+\"x|ottone|cromat\w* ø|ø\d\S*\"x|filetto fm)"),
    ("Collare di fissaggio", r"^staffa per tubi(?!\w)", r"^staffa zincata per tubi"),
    ("Resistenza per scaldabagno", r"^resistenza(?!\w)", r"\d+ w\b|scaldabagno|ariston|piegat|flangia ovale"),
    ("Piletta", r"^gattinara(?!\w)"),
    ("Regolatore di flusso", r"^(?:raccordo portata limitata|regolatore di flusso per tubo di cacciata)(?!\w)", INCERTO),
    ("Valvola di ritegno", r"^raccordo con valvola(?!\w)", r"non ritorno", INCERTO),
    ("Raccordo bicono", r"^raccordo con calotta(?!\w)", r"calotta conica", INCERTO),
    ("Raccordo per lavatrice e lavastoviglie", r"^(?:raccordo doppio di carico|scarico sifonato|scarico doppio)(?!\w)", INCERTO),
    ("Canotto per scarico", r"^giunzione (?:curve 90°|con fissaggio)", r"^giunzione (?:cromat\w* curve|ottone cromato ø30)"),
    ("Prolunga per vitone", r"^(?:asta brocciat|kit 3 pezzi)", r"broccia|aste"),
    ("Toglivalvole / estrattore", r"^(?:estrattore|set 2 estrattori)(?!\w)", r"^(?:estrattore (?:conico|universale faismilani|brevettato)|set 2 estrattori)", INCERTO),
    ("Materiale per saldatura", r"^(?:pasta saldante|verghetta stagno|pezza per saldatura|scatola stearina)(?!\w)"),
    ("Valvola di scarico WC", r"^(?:sede estraibile|telaio \"pucci\"|tampone sferico|testina valvola|pistone per valvola|"
                              r"asta e valvola|gruppo valvola complet|valvola con piattello|kit aggiornamento valv)"),   # tipi/cassetta_wc.py
    ("Coperchio per cassetta WC", r"^(?:coperchio biblo|finestra)(?!\w)", r"^(?:coperchio .*biblo|finestra trasparente)"),
    ("Placca di comando WC", r"^(?:placca|kit placca porta)(?!\w)", r"^(?:placca (?:abs cromo lucido trop|con telaio-rosone)|"
                                                                   r"kit placca porta mecc)"),
    ("Leva di scarico WC", r"^gruppo leva(?!\w)", r"eura"),
    ("Accessorio per placca WC", r"^(?:distanziatore (?:per cassetta|corto)|confezione 10 viti)(?!\w)", INCERTO),
    ("Cassetta di scarico WC", r"^cassetta reno(?!\w)"),
    ("Canotto per WC", r"^canotto eccentrico$", r"^canotto eccentrico bianc", INCERTO),
    ("Braccio doccia", r"^snodo per bracci(?!\w)", INCERTO),
    ("Doccetta", r"^disco forato per doccette(?!\w)", INCERTO),
    ("Maniglia", r"^manopola diam(?!\w)", INCERTO),
    ("Troppopieno per lavabo", r"^set tp(?!\w)", INCERTO),
    ("Griglia per piletta", r"^griglia$", r"^griglia acciaio"),
    ("Raccordo flessibile di scarico", r"^raccordo easyflex(?!\w)"),
    ("Attacco rapido", r"^raccordo rapido(?!\w)", r"^raccordo rapido abs", INCERTO),
    ("Curva / Gomito", r"^curvetta(?!\w)", r"^curvetta maschio/femmina per doccette", INCERTO),
    ("Prolunga per scarico", r"^prolunga per scarico(?!\w)", r"^prolunga per scarico wc tipo inclinato"),
    ("Raccordo eccentrico", r"^eccentrico(?!\w)", r"^eccentrico ottone", INCERTO),
    ("Rubinetto di arresto", r"^rubinetto sfera con filtro(?!\w)", INCERTO),
    ("Rubinetto di erogazione", r"^rubinetto prolungato(?!\w)", r"portagomma|bocchello", INCERTO),
    ("Pulsante di scarico WC", r"^boccola interna(?!\w)", r"pucci"),
    # articoli degli altri cataloghi (erano senza famiglia) nei tipi nuovi di Tirinnanzi (passo 7bis)
    ("Prolunga per vitone", r"^prolunga asta/vitone(?!\w)"),                                   # Giacomini H174C
    ("Prolunga per vitone", r"^allungamento lega per vitone(?!\w)", INCERTO),                  # Aquatechnik Fusio-Technik
    ("Raccordo per contatore", r"^raccordo per collegamento contatori(?!\w)"),                 # Giacomini R37
    ("Catenella", r"^catenella con maniglia(?!\w)"),                                           # Geberit
    ("Materiale per saldatura", r"^(?:decapante (?:eco)?gel|polvere disossidante|dissipatore di calore per saldature)(?!\w)",
     INCERTO),                                                                                  # Caleffi 6150-6152, Tecnogas Chill Gel
    # ---- Geberit (2026-11-26): moduli d'installazione Duofix/Combifix, cassette da incasso ed esterne, placche e comandi
    # per WC e orinatoi, AquaClean, sifoni e colonne vasca, multistrato FlowFit/ML/PushFit, scarico Silent-PP e PE, Pluvia,
    # attrezzi (pressatrici, saldatrici di testa ed elettrofusione), mobili e accessori bagno, ricambi. Falsi amici (NON
    # uniti): la «Bacinella» Geberit e' un pezzo della campana della cassetta, NON la bacinella raccogli condensa; lo
    # «Specchio per saldare» e' il termoelemento della saldatrice, NON lo specchio da bagno; l'«Imbuto» Pluvia e' il bocchettone
    # di scarico del tetto, NON l'imbuto di scarico delle valvole di sicurezza; la «Campana» Geberit e' la campana di scarico
    # della cassetta WC (con Bampi), NON la campana Caleffi; il «Pozzetto calpestabile» Pluvia NON e' il pozzetto portasonda;
    # la «Fascia termoelettrica» NON e' la fascia perimetrale; le «Leve» delle cassette NON sono le leve delle valvole;
    # «Unità di controllo» per orinatoi/rubinetti NON e' l'inverter per pompe; le «Ganasce» della saldatrice e quelle
    # dell'adattatore Silent-db20/imbuto Pluvia NON sono inserti per pressatrice; le «Curve ... per cassetta» sono tubi di
    # cacciata, il «Cannotto» della cassetta NON e' il canotto di scarico del lavabo.
    ("Placca di comando orinatoio", r"^(?:comando (?:elettronico|pneumatico) per orinato[io]|placca di copertura per (?:orinatoio|"
                                    r"dispositivo orinatoi)|dispositivo elettronico risciacquo per orinatoi|comando pneumatico per orinatoi)",
     r"\btipo ?(?:01|10|40|50)\b|preda|orinato"),
    ("Placca di comando WC", r"^(?:placca (?:di )?comando|placca(?: 2 ?t(?:asti)?)?(?: expo)?(?: per art\.|$|,| \w+/)|placca personalizzabile|"
                             r"placca rivestito|placca \+telaio|placca elettronica|dispositivo elettronico (?:wc|a batteria|automatico|"
                             r"comando distanza|via radio)|placca 2 tasti|placca 2t|placca expo|con stop)",
     r"\b(?:sigma|omega|kappa|twinline|tipo ?70)\s?\d*\b|300t|up320|alfa|expo|esposizione|duofix"),
    # placche cieche / di protezione: nella madre, dividi() di tipi/placca_wc.py le mette nel tipo «Placca cieca / di
    # protezione per cassetta WC» (in giallo le protezioni da cantiere / della batteria / per orinatoi; 2026-11-27)
    ("Placca di comando WC", r"^(?:placca cieca|placca (?:di )?protezione|protezione (?:cantiere|da cantiere|della batteria)|"
                             r"placca di copertura cieca|compensatori protezione)",
     r"\b(?:sigma|omega|kappa|unica|up\d{3}|tipo ?70|orinato|cassett|cantiere|batteria)"),
    ("Cornice / telaio per placca WC", r"^(?:telaio (?:di )?(?:fissaggio|copertura|portaplacca|per placca|scorrevole per modulo)|"
                                       r"telaio portaplacca|cornice(?: per placca di comando)?$|telaio fissaggio|sigma70 telaio)",
     r"\b(?:sigma|omega|kappa|unica|placca|tipo ?\d|300t|duofix)"),
    ("Accessorio per placca WC", r"^(?:kit prolunghe per placche|kit prolungamento placche|kit prolungato|nuovo kit di prolungamento|"
                                 r"kit (?:di )?adattamento (?:placca|ap\d|sigma|placche|per placca)|set (?:di )?viti antivandaliche|"
                                 r"fissaggio laterale antivandalico|artline kappa kit distanziali|set adattatore sigma)"),
    ("Pulsante di scarico WC", r"^(?:comando pneumatico(?! per orinato)|pulsante (?:comando pneumatico|pneumatico)|comando manuale|"
                               r"dispositivo pneumatico pedale|tast[oi] (?:di )?(?:comando|risciacquo)|tasto sigma|tasti omega)",
     r"\b(?:sigma|omega|kappa|tipo ?\d+|ap\d{3}|up\d{3}|cassett|twico|monolith|unica)\b|pneumatic|placca|risciacquo|pedale|tast"),
    ("Pulsante di scarico WC", r"^(?:pulsante (?:completo|colore|cassetta|con telaio)|ricambio comando a pedale|"
                               r"pern[oi] (?:di )?(?:comando|regolazione)|set perni|"
                               r"ricambio pulsante|set di adattatori per comando pneumatico|membrana a soffietto comando pneumatico|"
                               r"involucro incasso per comando pneumatico|anello di fissaggio per comando pneumatico|set da 10 pz molle|"
                               r"molle? per tast|mola per tasto|acciaio tasto twico|pulsanti monolith)",
     r"\b(?:sigma|omega|kappa|tipo ?\d+|ap\d{3}|up\d{3}|cassett|twico|monolith|unica)\b|pneumatic|placca|risciacquo|pedale"),   # tipi/cassetta_wc.py
    ("Sollevatore per cassetta WC", r"^(?:sollevatore|sigma70 sollevatore|supporti? (?:del |dei )?(?:sollevatore|soll)|supporti sollevatore|"
                                    r"supporto (?:con )?(?:dispo|dispositivo)|supporto delle leve con dispositivo|supporto dispositivo di "
                                    r"sollevamento|dispositivo (?:di )?sollevamento|leve e dado per sollevatore)",
     r"\b(?:sigma|omega|kappa|unica|twico|twinline|ap\d{3}|up\d{3}|monolith|tipo ?\d+|cassett|10\.800|110\.?\d{3}|140\.?301)"),
    ("Campana di scarico WC", r"^(?:campana|nuvo campana|ferma-?campana|bacinella|supporto (?:per )?campana|anello di tenuta sollevatore "
                              r"campana|anello per campana|kit staffe per campana)",
     r"\b(?:sigma|omega|kappa|unica|twico|twinline|ap\d{3}|up\d{3}|monolith|tipo ?\d+|cassett|10\.800|110\.?\d{3}|140\.?301)"),
    ("Galleggiante per cassetta WC", r"^(?:rubinetto (?:a )?galleggiante|galleggiante|supporto rubinetto galleggiante|piastra di supporto per "
                                     r"galleggiante|kit montaggio sotto parete galleggiante|codolo per galleggiante|leva posteriore per tipo)",
     r"\btipo ?3\d\d|impuls|cassett|monolith|rubinetto a galleggiante"),
    ("Membrana per galleggiante", r"^(?:membrana(?:,)? (?:per )?rubinetto (?:a )?galleggiante|membrana a stantuffo)"),
    ("Leva di scarico WC", r"^(?:leva(?: e forcella)?(?: di comando)?(?: per (?:cassetta|sigma|tipo))?|leve (?:cassetta|per monolith)|supporto "
                           r"(?:delle )?leve?|forcella(?: d'interruzione| interruzione)?$|forcella d'interruzione|stanghette)",
     r"\b(?:sigma|omega|kappa|ap\d{3}|tipo ?\d+|monolith|cassett|topline|unica|sollevatore)", INCERTO),
    ("Coperchio per cassetta WC", r"^(?:coperchio (?:completo|con tast|superiore cassetta|tasto|ap\d)|coperchio$|cappa(?: di copertura)?$)",
     r"\b(?:ap\d{3}|cassett|tast|123\.300)"),
    ("Cestello per valvola di scarico WC", r"^(?:cestello (?:per (?:cassetta|batteria)|di fondo))"),
    ("Valvola di scarico WC", r"^(?:batteria (?:di )?risciacquo|batteria 240-333|supporto twico|supporti? per twico|distr\. risciacquo)"),
    ("Kit trasformazione per cassetta WC", r"^(?:kit trasformazione doppio tasto|twico kit sost|kit sost\. trasf|conversion kit for dual|"
                                           r"riduttore volume risciacquo)"),
    ("Cassetta di scarico WC", r"^(?:cassetta (?:di risciacquo|da incasso|incasso|alta|esterna)|cassetta$)",
     r"\b(?:sigma|omega|ap\d{3}|publica|monoblocco|duofix|combifix)"),
    ("Telaio per sanitari sospesi", r"^(?:modulo (?:installazione|d'installazione|per (?:wc|vaso|lavabo|bidet|orinatoio|fissaggio accessori)|"
                                    r"lavabo|con (?:cassetta|dispositivo antiristagno))|elemento installazione parete doccia)"),
    ("Telaio per sanitari sospesi", r"^(?:montante|traversa|set 2 pz binari|barra di (?:supporto|sostegno)|set piedini di prolunga|piedi "
                                    r"duofix|prolunga per distanziatori|piastra (?:di )?montaggio universale|traversa di montaggio|"
                                    r"modulo per nicchia|pannello(?: per wc sospeso)?$|set ancoraggi a parete|set di fissaggi antitorsione|"
                                    r"set di fissaggio piede duofix|staffa di fissaggio per sistema duofix|telaio scorrevole per modulo|"
                                    r"nastro isolamento acustico|pasta sigillante per pannelli|viti per lastre in cartongesso|kit montaggio "
                                    r"(?:combifix|duofix)|kit per strutture leggere|kit viti di fissaggio duofix|set fissaggi muro per duofix|"
                                    r"dotazione completa)", r"duofix|combifix|up320|109\.760|nicchia|cartongesso|ancoraggi|antitorsione|"
                                                          r"sigma8|strutture leggere|binari|montante|traversa|pannell"),   # tipi/cassetta_wc.py
    ("Modulo sanitario", r"^(?:monolith (?:vaso|bidet|per vaso)|monolith 2 coperchio|coperchio (?:completo )?monolith|coperchio monolith|"
                         r"superfici laterali monolith|unit elettrica completa monolith|profilo alluminio monolith|tappino laterale "
                         r"monolith|vetro nero monolith|set trasformazione plus)", r"monolith"),
    ("Vaso WC", r"^(?:wc sospeso|vaso sospeso|ceramica sospesa|aquaclean (?:mera|tuma|sela|alba)[\w ]*(?:sospeso|wc/bidet|solo per)|"
                r"wc curva-p|vaso in ceramica per aquaclean|ceramica per set aquaclean)"),
    ("Sedile WC", r"^(?:anello sedile|sedile|tuma sedile|cover per sedile vaso|q3 sedile|500 sedile|join sedile)"),
    ("Cerniera per sedile WC", r"^(?:kit (?:di )?cerniere|set (?:di )?cerniere|cerniere (?:per|pe|aquaclean)|easy/quinta kit cerniere|"
                               r"q3 kit cerniere|easymount set copri cerniera|ammortizzatore(?:$| dx| sx)|sela 8000 ammortizzatore)"),
    ("Gommino / blocchetto per sedile WC", r"^(?:set (?:\d+ )?gommini|kit paracolpi|set paracolpi|pozzi set gommini|q3 set gommini|"
                                           r"colibr set gommini|gommini)"),
    ("Accessorio per WC bidet", r"^(?:kit allacciamento idrico|set (?:per )?allacciamento idrico per cassetta|set allacciamento idrico per "
                                r"orinatoio|tubo flessibile per cassett|cavo elettrico schuko|decalcificante|set pulizia vaso|modulo di "
                                r"interfaccia|pannello (?:comando|parete)|portatelecomando|telecomando|classic telecomando|design cover|"
                                r"cover design|copertura (?:per aquaclean|di protezione per aquaclean)|cover copertura sedile|unità "
                                r"funzionale per|unit funzionale|parte funzionale|ugello|erogatore|filtro carboni attivi|set 2 filtri|"
                                r"connessione (?:idrica|y)|set connessione|set raccordi per connessione|aquaclean 8000/8000\+|alba/sela "
                                r"sq curva di cacciata|copertura per erogatore|detergente|set braccio con erogat|adattatore per sedile su "
                                r"wc|spina elettrica|calotta per test|dispositivo sollevamento per wc|water connection|adduzione idrica|"
                                r"set design covers|kit montaggio sedile aq)",
     r"aquaclean|8000|sela|tuma|mera|alba|hytouch|ap-ctrl", INCERTO),
    ("Aspiratore WC", r"^(?:modulo aspirazione e igienizzante|bocchetta sigma|stick igienizzante|carrello (?:con filtro )?per duofresh|"
                      r"sede del carrello per duofresh|scatola di montaggio esterna duofresh|set montaggio grezzo per il sistema "
                      r"duofresh|sottoplacca duofresh|imbuto contenitore duofresh|aspiratore parte superiore|carrello con filtro)",
     r"duofresh|aspiratore", INCERTO),
    ("Orinatoio", r"^orinatoio (?:con|per)\b"),
    ("Rubinetto elettronico per lavabo", r"^(?:rubinetto (?:l\.\d+ )?(?:parete|pianale|elettronico)|rubinetteria a parete|unità funzionale "
                                         r"rubinetto|unitàfunz|unità di controllo rubinetto|sensore elettronico rubinetto|kit per montaggio "
                                         r"grezzo rubinetto elettronico|snodo per rompigetto rubinetteria|brenta snodo)",
     r"piave|brenta|tipo ?185|rubinett"),
    ("Elettrovalvola", r"^(?:valvola (?:elettromagnetica|magnetica|elettrom\.)|solenoid valve|elettrovalvola accorciata)"),
    ("Alimentatore", r"^(?:trasformatore|set trasformatore|trasfor\. di allacciamento|alimentatore|kit montaggio in ceramica alimentatore|"
                     r"portabatterie)", r"^(?!.*\b(?:compreso cavo|elettronica wc|tece\w*)\b)"),
    ("Batteria", r"^(?:batteria al litio(?: da \d| cr-p2| \d+ ?v\b|$)|accumulatore agli ioni)"),
    ("Elettronica", r"^(?:elettronica|set elettronico completo|sensore (?:elettrico|elettronico)|hytronic sensore|unit(?:à)? di controllo "
                    r"(?:per )?orinatoio|kit (?:dispositivo elettronico|comando elettronico) (?:per )?orinato|set per comando elettronico per "
                    r"orinatoio|ap ctrl|cavo (?:alimentazione|di alimentazione)|scatola elettrica|finestrella per dispositivo|kit per "
                    r"montaggio (?:dispositivo elettronico|incasso dispositivo riscaldamento)|pulsante per dispositivo riscaldamento)",
     r"^(?!.*\btece)(?=.*(?:\bsigma|\btipo|up320|orinato|preda|narva|hytronic|aquaclean|\bwc\b|placca|dispositiv|12 v|230))", INCERTO),
    ("Accessorio bagno", r"^(?:portasalviette|porta salviette|set contenitori magnetici|gomma per la pulizia)"),
    ("Specchio bagno", r"^(?:specchio (?:ingrand|contenitore)|lampada led per specchio|set (?:di )?ante (?:per )?(?:mobile )?specchio|set ante "
                       r"per specchio|sigma80 ricambio specchio|fissaggio regolabile per specchio|set luci superiore mobile specchio|"
                       r"trasformatore luce mobile specchio|option specchio)", r"specchio"),
    ("Mobile bagno", r"^(?:anta per|frontale cassetto|set (?:di )?frontali cassett|struttura cassetto|ripiano|top per mobile|piano (?:per|vetro "
                     r"per) mobile|set inserti cassetto|set (?:di )?guide cassetto|maniglia mobile|cerniera (?:anta mobile|per mobile)|piastra "
                     r"attacco cerniera anta|meccanismo push-pull|fissaggio per (?:mobile|elemento laterale|scaffale|mensola)|piedini per "
                     r"mobile|mensola centrale vetro per mobile|presa corrente per mobile|prof\. scor\.|set barre reg\. cassetto|set di pioli|"
                     r"kit placchette logo|mobile \d|sq mobile|set di cover per cassetto|set ganci per mobile|set fissaggio per mobile|"
                     r"set frontale con maniglia|selnova sq mobile|frontale cassetto l90)", r"icon|acanto|selnova|smyle|raggio|option|mobile|"
                                                                                       r"cassett|ripian|anta|one"),
    ("Kit riparazione piatto doccia", r"^(?:kit riparazione per piatti doccia|melua kit riparazione|dischetto per riparazione)"),
    ("Piatto doccia", r"^set piedini (?:\d traverse|bassi per piatto doccia)", INCERTO),
    ("Colonna di scarico per vasca", r"^(?:colonna vasca|accessori completamento (?:per )?colonna vasca|kit completo (?:accessori e ugello "
                                     r"erogazione colonna vasca|sifone vasca)|set vasche per sistema a rotazione|kit sost\. manopola completo "
                                     r"colonna|it estet\. sifone vasca|kit di erogazione sifone vasca|tubo ad immersione per colonna vasca|"
                                     r"pulsante per colonna vasca|t\. piletta per colonna vasca)"),
    ("Coperchio per piletta", r"^(?:copertura (?:piletta|per sifone doccia|con agganci lunghi per sifone)|cover piletta|copripiletta|"
                              r"citterio copripiletta|coperchio con valvola per troppopieno|coperchio di chiusura per sifone)"),
    ("Tappo per piletta", r"^(?:tappo (?:piletta|e copertura per piletta|per piletta|cover piletta|con guarnizione per colonna vasca|a "
                          r"catenella)|tappo e rosone|tappo pil\.)"),
    ("Griglia per piletta", r"^(?:griglia (?:per (?:orinatoi|piletta|scarico|sifone)|con|design|avvitabile|antiscippo|carrabile|di copertura|"
                            r"estr\.|senza viti|sifone doccia|ricambio fermacapelli)|portagriglia|senza m griglietta)",
     r"^(?!.*\btece)(?=.*(?:piletta|sifone|orinato|varino|filetto tondo|8 ?x ?8|10 ?x ?10|scarico doccia a pavimento|fermacapelli|"
     r"scarico a pavimento|design-fine))"),
    ("Griglia per canalina doccia", r"^(?:copertura (?:per canaletta doccia|scarico a parete|per scarico a parete|mod\. doccia)|cover per "
                                    r"canaletta|cleanline\d+ solo per esposizione)"),
    ("Canalina doccia", r"^(?:elemento (?:di )?connessione (?:per )?canalett|estensione imbuto scarico per canalette|prolunga verticale per "
                        r"canaletta|morsetto per canaletta|chiusure per canaletta|set chiusure finali per canaletta|filtro per canaletta|"
                        r"inserto a pettine per canaletta|anello di regolazione per cleanline|flangia con protezione cleanline)",
     INCERTO),
    ("Pozzetto / piletta a pavimento", r"^(?:varino sifone a pavimento|sifone per docce a filo pavimento|inserto sifone per scarico varino|"
                                       r"isolamento anticondensa per scarico varino|imbuto di scarico per scarico pavimento|prolunga imbuto per "
                                       r"scarico a pavimento|flangia (?:per scarico pavimento|a pressione per manto)|anello di regolazione "
                                       r"scarico pavimento|inserto a pettine per (?:scarico doccia|piletta)|prolunga piletta per scarico doccia|"
                                       r"lamiera di raccordo ad impermeabilizzazione|bordo piatto)", INCERTO),
    ("Imbuto per pluviale", r"^(?:imbuto(?! contenitore| di scarico)|corpo base imbuto|parafoglie|barriera al vapore per imbuto|disco di "
                            r"(?:fissaggio|funzionamento) per (?:barriera al vapore per )?imbuto|anello paraghiaia|inserto acustico per imbuti|"
                            r"kit troppopieno (?:di )?emergenza|piastra (?:allacciamento per manti|di fissaggio imbuto)|galletto di fissaggio "
                            r"parafoglie|set fissaggi parafoglie|guarnizioni per corpo di fissaggio imbuto|pozzetto calpestabile per pluvia|"
                            r"ganascia e guarnizione per imbuto)", r"pluvia|pluviale|manti|gronda|paraghiaia", INCERTO),
    ("Imbuto di scarico", r"^imbuto (?:con orlo e griglia|ovale|per art\.)", INCERTO),
    ("Canale portante per pluviale", r"^(?:canale portante|elemento di (?:congiunzione|sospensione) per barra pluvia|fissaggio supplementare "
                                     r"per pluvia|cuneo di bloccaggio)", r"pluvia|canale portante|cuneo"),
    ("Valvola di aerazione", r"^(?:valvola (?:di )?ventilazione|valvola di ventilazione erv)"),
    ("Terminale di ventilazione", r"^terminale aerazione\b"),
    ("Tubo di cacciata", r"^(?:tubo (?:cacciata|di risciacquo|risciacquo)|curva\b.*\bper cassetta\b|curva (?:di cacciata|di risciacquo)|"
                         r"cannotto|one cannotto|prolunga per curva di risciacquo|morsetto (?:ad innesto|in epdm per tubo risciacquo|per tubo "
                         r"risciacquo)|traversa risciacquo per orinatoio|spartiacqua)", r"cassett|risciacquo|cacciata|unica|"
                                                                                           r"orinato|spartiacqua|\bø4[45]\b|ø32", INCERTO),
    ("Manicotto per WC", r"^(?:manicotto per (?:wc|vaso)|one manicotto vaso|set (?:di )?allacciamento (?:per (?:wc|vaso)|in pe per wc|"
                         r"posteriore)|kit raccordo diritto per wc|raccordo di scarico (?:disassato|dritto) per vaso|monolith per vaso curva)"),
    ("Morsetto per scarico", r"^morsetto (?:per (?:curva tecnica|raccordo di scarico)|lamellare|ø\d)"),
    ("Rubinetto di arresto", r"^(?:rubinetto d'?arresto|rubinetto darresto|valvola d'?arresto|valvola darresto)"),
    ("Rubinetto di intercettazione", r"^(?:rubinetto (?:di )?intercettazione|rubinetto incasso con cappuccio|kit (?:prolunga per|ricambio sfera "
                                     r"per) rubinetto intercettazione|set (?:cappuccio|manopola) ricambio per rubinetto intercettazione|"
                                     r"manopola per rubinetto d'arresto|cartuccia rubinetto|ricambio corpo valvola incasso)",
     r"^(?!.*\b(?:serie|modello)\b)", INCERTO),
    ("Valvola di ritegno", r"^(?:valvola a ritegno completo per scarico|valvola di non ritorno per erogatore)", INCERTO),
    ("Riduttore di pressione", r"^valvola riduzione pressione", INCERTO),
    ("Adattatore per scarico", r"^(?:anello (?:riduzione|adattatore)|raccordo (?:verticale|a vite con nipple|eccentrico per sifone)|segmento "
                               r"verticale con diramazione|curva allacciamento|allacciamento entrata acqua|adattatore (?:sifone orinatoio|"
                               r"per piletta ibrida|per il collegamento apparecchi|risciacquo)|attacco d'entrata per orinatoi|porta "
                               r"gomito doppio)", INCERTO),
    ("Dado per sifone", r"^dado (?:\d\"? )?(?:con|completo|1\")", r"sifon|lavatrice|piletta|bordo", INCERTO),
    ("Troppopieno per lavabo", r"^troppopieno ad ingresso"),
    ("Raccordo di transizione", r"^(?:raccordo (?:di passaggio|di collegamento pe-)|raccordo transizione)"),
    ("Cartella / bocchello per flangia libera", r"^colletto\b"),
    ("Flangia libera / scorrevole", r"^flangia sciolta\b"),
    ("Flangia per collare", r"^flangia (?:(?:rettangolare|tonda) (?:due|2) fori|4 ?fori attacco)\b"),
    ("Collare di fissaggio", r"^(?:braccialetto|bracciale\b|collare (?:con|per)|coppella metallic|fissaggio punto fisso)",
     r"braccialett|bracciale|coppella|punto fisso|pluvia|zincat|silent|m8|m10|ø\d+\"f"),
    ("Collare di fissaggio", r"^collare$", r"^collare acciaio zincato ø\d+ mm m\d+, pluvia$"),   # 2026-11-27: non e' il collare a saldare
    ("Fascia termoelettrica", r"^fascia termoelettrica\b"),
    ("Raccordo adattatore", r"^(?:adattatore(?: filettato| terminale| con terminale| ø|$)|raccordo con (?:girello|dado per eurocono))",
     r"flowfit|pushfit|mapress"),
    ("Raccordo adattatore", r"^(?:raccordo con girello|raccordo eurocono)", r"polietilene|eurocono|bronzo|nichelato", INCERTO),
    ("Adattatore per collare", r"^adattatore zincato\b"),
    ("Tee", r"^t ff laterale\b"),
    ("Valvola a sede inclinata", r"^rubinetto arresto sede obliqua\b"),
    ("Pressatrice", r"^(?:pressatrice|valigia vuota pressatrice)"),
    ("Pinza / inserto per pressatrice", r"^(?:ganasc[ei](?! e guarnizione)|kit (?:\d )?ganasc|set ganasce|valigetta ganasce|cilindri di "
                                        r"pressatura|kit ganascia)"),
    ("Saldatrice di testa", r"^(?:saldatrice (?:di base|universal)|media saldatrice|universal saldatrice|specchio per saldare|supporto per "
                            r"specchio saldare|astuccio di cuoio per specchio|fresa pialla|lama (?:destr|sinistr|di ricambio per fresa)|"
                            r"coppia ganasce a morsa|componenti per saldatrice)", r"saldat|fresa|specchio|ganasce|kss"),
    ("Saldatrice per elettrofusione", r"^(?:saldatrice elettrica|set cavi di collegamento)", r"esg|saldatrice|fascia termoelettrica"),
    ("Tagliatubi", r"^(?:forbice per tubo multistrato|lama (?:per tagliatubi|rotonda per forbici)|set lame (?:x |per )?tagliatubi)"),
    ("Curvatubi", r"^(?:matrice per la curvatura|controforma per la curvatura|valigia (?:completa con attrezzo piegatubi|vuota vuota per "
                  r"piegatubi))"),
    ("Molla curvatubi interna", r"^molla piegatubi\b", r"lunghezza \d+ cm", INCERTO),
    ("Smussatore", r"^coltello per sbavatura\b", INCERTO),
    ("Raschiatubo", r"^set raschiatori circolari\b"),
    ("Valigetta", r"^(?:valigia vuota(?! pressatrice)|valigia con attrezzi|flowfit valigia vuota)", r"^(?!.*\baco 40)"),
    ("Calibratore", r"^dispositivo raccolta indicatori pressatura\b", INCERTO),
    ("Kit di fissaggio", r"^(?:set (?:di )?fissaggio|kit fissaggi regolabili|set viti (?:e tasselli|fissaggio)|eff3 kit fissaggio|"
                         r"supporto a piastra per fissaggio|bussola filettata per fissaggio vaso|fissaggio (?:vaso|completo)|squadretta di "
                         r"fissaggio|bidet supporto di fissaggio|staffa per armatura|500/join\(61 cm\)|set fissaggio "
                         r"(?:del sedile|orinatoio|per monolith)|attrezzi installazione vasi)", r"^(?!.*\btece)", INCERTO),
    ("Guaina impermeabilizzante", r"^foglio impermeabilizzante\b", INCERTO),
    ("Tubo isolante", r"^guaina isolante disaccoppiante\b"),          # tipo: tipi/tubo_isolante.py (acustica per scarichi)
    ("Dispositivo antiristagno", r"^(?:dispositivo antiristagno|protezione cantiere per dispositivo antiristagno)"),
    # 2026-11-27 (Collettore divisa in tipi): placche e manopole dell'unita' collettore Compact nelle loro famiglie (le altre
    # placche Compact sono gia' in «Placca»); il resto e' dell'unita' collettore per acqua potabile (tipo idrosanitari)
    ("Placca", r"^set placca con cappuccio per collettore\b"),
    ("Maniglia", r"^(?:set manopole per unit valvola intercettazione compact|manopole per collettore compact)\b"),
    ("Collettore", r"^(?:duplex compact|raccordo doppio per collettore compact|ricambio corpo valvola collettore)", INCERTO),
    # Geberit, ricambi scritti senza la gamma (nomi esatti o quasi: non prendono articoli degli altri cataloghi)
    ("Pulsante di scarico WC", r"^(?:comando manuale(?: completo)?$|pulsante rient\.|pulsant[ei] (?:completo|colore|cassetta)$|ricambio pulsante "
                               r"completo|tast[oi] di (?:comando|risciacquo)$|molla per tasto$|mola per tasto)", r"^(?!.*\bserie\b)"),   # tipi/cassetta_wc.py
    ("Sollevatore per cassetta WC", r"^(?:dispositivo di sollevamento(?: completo)?(?: per comando pneumatico)?$|sollevatore idraulico$|"
                                    r"leve e dado per sollevatore)"),
    ("Leva di scarico WC", r"^(?:forcella(?: d'interruzione| interruzione)?$|stanghette$|artline supporto delle leve)", INCERTO),
    ("Cassetta di scarico WC", r"^(?:supporto per cassetta est(?:erna)?\b|mono materiale fissaggio$)", INCERTO),
    ("Campana di scarico WC", r"^(?:campana (?:doppio risciacquo|ricambio)$|ferma-campana$|nuvo campana|anello (?:di tenuta sollevatore "
                              r"campana|per campana placche))", INCERTO),
    ("Galleggiante per cassetta WC", r"^(?:rubinetto galleggiante universale$|kit montaggio sotto parete galleggiante$|kit di guarnizioni "
                                     r"per rubinetto a galleggiante|adattatore eccentrico per att\. galleggiante)"),   # tipi/cassetta_wc.py
    ("Flessibile", r"^(?:flessibile(?: completo)?(?: (?:con )?(?:rinforzato|rivestimento|rivest\.|innesto senza attrezzi)| per (?:sigma|"
                   r"unica|rubinetto a galleggiante|attacco basso)| cassetta kappa| up720| valvola a sfera| \d{3}\.\d{3}| 3/8)|set "
                   r"flessibile$|flex sigma|doppio tubo (?:aria|per l'aria)|ap123/ap130 flessibile|artline flessibile)",
     r"^(?!.*\b(?:dn\d+|lunghezza \d+ mm|caldaia|contatori|rc)\b)"),      # 2026-11-27: non piu' giallo (tipo cassetta WC)
    ("Tappo", r"^(?:coperchietto di chiusura|cappuccio protezione per fine tubo|set cappucci di protezione|tappi (?:laterali|per kit in "
              r"acciaio inox)$|kit tappi copertura piastra)", INCERTO),
    ("Ispezione per tubo di scarico", r"^(?:coperchio (?:tondo per )?braga d'ispezione|coperchio chiusura braghe ispezione)", INCERTO),
    # rosoni Geberit (ricambi di cassette, colonne vasca, sifoni): dal 2026-11-30 il tipo lo sceglie tipi/rosone.py, niente giallo
    ("Rosone", r"^rosone (?:per (?:cassetta|colonna vasca|sifone vasca|manicotto)|di chiusura con guarnizione|colore$|premistoppa|"
               r"ricambio per canotto|p\. ta maniglia)"),
    ("Rosone", r"^rosetta$", r"^rosetta ø\d+, cromat"),   # Geberit «Rosetta Ø40» del sifone lavabo: NON la rosetta-rondella Fischer
    ("Rosone", r"^rosone/prolunga/cappuccio\b"),          # Giacomini H174B, come il rosone e cappuccio H174A
    ("Sifone", r"^(?:corpo sifone|vaschetta (?:morbida )?(?:per )?sifone|urinal trap)"),    # parti / sifone per orinatoio
    ("Guarnizione", r"^(?:kit (?:di )?guarnizioni|set (?:di )?guarnizion[ei]|guarnizone|ricambio sestra guarnizione)",
     r"^(?!.*\b(?:box|porta|cristallo|doccia)\b)", INCERTO),
    ("Placca di comando WC", r"^(?:placca comando monotasto|kappa50 placca|x expo plac|vetro sigma700|placca per art\. 110700)"),
    ("Placca di comando WC", r"^(?:placca (?:di )?protezione(?: completa)?$|placca cieca colore|placca protezione e )"),
    ("Cornice / telaio per placca WC", r"^(?:telaio di fissaggio (?:orizzontale|verticale|per comando pneumatico)$|telaio fissaggio (?:/|con "
                                       r"meccanismo)|elementi a basculante omega)", INCERTO),
    ("Pulsante di scarico WC", r"^(?:pern[oi] di comando|set perni di comando|perni di regolazione tasti|barra filettato per tasto placca|"
                               r"anello tenuta per comando pneumatico|telaio di fissaggio per comando pneumatico)"),   # tipi/cassetta_wc.py
    ("Prolunga per scarico", r"^(?:prolunga (?:per sifone|scarico per sifone|piletta per sifone|per canotto lavabo)|ricambio canotto per "
                             r"sifone)", INCERTO),
    ("Colonna di scarico per vasca", r"^(?:rosone p\. ta maniglia colonna|clou con piletta di scarico)", INCERTO),
    ("Raccordo adattatore", r"^raccordo 90° per allacciamento radiatore$", r"pushfit"),
    ("Manicotto", r"^pe manicotto innesto ridotto\b"),
    ("Curva / Gomito", r"^pe curva tecnica prolungata\b", INCERTO),
    ("Carica batteria", r"^carica batteria per pressatric"),
    ("Accessorio per WC bidet", r"^(?:coperchio (?:aquaclean|e cerniere ac5000|unit \(fino)|copertura per erogatore|erogatore(?: per "
                                r"sella)?$|ugello$|unitàfunz\.|adduzione idrica per dispositivo|ap ctrl mains)", INCERTO),
    ("Kit di fissaggio", r"^(?:kit viti di fissaggio$|viti fissaggio placca alfa|set viti ricambio per flangia|ric viti di regolazione|"
                         r"mollette fissaggio$|supporti aggiuntivi per ceramiche|chiave esagonale fissaggio eff3|clip di fissaggio sigma|"
                         r"forcelle di fissaggio copertura sifone)", INCERTO),
    ("Manicotto per WC", r"^(?:set allacciamento$|set allacc (?:inf|laterale)|set (?:di )?allacciamento (?:idrico monolith|1/2|da sotto)|"
                         r"monolith 114 set idrico|set attacco acqua completo per bidet|set idrico 2008|set per allacciamento idrico$|"
                         r"set supplementare per allacciamento idrico|set allacciamento idrico per orinatoio|raccordo di scarico "
                         r"disassato)", INCERTO),
    # ---- DAB Pumps (2026-11-26): circolatori, pompe in linea, pompe di superficie (autoadescanti, multistadio, centrifughe,
    # periferiche), gruppi di pressurizzazione (Esybox, Aquajet), pompe sommerse e sommergibili, parti idrauliche e motori
    # sommersi, stazioni di sollevamento, quadri, inverter e controllori, accessori. Il TIPO e' scritto dopo il modello nella
    # descrizione (nel nomeV1 va davanti). Falsi amici (NON uniti): il «Galleggiante» DAB (interruttore a galleggiante per
    # pompe) NON e' il galleggiante della cassetta WC; il «Serbatoio» a membrana per autoclave sta (in giallo) con il vaso di
    # espansione, NON con il serbatoio per reagenti; i «Kit controflange» delle pompe NON sono flange da tubo; il «Quadro
    # elettrico» di comando pompe ha un tipo suo.
    ("Circolatore", r"^circolatore\b", r"evosta|evoplus|, vs \d|bwo|vortex"),
    ("Pompa in linea", r"^pompa in linea\b"),
    ("Pompa autoadescante", r"^(?:pompa centrifuga autoadescante|pompa autoadescante)\b"),
    ("Pompa multistadio", r"^(?:pompa centrifuga multistadio|pompa multistadio)\b"),
    ("Pompa centrifuga", r"^(?:pompa centrifuga(?: periferica)?|pompa normalizzata monoblocco)\b", r", (?:ki|kps|kpf|nkm|nkp|jet\w*)\b|"
                         r"pompa centrifuga periferica"),
    ("Gruppo di pressurizzazione", r"^(?:gruppo (?:elettronico|autoadescante di) pressurizzazione|sistema elettronico (?:di )?"
                                   r"pressurizzazione|\d esybox\b)"),
    ("Pompa sommersa", r"^pompa sommersa\b"),
    ("Pompa sommergibile", r"^pompa sommergibile\b"),
    ("Parte idraulica per pompa sommersa", r"^parte idraulica\b"),
    ("Motore sommerso", r"^motore sommerso\b"),
    ("Stazione di sollevamento", r"^stazione di sollevamento\b"),
    ("Quadro elettrico per pompe", r"^quadro (?:elettrico|elettromeccanico|elettronico|di comando)\b", r"pompa|, e\d|e-box|ngpanel|"
                                   r"\bes\d|\bes \d|control box|\bcb\w* \d|quadro elettrico 1 pompa|esc plus|safe alert"),
    ("Inverter per pompa", r"^(?:inverter per pompa|unità di controllo)\b"),
    ("Controllore di pressione per pompe", r"^(?:regolatore elettronico senza cav|control-d controller|control as 1)"),
    ("Galleggiante per pompa", r"^(?:galleggiante (?:key|nfc|a bulbo)|contrappeso \d+gr per galleggiante)\b"),
    ("Soccorritore per pompe", r"^soccorrer\b"),
    ("Accessorio per Esybox", r"^(?:\d )?(?:esydock|esytwin|esywall|esytank|esy i/o|kit outdoor esybox|kit raccordi esytwin|kit "
                              r"giunzione vasche esytank|kit mandata ausiliaria esytank|vasca ausiliare per esytank|kit connessione "
                              r"esybox)\b"),
    ("Accessorio per pompa sommersa", r"^(?:kit tubo di raffreddamento|kit supporto orizzontale|kit filtro raffreddamento|kit "
                                      r"aspirazione per (?:divertron|versione)|kit nbb|kit sommersa divertron|kit installazione nbb|"
                                      r"kit vasca \d+lt nbb|kit catena con grillo|kit di compensazione|kit \d compensazione|"
                                      r"kit spessori|serbatoio ausiliario per divertron)\b"),
    ("Accessorio per pompa sommergibile", r"^(?:adattatore (?:fx )?(?:dispositivo|piede) di accoppiamento|dispositivo di "
                                          r"sollevamento per pompe|basamento di sostegno|kit curva 90°)"),
    ("Kit controflange per pompe", r"^kit controflang", r"dn\d|aisi|filettate|saldare|aspirazione"),
    ("Cavo elettrico per pompe", r"^(?:cavo (?:modbus|per connessione|per elettrosonde|quadripolare|schermato|cablato|sensore)|kit "
                                 r"cavo (?:\dgx|schuko|di connessione 12 pin)|kit connessione cavo|kit estensione cavo|kit giunzione cavo|giunzione cavo all elettropompe|kit usb cavo|kit "
                                 r"mce modbus cable)"),
    ("Sensore per pompe", r"^(?:sensore (?:di flusso f3h|di pressione|di livello$|differenziale huba)|kit sensore temperatura|kit pt100|"
                          r"trasduttore di pressione|trasmettitore pressione|sonda ad elettrodo)"),
    ("Vaso di espansione", r"^serbatoio \d+lt\b", INCERTO),
    ("Pressostato", r"^(?:kit )?pressostato\b", r"pompa|marcia a secco|sovrapressione|xmp"),
    ("Valvola di ritegno", r"^valvola (?:di )?ritegno\b", r"ø\d|dn\d"),
    ("Eiettore", r"^e \d+ eiettore\b"),
    ("Saracinesca", r"^saracinesca multifunzione\b", INCERTO),                                   # Euroacque (senza famiglia)
    ("Saracinesca", r"^(?:valvola a )?saracinesca\b"),
    ("Bocchettone", r"^(?:kit (?:raccordi )?bocchettoni|bocchettoni maschio femmina)\b"),
    ("Kit controflange per pompe", r"^kit flang(?:e cieche evoplus|ia uni 2254)", INCERTO),
    ("Allarme per quadro pompe", r"^(?:allarme acustico|lampeggiante \d+w|dispositivo acustico di allarme|safe alert)\b"),
    ("Prefiltro per pompa", r"^prefiltro \d+/\d+\b"),
    ("Inverter per pompa", r"^kit (?:staffa ngdrive|bracket ngdrive|copriventola ngdrive)", INCERTO),
    ("Controllo remoto per pompe", r"^dconnect\b"),
    ("Sensore per pompe", r"^staffa sensore di flusso", INCERTO),
    ("Accessorio per circolatore", r"^(?:connettore (?:evoplus|angolare evosta)|modulo (?:multifunzione|base evoplus|di scambio sz)|"
                                   r"multifunzione modul evoplus|kit gusci coibentazione evosta)"),
    ("Raccordo multivia per autoclave", r"^raccordo [35]vie ottone$"),
    ("Circolatore", r"^(?:pompa (?:upm3|alta efficienza)|ricambio circolatore upm3)\b", INCERTO),   # Caleffi (circolatori)
    ("Galleggiante per pompa", r"^interruttore a galleggiante$"),                                 # Caleffi 613 (senza famiglia)
    ("Saldatrice per elettrofusione", r"^elettrosaldatrice\b"),                                  # Aquatechnik (senza famiglia)
    ("Telecomando per climatizzatore", r"^telecomando universale per unità interna split$"),      # Tecnogas (da approvare)
    ("Pettine per alette", r"^set pettine per pulizia alette\b"),                                 # Tecnogas (senza famiglia)
    # ---- Plasson (2026-11-26): raccordi a compressione in PP per tubi PE (Uno, G-Plass, Ecofit, Irrifit, Bianco & Nero), raccordi
    # a elettrofusione e testa/testa in PE/PE100, raccordi di transizione, collari e prese a staffa, flange, raccordi e valvole
    # in ghisa, giunti universali, fasce di riparazione, saracinesche, attrezzi per la saldatura. Falsi amici (NON uniti): la
    # «Fascia di riparazione» (fascia in ghisa con bulloni per riparare un tubo) NON e' la fascia perimetrale; «Raccordo» maschio/
    # femmina a compressione = «Raccordo diritto»; «Cartella» per flange = «Cartella / bocchello per flangia libera» di
    # Raccorderie Metalliche, NON la cartellatrice; «Calotta» e «Fine linea» (tappi dei tubi PE) = Tappo, NON la calotta-dado;
    # «Collare a tronchetto / di presa / presa in carico», «Sella» e «Presa a staffa» = «Collare di derivazione» (presa sul tubo),
    # NON il collare di fissaggio; «Plotto» / «Transizione» = raccordo PE (o PP) con la parte filettata o da saldare in metallo.
    ("Fascia di riparazione", r"^(?:fascia di riparazione|collare riparazione)\b", r"\bghisa\b|polietilene"),
    ("Raccordo di transizione", r"^(?:raccordo transizione|transizione (?:curvo )?pe/|adattatore (?:transizione|pe/)|plotto\b|"
                                r"manicotto (?:in polietilene transizione|pe/ottone|pe/pe passaggio))", r"\b(?:pe|pp)\b|polietilene|"
                                r"polipropilene|plotto|transizione"),
    ("Collare di derivazione", r"^(?:collare (?:a tronchetto|di presa|presa in carico|in polietilene transizione|con valvola|di "
                               r"derivazione per acciaio/ghisa)|sella grande diametro|presa a staffa|staffa(?: [246]b)?(?: rinforzo "
                               r"inox| sfusa)?$|collari presa\b|presa manometrica)", r"polietilene|polipropilene|ghisa|plassaddle|"
                               r"\bin pp\b|presa manometrica|collari presa"),
    # pallone otturatore e ghigliottine: dal 2026-11-30 hanno il loro posto nei tipi della madre (tipi/collare_derivazione.py),
    # non piu' in giallo qui
    ("Collare di derivazione", r"^(?:collare per pallone otturatore|ghigliottina per presa in carico|adattatore ghigliottina in carico)\b"),
    ("Raccordo diritto", r"^raccordo(?: con flangia)?$", r"\bpolipropilene\b|serie uno|ecofit|irrifit|g-plass|plasson barrier"),
    ("Tappo", r"^(?:fine linea|calotta(?: filettata)?)$", r"\bpolietilene|pe100|polipropilene|serie uno|ecofit|irrifit\b"),
    ("Cartella / bocchello per flangia libera", r"^cartella(?: svasata)?$", r"\bpe100\b"),
    ("Flangia libera / scorrevole", r"^flangia(?: in pp/acciaio| scorrevole)?$",
     r"^flangia (?:(?:lite )?alluminio pn|in acciaio pn25|in pp/acciaio|in polipropilene scorrevole)"),
    ("Flangia libera / scorrevole", r"^flangia (?:amovibile|antisfilamento)$", INCERTO),
    ("Raccordo a Y", r"^(?:biforcazione|raccordo a y ridotto per geotermia)\b", r"polipropilene|polietilene"),
    ("Riduzione", r"^set di riduzione$", r"polipropilene"),
    ("Raccordo adattatore", r"^(?:adattatore modulare|kit adattatore per ali gocciolanti)\b", INCERTO),
    ("Curva / Gomito", r"^placca murale a gomito$", INCERTO),
    ("Dado per bocchettone", r"^girello per contatore$", INCERTO),
    ("Anello / bussola per raccordo a compressione", r"^(?:anello (?:aggraffaggio|serraggio)|bussola raccordo compressione)\b"),
    ("Giunto", r"^dentini di aggraffaggio\b", INCERTO),
    ("Valvola a farfalla", r"^valvola (?:lug|wafer)\b", r"\bghisa\b"),
    ("Valvola di ritegno", r"^valvola ritegno a palla\b"),
    ("Valvola a sfera", r"^valvola$", r"\bqtv\b", INCERTO),
    ("Valvola a globo", r"^valvola (?:filettata|globo attacchi)\b", r"plasson|bianco & nero|^valvola filettata ø1\""),
    ("Valvola a sede inclinata", r"^valvola sede inclinata\b"),
    ("Idrantino", r"^idrantino\b"),
    ("Asta di manovra per saracinesca", r"^(?:asta di prolunga|asta telescopica per valvola|salvaquadro)\b"),
    ("Volantino", r"^volantino$"),
    ("Allineatore per saldatura", r"^allineatore\b"),
    ("Raschiatubo", r"^raschiatore\b"),
    ("Saldatrice per elettrofusione", r"^saldatrice\b", r"polycode|polymatic|monomatic|saldatrice elettrica$"),
    ("Saldatrice per elettrofusione", r"^coppia adattatori\b", r"smartfuse", INCERTO),
    ("Schiacciatubi", r"^schiacciatubi\b"),
    ("Tagliatubi", r"^cesoia$", INCERTO),
    ("Chiave", r"^chiave(?: fissa| per fresa)?$", r"^chiave (?:fissa ø|ø3/4\"$|per fresa$)"),
    ("Raccordo a croce", r"^croce flangiata$"),
    ("Raccordo di transizione", r"^adattatore$", r"pe/pa"),
    ("Asta di manovra per saracinesca", r"^asta per collare con valvola\b", INCERTO),
    # ---- Tecnosystemi (2026-11-26): accessori per climatizzatori Smart Clima (canaline Excellens/Optima/Refline e accessori,
    # raccorderia in rame, antivibranti e basi, bacinelle e cavi scaldanti, pompe condensa, predisposizioni, scarico condensa,
    # coperture e gabbie TS-Cover, staffe e mensole, pulizia), attrezzi Toolsplit e prodotti Showgas (termostati, flessibili per
    # caldaia, regolatori gas, box copricaldaia). Si appoggia ai tipi di Tecnogas. Falsi amici (NON uniti): i «Manicotto di
    # giunzione / flessibile / di rotazione / collegamento split» delle canaline sono «Giunto per canalina», NON il manicotto dei
    # tubi; «Tappo di chiusura» e «Terminale …» delle canaline = «Terminale per canalina», NON il tappo dei tubi; la «Derivazione
    # a T» delle canaline NON e' il Tee (quella dei tubi rigidi TCR si'); il «Galleggiante per pompa» NON e' il galleggiante della
    # cassetta WC; lo «Specchio da ispezione» NON e' lo specchio da bagno; la «Fascia adesiva» in neoprene = nastro anticondensa,
    # la «Fascia antivibrante» = antivibrante, NON la fascia perimetrale; la «Guaina per tubazioni gas … spiralato» = guaina
    # corrugata, NON il pozzetto; il «Bocchettone» Toolsplit (raccorderia SAE) = dado del raccordo a cartella come Tecnogas;
    # «Regolatore di bassa pressione» per bombole gas NON e' il riduttore di pressione dell'acqua.
    ("Canalina", r"^canalina\b", r"\b(?:excellens|optima|refline)\b|-(?:exc|opt)\b|canalina da esterno per copertura"),
    ("Angolo per canalina", r"^angolo (?:esterno|interno)\b", r"\b(?:aery|airy)\b"),
    ("Curva per canalina", r"^curva (?:piana|ad angolo)(?: snodabile| esterno| interno)?(?: snodabile)?(?: caery| cairy)?$",
     r"\b(?:excellens|optima|caery|cairy)\b|-(?:exc|opt)\b"),
    ("Derivazione per canalina", r"^derivazione a t$", r"\b(?:excellens|optima)\b|-(?:exc|opt)\b"),
    ("Tee", r"^derivazione a t - tcr-\d+", INCERTO),
    ("Giunto per canalina", r"^(?:manicotto (?:di giunzione|flessibile|rotazione universale|di rotazione (?:destro|sinistro)|"
                            r"collegamento split)|raccordo in linea per canalina)\b",
     r"\b(?:excellens|optima)\b|-(?:exc|opt)\b|\brl[eo] ?\d"),
    ("Giunto per canalina", r"^manicotto di giunzione gry$"),
    ("Riduzione per canalina", r"^riduzione per canalina\b"),
    ("Terminale per canalina", r"^(?:tappo di chiusura|terminale (?:ad angolo|uscita tub[oi]|a muro(?: flangiato)?(?: quadro| tondo| "
                               r"rotondo)?))$", r"\b(?:excellens|optima)\b|-(?:exc|opt)\b|\btm ?\d"),
    ("Terminale per canalina", r"^tappo terminale (?:destro|sinistro) (?:tdry|tsry)$"),
    ("Terminale per canalina", r"^maschera di copertura mcry$", INCERTO),
    ("Rosone", r"^rosone da muro$", r"\b(?:excellens|optima)\b|-(?:exc|opt)\b"),   # tipo: tipi/rosone.py (canaline)
    ("Rosone", r"^(?:rosone (?:antistrappo|di finitura) universale|rosone estetico (?:quadrato|rotondo)|kit antistrappo universale)\b",
     r"\b(?:ra|rfe|req|ret|ka|karfe)\b"),
    ("Supporto per canalina", r"^(?:ferma tubi per canalina|fissaggio per canalina|fascetta per fissaggio tubi in canalina|clips di "
                              r"fissaggio per canalina|graffa di fissaggio)\b"),
    ("Cutter taglia canalina", r"^pinza taglia canalina\b"),
    ("Tubo flessibile di protezione per tubazioni", r"^(?:tubo flessibile \d+ protezione tubi|kit (?:manicotto flessibile|rosone "
                                                    r"estetico)|raccordo di collegamento \d+ unità esterna|manicotto di giunzione "
                                                    r"per flessibile)\b", r"\b(?:tfpt|kmf|krq|krt|rcg|mgf)$"),
    ("Passaggio a tetto", r"^passaggio a tetto\b"),
    ("Coprirubinetto per unità esterna", r"^coprirubinetto\b"),
    ("Deflettore per split", r"^deflettore (?:per condizionatori a cassetta|di flusso regolabile)\b", INCERTO),
    ("Pannello filtrante", r"^pannello filtrante universale\b"),
    ("Telecomando per climatizzatore", r"^telecomando universale per unità interne\b"),
    ("Purificatore d'aria", r"^purificatore d'aria\b"),
    ("Sollevatore per unità esterna", r"^(?:sollevatore (?:elettrico|manuale) telescopico|kit ruote per sollevatore)\b"),
    # supporti, basi, antivibranti, staffe e coperture per le unita' esterne
    ("Supporto a pavimento per unità esterna", r"^(?:coppia basi a pavimento|base a pavimento|rialzo per base a pavimento|piedino\b|"
                                               r"piedone a pavimento|sistema di supporto|supporto a pavimento|kit (?:singola )?"
                                               r"traversa per staffa a pavimento|staffa a pavimento)",
     r"\b(?:suelo|pitagora|extreme|genius|zeus|spk|hercules|infinity|empire|freedom|mercury|sbp|spt\d)\b|traversa"),
    ("Supporto a pavimento per unità esterna", r"^tappetino (?:antivibrante|isolante e antivibrante)\b", INCERTO),
    ("Tappo di copertura", r"^tappo di chiusura per base suelo\b", INCERTO),
    ("Antivibrante per unità esterna", r"^(?:antivibrant[ei]\b|kit antivibranti\b|gomma antivibrante\b)"),
    ("Antivibrante per unità esterna", r"^fascia antivibrante\b", INCERTO),
    ("Staffa per unità esterna", r"^(?:staffa|mensola|barra a muro|barra di regolazione telescopica mensola)\b",
     r"\b(?:galileo|giotto|leonardo|donatello|michelangelo|raffaello|keplero|spirit|tse|tmb|tms|tmsp|tmpc|mr-\d+|tsp-\d+|tstt|tstl|"
     r"tsct|tssc|tsmc|tsm|leonida|chiller|telescopica evo)\b"),
    ("Gabbia di protezione per unità esterna", r"^(?:gabbia ad isola|fondo gabbia|schienale (?:isola )?gabbia|guscio\b|kit 4 piedini "
                                               r"regolabili gabbie|ts-cover|piano supplementare per ts-cover|kit pannello divisorio "
                                               r"per ts-cover)", r"ts-cover|gabbi[ae]|antintrusione|tetto"),
    ("Cappottina per unità esterna", r"^(?:telo per copertura motocondensante|mobiletto copri unità esterna|tettuccio di protezione)\b"),
    # condensa
    ("Cavo scaldante", r"^cavo (?:scaldante|riscaldante)\b"),
    ("Pompa scarico condensa", r"^(?:mini pompa|pompa (?:raccolta condensa|per acqua di condensa acida|centrifuga per condizionatori)|"
                               r"kit pompa easy flow)\b", r"easy flow|aqua split|smart flow|sorriso|condensa|condizionatori a cassetta"),
    ("Pompa scarico condensa", r"^(?:pompa nebulizzatrice|kit pompa nebulizzatrice|galleggiante per pompa)\b", INCERTO),
    ("Nebulizzatore", r"^(?:ugello nebulizzatore|raccordo porta ugello|barra telescopica di fissaggio ugelli)\b", INCERTO),
    ("Scatola da incasso per climatizzatore", r"^(?:predisposizione\b|coperchio con viti per predisposizioni|kit piastrine \+ bolla "
                                              r"per predisposizioni)"),
    ("Pipetta scarico condensa", r"^(?:kit )?pipetta\b"),
    ("Tee", r"^raccordo a t(?: per tubo)?$", r"\bconfezione|ø4x6"),
    ("Curva / Gomito", r"^raccordo (?:a 90° per tubo|rigido a gomito 90°|flessibile a gomito 90°)(?!\w)"),
    ("Curva / Gomito", r"^raccordo$", r"^raccordo ad inversione", INCERTO),
    ("Raccordo a Y", r"^raccordo a y\b", r"^raccordo a y (?:due vie|\d)"),
    ("Valvola di ritegno", r"^mini valvola di non ritorno per tubo\b", INCERTO),
    ("Curva / Gomito", r"^raccordo flessibile a s$", INCERTO),
    ("Raccordo diritto", r"^raccordo rigido diritto per tubo scarico condensa\b"),
    ("Tappo", r"^tappi chiusura scarico condensa$"),
    ("O-ring", r"^kit o-ring$"),
    ("Sifone", r"^terminale antiscarafaggio\b", INCERTO),
    ("Clip reggitubo", r"^clips fissaggio per tcr-\d+", INCERTO),
    ("Adesivo", r"^colla per tubo scarico condensa\b"),
    ("Tubo", r"^(?:mini rotolo tubo scarico condensa|tubo scarico (?:condensa|per acqua di condensa acida))\b"),
    ("Guaina corrugata", r"^guaina per tubazioni gas in pvc spiralato\b"),
    ("Tubo", r"^kit installazione per tubo solare termico\b", INCERTO),
    # isolamento, nastri
    ("Tubo isolante", r"^isolante per tubo rame\b"),
    ("Collare di fissaggio", r"^collare isolato per tubo rame\b", INCERTO),
    ("Nastro anticondensa", r"^(?:fascia adesiva|rotolo fascia isolante)\b", INCERTO),
    # raccorderia in rame e SAE (Toolsplit)
    ("Collettore / derivazione per gas refrigerante", r"^(?:collettori kit|derivazione a y kit) [a-z]:", r"\bin rame\b"),
    ("Giunto antivibrante", r"^giunto flessibile antivibrante\b"),
    ("Dado per raccordo a cartella", r"^bocchettone(?: cieco| ridotto uscita)?$",
     r"^bocchettone(?: cieco| ridotto)? ø\d/\d+\"f?(?: uscita ø\d/\d+\")?, confezione da 10 pezzi$", INCERTO),
    ("Tee", r"^giunto a t$", r'^giunto a t ø\d/\d+"'),
    ("Curva / Gomito", r"^giunto a gomito 90° doppia cartella$|^(?:coppia )?raccordo ad inversione$"),
    ("Raccordo diritto", r"^(?:giunto (?:a doppia cartella|diritto doppia cartella ridotto|diritto)|giunzione diritta autoflangiante|"
                         r"raccordo autoflangiante)$", r"\bdoppia cartella\b|autoflangiant|^giunto diritto maschio/femmina ø1/4"),
    ("Raccordo diritto", r"^giunzione diritta$", r"autoflangiante"),
    ("Raccordo diritto", r"^raccordo$", r"^raccordo autoflangiante", INCERTO),
    ("Pompa per vuoto", r"^pompa del vuoto\b"),
    ("Gruppo manometrico", r"^kit gruppo manometrico\b"),
    ("Bilancia elettronica", r"^bilancia programmabile elettronica\b"),
    ("Bombola", r"^bombola non ricaricabile ossigeno\b"),
    ("Benda per tubi isolati", r"^benda (?:corrugata|vinilica)\b"),
    ("Elettrovalvola", r"^elettrovalvola normalmente chiusa per acqua e oli leggeri$"),
    ("Fascette", r"^fascett[ae] stringitubo$", INCERTO),
    ("Raccordo adattatore", r"^(?:giunto diritto a saldare|raccordo (?:girevole|rigido) diritto con premispillo)\b", INCERTO),
    ("Raccordo adattatore", r"^kit raccordi (?:adattatori diritti|e adattatori)\b", INCERTO),
    ("Valvolina di carica", r"^raccordo con valvolina\b", INCERTO),
    ("Attacco rapido", r"^raccordo a 90° ad innesto rapido$", INCERTO),
    ("Adattatore per bombola gas", r"^(?:adattatore per bombole|raccordo per bombola|supporto per bombola gas)\b"),
    ("Tappo", r"^(?:tappo sigillante|tappo a cacciavite con o-ring|tappo per chiusura tubo rame)$"),
    ("Rubinetto per gas refrigerante", r"^(?:rubinett[oi]\b(?! a sfera per tubo)|kit rubinetti a sfera)",
     r"\bper gas (?:r|tr)\d|\bsae\b|\bacme\b|con manopola ø\d/\d+\"$|per compressori ø|con manometro ø80|"
     r"^rubinetto a 3 vie ø(?:1/4|3/8|1/2|5/8)\"$"),
    ("Tubo flessibile per vuoto e carico", r"^tubi flessibili\b", r"\bper gas\b"),
    ("Tubo flessibile per vuoto e carico", r"^(?:kit ricambi per tubi flessibili|valigetta ricambi per tubi flessibili)\b", INCERTO),
    ("Filtro disoleatore", r"^filtro disoleatore\b"),
    ("Kit lavaggio impianti", r"^(?:proiettile\b|kit spray lavaggio|spray lavaggio impianti|tanica di liquido lavaggio|"
                              r"bombola ricambio spray per kit lavaggio|erogatore completo di tubo flessibile per spray|tubo "
                              r"flessibile di collegamento per lavaggio)\b", INCERTO),
    ("Kit lavaggio impianti", r"^(?:kit )?telo di protezione\b", INCERTO),
    ("Kit vuoto e carico", r"^(?:mini )?kit vuoto e (?:ri)?carica\b"),
    ("Kit prova impianti con azoto", r"^(?:mini )?kit verifica tenuta pressione\b"),
    ("Riduttore di pressione per azoto", r"^regolatore di pressione per (?:kit verifica|bombole)\b"),
    ("Additivo turafalle / tracciante per impianti frigoriferi", r"^(?:kit liquido tracciante|liquido tracciante|turafalle|iniettore "
                                                                r"a siringa)\b"),
    ("Sigillante", r"^sigilla filetti\b"),
    ("Olio per impianti frigoriferi", r"^(?:flacone olio|test di acidità per oli)\b", INCERTO),
    ("Cannello per saldatura", r"^(?:kit saldatura|kit per saldobrasatura|bombola di ricambio per kit di saldatura)\b"),
    ("Allargatubi", r"^(?:allargatubo\b|kit punzoni allargatubo)"),
    ("Cartellatrice", r"^kit punzoni cartelle\b"),
    ("Smussatore", r"^(?:sbavatubo|kit 3 sbavatubi|kit lame di ricambio per sbavatubi)\b", INCERTO),
    ("Tagliatubi", r"^(?:rotellina per tagliatubo|pinza tagliatubi)\b"),
    ("Curvatubi", r"^(?:pinza curvatubo|piegatubi|kit di curvatura|anima curvatubo|kit anime curvatubo)\b"),
    ("Curvatubi", r"^raddrizza tubo rame\b", INCERTO),
    ("Molla curvatubi interna", r"^kit molla curvatubo\b", INCERTO),
    ("Pettine per alette", r"^pettine per alette\b"),
    ("Toglivalvole / estrattore", r"^(?:cacciavite togli valvoline|kit utensile sostituzione valvoline|utensile per sostituzione "
                                  r"valvoline)\b"),
    ("Toglivalvole / estrattore", r"^attrezzo togli guarnizione\b", INCERTO),
    ("Chiave", r"^(?:chiave a cricchetto|chiavi dinamometriche|chiave per fissaggio unità esterne|chiave per regolazione supporti)\b"),
    ("Specchio di ispezione", r"^specchio (?:ispezione|telescopico snodabile da ispezione)\b"),
    ("Multimetro", r"^(?:pinza amperometrica digitale|rilevatore di tensione)\b", INCERTO),
    ("Valigetta", r"^valigia (?:carrellabile|per pompe del vuoto)\b"),
    ("Batteria", r"^batteria al litio per flangiatubo\b", INCERTO),
    # pulizia e igiene
    ("Igienizzante", r"^(?:deodorante spray|profumatore per unità interne|pastiglie igienizzanti|barattolo pastiglie igienizzanti|kit "
                     r"purificante e rinfrescante|purificante spray|ac bio detergent|espositore da banco completo di \d+ profumatori)\b"),
    ("Detergente per climatizzatori", r"^(?:detergente|pvc cleaner)\b", r"condizionator|unità esterna|batterie e filtri|filtri e "
                                      r"scambiatori|canaline|climatizzatori"),
    ("Pulisci tubi", r"^scovolino pulizia tubi scarico condensa\b", INCERTO),
    ("Idropulitrice", r"^ultra hydro clean machine\b", INCERTO),
    # Showgas
    ("Flessibile", r"^(?:flessibile estensibile (?:gas )?per allacciamento|flessibile trecciato per centraline)\b"),
    ("Flessibile", r"^kit allacciamento caldaie$", INCERTO),
    ("Bobina", r"^connettore 2p\+e din 43650 per bobine\b", INCERTO),
    ("Regolatore di pressione per gas", r"^(?:regolatore di bassa pressione|minicentralina per 2 bombole)\b"),
    ("Box copricaldaia", r"^box copricaldaia\b"),
    ("Armadietto copricontatore", r"^armadietto copricontatore\b"),
    ("Collettore / derivazione per gas refrigerante", r"^collettori in rame kit\b", INCERTO),
    # ---- Tece (2026-11-25): sistemi sanitari (moduli d'installazione TECEprofil/TECEbox/TECEbase, cassette Uni/Octa, placche
    # WC e orinatoio, WC bidet TECEone/TECEneo), drenaggi (canalette TECEdrainline, profili TECEdrainprofile, pozzetti
    # TECEdrainpoint S, Seal System), multistrato TECEflex/TECElogo, radiante TECEfloor, attrezzi. Falsi amici (NON uniti): il
    # «Pozzetto di drenaggio» e' lo scarico a pavimento (il sito: «piletta sifonata a pavimento») -> «Pozzetto / piletta a
    # pavimento» di Ghidini, NON il pozzetto portasonda di Caleffi/Watts; «Manicotto sigillante», «Guaina di tenuta», «Nastro
    # sigillante», «Membrana impermeabilizzante» Seal System = impermeabilizzazione («Guaina impermeabilizzante»), NON il
    # manicotto dei tubi ne' la guaina-pozzetto; la «Cornice distanziatrice/riparatrice» delle placche NON e' la «Placca»
    # (cornici di Teco, placche di copertura di Caleffi); il «Modulo» d'installazione = «Telaio per sanitari sospesi» (come
    # Bampi), mentre i «Modulo SH-...» TECEfloor sono elettronica; «Innesto» = manicotto (giunzione tra due tubi), «Innesto
    # ridotto» = riduzione; «Terminale a parete» = gomito con flangia a muro (come Effebi), NON il terminale per collettore;
    # clip e ganci a spillo TECEfloor = «Clip reggitubo» (Giacomini, Aquatechnik), NON le graffette metalliche di Oter; pinza e
    # testina dilatatrice = «Espansore» (Aquatechnik), NON l'allargatubi per il rame di Tecnogas; «Valvola di riempimento» =
    # galleggiante della cassetta (il sito: «Valvola di riempimento (Galleggiante)»); la «Valvola mandata con indicazione
    # portata» del collettore NON e' la valvola di mandata dell'aria di Air Control.
    ("Placca di comando orinatoio", r"^(?:placca di comando per orinatoio|elettronica orinatoio)\b", r"tece"),
    ("Placca di comando orinatoio", r"^ricambio cartuccia orinatoio elettronico$", INCERTO),
    ("Placca di comando orinatoio", r"^cover sensore$", r"tecefilo"),     # il sito mette TECEfilo tra le placche per orinatoio
    ("Canalina doccia", r"^pellicola di supporto di ricambio per canaletta doccia\b", r"tecedrainline", INCERTO),
    ("Placca di comando WC", r"^placca (?:di comando(?: wc| con azionamento)|elettronica per wc|2 tasti)\b", r"tece"),
    ("Placca di comando WC", r"^pulsantiera di comando per cover\b", r"teceloop"),
    ("Placca di comando WC", r"^cover di rivestimento per pulsantiera\b", r"teceloop", INCERTO),
    ("Lastra in cristallo per modulo WC", r"^lastra con comandi manuali$", r"tecelux", ANCHE("Placca di comando WC")),
    ("Lastra in cristallo per modulo WC", r"^lastra (?:inferiore )?per wc\b", r"tecelux"),
    ("Cornice / telaio per placca WC", r"^(?:cornice (?:distanziatrice|riparatrice)|telaio di montaggio wc per montaggio a filo|"
     r"telaio per (?:il montaggio a filo parete per placche|placca piastrellabile)|telaio di installazione per montaggio a filo|"
     r"supporto cover per placca|(?:ricambio )?telaio di (?:supporto|fissaggio)$|set prolunga per (?:placche|telaio di "
     r"installazione)|guscio di protezione per installazione a filo)"),
    ("Accessorio per placca WC", r"^(?:kit (?:ii )?per pastiglie igienizzanti|viti a scomparsa|dispositivo antivandalo|"
     r"protezione antifurto|telecomando programmazione|materiale di montaggio e aste di azionamento|contenitore aste guida|"
     r"ricambio (?:aste di azionamento|asta per l'azionamento|blocco di azionamento|molla di azionamento tasti|attacchi per "
     r"\"easy fit\"|viti di fissaggio \"easy fit\"|\"easy fit\" viti))"),
    ("Accessorio per placca WC", r"^ricambio (?:viti|aste) di fissaggio$", INCERTO),
    ("Telaio per sanitari sospesi", r"^modulo (?:wc|lavabo|bidet|per bidet|orinatoio)\b", r"tece"),
    ("Telaio per sanitari sospesi", r"^(?:modulo per maniglioni|traversa regolabile modulo|piedini (?:per moduli|di montaggio per "
     r"moduli wc)|set per il montaggio di precisione del modulo|lastra di fissaggio per maniglioni|set piastre|set di montanti|"
     r"ricambio piedino modulo)"),   # tipi/cassetta_wc.py
    ("Fissaggio per sanitari", r"^(?:fissaggio (?:telescopico per moduli|per modulo|modulo 320|a parete 45)|kit viti di fissaggio "
     r"a doppia filettatura)", r"tece|fissaggio a parete 45|doppia filettatura|montaggio indipendente", INCERTO),
    ("Cassetta di scarico WC", r"^cassetta (?:uni|base per wc)\b"),
    ("Valvola di scarico WC", r"^(?:kit )?valvola di scarico (?:a \d|u \d)\b"),
    ("Valvola di scarico WC", r"^(?:ricambio pressore per valvola di scarico|ricambio peso aggiuntivo valvola di scarico|barra di "
     r"trazione piccola peso aggiuntivo|alloggiamento valvola di scarico orinatoio|elemento di irrigidimento con pressore)"),   # tipi/cassetta_wc.py
    ("Galleggiante per cassetta WC", r"^valvola di riempimento f10 universale$"),
    ("Galleggiante per cassetta WC", r"^(?:valvola di riempimento f10 |supporto valvola (?:di )?riempimento|alloggiamento supporto "
     r"valvola di riempimento)"),   # tipi/cassetta_wc.py
    ("Leva di scarico WC", r"^(?:ricambio )?gancio per leva", INCERTO),
    ("Tubo di cacciata", r"^(?:ricambio )?tubo di risciacquo\b", INCERTO),
    ("Pulsante di scarico WC", r"^(?:pulsante pneumatico esterno|azionamento comando pneumatico)\b"),
    ("Pulsante di scarico WC", r"^(?:rilascio remoto pneumatico|azionamento remoto del comando pneumatico|azionamento pneumatico a "
     r"pedale|cover$)", r"teceflushpoint|tecebox"),   # tipi/cassetta_wc.py
    ("Coperchio per cassetta WC", r"^ricambio copertura cassetta\b", INCERTO),
    ("Servomotore per placca WC", r"^ricambio motore di azionamento elettronico per cassetta\b", INCERTO),
    ("Canotto per WC", r"^canotto di collegamento per wc\b"),
    ("Canotto per WC", r"^(?:prolunga tubo di scarico, flessibile|ricambio canotto scarico)", INCERTO),
    ("Manicotto per WC", r"^(?:set di collegamento wc|adattatore per wc)\b", INCERTO),
    ("Vaso WC", r"^wc con bidet\b", r"tece"),
    ("Vaso WC", r"^set (?:acqua (?:calda e fredda|fredda)|senza funzione bidet)\b", r"tece(?:one|neo)", INCERTO),
    ("Disincrostante", r"^(?:kit decalcificante|set disincrostante|tavolette disincrostanti)\b"),
    ("Rubinetto di arresto", r"^(?:ricambio )?valvol[ae] (?:angolari|ad angolo)$", INCERTO),
    ("Cartuccia per miscelatore", r"^cartuccia inclusa protezione$", r"en 1717", INCERTO),
    ("Flessibile", r"^(?:tubo (?:rinforzato|flessibile)|tubi rinforzati caldo e freddo)\b", r"\b(?:cassetta|riempimento|caldo e "
     r"freddo)\b"),
    ("Sifone", r"^sifone antiodore con membrana\b", r"tecedrain"),
    ("Sifone", r"^(?:membrana cattura odori|tappo antiodori|ricambio tappo antiodore|ricambio sifone a (?:bicchiere|membrana))"),
    # ^ tipo «Sifone a pavimento / antiodore per pozzetto» (ETIM EC010195: «Type of odour seal: Membrane / Mechanical»)
    ("Pozzetto / piletta a pavimento", r"^(?:set )?pozzetto di drenaggio\b"),
    ("Canalina doccia", r"^(?:canaletta\b|profilo doccia\b)", r"tecedrain"),
    ("Griglia per piletta", r"^(?:griglia design|inserto piastrellabile)\b", r"tecedrainpoint"),
    ("Griglia per piletta", r"^portagriglia\b", r"tecedrainpoint", INCERTO),
    ("Griglia per canalina doccia", r"^(?:griglia design|inserto piastrellabile|cover (?:per doccia|profilo|scarico)|cover$)",
     r"tecedrainline|tecedrainprofile"),
    ("Cestello per piletta", r"^setaccio per capelli\b", INCERTO),
    ("Collare antincendio", r"^set antincendio firestop\b", INCERTO),
    ("Guaina impermeabilizzante", r"^(?:nastro sigillante seal system|guaina di tenuta|manicotto sigillante|membrana "
     r"(?:impermeabilizzante|di giunzione)|set sigillante per attacchi a parete)"),
    ("Materassino disaccoppiante per sanitari", r"^(?:materassino fonoassorbente drainbase|set isolamento acustico per wc)",
     INCERTO),
    ("Nastro isolante acustico", r"^(?:nastro di isolamento acustico|fasce di isolamento acustico per pozzetto)"),
    ("Nastro isolante acustico", r"^barriera antirumore per terminali", INCERTO),
    ("Prolunga per scarico", r"^(?:elemento di prolunga con flangia|espansione prolunga)\b", r"tecedrainpoint", INCERTO),
    ("Flangia per piletta", r"^set controflangia di fissaggio$", r"tecedrainpoint", INCERTO),
    ("Tee", r"^raccordo a t(?: ridotto| femmina| incrociato)?(?: interm\.)?$", r"tece"),
    ("Manicotto", r"^innesto$", r"tece"),
    ("Riduzione", r"^innesto ridotto$", r"tece"),
    ("Raccordo diritto", r"^raccordo filetto esterno$", r"tecelogo"),
    ("Curva / Gomito", r"^(?:terminale (?:curvo )?a parete|staffa con terminali|unità di fissaggio|giunto a gomito|manicotto "
     r"angolare compatto)\b", r"tece|bronzo al silicio", INCERTO),
    ("Tappo", r"^cappucci terminali$", r"tece"),
    ("Raccordo adattatore", r"^adattatore(?: per teco fastec| per tubo multistrato| per tubo| con (?:giunto|attacco) a pressare "
     r"flex| slq)?$", r"tece"),
    ("Raccordo adattatore", r"^(?:adattatore rapido, t, uscita|raccordo universale per tubo slq|raccordo eurocono a innesto "
     r"rapido|dado di connessione)\b", r"tece|dado di connessione", INCERTO),
    ("Boccola a pressare", r"^boccola per tubo multistrato$", r"boccola a pressare"),
    ("Valvola da incasso", r"^valvola ad incasso\b", r"tece"),
    ("Modulo per collettore", r"^(?:prolunga con contalitri per collettore|valvola mandata con indicazione portata)", INCERTO),
    ("Cassetta per collettori", r"^armadietto collettore\b"),
    ("Cassetta per collettori", r"^sportello per armadietto da incasso\b", INCERTO),
    ("Supporto per collettori", r"^staffe di supporto per collettore\b"),
    ("Gruppo di rilancio e miscelazione", r"^stazione di controllo (?:servomix|constantmix)\b"),
    ("Gruppo di rilancio e miscelazione", r"^montaggio pompa riscaldamento\b", INCERTO),
    ("Attuatore", r"^motore valvola miscelatrice\b", INCERTO),
    ("Centralina di termoregolazione", r"^unità centrale smart home\b"),
    ("Centralina di termoregolazione", r"^(?:regolatore temperatura costante|modulo (?:di commutazione|riscaldamento/raffrescamento) "
     r"sh-|ripetitore sh-)", INCERTO),
    ("Modulo di collegamento termostati", r"^distributore di regolazione\b"),
    ("Termostato", r"^unità di comando ambiente\b"),
    ("Sonda", r"^sensore di temperatura sh-"),
    ("Comando elettrotermico", r"^(?:testina elettrotermica|servomotore slq)\b"),
    ("Comando elettrotermico", r"^motorino slq\b", INCERTO),
    ("Valvola di zona", r"^valvola regolatore di zona\b"),
    ("Valvola di sfogo aria", r"^valvole di sfiato automatiche\b"),
    ("Pannello radiante in cartongesso", r"^(?:pannello (?:attivo|passivo) per controsoffitti|idrolastra attiva per controsoffitti|"
     r"pannello per ambienti umidi passivi)"),
    ("Pannello radiante in cartongesso", r"^(?:pannello universale fm|elemento combinatorio fm|piastra angolare fm|pannello parete "
     r"a secco tp|profilo per conduzione termica tp)", INCERTO),
    ("Pannello isolante per pavimento radiante", r"^(?:pannello ripartitore di carico|pluriball|tappeto adesivo a rete)\b",
     r"tecefloor", INCERTO),
    ("Clip reggitubo", r"^(?:clip per tubi|ganci a spillo|spilli per attrezzo tacker|cavallotto per fissare il tubo|ganci di "
     r"fissaggio per pellicola)\b"),
    ("Tacker per pannelli radianti", r"^attrezzo tacker\b"),
    ("Tacker per pannelli radianti", r"^(?:molla spiralata dispositivo tacker|botola revisione per dispositivo tacker|montaggio "
     r"per dispositivi tacker)", INCERTO),
    ("Espansore", r"^(?:pinza dilatatrice|dilatatore a batteria|(?:ricambio )?testina dilatatrice)\b"),
    ("Pressatrice", r"^(?:attrezzo di pressaggio manuale|pressatrice a batteria)\b"),
    ("Pressatrice", r"^(?:kit attrezzi|set attrezzi tipo razfaz)\b", r"teceflex", INCERTO),
    ("Pinza / inserto per pressatrice", r"^(?:forcella a pressare|ricambio coppia forcelle)\b"),
    ("Curvatubi", r"^piegatrice\b"),
    ("Molla curvatubi interna", r"^molla piegatubi per uso esterno\b", INCERTO),
    ("Chiave", r"^chiave di smontaggio$"),
    ("Chiave", r"^forcella di smontaggio$", INCERTO),
    ("Calibratore", r"^(?:maniglia per calibratore|prolunga per calibrare)", INCERTO),
    ("Valigetta", r"^(?:valigetta (?:attrezzi|degli attrezzi|per attrezzi|ricambi)|borsa per utensili)\b", r"tece"),
    ("Carica batteria", r"^(?:caricabatteria per attrezzi|caricatore per batteria)\b"),
    ("Batteria", r"^(?:batteria (?:sostitutiva|ioni litio)|ricambio batteria)\b", r"razfaz|orinatoio"),
    ("Tagliatubi", r"^taglia tubi ruote dentate\b"),
    ("Devolgitore", r"^carrello svolgitubo\b", INCERTO),
    ("Supporto curva 90°", r"^guida a gomito per tubi\b", INCERTO),
    ("Adesivo", r"^collante eco fix\b"),
    ("Manopola", r"^manopola (?:di azionamento wc|di regolazione|per valvola ad incasso)"),
    ("Alimentatore", r"^trasformatore\b", r"elettronica wc|cavo di alimentazione", INCERTO),
    ("Guaina corrugata", r"^guaina corrugata \d+/\d+$", r"tecefloor"),
    ("Raccordo a Y", r"^raccordo a y$", r"tecefloor"),
    ("Valvola a sfera", r"^set valvole a sfera angolari\b", r"tecefloor"),
    ("Termometro", r"^set termometro per collettore\b", r"tecefloor"),
    ("Manopola", r"^manopola$", r"valvola ad incasso"),
    ("Cesoia", r"^cesoia per tubi lama di ricambio$"),
    ("Prolunga", r"^espansione prolunga sotto traccia$", INCERTO),
    ("Galleggiante per cassetta WC", r"^set di riduzione della pressione$", r"per cassette"),   # tipi/cassetta_wc.py
    ("Cassetta di scarico WC", r"^(?:set di riparazione per cassette|protezione (?:per costruzione grezza per cassetta|del canotto "
     r"scarico)|tunnel di installazione con protezione)", INCERTO),
    ("Coperchio per cassetta WC", r"^ricambio piastra di protezione completa$", r"cassette octa", INCERTO),
    ("Placca di comando WC", r"^ricambio pulsanti(?: di scarico)?$", r"tecesquare", INCERTO),
    ("Placca di comando orinatoio", r"^unità valvola (?:batteria|rete)$", r"tecefilo", INCERTO),
    ("Cerniera per sedile WC", r"^ricambio raccordo (?:destro )?e ammortizzatore per sedile/coperchio\b", INCERTO),
    ("Vaso WC", r"^set aggiuntivo (?:costruzione )?(?:per )?parete (?:a secco|in muratura)\b", r"wc con bidet tece", INCERTO),
    ("Telaio per sanitari sospesi", r"^(?:supporto per curva scarico per wc|ricambio staffa supporto per curva di scarico wc|"
     r"ricambio supporto per tubo di scarico|fissaggio per modulo, per montaggio indipendente)"),   # tipi/cassetta_wc.py
    ("Guarnizione", r"^anello sigillante di ricambio tra tubo di scarico\b", INCERTO),
    ("Sifone", r"^gancio di rimozione per sifone\b", r"tecedrainprofile"),       # tipo «Parte di ricambio per sifone»
    ("Pozzetto / piletta a pavimento", r"^cover protettiva per pozzetti\b", r"tecedrainprofile", INCERTO),
    ("Raccordo adattatore", r"^raccordo a innesto rapido tipo tecelogo-push$", r"eurocono", INCERTO),
    ("Valigetta", r"^set attrezzi tipo tecelogo-push\b", INCERTO),
    ("Staffa", r"^staffa, doppia\b", r"acciaio zincato", INCERTO),
    # ricambi dell'attrezzo di pressaggio manuale TECEflex HPW-L (catena, ruota dentata, forcelle) e della pinza RAZ-V
    ("Pressatrice", r"^(?:ricambio )?(?:anello di bloccaggio per (?:dente|perno)|anello distanzia(?:tore|le) per (?:perno|ruota)|"
     r"perno (?:centrale|di battuta|per leva|per molla|per ruota|ruota dentata)|perni di supporto per forcelle|dente di "
     r"trascinamento|ruota dentata|molla trazione catena|maniglia(?:, corta|, lunga| di protezione)$|asse ferma ganasce|set per "
     r"modifica da molla trazione|spina elastica per dente)", INCERTO),
    ("Pressatrice", r"^maniglia ricambio$", r"hpw-l", INCERTO),
    ("Espansore", r"^ricambio spina sostitutiva raz-v$", INCERTO),
    # ---- Tecnogas (2026-11-25): accessori per l'installazione dei climatizzatori (attrezzature per vuoto e carico, raccorderia
    # in rame e ottone per gas refrigeranti, staffe e supporti per unita' esterne, canaline Eva/Sonia/Venere/Art-Eco/Afrika,
    # scarico condensa, lavaggio, strumenti, canali Air-Flow per VMC, barriere d'aria e VMC puntuale). Falsi amici (NON uniti):
    # il «Bocchettone» Tecnogas e' il DADO del raccordo a cartella («BOCCHETTONE - 1/4" SAE x Ø FORO 6,35 mm» sul sito) -> «Dado
    # per raccordo a cartella» di Eurotis, NON il bocchettone a tre pezzi dell'acqua (solo il «girevole doppio» FF resta, in
    # giallo, nel Bocchettone); «Rubinetto» premivalvola / per tubi di carica / per bombola = rubinetto per gas refrigerante,
    # NON il rubinetto per sistemi sottolavello di Euroacque; «Collettore in rame» e «Derivazione» per multisplit NON sono i
    # collettori dell'acqua; «Riduttore di pressione per azoto» NON e' il riduttore dell'acqua; «Fascia adesiva anticondensa»
    # = nastro anticondensa (K-Flex), NON la fascia perimetrale; gli accessori delle CANALINE (curve, angoli, giunti, tappi,
    # riduzioni, derivazioni) hanno tipi loro: non sono curve/tee/giunti di tubi; i canali Air-Flow per VMC sono pezzi dei canali
    # dell'aria (gomiti, giunti, manicotti, raccordi a T nei tipi comuni come Air Control; canali e adattatori tipi nuovi);
    # «Tubo flessibile» per vuoto e carico (fruste SAE) NON e' il tubo; il «Flessibile» dell'acqua nemmeno.
    ("Canalina", r"^canalina\b", r"\b(?:eva|sonia|venere|art-eco|afrika)$|^canalina bianca con pellicola 35x30"),
    ("Angolo per canalina", r"^angolo (?:esterno|interno) per canalina\b"),
    ("Curva per canalina", r"^curva (?:piana|a muro|ad angolo) per canalina\b|^curva regolabile da 45° a 135°$"),
    ("Derivazione per canalina", r"^(?:derivazione|raccordo) a t per canalina\b"),
    ("Giunto per canalina", r"^giunto (?:coperchio|di collegamento) per canalina\b"),
    ("Giunto per canalina", r"^giunto flessibile$", r"^giunto flessibile \d+x\d+ mm"),
    ("Giunto per canalina", r"^raccordo per canalina$", INCERTO),
    ("Passaggio a muro per canalina", r"^passaggio a muro per canalina\b"),
    ("Riduzione per canalina", r"^riduzione (?:derivazione per|da) canalina\b"),
    ("Supporto per canalina", r"^supporto (?:di )?bloccaggio canalina\b"),
    ("Terminale per canalina", r"^(?:tappo terminale|terminale(?: da muro)?) per canalina\b"),
    ("Rosone", r"^rosone per canalina\b"),
    ("Cutter taglia canalina", r"^(?:lama di ricambio )?cutter taglia canalina\b"),
    ("Canale per VMC", r"^canale (?:circolare|piatto rettangolare)\b", r"air-flow$"),
    ("Adattatore per canale VMC", r"^adattatore rettangolare/circolare\b", r"air-flow$"),
    ("Tee", r"^raccordo a t (?:circolare|rettangolare)\b", r"air-flow$"),
    ("Collare di fissaggio", r"^collare rettangolare per vmc$", INCERTO),
    ("Tappo", r"^tappo terminale rettangolare per vmc$", INCERTO),
    ("Valvola di non ritorno per VMC", r"^valvola di non ritorno per vmc$"),
    ("Silenziatore circolare", r"^kit smorzatore acustico\b", INCERTO),
    ("Barriera d'aria", r"^barriera d'aria\b"),
    ("VMC puntuale", r"^(?:sistema )?vmc\b"),
    ("Dado per raccordo a cartella", r"^bocchettone(?: cieco| ridotto| rinforzato con foro)?$",
     r'^bocchettone(?: cieco| ridotto| rinforzato)? ø\d/\d+"(?:x\d/\d+")?(?: con foro ø[\d,]+ mm)?$', INCERTO),
    ("Bocchettone", r"^bocchettone girevole doppio$", INCERTO),
    ("Raccordo adattatore", r"^raccordo(?: girevole| per pompa| a saldare ods con attacco)?$",
     r'^raccordo (?:ø\d/\d+"[mf]x\d/\d+"[mf](?: girevole)?$|ø1/4"x(?:1/4|3/8)" npt per pompa|a saldare ods\b)', INCERTO),
    ("Raccordo diritto", r"^raccordo (?:lineare )?autoflangiante\b", INCERTO),
    ("Curva / Gomito", r"^raccordo (?:90°|di inversione 180°)(?: girevole)?$", r'^raccordo (?:90°|di inversione 180°)(?!\w).*ø\d/\d+"', INCERTO),
    ("Collare di fissaggio", r"^collare di fissaggio(?: per tubi di raffreddamento)?$", r"^collare di fissaggio (?:ø\d+|\d+x\d+ mm)"),
    ("Raccordo per Fastpipe", r"^kit raccordo(?: diritto)?$", r"modello elica"),
    ("Tubo", r"^kit 2 tubi$", r"fastpipe"),
    ("Benda per tubi isolati", r"^benda$", r"^benda in pvc\b", INCERTO),
    ("Chiave", r"^(?:set )?chiave (?:a cricco angolare|a forcella d\.|di regolazione per cono|dinamometrica)\b"),
    ("Cappuccio", r"^cappuccio per bocchettone$"),
    ("Ricambio per pompa per vuoto / stazione di recupero", r"^elettrovalvola (?:per pompa|di ricambio)$", r"\bpompa\b"),
    ("Accessorio per idropulitrice", r"^(?:pompa interna|pannello di controllo|pistola con tubo|resistenza riscaldante)$",
     r"idropulitric", INCERTO),
    ("Cercafughe", r"^(?:sensore di ricambio per cercafughe|kit minilampada raggi uv)\b", INCERTO),
    ("Sigillante", r"^sigillafiletti$"),
    ("Valvola di ritegno", r"^valvola di non ritorno$", r"per tubo 11908", INCERTO),
    ("Scatola da incasso per climatizzatore", r"^kit galleggiante$", r"simplebox", INCERTO),
    ("Pompa scarico condensa", r"^kit (?:manutenzione|installazione flowatch)\b", r"pompa", INCERTO),
    ("Curvatubi", r"^kit sonde piegatubi$", INCERTO),
    ("Guarnizione", r"^guarnizioni verdi per fruste$"),
    ("Batteria", r"^batteria$", r"flangiatubo", INCERTO),
    ("Carica batteria", r"^caricabatteria$", r"flangiatubo", INCERTO),
    ("Manometro", r"^gomma di protezione per manometri$"),            # tipo: tipi/manometro.py (accessorio)
    ("Kit lavaggio impianti", r"^cover (?:con telaio per climatizzatore|universale per split)\b", INCERTO),
    ("Tee", r"^raccordo a t$", r"a saldare in rame|ø\d+$|ø\d+ "),
    ("Prolunga", r"^raccordo prolunga\b"),                                     # tipi/prolunga.py
    ("Prolunga", r"^prolunga tubo ods\b"),                                     # tipi/prolunga.py
    ("Riduzione", r"^riduzione rame (?:ff|mf) a saldare$"),
    ("Attacco rapido", r"^(?:raccordo )?attacco rapido (?:angolato|diritto)$"),
    ("Adattatore per bombola gas", r"^(?:adattatore per bombola\b|raccordo per bombole$|raccordo 21,8\b|supporto per bombola$)", r"\bsae\b|per bombole"),
    ("Rubinetto per gas refrigerante", r"^rubinetto(?: girevole| premi-?valvola| sinistro| a sfera per tubi di carica)?\b",
     r'\bsae\b|premi-?valvola|montaggio vacuometro'),
    ("Valvolina di carica", r"^valvolin[ae] (?:di carica|di ricambio)\b"),
    ("Filtro disidratatore", r"^filtro disidratatore\b"),
    ("Indicatore di liquido / umidità", r"^indicatore di liquido/umidità$"),
    ("Collettore / derivazione per gas refrigerante", r"^(?:collettore(?: isolato)?|derivazione per collettore|derivazione a y "
                                                      r"gas/liquido coibentata)$", r"\bin rame\b|gas/liquido"),
    ("Gruppo manometrico", r"^(?:gruppo manometrico|kit manometri|kit manometrico|kit manifold digitale|kit completo di gruppo "
                           r"manometrico)\b"),
    ("Manometro", r"^vacuometro\b"),                                 # tipo «Vacuometro» della madre (tipi/manometro.py)
    ("Pompa per vuoto", r"^pompa (?:per vuoto|bistadio)\b"),
    ("Pompa scarico condensa", r"^(?:pompa (?:per )?scarico condensa|minipompa|pompa peristaltica)\b"),
    ("Tubo flessibile per vuoto e carico", r"^(?:tubo flessibile|kit 3 fruste|kit 3 tubi di carica|kit 3 pezzi tubo flessibile|"
                                           r"flessibile capillare)\b", r"\bsae\b|rubinett[oi]|vuoto|carica|fruste|capillare|"
                                           r"r22|\br410a?\b|\br32\b|kit 3 pezzi"),   # 2026-11-27: + R410A/R32 Toolsplit
    ("Tubo flessibile per vuoto e carico", r"^tubo collegamento kit azoto\b", INCERTO),
    ("Ricambio per pompa per vuoto / stazione di recupero", r"^guscio (?:corpo motore|di protezione (?:destro|sinistro))$"),
    ("Stazione di recupero gas refrigerante", r"^(?:stazione di recupero|recuperatore)\b"),
    ("Ricambio per pompa per vuoto / stazione di recupero", r"^(?:carter|scheda elettronica|interruttore|condensatore di "
                                                            r"spunto|tappo carter|tappo olio/valvola zavoratrice|pulsante on/off|"
                                                            r"led di ricambio|lampadina di segnalazione|switch|adattatore per "
                                                            r"pompa vuoto)\b", r"\bpomp[ae] (?:per (?:il )?)?vuoto\b|recuperator|"
                                                            r"stazioni di recupero"),
    ("Kit vuoto e carico", r"^(?:kit vuoto/carico|easy kit per l'installazione|jolly kit completo|sistema elettronico vuoto e "
                           r"carico)\b"),
    ("Bilancia elettronica", r"^bilancia elettronica\b"),
    ("Cercafughe", r"^cercafughe\b"),
    ("Rivelatore di gas", r"^(?:rivelatore (?:domestico|gas)|gas controller)\b"),
    ("Rivelatore di gas", r"^ri[lv]elatore (?:metano|fughe)\b"),                      # Caleffi (erano senza famiglia)
    ("Cercafughe", r"^spray rilevatore perdite\b", INCERTO),                          # Aquatechnik (era senza famiglia)
    ("Molla curvatubi interna", r"^molla curvatubi esterna$", INCERTO),               # Aquatechnik (erano senza famiglia)
    ("Olio per impianti frigoriferi", r"^olio (?:estere|minerale|per cartelle)\b"),
    ("Bombola", r"^bombola (?:di (?:idro)?azoto|azoto|ricaricabile vuota|vuota|di ossigeno)"),
    ("Bombola", r"^bombole gas map/pro\b", INCERTO),
    ("Cannello per saldatura", r"^(?:cannello map/pro|kit saldatura map/pro)\b"),
    ("Riduttore di pressione per azoto", r"^(?:riduttore di pressione per azoto|regolatore azoto)\b"),
    ("Kit prova impianti con azoto", r"^(?:kit air test|manometro e rubinetto per kit azoto|premi spillo)\b"),
    ("Termoigrometro", r"^(?:datalogger )?termoigrometro\b"),
    ("Termoanemometro", r"^(?:mini )?termoanemometro\b"),
    ("Multimetro", r"^multimetro\b"),
    ("Fonometro", r"^fonometro\b"),
    ("Telecamera di ispezione", r"^telecamera a colori\b|^prolunga supplementare, per telecamera\b"),
    ("Tagliatubi", r"^(?:mini )?tagliatubo\b|^rotella (?:di ricambio )?per (?:mini )?tagliatub[oi]\b"),
    ("Curvatubi", r"^curva-?tub[oi]\b"),
    ("Molla curvatubi interna", r"^(?:molla curvatubo|set \d molle curvatubo)\b", INCERTO),
    ("Cartellatrice", r"^(?:flangiatubo|kit flangiatubo)\b"),
    ("Cartellatrice", r"^pinza di serraggio\b", INCERTO),
    ("Allargatubi", r"^(?:allargatubi|kit allargatubi|pinza allargatubi|punzone allargatubo)\b"),
    ("Allargatubi", r"^testina$", r"\bper kit allargatubi\b"),
    ("Toglivalvole / estrattore", r"^(?:cacciavite toglivalvole|kit toglivalvole|estrattore per valvole|kit completo estrattori)\b"),
    ("Smussatore", r"^(?:sbavatore ad imbuto|toglibava)\b", INCERTO),
    ("Pinza / inserto per pressatrice", r"^coppia matrici\b", INCERTO),
    ("Pressatrice", r"^(?:crimpatrice|starter kit aio)\b", INCERTO),
    ("Staffa per unità esterna", r"^(?:coppia staffe|staffa (?:a tetto|con (?:barra|bolla)|per unità esterna|\d+ kg)|staffe (?:senza "
                                 r"traversa|versione metallo)|kit coppia staffe componibile|mensola per condizionatore)",
     r"^(?!.*(?:collettor|piani sospesi|rinforzo))(?=.*(?:unità esterna|condizionatore|newbracket|star|type|traversa|"
     r"modello 2\.0|metallo|saldate|premontata|\d+ kg))"),
    ("Supporto a pavimento per unità esterna", r"^(?:base|mini base|coppia (?:di )?supporti|supporto (?:a pavimento|a base|a cono|"
                                               r"a cavalletto|antivibrante|con snodo|nero|bianco|avorio|completo di tappeto|"
                                               r"regolabile|per strutture)|sistema modulare|sistema slot-in|tappeto antivibrante|"
                                               r"cono antivibrante|kit prolunghe, per sistema slot-in)", r"unità esterna|"
                                               r"motocondensant|pavimento|sbr|modulare|slot-in|antivibrant|300x300|condizionator|"
                                               r"tecno-block|strutture"),
    ("Antivibrante per unità esterna", r"^(?:antivibranti|kit antivibrante per mensola|cursori antivibranti|fermo macchina per "
                                       r"staffe)\b"),
    ("Profilo di montaggio", r"^profilo per sistemi portanti$"),
    ("Connettore per profilati", r"^(?:kit fissaggio(?: 90°)? per (?:profilo|accessori su profilati)|staffa di collegamento per "
                                 r"profilo|kit staffa regolabile per profilo)\b", INCERTO),
    ("Tappo di copertura", r"^tappo di chiusura per profilo\b", INCERTO),
    ("Bacinella raccogli condensa", r"^bacinella\b"),
    ("Gabbia di protezione per unità esterna", r"^gabbia di protezione\b"),
    ("Cappottina per unità esterna", r"^cappottina per unità esterna\b"),
    ("Deflettore per split", r"^deflettore per split\b"),
    ("Scatola da incasso per climatizzatore", r"^(?:scatola (?:da incasso|di appoggio|per predisposizione)|cassetta di scarico "
                                              r"orizzontale)\b"),
    ("Sifone", r"^kit (?:mini )?sifone\b"),
    ("Raccordo a Y", r"^(?:raccordo|giunto) a y per tubo spiralato$"),
    ("Tee", r"^(?:raccordo|giunto) a t per tubo spiralato$|^raccordo (?:centrale|universale)(?: per tubo spiralato)?$", INCERTO),
    ("Curva / Gomito", r"^raccordo 90° per tubo spiralato$"),
    ("Raccordo adattatore", r"^raccordo rigido-flessibile\b", INCERTO),
    ("Fascetta per cablaggio", r"^fascette di cablaggio\b"),
    ("Nastro anticondensa", r"^fascia adesiva anticondensa$", INCERTO),
    ("Nastro adesivo", r"^nastro (?:h\.50|anti uv)\b", INCERTO),
    ("Profilo coprifuga", r"^profilo (?:adesivo )?coprifuga$"),
    ("Fissaggio per cappotto", r"^fissaggio ancorante\b.*\bcappotto$"),
    ("Detergente per climatizzatori", r"^(?:detergente|pulitore|liquido detergente)\b", r"condensator|climatizzator|split|"
                                      r"batterie e filtri|unità interne|evaporator|ampio spettro|biocida|pronto all'uso|"
                                      r"traccianti|pressurizzato|sgrassante|igienizzante profumato|attivazione rapida"),
    ("Detergente per climatizzatori", r"^liquido per lavaggio tubazioni refrigeranti$", INCERTO),
    ("Igienizzante", r"^(?:sanificante|disinfettante pmc|purificante schiumogeno|trattamento purificante|compresse effervescenti "
                     r"igienizzanti)\b"),
    ("Idropulitrice", r"^idropulitrice\b"),
    ("Accessorio per idropulitrice", r"^(?:ugello|pistola porta ugelli|prolunga per idropulitrici)\b", r"idropulitric"),
    ("Kit lavaggio impianti", r"^(?:kit (?:completo )?lavaggio|serbatoio per liquido lavaggio|pistola per lavaggio tubazioni|"
                              r"manichetta flessibile per by-pass|tubo per collegamento kit lavaggio|filtro per recupero liquido "
                              r"di lavaggio)\b"),
    ("Generatore di ozono", r"^(?:generatore|rilevatore) di ozono\b"),
    ("Valigetta", r"^(?:trolley|valigetta)\b", r"strumentazione|portastrumenti|raccordi|divisori|sgabello", INCERTO),
    ("Additivo turafalle / tracciante per impianti frigoriferi", r"^(?:cool-shot|extreme ultra|hvac&r brilliant|siringa singola|"
                                                               r"cartuccia (?:rivitalizzante|turafalle) multigas|pistola per "
                                                               r"iniezione chimica)\b"),
    # ---- Raccorderie Metalliche (2026-11-25): raccordi a pressare inoxPRES/steelPRES/aesPRES/marinePRES, raccordi filettati e
    # a saldare inox e in acciaio al carbonio, flange, collari e staffaggio, accessori per radiatori, attrezzature Klauke/
    # Novopress. I raccordi vanno nei tipi comuni (Curva / Gomito, Tee, Manicotto, Riduzione, Tappo, Bocchettone, Nipplo…).
    # Falsi amici (NON uniti): «Vite di allungamento» 530 e «Tronchetto» 600 = nipples lunghi filettati -> «Vite prolungata /
    # tronchetto» di Oter, NON la «Vite» (bulloneria) ne' il «Tronchetto» INAIL di Watts; «Tronchetto filettato M8» 219 =
    # spina filettata; «Giunto 3 pezzi» 330L/341L (Serie ISO 4144) = lo stesso articolo che nelle altre Serie si chiama
    # «Bocchettone 3 pezzi»; «Calotta esagonale» 300L = «Tappo femmina esagonale» 300; «Ghiera esagonale» 310 = «Controdado» 310;
    # «Rosetta apribile» = copriforo (Rosone), NON la rondella (Rosetta); «Angolare», «Squadretta», «Piastrina di congiunzione»,
    # «Mensola supporto/frontale» per profili = connettori dei profilati di Oter, NON l'«Angolare» dei canali di Air Control
    # ne' la «Piastrina» coprimuro di Caleffi; «Profilo 41x41» = profilo di montaggio, NON il «Profilo» di Air Control/
    # Giacomini; «Flangia a muro» = flangia per collare/barra (come la flangia fissaggio parete di Oter); le flange dei tubi
    # NON vanno nella «Flangia» estensibile di Air Control; «Ganascia/Catena» delle pressatrici = «Pinza / inserto per
    # pressatrice» (Giacomini), NON la «Catena Genovese» di sospensione; «Tubo flessibile omega/rettilineo» 199 = compensatori,
    # «Tubo ricurvo» 194 = curva in tubo (giallo); «Deviazione Y» = «Raccordo a Y»; «S di scavalcamento» = «Sorpasso».
    ("Vite prolungata / tronchetto", r"^(?:vite di allungamento|tronchetto(?: saldato)?)$", r", (?:articolo|inoxpres) (?:530|600)(?!\d)"),
    ("Vite", r"^bullone\b", r", articolo (?:214|435)(?!\d)"),
    ("Flangia filettata", r"^flangia filettata$", r", articolo 41[89](?!\d)"),
    ("Morsetto", r"^morsetto$", r", articolo 258/m$"),
    ("Spina filettata", r"^tronchetto filettato$", r", articolo 219$", INCERTO),
    ("Manicotto per barra filettata", r"^manicotto(?: m\d+x\d+)? per barre$"),
    ("Bocchettone", r"^giunto 3 pezzi\b", r", articolo (?:330|341)l$"),
    ("Bocchettone", r"^raccordo 2 pezzi dado folle$", INCERTO),
    ("Tappo", r"^calotta esagonale$", r", articolo 300l$"),
    ("Controdado", r"^ghiera esagonale$", r", articolo 310$"),
    ("Tappo di copertura", r"^tappo per profilo\b", r", articolo 209$"),
    ("Collare di derivazione", r"^collare di presa con derivazione\b"),
    ("Collare di fissaggio", r"^(?:collare|semicollare)\b", r", articolo (?:15[56]|25[1-9]|27[0-5]|35[1-9]|36[0-3]|555)\b"),
    ("Flangia per collare", r"^flangia a muro\b", r", articolo (?:263|158/263)\b"),
    ("Adattatore per collare", r"^adattatore$", r", articolo 222$"),
    ("Adattatore", r"^adattatore$", r", aespres\b"),
    ("Mensola per vaso di espansione", r"^staffa per vaso espansione\b"),
    ("Mensola a sbalzo", r"^mensola da saldare a parete\b", r", articolo 231/"),
    ("Mensola a sbalzo", r"^mensola (?:da saldare|saldata a) squadra\b", r", articolo 230\b", INCERTO),
    ("Connettore per profilati", r"^(?:mensola (?:supporto|frontale) (?:longitudinale|trasversale)|angolare \d+°|kit angolare|"
                                 r"squadretta rinforzata|piastrina di congiunzione)(?!\w)", r", articolo (?:158/)?(?:20[5-8]|212)(?!\d)"),   # tipi/fissaggi.py
    ("Pinza / inserto per pressatrice", r"^adattatore$", r"\bper aco203xl-zb22\d$", INCERTO),
    ("Profilo di montaggio", r"^profilo \d", r", articolo (?:157|210)-"),
    ("Bandella forata", r"^supporto per bandella\b", INCERTO),
    ("Rosone", r"^rosetta apribile\b"),
    ("Staffa per sanitari sospesi", r"^(?:plus )?(?:staffa fissaggio|fissaggio (?:componibile|assemblato))\b.*\b(?:wc|bidet|lavabo)\b"),
    ("Staffa per sanitari sospesi", r"^(?:coppia staffe di rinforzo per 234/235|kit fissaggio staffa wc/bidet|kit viteria "
                                    r"cappucci)", INCERTO),
    ("Telaio per sanitari sospesi", r"^supporto autoportante (?:wc|bidet|lavabo|orinatoio) sospeso\b"),   # tipi/cassetta_wc.py
    ("Staffa per unità esterna", r"^staffa (?:universale|a tetto)\b.*\bunità esterna\b"),
    ("Gancio per scaldabagno", r"^coppia codette e tassello\b.*\bscaldabagno\b"),
    ("Kit di fissaggio", r"^coppia fissalavabo\b", INCERTO),
    ("Mensola per radiatori", r"^(?:\d+ )?coppia mensole\b", r", articolo 942\b"),
    ("Kit raccordi per radiatore", r"^kit (?:universale|accessori universale)\b", r", articolo 105/"),
    ("Chiave", r"^chiave\b.*\bper tappi\b|^chiavetta per 979$"),
    ("Pinza / inserto per pressatrice", r"^(?:ganascia|ganasce|catena|catene|\d+ (?:ganasce|catene)|coppia catene)\b(?! genovese)"),
    ("Pinza / inserto per pressatrice", r"^(?:zb 203 )?adattatore per catene\b|^set adattatori zb", INCERTO),
    ("Pressatrice", r"^(?:(?:klauke|novopress) .*\bpressatrice\b|ng2 i-press\b)"),
    ("Pressatrice", r"^tubo flessibile alta pressione$", INCERTO),       # tubo dell'attrezzatura idraulica (Serie Attrezzature)
    ("Pressatrice", r"^utensile per pressatura a batteria\b"),           # Giacomini RP200-1 (era senza famiglia)
    ("Mensola per vaso di espansione", r"^staffa per vasi d'espansione\b"),   # Fischer VE (erano «Staffa», da approvare)
    ("Valigetta", r"^(?:klauke )?valigia\b"),
    ("Batteria", r"\bbatteria\b", r"\b(?:novopress|i-press)\b", INCERTO),
    ("Tagliatubi", r"^(?:tagliatubi|(?:due)?cento tagliatubi)\b"),
    ("Tagliatubi", r"^rotella tagliatubo\b", INCERTO),
    ("Raschiatubo", r"^spelatubi\b", INCERTO),                           # toglie il rivestimento del tubo steelPRES
    ("Smussatore", r"^sbavatore universale tubi\b", INCERTO),
    ("Compensatore di dilatazione", r"^compensatore dilatazione\b"),
    ("Compensatore di dilatazione", r"^tubo flessibile (?:omega|rettilineo)$", r", inoxpres 199/00[12]\b", INCERTO),
    ("Curva / Gomito", r"^tubo ricurvo\b", INCERTO),
    ("Flangia cieca", r"^flangia cieca\b"),
    ("Flangia libera / scorrevole", r"^flangia (?:libera|scorrevole)\b"),
    ("Flangia piana / a collarino", r"^flangia$", r", articolo 425/", INCERTO),
    ("Cartella / bocchello per flangia libera", r"^(?:cartella appoggio|bocchello per flangia)\b"),
    ("Sorpasso", r"^(?:s di scavalcamento|scavalco singolo)\b"),
    ("Raccordo a Y", r"^deviazione y$"),
    ("Raccordo a croce", r"^croce(?: 90°)?$", r", (?:articolo 180l?|steelpres 399)$"),
    ("Tee", r"^raccordo 3 vie con flangia$", INCERTO),
    ("Valvola a sfera", r"^valvola wafer\b", INCERTO),
    ("Nebulizzatore", r"^nebulizzatore\b"),
    ("Nebulizzatore", r"^attacco nebulizzatore\b", INCERTO),
    ("Nastro PTFE", r"^nastro ptfe\b"),
    ("Sigillante", r"^pasta professionale$", INCERTO),
    # ---- Ercos - Ponsi (2026-11-25): arredo bagno (sedili WC Ponsi e loro ricambi, piatti e box doccia, rubinetteria,
    # colonne/soffioni/doccette, sanitari, lavabi, mobili, specchi, vasche). Tipi nuovi per i prodotti del bagno. Falsi amici
    # (NON uniti): «Miscelatore termostatico» di Caleffi = valvola miscelatrice dell'impianto, NON il miscelatore termostatico
    # della doccia (rubinetteria: «Miscelatore doccia»); «Leva» di Effebi/Aquatechnik = leva di valvola, NON la leva del
    # miscelatore; «Cartuccia» di Caleffi/Euroacque = cartuccia filtrante/addolcitore, NON la cartuccia a dischi del
    # miscelatore; «Doccetta per cucina» di Neoperl resta sua (le doccette del bagno: «Doccetta»); «Canalina guscio» di
    # Aquatechnik = guscio per tubi, NON la canalina di scarico della doccia; «Colonna di scarico per vasca» NON e' la colonna
    # doccia ne' la colonna (mobile); «Corpo rubinetto/valvola» NON e' il corpo incasso del miscelatore. Uniti: «Presa acqua
    # tonda in ottone» = la presa acqua di Piana; griglia copripiletta del piatto doccia in «Griglia per piletta» (giallo);
    # flessibili doccia in «Flessibile» (giallo); scarico saltarello e valvola di scarico del piatto in «Piletta» (giallo).
    ("Sedile WC", r"^sedile\b"),
    ("Cerniera per sedile WC", r"^cerniera\b", r"^cerniera\b.*\b(?:sedil|tubetto|bs ter|bsope|esedra|conca|rio|aretusa|"
                                               r"diagonal|universali|doccetta|regolabile passante|singola fissa|girevole|fissa)"),
    ("Gommino / blocchetto per sedile WC", r"^(?:gommini|coppia blocchetti espansione)\b"),
    ("Kit di fissaggio", r"^kit viti fissaggio sedil[ei]\b"),
    ("Piatto doccia", r"^piatto doccia\b"),
    ("Kit riparazione piatto doccia", r"^kit riparazione piatto doccia\b"),
    ("Griglia per piletta", r"^griglia(?: copripiletta)?\b", r"\bpiatto doccia\b", INCERTO),
    ("Canalina doccia", r"^canalina doccia\b"),
    ("Piletta", r"^(?:scarico saltarello|valvola di scarico piatti doccia)\b"),
    ("Box doccia", r"^(?:walk-in|parete fissa|porta (?:saloon|a soffietto|scorrevole|pivottante|a battente)|lato scorrevole|"
                   r"fisso 3° lato|box doccia|box semitondo)\b"),
    ("Accessorio per box doccia", r"^(?:set carrellini|kit carrellini|kit viteria completo box|guarnizion[ei] (?:chiusura "
                                  r"magnetica|verticali)|set guarnizione box|profilo di compensazione|kit anticalcare per "
                                  r"box)\b"),
    ("Accessorio per box doccia", r"^maniglia \(1 pezzo\)", INCERTO),
    ("Miscelatore lavabo", r"^miscelatore (?:monocomando )?lavabo\b"),
    ("Miscelatore bidet", r"^miscelatore (?:monocomando )?bidet\b"),
    ("Miscelatore doccia", r"^miscelatore (?:monocomando |termostatico )?(?:doccia|incasso doccia)\b"),
    ("Miscelatore vasca", r"^miscelatore (?:monocomando |termostatico )?vasca\b"),
    ("Miscelatore lavello", r"^miscelatore (?:monocomando )?lavello\b"),
    ("Parte esterna per miscelatore da incasso", r"^parte esterna\b"),
    ("Corpo incasso per miscelatore", r"^(?:corpo incasso|incasso termostatico con box|box con corpo incasso)\b"),
    ("Prolunga per miscelatore da incasso", r"^(?:kit prolunghe per incasso|prolunghe cartuccia)\b"),
    # (NON le cartucce dei miscelatori termostatici d'impianto di Caleffi 5230/163: restano in «Cartuccia»)
    ("Cartuccia per miscelatore", r"^(?:cartuccia|elemento termostatico)\b", r"\b(?:lavabo|bidet|doccia|vasca|versilia|itf)\b|"
                                                                         r"\bbncol|^elemento termostatico per tutti"),
    ("Deviatore per miscelatore", r"^deviatore\b", r"\b(?:incasso|miscelatore)\b"),
    ("Leva / maniglia per miscelatore", r"^(?:leva|maniglia)\b", r"\b(?:miscelator|cartuccia|deviatore|vasca|ecostyle|"
                                                                r"la0|bi0|lavabo)"),
    ("Colonna doccia", r"^colonna doccia\b"),
    ("Asta doccia / gruppo saliscendi", r"^(?:gruppo saliscendi|saliscendi per colonne)\b"),
    ("Soffione doccia", r"^soffione\b"),
    ("Braccio doccia", r"^braccio doccia\b"),
    ("Doccetta", r"^doccetta\b", r"\bdoccetta in (?:abs|ottone)\b"),
    ("Kit doccia", r"^kit (?:doccia|soffione|presa acqua con doccetta)\b"),
    ("Flessibile", r"^flessibile (?:a doppia graffatura|antitorsione silverflex)\b"),   # Ercos, tipo doccia (2026-11-27)
    ("Presa acqua / curvetta di raccordo", r"^(?:supporto con presa acqua|presa d'acqua)\b"),
    ("Idroscopino", r"^idroscopino\b"),
    ("Lavabo", r"^lavabo\b"),
    ("Vaso WC", r"^vaso\b", r"\bfilo parete\b"),
    ("Bidet", r"^bidet\b"),
    ("Vasca da bagno", r"^vasca\b", r", (?:ibiza|rodi|lumina|beta)$"),
    ("Mobile bagno", r"^(?:base sottolavabo|colonna \d (?:ante|anta)|pensile con specchio|top (?:per base|sospeso)|"
                     r"consolle sospes[oa]|cassetto per consolle|vano a giorno)\b"),
    ("Mobile bagno", r"^(?:inserto per (?:consolle|cassetto)|coppia staffe regolabili|maniglia cassetto)\b", INCERTO),
    ("Specchio bagno", r"^specchio\b"),
    ("Accessorio bagno", r"^(?:porta salviette|porta rotolo|porta scopino|piantana)\b"),
    # ---- GBD SPA (2026-11-24): canne fumarie e canali da fumo (monoparete inox PL/B/PL/CRM/PL/N/PL, doppia parete N/CA,
    # flessibili inox FO e PP PF, rigidi PP PR, coassiali PC/CB, acciaio porcellanato SP/LS). Come i canali dell'aria di Air
    # Control, gli ELEMENTI della canna vanno nei tipi comuni: elemento diritto, elemento regolabile (giallo) e tubazione
    # flessibile -> Tubo; elemento a T -> Tee; gomito -> Curva / Gomito; aumento -> Riduzione; manicotto, tappo, rosone,
    # guarnizione, nastro, vernice, silicone ai tipi esistenti; il collare a parete e' un collare di fissaggio a muro come
    # quelli di Air Control/Oter. Falsi amici (tipi nuovi): «Fascia di sicurezza/parapioggia» = fascia coprigiunto della
    # canna, NON la fascia perimetrale del riscaldamento a pavimento; «Ispezione» della canna fumaria (sportello/tappo per la
    # pulizia) NON l'ispezione del tubo di scarico delle acque di Bampi; «Adattatore flex-rigido» e «Giunzione» = passaggio
    # tubo rigido/flessibile della canna, NON l'adattatore idraulico; «Terminale» (antivento, conico, a becco di flauto,
    # cappe) = comignolo, NON il terminale per collettore/tubi isolati; «Distanziatore» = centratore del tubo nel camino;
    # «Staffa a parete» e «Supporto light» = supporti della canna; «Attacco caldaia» / «Partenza verticale coassiale» =
    # partenza del condotto fumi dalla caldaia. «Sonda per PL - CA» e il sifone raccogli condensa in giallo.
    ("Tee", r"^elemento a t\b.*\bcon ispezione\b", ANCHE("Ispezione per canna fumaria")),
    ("Tee", r"^elemento a t\b.*\bcon scarico condensa\b", ANCHE("Scarico condensa per canna fumaria")),
    ("Tee", r"^elemento a t\b", r", serie (?:crm/|b/|n/)?(?:pl|pr|pf|pc|cb|sp|ls|n/ca)\b"),
    ("Ispezione per canna fumaria", r"^(?:ispezione|elemento diritto con ispezione|sportello ispezione)\b",
     r", serie (?:crm/|b/|n/)?(?:pl|pr|pf|pc|cb|sp|ls|n/ca)\b"),
    ("Tubo", r"^elemento regolabile\b", r", serie (?:crm/|b/|n/)?pl\b", INCERTO),
    ("Tubo", r"^(?:elemento diritto|tubazione flessibile|tubo flessibile)\b", r", serie (?:crm/|b/|n/)?(?:pl|pr|pf|fo|pc|cb|sp|ls|n/ca)"),
    ("Tubo", r"^elemento diritto\b", r"\bmonoparete ø110$"),          # MP50-110 (senza sigla, Serie PL)
    ("Fascia coprigiunto per canna fumaria", r"^fascia (?:di sicurezza|parapioggia)\b"),
    ("Terminale per canna fumaria", r"^(?:terminale (?:antivento|conico|a becco|orizzontale|verticale)|cappa (?:antivento|per "
                                    r"ventilazione|con lamelle|parapioggia))\b", r", serie "),
    ("Terminale per canna fumaria", r"^(?:piastra terminale|griglia (?:di scarico|aspirazione)|rete di testa per aspirazione|"
                                    r"parafoglie|passaggio muro esterno per presa aria)\b", r", serie ", INCERTO),
    ("Prelievo fumi", r"^prelievo fumi\b"),
    ("Scarico condensa per canna fumaria", r"^scarico condensa\b"),
    ("Scarico condensa per canna fumaria", r"^(?:separatore dei condensati|sifone raccogli condensa)\b", INCERTO),
    ("Adattatore per canna fumaria", r"^(?:adattatore (?:easy |rigido|flex)|giunzione (?:flex|rigido)|kit adattatore easy|"
                                     r"kit (?:flex|rigido)|raccordo rigido flex)", r", serie "),
    ("Raccordo a muro per canna fumaria", r"^raccordo a muro\b", r", serie "),
    ("Distanziatore per canna fumaria", r"^(?:distanziatore|distanziale monoparete)\b", r", serie "),
    ("Supporto per canna fumaria", r"^(?:supporto (?:light|alla sommità)|staffa a parete|collare\+coppella supporti)\b", r", serie "),
    ("Supporto per canna fumaria", r"^collare per sommità cavedio\b", r", serie ", INCERTO),
    ("Collare di fissaggio", r"^collare a parete\b", r", serie "),
    ("Piastra di esalazione / ventilazione", r"^(?:piastra di esalazione|corredo di esalazione)\b"),
    ("Regolatore di tiraggio", r"^regolatore di tiraggio pozzetto\b", INCERTO),   # Caleffi 529: termostatico (caldaie a legna)
    ("Regolatore di tiraggio", r"^regolatore di tiraggio\b"),
    ("Regolatore di tiraggio", r"^elemento con valvola\b", r", serie ls\b", INCERTO),   # valvola nel canale da fumo (LS)
    ("Attacco caldaia per condotto fumi", r"^(?:attacco (?:multi )?caldaia|partenza verticale coassiale|adattatore caldaia)\b",
     r", serie "),
    ("Attacco caldaia per condotto fumi", r"^gomito attacco (?:multi )?caldaia\b", ANCHE("Curva / Gomito")),
    ("Coppella isolante", r"^coppella\b", r", serie pl\b"),
    ("Coppella isolante", r"^materasso fvat\b", INCERTO),
    ("Sonda", r"^sonda per pl - ca$", INCERTO),
    ("Rosone", r"^rosone di copertura\b", r", serie "),                 # copre il foro del muro/soffitto attorno al tubo
    ("Riduzione", r"^aumento\b", r", serie "),
    # ---- Piana (2026-11-24): minuteria idrosanitaria in ottone (aeratori, canne, cannucce, curvette, rubinetti sottolavabo /
    # lavatrice / cassetta WC, canotti, rosoni, eccentrici, raccorderia gialla e cromata, tubetti in rame, flessibili inox).
    # Il tipo viene dai titoli delle pagine di www.pianagozzano.it. Falsi amici: i CANOTTI Piana sono tubi di scarico in
    # ottone Ø26-40 per sifoni (non il canotto del plenum di Air Control ne' il canotto WC DN40/45 di Bampi: si distinguono
    # dal nomeV1 «Ø26»); la «Vite doppia» e il «Tuttofiletto» sono nipples maschio/maschio (non le viti Fischer/Oter); la
    # «Barra filettata» e' in ottone 1/2" gas (non la barra metrica di Fischer/Oter: giallo); il «Rompigetto» e' un terminale
    # del rubinetto come l'aeratore (non il rompigetto delle valvole Caleffi); l'«Eccentrico» e' il raccordo eccentrico per
    # miscelatori/radiatori (non la riduzione eccentrica di scarico di Lira/Bampi); i «Raccordi di giunzione» sono raccordi per
    # tubo di rame Ø10-14 con calotta. Rubinetti sottolavabo e per cassetta WC nel «Rubinetto di arresto» come gia' Effebi Star
    # e Bampi «Rubinetto di arresto WC».
    ("Cartuccia per aeratore", r"^interno per aeratore\b"),
    ("Aeratore", r"^rompigetto a snodo\b", r"^rompigetto a snodo m24x1\b"),
    ("Snodo per aeratore", r"^snodo$", r"^snodo m22x1 maschio\b"),
    ("Doccetta per cucina", r"^doccetta tipo economico a snodo\b", INCERTO),   # doccetta sul filetto dell'aeratore
    ("Cannuccia flessibile", r"^cannuccia\b"),
    ("Canna per rubinetto", r"^canna tipo [suj] con aeratore$"),
    ("Curvetta sottolavabo", r"^curvetta sottolavabo\b"),
    ("Presa acqua / curvetta di raccordo", r"^(?:curvetta di raccordo|presa acqua)\b"),
    ("Rubinetto di arresto", r"^rubinetto combinato per sottolavabo e lavatrice\b", ANCHE("Rubinetto per lavatrice")),
    ("Rubinetto di arresto", r"^rubinetto sottolavabo\b", r"^rubinetto sottolavabo (?!.*\bstar\b)"),
    ("Rubinetto di arresto", r"^(?:rubinetto|completo) per cassetta wc\b"),
    ("Rubinetto per lavatrice", r"^rubinetto per lavatrice\b"),
    ("Raccordo per scaldacqua", r"^raccordo per scaldacqua$"),
    ("Canotto per scarico", r"^canotto (?:liscio|con cartella|con ghiera|con portagomma|curvo|eccentrico|rigato|telescopico)\b",
     r"^canotto .*ø\d\d(?!\d)"),
    ("Canotto per scarico", r"^tubo (?:a gomito|squadra)$", r"^tubo (?:a gomito|squadra) ø\d\d "),
    ("Rosone", r"^piastra rettangolare\b"),                      # piastra di copertura per canotto Ø26-30
    ("Rosone", r"^rosone\b", r"^rosone .*\bin (?:ottone|acciaio inox)\b"),
    ("Piastra per sifone", r"^piastra con alette per sifone lavatrice$"),
    ("Prolunga", r"^prolunga per retrogruppo\b"),
    ("Raccordo eccentrico", r"^eccentrico (?:prolungato|per radiatori|\d+ mm con rosone)\b"),
    ("Raccordo eccentrico", r"^coppia codoli eccentrici\b", INCERTO),   # Caleffi 165/6480: codoli eccentrici (erano senza famiglia)
    ("Calotta", r"^calotta e guarnizione modulo ingresso$", INCERTO),   # Giacomini P583Y (era senza famiglia), come le calotte Caleffi
    ("Nipplo", r"^(?:vite doppia|tuttofiletto|niples (?:lungo|corto|prolungato))\b"),
    ("Raccordo diritto", r"^raccordo di giunzione$"),
    ("Curva / Gomito", r"^(?:raccordo di giunzione a 90°|raccordo a squadra|raccordo 90° con alette di fissaggio|"
                       r"raccordo con placca di fissaggio)(?!\w)"),   # non \b: «90°» finisce con un non-carattere
    ("Tee", r"^raccordo di giunzione a tee\b"),
    ("Riduzione", r"^raccordo ridotto$"),
    ("Portagomma", r"^raccordo tre pezzi diritto con portagomma$", ANCHE("Bocchettone")),
    ("Regolatore di flusso", r"^raccordo portata costante$", INCERTO),   # sito Art. 0117 C «raccordo con regolatore di flusso»
    ("Raccordo a Y", r'^(?:distributore a y|raccordo "y")$'),            # anche Effebi Tof Link 136/OT (era senza famiglia)
    ("Calotta", r"^calotta (?:piatta|conica)\b"),
    ("Ghiera", r"^ghiera di riduzione$"),
    ("Tubetto di collegamento", r"^tubetto\b", r"^tubetto in rame\b"),
    ("Tubetto di collegamento", r"^squadretta$", r"^squadretta in rame\b", INCERTO),   # tubetto in rame piegato a squadra
    ("Tubo", r"^rotolo tubo$"),
    ("Flessibile", r"^flessibile antivibrante$", r"^flessibile in acciaio inox antivibrante\b", ANCHE("Giunto antivibrante")),
    ("Flessibile", r"^flessibile\b", r"^flessibile in acciaio inox dn"),
    ("Filtro", r"^filtro 450µm per rubinetto sottolavabo$", INCERTO),
    ("Maniglia", r"^maniglia con vite per rubinetto sottolavabo$"),
    ("Tappo per piletta", r"^tappo per piletta\b"),
    ("Tappo", r"^tappo (?:copriforo|per rubinetti)\b"),
    ("Distanziale per piletta", r"^distanziale (?:d\.65|ø60x48)\b", INCERTO),   # sito: «Distanziale per lavabo»
    ("Barra filettata", r"^barra filettata$", r"^barra filettata ø1/2\"", INCERTO),
    # ---- Euroacque (2026-11-24): trattamento acque (filtri, addolcitori, dosatori di polifosfati, anticalcari, defangatori,
    # prodotti chimici, pompe dosatrici, debatterizzatori UV, osmosi, test kit). Il tipo non scritto viene dalle pagine di
    # famiglia del sito (Lindo/HF/Rotos/Ecofiltro/Gigant/Nanofiltro «filtro autopulente», Thermomix Chiar «chiarificatore
    # defangatore», Nano Hot Mag «defangatore filtro magnetico», Smart «pompa dosatrice», Cond «dosatori a cristalli»).
    # Falsi amici: il «Vaso» di filtri e dosatori e' il bicchiere trasparente (non il vaso di espansione ne' il vaso WC); il
    # «Serbatoio» e' per i reagenti delle pompe dosatrici; la «Saracinesca multifunzione» resta fuori (non si sa se e' una
    # saracinesca come quelle Effebi/Giacomini); i «Protettivi» filmanti sono inibitori di corrosione (come X100 Sentinel, in
    # giallo); il «Rubinetto» e' quello da lavello dei sistemi sottolavello/osmosi (non il rubinetto di erogazione Giacomini);
    # il «Decapante» Caleffi e' per la saldatura (non il detergente/decapante per impianti); i «Contatore» lanciaimpulsi sono
    # contatori d'acqua a turbina (come i contatori volumetrici impulsivi di Caleffi).
    ("Filtro autopulente", r"^(?:filtro a turbina|filtro autopulente a elica|filtro ruotabile autopulente|mini filtro autopulente)\b"),
    ("Filtro autopulente", r"^filtro$", r"^filtro (?:ecofiltro|rotos)\b"),
    ("Filtro a cartuccia in linea", r"^kit trattamento acque piovane\b", INCERTO),   # Goodrain: 3 filtri a cartuccia (sito)
    ("Vaso di ricambio per filtro / dosatore", r"^vaso$", r"^vaso per "),
    ("Chiave", r"^chiave\b", r"\b(?:apertura filtri|filtro in plastica)"),
    ("Defangatore", r"^magnete di ricambio$", r"\bd/big mag\b", INCERTO),
    ("Filtro autopulente", r"^filtro (?:per sanitario|dis\. inox)\b", INCERTO),
    ("Filtro idrociclone", r"^filtro a sabbia idrociclone\b"),
    ("Filtro a cartuccia in linea", r"^(?:filtro in line|filtro a baionetta|prefiltro in line|prefiltro sedimenti)\b"),
    ("Filtro sottolavello / kit microfiltrazione", r"^(?:filtro sottolavello|kit filtro \+ rubinetto|kit microfiltrazione per acqua da bere)\b"),
    ("Chiarificatore", r"^chiarificatore automatico\b"),
    ("Deferrizzatore", r"^deferrizzatore\b"),
    ("Decloratore", r"^decloratore automatico\b"),
    ("Dearsenificatore", r"^dearsenificatore\b"),
    ("Defangatore", r"^filtro continuo$", r"thermomix/chiar", INCERTO),
    ("Defangatore", r"^filtro magnetico per riscaldamento\b"),
    ("Defangatore", r"^(?:mini defangatore|defangatore)\b"),
    ("Addolcitore", r"^(?:mini )?addolcitore\b"),
    ("Kit addolcimento a cartuccia", r"^kit (?:river )?addolcimento\b"),
    ("Resina per addolcitori", r"^resin[ae] (?:cationica|a letto misto)\b"),
    ("Materiale filtrante", r"^(?:graniglia di quarzo|carboni attivi vegetali di ricambio)\b"),
    ("Detergente per resine", r"^(?:prodotto per lavaggio resine|rinovadepur)\b"),
    ("Produttore di cloro", r"^produttore di cloro\b"),
    ("By-pass per addolcitore", r"^by-pass di (?:esclusione|miscelazione)\b"),
    ("Valvola di scarico automatica con timer", r"^(?:valvola di scarico automatica con timer|timerwash)\b"),
    ("Dosatore di polifosfati", r"^(?:dosatore(?! per colla)|condizionatore a cristalli|assieme di dosatore|apparecchio per dosaggio fosfati|dosella)\b"),
    ("Ricarica per dosatore", r"^(?:cristalli di ricambio|polvere di ricambio|polifosfato in bustine|ricariche da \d+ g|ricarica polifosfati)\b"),
    ("Ricarica per dosatore", r"^(?:polifosrapid|blister)\b", r"polifosrapid"),
    ("Ricarica per dosatore", r"^eurosil 18/1 dos\b"),
    ("Vaso di ricambio per filtro / dosatore", r"^vaso (?:filtr[oi]|dosatore|defangatore|condizionatore|per |di ricambio|compact evo)"),
    ("Contenitore", r"^contenitore vuoto\b"),
    ("Cartuccia", r"^(?:cartucce|candel[ae])\b"),
    ("Pompa dosatrice", r"^(?:pompa dosatrice|mini pompa dosatrice|pompetta idrodinamica)\b"),
    ("Accessorio per pompa dosatrice", r"^(?:lancia (?:di aspirazione|d'iniezione)|sensore di flusso con led|kit collegamento 2 pompe|staffa per fissaggio frontale pompa)\b"),
    ("Serbatoio per reagenti", r"^serbatoio (?:di sicurezza|verticale|da \d+ l)\b"),
    ("Stazione di dosaggio", r"^(?:pannello assemblato|pannello compact antilegionella|euro/leg/)"),
    ("Generatore di biossido di cloro", r"^generatore automatico$", r"euro/lotus"),
    ("Contatore volumetrico", r"^contatore 1 impulso\b"),
    ("Debatterizzatore UV", r"^debatterizzatore\b"),
    ("Lampada UV", r"^lampada(?: uv)?\b", r"^lampada (?:per 4\d\d|uv \d+ w \(osmokit)"),
    ("Anticalcare", r"^(?:magnetizzatore|anticalcare (?:multidiametro|elettronico)|sistema trattamento calcare)\b"),
    ("Pompa di lavaggio impianti", r"^pompa (?:di lavaggio speciale|lavaggio impianti e disincrostazione)\b"),
    ("Pompa di lavaggio impianti", r"^pompa per disincrostazioni\b", INCERTO),
    ("Pompa manuale di caricamento", r"^pompa manuale di caricamento\b"),
    ("Kit salvacaldaia", r"^(?:kit salvacaldaia|kit composto da filtro defangatore|kit defangatore \+ dosatore|kit no scarico)\b"),
    ("Kit salvacaldaia", r"^kit (?:solo|breccia)$", INCERTO),
    ("Neutralizzatore di condensa", r"^neutralizzatore\b"),
    ("Neutralizzatore di condensa", r"^neutral box/pump$"),
    ("Neutralizzatore di condensa", r"^(?:multi)?ricarica$|^kit ricambio$", r"\bper (?:minineutro|neutral)", INCERTO),
    ("Neutralizzante per disincrostazione", r"^polvere neutralizzante\b"),
    ("Inibitore di corrosione", r"^(?:protettivo(?! per osmosi)|2 in uno protettivo)\b", INCERTO),
    ("Inibitore di corrosione", r"^(?:risanante e filmante|filmante \+ risanante)\b", ANCHE("Pulitore per impianti")),
    ("Pulitore per impianti", r"^(?:defangante|detergente/decapante)\b"),
    ("Pulitore per impianti", r"^detergente$", r"eurospeed solar"),
    ("Pulitore lato fumi", r"^post pulizia per camere di combustione\b", INCERTO),
    ("Biocida", r"^sanitizzante biocida\b"),
    ("Biocida", r"^algol 110l\b"),
    ("Antigelo con inibitore", r"^liquido anticongelante\b"),
    ("Sigillante liquido per impianti", r"^autosigillante per perdite\b"),
    ("Condizionante chimico per acqua", r"^(?:deossigenante|antincrostante(?! per sistemi ro)|anticorrosivo|inibitore al silicato|declorante in polvere)\b"),
    ("Condizionante chimico per acqua", r"^euro oxy \d+ ag\b", INCERTO),
    ("Prodotto per osmosi", r"^(?:protettivo per osmosi|antincrostante per sistemi ro)\b"),
    ("Disinfettante per acqua", r"^(?:ipoclorito liquido|trattamento disinfettante anticorrosivo)\b"),
    ("Igienizzante", r"^(?:igienizzante|pulitore igienizzante|sanificanti igienizzanti)\b"),
    ("Disotturante per scarichi", r"^disotturante\b"),
    ("Kit di analisi dell'acqua", r"^(?:test kit|reagente per analisi|titolante durezza|strisce per analisi|soluzione per taratura|kit analisi|xs total test)\b"),
    ("Kit di analisi dell'acqua", r"^strumento (?:ph|conducibilità)$", INCERTO),
    ("Refrigeratore gasatore", r"^refrigeratore gasatore\b"),
    ("Refrigeratore gasatore", r"^spring/river \d+", INCERTO),
    ("Impianto a osmosi inversa", r"^(?:osmosi inversa diretta|osmokit uv ro|impianto osmosi industriale)\b"),
    ("Membrana per osmosi", r"^(?:kit 2 )?membran[ae] per osmosi\b"),
    ("Bombola CO2", r"^bombola (?:co2|ricaricabile da \d+ cc)\b"),
    ("Rubinetto per sistemi sottolavello", r"^rubinetto\b", r"^rubinetto (?:in ottone a 5 vie, elegant5|optional|1 via|3 vie|collo di cigno per spring)"),
    # presi dagli altri cataloghi (erano senza famiglia): Caleffi serie 5459/5377/5709, Giacomini K375
    ("Biocida", r"^c7 biocida\b"),
    ("Defangatore", r"^caleffi xs filtro defangatore magnetico\b"),
    ("Defangatore", r"^kit filtro defangatore magnetico\b", INCERTO),
    ("Kit salvacaldaia", r"^kit filtro defangatore e cleaner\b", INCERTO),
    ("Anticalcare", r"^dispositivo anticalcare\b"),
    ("Dosatore di polifosfati", r"^xp mini dosatore polifosfati\b"),
    ("Ricarica per dosatore", r"^sacchetto \d+g polifosfato\b", INCERTO),
    ("Vaso di ricambio per filtro / dosatore", r"^bicchiere trasparente per cartuccia filtrante\b", INCERTO),
    ("Inibitore di corrosione", r"^liquido protettivo\b", INCERTO),
    # ---- Ghidini Faustino Bosco (2026-11-23): sifoni, pilette e accessori di scarico per lavabo, bidet, lavello, doccia, vasca,
    # lavatrice e pavimento. Falsi amici: il «Pozzetto a pavimento» e' uno scarico a pavimento (non il pozzetto portasonda di
    # Watts/Caleffi), e la «Guaina adesiva impermeabilizzante» della canalina doccia non e' la guaina-pozzetto; il «Vitone» per
    # art. 333/334 e' la vite centrale della piletta (come la «Vite per piletta» di Lira, non il vitone delle valvole); il
    # «Codolo» con dado di pilette e sifoni e' un tubetto di scarico (non il codolo dei raccordi idraulici); la «Prolunga» in
    # ottone/PP di sifoni e pilette sta con le prolunghe di scarico di Lira (non la prolunga filettata Effebi ne' la telescopica
    # dell'aria di Air Control); «Dado» / «Ghiera zigrinata/con alette» da 1"…1.1/2" sono il dado del sifone (come Lira); i
    # «Tappo con meccanismo In & Out» chiudono la piletta; «Flangia», «Coperchio», «Cestello», «Ghiera con viti» sono ricambi
    # di pilette doccia/pavimento (non le flange dei raccordi). Pipeflex (tubo flessibile in PP) resta in «Tubo».
    ("Pozzetto / piletta a pavimento", r"^(?:pozzetto|piletta) a pavimento\b"),
    ("Guaina impermeabilizzante", r"^guaina adesiva impermeabilizzante\b"),
    ("Colonna di scarico per vasca", r"^colonna\b", r"^colonna (?:in ottone/rame )?per vasca\b"),
    ("Piletta", r"^pilettone sifonato\b"),
    ("Piletta", r"^scarico automatico con troppopieno$"),      # 576: piletta automatica per lavabo (sito «Pilette»)
    ("Troppopieno per lavabo", r"^troppopieno$", r"^troppopieno per lavabo\b"),
    ("Distanziale per piletta", r"^distanziale piletta\b"),
    ("Vite per piletta", r"^vitone$", r"^vitone per art\. 333/334$"),
    ("Codolo per scarico", r"^(?:solo )?codolo\b", r"^(?:solo codolo curvo \d+ mm|codolo (?:pehd ø40|diritto pvc) con dado in ottone)"),
    ("Prolunga per scarico", r"^prolunga\b",
     r"^prolunga (?:in ottone altezza 50 mm|con ghiera, modello lillo|telescopica (?:diritta )?con o-ring)"),
    ("Dado per sifone", r"^dado$", r"^dado ottone cromato$"),
    ("Dado per sifone", r"^ghiera (?:zigrinata|con alette)$", r"^ghiera (?:zigrinata|con alette) in polipropilene$", INCERTO),
    ("Dado per sifone", r"^ghiera$", r"^ghiera in abs per piastra inox$", INCERTO),
    ("Portagomma", r"^dado con portagomma$", r"^dado con portagomma in ottone$", INCERTO),
    ("Ghiera per piletta", r"^ghiera con (?:viti|guarnizione e foglio impermeabilizzante)\b",
     r"^ghiera (?:polipropilene con viti per art\. 363|inox con guarnizione e foglio)"),
    ("Tappo per piletta", r"^tappo con meccanismo$", r"\bcon meccanismo per piletta 49[68]\b"),
    ("Tappo per piletta", r"^tappo universale con ombrello$", INCERTO),   # 383: tappo ad espansione per scarichi a pavimento
    ("Tappo", r"^tappo (?:di )?ispezione\b", r"^tappo (?:di )?ispezione (?:art\. 115|con o-ring per art\. 470)", INCERTO),
    ("Flangia per piletta", r"^flangia(?: con o-ring)?$", r"^flangia (?:cromata|bianca)\b.*\bper art\. 3[67]\d"),
    ("Coperchio per piletta", r"^coperchio$", r"^coperchio abs cromato per (?:art\. 3[67]\d|slimmy)"),
    ("Cestello per piletta", r"^cestello (?:con guarnizioni|ferma sporco)$", r"\bper art\. (?:623|377/378/379)$"),
    ("Griglia per piletta", r"^griglia\b", r"^griglia (?:con guarnizioni per art\. 360|ottone cromata piletta a pavimento)"),
    ("Griglia per piletta", r"^griglia universale con valvola antiriflusso$", INCERTO),
    ("Piastra per sifone", r"^piastra$", r"^piastra per sifone lavatrice\b"),
    ("Sifone", r"^filtro e sifone$", r"^filtro e sifone per canalina doccia$", INCERTO),
    ("Raccordo per lavatrice e lavastoviglie", r"^(?:raccordo|attacco)\b",
     r"^(?:raccordo (?:completo per sifone lavatrice|lavatrice\b|maschio/femmina filettato con attacco lavatrice)|"
     r"attacco doppio per lavatrice)"),
    ("Raccordo per lavatrice e lavastoviglie", r"^raccordo completo$", r"^raccordo completo per sifone condensa$", INCERTO),
    ("Adattatore per scarico", r"^raccordo\b", r'^raccordo (?:femmina ø1\.1/4" x ø40 maschio|90° maschio/maschio con 2 ghiere)'),
    ("Guarnizione", r"^guarnizioni o-ring\b"),
    ("Morsetto per scarico", r"^morsetto$", r"^morsetto per vaso in gomma\b"),
    ("Tubo", r"^pipeflex\b"),                                             # tubo flessibile in PP (sito «PIPEFLEX IN PP»)
    ("Rosone", r"^rosone(?: conico)?$", r"^rosone (?:in polipropilene|ottone cromato|conico in ottone cromato per tubo eccentrico)$"),
    ("Valvola antiriflusso", r"^valvola antiriflusso$", r"^valvola antiriflusso per art\. 371$"),   # della piletta a pavimento 371
    # ---- Neoperl (2026-11-23): flessibili per acqua/gas/doccia/bruciatori, giunti estensibili, aeratori e cartucce, regolatori.
    # «Flessibile» = tubo flessibile di collegamento con attacchi (come i flessibili Bampi); l'antivibrante AVC-I anche in «Giunto
    # antivibrante». Falsi amici: il «Regolatore di portata» Neoperl (limitatore d'acqua da 1/2", 8-12 l/min, come i «Regolatore di
    # flusso» serie 534 di Caleffi) NON e' il regolatore di portata dell'aria di Air Control; la «Cartuccia interna» dell'aeratore
    # non e' la cartuccia di valvole e riduttori Caleffi; il «Giunto flessibile» TAM e' estensibile («Extensible metal hose», come
    # il «Giunto estensibile» Caleffi), non il giunto di raccordo; i giunti Parigas GD a soffietto compensano disassamenti e
    # dilatazioni (in giallo tra gli estensibili). Le chiavi degli aeratori stanno con le altre chiavi (attrezzi).
    ("Flessibile", r"^flessibile antivibrante$", r", avc-i \d+$", ANCHE("Giunto antivibrante")),
    ("Flessibile", r"^flessibile\b",
     r", (?:flexcore(?: green)?|parinox 253|mixinox 514|lavinox|kitchen-flex|chromalux (?:supreme|zero)|silver metallic|"
     r"sim-g|supergas|rc|st \d)$"),
    ("Flessibile", r"^tubo flessibile inox per valvole per apparecchi$", ANCHE("Tubo")),   # Teco RTD: flessibile gas come Supergas
    ("Giunto estensibile", r"^giunto flessibile$", r", tam$"),
    ("Giunto estensibile", r"^giunto (?:gds-mm|fl-fl)$", r", parigas gd$", INCERTO),
    ("Regolatore di flusso", r"^regolatore di (?:flusso|portata)$", r"^regolatore di (?:flusso|portata) .*\bl/min\b"),
    ("Cartuccia per aeratore", r"^cartuccia(?: interna)?$", r"^cartuccia (?:interna )?per (?:m\d|ø3/8)"),
    ("Aeratore", r"^aeratore\b"),
    ("Aeratore", r"^scatola aeratori servizio$"),
    ("Chiave", r"^(?:chiavi pl-rc [yz]|assortimento di chiavette per aeratore)$", INCERTO),
    ("Doccetta per cucina", r"^doccetta per cucina$"),
    ("Snodo per aeratore", r"^snodo per bidet$", r"^snodo m24x1 x m24x1\b"),
    ("Pulisci tubi", r"^pulisci tubi\b"),
    ("Kit di montaggio per caldaia", r"^kit di montaggio per caldaia\b"),
    ("Rosone", r"^rosone esagonale$", r"\bin acciaio inox, sacchetto da \d+ pezzi$"),
    # ---- Bampi (2026-11-23): scarico in polipropilene Bamplast PP-tech, accessori di scarico, cassette e ricambi WC.
    # «Braga» = derivazione di scarico (non il Tee dei raccordi in pressione); «Aumento», «Bicchiere ridotto», «Riduzione
    # eccentrica» = Riduzione. Falsi amici: «Manicotto spegnifiamma» = collare tagliafuoco (come il «Collare antincendio» di Oter,
    # non un manicotto); «Manicotto per WC» = raccordo del vaso (non il manicotto dei tubi); il «Collare» Polo-clip fissa i tubi
    # («Collare di fissaggio», non i collari a saldare di Aquatechnik); «Morsetto» in gomma = raccordo dello scarico (non il morsetto
    # per travi di Fischer/Oter); «Canotto» del WC (non il canotto del plenum di Air Control); «Leva», «Coperchio», «Cestello»,
    # «Piletta per valvola», «Prolunga per Magnetic», «Campana WC», «Servomotore WC» sono pezzi della cassetta WC (non leve di
    # valvole, coperchi di cassette per collettori, cestelli raccogli polvere, pilette di lavabo, prolunghe filettate, campane e
    # servomotori di valvole Caleffi); «Placca» di comando WC (non la placca di copertura delle cassette Caleffi); la «Batteria
    # pneumatica con galleggiante» e' un meccanismo di scarico (non la batteria elettrica).
    ("Braga", r"^braga\b"),
    ("Riduzione", r"^(?:aumento|bicchiere ridotto|riduzione eccentrica)$"),
    ("Manicotto", r"^bicchiere 3 lunghezze$", INCERTO),
    ("Tappo", r"^tampone ridotto doppio$", INCERTO),
    ("Ispezione per tubo di scarico", r"^ispezione\b"),
    ("Collare antincendio", r"^manicotto spegnifiamma\b"),
    ("Banda tagliafuoco", r"^banda termoespandente$"),
    ("Collare di fissaggio", r"^collare$", r", polo-clip 18\d\d$"),
    ("Manicotto per WC", r"^manicotto (?:per )?wc\b"),
    ("Raccordo adattatore", r"^raccordo di transizione\b", INCERTO),
    ("Guarnizione", r"^anello$", r"^anello in gomma .*per raccordi in polipropilene"),
    ("Tubo isolante", r"^guaina isolante$", r", fonodbam$"),
    ("Lastra isolante", r"^lastra stratificata$", r", fonoecodbam$", INCERTO),
    ("Placca di comando WC", r"^(?:placca|controplacca)\b",
     r"(?:, (?:flow|ti|queen|vega|wave|tess|trix|blind|iota|zeta)$|^placca (?:cieca|con leve) wc|^controplacca con leve)"),
    ("Cassetta di scarico WC", r"^cassetta wc\b"),
    ("Telaio per sanitari sospesi", r"^telaio (?:con dima )?per (?:wc|bidet|lavabo)\b"),
    ("Telaio per sanitari sospesi", r"^modulo bidet$"),   # tipi/cassetta_wc.py
    ("Pulsante di scarico WC", r"^pulsante\b",
     r"(?:, push (?:dual|inc|metal|total|total one|one)$|, foot (?:ext|inc)$|per dual ?valv?e?$|^pulsante pneumatico da incasso/esterno)"),
    ("Galleggiante per cassetta WC", r"^galleggiante\b"),
    ("Galleggiante per cassetta WC", r"^batteria pneumatica con galleggiante\b", ANCHE("Valvola di scarico WC")),
    ("Valvola di scarico WC", r"^(?:valvola (?:wc|doppio scarico|singolo scarico|pneo|pneumatica 2 tasti|e pulsante)|kit valvola pneumatica)\b"),
    ("Leva di scarico WC", r"^leva\b", r"(?:, per (?:vela|blanka)|, riviera)$"),
    ("Piletta per valvola di scarico WC", r"^piletta (?:per )?valvola\b"),
    ("Prolunga per galleggiante", r"^prolunga$", r", per magnetic$"),
    ("Kit prolunga per cassetta WC", r"^kit prolunga$", r", per andromeda$"),
    ("Canotto per WC", r"^canotto\b", r"^canotto (?:dn|prolungato|telescopico)"),
    ("Morsetto per scarico", r"^morsetto\b", r"^morsetto (?:in gomma|wc|di riduzione wc)"),
    ("Coperchio per cassetta WC", r"^coperchio (?:completo|wc)$"),
    ("Cestello per valvola di scarico WC", r"^cestello valvola\b"),
    ("Campana di scarico WC", r"^campana wc$"),
    ("Servomotore per placca WC", r"^servomotore wc$"),
    ("Tubo di cacciata", r"^(?:kit )?tub[oi] di cacciata\b"),     # 2026-11-27: «tubi?» non prendeva «tubo» (Bampi)
    ("Aspiratore WC", r"^(?:aspiratore wc|scatola e aspiratore wc)\b"),
    ("Aspiratore WC", r"^(?:tubo di collegamento|modulo umidit)", r"\bsnif\b", INCERTO),
    ("Membrana per galleggiante", r"^membrana$", r", per (?:dualfill|magnetic)$"),
    ("Riduttore di flusso", r"^riduttore di flusso\b"),
    ("Rosone", r"^rosone$", r"^rosone dn\d+$"),
    ("Rubinetto di arresto", r"^rubinetto di arresto\b"),
    ("Batteria", r"^batteria$", r"^batteria per placca wave$"),
    ("Carica batteria", r"^carica batteria$"),
    ("Vite", r"^viti l\.\d+$", INCERTO),
    ("Valvola antiriflusso", r"^piattello$", r"^piattello in acciaio inox per valvola dn\d+$", INCERTO),
    ("Smussatore", r"^smussatore\b"),
    ("Smussatore", r"^sbavatore per pulizie fori/testate tubi$", INCERTO),          # Aquatechnik: sbavatore, non smussatore
    ("Flessibile", r"^flessibile\b", r'^flessibile (?:ø3/8"fx3/8"f|wc, per bsilent)'),
    ("Kit predisposizione", r"^kit predisposizione\b", r", bclean (?:inside|side)$"),
    ("Kit di bloccaggio", r"^kit di bloccaggio$", r", per pulsar$"),
    ("Kit trasformazione per cassetta WC", r"^kit trasformazione (?:alta posizione|pneumatica)$"),
    ("Lubrificante", r"^lubrificante\b"),                                             # anche Aquatechnik (perno conico)
    ("Lubrificante", r"^grasso per o-ring$", INCERTO),                                 # Aquatechnik Safety-Plus
    ("Nastro isolante acustico", r"^nastro (?:isolante|stratificato)$", r", fono(?:eco)?dbam$"),
    ("Materassino disaccoppiante per sanitari", r"^materassino disaccoppiante wc$"),
    ("Materassino disaccoppiante per sanitari", r"^membrana antirumore per sanitari$", INCERTO),   # Fischer
    # ---- K-Flex (2026-11-23): isolanti elastomerici per tubazioni e loro finiture. Falsi amici: il «Tubo isolante» e' la guaina
    # di isolante che si infila sul tubo (non un tubo dell'impianto: i tubi Twin Solar invece SONO tubi e restano in «Tubo»);
    # «Curva 90°» in PVC / alluminio Blech e «Tee preformato» in PVC sono gusci di finitura sopra l'isolante (non raccordi
    # «Curva / Gomito» e «Tee»); il «Tubo» Blech MT500 e' il mantello in alluminio; la «Fascia isolante bituminosa» e' un nastro
    # (non la fascia perimetrale del pavimento radiante); il «Terminale» in alluminio chiude le testate dei tubi isolati (non il
    # terminale per collettore); i «Chiodini» in plastica fissano le lamine (non i chiodi Fischer/Oter). Presi anche: «Guaina
    # isolante» Ø75/Ø90 di Air Control (in giallo), le colle per profili e il nastro in alluminio di Air Control, la vernice
    # Safety-Plus di Aquatechnik (in giallo).
    ("Tubo isolante", r"^tubo isolante\b(?! per vmc)"),
    ("Tubo isolante", r"^guaina isolante$", r"^guaina isolante ø\d+, rotolo\b"),
    ("Tubo isolante", r"^isolante$", r"^isolante in lana di vetro spessore \d+ mm, ø\d+$"),   # Air Control, canali dell'aria
    ("Lastra isolante", r"^lastra isolante\b"),
    ("Curva di rivestimento", r"^curva 90°", r", (?:pack ca 200 w|se 90 3s|blech cu501)$"),
    ("Tee di rivestimento", r"^tee preformato\b", r"\bin pvc\b"),
    ("Tubo di rivestimento", r"^tubo\b", r", blech mt500$"),
    ("Lamina di rivestimento", r"^lamina\b", r", (?:pack rs 590|r 200)$"),
    ("Nastro adesivo", r"^nastro adesivo\b"),
    ("Nastro adesivo", r"^nastro\b", r", (?:cloth duct(?: 1[68]04h)?|duct 1604h|alu aa 130 pe cw|alu black(?: pe)? cw|alu ar 107)$"),
    ("Nastro adesivo", r"^nastro butilico\b", INCERTO),                  # nastro sigillante autoadesivo (pagina K-Flex)
    ("Nastro anticondensa", r"^nastro anticondensa\b"),
    ("Nastro anticondensa", r"^isolina anticondensa$", INCERTO),         # Air Control: «isolina» non spiegata dal catalogo
    ("Nastro anticondensa", r"^(?:nastro isolante autoadesivo|fascia isolante bituminosa)\b", INCERTO),   # isolano contro la condensa
    ("Benda per tubi isolati", r"^benda\b", r"^benda (?:guttagena|vinilica) in pvc\b"),
    ("Adesivo", r"^colla\b"),                                            # colle K-Flex K 414/K 420 e colle per profili Air Control
    ("Vernice", r"^vernice pr 094g\b", INCERTO),                         # Aquatechnik Safety-Plus: non dice per che cosa
    ("Vernice", r"^vernice\b"),
    ("Diluente", r"^diluente\b"),
    ("Dosatore per colla", r"^dosatore per colla\b"),
    ("Terminale per tubi isolati", r"^terminale$", r"^terminale in alluminio \d+ x \d+ mm, rotolo\b"),
    ("Chiodino in plastica", r"^chiodino\b"),
    ("Supporto per isolante", r"^supporto adesivizzato\b", r", k-fix$"),
    ("Guarnizione", r"^guarnizione isolante in pe\b", INCERTO),          # guarnizione in rotolo per le flange dei canali
    ("Dado", r"^dado$", r"^dado dn\d+, \d+ pz$", INCERTO),               # dado dei raccordi Twin Solar (non si sa di che tipo)
    ("Rosetta", r"^rondella\b", r"^rondella dn\d+\b", INCERTO),
    ("Dima", r"^dima$", r"^dima per tubi twin solar\b", INCERTO),
    ("Ogiva", r"^ogiva\b"),
    ("Kit estensione", r"^kit estensione\b", r", k-flex twin solar$"),
    ("Collarino ovale", r"^collarino ovale\b"),
    ("Cartellatrice", r"^cartellatrice\b"),
    ("Sbobinatrice", r"^sbobinatrice\b"),
    ("Devolgitore", r"^devolgitore\b"),
    ("Punteruolo", r"^punteruolo\b"),
    # ---- Lira SPA (2026-11-23): scarichi di lavelli, lavabi, bidet e lavatrici (sifoni Spazio, pilette Basket/Salterello,
    # prolunghe Jolly, valvole di aerazione Durgo / antigorgoglio Glu-glu Stop). Falsi amici: la «Prolunga» Jolly e' un tubo di
    # scarico (non la prolunga filettata in ottone di Effebi); «Tappo a maniglia / per salterello» chiude la piletta (non e' il
    # tappo filettato dei raccordi); «Vite a taglio moneta» e' la vite centrale della piletta (non la vite di fissaggio Fischer/
    # Oter); il «Tronchetto» Ø1.1/2"x40 e' un pezzo di scarico (non il tronchetto INAIL di Watts); il «Dado» 1.1/2" e' la ghiera
    # del sifone (non il dado metrico); «Valvola di aerazione / antigorgoglio» fa entrare aria nello scarico (non e' la valvola
    # di sfogo aria degli impianti); gli adattatori di scarico non sono gli adattatori idraulici di Aquatechnik/Caleffi/Teco.
    ("Sifone", r"^sifone scarico per gruppo (?:di )?sicurezza\b"),   # Caleffi 319, Watts SIF: tipo «… condensa / di impianto»
    ("Sifone", r"^(?:kit )?sifone\b"),
    ("Sifone", r"^scarico, uscita\b", r"^scarico per lavabo disabili\b", INCERTO),
    ("Piletta", r"^piletta\b(?! passaparete)"),
    ("Tubo sfioratore", r"^tubo sfioratore\b"),
    ("Valvola di aerazione", r"^(?:kit con )?valvola (?:di aerazione|antigorgoglio)\b"),
    ("Griglia per piletta", r"^griglia\b", r"^griglia (?:per piletta basket|asportabile 2012/1912/1712)\b"),
    ("Tappo per piletta", r"^tappo\b", r"^tappo (?:a maniglia|per salterello|di ricambio per piletta)\b"),
    ("Vite per piletta", r"^vite\b", r"^vite (?:a taglio moneta|per piletta)\b"),
    ("Dado per sifone", r"^dado\b", r'^dado (?:ø1\.1/2" bianco$|00\d{4} \d gas\b)'),
    ("Tronchetto per sifone", r"^tronchetto$", r'^tronchetto ø1\.1/[24]"x40$'),
    ("Raccordo per lavatrice e lavastoviglie", r"^(?:raccordo|attacco)\b",
     r'^(?:raccordo (?:2 vie|/8 |1-1 per portagomma|ø1\.1/2"f con attacco per lavatrice)|attacco per lavatrice)'),
    ("Prolunga per scarico", r"^prolunga\b",
     r'^prolunga (?:jolly|ø1\.1/2"m/f con girello|adattatore 002436|telescopica 002502)\b'),
    ("Adattatore per scarico", r"^(?:adattatore|uscita uk)\b",
     r"^adattatore (?:00\d{4}|ø40$|ø1\.1/2\"mx|sifone/piletta)|^uscita uk completa\b"),
    ("Riduzione", r"^eccentrico \d+x\d+$", INCERTO),                    # «Eccentrico 32x40» (Linea Adattatori/Riduzioni)
    ("Portagomma", r"^kit portagomma\b"),
    ("Rosone", r"^rosone quadrato\b"),                                   # copre il foro del tubo di scarico nel muro
    # ---- Sentinel (2026-11-23): trattamento dell'acqua degli impianti (prodotti chimici, filtri Vortex, pompe Jetflush). Falsi
    # amici: il «Sigillante liquido» va nell'acqua dell'impianto (non e' il sigillante per filetti/giunti di Aquatechnik e
    # Fischer); il «Tubo di torbidita'» e' un test dell'acqua (non un tubo); la «Pompa di lavaggio» Jetflush non e' un
    # circolatore («Pompa» di Caleffi); «Riduttore del rumore» e' un additivo (non un riduttore di pressione). I filtri magnetici
    # Vortex fanno il lavoro del defangatore (Dirtmag, Watts) ma il catalogo li chiama «filtro»: Defangatore, in giallo.
    ("Inibitore di corrosione", r"^inibitore di corrosione\b"),
    ("Inibitore elettrolitico del calcare", r"^inibitore elettrolitico del calcare\b"),
    ("Antigelo con inibitore", r"^antigelo con inibitore\b"),
    ("Pulitore per impianti", r"^(?:pulitore fanghi|pulitore impianti critici|decapante universale)\b"),
    ("Pulitore lato fumi", r"^pulitore lato fumi\b"),
    ("Disincrostante", r"^disincrostante\b"),
    ("Biocida", r"^biocida\b"),
    ("Riduttore del rumore", r"^riduttore del rumore\b"),
    ("Sigillante liquido per impianti", r"^sigillante liquido per piccole perdite\b"),
    ("Test per l'acqua dell'impianto", r"^(?:tubo di torbidità|strisce per test di concentrazione)\b"),
    ("Defangatore", r"^filtro (?:sottocaldaia|ultracompatto|per impianti)\b", r", (?:eliminator )?vortex\d+", INCERTO),
    ("Pompa di lavaggio impianti", r"^pompa di lavaggio impianti\b"),
    ("Accessorio per pompa di lavaggio", r"^(?:filtro abbinabile a|elemento riscaldante per|magnete per) pompa di lavaggio\b"),
    ("Neutralizzatore di condensa", r"^neutralizzatore di condensa\b"),
    ("Neutralizzatore di condensa", r"^confezione di ricambi\b", r"\bcondensafe\+"),
    ("Additivo", r"^additivo$", r", x910$"),
    ("Kit filtro e additivo", r"^kit filtrazione e protezione permanente\b"),
    # ---- Oter (2026-11-23): collari, staffaggi, fissaggi per sanitari/radiatori (Oterfix) e raccordi filettati/a saldare
    # (Aquaoter); il nomeV1 finisce con «, articolo 846». Falsi amici: «Vite prolungata», «Tronchetto» (650-N), «Scorrevole»,
    # «Vite semplice» sono tubi filettati in acciaio (raccordi), non la vite di Fischer ne' il tronchetto INAIL di Watts;
    # «Tronchetto filettato» 920 e' una spina M8/M10; «Giunto» 154-01 e' un giunto per profilati (non un raccordo);
    # «Guaina/Profilo antivibrazione per collare» non e' un pozzetto; «Bandella in tessuto» non e' la bandella forata;
    # «Flangia fissaggio parete» e' la piastra per collari (come la flangia per CPE di Fischer), non una flangia da tubo;
    # «Riduzione/Adattatore per collare» non sono raccordi; i «Collare» sono collari di fissaggio (come Fischer/Air Control).
    ("Collare antincendio", r"^collare antincendio\b"),
    ("Collare di fissaggio", r"^collare\b", r", articolo \S+$"),
    ("Graffetta fermatubo", r"^graffetta\b", r", articolo \S+$"),
    ("Cavallotto (U-bolt)", r"^cavallotto\b", r", articolo \S+$"),
    ("Adattatore per collare", r"^(?:adattatore|riduzione) per collare\b"),
    ("Profilo antivibrazione per collari", r"^(?:profilo|guaina) antivibrazione per collare\b"),
    ("Kit di ancoraggio per collari", r"^kit per collari\b|^perno e tassello$"),
    ("Bandella in tessuto", r"^bandella\b", r"\bin tessuto\b"),
    ("Vite prolungata / tronchetto", r"^(?:vite prolungata|tronchetto)$", r", articolo (?:63[01]|650)-"),
    ("Vite prolungata / tronchetto", r"^(?:scorrevole|vite semplice)$", r", articolo (?:632|531)-", INCERTO),
    ("Spina filettata", r"^tronchetto filettato$", r", articolo 920$", INCERTO),
    ("Manicotto per barra filettata", r"^manicotto (?:per barre filettate\b|m\d+-m\d+)"),
    ("Manicotto", r"^mezzo manicotto\b", INCERTO),
    ("Dado", r"^dado rapido oter-block con tronchetto\b", INCERTO),
    ("Dado", r"^dado\b", r", articolo \S+$"),
    ("Vite", r"^(?:vite (?:a )?testa martello|vite martello|vite ferro/legno|vite autofilettante|bullone testa esagonale)\b"),
    ("Tassello", r"^tasselli\b"),
    ("Rosetta", r"^rondella\b"),
    ("Tappo di copertura", r"^tappino per profilati\b"),
    ("Tappo", r"^fondello bombato\b", INCERTO),
    ("Innesto a scarpa", r"^innesto a scarpa\b"),
    ("Flangia filettata", r"^flangia filettata a collarino\b"),
    ("Flangia piana / a collarino", r"^flangia (?:piana|a collarino)\b"),
    ("Flangia per collare", r"^flangia fissaggio parete\b"),
    ("Flangia per collare", r"^piastra fissaggio$", r", articolo 1025-i$", INCERTO),   # (il nomeV1 si confronta in minuscolo)
    ("Profilo di montaggio", r"^profilato$", r", articolo \S+$"),
    ("Piastra di base", r"^(?:piastra base\b|base profilo\b|base appoggio centrale\b)"),
    ("Mensola a sbalzo", r"^mensola (?:di )?(?:supporto|saldata|pesante)\b", r", articolo 1\d\d-\d\d$"),
    ("Supporto a parete per profilati", r"^supporto (?:a )?(?:parete )?(?:orizzontale|verticale)\b", r", articolo 1\d\d-\d\d$"),
    ("Connettore per profilati", r"^(?:piastra (?:angolare|congiunzione|di unione|a ponte|connessione)\b|piastra (?:9|13)\d° |"
                                 r"(?:squadra|collegamento|angolare universale|rinforzo per mensola|elemento rinforzo mensola)\b)"),
    ("Chiodo", r"^chiodi per bandella\b"),
    ("Connettore per profilati", r"^(?:giunto|cerniera sismica|griffa|piastrina)\b", r", articolo 1\d\d-\d\d$"),   # tipi/fissaggi.py
    ("Supporto scorrevole per tubi", r"^(?:slitta di scorrimento|sella sl-|supporto a rullo)\b"),
    ("Morsetto", r"^morsetto omologato\b"),
    ("Fissaggio per cappotto", r"^ancoraggio per pareti con cappotto\b", INCERTO),
    ("Chiave", r"^chiave per radiatori\b"),
    ("Chiave", r"^chiavetta per articolo\b", INCERTO),
    ("Nipplo", r"^nipple destra/sinistra per radiatore\b", INCERTO),   # nipplo che unisce gli elementi del radiatore
    ("Kit raccordi per radiatore", r"^kit valvola sfogo aria\b.*\bin blister\b"),   # «Blister per radiatori» del sito
    ("Mensola per radiatori", r"^(?:coppia )?mensol[ae]\b.*\b(?:radiator[ei]|tubolari)\b"),
    ("Mensola per lavabo", r"^coppia mensole\b.*\blavabo\b"),
    ("Mensola per vaso di espansione", r"^mensola\b.*\bvaso espansione\b"),
    ("Piedino per radiatore", r"^coppia piedini\b"),
    ("Piedino per radiatore", r"^coppia copri piedini\b", INCERTO),
    ("Fissaggio per radiatori", r"^coppia adattatori\b.*\bmensola radiatore\b", INCERTO),   # 417: per pareti in cartongesso
    ("Telaio per cartongesso", r"^(?:supporto|porta)\b", r", articolo (?:492|493|494|495-cg)"),
    ("Fissaggio per sanitari", r"^(?:coppia fissa|set 4 pezzi vite|coppia viti, wc|fissaggio per wc|fissa sanitari|fissaggio sospeso)\b"),
    ("Fissaggio per sanitari", r"^(?:supporto lavabo pareti muratura|kit per ancoraggio tubi|kit trasformazione wc|"
                               r"coppia cappucci di copertura)\b", INCERTO),
    ("Fissaggio per sanitari", r"^kit barre filettate$", ANCHE("Barra filettata")),   # 490-01: barre M12 per fissa sanitari
    ("Gancio per scaldabagno", r"^coppia cancano\b"),
    # ---- Georg Fischer (2026-11-23): raccordi filettati in ghisa malleabile +GF+ (nomeV1 «…, figura 130R»). «Dado» fig. 374 e'
    # il dado del bocchettone (la stessa figura 374 e' scritta anche «Girello»), non il dado di bulloneria di Fischer ne' il dado
    # del raccordo a cartella di Eurotis; «Flangia» 326/329 e' una flangia filettata in ghisa, non la flangia di Air Control (canali)
    # ne' quelle di Fischer/Aquatechnik (per collare); «Gomito … sede conica» fig. 96 ha la sede del bocchettone: anche Bocchettone.
    ("Dado per bocchettone", r"^dado$", r", figura 374$", INCERTO),
    ("Dado per bocchettone", r"^girello$|^dado per bocchettone\b"),
    ("Flangia filettata", r"^flangia [24] fori$", r", figura 32[69]$"),
    ("Curva / Gomito", r"^gomito sede (?:conica|piana)$", r", figura 9[5-8]r?$", ANCHE("Bocchettone")),
    ("Raccordo a croce", r"^croce$", r", figura 180r?$"),
    ("Sorpasso", r"^raccordo sorpasso\b"),
    ("Raccordo di distribuzione", r"^distribuzione a (?:gomito|tee|y)\b", r", figura 22[0-3]$"),
    ("Pezzo folle", r"^pezzo folle\b"),
    # ---- Teco (2026-11-23): sistemi da incasso acqua/gas. Falsi amici: «Valvola bitubo/monotubo» G5/G6 e' una valvola gas (non
    # la valvola per radiatori di Caleffi/Giacomini); «Kit comando filomuro» Ultra e' la manopola del rubinetto da incasso (non i
    # «Kit comandi» radio di Air Control); i raccordi Firebag (sicurezza termica, «blocca il flusso del gas» a 100 °C) e GST
    # («Valvola di eccesso di flusso», tecosrl.it) non sono raccordi diritti; «Piastra»/«Box» Tecofix sono supporti da incasso.
    ("Dispositivo di sicurezza termica", r"^raccordo diritto\b", r", firebag$", ANCHE("Valvola di intercettazione combustibile")),
    ("Valvola di eccesso di flusso", r"^raccordo diritto\b", r", gst$"),
    ("Valvola gas monotubo / bitubo", r"^valvola (?:bitubo|monotubo)\b", r", g[56]$"),
    ("Valvola per apparecchi gas", r"^valvola a squadra con firebag\b"),
    ("Presa rapida gas", r"^(?:presa rapida|valvola innesto rapido)\b", r", r[24]$"),
    ("Presa di pressione", r"^(?:kit presa di pressione|innesto rapido)\b", r"ø1/4\"f"),
    ("Valvola da incasso", r"^(?:rubinetto (?:a sfera )?incasso)\b", r", (?:164|ultra|164 multipinza)$"),
    ("Valvola da incasso", r"^kit (?:incasso )?valvol[ae]\b", r", (?:k4\.[01]|k4e|k4cc (?:mono|duo)|k164|k2\.[01]|ckcc)$", INCERTO),
    ("Valvola a sfera", r"^valvola\b", r", t4e?$"),
    ("Collettore", r"^kit collettore\b", r", k[24]\.\d$"),
    ("Raccordo adattatore", r"^raccordo\b.*\btenuta conica\b", r", k2$"),
    ("Raccordo a pressare", r"^raccordo\b", r"\ba pressare\b.*, fastec$"),
    ("Raccordo a pressare", r"^raccordo\b", r"\b(?:pressatura|anello a espansione)\b.*, fastec$", INCERTO),
    ("Raccordo diritto", r"^raccordo$", r"^raccordo f1[34] maschio\b.*, fastec$"),
    ("Adattatore", r"^adattatore\b", r"\btenuta piana\b"),
    ("Rosone", r"^rosone e\b", r", 164$"),
    ("Kit Teco Control", r"^kit teco[- ]control\b"),             # ricambi «Teco Control» (Green, leva con guarnizione, K4.x)
    ("Curva / Gomito", r"^raccordo 90°", r", fastec$"),
    ("Curva / Gomito", r"^kit raccordo 90°", r", rk$", INCERTO),
    ("Raccordo diritto", r"^(?:diritto|raccordo girevole)\b", r", fastec$"),
    ("Nipplo", r"^nipple\b"),
    ("Attuatore", r"^motore elettrico\b", r", e100$"),
    ("Kit di connessione per attuatore", r"^kit cavo\b", r", e100$", INCERTO),
    ("Contatore volumetrico", r"^contatore sj\b", INCERTO),
    ("Modulo di comunicazione per contatore", r"^modulo (?:radio|m-bus|pulse)\b.*\bevo\b"),
    ("Placca", r"^(?:kit )?(?:placca|cornice)\b", r"(?:\b(?:k[247]|k[24] [bde]0\d|ultra)$|\btwin\b|^(?:kit )?(?:placca|cornice) (?:di copertura|manutenzione|correzione|e leva|bianca per rk)|^cornice\b)"),
    ("Placca", r"^kit (?:prolunga viti placca|viti regolazione placca|box superiore per installazione placca)\b", INCERTO),
    ("Maniglia", r"^(?:kit )?maniglia\b", r"(?:\bk4\.|\bu4\b|per k2|^maniglia di comando$|^kit maniglia di comando)"),
    ("Maniglia", r"^kit comando filomuro\b", r", ultra$", INCERTO),
    ("Prolunga stelo / leva per valvola", r"^kit prolunga(?: \d+ mm| maniglia e placca)?$", INCERTO),
    ("Guarnizione", r"^kit \d+ guarnizioni\b"),
    ("Kit di fissaggio", r"^(?:kit (?:staffe|fissaggio)|piastra fissaggio)\b", r"\btecofix\b"),
    ("Cassetta per collettori", r"^box metallico sk\b"),
    ("Cassetta per collettori", r"^box per applicazioni incasso\b", r"\btecofix\b", INCERTO),
    ("Canaletta per tubi", r"^canaletta modulare\b"),
    ("Valigetta", r"^(?:kit )?valigetta\b", r", fastec$"),
    ("Chiave", r"^chiave (?:installazione|sostitutiva per maniglia)\b"),
    # ---- Eurotis (2026-11-23): tubi CSST inox, raccordi a cartella e a pressare E-Press. Falsi amici: «Dado» e «Vite semplice»
    # del sistema a cartella sono pezzi del raccordo (dado femmina G con o senza guarnizione, vite maschio), non bulloneria
    # Fischer; «Guaina termoretraibile» protegge l'isolamento dei tubi Euroklima, non e' la guaina-pozzetto per sonde di Watts;
    # «Giunto corrugato» e' un tratto di tubo corrugato inox (non un giunto di raccordo): nel Tubo, in giallo. Il kit Unipress
    # e' «il Kit per allacciamenti cucine fisse a gas» (eurotis.it): stesso tipo del «Kit allacciamento cucine».
    ("Dado per raccordo a cartella", r"^dado\b",
     r"^dado\b.*\bin ottone nichelato\b.*(?:\bper (?:tubo|tfg|tfa)\b.*\bdn\d+|sede speciale)"),
    ("Vite per raccordo a cartella", r"^vite semplice\b", r"\bper tf[ag] dn\d+"),
    ("Guaina termoretraibile", r"^guaina termoretraibile\b"),
    ("Tubo", r"^(?:tubazione|tubo) csst\b"),
    ("Tubo", r"^giunto corrugato\b", r"\bacciaio inox aisi\b", INCERTO),
    ("Kit allacciamento cucine", r"^kit\b", r"^kit (?:unipress|allacciamento cucine)\b"),
    # ---- Fischer (2026-11-23): fissaggi. Falsi amici con l'idraulica: i «Collare» Fischer sono collari di fissaggio (come
    # quelli di Air Control), non il collare a saldare di Aquatechnik; «Manicotto» RD/RDM/GRD/VM unisce barre filettate (non e'
    # un raccordo); «Tappo» TTP/AK/FEC e' un tappo di copertura; «Guaina per CPE» non e' un pozzetto; «Dado» e' un dado di
    # bulloneria (non il «Dado per bocchettone» di Giacomini); «Profilo» FUS e' un profilo di montaggio (non i profili di Air
    # Control e Giacomini); «Flangia», «Fresa», «Piastra», «Pistola» Fischer sono altri pezzi delle omonime degli altri cataloghi.
    ("Collare di fissaggio", r"^collare\b",
     r"\b(?:etr|fci|fetr-c|fgrs|frlh|frs|frs-l|frsh|frsk|frsm|frsn|frsp|kft|sgs|fmfsc|cpt|cpt-m|cpe|lgs|cuv)\b|^collare in rame\b"),
    ("Manicotto per barra filettata", r"^manicotto\b", r"\b(?:rd|rdm|grd|vm)\b"),
    ("Tappo di copertura", r"^(?:tappo|coperchio)\b", r"\b(?:ttp|ak|fec)\b"),
    ("Guaina per collare CPE", r"^guaina per cpe\b"),
    ("Tassello a rete", r"^(?:tassello a rete|bussola a rete)\b"),
    ("Tassello a rete", r"^tassello a calza\b", INCERTO),               # FIS H …N «Tassello a calza»
    ("Tassello prolungato", r"^tassello prolungato\b"),                # SXRL, SXR, HybridPower (Linea «Fissaggi prolungati»)
    ("Tassello a chiodo", r"^tassello a chiodo\b"),                    # N
    ("Tassello per cartongesso", r"^tassello (?:per cartongesso|metallico|per cavità)\b"),   # GK, GKS, GKM, HM SS
    ("Tassello", r"^tassello\b"),                                      # anche i «Tassello plastica» di Giacomini
    ("Ancorante chimico", r"^ancorante chimico\b"),
    ("Ancorante metallico", r"^ancorante\b"),                          # FAZ II, FBN II, EA II, EMS, SL (Linea «Ancoranti metallici»)
    ("Percussore", r"^percussore\b"),
    ("Ancora per soffitti", r"^ancora(?: \d+)?$", r"\bkd[hdov]?\b"),     # KD, KDH, KDD, KDO, KDV «Ancora in acciaio»
    ("Barra filettata", r"^barra filettata\b"),
    ("Dado", r"^dado (?:esagonale|a martello|rettangolare)\b|^dado(?: \d+)?$", r"^dado\b.*\b(?:m\d+|fcn)\b"),
    ("Rosetta", r"^rosetta\b"),
    ("Vite per calcestruzzo", r"^vite per calcestruzzo\b"),           # FBS / FBS II
    ("Vite", r"^vite\b"),
    ("Punta", r"^punta\b"),
    ("Punta", r"^set punte\b", INCERTO),
    ("Scalpello", r"^scalpello\b"),
    ("Disco da taglio", r"^disco\b", r"\bfcd-"),
    ("Inserto per avvitatore", r"^inserto\b", r"\bfpb\b"),
    ("Fascetta per cablaggio", r"^fascetta per cablaggio\b"),
    ("Fissatubo", r"^fissatubo\b"),
    ("Fissacavo", r"^fissacavo\b"),
    ("Gaffetta", r"^gaffetta\b"),
    ("Bandella forata", r"^bandella\b(?! in tessuto)"),
    ("Bandella forata", r"^nastro preforato\b", INCERTO),
    ("Chiodo", r"^chiodo\b"),
    ("Silicone", r"^silicone\b"),
    ("Sigillante", r"^sigillante\b"),
    ("Schiuma poliuretanica", r"^schiuma\b"),
    ("Adesivo", r"^adesivo\b"),
    ("Pistola erogatrice", r"^pistola\b", r"\b(?:fis|pupm)\b"),        # per ancoranti chimici e schiume
    ("Profilo di montaggio", r"^profilo\b", r"\bfus\b"),
    ("Mensola a sbalzo", r"^mensola (?:a sbalzo|per profilo)\b"),
    ("Fissaggio per cappotto", r"^(?:sistema di )?fissaggio\b", r"\bthermax\b"),
    ("Flangia a sella", r"^flangia a sella\b"),
    ("Flangia per collare", r"^flangia\b", r"\bper cpe\b"),
    ("Piastra di base", r"^piastra di base\b"),
    ("Telaio per cartongesso", r"^telaio per cartongesso\b"),
    ("Mensola per radiatori", r"^mensole per radiatori\b"),            # TF
    ("Mensola per lavabo", r"^mensole per lavabo\b"),                  # ML
    ("Fissaggio per radiatori", r"^fissaggio (?:[A-Z]{2} )?per radiatori\b"),   # RC, RX, TC, TX, RT
    ("Spina filettata", r"^spina filettata\b"),                        # GS
    # ---- Effebi (2026-11-23). In cima: «raccordo tappo», «raccordo manicotto», «raccordo diritto 3 pezzi» sono altri tipi.
    # (A) nei tipi che c'erano, con le parole di Effebi
    ("Tappo", r"^raccordo (?:diritto )?tappo\b"),                        # Tof Link B3290A, Multipinza U17
    ("Manicotto", r"^raccordo manicotto\b"),                             # Tof Link B3240A/B3270A
    ("Tee", r"^raccordo a raccordo tee\b"),                              # Tof Link 130/OT «Raccordo A Raccordo Tee Femmina»
    ("Raccordo a croce", r"^raccordo croce\b"),                          # Tof Link 180/OT
    ("Nipplo", r"^nipples? (?:ridotto|doppio|pesante)\b"),               # Tof Link 245/280/281, Tof Cold «Nipples doppio»
    ("Prolunga", r"^prolunga(?: pesante| ridotta)?$"),                   # raccordi Tof Link 528/529/530, B3525A (non i ricambi)
    ("Prolunga stelo / leva per valvola", r"^prolunga (?:stelo\b|ø|total/)"),   # ricambi 2004, 7040, 7042: non sono raccordi
    ("Bocchettone", r"^raccordo (?:diritto (?:passaparete )?|90° )3 pezzi\b", INCERTO),   # Tof Link 14-a/15-a/19: «3 pezzi»
    ("Raccordo adattatore", r"^adattatore multistrato\b"),               # Tof Lock K07M «Adattatore multistrato con calotta»
    ("Raccordo diritto", r"^raccordo intermedio allungato\b", INCERTO),  # Tof F/BL OT
    ("Portagomma", r"^(?:raccordo (?:diritto |90° )?)?portagomma\b"),    # Tof Link 25/26/27/28/29/30, ricambi K002
    ("Saracinesca", r"^saracinesca$"),                                   # Force 2361 (come Giacomini)
    ("Valvola a sfera", r"^valvola antimanomissione lucchettabile\b"),   # Venus 1011B: nella pagina Venus Lock tra le valvole a sfera
    ("Valvola a sfera", r"^valvola a squadra con (?:girello|portagomma)\b", INCERTO),   # Venus 1076/1079: «sfera» non e' scritto
    ("Valvola a sfera", r"^valvola$", r"^valvola per collettore\b", INCERTO),   # Aster 2048 (pagina «Collettore A»)
    ("Rubinetto di arresto", r"^rubinetto sottolavabo\b"),      # Star 1722..C3 (tipo sottolavabo dal 2026-12-07)
    ("Ghiera", r"^ghiera (?:con battuta|riduzione|sae)\b", INCERTO),     # Tof Link 238/239, Tof Cold 09GF
    ("Staffa", r"^staffa femmina (?:piana|sagomata)\b", INCERTO),        # Multipinza KU02/KU03 (staffa di fissaggio)
    ("Leva", r"^(?:kit |prolunga )?leva\b", INCERTO),                    # ricambi: leve di manovra delle valvole a sfera
    ("Cappuccio", r"^(?:kit cappuccio\b|cappuccio (?:piombatura|presa stradale|quadro)\b)", INCERTO),   # ricambi Total/Incas
    # (B/C) tipi nuovi
    ("Valvola di fondo", r"^valvola di fondo\b"),                        # Hexa 2304
    ("Valvola da incasso", r"^valvola incasso\b"),                       # Incas M 1640, Incas Extra 1686/1687 (a vitone)
    ("Farfalla di manovra", r"^(?:kit )?farfalla\b"),                    # ricambi: maniglia a farfalla (non la valvola a farfalla)
    ("Barilotto", r"^barilotto\b"),                                      # Tof Link 70/71, B3530A
    ("Controdado", r"^controdado\b"),                                    # Tof Link 31/32
    ("Boccola di rinforzo", r"^boccola rinforzo\b"),                     # Tof-PE: boccola per tubo PE
    ("Piletta passaparete", r"^piletta passaparete\b"),                  # Tof Link 21/22
    ("Collare di derivazione", r"^collare derivazione\b"),               # Tof/C su tubo PE (non il «Collare» di Aquatechnik)
    ("Rubinetto per lavatrice", r"^rubinetto lavatrice\b"),              # Star 1720/1722
    ("Guarnizione", r"^(?:kit )?guarnizione\b"),                         # ricambi valvole industriali (PTFE, EPDM, NBR), Guaritof
    ("Kit di connessione per attuatore", r"^kit (?:connessione|montaggio attuatori|doppio effetto|semplice effetto)\b"),
    ("Kit di connessione per attuatore", r"^kit\b", r"^kit per attuatori\b"),   # K1AC «Kit per attuatori pneumatici …»
    ("Riduttore manuale per valvola", r"^riduttore\b", r"\b(?:artemis|thesis|valvole|kit viti)\b"),   # non il riduttore di pressione
    # ---- Doppioni tra famiglie (2026-11-20): plurale/singolare, stesse parole in un altro ordine, stesso pezzo con un nome un
    # po' diverso in due cataloghi. Trovati con  proponi_famiglie.py --prefisso  e guardando le famiglie provvisorie.
    ("Collare di fissaggio", r"^collari di fissaggio\b"),               # Air Control: plurale di «Collare fissaggio»
    ("Collare di fissaggio", r"^collarino di fissaggio\b", INCERTO),
    ("Diffusore circolare", r"^diffusori circolari\b"),                 # Air Control: «Diffusori circolari coni fissi»
    ("Portello con telaio", r"^telaio e portello\b|^portello (?:d'ispezione )?(?:con|e) telaio\b|^portello filo muro con telaio\b"),
    ("Cassetta d'ispezione", r"^cassetta (?:d')?ispezione\b"),          # Aquatechnik «cassetta ispezione», Caleffi serie 360-363
    ("Ammortizzatore colpo d'ariete", r"^(?:antishock )?ammortizzatore colp[oi] (?:d')?ariete\b"),   # Caleffi 525, Giacomini H180
    ("Ammortizzatore colpo d'ariete", r"^ammortizzatore per impianto termico\b", INCERTO),   # Watts AM: «colpo d'ariete» non e' scritto
    ("Guscio antimanomissione", r"^guscio (?:antimanomissione|protezione anti-asportazione/manomissione)\b"),   # Caleffi 209, Giacomini R455
    ("Supporto per collettori", r"^supporti\b", r"\bcollettor[ei]\b"),
    ("Supporto per collettori", r"^staffa fissaggio per collettori\b", INCERTO),
    ("Chiave", r"^chiave (?:per serraggio|multiuso|per dadi|smontaggio|speciale serraggio)\b"),   # attrezzi (non la chiave USB)
    ("Collare", r"^fires collare$"),                                    # Fires = linea antincendio di Aquatechnik (come Fires tee)
    ("Innesto diretto", r"^fires innesto diretto\b"),
    ("Valvola a sfera", r"^fires valvola (?:a )?sfera\b"),

    # ---- Giacomini (2026-11-20). In cima: alcune parole qui vogliono dire un altro pezzo («guaina» per tubi, «raccordo curvo»).
    # (A) nei tipi che c'erano, con le parole di Giacomini
    ("Guaina corrugata", r"^guaina$", r"\bper tubi multistrato\b", INCERTO),   # R985: guaina per tubi (non il pozzetto di Watts)
    ("Curva / Gomito", r"^raccordo curvo\b(?!\s+isolante)|^(?:\d+ )?raccordi gomito\b"),   # «curvo isolante» = canale VMC Kepp
    ("Tee", r"^(?:\d+ )?raccordi tee\b"),
    ("Valvola monotubo / bitubo", r"^valvola (?:mono-bitubo|micrometrica bitubo)\b"),
    ("Valvola manuale", r"^valvola (?:diritta|squadra) semplice regolazione\b"),   # valvola per radiatore a semplice regolazione
    ("Valvola di sfogo aria", r"^valvola automatica sfogo aria\b"),
    ("Comando elettrotermico", r"^testa elettrotermica\b"),          # Giacomini «testa», Caleffi «comando»: stesso attuatore
    ("Kit valvola + detentore + testa termostatica",
     r"^(?:kit|confezione) (?:valvola con testa e detentore|testa con valvola e detentore)\b"),
    ("Coppia valvola e detentore", r"^kit valvola (?:micrometrica )?termostatizzabile\b.*\bcon detentore\b", INCERTO),
    ("Gruppo di rilancio e miscelazione", r"^gruppo (?:miscelazione|miscelatore)\b", INCERTO),   # R557R con circolatore
    ("Raccordo adattatore", r"^adattatore per\b", r"\bper tubo rame\b"),   # T178C «adattatore per tubo rame»
    ("Kit coibentazione", r"^set isolante\b", ANCHE("Coibentazione")),     # R553W: isolante del collettore, come R551W
    ("Kit coibentazione", r"^coppia coibentazione\b", ANCHE("Coibentazione")),
    ("Clip reggitubo", r"^clip (?:fissa tubo|di fissaggio)\b(?!.*\bvmc\b)", r"modello [rk]\d", INCERTO),   # non le clip dei canali VMC
    ("Coperchio cassetta", r"^coperchio\b", r"\bper cassetta\b", INCERTO),
    ("Calibratore", r"^calibratore\b"),
    # (B) tipi nuovi dentro famiglie/categorie che c'erano, (C) tipi nuovi
    ("Testa termostatica / comando termostatico", r"^(?:testa|testina) termostatica\b|^comando termostatico\b"),
    ("Nipplo", r"^raccordo a nipple\b|^nipplo\b"),
    ("Cassetta per collettori", r"^cassetta\b", r"\bper collettor[ei]\b"),
    ("Cassetta per collettori", r"^cassetta\b", r"modello r(?:500|595)\b", INCERTO),   # R500/R595 senza «per collettore»
    ("Supporto per collettori", r"^supporto\b", r"\bcollettor[ei]\b"),
    ("Pannello radiante in cartongesso", r"^pannello\b", r"cartongesso|^pannello (?:radiante|gkc)\b"),
    ("Pannello isolante per pavimento radiante", r"^pannello\b",
     r"^pannello (?:isolante|preformato|termoformato|basic|bugnato|liscio)\b"),
    ("Rubinetto di erogazione", r"^rubinetto erogazione\b"),
    ("Pinza / inserto per pressatrice", r"^pinza\b|^inserto th per ganascia\b|^ganascia\b", r"modello rp\d"),
    ("Terminale per collettore", r"^terminale con\b"),
    ("Centralina di termoregolazione", r"^centralina (?:con display|elettronica)\b"),
    ("Cronotermoumidostato", r"^cronotermoumidostato\b"),
    ("Chiave", r"^chiave\b(?!\s+usb)", r"modello [rpt]\d"),
    ("Binario fissatubo", r"^binario\b"),
    ("Gruppo termostatizzabile monotubo / bitubo", r"^gruppo termostatizzabile\b"),
    ("Sensore wireless", r"^sensore wireless\b"),
    ("Modulo per collettore", r"^modulo (?:di )?(?:ritorno|mandata|aggiuntivo|tappo)\b"),
    ("Separatore di flusso", r"^separatore flusso\b"),
    ("Corpo valvola", r"^corpo valvola\b", r"modello p\d"),        # ricambio dei collettori R553 (non il Caleffi per satellite)
    ("Volantino", r"^volantino\b"),
    ("Fascia perimetrale", r"^fascia\b"),
    ("Prolunga", r"^prolunga (?:con|cromata)\b"),

    # ---- Watts (2026-11-19). Vanno prima delle altre: alcune parole («giunto», «guaina») qui vogliono dire un altro pezzo.
    # (A) nei tipi che c'erano, con le parole di Watts
    ("Giunto antivibrante", r"^giunto$", r"\bepdm\b", INCERTO),         # ZKB/ZKT in EPDM con DN/PN: non e' scritto «antivibrante»
    ("Pozzetto", r"^guaina\b(?!\s+(?:isolante|corrugata))", INCERTO),   # guaina per termometro/sonda = pozzetto (non la guaina isolante)
    ("Pozzetto", r"^kit pozzetto\b", INCERTO),
    ("Valvola di sicurezza", r"^scarico di sicurezza termico\b", INCERTO),   # STS.S: «valvola» non e' scritto (lo STS si')
    ("Gruppo di riempimento / caricamento", r"^valvola automatica di riempimento\b", INCERTO),
    ("Separatore d'aria", r"^separatore d'aria\b"),
    ("Attuatore", r"^attuatore elettronico\b"),
    ("Termostato", r"^termostato\b(?!\s+attuatore)"),                  # «termostato attuatore» Caleffi: non si sa che cos'e'
    ("Termostato", r"^(?:bitermostato|microtermostato)\b", INCERTO),
    # (C) tipi nuovi che raccolgono anche articoli di Caleffi rimasti senza famiglia (una scala diversa = un nomeV2 diverso)
    ("Manometro", r"^manometro\b"),
    ("Manometro", r"^idrometro\b"),                                    # manometro con la scala in metri d'acqua
    ("Manometro", r"^termomanometro\b"),                             # tipo «Termomanometro» della madre, anche Termometro
    ("Termometro", r"^termometro\b"),
    ("Cronotermostato", r"^cronotermostato\b"),
    ("Pressostato", r"^pressostato\b"),
    ("Flussostato", r"^flussostato\b"),
    ("Sonda", r"^sonda\b"),
    ("Imbuto di scarico", r"^imbuto (?:di )?scarico\b"),
    ("Ammortizzatore colpo d'ariete", r"^ammortizzatore colpo (?:d')?ariete\b"),
    ("Ricciolo / serpentina", r"^ricciolo\b"),
    ("Ricciolo / serpentina", r"^serpentina\b", INCERTO),             # SRX: stessa funzione del ricciolo (sifone per manometro)?
    ("Alimentatore", r"^alimentatore\b"),
    ("Sensore perdite acqua", r"^sensore (?:rilevamento )?perdite\b"),
    # (B) tipi nuovi dentro famiglie/categorie che c'erano (da unire poi con gli altri tipi della categoria)
    ("Valvola di sovrapressione", r"^valvola (?:di )?sovrapressione\b"),
    ("Valvola di intercettazione combinata", r"^valvola di intercettazione combinata\b"),
    ("Valvola di intercettazione per vaso di espansione", r"^valvola per intercettazione vaso di espansione\b"),
    ("Gruppo di rilancio e miscelazione", r"^gruppo (?:compatto )?rilancio(?:/| e )miscelazione\b"),
    ("Gruppo di rilancio e miscelazione", r"^gruppo rilancio punto fisso\b|^gruppo di miscelazione e ricircolo\b", INCERTO),
    ("Gruppo di rilancio", r"^gruppo (?:compatto )?rilancio\b"),
    ("Guscio isolante", r"^guscio isolante\b"),
    ("Modulo di collegamento termostati", r"^modulo collegamento\b"),
    ("Kit tirante", r"^kit tirante\b"),
    ("Tubo di collegamento", r"^coppia tubi collegamento\b"),

    # ---- famiglie comuni a piu' cataloghi (2026-11-18) --------------------------------------------------------------------
    ("Tee", r"^(?:fires\s+)?tee\b(?!\s+(?:di\s+by-?pass|dirtmag|sdoppiatore))|^raccordo (?:a )?tee\b"),
    ("Tee", r"^raccordo derivazione\b", INCERTO),                       # Safety-Plus Ø26x1/2"Fx26: e' una derivazione a T
    ("Curva / Gomito", r"^(?:fires\s+)?(?:gomito|curva)\b|^raccordo gomito\b"),
    ("Riduzione", r"^(?:fires\s+)?riduzione\b"),
    ("Riduzione", r"^raccordo per valvola di sfogo aria\b", INCERTO),   # Ø3/4"Mx3/8"F: maschio grande, femmina piccola
    ("Tappo", r"^tappo\b"),
    ("Manicotto", r"^(?:fires\s+)?manicotto\b"),
    ("Giunto", r"^(?:fires\s+)?giunto\b(?!\s+(?:antivibrante|estensibile))"),
    ("Tubo", r"^tubo\b|^isoline(?:-plus)?\s+tubo\b"),
    ("Collettore", r"^collettore\b|^coppia collettori\b"),
    # 2026-11-27: collettori che erano in famiglie di un catalogo solo o senza famiglia (arricchimento/tipi/collettore.py)
    ("Collettore", r"^(?:cassetta con collettore|corpo collettore multirapid)\b"),                 # Caleffi 359, Aquatechnik
    ("Collettore", r"^kit collettore con by-pass\b", r"\bper 671$", INCERTO),                    # Caleffi, per il 671
    ("Collettore", r"^gruppo collettore\b"),        # collettore premontato con valvole / senza cassetta (2026-11-27: non piu' giallo)

    # ---- Valvole (2026-11-19): il TIPO di valvola e' la famiglia; gamma (Solar, Dynamical, Ballstop...), forma (diritta,
    # squadra), foratura, Kv, lunghezza restano nel nomeV2 / negli attributi. Vanno prima le piu' specifiche.
    ("Valvola di intercettazione combustibile", r"^valvola di intercettazione combustibile\b"),
    ("Valvola di sicurezza", r"^valvola (?:di sicurezza|scarico termico|scarico sicurezza termica)\b"),
    # valvole di zona / deviatrici A SFERA motorizzate (Caleffi 6442, 6443-3BY, 6444, 6445, 6400): sicure nella loro famiglia
    # e anche (in giallo) nel tipo «Valvola a sfera motorizzata / per attuatore» (2026-11-27, proposte_tipi/valvola_sfera.md)
    ("Valvola di zona", r"^valvola di zona (?:a )?sfera\b", r"motorizzat|\b\d+ v\b", {"anche": ("Valvola a sfera",)}),
    ("Valvola di zona", r"^valvola di zona\b"),                        # «a sfera» qui e' l'otturatore, non il tipo
    ("Valvola deviatrice", r"^valvola (?:a )?sfera deviatrice\b", r"motorizzat|\b\d+ v\b", {"anche": ("Valvola a sfera",)}),
    ("Valvola deviatrice", r"^valvola (?:a )?sfera deviatrice\b|^valvola deviatrice\b"),
    ("Valvola a sfera", r"^valvola (?:a )?sfera\b|^valvola di intercettazione a sfera\b|^coppia valvole (?:a )?sfera\b"
                        r"|^rubinetto d'intercettazione a sfera\b"),
    ("Valvola a sfera", r"^rubinetto a sfera\b", r"antigelo", ANCHE("Rubinetto di scarico")),   # Caleffi 603 con portagomma e antigelo
    ("Valvola a sfera", r"^rubinetto a sfera\b"),     # gli altri (Effebi Viva/Sky, Giacomini R608/R609): non di scarico (2026-11-27)
    ("Valvola a farfalla", r"^valvola a farfalla\b"),
    ("Valvola miscelatrice", r"^valvola miscelatrice\b"),
    ("Valvola miscelatrice", r"^gruppo valvola miscelatrice\b|^valvola flangiata\b", INCERTO),   # «3 vie flangiata per 600008» (Legiomix)
    ("Valvola termostatica / termostatizzabile", r"^valvola (?:(?:doppia )?squadra |diritta )?termostat(?:ica|izzabile)\b"),
    ("Valvola di bilanciamento", r"^valvola di bilanciamento\b"),
    ("Valvola di bilanciamento", r"^valvola di intercettazione/preregolazione\b", INCERTO),
    ("Valvola di bilanciamento", r"^valvola flowmatic\b", ANCHE("Valvola di regolazione")),
    ("Valvola di sfogo aria", r"^valvola (?:di )?(?:sfogo|sfoga) aria\b|^valvola (?:manuale|automatica igroscopica) sfogo aria\b"),
    ("Valvola di sfogo aria", r"^valvola antiaspirazione per valvola di sfogo aria\b", INCERTO),
    ("Valvola di ritegno", r"^valvola (?:di ritegno|doppio ritegno)\b"),
    ("Valvola di regolazione", r"^valvola di regolazione\b"),
    ("Valvola di regolazione", r"^valvola (?:bypass differenziale|modulante)\b", INCERTO),
    ("Valvola anticondensa / antigelo / antitermosifone", r"^valvola (?:anticondensa|antigelo|antitermosifone)\b"),
    ("Valvola anticondensa / antigelo / antitermosifone", r"^valvola scarico fluido\b", INCERTO),   # serie 108 (cartuccia antigelo per 108-109)
    ("Valvola manuale", r"^valvola manuale (?:diritta|a squadra|squadra)\b"),
    ("Valvola monotubo / bitubo", r"^valvola (?:monotubo|bitubo)\b"),
    ("Valvola motorizzata", r"^valvola motorizzata\b", INCERTO),       # «3 vie motorizzata»: deviatrice o miscelatrice non e' scritto

    # ---- Raccordi (2026-11-19). «bicono» e «a pressare» sono attributi (tipo_raccordo): si leggono nel nomeV1. Il raccordo
    # bocchettone va in Bocchettone (come tee e gomito in Tee e Curva / Gomito).
    ("Raccordo a pressare", r"^raccordo\b", r"^raccordo a pressare\b"),
    ("Raccordo bicono", r"^raccordo\b", r"\bbicono\b"),
    ("Bocchettone", r"^raccordo bocchettone\b"),
    ("Raccordo diritto", r"^raccordo diritto\b", r"\ba bocchettone\b", ANCHE("Bocchettone")),   # Solar 3 pezzi a bocchettone
    ("Raccordo diritto", r"^raccordo (?:diritto|ridotto diritto)\b"),   # «ridotto» = filetto piu' piccolo del tubo, non una riduzione
    ("Raccordo adattatore", r"^raccordo adattatore\b"),
    ("Raccordo adattatore", r"^raccordo eurocono\b|^adattatore darcal\b", INCERTO),
    ("Raccordo meccanico", r"^raccordo meccanico\b", r"\bdarcal\b", ANCHE("Raccordo adattatore")),   # stessa serie 680 degli adattatori
    ("Raccordo meccanico", r"^raccordo meccanico\b"),
    ("Raccordo di testa", r"^raccordo (?:di testa|per derivazione di testa)\b"),
    ("Raccordo con attacco radiale", r"^raccordo (?:doppio attacco radiale|con attacco radiale)\b"),
    ("Raccordo con attacco radiale", r"^raccordo portatermometro\b", INCERTO),
    ("Raccordo monoblocco", r"^raccordo monoblocco\b"),
    ("Raccordo di collegamento", r"^raccordo collegamento\b"),
    ("Raccordo di collegamento", r"^raccordo\b", r"\bserie 383\b", INCERTO),         # stessa serie dei raccordi di collegamento
    ("Riduzione", r"^raccordo$", r"^raccordo ø[0-9./]+\"f\s*x\s*[0-9./]+\"m\b", INCERTO),   # femmina x maschio di misure diverse
    ("Raccordo a croce", r"^raccordo a croce\b"),
    ("Corpo raccordo", r"^corpo raccordo\b"),

    # ---- Altri tipi dell'acqua (2026-11-19) --------------------------------------------------------------------------------
    ("Bocchettone", r"^bocchettone\b|^coppia bocchettoni\b"),
    ("Detentore", r"^detentore\b"),
    ("Coppia valvola e detentore", r"^coppia valvol[ae]\b.*\bdetentore\b"),
    ("Kit valvola + detentore + testa termostatica", r"^kit valvola \+ detentore\b"),
    ("Kit valvola + detentore + testa termostatica", r"^valvola \+ detentore\b", INCERTO),   # stessa cosa senza la parola «kit»
    ("Riduttore di pressione", r"^riduttore di pressione\b"),
    ("Miscelatore termostatico", r"^miscelatore termostatico\b"),
    ("Miscelatore antilegionella", r"^miscelatore (?:elettronico )?(?:legiomix )?antilegionella\b|^miscelatore elettronico legiomix\b"),
    ("Stabilizzatore di portata", r"^stabilizzatore\b"),
    ("Defangatore", r"^defangatore\b"),
    ("Defangatore", r"^filtro defangatore\b", INCERTO),
    ("Defangatore", r"^separatore con filtro magnetico\b", ANCHE("Separatore idraulico")),
    ("Separatore idraulico", r"^separatore idraulico\b"),
    ("Separatore idraulico", r"^separatore esterno\b", INCERTO),      # Sepcoll
    # Combinati defangatore + degasatore / disaeratore (Caleffi 5461, 546 Discaldirt) e Tee Dirtmag per lavaggio: nella madre
    # «Defangatore» (divisa in tipi il 2026-12-07); i Discaldirt ANCHE in «Disaeratore» (arricchimento/tipi/defangatore.py).
    ("Defangatore", r"^(?:degasatore-defangatore|disaeratore-defangatore|tee dirtmag per lavaggio)\b"),
    ("Disaeratore", r"^disaeratore\b"),
    ("Disconnettore", r"^disconnettore\b"),
    ("Disconnettore", r"^gruppo disconnettore\b", INCERTO),           # disconnettore con filtro e valvole
    ("Filtro a Y", r"^filtro a y\b"),
    ("Filtro per gas", r"^filtro regolatore\b", r"\bper gas\b", INCERTO),   # filtro + regolatore insieme
    ("Filtro per gas", r"^filtro\b", r"\bper gas\b"),
    ("Filtro ispezionabile", r"^filtro ispezionabile\b"),
    ("Vaso di espansione", r"^vaso di espansione\b"),
    ("Coibentazione", r"^coibentazione\b"),
    ("Kit coibentazione", r"^kit coibentazione\b", ANCHE("Coibentazione")),
    ("Pozzetto", r"^pozzetto\b"),
    ("Contatore volumetrico", r"^contatore volumetrico\b"),
    ("Contatore volumetrico", r"^contatore con valvola\b", INCERTO),   # «contatore acqua calda sanitaria con valvola»
    ("Contatore di calore", r"^contatore conteca\b", INCERTO),         # Conteca: «di calore» non e' scritto (pozzetti mandata/ritorno)
    ("Integratore", r"^integratore\b"),
    ("Modulo d'utenza", r"^modulo utenza\b"),
    ("Modulo d'utenza", r"^modulo (?:conteca|idrico plurimod|plurimod)\b", INCERTO),
    ("Satellite", r"^satellite\b"),
    ("Gruppo di regolazione", r"^gruppo di regolazione\b"),
    ("Gruppo di distribuzione", r"^gruppo di distribuzione\b"),
    ("Gruppo di commutazione/distribuzione", r"^gruppo di commutazione\b", ANCHE("Gruppo di distribuzione")),
    ("Gruppo di circolazione", r"^gruppo di circolazione\b"),
    ("Gruppo di riempimento / caricamento", r"^gruppo (?:di riempimento|caricamento|compatto caricamento)\b"),
    ("Gruppo di collegamento", r"^gruppo di collegamento\b"),
    ("Gruppo di sicurezza", r"^gruppo (?:di )?sicurezza\b"),
    ("Gruppo controllo temperatura", r"^gruppo controllo temperatura\b"),
    ("Gruppo di testa", r"^gruppo di testa\b"),
    ("Regolatore di pressione differenziale", r"^regolatore di pressione differenziale\b"),
    ("Regolatore climatico", r"^regolatore climatico\b"),
    ("Regolatore digitale", r"^regolatore digitale modulante\b", ANCHE("Gruppo di regolazione")),   # Ø3/4" con pompa
    ("Regolatore digitale", r"^regolatore digitale\b"),
    ("Rubinetto di arresto", r"^rubinetto arresto\b"),
    ("Rubinetto di scarico", r"^rubinetto scarico\b"),
    ("Rubinetto di intercettazione", r"^rubinetto (?:intercettazione|automatico)\b"),
    ("Rubinetto portamanometro", r"^rubinetto (?:porta)?manometro\b"),
    ("Giunto estensibile", r"^giunto estensibile\b"),
    ("Collare di fissaggio", r"^collare fissaggio\b"),
    ("Collare", r"^collare$"),
    ("Collare", r"^collare con (?:protezione|flangia|calotta)\b", INCERTO),
    ("Codolo", r"^codolo\b"),
    ("Innesto diretto", r"^innesto diretto\b"),
    ("Sorpasso", r"^sorpasso\b"),
    ("Attacco a sella", r"^attacco a sella\b"),
    ("O-ring", r"^(?:anello )?o-ring\b"),
    ("Bobina", r"^bobina\b"),
    ("Cartuccia", r"^(?:ricambio )?cartuccia\b"),
    ("Vitone", r"^(?:ricambio )?vitone\b"),
    ("Espansore", r"^espansore\b"),
    ("Estrattore per espansore", r"^estrattore per espansore\b"),
    ("Kit centrale termica", r"^kit centrale termica\b"),
    ("Kit di fissaggio", r"^kit (?:di )?fissaggio\b"),
    ("Kit eccentrico", r"^kit eccentrico\b"),
    ("Kit mix con by-pass antilegionella", r"^kit mix\b"),
    ("Kit termostato di sicurezza", r"^kit termostato (?:di )?sicurezza\b"),

    # ---- Tipi dell'aria (Air Control, 2026-11-19): il modello (PSF, DLF, LAF, MDF...), chiuso/aperto, M-m, VMC, L..., per
    # muro/cartongesso restano nel nome. La macchina («per Daikin ...») e' compatibilita'.
    # «Plenum bocchetta per Daikin ..., profondita' 30 cm» (codici PLMB-): plenum di mandata della macchina con bocchetta
    ("Plenum di mandata", r"^plenum bocchetta,? profondit", ANCHE("Plenum per bocchetta")),
    ("Plenum per bocchetta", r"^plenum bocchetta\b"),
    ("Plenum per diffusore", r"^plenum\b", r"^plenum (?:m-m vmc )?per diffusori\b"),
    ("Plenum per diffusore", r"^plenum con diffusore\b"),
    ("Plenum per griglia", r"^plenum\b", r"^plenum (?:\S+ )?per griglia\b"),
    ("Plenum cablato", r"^plenum cablato\b"),
    ("Plenum di mandata", r"^plenum (?:di )?mandata\b"),
    ("Plenum di ripresa", r"^plenum di ripresa\b"),
    ("Plenum di mandata", r"^plenum (?:universale )?chiuso\b", ANCHE("Plenum di ripresa")),   # non dice se mandata o ripresa
    ("Portabocchetta", r"^portabocchetta\b"),
    ("Diffusore lineare", r"^diffusore lineare\b"),
    ("Diffusore circolare", r"^diffusore circolare\b"),
    ("Diffusore ad alette curve", r"^diffusore (?:con )?alette curve\b"),
    ("Griglia di ripresa", r"^griglia (?:di )?ripresa\b"),
    ("Griglia di transito", r"^griglia di transito\b"),
    ("Griglia circolare", r"^griglia circolare\b"),
    ("Griglia circolare", r"^griglia \+ rete\b", INCERTO),             # «Griglia + rete + deviax. flusso Ø125»
    ("Griglia pedonabile", r"^griglia pedonabile\b"),
    ("Serranda tagliafuoco", r"^serranda tagliafuoco\b"),
    ("Serranda tagliafuoco", r"^serranda circolare btt\d", INCERTO),   # stesso modello BTT25 delle tagliafuoco
    ("Serranda di taratura", r"^serranda (?:di )?taratura\b"),
    ("Serranda di regolazione", r"^serranda di regolazione\b"),
    ("Serranda di taratura", r"^serranda circolare con perno\b", ANCHE("Serranda di regolazione")),
    ("Serranda motorizzata", r"^serranda motorizzata\b"),
    ("Serranda di bypass", r"^serranda by-?pass\b"),
    ("Serranda captatrice", r"^serranda captatrice\b"),
    ("Bocchetta a barre fisse", r"^bocchetta barre fisse\b"),
    ("Bocchetta di mandata", r"^bocchetta di mandata\b"),
    ("Bocchetta per canali circolari", r"^bocchetta per canali circolari\b"),
    ("Silenziatore circolare", r"^silenziatore circolare\b"),
    ("Silenziatore flessibile", r"^silenziatore flessibile\b"),
    ("Silenziatore flessibile", r"^silenziatore isolato\b", INCERTO),
    ("Controtelaio", r"^controtelaio\b"),
    ("Regolatore di portata", r"^regolatore (?:di )?portata\b"),
    ("Canale microforato", r"^canale microforato\b"),
    ("Kit di distribuzione", r"^kit distribuzione\b"),
    ("Kit comandi", r"^kit comandi\b"),
    ("Kit cablaggio serrande", r"^kit cablaggio\b"),
    ("Kit di continuità", r"^kit (?:di )?continuit"),
    ("Tee di bypass", r"^tee di by-?pass\b"),

    # ---- Raggruppamento degli articoli SENZA FAMIGLIA di tutti i cataloghi (2026-11-26, richiesta dell'utente). In fondo alla
    # lista (priorita' piu' bassa): prendono solo articoli che nessuna regola qui sopra riconosce. Quasi tutte guardano il
    # nomeV1 con le parole o le sigle del catalogo, per non prendere gli articoli degli altri (controllato con il diff
    # codice|famiglia e tipo_incerto prima/dopo). Unite anche famiglie che erano lo stesso tipo con due nomi: «Cavalletto per
    # diffusore DLF» + DLN, «Anima di rinforzo S5» + «Anima rinforzo», «Funzione» + «Funzione acqua fredda e uscita impulsiva»,
    # «Cappuccio lega con rosone» + ABS, «Cassetta per Plurimod» + le cassette dei moduli d'utenza e dei satelliti Caleffi.
    # Fischer (sigle senza tipo nel catalogo): tipo preso dal NOME DI PRODOTTO delle pagine HTML di fischer.it (lette il
    # 2026-11-26): FAF/FFF «Staffe FAF e FFF», PFAF «Staffa angolare ad innesto rapido», PFUF/PFFF/PUWS/PSF/PWK/PVB «… ad
    # innesto rapido», FUF «Mensola ad omega», SF L «Mensola a sella», WK/VB «Mensola angolare / ad angolo variabile», MW
    # «Staffa angolare universale», SV «Connettore» (tutti pezzi del sistema a profili FUS/MS/FLS -> «Connettore per
    # profilati»); FHS Clix «Bullone testa a martello / Vite testa a rombo», FCS/FCSN «Vite testa a rombo», PFCN «Bullone
    # preassemblato», ZKS «Vite testa cilindrica», FSN-TPB/FPS-FPB «Vite per cartongesso» -> Vite; FSM Clix «Dado ad aggancio
    # rapido»; HK «Rosetta sagomata»; TKR «Morsetto per travi»; FASL/FASM «Slitta per carichi»; AK «Tappo di chiusura»; GS
    # «Spina filettata»; VM «Manicotto»; MS/FLS «Profilo di montaggio»; FRX «Collare per tubazioni», CPS-V «Collare pesante»,
    # FFPC «Collare per punto fisso»; SAE «Controvento di rinforzo», S-ROD «Connessione per barre filettate», FWI-S «Cavi
    # antisismici»; WB «Fissaggi per WC e bidet», WD/WST/PFD «Fissaggio per lavabi», WDC/WDS/PFS «Fissaggio per cassetta (e
    # scaldabagno)», OMEGA «Staffa universale per il fissaggio di raccordi», KLIMA «Mensola per climatizzatori esterni»; FC
    # «Fresa diamantata», FML «Fresa per muratura e legno», FM «Fresa per metallo», PMN «Punta per muratura», PV «Punta per
    # vetro», FBH «Prolunga per inserti»; KPM/PUP «Pistola», SA FLEX / SA RAPID COLOR «Sigillante acrilico», SAT «Silicone alte
    # temperature», FastGrip/ASP/KD Crystal «Adesivo», DIPK/FID «Fissaggio / Tassello isolante», DT «Disco di ritegno», ISO
    # Disc «Rondella isolante», L-Boxx, FIS MR Plus «Miscelatore», cancano / occhiolo FIS A. Non trovate sul sito (restano
    # senza famiglia): WIS, WIC, PFM, TZA, BUAK, FIAM, PUR 500, HM-Z, PN, PT.
    # Falsi amici (NON uniti): «Flangia» di Air Control = flangia estensibile dei canali (i kit flange in PVC Euroacque restano
    # fuori); «Molla» = molla piegatubi (le molle clips Watts dei termometri vanno in «Accessorio per termometri»); «Contenitore» =
    # vaso dei filtri (il contenitore per trasporto tubo Spyro resta fuori); «Tiranti» = tiranti M8 dei collettori Caleffi (il
    # tirante a occhiolo Fischer va in «Occhiolo / gancio filettato»); «Raccordo girevole» Tecnogas e' gia' in Raccordo
    # adattatore (lo stesso tipo prende i girevoli Watts/Tirinnanzi, giallo); «Terminale di ventilazione» Geberit = sfiato
    # delle colonne di scarico, NON i terminali a tetto/griglie esterne della VMC (tipo nuovo «Terminale esterno per VMC»);
    # «Cesoia» Plasson sta in Tagliatubi e non si sposta (la regola delle cesoie Giacomini guarda il modello).
    # -- Air Control
    ("Cavalletto per diffusore", r"^cavalletto per diffusore\b"),
    ("Canotto, per plenum", r"^box da \d+ pz, canotto\b", INCERTO),
    ("Canotto, per plenum", r"^collare, per plenum$", r"^collare dn\d+, per plenum", INCERTO),
    ("Clip reggitubo", r"^clip di fissaggio tondo vmc\b", INCERTO),
    ("Comando master / slave", r"^comando (?:master|slave) (?:filo|radio)\b"),
    ("Accessorio per attuatore", r"^posizionatore (?:a vista|da incasso) sg[af]24\b"),
    ("Accessorio per attuatore", r"^contatti ausiliari$", r"per attuatori"),
    ("Accessorio per attuatore", r"^microinterruttore segnalazione open-close$", INCERTO),
    ("Accessorio per attuatore", r"^unità controllo/comunicazione da quadro\b", INCERTO),
    ("Deumidificatore", r"^deumidificatore (?:orizzontale|verticale) ude\b"),
    ("Accessorio per deumidificatore", r"\bper deumidificatore ude\b"),
    ("Diffusore per VMC", r"^diffusore (?:doppio|singolo) 90° (?:tondo|piatto)/"),
    ("Diffusore a scomparsa", r"^diffusore (?:quadrato|tondo) a scomparsa\b"),
    ("Griglia per VMC", r"^griglia kit vmc\b"),
    ("Interfaccia per pompa di calore", r"^interfaccia dual pompa di calore\b"),
    ("Plenum per griglia", r"^kit plenum vmc portagriglia\b", INCERTO),
    ("Plenum cablato", r"^piastra universale cablata unicab\b", INCERTO),
    ("Adattatore per canale VMC", r"^raccordo dritto piatto$", r"^raccordo dritto piatto (?:ø\d+, \d+x\d+|\d+x\d+ mm, ø\d+)", INCERTO),
    ("Canale per VMC", r"^barra tubo piatto\b"),
    ("Serranda di taratura", r"^serranda, per plenum vmc\b", INCERTO),
    ("Controtelaio", r"^telaio di montaggio per bocchetta design\b", INCERTO),
    ("Terminale esterno per VMC", r"^terminale esterno tetto$"),
    ("Terminale esterno per VMC", r"^terminale a tetto$", r"\bkext-ft\b"),
    ("Terminale esterno per VMC", r"^griglia esterna antivolatile$", r"\bkext-ag\b"),
    ("Termofusibile", r"^termofusibile meccanico\b"),
    ("Testa termostatica / comando termostatico", r"^testina radiatore radio\b", INCERTO),
    ("Comando elettrotermico", r"^testina collettore filo\b", INCERTO),
    ("Pannello preisolato per canali", r"^pannello in pal\b"),
    ("Pannello preisolato per canali", r"^canale in pal\b", INCERTO),
    ("Centralina", r"^modulo (?:espansione slave|pavimento radiante 2\.0|serrande motorizzate)$", INCERTO),
    # -- Aquatechnik
    ("Allineatore per saldatura", r"^ctm allineatore\b"),
    ("Allineatore per saldatura", r"^avvicinatore per tubi e raccordi\b", INCERTO),
    ("Cappuccio con rosone", r"^cappuccio (?:lega )?con rosone\b"),
    ("Polifusore", r"^ctr prisma 125 polifusore\b"),
    ("Polifusore", r"^up 125 macchina per saldatura selle\b", INCERTO),
    ("Estrattore per espansore", r"^estrattore$", r"per espansore"),
    ("Tubo", r"^faser uvres tubo\b"),
    ("Kit di ancoraggio per collari", r"^fissaggio$", r"fissaggio per collari m\d", INCERTO),
    ("Guaina corrugata", r"^guaina corrugata$", r"^multi-gas guaina corrugata"),
    ("Torretta per saldatrice", r"^(?:kit torrette (?:lato raccordi|riduzioni)|torretta ctm)\b"),
    ("Liquido pulitore per saldatura", r"^liquido pulitore per saldatura\b"),
    ("Liquido pulitore per saldatura", r"^detergente per tubi in pe\b"),
    ("Matrice per polifusione", r"^matrice riparafori\b", INCERTO),
    ("Mensola a sbalzo", r"^mensola a squadra l\.\d+", r"^fusio-technik mensola"),
    ("Mensola a sbalzo", r"^mensola in profilo l\.\d+", r"^fusio-technik mensola", INCERTO),
    ("Rubinetto di arresto", r"^monoblocco arresto con bocchettone\b", INCERTO),
    ("Pistola erogatrice", r"^pistola dosatrice$", r"per sigillante"),
    ("Beccuccio / miscelatore per cartuccia", r"^ugello miscelatore$", r"per sigillante"),
    ("Raschiatubo", r"^raschietto per tubi\b"),
    ("Rosone", r"^rosone giunti$"),
    ("Lama", r"^rotella$", r"per tagliatubi", INCERTO),
    ("Espansore", r"^sede per espansore\b", INCERTO),
    ("Attacco a sella", r"^derivazione diretta$", r"per tubo multistrato", INCERTO),
    # -- Caleffi
    ("Defangatore", r"^accessorio per defangatore\b", INCERTO),
    ("Termometro", r"^accessorio termometro\b"),          # accessorio (tipi/termometro.py)
    ("Funzione per modulo d'utenza", r"^(?:funzione acqua|acqua sanitaria con miscelatore uscita impulsiva)\b"),
    ("Modulo di comunicazione per contatore", r"^modulo mbus per contatore di calore\b"),
    ("Modulo di comunicazione per contatore", r"^(?:acquisitore impulsi conteca|acquisizione ingresso impulsivo|uscita impulsiva termie|"
     r"contabilizzazione (?:con modbus|calorie/frigorie)|scansione portata ricircolo|monitor-pulse acquisitore|ricambio monitor-pulse)",
     INCERTO),
    ("Ripetitore / antenna radio", r"^(?:antenna ripetitrice dati|ripetitore dati monitor|ripetitore wireless di segnale|"
     r"antenna rj45 esterna|antenna vision rf)\b"),
    ("Ripetitore / antenna radio", r"^ripetitore$", r"\bbt aa02\b"),
    ("Interfaccia USB per lettura dati", r"^(?:chiavetta usb-radio868|dispositivo usb/radio|ricevitore usb lettura dati|"
     r"interfaccia usb rs232)\b"),
    ("Ripartitore di calore", r"^(?:ricambio )?ripartitore (?:consumi monitor|2\.0|con sonda 2\.0|di calore wm-bus)"),
    ("Ripartitore di calore", r"^piastra per ripartitore\b", INCERTO),
    ("Sigillo antimanomissione", r"^(?:ricambio )?sigillo antimanomissione\b"),
    ("Sigillo antimanomissione", r"^piombo testimone\b", r"per ripartitore"),
    ("Sigillo antimanomissione", r"^piombo per contatori\b", INCERTO),
    ("Software di configurazione", r"^(?:programma interfaccia legiomix|software per configurazione)\b"),
    ("Valvola di aerazione", r"^air inlet valve\b"),
    ("Anello / bussola per raccordo a compressione", r"^anello stringitubo$", r"in ottone"),
    ("Anima di rinforzo", r"^anima (?:di )?rinforzo\b"),
    ("Modulo di collegamento termostati", r"^barra di comando \d+ canali\b", INCERTO),
    ("Modulo di collegamento termostati", r"^modulo comando per termostati\b", INCERTO),
    ("Valvola di sovrapressione", r"^(?:kit )?by-?pass differenziale\b", INCERTO),
    ("Valvola di sovrapressione", r"^ricambio valvola by-pass montata\b", INCERTO),
    ("Inibitore di corrosione", r"^c1 inhibitor\b"),
    ("Pulitore per impianti", r"^c3 cleaner\b"),
    ("Sigillante liquido per impianti", r"^c4 sigillante liquido\b"),
    ("Contatore di calore", r"^cal19\d+ contatore (?:di )?calore\b"),
    ("Dima", r"^cal19130 dima per contatore\b"),
    ("Tee", r"^cal1918 raccordo tee\b", INCERTO),
    ("Valvola a sfera", r"^cal1918 valvola a sfera\b"),
    ("Miscelatore antilegionella", r"^(?:caleffi corpo senza bocchettoni per legiomix|regolatore con verifica disinfezione|"
     r"ricambio scheda elettronica per legiomix|scheda m-bus legiomix)", INCERTO),
    ("Miscelatore antilegionella", r"^ricambio (?:centralina|connettore centralina)$", r"per 600\d", INCERTO),
    ("Corpo valvola", r"^corpo valvola priorita per satellite\b", INCERTO),
    ("Corpo valvola", r"^corpo(?: art\. 152600-153600)?$", r"^corpo ghisa", INCERTO),
    ("Cassetta per modulo d'utenza", r"^cassetta (?:incasso )?per (?:plurimod|doppia utenza plurimod)\b"),
    ("Cassetta per modulo d'utenza", r"^cassetta\b",
     r"^cassetta (?:per modulo doppio|\d+x\d+x[\d÷]+ per 700\d|incasso \d+x\d+ per satk|incasso ø3/4\" con coppia valvola|"
     r"con dima valvole e coibentazione per 700)"),
    ("Cassetta per modulo d'utenza", r"^(?:ricambio cassetta con telaio \d|cassetta con pied\. \d)", INCERTO),
    ("Satellite", r"^satk\d+ satellite\b"),
    ("Satellite", r"^ricambio kit elettrico per satellite\b", INCERTO),
    ("Modulo d'utenza", r"^satk\d+ modulo\b"),
    ("Modulo d'utenza", r"^(?:clima|ultra) modulo utenza\b"),
    ("Modulo d'utenza", r"^(?:kit scheda elettronica per satk|schienale idraulico per satk|kit valvole per satk)", INCERTO),
    ("Testa termostatica / comando termostatico", r"^comando elettronico (?:onde radio wical|wireless per radiatore)\b", INCERTO),
    ("Testa termostatica / comando termostatico", r"^testina wireless m30x1,5 per radiatore\b", INCERTO),
    ("Presa di pressione", r"^coppia prese pressione/temperatura\b"),
    ("Presa di pressione", r"^coppia raccordi con siringa\b", INCERTO),
    ("Supporto per collettori", r"^(?:coppia staffe|coppia supporti per fissaggio collettori|coppia zanche|staffe \+ viti per collettore)\b",
     r"(?:collettor|serie 658|serie 110|serie 360)"),
    ("Supporto per collettori", r"^ricambio clip ferma collettore\b", INCERTO),
    ("Tiranti", r"^kit 4 tiranti m8\b"),
    ("Tappo", r"^coppia tappi con guarnizione per derivazioni\b"),
    ("Disconnettore", r"^(?:dispositivo scarico|sede valvola scarico)\b", r"(?:disconnettore|per 574)", INCERTO),
    ("Dispositivo di sicurezza termica", r"^dispositivo sicurezza termica$", INCERTO),
    ("Valvola anticondensa / antigelo / antitermosifone", r"^(?:icecal dispositivo sicurezza antigelo|ricambio gruppo antigelo)\b",
     INCERTO),
    ("Valvola di sfogo aria", r"^eliminatore aria minical\b"),
    ("Valvola di sfogo aria", r"^maxcal disaeratore automatico\b", ANCHE("Disaeratore")),
    ("Valvola di sfogo aria", r"^tappino sfogo aria\b", INCERTO),
    ("Rubinetto di scarico", r"^mini rubinetto scarico\b"),
    ("Rubinetto di scarico", r"^estrattore portagomma$", r"per rubinetto scarico", INCERTO),
    ("Gruppo di riempimento / caricamento", r"^(?:gruppo automatico trattamento acqua|kit lettura dati per gruppo di riempimento)\b",
     INCERTO),
    ("Riduttore di pressione", r"^gruppo riduttore di pressione con miscelatore termostatico\b", ANCHE("Miscelatore termostatico")),
    ("Calibratore", r"^impugnatura per calibratore\b", INCERTO),
    ("O-ring", r"^kit 4 o-ring per scambiatori\b"),
    ("Valvola a sfera", r"^kit 6 valvole intercettazione a sfera\b"),
    ("Defangatore", r"^kit defangatore e manutenzione impianti\b", INCERTO),
    ("Raccordo eccentrico", r"^kit di collegamento eccentrico$", INCERTO),
    ("Kit lavaggio impianti", r"^(?:kit flussaggio e aggiunta additivi|kit riempimento/lavaggio circuito)\b", INCERTO),
    ("Kit di analisi dell'acqua", r"^kit misura durezza\b"),
    ("Scambiatore di calore", r"^(?:kit scambiatore \d+ piastre|ricambio scambiatore per sat)"),
    ("Kit di collegamento solare-caldaia", r"^(?:plus kit termostatico solare-caldaia|solarincal-t kit termostatico solare-caldaia|"
     r"solar(?:in|no)cal kit collegamento solare-caldaia|kit solarincal \d+)"),
    ("Vitone", r"^kit (?:sostituzione vitone|trasformazione chiave vitone)\b"),
    ("Segnalatore ottico / acustico", r"^(?:lampeggiatore ad intermittenza|sirena rotante)\b"),
    ("Rivelatore di gas", r"^rilevatore metano$"),
    ("Rivelatore di gas", r"^sensore supplementare\b", r"(?:gpl|metano)", INCERTO),
    ("Modulo per collettore", r"^modulo singolo collettore$"),
    ("Modulo per collettore", r"^modulo ingresso$", r"\bp553fp\b"),
    ("Nipplo", r"^nipples (?:corto|lungo) con clip\b"),
    ("Orologio programmatore", r"^orologio\b", r"^orologio (?:per serie 152|2 canali per 152)"),
    ("Orologio programmatore", r"^timer con chiave di consenso\b", INCERTO),
    ("Pozzetto", r"^ricambi pozzetti portasonda\b"),
    ("Pozzetto", r"^(?:porta sonda di contatto|porta sonda mandata|supporto contatto|ricambio portapozzetto|prolunga per sonda|"
     r"prolunga porta sensori)\b", INCERTO),
    ("Prolunga", r"^prolunga collegamento raccordo\b"),
    ("Imbuto di scarico", r"^raccoglitore scarico bacinella\b", INCERTO),
    ("Regolatore digitale", r"^(?:regolatore remoto|interfaccia per regolatore digitale)\b", INCERTO),
    ("Regolatore climatico", r"^controllo remoto per riscaldamento/raffrescamento\b", INCERTO),
    ("Miscelatore termostatico", r"^(?:ricambio miscelatore\b|miscelatore con attacco$)", INCERTO),
    ("Maniglia", r"^ricambio maniglia l\.\d+$"),
    ("Contatore volumetrico", r"^ricambio reed per contatori volumetrici\b", INCERTO),
    ("Bocchettone", r"^ricambio sacchetto bocchetton[ei]\b"),
    ("Codolo", r"^ricambio sacchetto codoli\b"),
    ("Comando elettrotermico", r"^ricambio testina elettro ?termica\b"),
    ("Ricambio flussimetro", r"^ricambio vetrino$", r"per flussimetro"),
    ("Sensore wireless", r"^sensore (?:di temperatura|temperatura ambiente con contatto caldaia)$", r"serie 215", INCERTO),
    ("Flussostato", r"^set lamelle$", r"per flussostato"),
    ("Termostato", r"^termostato attuatore con sonda interna\b", ANCHE("Attuatore")),   # termostato o attuatore? (era in ESCLUSI)
    ("Valvola rompivuoto", r"^valvola rompivuoto\b"),
    ("Sensore di flusso a turbina", r"^(?:sensore per turbina|trasduttore turbina)\b"),
    ("Rubinetto di intercettazione", r"^valvola di intercettazione generale ispezionabile$", INCERTO),
    # -- DAB Pumps
    ("Quadro elettrico per pompe", r"^(?:colonna per montaggio quadro elettrico|ngpanel)\b", INCERTO),
    ("Allarme per quadro pompe", r"^rele livello olio quadri\b", INCERTO),
    ("Accessorio per Esybox", r"^kit esylink\b"),
    # -- Effebi
    ("Anello / bussola per raccordo a compressione", r"^anello (?:ancoraggio )?ø\d+", r"per (?:tubo )?polietilene"),
    ("Anello / bussola per raccordo a compressione", r"^kit (?:boccola con guarnizione|con anello e o-ring|solare per tubo rame) ø",
     INCERTO),
    ("Chiave", r"^kit 2 chiavi e\d+"),
    ("Chiave", r"^kit chiave morosità\b", INCERTO),
    ("Ricambio filtro", r"^kit filtro con o-ring ø"),
    ("Manopola", r"^kit manopola manovra incas\b"),
    ("Prolunga stelo / leva per valvola", r"^kit prolunga (?:incas|manopola incas|ø)"),
    ("Rosone", r"^kit rosone sky\b"),
    ("Vitone", r"^kit stelo vitone ø"),
    ("Valvola da incasso", r"^kit stelo/sfera/(?:seggi|teflon) ø", INCERTO),
    ("Dispositivo di bloccaggio per valvola", r"^dispositivo bloccaggio dn\d+"),
    ("Snodo per aeratore", r"^attacco rapido a snodo sky\b"),
    # -- Euroacque
    ("Bocchettone", r"^kit 2 bocchettoni$", r"per gigant"),
    ("Kit salvacaldaia", r"^kit 2 prodotti lava & proteggi\b"),
    # -- Fischer (tipo dal nome di prodotto di fischer.it, vedi sopra)
    ("Vite", r"", r"^(?:fhs clix\b|fcs(?: n)?\b|fcsn\b|pfcn \d|zks\b|fsn-tpb\b|fps-fpb zpf\b)"),
    ("Vite", r"^kit$", r"^kit sts plus\b"),   # tipi/fissaggi.py
    ("Dado", r"", r"^fsm clix\b"),
    ("Rosetta", r"", r"^hk \d"),
    ("Morsetto", r"", r"^tkr \d"),
    ("Supporto scorrevole per tubi", r"", r"^fas[lm] ?\d"),
    ("Profilo antivibrazione per collari", r"^gomma per profili\b", r"\bems \d", INCERTO),
    ("Tappo di copertura", r"", r"^ak \d+/\d+$"),
    ("Spina filettata", r"", r"^gs \d+/\d+"),
    ("Manicotto per barra filettata", r"", r"^vm in acciaio inox\b"),
    ("Profilo di montaggio", r"", r"^(?:ms \d+/\d+, lunghezza|fls \d+/\d+/)"),
    ("Collare di fissaggio", r"", r"^(?:frx in acciaio inox|cps-v \d)"),
    ("Collare di fissaggio", r"", r"^ffp-?c\b", INCERTO),
    ("Connettore per profilati", r"", r"^(?:faf \d|fff \d|pfaf \d|pfuf\b|fuf\b|puws \d|psf \d|pwk \d|wk \d|sf l \d|vb$|staffa vb\b|"
     r"mw (?:\d|clix)|connettore sv\b|connettore per profili sv\b|elemento di collegamento pf[auf]f\b|piede variabile per profili pvb)"),
    ("Connettore per profilati", r"", r"^(?:ws 31-45°|staffa ad angolo variabile s-va|staffaggio per profilo ad angolo s-vb|"
     r"staffa per rinforzo sismico s-faf)"),   # tipi/fissaggi.py
    ("Controvento sismico", r"", r"^(?:sae \d|controvento sismico per barra)"),
    ("Controvento sismico", r"", r"^fwi-s(?:b|gy)-kit\b", INCERTO),
    ("Fissaggio per sanitari", r"", r"^(?:wb \d|wd \d|wst \d|pfd \d|fissaggio premium universale wc)"),
    ("Fissaggio per sanitari", r"", r"^(?:wdc$|wds \d|pfs \d)", INCERTO),
    ("Staffa", r"", r"^staffa per raccordi sanitari omega\b"),
    ("Staffa per unità esterna", r"", r"^klima (?:klik|strong|top)\b"),
    ("Fresa", r"", r"^(?:fc \d+ k|fml \d+ k|fm \d+ k)\b"),
    ("Fresa", r"", r"^(?:fm adattatore|fresa thermax|fresa per thermax)\b", INCERTO),
    ("Punta", r"", r"^(?:pmn \d|pv \d+ k)"),
    ("Inserto per avvitatore", r"", r"^portainserti fbh\b", INCERTO),
    ("Pistola erogatrice", r"", r"^(?:kpm ?\d|pupk \d|pup m4)"),
    ("Sigillante", r"", r"^sa (?:flex|rapid color)\b"),
    ("Silicone", r"", r"^sat 310\b"),
    ("Adesivo", r"", r"^(?:fastgrip|asp, |kd crystal)"),
    ("Fissaggio per cappotto", r"", r"^(?:dipk \d|fid ii\b|fid-v\b)"),
    ("Fissaggio per cappotto", r"", r"^(?:dt \d+$|disco isolante iso disc)", INCERTO),
    ("Valigetta", r"", r"^l-boxx flb\b"),
    ("Tassello", r"", r"^fixtainer duopower\b", INCERTO),
    ("Beccuccio / miscelatore per cartuccia", r"^(?:beccucci (?:per silicone|schiuma)|ugello erogatore per pistola)\b"),
    ("Beccuccio / miscelatore per cartuccia", r"", r"^fis mr plus\b", INCERTO),
    ("Occhiolo / gancio filettato", r"^(?:cancano|occhiolo, classe|tirante a occhiolo)\b"),
    ("Stucco", r"^stucco (?:riempitivo|fugenfüller|uniflott)\b"),
    # -- GBD SPA, Geberit
    ("Cesoia", r"^forbici\b", r"flexomega", INCERTO),
    ("Canale portante per pluviale", r"^barra portante$", r"pluvia", INCERTO),
    ("Canotto per scarico", r"^cannotto entrata \d+ mm\b"),
    ("Accessorio per WC bidet", r"^(?:carter filtro|coperchio unit|filtro idrico|kit montaggio sedile aq)\b", r"(?:aquaclean|monolith)",
     INCERTO),
    ("Pulsante di scarico WC", r"^comando tipo70$", INCERTO),
    ("Dima", r"^dima di fissaggio$", INCERTO),
    ("Orinatoio", r"^filtro per (?:adattatore sifone orinatoio|orinatoio)\b", INCERTO),
    ("Sifone", r"^(?:anello di centraggio completo per sifone doccia|flangia di bloccaggio per sifone doc|flangia fissaggio per sifone doccia|"
     r"kit flangia con guarnizione per sifone doccia|ricambio cestello per sifone doccia)"),        # tipo «Parte di ricambio per sifone»
    ("Flussometro", r"^flussimetro scala\b", INCERTO),
    ("Griglia per piletta", r"^inserto copripiletta\b", INCERTO),
    ("Aspiratore WC", r"^kit allacciamento sistema aspirazione\b", INCERTO),
    ("Barra filettata", r"^kit di prolungamento barre filettate\b", INCERTO),
    ("Materassino disaccoppiante per sanitari", r"^(?:kit disacoppiante per lavabo|kit per isolamento acustico per wc-bidet)\b", INCERTO),
    ("Prolunga stelo / leva per valvola", r"^kit prolunga valvola intercettazione\b", INCERTO),
    ("Lubrificante", r"^kroon oil\b"),
    ("Sigillante", r"^mastice per guarnizione\b", INCERTO),
    ("Riduttore di flusso", r"^limitatore di flusso$", INCERTO),
    ("Marcatore per tubi", r"^(?:scatola 10 pennarelli indelebili marcatubo|marcatore per tubi|pennarello evidenziatore|utensile marcatore)\b"),
    ("Marcatore per tubi", r"^(?:portamina|mine sostitutive per portamine)\b", INCERTO),
    ("Morsetto per scarico", r"^morsetto$", r"ø44/32", INCERTO),
    ("Nastro adesivo", r"^nastro sintetico per tubi\b", INCERTO),
    ("Modulo sanitario", r"^pavimento$", r"monolith", INCERTO),
    ("Piastra di montaggio per allacciamento", r"^piastra di montaggio allacciamento\b"),
    ("Prolunga", r"^prolunga 1\"$"),                     # tipi/prolunga.py: in «Prolunga per scarico»
    ("Elettronica", r"^(?:sensore elettrico con adattatore|set elettronico completo)\b", INCERTO),
    ("Cerniera per sedile WC", r"^set griletti cerniere sedile\b", INCERTO),
    ("Mobile bagno", r"^set piedini$", r"cromo lucido", INCERTO),
    ("Devolgitore", r"^srotolatore (?:per tubi|universale di tubo)\b"),
    ("Vite", r"^viti a testa piatta t25\b"),   # tipi/fissaggi.py
    # -- Giacomini
    ("Cassetta per collettori", r"^armadio metallico \d+x\d+x\d+ per collettori\b"),
    ("Attuatore", r"^attuatore controllo wireless active\b", INCERTO),
    ("Batteria", r"^batteria$", r"per rp200"),
    ("Portello con telaio", r"^botola ispezione\b", INCERTO),
    ("Boccola di rinforzo", r"^bussola rinforzo per raccordi rapidi\b"),
    ("Cappuccio", r"^cappuccio per guaina$", INCERTO),
    ("Cesoia", r"^cesoia\b", r"\bmodello (?:r990|h201)\b"),
    ("Cronotermostato", r"^chiave usb programmazione per cronotermostato\b", INCERTO),
    ("Pulitore per impianti", r"^clean prodotto pulente\b"),
    ("Chiave", r"^coppia chiavi sgancio\b"),
    ("Valvola a sfera", r"^coppia valvole mandata/ritorno e termometro\b", INCERTO),
    ("Dima", r"^dima segna tubo\b", INCERTO),
    ("Centralina di termoregolazione", r"^display remoto per centralina\b", INCERTO),
    ("Centralina di termoregolazione", r"^(?:modulo espansione ingressi/uscite|scheda (?:ethernet|konnex)|modulo attuatore hydro modbus|"
     r"kit connettori)\b", r"\b(?:kpm\d+|k497)\b", INCERTO),
    ("Foglio barriera in polietilene", r"^foglio barriera vapore\b"),
    ("Foglio barriera in polietilene", r"^pellicola, rotolo\b", r"tecefloor", INCERTO),
    ("Guscio copritubo", r"^guscio ø16-20-26$", INCERTO),
    ("Bocchettone", r"^kit bocchettone per valvola\b"),
    ("Pannello radiante in cartongesso", r"^kit collegamento pannello radiante\b", INCERTO),
    ("Tacker per pannelli radianti", r"^pistola fissa clips\b"),
    ("Placca", r"^placca$", r"\bg489p\b", INCERTO),
    ("Raccordo a Y", r"^raccordo a y$"),
    ("Curva / Gomito", r"^raccordo curvo isolante$", INCERTO),
    ("Manicotto", r"^raccordo di riparazione$", r"\brm176\b", INCERTO),
    ("Raccordo diritto", r"^raccordo filettato$", r"\brm109hy\b", INCERTO),
    ("Rete elettrosaldata", r"^rete (?:metallica )?elettrosaldata\b"),
    ("Set collegamento", r"^set di collegamento tipo$", INCERTO),
    # -- Giuseppe Tirinnanzi
    ("Adesivo", r"^collante per scarichi\b"),
    ("Presa acqua / curvetta di raccordo", r"^curvetta mf per doccette\b", INCERTO),
    ("Raccordo per lavatrice e lavastoviglie", r"^dado filetto per tubi carico lavatrice\b", INCERTO),
    ("Dima", r"^dima bocca\b", INCERTO),
    ("Raccordo eccentrico", r"^eccentrico x 2 cm con rosone\b"),
    ("Flessibile", r"^flessibile$", r"^flessibile lunghezza \d+ mm$"),
    ("Fresa", r"^fresa (?:hobby )?per rettifica sedi\b", INCERTO),
    ("Colonna di scarico per vasca", r"^kit gruppo sopravanzo\b", INCERTO),
    ("Raccordo adattatore", r"^raccordo girevole$", r"^raccordo girevole ottone cromato", INCERTO),
    ("Raccordo adattatore", r"^raccordo x 65 con dado girevole\b", INCERTO),
    ("Guarnizione", r"^serie di due guarnizioni per pilette\b"),
    ("Valvola di scarico WC", r"^servovalvola scarico\b", INCERTO),
    # -- Plasson, Raccorderie Metalliche
    ("Raccordo adattatore", r"^adattatore$", r"^adattatore in polipropilene ø\d+x"),
    ("Catena e accessori per sospensione", r"^(?:catena genovese|gancio a s|tenditore a 2 ganci)\b"),
    # -- Tece
    ("Accessorio per WC bidet", r"^(?:cappuccio ugello doccetta|set completo braccio doccetta|utensile di smontaggio per asticella doccetta|"
     r"allacciamento acqua per doccetta wc)\b", INCERTO),
    ("Lama", r"^lama di taglio per taglierina a caldo\b", INCERTO),
    ("Piedino di montaggio per drenaggio", r"^piedini di montaggio\b", r"tecedrain"),
    ("Purificatore d'aria", r"^set aggiuntivo per purificatore aria\b", INCERTO),
    # -- Tecnogas
    ("Raccordo adattatore", r"^adattatore con guarnizione$", r"\bsae\b"),
    ("Kit lavaggio impianti", r"^(?:borsa$|nylon protettivo con nastro adesivo per pulizia clima)", r"(?:proclean|pulizia clima)", INCERTO),
    ("Materiale per saldatura", r"^cuprex\b", INCERTO),
    ("Ricambio per pompa per vuoto / stazione di recupero", r"^filtro$", r"per recuperatore"),
    ("Lampada UV", r"^kit minilampada raggi uv", INCERTO),
    ("Schiacciatubi", r"^pinza schiaccia tubi\b", INCERTO),
    ("Telecomando per VMC", r"^telecomando(?: 2\.0)?$", r"per sistema vmc"),
    ("Utensile per raccordi Fastpipe", r"^utensile\b", r"fastpipe"),
    # -- Watts
    ("Raccordo adattatore", r"^adattatore per collegamento gruppi rilancio\b", INCERTO),
    ("Raccordo adattatore", r"^kit 2 raccordi girevoli\b", INCERTO),
    ("Pozzetto", r"^custodia diritta$", r"ottone"),
    ("Manometro", r"^staffa per montaggio a pannello$", r"s inox 63"),   # accessorio (tipi/manometro.py)
    ("Termometro", r"^molla (?:clips|coop)$", r"\bmodello mcl?\b"),   # accessorio (tipi/termometro.py)
    ("Gateway", r"^unità centrale con wi-fi$", INCERTO),
]


def _voce(v):
    rx1 = next((x for x in v[2:] if isinstance(x, str)), None)
    opz = next((x for x in v[2:] if isinstance(x, dict)), {})
    return (v[0], re.compile(v[1]), re.compile(rx1) if rx1 else None, bool(opz.get("incerto")), tuple(opz.get("anche", ())))


_REGOLE = [_voce(v) for v in COMUNI]
TIPI = list(dict.fromkeys([r[0] for r in _REGOLE] + [t for r in _REGOLE for t in r[4]]))   # tutti i nomi di tipo


def classifica(nomev2, nomev1=""):
    """-> (tipo, incerto, (altri tipi in cui sta ANCHE)) per questo articolo, oppure None."""
    n = (nomev2 or "").strip().lower()
    n1 = (nomev1 or "").strip().lower()
    for nome, rx, rx1, incerto, anche in _REGOLE:
        if rx.search(n) and (rx1 is None or rx1.search(n1)):
            return nome, incerto, anche
    # «Ricambio X» (2026-11-20): «ricambio» non e' un tipo, conta il pezzo che viene dopo (Ricambio pompa = Pompa, Ricambio
    # valvola di sicurezza = Valvola di sicurezza), come gia' «Ricambio cartuccia» = Cartuccia
    m = RICAMBIO.match(n)
    if m:
        c = classifica(n[m.end():], RICAMBIO.sub("", n1, count=1))
        return c if c and c[0] not in NON_DA_RICAMBIO else None
    return None


RICAMBIO = re.compile(r"^ricambi[oi]\s+")
NON_DA_RICAMBIO = {"Tubo"}     # «Ricambio tubo con ritegno per 167»: pezzo di tubo di un gruppo, non un tubo da impianto


def famiglia_comune(nomev2, nomev1=""):
    """-> nome della famiglia comune per questo nomeV2 (e, se la voce lo chiede, anche il nomeV1), oppure None."""
    c = classifica(nomev2, nomev1)
    return c[0] if c else None
