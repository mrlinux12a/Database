#!/usr/bin/env bash
# Gira sulla VPS come root (lo lancia «just upload-db», che lo passa via ssh): sostituisce il database della pagina con la
# copia mandata dal PC. Prima salva quello che c'e'; il ripristino e' in una transazione sola (se fallisce non cambia nulla).
#   bash -s -- <cartella del progetto> <file .dump>
set -euo pipefail
{    # tutto tra graffe: bash legge lo script per intero prima di eseguirlo (arriva da stdin, che i comandi potrebbero consumare)
progetto="$1"
dump="$2"

leggi() { { grep -E "^$1=" "$progetto/.env" || true; } | tail -n1 | cut -d= -f2- | tr -d '\r"' | tr -d "'"; }
db="$(leggi PGDATABASE)"
db="${db:-db_serio_finale}"
utente="$(leggi PGUSER)"

pg() { runuser -u postgres -- "$@"; }

if pg psql -Atc "select datname from pg_database" | grep -qx "$db"; then
    prima="/root/${db}_prima.dump"
    pg pg_dump -Fc "$db" > "$prima"
    echo "Database di prima salvato in $prima"
else
    pg createdb "$db"
    echo "Creato il database $db"
fi

pg pg_restore --clean --if-exists --no-owner --no-privileges --single-transaction -d "$db" < "$dump"
echo "Database $db aggiornato"

# --clean ricrea le tabelle: l'utente di sola lettura della pagina (README) deve riavere i permessi
if [ -n "$utente" ] && [ "$utente" != "postgres" ]; then
    pg psql -v ON_ERROR_STOP=1 -q -d "$db" \
        -c "GRANT USAGE ON SCHEMA public TO \"$utente\"; GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"$utente\";"
    echo "Permessi di lettura dati a $utente"
fi
rm -f "$dump"

# La pagina sulla VPS gira con pm2: si riavviano i processi che partono dalla cartella del progetto
if [ -s "$HOME/.nvm/nvm.sh" ]; then set +u; . "$HOME/.nvm/nvm.sh"; set -u; fi
nomi=""
if command -v pm2 > /dev/null; then
    nomi="$(pm2 jlist | python3 -c '
import json, os, sys
testo = sys.stdin.read()
elenco = json.loads(testo[testo.index("[{"):]) if "[{" in testo else []
progetto = os.path.realpath(sys.argv[1])
for p in elenco:
    cartella = os.path.realpath(p.get("pm2_env", {}).get("pm_cwd") or "/")
    if cartella == progetto or cartella.startswith(progetto + os.sep):
        print(p["name"])
' "$progetto" || true)"
fi
if [ -n "$nomi" ]; then
    while read -r nome; do pm2 restart "$nome" < /dev/null; done <<< "$nomi"
else
    echo "ATTENZIONE: nessun processo pm2 di $progetto trovato: guarda «pm2 list» e fai «pm2 restart <nome>»"
fi
exit 0
}
