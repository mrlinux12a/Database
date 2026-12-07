"""Manda sulla VPS le foto che git NON porta (ignorate o non ancora aggiunte): solo quelle che li' mancano o hanno un
peso diverso. Lo lancia «just upload-foto».

Le foto gia' su git, mappa.json compresi, arrivano con «git pull»: mandarle anche da qui lo bloccherebbe.
Uso:  py -3.15 deploy/carica_foto.py utente@vps /cartella/del/progetto [--prova]
      --prova = dice quante manderebbe, senza scrivere niente.
      --copertine = solo le foto di famiglie, categorie e macro-categorie (copertine.json).
"""
import json
import os
import shlex
import subprocess
import sys
import tarfile

PROGETTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMMAGINI = (".jpg", ".jpeg", ".png", ".webp", ".gif")


def fuori_git():
    """{percorso relativo: byte} delle immagini in foto/ che git non segue."""
    uscita = subprocess.run(["git", "-C", PROGETTO, "ls-files", "--others", "-z", "foto"],
                            capture_output=True, check=True).stdout.decode("utf-8")
    return {p: os.path.getsize(os.path.join(PROGETTO, p))
            for p in uscita.split("\0") if p.lower().endswith(IMMAGINI)}


def copertine():
    """I percorsi delle foto di copertina scritte in copertine.json."""
    with open(os.path.join(PROGETTO, "copertine.json"), encoding="utf-8") as f:
        letti = json.load(f)
    return {"foto/" + rel for parte in ("famiglie", "categorie", "macro") for rel in letti.get(parte, {}).values()}


def sulla_vps(vps, cartella):
    """{percorso relativo: byte} dei file che la VPS ha gia' in foto/."""
    comando = f"cd {shlex.quote(cartella)} && mkdir -p foto && find foto -type f -printf '%s %p\\0'"
    uscita = subprocess.run(["ssh", vps, comando], stdout=subprocess.PIPE, check=True).stdout.decode("utf-8", "replace")
    return {p: int(n) for n, p in (r.split(" ", 1) for r in uscita.split("\0") if r)}


def main():
    vps, cartella = sys.argv[1], sys.argv[2]
    locali = fuori_git()
    quali = "foto"
    if "--copertine" in sys.argv:
        scelte = copertine()
        locali = {p: n for p, n in locali.items() if p in scelte}
        quali = "foto di copertina"
    remote = sulla_vps(vps, cartella)
    da_mandare = sorted(p for p, n in locali.items() if remote.get(p) != n)
    peso = sum(locali[p] for p in da_mandare)
    print(f"{len(locali)} {quali} fuori da git; da mandare {len(da_mandare)} ({peso / 1e6:.0f} MB)", flush=True)
    if "--prova" in sys.argv or not da_mandare:
        return
    ssh = subprocess.Popen(["ssh", vps, f"tar -xf - -C {shlex.quote(cartella)}"], stdin=subprocess.PIPE)
    with tarfile.open(fileobj=ssh.stdin, mode="w|", format=tarfile.PAX_FORMAT) as archivio:
        for i, p in enumerate(da_mandare, 1):
            archivio.add(os.path.join(PROGETTO, p), arcname=p)
            if i % 500 == 0 or i == len(da_mandare):
                print(f"  {i} di {len(da_mandare)}", flush=True)
    ssh.stdin.close()
    if ssh.wait():
        sys.exit("Invio non riuscito: rilancia, manda solo quelle che mancano")
    print("Foto aggiornate sulla VPS")


if __name__ == "__main__":
    main()
