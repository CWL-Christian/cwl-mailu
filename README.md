# Self-Hosted Mailu on a Raspberry Pi 5

![Christian Wood Labs Mailu banner: a retro mail window with the CWL crest and a gold envelope](assets/mailu-banner.png)

**A Raspberry Pi 5, Debian 13, Mailu, Cloudflare, UniFi, and SMTP2GO case study**

**Project status:** Operational for tested inbound and outbound email as of **November 10, 2026**. Monitoring service and recurring timer configured; the first unattended timer firing and Healthchecks failure-alert exercise were still awaiting separate confirmation at the documentation cutoff. Off-device backups and a restore test remain outstanding.

**Author / lab:** Christian Wood · Christian Wood Labs  
**Mail domain:** `example.com`  
**Mail hostname:** `mail.example.com`  
**Example host:** `mail-pi`  
**Primary technology:** Raspberry Pi 5, Debian 13 ARM64, Docker Compose, Mailu 2024.06

> **Portfolio note.** This repository documents a real, independently configured homelab service. It is a **sanitized case study and example**, not a one-command Mailu installer or an export of live production configuration. Private keys, live tokens, static WAN IP, real passwords, and mailbox data are intentionally excluded.

**Building your own server?** Start with the [build sequence and upstream references](REFERENCES.md), then compare your results with the [verification matrix](docs/07-verification-and-evidence.md).

![Architecture overview](diagrams/architecture.svg)

## Executive summary

I designed and deployed a functioning self-hosted mail server to learn Linux system administration, IP networking, mail routing, DNS authentication, TLS certificate operations, network segmentation, containers, and service monitoring through practical troubleshooting. The system accepts incoming email directly over my residential connection, serves authenticated mailboxes remotely, and relays outbound messages via an authenticated SMTP2GO smarthost.

The defining challenge was **reverse DNS (PTR)**. My residential ISP confirmed that TCP port 25 and self-hosted mail were allowed but told me a custom PTR record required a business-tier plan. Rather than pay for a new service tier solely for reverse DNS, I preserved direct inbound email and used a reputable SMTP relay with its own sending-IP reputation and reverse DNS for outbound delivery. I then verified SPF, DKIM, and DMARC results using a real Gmail message.

This was not a single tutorial copied end to end. The deployment required multiple changes, independent network tests, corrections to DNS records, certificate automation, and controlled firewall policy tests. The work also produced external port monitoring with verified notifications and a functioning internal health-check script.

## System at a glance

| Layer | Implemented solution |
|---|---|
| Host | Raspberry Pi 5, 8 GB RAM, 500 GB NVMe, PoE+ HAT |
| OS | Debian 13 (Trixie), ARM64; NVMe boot |
| Network | Dedicated UniFi mail network, isolated from the management network; DHCP reservation |
| Container platform | Docker Engine and Compose; nine Mailu services |
| Mail stack | Mailu 2024.06: Postfix, Dovecot, Rspamd, Roundcube, Nginx, Redis, resolver, admin and oletools |
| Inbound delivery | Cloudflare MX -> DNS-only A -> ISP -> UniFi TCP/25 -> Mailu |
| Outbound delivery | Authenticated client -> Mailu/Postfix -> SMTP2GO TCP/587 -> recipient MX |
| Client access | IMAPS 993 and SMTP submission 587 from the internet |
| Admin access | SSH Ed25519 and SSH-tunneled HTTPS; no public TCP/443 forwarding |
| TLS | Let's Encrypt via Certbot and Cloudflare DNS-01, deployment hook copies cert/key into Mailu |
| Mail authentication | SPF, Mailu + SMTP2GO DKIM, DMARC monitoring policy |
| Monitoring | UptimeRobot TCP 25/587/993; 15-minute Debian/systemd checks with Healthchecks.io |
| Backups | One-time local archive verified; dedicated Pi 4 off-device backup and restore test pending |

## Architecture

Inbound mail is **directly received** on the Pi. Outbound mail uses **SMTP2GO** because a matching residential WAN PTR record is not available. Internet-facing mail protocols are deliberately separate from management HTTPS.

See [detailed architecture](docs/01-architecture.md), [data flows](diagrams/flows.mmd), and the [ISP decision record](docs/04-isp-ptr-challenge.md).

## Follow-up: why mail worked on cellular but timed out on Wi-Fi

The mail service had already passed remote tests, yet the same client timed out on the home network. I compared the two paths rather than reinstalling Mailu. I added split-horizon DNS so trusted devices resolve the mail name to the internal address, then permitted only IMAP over TLS and authenticated submission from the trusted network. The mail hostname still resolves publicly from outside and the admin path remained separate. After the change, I verified the local DNS result and successfully sent and received test mail.

## Verified outcomes and evidence

