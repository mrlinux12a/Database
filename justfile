set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

vps := "root@2.29.58.69"
remote-dir := "/var/www/Database"

default:
    @just --list

upload-foto:
    cmd /c 'tar -cf - -C "C:\Users\SAMSUNG\lavoro\flash_express\db_serio" foto | ssh {{vps}} "tar --skip-old-files -xvf - -C {{remote-dir}}"'

