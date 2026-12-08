set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

vps := "root@2.29.58.69"
remote-dir := "/var/www/Database"

default:
    @just --list

# Tutto quello che git non porta sulla VPS: database e foto
upload: upload-db upload-foto

# Copia del database locale (quello del .env) in db.dump, che non va su git
export-db:
    py -3.15 -c "import arricchimento, subprocess; subprocess.run(['pg_dump', '-Fc', '-f', 'db.dump'], check=True)"

# Sostituisce il database della VPS con quello locale e riavvia la pagina (quello di prima resta in /root)
upload-db: export-db
    scp db.dump {{vps}}:/tmp/db_serio.dump
    cmd /c 'ssh {{vps}} "bash -s -- {{remote-dir}} /tmp/db_serio.dump" < deploy\ripristina_db.sh'

# Manda le foto fuori da git che sulla VPS mancano o sono cambiate («just upload-foto --prova» le conta soltanto)
upload-foto *opzioni:
    py -3.15 deploy/carica_foto.py {{vps}} {{remote-dir}} {{opzioni}}

# Solo le foto di ogni famiglia, categoria e macro-categoria (copertine.json, che arriva con git)
upload-copertine *opzioni:
    py -3.15 deploy/carica_foto.py {{vps}} {{remote-dir}} --copertine {{opzioni}}

# Legge lo stato della VPS (non cambia niente) e lo salva in log/diagnosi_vps.txt
diagnosi:
    cmd /c 'ssh {{vps}} "bash -s -- {{remote-dir}}" < deploy\diagnosi.sh > log\diagnosi_vps.txt'

# Sulla VPS: git pull e riavvio della pagina (scrive in log/aggiorna_vps.txt)
aggiorna-vps:
    cmd /c 'ssh {{vps}} "bash -s -- {{remote-dir}}" < deploy\aggiorna_vps.sh > log\aggiorna_vps.txt'
    Get-Content -Encoding utf8 log\aggiorna_vps.txt
