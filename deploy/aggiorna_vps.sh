#!/usr/bin/env bash
# Gira sulla VPS (lo lancia «just aggiorna-vps»): prende il codice da git e riavvia la pagina.
#  - le modifiche fatte sulla VPS ai file di foto/ (mappa.json) si mettono da parte con «git stash» (non si perdono);
#  - si spengono anche le copie della pagina rimaste accese fuori da pm2, che tengono occupata la porta.
#   bash -s -- <cartella del progetto>
exec 2>&1
{    # tutto tra graffe: lo script arriva da stdin
set -euo pipefail
if [ -s "$HOME/.nvm/nvm.sh" ]; then set +u; . "$HOME/.nvm/nvm.sh"; set -u; fi
cd "$1"
progetto="$(pwd -P)"

mapfile -d '' -t cambiati < <(git diff --name-only -z HEAD -- foto)
if [ "${#cambiati[@]}" -gt 0 ]; then
    git stash push -q -m "foto cambiate sulla VPS $(date +%F_%H%M)" -- "${cambiati[@]}"
    echo "Messe da parte con git stash: ${cambiati[*]}"
fi
git pull --ff-only < /dev/null
git log -1 --format='Codice sulla VPS: %h %ci'

nomi="$(pm2 jlist < /dev/null | python3 -c '
import json, os, sys
testo = sys.stdin.read()
for p in json.loads(testo[testo.index("[{"):]) if "[{" in testo else []:
    if os.path.realpath(p.get("pm2_env", {}).get("pm_cwd") or "/") == sys.argv[1]:
        print(p["name"])
' "$progetto")"
if [ -z "$nomi" ]; then echo "Nessun processo pm2 di $progetto: guarda «pm2 list»"; exit 1; fi

while read -r nome; do pm2 stop "$nome" < /dev/null > /dev/null; done <<< "$nomi"
sleep 2
for p in $(pgrep -f 'web/server\.py' || true); do
    if [ "$(readlink "/proc/$p/cwd")" = "$progetto" ]; then
        echo "Spengo la copia rimasta accesa (processo $p)"
        kill "$p"
    fi
done
sleep 2
while read -r nome; do pm2 restart "$nome" < /dev/null > /dev/null; echo "Riavviato $nome"; done <<< "$nomi"

echo "Aspetto che la pagina prepari la ricerca…"
sleep 40
for p in $(pgrep -f 'web/server\.py' || true); do
    echo "in funzione: processo $p, acceso da $(ps -o etime= -p "$p" | tr -d ' ')"
done
porta="$({ grep -E '^WEB_PORTA=' .env || true; } | tail -n1 | cut -d= -f2- | tr -d '\r"')"
echo "salute: $(curl -s -m 10 "http://127.0.0.1:${porta:-8001}/salute" || echo 'non risponde')"

if ! git diff --quiet HEAD -- avvia_web.sh; then
    echo "== avvia_web.sh sulla VPS e' diverso da quello di git:"
    git diff HEAD -- avvia_web.sh | sed -E 's/(PASSWORD[A-Z_]*=).*/\1***/'
fi
exit 0
}
