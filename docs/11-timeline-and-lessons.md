# 11 | Timeline, decisions and lessons learned

## Project milestones

| Period / date | Milestone |
|---|---|
| October 21, 2026 | Registered the lab domain (represented by `example.com`) with Cloudflare and started planning service architecture |
| October 22-29, 2026 | Built UniFi VLAN segmentation; experimented with DNS, ISP IPv6/PTR limitations and network ACL validation |
| October 29, 2026 | Raspberry Pi 5 Debian 13/NVMe host operational; Mailu deployed; local admin and SSH key access; DKIM work underway |
| Late October / early November 2026 | Public TLS with Cloudflare DNS-01, Certbot deploy hook; extensive SMTP/TLS/DNS tests |
| November 9, 2026 | ISP PTR restriction resolved as a design constraint rather than a network misconfiguration; authenticated SMTP2GO outbound relay delivered to Gmail |
| November 10, 2026 | Inbound Gmail delivery through corrected MX; cellular Thunderbird, authentication tokens, SPF/DKIM/DMARC real-message validation, UptimeRobot and internal Healthchecks systemd monitoring tested |
| After November 10, 2026 | Dedicated Pi 4 off-device backup/restore, first unattended timer and Healthchecks failure alert proof, tighter DMARC policy and maintenance cycle planned |
| Follow-up, date unrecorded | [Trusted Wi-Fi access](08-troubleshooting-runbook.md#trusted-wi-fi-timeout) restored after DNS and firewall changes |
| December 13, 2026 | Published the sanitized case study and references |
| December 24, 2026 | Revised documentation and added offline tests. The live verification baseline is unchanged. |

These are engineering notes reconstructed from the project conversation and saved progress, not a change-management audit log with commit hashes or immutable evidence.

## Key decisions

- Chose Mailu to experience Docker multi-service operations and real email protocols rather than using a fully managed provider.
- Chose a low-power Pi 5 and NVMe storage rather than consuming a full desktop or Plex host.
- Chose isolated mail VLAN over sharing the management subnet.
- Chose SSH-key management and private admin HTTPS instead of exposing port 443 to the WAN.
- Chose Cloudflare DNS-only for mail and Certbot DNS-01 instead of opening HTTP for certificate issuance.
- Chose a relay over expensive business-tier PTR; retained control of inbound and mailbox hosting.
- Added external and internal monitoring with independent notification paths.
- Deferred backup implementation to the spare Pi 4 rather than involving an unrelated media server.

## What changed my understanding

**Networking is directional and layered.** TCP reachability, the firewall's state table, application authentication and eventual mailbox delivery each answer different questions. A packet captured by `tcpdump` is not the same as a usable authenticated service.

**Mail routing uses several identity systems.** The domain's MX selects an inbound destination; a visible From address doesn't necessarily match an SMTP Return-Path; the recipient validates DKIM and SPF through DNS; a PTR concerns the sending public IP rather than an email header.

**Automation only counts when verified.** A successful manual script run is distinct from a systemd timer firing without intervention. Monitoring can itself fail. A single backup archive is not equivalent to a tested recovery plan.

**Production-style means controls and evidence, not perfection.** The project includes real operational gaps: power, single ISP, single host, evolving DMARC enforcement and future independent backups. Documenting those gaps is part of professional systems administration.

## Skills demonstrated

- Linux: Debian 13, filesystems, permissions, shell, sshd hardening, systemd/journald, Certbot.
- Networking: VLANs, DHCP reservations, NAT, firewall state/direction, TCP ports, network captures, DNS, static public addressing.
- Containers: Docker Engine, Compose, environment management, service health, logs, persistent data.
- Email: Postfix, Dovecot, MX, SMTP vs submission, IMAPS, TLS, SPF, DKIM, DMARC, PTR, relay design.
- Operations: independent external monitoring, watchdog heartbeats, troubleshooting and future recovery planning.
- Communication: documented engineering decision record for the ISP constraint; test/evidence matrix and interview explanations.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
