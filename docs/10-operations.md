# 10 | Operations and maintenance runbook

## Daily / alert-driven

- Check UptimeRobot port reachability (25/587/993) and Healthchecks.io internal heartbeat.
- Review any Healthchecks diagnostics, Docker crashes, TLS alerts, mail queues and suspicious authentication failures.
- If an alert originates from one of the hosted mailboxes, use the independent Gmail/mobile push channel for incident communication.

## Weekly

```bash
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps
sudo docker compose -f /mailu/docker-compose.yml -p mailu logs --since 24h --tail 100 smtp imap front
sudo docker compose -f /mailu/docker-compose.yml -p mailu exec -T smtp postqueue -p
sudo journalctl -u cwl-mail-health.service --since '7 days ago' --no-pager
systemctl list-timers --all cwl-mail-health.timer
```

- Review DMARC aggregate reports and legitimate sender inventory.
- Confirm outbound SMTP2GO quota and provider status, especially if a spike in mail or failed deliveries appears.
- Check filesystem utilization and watch NVMe health using available SMART tools supported by the drive/bridge.

## Monthly / maintenance window

- Apply Debian security updates with a documented rollback/reboot plan.
- Review Mailu 2024.06 security advisories and upstream release notes **before** making image/tag changes; never blindly migrate a long-lived mail stack.
- Check UniFi firmware/security changes; preserve the three needed WAN forwards and VLAN rules.
- Confirm Certbot timer and current certificate expiration, plus successful deployment after future actual renewals.
- Review app/device tokens, admin account access, firewall policy, and published DNS records.
- Once backups exist, verify snapshot freshness, repository integrity and a sampled restore.

## Change control example

```text
Change ID: CWL-MAIL-CHANGE-###
Date / operator:
Objective:
Current working state:
Exact files/services affected:
Backup checkpoint:
Plan and validation commands:
Rollback plan:
Post-change outbound and inbound email tests:
Monitoring / observed impact:
```

## Incident response

1. Determine whether the alert is DNS, WAN, server, provider relay, TLS, authentication or local disk.
2. Record first/last observed impact. Check independent port monitors and Pi journald logs.
3. Prefer read-only diagnosis; preserve relevant logs and failed-message samples with personal data removed.
4. Fix the smallest possible scope. Avoid deleting mail or restarting all containers when one component failed.
5. Test real inbound **and** outbound delivery, clients, TLS and monitoring after the change.
6. Record the root cause, mitigation, recovery time and prevention actions.

## Available test commands

```bash
# Local runtime state
sudo docker compose -f /mailu/docker-compose.yml -p mailu ps

# Recent service logs
sudo docker compose -f /mailu/docker-compose.yml -p mailu logs --since 30m --tail 100 smtp imap front

# Certificate inventory and timer
sudo certbot certificates
systemctl is-active certbot.timer

# Observe scheduled health-check runs
sudo journalctl -u cwl-mail-health.service -n 50 --no-pager
systemctl list-timers --all cwl-mail-health.timer
```

**Never** publish the raw output of `cat /mailu/mailu.env`, `docker inspect` that contains environment variables, the Healthchecks ping URL, private keys or complete mailbox logs.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
