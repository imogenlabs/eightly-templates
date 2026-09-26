# Contributing a Community App Template

Want your Docker app in the Eight.ly App Store? Submit a pull request **against `main`**,
the only branch that publishes to the App Store.

## If your template is already in here

Much of this catalog is generated from application metadata the self-hosting
community published. If your work is in it:

- **You are credited** in that app's `metadata.json` (`author`, `projectUrl`,
  `supportUrl`). If the credit is wrong, open an issue and we will fix it.
- **You can have it removed.** Open an issue asking for it and we will take it
  out. No argument, no delay, no justification needed.
- **You can correct it.** You know your app better than a generator does — a
  pull request from the original author is the best version of this catalog we
  can have.

See NOTICE for where the catalog comes from and what the licence does and does
not cover.

## What You Need

1. A public Docker image (Docker Hub, GHCR, or any public registry)
2. A Docker Compose YAML file following our format

## Steps

### 1. Fork this repo

### 2. Create your YAML file

Put it in the right category folder under `community/`:

| Category | What goes here |
|---|---|
| `ai/` | LLMs, vector databases, AI tooling |
| `backup/` | Backup and disaster recovery |
| `cloud/` | Cloud storage, sync, S3-compatible services |
| `crypto/` | Blockchain nodes, wallets, mining tools |
| `downloads/` | Torrent clients, Usenet, download managers |
| `drivers/` | GPU drivers, hardware passthrough utilities |
| `game-servers/` | Dedicated game servers and panels |
| `home-automation/` | Home Assistant, Zigbee, smart home |
| `media-management/` | Sonarr, Radarr, Lidarr, indexers |
| `media-servers/` | Plex, Jellyfin, Emby, streaming |
| `monitoring/` | Grafana, Prometheus, Uptime Kuma, dashboards |
| `myapps/` | User-defined custom app stacks |
| `networking/` | Reverse proxies, DNS, VPNs, firewalls |
| `other/` | Anything that doesn't fit elsewhere |
| `productivity/` | Wikis, note-taking, project management |
| `security/` | Auth, secrets management, vulnerability scanning |
| `self-hosted/` | General self-hosted web apps and services |
| `system/` | OS-level utilities, container management |
| `transcoding/` | Tdarr, Unmanic, media encoding |
| `virtual-desktops/` | Kasm, Guacamole, remote desktop |

Pick the closest category. If none fit, use `other/`.

### 3. Follow this template

```yaml
---
services:
  your-app-name:
    hostname: your-app-name
    container_name: your-app-name
    image: your-registry/your-image:latest
    restart: unless-stopped
    environment:
      - PGID=1000
      - PUID=1000
      - TZ=UTC
    ports:
      - "8080:8080/tcp"
    volumes:
      - ${APPFOLDER}/your-app-name/config:/config:rw
    networks:
      - proxy
networks:
  proxy:
    driver: bridge
    external: true
```

### Rules

- **File name** must match the service name: `your-app-name.yml`
- **Image** must be a public Docker image that anyone can pull
- **Ports** use the format `"hostPort:containerPort/protocol"`
- **Volumes** use `${APPFOLDER}/<app-name>/` as the host base path. Never write the
  appdata root out literally: `${APPFOLDER}` is the root the owner chose, and a
  literal path puts their data somewhere else when they move it
- **Always include** `PUID`, `PGID`, and `TZ` in environment
- **Always include** the `proxy` network (Eight.ly uses it for routing)
- **No hardcoded secrets** — use environment variables for passwords, API keys, etc.

### 4. Add your app to community-apps.json

Add an entry to `community-apps.json` in the repo root:

```json
{
  "name": "your-app-name",
  "displayName": "Your App Name",
  "category": "tools",
  "description": "One sentence describing what your app does.",
  "author": "your-github-username",
  "source": "community",
  "repository": "https://github.com/your-org/your-app",
  "gpu": false,
  "tags": ["relevant", "tags"]
}
```

### 5. If your app cannot start without a config file, say so

Docker creates a **directory** at a bind mount's host path when that path does
not exist. So a template that binds a config *file* hands the app a directory
where it expects a file, and the app crash-loops — and a template that binds an
empty config *directory* for an app that ships no defaults does the same thing by
another route. Neither failure is visible in the compose alone, so declare it in
`metadata.json`:

```json
{
  "name": "gatus",
  "displayName": "Gatus",
  "configFiles": [
    {
      "path": "/config/config.yaml",
      "seed": "seed/config.yaml",
      "reason": "gatus exits with \"configuration file not found\" and never starts",
      "docs": "https://github.com/TwiN/gatus"
    }
  ]
}
```

| Field | |
|---|---|
| `path` | **Required.** Container-side path of the file the app opens. Some bind mount in your compose must cover it — the file itself, or a directory above it. |
| `seed` | Optional. A default config you ship in the template, under `seed/`. It is copied to the host side of that bind before the container starts. |
| `reason` | **Required.** What the app does without the file, in the app's own words. It is quoted verbatim when the install refuses. |
| `docs` | Optional. Upstream documentation for writing the file. |

Ship a `seed` whenever a default exists that genuinely runs — the smallest file
the app *accepts*, not the smallest that parses. An existing file on the host is
never overwritten, so an operator's own config and a re-install both survive.

Leave `seed` out when only the operator can supply the file: cookie jars, API
credentials, licence keys, a boot ISO. The install then refuses and names the
file, which is honest, instead of deploying a container that cannot run.

And if the file is one the **app itself creates** — a database, a log, a
generated certificate — do not declare it at all. Bind its parent **directory**
instead and let the app create it:

```yaml
    volumes:
      - ${APPFOLDER}/your-app/data:/data          # good
    # - ${APPFOLDER}/your-app/app.db:/data/app.db  # becomes a directory
```

### 6. Test it

```bash
docker compose -f your-category/your-subcategory/your-app-name/docker-compose.yml config
python3 scripts/check-config-seeds.py
python3 scripts/audit-catalog.py --skip-lxc
```

If the compose prints valid YAML and both scripts exit 0, you're good. The audit
is a ratchet: it fails only if your template makes a defect type *worse* than
`scripts/catalog-audit-baseline.json` records.

### 7. Submit your PR

Title: `Add <app-name> to community/<category>`

We'll review and merge. Once merged, your app appears in every Eight.ly CE dashboard on the next refresh.

## Updating an Existing App

Same process — edit the YAML, update the `community-apps.json` entry if needed, submit a PR.

## Questions?

- [Discord](https://discord.gg/Pc7mXX786x)
- [GitHub Issues](https://github.com/imogenlabs/eightly-templates/issues)
