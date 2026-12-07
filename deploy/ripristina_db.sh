#!/usr/bin/env bash
# Gira sulla VPS come root (lo lancia «just upload-db», che lo passa via ssh): sostituisce il database della pagina con la
# copia mandata dal PC. Prima salva quello che c'e'; il ripristino e' in una transazione sola (se fallisce non cambia nulla).
#   bash -s -- <cartella del progetto> <file .dump> <servizio systemd>
set -euo pipefail
progetto="$1"
dump="$2"
servizio="$3"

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

if systemctl cat "$servizio" > /dev/null 2>&1; then
    systemctl restart "$servizio"
    echo "Servizio $servizio riavviato"
else
    echo "ATTENZIONE: il servizio $servizio non c'e': riavvia la pagina a mano"
fi
