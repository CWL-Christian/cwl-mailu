# 02 | Deployment and configuration record

For upstream setup instructions and step-by-step checks, start with the [Mailu build references](../REFERENCES.md). This chapter records how the CWL installation was configured and tested.

## Project phases

### A. Host installation and storage

Installed Debian 13 ARM64 and migrated/booted from the Pi 5's 500 GB NVMe through the PoE+ NVMe HAT. Verified boot and root NVMe partitions and the `mail-pi` hostname. The OS uses a Debian-native service manager and a Docker-based mail application.

### B. Networking and policy

Configured a DHCP reservation for the service host on UniFi mail VLAN; checked isolation from management VLAN, while permitting management-side key-authenticated SSH. Verified specific denied traffic toward gateway management interfaces without breaking ordinary DHCP and DNS. Set up only the necessary UniFi WAN TCP forwards.

### C. SSH hardening

- `PubkeyAuthentication yes`
- `PasswordAuthentication no`
- `KbdInteractiveAuthentication no`
- `PermitRootLogin no`

Actual effective settings were checked during the build. SSH key type: Ed25519. Client alias: `ssh cwl-mail`.

### D. Docker and Compose

Installed Docker Engine from the Docker repository and the Compose plugin. Tested `hello-world`. The observed Compose version during setup was v5.6.1. Docker management continues to use `sudo` rather than placing the normal account in the root-equivalent Docker group.

### E. Mailu 2024.06

Generated a Mailu `docker-compose.yml` and `mailu.env` under `/mailu`. Mail domain: `example.com`; hostname: `mail.example.com`; Docker subnet: `198.51.100.0/24`; TLS mode: `cert`. Deployed nine containers and verified the administrator login and mailbox storage.

**Configuration entries verified / recorded at deployment:**

```dotenv
DOMAIN=example.com
HOSTNAMES=mail.example.com
TLS_FLAVOR=cert
SUBNET=198.51.100.0/24
PORTS=25,80,443,465,587,993,995,4190
RELAYHOST=[mail.smtp2go.com]:587
OUTBOUND_TLS_LEVEL=encrypt
AUTH_REQUIRE_TOKENS=True
AUTH_RATELIMIT_IP=5/hour
AUTH_RATELIMIT_USER=50/day
```

These lines are a **sanitized configuration excerpt**, not a full replacement for a real `mailu.env`. SMTP relay credentials, the actual Cloudflare token, generated signing keys and additional Mailu settings are deliberately excluded. Review the exact 2024.06 documentation before changing settings.

### F. Accounts and aliases

- `postmaster@example.com`: Mailu administrator mailbox.
- `user@example.com`: regular personal mailbox.
- `dmarc@example.com`: aggregate DMARC report mailbox.
- `contact@example.com`: alias to the personal mailbox.
- `relay-notices@example.com`: alias to postmaster, preserving access to the SMTP2GO registration address after Cloudflare Email Routing was removed.
- Thunderbird Android accounts use revocable Mailu authentication tokens. `AUTH_REQUIRE_TOKENS=True` was observed in the runtime environment; the setup log does not establish that every password-based protocol authentication path was independently negative-tested.

### G. TLS / Certbot

Initial local testing used a self-signed certificate. After Cloudflare DNS API access was configured, Certbot obtained a publicly trusted Let's Encrypt certificate using **DNS-01**. A restricted API token is stored under `/root/.secrets/certbot/` with root-only permissions.

Mailu `TLS_FLAVOR=cert` reads certificate files from `/mailu/certs/cert.pem` and `key.pem`. Certbot maintains its managed certificate elsewhere; a deploy hook at `/etc/letsencrypt/renewal-hooks/deploy/mailu.sh` copies the renewed certificate and key into Mailu's expected paths and restarts the `front` service so the new certificate is served. A `certbot renew --dry-run --run-deploy-hooks` test succeeded. One transient ACME authorization error was investigated before successful retesting.

**Why DNS-01:** no need to forward HTTP/80 or HTTPS/443 from the internet. A valid certificate authenticates the **mail server hostname**, not an end user's account.

### H. Public connectivity and working delivery

- Published public A (DNS only) and a single MX record for the mail host.
- Disabled Cloudflare Email Routing, which had previously installed MX records that directed incoming messages away from Mailu.
- Forwarded WAN TCP/25, TCP/587, TCP/993 to the mail host on mail VLAN.
- Tested SMTP2GO outbound relay and multiple Gmail inbound messages; configured Thunderbird on cellular.
- Viewed recipient Gmail's original headers to check SPF, DKIM, and DMARC results.

## Useful read-only administration commands

```bash
hostnamectl
lsblk -f
ip -br addr
sudo docker compose -f /mailu/docker-compose.yml -p mailu config --quiet
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps
sudo docker compose -f /mailu/docker-compose.yml -p mailu logs --since 30m --tail 100 front smtp imap
sudo certbot certificates
systemctl is-active certbot.timer
```

## Safe changes: general sequence

1. Record the proposed change and current working state.
2. Confirm backup freshness before destructive operations (currently a known limitation).
3. Validate configuration syntax or generated Compose configuration.
4. Apply one controlled change.
5. Check Docker, mail queue, DNS, TLS, inbound/outbound tests and monitoring.
6. Roll back promptly if the service or security posture regresses.

Never copy live `/mailu/mailu.env`, DNS API secrets, DKIM keys, PEM private keys, or mailbox data into public issue reports or Git history.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
