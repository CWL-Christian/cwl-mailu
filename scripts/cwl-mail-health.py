#!/usr/bin/env python3
"""Sanitized reference for the CWL mail host's systemd-run health check.

Requires an existing Mailu 2024.06 Compose deployment and a private root-only
/etc/cwl-monitor/ping.url. This is documentation code, not a full installer.
"""
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

COMPOSE = ["docker", "compose", "-f", "/mailu/docker-compose.yml", "-p", "mailu"]
SERVICES = {"admin", "antispam", "front", "imap", "oletools", "redis", "resolver", "smtp", "webmail"}
issues = []


def run(*command):
    result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=True)
    return result.stdout


# 1. Validate all expected Mailu service names and their runtime states.
try:
    output = run(*COMPOSE, "ps", "--all", "--format", "json")
    containers = {}
    for line in output.splitlines():
        if line.strip():
            item = json.loads(line)
            containers[item["Service"]] = item
    for service in sorted(SERVICES):
        item = containers.get(service)
        if item is None:
            issues.append(f"Missing container: {service}")
        elif item["State"] != "running":
            issues.append(f"Container stopped: {service}")
        elif item.get("Health") not in (None, "", "healthy"):
            issues.append(f"Container unhealthy: {service}")
except Exception as error:
    issues.append(f"Docker check failed: {type(error).__name__}")


# 2. Check free filesystem capacity where the persistent Mailu data lives.
try:
    disk = shutil.disk_usage("/mailu")
    usage = 100 * disk.used / disk.total
    print(f"Disk usage: {usage:.1f}%")
    if usage >= 80:
        issues.append(f"Disk usage high: {usage:.1f}%")
except Exception:
    issues.append("Disk usage check failed")


# 3. Fail if the served Mailu certificate has <= 21 days remaining.
try:
    run("openssl", "x509", "-in", "/mailu/certs/cert.pem", "-checkend", str(21 * 86400), "-noout")
    print("TLS certificate: valid for more than 21 days")
except Exception:
    issues.append("TLS certificate expires within 21 days or is unreadable")


# 4. Verify that the Certbot renewal schedule is active.
try:
    run("systemctl", "is-active", "--quiet", "certbot.timer")
    print("Certbot timer: active")
except Exception:
    issues.append("Certbot renewal timer inactive")


# 5. Inspect the Postfix queue in JSON form for backlogs.
try:
    output = run(*COMPOSE, "exec", "-T", "smtp", "postqueue", "-j")
    messages = [json.loads(line) for line in output.splitlines() if line.strip()]
    print(f"Mail queue: {len(messages)} messages")
    if len(messages) > 20:
        issues.append("Mail queue exceeds 20 messages")
    now = time.time()
    deferred_old = [
        msg for msg in messages
        if msg.get("queue_name") == "deferred" and now - msg.get("arrival_time", now) > 21600
    ]
    if deferred_old:
        issues.append(f"{len(deferred_old)} deferred messages older than 6 hours")
except Exception as error:
    issues.append(f"Mail queue check failed: {type(error).__name__}")


# 6. Tell Healthchecks.io when the checks succeed or fail.
try:
    url = Path("/etc/cwl-monitor/ping.url").read_text().strip()
except OSError:
    print("Missing/unreadable private Healthchecks URL file")
    sys.exit(1)

if not url.startswith("https://hc-ping.com/"):
    print("Invalid Healthchecks Ping URL")
    sys.exit(1)

if issues:
    print("\nHEALTH CHECK FAILED:")
    for issue in issues:
        print(f" - {issue}")
    endpoint = url.rstrip("/") + "/fail"
else:
    print("\nAll internal health checks passed")
    endpoint = url

try:
    request = urllib.request.Request(
        endpoint,
        data="\n".join(issues or ["All checks passed"]).encode(),
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        if response.status != 200:
            raise RuntimeError("Unexpected HTTP response")
    print("Healthchecks.io notification sent")
except Exception as error:
    print(f"Heartbeat delivery failed: {type(error).__name__}")
    sys.exit(1)

sys.exit(1 if issues else 0)
