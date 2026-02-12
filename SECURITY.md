# Security Policy & Ethical Use

## Educational Purpose Statement

**Aegis-Recon** is an **educational security tool** designed exclusively for:

- Authorized penetration testing with written permission
- Cybersecurity training in lab environments
- Academic research in network security
- Red team operations within defined scope

## ⚠️ Important Disclaimer

This software does **NOT** contain:

- Malicious exploits or payloads
- Automated vulnerability exploitation code
- Tools designed to evade detection maliciously
- Any functionality intended for unauthorized access

## Authorized Use Only

**You must have explicit, written authorization** before scanning or performing reconnaissance against any target. Unauthorized scanning may violate:

- Computer Fraud and Abuse Act (CFAA) — United States
- Computer Misuse Act — United Kingdom
- Similar legislation in other jurisdictions

## Built-in Safeguards

Aegis-Recon includes several ethical guardrails:

1. **Scope Validator** — All scan targets must fall within user-defined CIDR ranges
2. **User-Agent Masking** — OSINT scrapers use `AegisRecon-Educational-Tool/1.0` for transparent identification
3. **Kill Switch** — Immediate termination of all running scan processes
4. **No Hardcoded Credentials** — API keys via environment variables only

## Reporting Vulnerabilities

If you discover a vulnerability in Aegis-Recon itself, please open a GitHub issue. Do not use this tool for unauthorized testing.
