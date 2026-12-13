# Security and responsible disclosure

This repository contains **illustrative configuration and a sanitized project record**, not credentials or a complete deployable Mailu stack.

To privately report a vulnerability concerning public example code in this repository, contact the owner through a secure channel rather than creating an issue with passwords, tokens, private keys, mailbox messages, identifiable client data or live infrastructure details.

If you fork or publish this documentation:

1. Audit all files, git history, screenshot metadata, command output and diagrams for secrets.
2. Never upload the live `/mailu/mailu.env`, TLS/DKIM keys, `/root/.secrets/certbot/` or Healthchecks ping URL.
3. Replace production hostname and mail addresses if you do not want them public. A public mail host will normally be discoverable through DNS regardless.
4. Keep current security updates and vendor configuration guidance in mind; this is a dated case study from November 2026.

**Do not treat a `.gitignore` file as a secret-scanning or history-redaction tool.**