- External Gmail messages arrived at the Mailu host after correcting MX routing and disabling conflicting Cloudflare Email Routing.
- SMTP2GO relayed a real outbound message to Gmail; Gmail's original-message view reported **SPF pass**, **DKIM pass**, and **DMARC pass** for the observed test.
- STARTTLS / TLS tests reported `Verify return code: 0 (ok)` for the tested mail protocols.
- Thunderbird on Android connected over cellular to IMAPS 993 and submission 587 using per-device authentication tokens.
- Independent external TCP tests and `tcpdump` confirmed WAN reachability / forwarding after a misleading failed Windows hotspot connection test.
- UptimeRobot showed 25/587/993 **Up** and both external Gmail email alerts and mobile push notifications were tested.
- The internal health script passed: **1.2% disk used**, certificate more than 21 days from expiry, Certbot timer active, **0 queued messages**, and a successful Healthchecks.io ping.
- The `cwl-mail-health.service` systemd oneshot completed successfully; `cwl-mail-health.timer` was **enabled** and **active** with a next scheduled run. Do not confuse this with independently proven unattended execution.
- A local archive was created and its contents listed successfully. A geographically or physically independent recoverable backup has **not** yet been established.

A carefully scoped [verification matrix](docs/07-verification-and-evidence.md) distinguishes **tested**, **configured**, and **pending** so the claims are reproducible rather than inflated.

## The ISP challenge

The reverse-DNS issue and its workaround are documented in full: [Residential ISP PTR challenge and SMTP2GO solution](docs/04-isp-ptr-challenge.md).

**The lesson:** accepting inbound SMTP on TCP/25 does not imply that sending directly from that IP will have acceptable reverse DNS, reputation, or deliverability. Mailu could still serve as the inbound mailbox provider while SMTP2GO acted as an authenticated outbound transport provider. The outgoing SMTP transport host is distinct from the **visible From domain**, **SMTP envelope sender / Return-Path**, and **DKIM signing identity**.

## Security principles

- Segmented VLAN and direction-aware firewall rules.
- SSH public keys; disabled password and root SSH login.
- No public administrative HTTPS port (443); use a management-side SSH tunnel.
- Only WAN TCP/25, TCP/587 and TCP/993 forwarded for the current application needs.
- Device-scoped application tokens for mail clients; separate administrator/webmail sign-in.
- Cloudflare DNS-only records for mail protocols, with public IPv6 omitted until genuinely supported.
- Secrets kept in protected local files and **never** published to GitHub.

**This is a home lab, not a claim of enterprise-grade resilience.** Single Pi, one internet provider, and pending off-device backup introduce real availability and recovery risks.

## Repository map

| Path | Contents |
|---|---|
| `docs/01-architecture.md` | Host topology, VLANs, protocols, mail flows |
| `docs/02-deployment.md` | Implementation phases, configuration and key commands |
| `docs/03-dns-and-authentication.md` | MX, A, SPF, DKIM, DMARC and real-world validation |
| `docs/04-isp-ptr-challenge.md` | ISP negotiation, constraint, alternatives, workaround |
| `docs/05-security.md` | Threat model, firewall exposure, SSH and device auth |
| `docs/06-monitoring.md` | UptimeRobot, Healthchecks, systemd and thresholds |
| `docs/07-verification-and-evidence.md` | Evidence matrix and claims boundaries |
| `docs/08-troubleshooting-runbook.md` | Symptoms, commands, diagnosis and remedies |
| `docs/09-backups-and-recovery.md` | Current gap and planned Pi 4/Restic strategy |
| `docs/10-operations.md` | Updates, certificates, alerts and service lifecycle |
| `docs/11-timeline-and-lessons.md` | Build chronology and engineering lessons |
| `docs/12-glossary-and-interview.md` | Acronyms and interview-ready explanations |
| `diagrams/` | SVG visual architecture plus editable Mermaid sources |
| `scripts/` | Sanitized example health check and read-only diagnostics |
| `systemd/` | systemd example service and timer |
| `config/` | Nonsecret illustrative Mailu configuration excerpt |

## Operational quick reference

```bash
# Verify Mailu services (no secrets shown)
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps

# Show recent mail logs
sudo docker compose -f /mailu/docker-compose.yml -p mailu logs --since 30m --tail 100 smtp imap front

# Read-only DNS checks
dig +short MX example.com
dig +short A mail.example.com
dig +short TXT _dmarc.example.com

# Check health service and schedule
sudo journalctl -u cwl-mail-health.service -n 30 --no-pager
systemctl list-timers --all cwl-mail-health.timer

# Verify Certbot automation
systemctl is-active certbot.timer
sudo certbot certificates
```

## Future work

1. **High priority:** create an independent Pi 4 backup destination and perform a full restore exercise.
2. Confirm at least one unattended timer run and conduct a controlled Healthchecks.io failure-alert exercise without disrupting live email.
3. Review DMARC aggregate reports before moving from `p=none` toward `quarantine` / `reject`.
4. Add a synthetic end-to-end mail delivery test to complement TCP and system health checks.
5. Establish a documented patch / change / rollback cadence and optional IPv6 plan only when the ISP provisions it.

## References

See [build references](REFERENCES.md) for vendor docs and standards organized in setup order. The guide distinguishes references linked in the original write-up from the additional material added for readers. The software and provider names belong to their respective owners. This repository does **not** include live server credentials or proprietary configuration exports.

**Last documented:** November 10, 2026.
