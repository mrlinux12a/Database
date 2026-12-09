-- Schema di db_serio_finale. Si puo' rieseguire senza danni (CREATE ... IF NOT EXISTS).
-- Stessi nomi di colonna della tabella `materiale` del database catalogo_finale (progetto app2/db),
-- piu' `catalogo` (il file CSV di provenienza) per poter aggiungere altri fornitori.

CREATE TABLE IF NOT EXISTS materiale (
    codice          text PRIMARY KEY,           -- "Codice"          (codice interno, univoco)
    descrizione     text NOT NULL,              -- "Descrizione"     (testo originale del catalogo)
    sigla           text,                       -- "Sigla"
    marca           text,                       -- "Marca"
    cod_fornitore   text NOT NULL,              -- "Cod. Fornitore"
    linea           text,                       -- "Linea"           (es. "001 Distribuzione Aeraulica")
    serie           text,                       -- "Serie"           (vuota nei cataloghi Air Control)
    um              text,                       -- "U.M."
    listino         numeric(14,5),              -- "Listino"
    sc1             numeric(7,2),               -- "Sc1" ... "Sc4"   (sconti in %)
    sc2             numeric(7,2),
    sc3             numeric(7,2),
    sc4             numeric(7,2),
    netto           numeric(14,5),              -- "Netto"
    vecchio_codice  text,                       -- "Vecchio Codice"
    catalogo        text NOT NULL               -- nome del file CSV, senza ".csv"
);

CREATE INDEX IF NOT EXISTS materiale_catalogo_idx ON materiale (catalogo);
CREATE INDEX IF NOT EXISTS materiale_linea_idx    ON materiale (linea);

-- ---- arricchimento (nome + attributi), riempito da arricchisci.py ------------------------------------------------
-- nomev1: il nome piu' semplice e completo (descrizione ripulita + informazioni delle schede del produttore).
ALTER TABLE materiale ADD COLUMN IF NOT EXISTS nomev1 text;
-- nomev2: nomev1 senza le informazioni che l'articolo ha gia' come attributo (arricchimento/v2.py).
ALTER TABLE materiale ADD COLUMN IF NOT EXISTS nomev2 text;

