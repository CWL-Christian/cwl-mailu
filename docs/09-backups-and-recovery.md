# 09 | Backup and recovery design

## Status on November 10, 2026

A root-restricted one-time local compressed archive was created under `/var/backups/cwl-mailu/`, containing the Mailu deployment tree, Let's Encrypt state and the Cloudflare Certbot credential directory. Its archive listing was verified, and all nine containers were restarted successfully after the backup operation.

**This is not yet a trustworthy disaster-recovery strategy.** A local tar file on the same device can be lost with the Pi/NVMe, and archive readability alone does not prove a working restore.

## Planned off-device backup architecture

- Destination: spare **Raspberry Pi 4**, not an unrelated media server.
- Recommended storage: an independently powered / properly powered external USB 3 SSD or other durable backup media sized for mailbox growth.
- Transfer and storage: encrypted **Restic** repository over a restricted SSH/SFTP route; retain independent encryption credentials.
- Policy: minimum necessary firewall rule allowing the mail server to reach the backup endpoint; limit SSH account permissions and filesystem access.
- Scheduling: nightly, with a script or systemd timer and an alert for missed/stale snapshots.
- Recovery: periodically restore into a **test directory or isolated host**, compare checksums and validate required files. Perform a full Mailu service restore rehearsal before calling the project complete.

This is a **design proposal**, not implemented deployment. Exact network ACLs, usernames, retention and storage capacity will be chosen during the backup project.

## Data that must be recoverable

| Dataset | Why it matters |
|---|---|
| `/mailu/mailu.env` and `docker-compose.yml` | Service settings, routing, environment and service definition |
| `/mailu/mail/`, `/mailu/data/`, `/mailu/webmail/` | Mailbox content, accounts/state and webmail persisted data |
| `/mailu/dkim/`, `/mailu/filter/`, `/mailu/overrides/` | Signing and filtering customizations |
| `/mailu/redis/`, `/mailu/mailqueue/` | Supporting state and queued mail; capture consistently |
| `/mailu/certs/`, `/etc/letsencrypt/` | Deployed and ACME-managed certificate / renewal metadata |
| `/root/.secrets/certbot/` | Cloudflare DNS credential needed for renewal |
| `/usr/local/sbin/cwl-mail-health.py`, `/etc/cwl-monitor/`, systemd units | Monitoring and heartbeat configuration |
| UniFi policy and Cloudflare DNS documentation | Recovery of routing, ACLs and public DNS separately from host data |

**Consistency matters:** Taking uncoordinated backups of a live database or mailbox store can create a restore that looks complete but is internally inconsistent. Test and document either a controlled downtime backup or an application-aware snapshot/backup procedure. Don't copy a running mail queue blindly and assume it is coherent.

## Restore rehearsal acceptance criteria

1. On a separate test machine/volume, install the correct OS and compatible Docker/Compose runtime.
2. Recover a tested restic snapshot with the proper encryption key; never put the key inside the same unencrypted repository.
3. Restore the Mailu configuration, persistent service data, certificates and monitoring definitions while disconnected from public mail routing.
4. Validate Compose syntax, file permissions, services and mailbox access without inadvertently exposing a duplicate live MX server.
5. Send an internal test message in the isolated environment; inspect mailboxes and account mapping.
6. Compare the expected last-known mailbox snapshot to restored content; record recovery time and recovery point.
7. Document any missing data, changes, failed steps and the corrected procedure.

## Baseline retention proposal (to validate against actual space)

- Nightly encrypted snapshots for roughly 30 days; weekly for 8 weeks; monthly for 6-12 months.
- Use Restic's pruning only after verifying snapshot policy and restore success.
- Monitor repository health, free space and **latest successful backup timestamp**; don't mistake “job ran” for “data was recoverable.”

No backup credentials, encryption password, email content or live archive are included in this GitHub repository or PDF.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
