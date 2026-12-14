# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| main branch (latest) | Yes |
| All other branches | No |

## Reporting a Vulnerability

If you find a security issue in a template (for example exposed credentials, insecure defaults or
privilege escalation), please report it privately:

1. **Do not open a public issue.**
2. Report it through GitHub: open this repository's **Security** tab and choose **Report a vulnerability**
   ([direct link](https://github.com/imogenlabs/eightly-templates/security/advisories/new)). The report
   stays private and reaches the maintainers directly.
3. If you can't use GitHub, email **security@eight.ly**.
4. Include the template folder, a description of the issue, and steps to reproduce if you have them.

We aim to acknowledge reports within 48 hours and publish a fix within 7 days.

## Scope

This repository holds Docker Compose templates. Security concerns include:

- **Hardcoded credentials** in templates (default passwords, API keys)
- **Privileged containers** without justification
- **Insecure volume mounts** (for example `/` or `/etc` read-write)
- **Host network mode** used unnecessarily
- **Images with known vulnerabilities** that a template holds back on an old tag
- **Missing security options** (for example `no-new-privileges` where the app allows it)

## Out of Scope

- Vulnerabilities in upstream Docker images themselves: report those to the image maintainer
- The HomelabARR CE application: report those at [homelabarr-ce](https://github.com/imogenlabs/homelabarr-ce/security)
- Eight.ly OS: report those to security@eight.ly and say it is Eight.ly OS

## Template Security Standards

- Use `${NAME}` settings for secrets, never hardcode them.
- Follow the tag upstream recommends so installs get current security fixes; do not hold an app on an
  old version.
- Prefer `read_only: true` and `security_opt: ["no-new-privileges:true"]` where the container supports them.
- Avoid `privileged: true` unless the app needs it (VPN, hardware access), and say why in a comment.
- Mount volumes with minimal permissions (`:ro` where write access is not needed).
