# 03 | DNS, sender authentication, and TLS

## Current DNS routing design

| Record / name | Value or policy | Purpose |
|---|---|---|
| `A mail.example.com` | Static residential IPv4, omitted from this repository; **DNS only** | Resolves the SMTP/IMAP origin |
| `MX example.com` | Preference `1 mail.example.com.` | Incoming mail destination |
| `TXT example.com` | `v=spf1 -all` | No authorized SPF senders for the **root envelope domain** in this specific deployment |
| `TXT dkim._domainkey` | Mailu-generated public DKIM key | Mailu signing verification |
| `CNAME s123456._domainkey` | `dkim.smtp2go.net` | SMTP2GO DKIM selection (provider-assigned) |
| `CNAME em123456` | `return.smtp2go.net` | SMTP2GO custom envelope / return-path domain |
| `CNAME link` | `track.smtp2go.net` | SMTP2GO provider-assigned tracking / link domain |
| `TXT _dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc@example.com` | DMARC aggregate reporting while policy is monitored |
| `AAAA mail...` | Not published | IPv6 not yet verified / provisioned |

**SPF caution:** `v=spf1 -all` on the apex is **not** a universally correct SMTP2GO SPF record. It was chosen because the observed outgoing SMTP **envelope sender** used SMTP2GO's delegated `em123456` subdomain; the visible From domain also obtained aligned DKIM. If another legitimate sender later uses an apex envelope sender, SPF must be revised. Never duplicate SPF TXT policies for the same DNS name.

**DNS-only caution:** The standard Cloudflare proxy does not serve ordinary SMTP, IMAP, or POP3 traffic. Keep the mail hostname unproxied. The MX record itself points to that mail hostname; it is not a Cloudflare HTTP endpoint.

DNS-only records return the origin address. Anyone who knows the actual mail hostname can query it. See [Cloudflare's DNS-only behavior](https://developers.cloudflare.com/dns/proxy-status/#dns-only-records) and [SMTP destination resolution](https://www.rfc-editor.org/rfc/rfc5321.html#section-5).

## The identities involved in an email

- **RFC 5322 From:** human-visible `From:` address, e.g., `user@example.com`.
- **SMTP envelope MAIL FROM / Return-Path:** transport identity used for bounce handling and SPF. SMTP2GO uses a custom return-path subdomain in this installation.
- **DKIM d= / s=:** cryptographic signer domain and public-key selector; separate from both visible From and envelope sender.
- **PTR/rDNS:** resolves a sending IP back to a hostname; recipients inspecting SMTP2GO transport see SMTP2GO's sending infrastructure rather than the residential address.
- **DMARC:** checks whether at least one passing SPF or DKIM result aligns with the visible From domain. It does not require both to align.

## Recorded real-world authentication result

The Gmail “Show original” test reported:

- **SPF: pass** for the SMTP2GO custom envelope domain (`em123456.example.com`).
- **DKIM: pass** for a domain-aligned SMTP2GO selector `s123456` and a domain-aligned Mailu selector `dkim` (other provider signing identities may also appear).
- **DMARC: pass** for header-from `example.com`, with reporting policy `p=none`.
- **Transport:** TLS 1.3 observed on the tested delivery path.

These are observed results for a real sample, **not proof that every future recipient or message will be accepted**.

## How a message reaches the server

A sender queries the domain's **MX** record, resolves `mail.example.com` using the DNS-only **A** record, connects to the residential IPv4 over TCP 25, and negotiates SMTP with Mailu. Postfix / filtering then apply policy and recipient acceptance. Successful TCP reachability alone does **not** prove mailbox delivery.

## How outbound mail works

Mailu Postfix is configured with `RELAYHOST=[mail.smtp2go.com]:587` and encrypted authenticated SMTP to the smarthost. The provider's public MTAs deliver to the final recipient. SMTP2GO holds and retries outbound mail as appropriate according to its service operation, while Mailu still has local submission and its own queue.

## Certificate lifecycle

1. Certbot proves DNS ownership through a temporary TXT challenge controlled by a scoped Cloudflare API token.
2. Let's Encrypt issues a certificate for the mail hostname.
3. The deploy hook copies `fullchain.pem` and the corresponding private key into Mailu's `cert.pem`/`key.pem` location.
4. The Mailu `front` service is restarted to pick up the replacement certificate.
5. Certificate validity is checked internally, and renewal automation is monitored by systemd / Healthchecks.

Mailu's externally presented TLS chains were independently validated for SMTP/25, IMAPS/993, and submission/587 STARTTLS: `Verify return code: 0 (ok)`.

## Verification commands

```bash
dig +short MX example.com
dig +short A mail.example.com
dig +short TXT example.com
dig +short TXT _dmarc.example.com
dig +short CNAME em123456.example.com
dig +short CNAME s123456._domainkey.example.com

# Test server certificate / TLS chain from a reachable client
openssl s_client -connect mail.example.com:993 \
  -servername mail.example.com -verify_return_error </dev/null

# STARTTLS for SMTP submission
openssl s_client -starttls smtp -connect mail.example.com:587 \
  -servername mail.example.com -verify_return_error </dev/null
```

## DMARC next steps

Read reports delivered to `dmarc@example.com` for several representative weeks; inventory every permitted sender and forwarding behavior; then consider gradually tightening `p=none` to `quarantine` and finally `reject` with careful external retesting. Aggressively changing DMARC before validating legitimate senders is a good way to block one's own email.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
