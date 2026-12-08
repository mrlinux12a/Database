#!/usr/bin/env bash
# Gira sulla VPS (lo lancia «just diagnosi»): legge soltanto, non cambia niente e non stampa password.
#   bash -s -- <cartella del progetto>
exec 2>&1
{    # tutto tra graffe: lo script arriva da stdin
if [ -s "$HOME/.nvm/nvm.sh" ]; then . "$HOME/.nvm/nvm.sh"; fi
cd "$1" || exit 1

echo "== git"
git log -1 --format='%h %ci'
git status -sb --untracked-files=no | head -20

echo "== impostazioni (senza password)"
grep -E '^(PGDATABASE|PGHOST|PGPORT|PGUSER|WEB_HOST|WEB_PORTA|CARTELLA_FOTO|RICERCA_SEMPLICE)=' .env

echo "== pm2"
pm2 jlist < /dev/null | python3 -c '
import json, sys
t = sys.stdin.read()
for p in json.loads(t[t.index("[{"):]) if "[{" in t else []:
    e = p["pm2_env"]
    print(p["name"], "|", e.get("status"), "| cwd", e.get("pm_cwd"), "|", e.get("pm_exec_path"), e.get("args"), "| riavvii", e.get("restart_time"))
'

echo "== processi della pagina"
for p in $(pgrep -f 'server\.py'); do
    echo "$p | dal $(ps -o lstart= -p "$p") | cartella $(readlink "/proc/$p/cwd") | $(tr '\0' ' ' < "/proc/$p/cmdline")"
done
echo "== porte"
ss -ltnp | grep -E 'python|nginx'
echo "== nginx"
grep -rhE 'server_name|proxy_pass|^\s*root ' /etc/nginx/sites-enabled/

echo "== foto"
echo "file: $(find foto -type f -not -path 'foto/_miniature/*' \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) | wc -l)"
du -sh foto
df -h . | tail -1

echo "== database"
db="$(grep -E '^PGDATABASE=' .env | tail -n1 | cut -d= -f2- | tr -d '\r"')"
runuser -u postgres -- psql -d "${db:-db_serio_finale}" -At -c "
select 'articoli ' || count(*) || ', con famiglia ' || count(famiglia_id) || ', con nomeV2 ' || count(nomev2) from materiale;
select 'attributi ' || count(*) from materiale_attributo;
select 'famiglie ' || count(*) || ', con madre ' || count(madre) from famiglia;" < /dev/null

echo "== python"
python3 --version
ls -d .venv

echo "== messaggi della pagina"
pm2 logs --nostream --lines 30 < /dev/null | tail -50
exit 0
}
