# CWL-MAILU · Self-hosted email on a Raspberry Pi 5

![Christian Wood Labs Mailu banner in a blue retro mail window](assets/mailu-banner.png)

**Christian Wood · Christian Wood Labs**<br>
Deployment tested November 10, 2026 · Documentation revised December 24, 2026

## Project overview

I deployed nine Mailu services on a Raspberry Pi 5 running Debian 13 ARM64 and Docker Compose. My ISP allowed incoming SMTP but required a business plan for custom reverse DNS. I kept inbound delivery on the Pi and routed outgoing mail through SMTP2GO. I tested both directions with Gmail and checked the authentication results on the received message.

[Verification matrix](docs/07-verification-and-evidence.md) · [Troubleshooting](docs/08-troubleshooting-runbook.md) · [Python health check](scripts/cwl-mail-health.py) · [Build guide](REFERENCES.md)

## Results

| Area | Observed result | Evidence |
|---|---|---|
| Mail delivery | Gmail messages arrived after I corrected the MX records. Outbound delivery succeeded via SMTP2GO. | [Routing decision](docs/04-isp-ptr-challenge.md) |
| Sender authentication | Gmail reported SPF, DKIM and DMARC passes on the inspected message. | [Message results](docs/03-dns-and-authentication.md#recorded-real-world-authentication-result) |
| Client connectivity | Thunderbird worked over cellular. A later split-DNS change restored sending and receiving on trusted Wi-Fi. | [Client incident](docs/08-troubleshooting-runbook.md#trusted-wi-fi-timeout) |
| Network isolation | Management SSH worked. Selected new connections from the mail VLAN toward management were blocked. | [Directional tests](evidence/README.md) |
| Certificate renewal | The Certbot DNS-01 renewal simulation ran the deployment hooks successfully. | [TLS lifecycle](docs/03-dns-and-authentication.md#certificate-lifecycle) |
| Monitoring | Three external port checks were up. Manual Python and systemd runs succeeded. | [Recorded output](docs/07-verification-and-evidence.md#representative-transcript-excerpts) |

## Skills demonstrated

Linux systems administration, Docker Compose, VLAN segmentation, firewall policy, DNS, SMTP, IMAPS, TLS certificate management, packet capture with `tcpdump`, Python and Bash scripting, systemd timers and incident troubleshooting.

## Architecture

![A sender looks up the MX and A records, then connects to UniFi on TCP 25. A separate management VLAN reaches the Debian mail host over SSH. Outgoing messages use SMTP2GO.](diagrams/architecture.svg)

The Pi has 8 GB of RAM, PoE+ and a 500 GB NVMe drive. Mailu 2024.06 runs Postfix, Dovecot, Nginx, Rspamd, Roundcube and supporting services. Only TCP 25, 587 and 993 were forwarded from the internet. I used an SSH tunnel for administrative HTTPS.

[Ports and services](docs/01-architecture.md) · [Message flow](diagrams/flows.svg) · [ISP decision](diagrams/ptr.svg)

## Troubleshooting

### Follow-up: why mail worked on cellular but timed out on Wi-Fi

The same phone could send and receive away from home. I compared DNS resolution and access rules on the two networks. I configured split-horizon DNS for trusted clients and allowed IMAPS and authenticated submission to the internal mail address. I then verified local resolution and sent and received test mail. The [runbook](docs/08-troubleshooting-runbook.md#trusted-wi-fi-timeout) records the scope and limits of that test.

## Monitoring and automation

The [Python check](scripts/cwl-mail-health.py) inspects all nine services, disk usage, certificate lifetime, the Certbot timer and the Postfix queue. It flags more than 20 queued messages or a deferred message older than six hours. The [systemd service](systemd/cwl-mail-health.service) reports the result to Healthchecks.io. A [15-minute timer](systemd/cwl-mail-health.timer) schedules the check.

![UptimeRobot initiates external port checks. The Pi sends a separate internal health report to Healthchecks.io.](diagrams/monitoring.svg)

[Thresholds and journal checks](docs/06-monitoring.md) · [Bash diagnostics](scripts/read-only-checks.sh) · [Offline tests](tests/test_health.py)

## Security and remaining work

This single-host lab depends on one ISP. The backup record covers a local archive and a contents listing. Off-device recovery, an unattended timer run and delivery of an internal failure alert still need independent verification. [Recovery plan](docs/09-backups-and-recovery.md) · [Evidence checklist](evidence/README.md)

## Documentation

- **Build** · [Architecture](docs/01-architecture.md) · [Deployment](docs/02-deployment.md) · [Example environment](config/mailu.env.example)
- **Mail and access** · [DNS and TLS](docs/03-dns-and-authentication.md) · [PTR decision](docs/04-isp-ptr-challenge.md) · [Security controls](docs/05-security.md)
- **Operations** · [Monitoring](docs/06-monitoring.md) · [Verification](docs/07-verification-and-evidence.md) · [Troubleshooting](docs/08-troubleshooting-runbook.md) · [Backups](docs/09-backups-and-recovery.md) · [Maintenance](docs/10-operations.md)
- **Review** · [Timeline and lessons](docs/11-timeline-and-lessons.md) · [Glossary and interview questions](docs/12-glossary-and-interview.md) · [Portfolio metadata](metadata.json)
- **Related project** · [CWL-PLEX — Linux migration and hardware troubleshooting](https://github.com/CWL-Christian/CWL-PLEX)

## References and disclosure

[Upstream references](REFERENCES.md) · [Security and privacy](SECURITY.md)

I used AI for troubleshooting guidance and documentation. I configured the lab and carried out the recorded tests. This independent case study uses example addresses and omits production credentials and private data. The diagrams describe the documented design. The status lights in the artwork are decorative.
