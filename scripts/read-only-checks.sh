#!/usr/bin/env bash
# Read-only CWL mail operational diagnostics. Output can identify the host. Keep it private.
set -uo pipefail
printf '\n== Host ==\n'
hostnamectl --static
printf '\n== Mailu ==\n'
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps
printf '\n== MX and mail host ==\n'
dig +short MX example.com
dig +short A mail.example.com
printf '\n== DMARC ==\n'
dig +short TXT _dmarc.example.com
printf '\n== Certbot renewal timer ==\n'
systemctl is-active certbot.timer
printf '\n== Health timer ==\n'
systemctl list-timers --all cwl-mail-health.timer
printf '\n== Disk ==\n'
df -h /mailu
printf '\nDone. Review output before sharing publicly (DNS A reveals a public IP).\n'