-- elenco degli attributi possibili (la lista indicata dall'utente; `nuovo` = quelli segnati con la stella)
CREATE TABLE IF NOT EXISTS attributo (
    chiave      text PRIMARY KEY,
    etichetta   text    NOT NULL,
    gruppo      text    NOT NULL,
    nuovo       boolean NOT NULL DEFAULT false,
    ordine      integer NOT NULL
);
ALTER TABLE attributo ADD COLUMN IF NOT EXISTS breve text;     -- etichetta corta per la pagina (es. "Grado IP")

-- un attributo per riga, SOLO se il valore e' stato trovato (niente NULL: se non c'e', non c'e' la riga)
CREATE TABLE IF NOT EXISTS materiale_attributo (
    codice      text NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    chiave      text NOT NULL REFERENCES attributo(chiave),
    valore      text NOT NULL,                  -- valore da mostrare (es. "600 x 400 mm", "alluminio")
    valore_num  numeric,                        -- numero, quando ha senso (per filtrare/ordinare)
    unita       text,                           -- unita' di valore_num (mm, V, m3/h ...)
    origine     text NOT NULL,                  -- da dove arriva: descrizione | codice | sito | web
                                                --   descrizione = testo del catalogo; codice = lettere/cifre del codice;
                                                --   sito = scheda del produttore (aircontrolclima.it), valida per la famiglia;
                                                --   web = scheda/pagina di un costruttore terzo (es. Belimo)
    fonte       text,                           -- indirizzo web della pagina/documento (origine sito o web)
    PRIMARY KEY (codice, chiave)
);
CREATE INDEX IF NOT EXISTS materiale_attributo_chiave_idx ON materiale_attributo (chiave, valore);

-- materiale_derivato: dati RICAVATI dai nomi, dalla Linea / Serie e dagli attributi (deriva.py, passo 5 del piano della
-- ricerca, 2026-12-09): misure di ogni uscita, forma uguale / ridotto, tubo su cui va il raccordo, tubo Ø x spessore,
-- angolo, gruppo del materiale. Si rifa' tutta con `py -3.15 deriva.py` dopo import_catalogo.py, arricchisci.py,
-- importa_risultati.py o unisci_famiglie.py; non va nell'esportazione. regola = come e' stato letto, da = il testo letto,
-- fonte = indirizzo della pagina del produttore (solo per il tubo dei sistemi).
-- Le chiavi sono righe di `attributo` (le scrive deriva.py): misure, forma, tubo, tubo_misura, angolo, materiale_gruppo.
-- La pagina legge la vista attributo_tutti (catalogo + ricavati, origine «ricavato»); con STRATO_DERIVATO=0 solo il catalogo.
CREATE TABLE IF NOT EXISTS materiale_derivato (
    codice      text NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    chiave      text NOT NULL REFERENCES attributo(chiave),
    valore      text NOT NULL,
    valore_num  numeric,
    unita       text,
    regola      text NOT NULL,
    da          text NOT NULL,
    fonte       text,
    PRIMARY KEY (codice, chiave)
);
CREATE INDEX IF NOT EXISTS materiale_derivato_chiave ON materiale_derivato (chiave, valore);
CREATE OR REPLACE VIEW attributo_tutti AS
    SELECT codice, chiave, valore, valore_num, unita, origine, fonte FROM materiale_attributo
    UNION ALL
    SELECT codice, chiave, valore, valore_num, unita, 'ricavato'::text, regola || ': ' || da || coalesce(' — ' || fonte, '')
    FROM materiale_derivato;

-- ---- famiglie e attributi candidati (lavoro per catalogo, vedi CLAUDE.md) ----------------------------------------------
-- famiglia: l'elenco CONTROLLATO dei tipi di prodotto (vale per tutti i cataloghi: "Griglia di ripresa", "Plenum", ...)
CREATE TABLE IF NOT EXISTS famiglia (
    id      serial PRIMARY KEY,
    nome    text NOT NULL UNIQUE,
    note    text
);
-- madre: per i TIPI di una famiglia divisa (arricchimento/tipi/, dal 2026-11-26: «Curva / gomito a pressare» -> «Curva /
-- Gomito»). La scrive unisci_famiglie.py; la madre non ha articoli suoi. NULL = famiglia normale.
ALTER TABLE famiglia ADD COLUMN IF NOT EXISTS madre text;
ALTER TABLE materiale ADD COLUMN IF NOT EXISTS famiglia_id integer REFERENCES famiglia(id);
CREATE INDEX IF NOT EXISTS materiale_famiglia_idx ON materiale (famiglia_id);
-- tipo_incerto: articoli messi in un tipo (famiglia) senza esserne sicuri. La scrive unisci_famiglie.py dalle regole di
-- arricchimento/famiglie_comuni.py (si rifa' a ogni giro). principale = true: e' la famiglia_id dell'articolo, il tipo «piu'
-- vicino» (in giallo nella pagina); principale = false: l'articolo sta ANCHE in questo tipo (indecisi tra due o piu' tipi).
CREATE TABLE IF NOT EXISTS tipo_incerto (
    codice      text    NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    famiglia_id integer NOT NULL REFERENCES famiglia(id) ON DELETE CASCADE,
    principale  boolean NOT NULL,
    PRIMARY KEY (codice, famiglia_id)
);
CREATE INDEX IF NOT EXISTS tipo_incerto_famiglia_idx ON tipo_incerto (famiglia_id);
-- ambiguita: le ambiguita' tra nome e attributi trovate dal modulo del catalogo (dizionario AMBIGUE), una riga per frase.
-- Gli articoli con almeno una riga stanno ANCHE nella famiglia «Ambiguità» (tipo_incerto, principale = false): vedi
-- arricchimento/ambiguita.py.
CREATE TABLE IF NOT EXISTS ambiguita (
    codice text NOT NULL REFERENCES materiale(codice) ON DELETE CASCADE,
    testo  text NOT NULL,
    PRIMARY KEY (codice, testo)
);
-- famiglia_proposta: famiglie DA APPROVARE (proponi_famiglie.py --prefisso --salva). Articoli senza famiglia raggruppati per le
-- prime parole del nomeV2; restano senza famiglia (famiglia_id NULL) finche' una persona non approva (--approva "Nome").
CREATE TABLE IF NOT EXISTS famiglia_proposta (
    codice text NOT NULL PRIMARY KEY REFERENCES materiale(codice) ON DELETE CASCADE,
    nome   text NOT NULL,
    nota   text,                    -- perche' e' da confermare (es. stesso nome di una famiglia di un altro catalogo)
    data   date NOT NULL DEFAULT current_date
);
CREATE INDEX IF NOT EXISTS famiglia_proposta_nome_idx ON famiglia_proposta (nome);

-- attributo_candidato: testo che resta nel nomeV2 e si ripete su molti articoli = possibile nuovo attributo (poi nomeV3).
-- Lo propone proponi_attributi.py; lo approva una persona (stato: proposto -> approvato | scartato).
CREATE TABLE IF NOT EXISTS attributo_candidato (
    id              serial PRIMARY KEY,
    catalogo        text    NOT NULL,
    testo           text    NOT NULL,
    esempio_codice  text,
    n               integer NOT NULL,           -- in quanti articoli compare
    stato           text    NOT NULL DEFAULT 'proposto',
    note            text,
    UNIQUE (catalogo, testo)
);
