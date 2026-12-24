# 05 | Security architecture and threat model

## Assets and trust boundaries

Assets: mailboxes and message contents, Mailu configuration, SMTP2GO credentials, Cloudflare API token, DKIM private key, TLS private key, user app tokens, admin login, host SSH keys and the UniFi network management plane.

Threat boundaries: internet <-> UniFi WAN; public-services VLAN <-> Management VLAN; Docker application containers <-> Debian host; Mailu <-> SMTP2GO; root-owned secret files <-> public Git repository.

## Controls implemented

| Threat / risk | Implemented control | Validation / limitation |
|---|---|---|
| Lateral movement toward admin devices | Dedicated mail VLAN and direction-aware inter-VLAN blocking | Admin -> Pi SSH permitted; tested new Pi -> Admin flows blocked |
| Password spraying against SSH | Ed25519 public-key auth, SSH passwords disabled, root SSH disabled | Effective SSH settings were inspected |
| Compromised mail-client password reused broadly | Device-specific Mailu authentication tokens | Two clients configured; token-only env setting verified, all protocol paths not negative-tested |
| Administrative portal exposed to internet | No WAN TCP/443 forward; HTTPS only through SSH tunnel | Public forwarding list restricted to 25/587/993 |
| TLS interception / untrusted certificate | Let's Encrypt certificate and tested protocol chains | Certbot renewal hook tested; expiry monitoring added |
| Unauthorized outbound relay / spoofing | Authenticated submission, Postfix policy, DKIM, relay auth | Unauthorized relay / spoofing tests rejected as expected |
| Compromised provider API credentials | Scope-limited Cloudflare DNS token; protected root-only secret file | No token content committed to GitHub |
| Service unavailability | UptimeRobot and Healthchecks.io independent alerts | External alert contact tested; internal failure alert still to exercise |
| Data loss / disk failure | One-time local archive | **Not sufficient** until remote backups and restore test are complete |

## Administrative access

Example from the trusted workstation:

```bash
# SSH alias points to the Pi on the management-allowed route
ssh cwl-mail

# Bind the remote HTTPS service to a local port; keep this terminal open
ssh -N -L 8443:192.0.2.37:443 cwl-mail

# On the same trusted workstation only:
# https://localhost:8443/admin/
# https://localhost:8443/webmail/
```

Because localhost uses the tunnel, the browser may warn that the certificate hostname is `mail.example.com` rather than `localhost`. Avoid bypassing warnings casually; use a hostname-aware local approach where practical. The current tunnel is for administrative use, not a public access substitute.

## Mailu authentication and anti-abuse

`AUTH_REQUIRE_TOKENS=True` was present in the Mailu runtime environment. Recorded rate-limit settings: `AUTH_RATELIMIT_IP=5/hour`, `AUTH_RATELIMIT_USER=50/day`. Those limits reduce certain guessing attempts but are not a guarantee against credential abuse. Do not relax them merely because normal Dovecot connection-close logs look unusual.

The port 25 server is **not** intended to be an open relay. External users must not be allowed to use it to send arbitrary third-party mail without appropriate policy/authentication. Separate internet exposure of port 25 from authenticated client submission on 587.

## Public repository hygiene

**Never publish:**

- `/mailu/mailu.env` from the live host: it includes operational secrets.
- `/mailu/certs/key.pem`, `/etc/letsencrypt/` private keys or `/root/.secrets/certbot/cloudflare.ini`.
- DKIM private keys, Mailu mailbox database exports, mail data, authentication tokens, SMTP2GO passwords, logs containing tokens.
- Healthchecks.io UUID-based ping URL. Its knowledge allows third parties to forge heartbeat signals.
- Exact home public IPv4, ISP account details, personal address, detailed gateway export, or unreviewed screenshots.

Use `.gitignore`, but remember `.gitignore` does not erase secrets already committed. Scan before publishing; rotate anything inadvertently exposed.

## Known exposures and remaining work

Public-facing SMTP, IMAPS and submission services still require patching and abuse monitoring. The residential single-node architecture has no hot standby; loss of power, the ISP, DNS service, relay provider or Raspberry Pi will affect service. The local backup is not independent of the live device. Review mail-retention policies and privacy requirements before using mail for sensitive or mission-critical workloads.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
