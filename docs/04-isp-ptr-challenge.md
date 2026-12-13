# 04 | ISP reverse-DNS obstacle and the SMTP2GO workaround

## Context: a mail server on residential fiber

The project used a static public IPv4 address on a regional residential ISP. My objective was to receive and send email for `example.com` from a Raspberry Pi 5 at home.

At first I investigated the classic direct-delivery configuration: publish an A record for `mail.example.com`, direct the domain's MX at it, open TCP/25 through UniFi, and ask the ISP to set a matching **PTR** record for my static WAN IP.

## The obstacle

An A record answers **hostname -> IP**. A PTR record answers **IP -> hostname**. As the holder/operator of the allocated public address range, the ISP controls or delegates the corresponding reverse-DNS zone. Owning `example.com` in Cloudflare does not itself grant authority to set PTR for the ISP's residential IPv4 address.

The ISP confirmed that **TCP 25 was not blocked** and that running a self-hosted email service was allowed. However, the ISP reported that a **custom PTR record required its business service tier**.

A reachable SMTP listener did not solve outbound deliverability: many receiving email providers evaluate reverse DNS, sender IP reputation, authentication, policy and spam behavior. Even with correct forward DNS and DKIM, direct delivery from a residential IP without appropriate rDNS could be rejected or classified as spam.

## Options examined

| Approach | Advantages | Tradeoffs / decision |
|---|---|---|
| Upgrade to business internet | ISP-controlled custom PTR potentially available; easier direct-delivery identity | Significant recurring cost just for reverse DNS. **Not chosen**. |
| Direct outbound delivery from the residential IP | Maximum local control and no relay provider | Missing custom PTR and residential reputation make delivery unreliable. **Not chosen**. |
| Host all email at an external provider | Provider manages availability / reputation / rDNS | Reduces hands-on administration and control of local mailboxes. **Not chosen**. |
| **Direct inbound + authenticated SMTP2GO outbound** | Retains local Mailu mailboxes, DNS and delivery while using established outbound transport | Third-party dependency for outbound; requires careful SPF/DKIM/DMARC alignment. **Chosen and tested**. |

## Chosen architecture

```text
                    INBOUND                           OUTBOUND
External SMTP sender                          Authenticated mail client
         |                                              |
MX -> mail.example.com                       Mailu
         |                                              |
Residential IPv4 -> UniFi -> Mailu            SMTP2GO authenticated relay
         |                                              |
Local Dovecot mailbox                         Recipient MX (e.g., Gmail)

Public TCP/25 remains inbound.              SMTP2GO provides sending IP/rDNS.
```

The smarthost entry is `RELAYHOST=[mail.smtp2go.com]:587` with encrypted transport and dedicated SMTP2GO credentials held in the protected runtime configuration. The bracket syntax prevents Postfix from treating the relay hostname as an MX lookup target. The Relay uses SMTP submission on 587 rather than attempting to deliver each outgoing message directly from the residence.

SMTP2GO issued custom domain records for the envelope/bounce subdomain and DKIM. These were added in Cloudflare. The original `relay-notices@example.com` signup address became a Mailu alias so account notifications still reached an inbox after disabling Cloudflare Email Routing.

## Verification: prove the workaround actually works

1. Confirmed the SMTP2GO relay accepted Mailu's authenticated outbound connection and a test email reached Gmail.
2. Inspected the Gmail original message headers. SPF passed on SMTP2GO's return-path identity; domain-aligned DKIM passed; DMARC passed for the visible `example.com` From domain.
3. Verified inbound Gmail messages separately through the domain's sole Mailu MX record, demonstrating that inbound delivery does not depend on a custom PTR being set on the residential address.
4. Confirmed public SMTP/25, submission/587 and IMAPS/993 with independent remote tests; firewall/NAT and mail authentication were validated separately.

## Lessons and boundary conditions

- **PTR is not editable through ordinary forward DNS** merely because I control the domain name.
- **Incoming and outgoing mail paths can be different.** Owning mailboxes doesn't require being the last public MTA to hand messages to recipients.
- **A successful TCP port test is not a successful delivery test.** Validate real mail and inspect headers.
- **SPF alignment and DNS owner names matter.** The root-domain SPF policy and SMTP2GO's delegated envelope subdomain are different DNS identities.
- **A relay is a dependency.** Monitor provider quotas, credentials, transport errors and policy changes. Direct-send plans would require a separate review of PTR, IP reputation and abuse protections.
- **Problem solving was part of the engineering work.** An operational constraint led to a deliberate, tested change of architecture instead of a fragile workaround such as falsifying DNS.

**Interview summary:** “My ISP allowed port 25 but reserved custom reverse DNS for the business tier. I kept the Pi receiving email through its MX and forwarded TCP/25, but configured Mailu's Postfix to send authenticated TLS mail through SMTP2GO. I published its delegated return-path/DKIM records and verified real Gmail SPF, DKIM, and DMARC passes. That separated mailbox hosting from outbound sending reputation without paying for a business-line upgrade.”
