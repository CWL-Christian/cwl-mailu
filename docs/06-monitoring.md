# 06 | Monitoring, alerting and health checks

![External TCP checks and outgoing health reports use independent paths](../diagrams/monitoring.svg)

## Two independent monitoring layers

1. **UptimeRobot, outside the house:** TCP checks for `mail.example.com` ports **25**, **587** and **993** at **5-minute** intervals. The three monitors were confirmed Up, and alerts to an independent **personal Gmail address** plus **mobile push notifications** were tested.
2. **Healthchecks.io, outside the house, triggered by inside script:** the Debian host runs `cwl-mail-health.py` as root, reports success or `/fail` through a **private** HTTPS ping URL, and uses a systemd timer scheduled every **15 minutes**. The Healthchecks check uses a 15-minute period and 10-minute grace period.

An external port monitor shows that a TCP handshake can succeed. It does **not** prove that a mailbox is reachable or that an email is delivered. Conversely, a local health script does not know whether a remote sender can connect through the ISP. These checks complement each other.

## What the internal script evaluates

| Probe | Failure trigger |
|---|---|
| Docker Compose service inventory | Any missing, stopped, or explicitly unhealthy service among nine expected Mailu services |
| `/mailu` disk usage | `>=80%` full |
| Certificate remaining lifetime | Local certificate file is unreadable or expires in `<=21 days` |
| Certbot scheduled renewal | `certbot.timer` is not active |
| Postfix queue | More than `20` messages, or any deferred message older than `6 hours` |
| HTTPS ping | Sends success for clean run and `/fail` with a short diagnostic for failing run |

These are initial operational thresholds, not service-level objectives; tune them after observing realistic workload. False positives can arise after planned maintenance or message bursts.

## Script and runtime configuration

- Script: `/usr/local/sbin/cwl-mail-health.py`
- Secret file: `/etc/cwl-monitor/ping.url` (`root:root`, permission `0600`; parent directory `0700`)
- Service: `/etc/systemd/system/cwl-mail-health.service`
- Timer: `/etc/systemd/system/cwl-mail-health.timer`
- Reference source: [`../scripts/cwl-mail-health.py`](../scripts/cwl-mail-health.py)
- systemd examples: [`../systemd/`](../systemd/)

**Healthchecks URL security:** The check UUID was rotated after an earlier URL was exposed during command entry. The replacement URL was entered with hidden shell input and placed in a root-only file; it is not included in this repository.

### Reproduce the logic offline

From the repository root, run `python3 -m unittest discover -s tests -v`. The [tests](../tests/test_health.py) supply simulated container, disk, certificate, queue and notification responses. They check the script's exit status and selected heartbeat path without accessing Docker, live mail or any monitoring account. They cannot establish that the deployed timer ran or that an operator received an alert.

## Recorded successful manual validation (November 10, 2026)

```text
Disk usage: 1.2%
TLS certificate: valid for more than 21 days
Certbot timer: active
Mail queue: 0 messages

All internal health checks passed
Healthchecks.io notification sent
```

The service was then launched via systemd. The journal showed startup, the same passing checks, notification, `Deactivated successfully`, and `Finished ... service`. This is expected for `Type=oneshot`.

The timer was confirmed:

```text
systemctl is-enabled cwl-mail-health.timer -> enabled
systemctl is-active cwl-mail-health.timer  -> active
NEXT: 2026-11-10 22:15:00 GMT
LAST: -  (the first timer firing had not yet happened)
```

**Evidence boundary:** The schedule was enabled and the service worked manually, but no timer-triggered `LAST` value was captured in the deployment record. That unattended check and a controlled internal failure notification test were marked for follow-up.

## Commands to inspect

```bash
systemctl is-enabled cwl-mail-health.timer
systemctl is-active cwl-mail-health.timer
systemctl list-timers --all cwl-mail-health.timer
sudo systemctl show cwl-mail-health.service -p Result -p ExecMainStatus
sudo journalctl -u cwl-mail-health.service -n 50 --no-pager

# Safely check that the private URL file exists without printing it
sudo test -s /etc/cwl-monitor/ping.url && echo 'Ping URL configured'
```

## Service failure, missing heartbeat and alert delivery

- If one health probe fails, the script requests `.../fail` and exits nonzero.
- If the Pi, power, OS, or outbound network fails and no heartbeat arrives, Healthchecks.io will eventually mark the check late/down based on its period and grace settings.
- If Healthchecks itself or outbound access fails, the local service reports a delivery failure in systemd logs, but an independent alert might not arrive instantly. UptimeRobot remains a separate external signal.
- Keep alert destinations independent of the mail service they monitor. An email alert to a mailbox hosted on a broken mail server is a beautifully circular failure.

## Monitoring improvement backlog

- Record and retain a successful **unattended** timer firing in the journal.
- Perform a non-disruptive Healthchecks alert test using its own integration test controls where available, rather than breaking Mailu.
- Add end-to-end synthetic send/receive monitoring with an independent destination.
- Consider disk inode, CPU temperature, host OOM, backup staleness, and relay-provider quota alerts after the baseline settles.

[Project overview](../README.md) · [Evidence record](../evidence/README.md)
