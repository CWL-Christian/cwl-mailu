# 08 | Troubleshooting runbook

## Fast triage sequence

1. **Scope:** Is the symptom inbound SMTP, outbound SMTP, IMAP, DNS, certificates, authentication, or only remote client connectivity?
2. **Name resolution:** Does MX point to the correct host? Is the mail A record DNS only? Any unwanted Cloudflare Email Routing MX records?
3. **Network:** Is the correct UniFi WAN port forwarded? Do independent external probes succeed? Does `tcpdump` see the connection?
4. **Service:** Are all Compose containers running? Any specific SMTP/Dovecot/Nginx errors?
5. **Protocol:** Does TLS chain validate? Is SMTP auth working? Is a message rejected, deferred, or delivered?
6. **Outcome:** Inspect real mailbox reception and recipient headers, not just a TCP SYN-ACK.

## Reusable commands

```bash
# Basic networking and DNS
ip -br addr
ip route
dig +short MX example.com
dig +short A mail.example.com
dig +short TXT _dmarc.example.com

# Mailu services and logs
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps
sudo docker compose -f /mailu/docker-compose.yml -p mailu logs --since 30m --tail 100 smtp front imap antispam

# Observe relevant arriving packets without dumping mail content
sudo tcpdump -ni eth0 'tcp and (port 25 or port 587 or port 993)'

# Mail queue, read-only
sudo docker compose -f /mailu/docker-compose.yml -p mailu exec -T smtp postqueue -p

# Systemd / certificate monitoring
sudo journalctl -u cwl-mail-health.service -n 50 --no-pager
sudo certbot certificates
systemctl is-active certbot.timer
```

`tcpdump` may capture addresses or payload in full-packet modes; stop it after a short sample and redact captures before sharing. Prefer the narrow capture filter above to indiscriminate capture.

## Case studies from the actual build

### 1. ISP PTR: sending can fail while port 25 is open

**Symptom:** ISP does not offer custom reverse DNS on residential service.  
**Test:** Contacted provider, distinguished port-25 policy from reverse-DNS authority.  
**Finding:** Mail hosting allowed; matching residential PTR restricted to business tier.  
**Resolution:** Use SMTP2GO as authenticated outbound transport and verify Gmail SPF, DKIM, DMARC.  
**Learning:** Connectivity is only one stage of deliverability.

### 2. Inbound messages not arriving after mail setup

**Symptom:** Cloudflare Email Routing MX records were still active, directing mail away from Mailu.  
**Test:** Query current MX records and inspect Cloudflare routing.  
**Resolution:** Disable Cloudflare Email Routing; leave only priority-1 MX for `mail.example.com`.  
**Evidence:** Gmail-to-Mailu inbound tests succeeded.

### 3. SMTP submission on TCP/587 refused

**Symptom:** Submission port did not accept connection initially.  
**Cause:** Mailu's enabled `PORTS` list omitted 587 even though the project required client submission.  
**Resolution:** Added 587 to the service port list and updated deployment; then separately configured UniFi WAN forwarding.  
**Evidence:** External probes and cellular Thunderbird submission succeeded.

### 4. Windows hotspot reported mail ports closed

**Symptom:** Laptop `Test-NetConnection` over a mobile hotspot gave failures on 25/587/993.  
**Investigation:** Used independent Check-Host servers and Pi-side `tcpdump`. Captured public incoming SYN and SYN-ACK, and application traffic.  
**Finding:** Test-network/client-path filtering or behavior was inconsistent with the working global service; the server was not globally unreachable.  
**Resolution:** Cross-validate from different networks and an actual mail client rather than relying on one failing probe.

### 5. SMTP anti-spoof policy rejects a synthetic test

**Symptom:** An unauthenticated `swaks` probe with forged local-domain sender metadata returned `554 5.7.1` anti-spoof / DMARC rejection.  
**Finding:** This is an expected policy defense for the chosen spoofed combination, not a broken inbound mailbox.  
**Action:** Test normal external sender delivery and authenticated submission separately; do not weaken spoofing rules just to make a synthetic test pass.

### 6. TLS self-signed during initial bootstrap

**Symptom:** Initial HTTPS and mail TLS were not publicly trusted.  
**Solution:** Used Certbot DNS-01 with scoped Cloudflare API access, installed the trusted full chain and key in Mailu cert paths, tested chain with `openssl s_client`, and validated deploy hooks.  
**Additional event:** One ACME dry-run produced transient authorization state error; later successful dry-run and hook test established the intended flow.

### 7. DKIM TXT shown as multiple quoted chunks

**Symptom:** A lengthy DNS TXT DKIM key appeared split into multiple strings.  
**Finding:** DNS tooling can render one logical TXT record as adjacent quoted strings.  
**Action:** Verify the owner name and full logical value with authoritative DNS and a real signed message, not by guessing punctuation.

### 8. Confusing `curl` and hidden shell input

**Symptom:** Healthchecks ping URL pasted as a Markdown-formatted hyperlink instead of a plain URL caused `curl: (3) URL rejected`; a later Bash `read -p` mistake placed the URL in the **prompt text**, rather than input.  
**Solution:** Rotate the exposed heartbeat UUID, use `read -r -s -p 'Paste private URL: ' HC_URL` and paste the raw URL after the prompt, store it in a root-only file, and verify without printing it.  
**Learning:** A successful `curl` may still be a security issue if a token appears in history, screenshots or chat logs.

### 9. systemd oneshot reports `inactive (dead)` after completion

**Symptom:** The health-check service stops after running.  
**Finding:** `Type=oneshot` is expected to exit.  
**Evidence:** The journal logged `Deactivated successfully` and `Finished`, and the exit status was successful.  
**Action:** Check timer `enabled`/`active`, `LAST` and next schedule; do not create a permanently running daemon unnecessarily.

### Trusted Wi-Fi timeout

The same phone worked over cellular and timed out on trusted Wi-Fi. I added a local DNS answer for the existing mail hostname and permitted the trusted network to reach IMAPS 993 and submission 587. I confirmed the internal DNS answer and sent and received test messages. Both settings changed, so the record cannot attribute the recovery to just one of them.

For a repeat incident, compare the local and external DNS answers privately. Test the two client services separately and keep administrative HTTPS on its management path.

## Common failure mapping

| Symptom | First place to inspect | Next action |
|---|---|---|
| No inbound external mail | `dig MX`, UniFi TCP/25, `smtp` logs | Separate DNS routing from transport/recipient rejection |
| Outbound queues grow | Postfix `postqueue -p`, SMTP2GO relay logs/limits | Check relay credentials, quota, DNS and TLS |
| Mail works on cellular only | Local DNS and trusted-client rules | Compare resolution and confirm access to 993 and 587 |
| IMAP works inside but not on cellular | UniFi TCP/993, TLS handshake, client token | Validate with independent external host |
| Certificate warning | `openssl s_client`, `certbot certificates`, deploy hook | Compare served vs stored certificate; do not expose private key |
| Healthy UptimeRobot but email doesn't arrive | Postfix/antispam/recipient policy | TCP up is not message delivery |
| Missing Healthchecks heartbeat | Timer, journal, `ping.url`, outbound DNS/443 | Keep UptimeRobot independent as secondary signal |
| High disk alert | `df -h /mailu`, logs, mailbox sizes | Find cause; do not delete mail or queue data blindly |

## Important safety rule

This runbook favors **read-only diagnostics first**. It does not contain a blind delete-queues command, a mass `docker compose down -v`, or a certificate-private-key dump. Preserve evidence and make reversible changes.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
