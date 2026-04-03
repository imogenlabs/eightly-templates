# Contributing a Community App Template

Want your Docker app in the HomelabARR Community App Store? Submit a pull request.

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
      - /opt/appdata/your-app-name/config:/config:rw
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
- **Volumes** use `/opt/appdata/<app-name>/` as the host base path
- **Always include** `PUID`, `PGID`, and `TZ` in environment
- **Always include** the `proxy` network (HomelabARR uses it for routing)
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

### 5. Test it

```bash
docker compose -f community/your-category/your-app-name.yml config
```

If that prints valid YAML with no errors, you're good.

### 6. Submit your PR

Title: `Add <app-name> to community/<category>`

We'll review and merge. Once merged, your app appears in every HomelabARR CE dashboard on the next refresh.

## Updating an Existing App

Same process — edit the YAML, update the `community-apps.json` entry if needed, submit a PR.

## Questions?

- [Discord](https://discord.gg/Pc7mXX786x)
- [GitHub Issues](https://github.com/smashingtags/homelabarr-templates/issues)
