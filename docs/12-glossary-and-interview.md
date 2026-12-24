# 12 | Glossary, commands and interview explanations

## Core concepts

| Term | Meaning in this project |
|---|---|
| SMTP | Simple Mail Transfer Protocol; MTA-to-MTA incoming email on TCP 25 |
| Submission | Authenticated client sending through server, here TCP 587 with STARTTLS |
| IMAPS | Internet Message Access Protocol over TLS, TCP 993 |
| MTA | Mail Transfer Agent; Postfix handles SMTP/queue/routing |
| MDA / mailbox access | Delivery and retrieval; Dovecot provides IMAP mailbox access |
| MX | DNS record specifying the server that accepts a domain's incoming email |
| A / AAAA | Hostname -> IPv4 / IPv6. AAAA was deliberately omitted |
| PTR / rDNS | IP -> hostname reverse-DNS mapping controlled by IP-space operator/delegate |
| SPF | Checks whether SMTP sending IP is authorized for envelope sender identity |
| DKIM | Cryptographic email signature verified with selector-based DNS key |
| DMARC | SPF/DKIM **alignment** with visible From domain plus reporting/policy |
| TLS | Encrypts traffic and authenticates server identity through a certificate chain |
| STARTTLS | Protocol upgrade to TLS within an existing SMTP session |
| ACME / DNS-01 | Automated certificate protocol and DNS proof-of-control challenge |
| Smarthost / relay | Upstream SMTP server (SMTP2GO) used for outbound delivery |
| NAT | Gateway translation/forwarding between public WAN service and private Pi |
| VLAN | Logical L2 segmentation on shared physical switching |
| Docker Compose | Declarative multi-container deployment / lifecycle management |
| systemd timer | Calendar-based trigger for a service, here a 15-minute health check |
| Heartbeat | Periodic ping that proves a scheduled check ran; missing ping signals failure |
| 4xx / 5xx SMTP | Temporary / permanent SMTP failure families |
| Queue | Messages Postfix holds for delivery/retry; growing deferred queue needs attention |

## Interview-ready narrative: 30 seconds

“I built a self-hosted mail platform on a Raspberry Pi 5 running Debian 13 and Mailu in Docker. I segmented it into its own UniFi VLAN and kept admin HTTPS private behind SSH. Incoming email reaches my Pi through a Cloudflare DNS-only MX target and port-25 forwarding. My residential ISP wouldn't supply a custom PTR record without a business plan, so I used SMTP2GO for outbound delivery and validated real SPF, DKIM and DMARC passes at Gmail. I also automated Let's Encrypt DNS-01 certificate renewal and deployed external port monitoring plus internal systemd health checks.”

## Interview-ready technical drill

**Why did you need a separate VLAN?**  
To reduce the blast radius if an internet-facing mail service were compromised. The Pi can accept its intended inbound mail connections without being allowed to initiate unrestricted new connections into the privileged Admin VLAN.

**Why did `dig MX` matter more than a successful SMTP banner test?**  
A server may accept TCP/25 and still not be the server to which internet MTAs deliver mail. MX controls routing. Cloudflare Email Routing had installed competing MX records until those were removed.

**Why didn't Cloudflare's orange cloud work for mail?**  
The standard HTTP proxy does not proxy normal SMTP or IMAP. Mail protocol clients need the DNS-only origin address, while certificates still protect the encrypted connections.

**What is the difference between TLS and authenticating a mailbox?**  
TLS authenticates the server endpoint and encrypts the connection. The mail user must independently authenticate with a password, token or supported mechanism. A trusted certificate doesn't authorize someone to access a mailbox.

**Why did SPF pass even with `v=spf1 -all` on the root?**  
The observed SMTP envelope sender used a separate SMTP2GO custom return-path subdomain with its own authentication. The root apex SPF policy does not govern a distinct subdomain's DNS record. Domain-aligned DKIM also supplied DMARC alignment for the visible From domain. That arrangement is deployment-specific, not a template to copy blindly.

**What is still missing for operational maturity?**  
An independent encrypted backup destination with a full restore rehearsal, an evidence capture of an unattended timer execution and an explicit Healthchecks failure-notification test. Long-term DMARC enforcement, change control and synthetic delivery checks are improvements rather than proven current controls.

**What did you learn from the hotspot's failed port test?**  
A single network path can filter or fail a probe without disproving global service health. I compared results from independent locations, captured incoming packets with `tcpdump`, and tested a real cellular mail client before concluding that the Pi's WAN forwards worked.

## Commands explained

- `dig`: inspect DNS; `+short` returns concise answers.
- `openssl s_client`: manually establish and inspect TLS/STARTTLS sessions.
- `tcpdump -ni eth0`: capture packets on a named interface, without name resolution.
- `journalctl -u SERVICE`: view systemd unit logs.
- `systemctl list-timers`: inspect automated service schedule.
- `docker compose ... ps`: check container lifecycle and health state.
- `docker compose ... logs`: read application logs.
- `postqueue -p` / `postqueue -j`: inspect Postfix queue in human or JSON format.
- `certbot renew --dry-run --run-deploy-hooks`: simulated renewal plus deployment-hook verification; avoid running unnecessarily on a tight cadence.

## Official reference links

See [Mailu build references](../REFERENCES.md) for the full setup sequence and additional upstream documentation. The links below were included in the original write-up.

- [Mailu 2024.06 configuration reference](https://mailu.io/2024.06/configuration.html)
- [Mailu 2024.06 Compose setup and TLS cert filenames](https://mailu.io/2024.06/compose/setup.html)
- [Cloudflare email/DNS-only guidance](https://developers.cloudflare.com/dns/troubleshooting/email-issues/)
- [Healthchecks.io ping and failure API](https://healthchecks.io/docs/http_api/)
- [Let's Encrypt challenge types](https://letsencrypt.org/docs/challenge-types/)
- [SMTP2GO official website](https://www.smtp2go.com/)

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
