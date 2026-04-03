# HomelabARR Templates
<p align="center">
  <img width="200" alt="homelabarr-octopus-v2b-transparent" src="https://github.com/user-attachments/assets/e9536780-6a43-46ad-8d31-0f3a231ad543" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/templates-6%2C133-blue?style=flat-square" alt="Templates" />
  <img src="https://img.shields.io/badge/unique_apps-3%2C476-green?style=flat-square" alt="Unique Apps" />
  <img src="https://img.shields.io/badge/gold_tier-4%2C325-gold?style=flat-square" alt="Gold Tier" />
  <img src="https://img.shields.io/badge/health_checks-4%2C449-brightgreen?style=flat-square" alt="Health Checks" />
  <img src="https://img.shields.io/badge/traefik_ready-4%2C585-purple?style=flat-square" alt="Traefik Ready" />
  <img src="https://img.shields.io/badge/categories-20-orange?style=flat-square" alt="Categories" />
</p>

The world's largest open collection of deployable Docker Compose templates for self-hosted applications.

**3,400+ unique self-hosted apps** across 20 categories, backed by **6,100+ deployable Docker Compose YAMLs** (curated templates with Traefik/SSL support + community templates). Every template is a standard Docker Compose file that works anywhere Docker runs.

> For comparison: Umbrel has 301 apps. Runtipi has 273. All CasaOS stores combined have ~617. We have 3,400+.

## Quick Start

Deploy any app in one command:

```bash
docker compose -f ai/ollama.yml up -d
```

Or use the [HomelabARR CE](https://github.com/smashingtags/homelabarr-ce) web dashboard to browse, search, and deploy with a single click.

## Quality Tiers

Every template is assigned a quality tier based on its deployment readiness:

| Tier | Criteria | Deploy Modes |
|------|----------|--------------|
| **Gold** | Traefik labels + health check | Standard, Traefik, Authelia |
| **Silver** | Traefik labels only | Standard, Traefik, Authelia (no health monitoring) |
| **Bronze** | Basic template | Standard only |

See [STATS.md](STATS.md) for detailed catalog statistics. See [examples/](examples/) for fully-commented gold reference templates.

## Categories

### Curated Templates (2,617)

Hand-maintained templates with Traefik labels, health checks, and tested configurations.

| Category | Apps | Highlights |
|----------|------|------------|
| **AI** | 109 | Ollama, Open WebUI, ComfyUI, Stable Diffusion, LocalAI, Whisper |
| **Backup** | 120 | Duplicati, Restic, Borg, Kopia, Backrest |
| **Cloud** | 132 | Nextcloud, Seafile, Syncthing, FileBrowser, ownCloud |
| **Crypto** | 101 | Mining and blockchain node containers |
| **Downloads** | 176 | qBittorrent, SABnzbd, NZBGet, Deluge, Transmission, Prowlarr |
| **Game Servers** | 257 | Minecraft, Valheim, Satisfactory, Palworld, ARK, Terraria |
| **Home Automation** | 147 | Home Assistant, Node-RED, Zigbee2MQTT, Frigate, ESPHome |
| **Media Management** | 73 | Sonarr, Radarr, Lidarr, Bazarr, Prowlarr, Kometa, Overseerr |
| **Media Servers** | 168 | Plex, Jellyfin, Emby, Navidrome, Tautulli, Audiobookshelf |
| **Monitoring** | 67 | Grafana, Prometheus, Uptime Kuma, Netdata, Speedtest Tracker |
| **Networking** | 157 | Pi-hole, AdGuard, WireGuard, Tailscale, Traefik, Nginx, Caddy |
| **Productivity** | 396 | Paperless, BookStack, Mealie, Wiki.js, n8n, Vikunja |
| **Security** | 99 | Vaultwarden, Authelia, CrowdSec, Fail2ban, authentik |
| **Tools** | 12 | Portainer, Watchtower, Dozzle, Code Server |
| **Virtual Desktops** | 10 | Kasm Workspaces — Firefox, Chrome, Steam, Tor Browser |

Plus: **Drivers** (6), **Self-Hosted** (34), **Transcoding** (6), **My Apps** (user-defined).

### Community Apps (3,500+)

Auto-generated templates sourced from the self-hosted ecosystem. Organized under `community/<category>/`.

| Category | Apps | | Category | Apps |
|----------|------|-|----------|------|
| AI | 122 | | Monitoring | 95 |
| Backup | 142 | | Networking | 179 |
| Cloud | 170 | | Productivity | 551 |
| Crypto | 102 | | Security | 135 |
| Downloads | 200 | | Self-Hosted | 25 |
| Game Servers | 264 | | Tools | 443 |
| Home Automation | 155 | | Virtual Desktops | 1 |
| Media Management | 75 | | Other | 739 |
| Media Servers | 192 | | |  |

## Usage

### With HomelabARR CE (recommended)

Mount this repo as the templates volume in your `homelabarr.yml`:

```yaml
services:
  backend:
    volumes:
      - ./homelabarr-templates:/app/templates:ro
    environment:
      - TEMPLATES_PATH=/app/templates
```

The web dashboard gives you search, category filtering, one-click deploy, and Traefik/Authelia integration across all 6,100+ apps.

### Standalone

Every YAML is a standard Docker Compose file. Set your environment variables and deploy:

```bash
# Set your env
export TZ=America/New_York
export APPFOLDER=/opt/appdata
export DOMAIN=yourdomain.com
export PUID=1000
export PGID=1000

# Deploy
docker compose -f media-servers/jellyfin.yml up -d
docker compose -f community/productivity/bookstack.yml up -d
```

### With Portainer / Other Tools

Clone the repo and point your stack manager at any YAML:

```bash
git clone https://github.com/smashingtags/homelabarr-templates.git
```

## Template Format

```yaml
version: "3"
services:
  app-name:
    image: vendor/image:tag
    container_name: app-name
    restart: unless-stopped
    environment:
      - PUID=${PUID}
      - PGID=${PGID}
      - TZ=${TZ}
    volumes:
      - ${APPFOLDER}/app-name:/config
    ports:
      - 8080:8080
```

Curated templates also include Traefik labels for reverse proxy and SSL.

## Contributing

We accept new templates via PR. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repo
2. Add your template to the appropriate category directory
3. Follow the naming convention: `app-name.yml`
4. Use LinuxServer.io images when available
5. Submit a PR

## Data Sources

- **Curated templates**: Maintained by the HomelabARR community
- **Community apps**: Originally seeded from [Unraid Community Applications](https://github.com/Squidly271/AppFeed) and [selfh.st/apps](https://selfh.st/apps/), now maintained independently

Docker images are provided by their respective authors. HomelabARR is not affiliated with or endorsed by Lime Technology (Unraid), selfh.st, or any image maintainer.

## Links

- [HomelabARR](https://homelabarr.com) — Deploy and manage self-hosted apps
- [HomelabARR CE](https://github.com/smashingtags/homelabarr-ce) — The web dashboard that powers this catalog
- [Imogen Labs](https://imogenlabs.com) — The team behind HomelabARR
- [MJ Ashley](https://mjashley.com) — Blog, guides, and homelab content
- [Discord](https://discord.gg/homelabarr) — Community support and discussion
- [Docker Hub](https://hub.docker.com/u/smashingtags) — Official container images

## License

MIT
