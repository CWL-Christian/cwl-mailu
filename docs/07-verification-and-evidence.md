# 07 | Verification matrix and evidence boundaries

A credible operations project should distinguish between “configured,” “observed in one test,” and “continuously verified.” The matrix below reflects the evidence available on **November 10, 2026**.

| Requirement | Evidence / observation | Confidence and state |
|---|---|---|
| Host boots Debian 13 ARM64 from NVMe | Partition/boot inspection and SSH administration | **Verified** during deployment |
| mail VLAN segmentation | UniFi direction-aware permit/deny tests | **Verified** for tested traffic patterns, not full formal audit |
| SSH key security | Ed25519 login and effective sshd configuration inspection | **Verified** |
| Mailu Compose runtime | Nine services running; `docker compose ps` and health script | **Verified** at test times |
| Trusted TLS | Certbot DNS-01 issued; `openssl s_client` chain verified | **Verified** at test time |
| Certbot renew deployment | `certbot renew --dry-run --run-deploy-hooks` succeeded | **Verified** in simulation; future actual renewal still operationally monitored |
| MX / inbound email | Sole MX to Mailu and multiple Gmail-to-Mailu messages | **Verified** real-world samples |
| Outbound relay | Mailu -> SMTP2GO -> Gmail test completed | **Verified** real-world sample |
| Email authentication | Gmail original headers: SPF, DKIM and DMARC pass | **Verified** for inspected sample; recipient-dependent outcomes remain |
| Remote IMAPS/submission | Thunderbird Android on cellular | **Verified** real-world remote client |
| No open relay | Selected unauthorized/spoofed attempts rejected | **Verified** for tested paths, not a penetration-test certification |
| UptimeRobot | Three ports Up; email + app push alerts tested | **Verified** |
| Internal health script | 1.2% disk, cert +21 days, Certbot active, queue 0, success ping | **Verified** manual invocation and manual systemd service execution |
| 15-min timer | `enabled`, `active`, `NEXT 22:15 GMT` | **Configured**, first independent unattended firing not yet recorded |
| Internal alert failsafe | Healthchecks.io check Up from ping | **Success path verified**; failure notification not separately tested |
| Local archival copy | One local `/mailu` + Certbot/secret backup tar built and archive listed | **Verified** local artifact; not off-device and no full restore test |
| Automated remote backups | Proposed Pi 4 / Restic system | **Pending** |
| Backup recovery drill | No documented restore to a fresh host | **Pending** |
| Production IPv6 | ISP delegation and public connectivity not established | **Not enabled** |
| Direct home-IP outbound PTR | ISP requires business service tier | **Unavailable on chosen residential plan**; SMTP2GO is used |

## Representative transcript excerpts

```text
# Internal script
Disk usage: 1.2%
TLS certificate: valid for more than 21 days
Certbot timer: active
Mail queue: 0 messages
All internal health checks passed
Healthchecks.io notification sent
```

```text
# systemd service journal, November 10, 2026
Starting cwl-mail-health.service ...
All internal health checks passed
Healthchecks.io notification sent
cwl-mail-health.service: Deactivated successfully.
Finished cwl-mail-health.service ...
```

```text
# Timer state snapshot
enabled
active
NEXT Tue 2026-11-10 22:15:00 GMT; LAST -
```

## Follow-up evidence

The [access test summary](../evidence/README.md) includes a later trusted Wi-Fi test. Its exact date is unrecorded, so it is separate from the November baseline. See the [pending test criteria](../evidence/README.md#next-verification-session) before changing a status.

## Suggested future public evidence (carefully redacted)

- Diagram of network boundaries and directional rules, not full firewall export.
- Screenshots of monitor status without URL/UUID, email addresses beyond public role mailboxes, or public IP.
- Terminal output showing `docker compose ps`, without environment contents.
- Email original headers with message IDs, personal email addresses, IPs and other incidental identifiers removed; preserve SPF/DKIM/DMARC result text.
- An actual timer-triggered journal excerpt showing an unattended run.
- Backup repository snapshot and an isolated test-restore checklist with no secrets.

A good case study states its limitations. Do not relabel a one-time test as guaranteed uptime, compliance, complete hardening, or redundancy.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
