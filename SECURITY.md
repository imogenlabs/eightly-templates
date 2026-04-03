# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| main branch (latest) | Yes |
| All other branches | No |

## Reporting a Vulnerability

If you discover a security issue in a template (e.g., exposed credentials, insecure defaults, privilege escalation), please report it privately:

1. **Do not open a public issue.**
2. Email **security@homelabarr.com** or use [GitHub Security Advisories](https://github.com/smashingtags/homelabarr-templates/security/advisories/new).
3. Include the template file path, a description of the issue, and steps to reproduce if applicable.

We aim to acknowledge reports within 48 hours and publish a fix within 7 days.

## Scope

This repository contains Docker Compose YAML templates. Security concerns include:

- **Hardcoded credentials** in templates (default passwords, API keys)
- **Privileged containers** without justification
- **Insecure volume mounts** (e.g., mounting `/` or `/etc` read-write)
- **Host network mode** used unnecessarily
- **Outdated images** with known CVEs pinned to vulnerable tags
- **Missing security options** (e.g., `no-new-privileges` where appropriate)

## Out of Scope

- Vulnerabilities in upstream Docker images themselves — report those to the image maintainer
- The HomelabARR CE application — report those at [homelabarr-ce](https://github.com/smashingtags/homelabarr-ce/security)

## Template Security Standards

All templates in this repository should follow these guidelines:

- Use environment variables for secrets, never hardcode them
- Prefer `read_only: true` where the container supports it
- Use `security_opt: ["no-new-privileges:true"]` where possible
- Avoid `privileged: true` unless strictly required (e.g., VPN, hardware access)
- Pin images to specific versions rather than `latest` where stability matters
- Mount volumes with minimal permissions (`:ro` where write access isn't needed)
