# 01 | Architecture and data flows

## Design objective

Provide an internet-reachable email service for `example.com` using a low-power Raspberry Pi without granting the mail host general access to the privileged management LAN. Keep web administration private and make the ISP's reverse-DNS limitation irrelevant to outbound delivery.

![DNS lookups, SMTP delivery, client access and management paths](../diagrams/architecture.svg)

## Physical and logical topology

Addresses and hostnames below are documentation substitutes. The real DNS-only mail record returns the public address to clients. These examples omit that address.

- **Hardware:** Raspberry Pi 5 with 8 GB RAM, GeeekPi P33 PoE+ NVMe HAT, 500 GB WD Blue SN5100 NVMe, powered from UniFi PoE infrastructure.
- **OS:** Debian 13 (Trixie) ARM64, hostname `mail-pi`, boot and root partitions on NVMe (`nvme0n1p1`, `nvme0n1p2`).
- **Switch and gateway:** UniFi gateway and managed PoE switching. The service host resides in **a dedicated public-services VLAN**; administrative clients reside in **a separate management VLAN**.
- **Service LAN:** reserved `192.0.2.37` via DHCP reservation, **not** manually configured static IPv4 in Debian.
- **Docker network:** `198.51.100.0/24`, illustrating a subnet separate from the service LAN.
- **Public transport:** residential static IPv4 supplied by Residential ISP. The public IPv4 itself is intentionally omitted from the public repository.
- **Public DNS:** Cloudflare authoritative DNS; `mail.example.com` is **DNS only**.

### Inbound mail, external client and outbound paths

```text
INBOUND INTERNET EMAIL
Lookup: sending server resolves MX, then the target's DNS-only A record.
Delivery: sending server -> residential IPv4 -> UniFi NAT TCP 25
 -> Pi mail VLAN -> Mailu front / Postfix
 -> spam processing + recipient policy -> Dovecot mailbox

OUTBOUND AUTHENTICATED EMAIL
Thunderbird/Roundcube -> authenticated Mailu submission/SMTP
 -> Postfix -> authenticated, encrypted SMTP2GO relay on 587
 -> SMTP2GO public delivery network -> recipient MX (e.g., Gmail)

REMOTE CLIENT
Thunderbird Android on cellular -> mail.example.com:993 (IMAPS)
Thunderbird Android on cellular -> mail.example.com:587 (submission STARTTLS)

ADMINISTRATIVE HTTPS
Trusted PC / Management VLAN -> Ed25519 SSH -> tunnel to Pi:443
 -> Mailu admin / Roundcube. WAN port 443 is NOT forwarded.
```

## Network ports and actual exposure

| TCP port | Purpose | WAN forward? | Comment |
|---:|---|---|---|
| 25 | SMTP server-to-server incoming mail | **Yes** | Accept inbound MX delivery; not an open relay |
| 587 | SMTP client submission / STARTTLS | **Yes** | Authenticated email client delivery to Mailu |
| 993 | IMAP over implicit TLS | **Yes** | Authenticated remote mailbox retrieval |
| 443 | Mailu administrative HTTPS and Roundcube | **No** | Access via SSH tunnel from trusted network |
| 22 | SSH host management | **No** | Management VLAN only by UniFi policy |
| 80 | HTTP | **No** | DNS-01 permits LE issuance without public HTTP |
| 465 / 995 / 4190 | Optional mail services | **No** | May be enabled locally; not required WAN forwards in this deployment |

**Binding is not forwarding:** Mailu's `PORTS` configuration may mention protocols that UniFi does not expose on the public internet. A firewall/NAT audit, not an application environment variable, determines WAN exposure.

## Mailu composition

The Compose project `mailu` has nine services: `admin`, `antispam`, `front`, `imap`, `oletools`, `redis`, `resolver`, `smtp`, and `webmail`. The mail subsystems provide:

- **Postfix (`smtp`)**: SMTP sessions, routing, policy and queue handling.
- **Dovecot (`imap`)**: authenticated mailbox access.
- **Nginx (`front`)**: common listener and TLS termination / protocol proxy in Mailu.
- **Rspamd (`antispam`)**: filtering and classification.
- **Roundcube (`webmail`)**: browser-based mail interface.
- **Admin / Redis / resolver / oletools**: management, supporting state/DNS resolution, and document processing.

Compose: `/mailu/docker-compose.yml`  
Environment: `/mailu/mailu.env`  
Persistent bind-mounted state: beneath `/mailu/` (mail, data, DKIM, filters, certificates, Redis, queue, webmail, overrides).

## Design decisions and tradeoffs

1. **Direct inbound, relayed outbound:** full ownership of mailboxes while avoiding PTR-dependent delivery from the residence.
2. **Dedicated public-services VLAN:** reduces lateral-movement exposure to the admin workstation and other trusted devices.
3. **Private HTTPS:** limits the attack surface of privileged administration even though IMAP and submission must be public.
4. **DNS-01 certificate issuance:** avoids opening WAN port 80 solely for HTTP validation.
5. **One-node deployment:** low cost and educational clarity, at the cost of single-host and single-ISP failure domains.
6. **No AAAA yet:** no false advertisement of IPv6 reachability while ISP delegation/support is unresolved.

![Separate inbound and outbound message delivery paths](../diagrams/flows.svg)

See [editable Mermaid diagram](../diagrams/architecture.mmd) and [message flow source](../diagrams/flows.mmd). The SVG illustrations are maintained separately.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
