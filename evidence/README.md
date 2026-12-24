# Mailu evidence record

[Project overview](../README.md) · [Full verification matrix](../docs/07-verification-and-evidence.md) · [Security policy](../SECURITY.md)

These summaries come from the November 10, 2026 deployment record unless labeled as a follow-up. They preserve observed outcomes without exposing the live configuration. No new server tests were performed for the December 24 documentation revision.

## Access and isolation

| Origin | Destination and test | Recorded outcome | Limit |
|---|---|---|---|
| Management workstation | SSH to the mail host | Key login and management tunnel worked | Tested management path |
| Mail VLAN | New connections toward the management network | Selected attempts blocked | No complete rule audit |
| External mail server | Public SMTP on TCP 25 | Test messages reached the mailbox | Individual deliveries |
| Cellular client | IMAPS 993 and submission 587 | Authenticated remote client worked | Tested client only |
| Trusted Wi-Fi client | Internal DNS resolution, then 993 and 587 | Local resolution, send and receive succeeded after changes | Follow-up date unrecorded |
| WAN | Administrative HTTPS 443 | Absent from the documented forward list | Configuration review only |

Sources include the [deployment record](../docs/02-deployment.md), [control table](../docs/05-security.md) and [Wi-Fi incident](../docs/08-troubleshooting-runbook.md#trusted-wi-fi-timeout).

## Operational observations

- [Mail authentication sample](../docs/03-dns-and-authentication.md#recorded-real-world-authentication-result) records the SPF envelope domain, aligned DKIM signatures and DMARC result using example identifiers.
- [Manual health check and journal](../docs/07-verification-and-evidence.md#representative-transcript-excerpts) record 1.2% disk use, over 21 days of certificate validity, an active Certbot timer and an empty mail queue. The timer snapshot shows `LAST -`.
- [External monitoring](../docs/06-monitoring.md) covers three port checks and tested email and push notifications. The internal failure notification remains unverified.

## Next verification session

| Pending check | Evidence needed for a pass |
|---|---|
| Scheduled execution | Match a populated timer `LAST` to an unprompted journal run with successful service status and heartbeat. Record UTC time and outcome. |
| Internal alert delivery | Use a dedicated test check with the intended notification route. Record failure notification and recovery separately. Label a contact-only integration test as such. |
| Independent recovery | Follow the [isolated rehearsal](../docs/09-backups-and-recovery.md#restore-rehearsal-acceptance-criteria). Record snapshot age, elapsed restore time, mailbox access and internal delivery. |

Keep original logs and headers private. Publish only manually reviewed excerpts with test date, method, expected result, observation and limitation. Remove addresses, IDs, tokens, message content, private URLs and metadata. Never substitute mock results for host observations.
