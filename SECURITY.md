# Security Policy

auto2john runs third-party John the Ripper helper programs against local files. We take
security reports seriously and ask researchers to act in good faith.

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting:

<https://github.com/vulnquest58/auto2john/security/advisories/new>

If that is unavailable, contact the maintainer through the GitHub profile at
<https://github.com/vulnquest58> and request a private channel. Do not open a public issue
with exploit details, secrets, or customer data.

Include:

- affected version or commit,
- a minimal reproduction,
- the security impact and affected component,
- whether the issue requires local access, a crafted input, or a malicious configuration,
- any suggested fix or mitigation.

## Scope

In scope:

- command injection or argument injection,
- path traversal or unsafe output handling,
- symlink or overwrite protection bypass,
- binary planting or unsafe converter resolution,
- resource exhaustion from crafted inputs or converter output,
- secret exposure in logs, JSON output, or generated files,
- dependency vulnerabilities with a practical impact.

Out of scope:

- using auto2john against systems or data without authorization,
- weak passwords or hashes present in test fixtures,
- reports that require a compromised local account without a privilege boundary,
- social engineering or physical attacks,
- vulnerabilities in John the Ripper, Perl, libmagic, or other third-party components
  (report those upstream).

## Safe harbor

We will not pursue action against researchers who:

- make a good-faith effort to avoid privacy violations, data loss, and service disruption,
- use only test data or data they are authorized to access,
- give us reasonable time to investigate and remediate before disclosure,
- avoid exploiting a vulnerability beyond what is needed to demonstrate it.
