# HomelabARR Templates

Community app templates for [HomelabARR CE](https://github.com/smashingtags/homelabarr-ce) and the HomelabARR CLI.

**125 Docker Compose templates** across 13 categories — ready to deploy.

## Categories

| Category | Apps | Description |
|----------|------|-------------|
| ai | 14 | Ollama, Open WebUI, ComfyUI, Stable Diffusion, LocalAI, and more |
| backup | 3 | Duplicati, Restic, backup utilities |
| downloads | 8 | qBittorrent, SABnzbd, NZBGet, Transmission, and more |
| media-management | 12 | Sonarr, Radarr, Lidarr, Prowlarr, Bazarr, Kometa, and more |
| media-servers | 5 | Plex, Jellyfin, Emby, Navidrome, Tautulli |
| monitoring | 6 | Uptime Kuma, Grafana, Prometheus, Netdata, Speedtest Tracker |
| myapps | 0 | User-defined custom templates |
| self-hosted | 30+ | Vaultwarden, Home Assistant, Nextcloud, n8n, Gitea, and more |
| system | 10+ | Portainer, Watchtower, Dozzle, Traefik, Authelia |
| transcoding | 5 | Tdarr, Handbrake, Unmanic, MakeMKV |
| virtual-desktops | 10 | KasmWeb browsers and desktops (Chrome, Firefox, Steam, etc.) |

## Usage

### With HomelabARR CE (Web UI)

Mount this repo as the templates volume:

```yaml
# In your homelabarr.yml
services:
  backend:
    volumes:
      - ./homelabarr-templates:/app/apps:ro
```

Or set `CLI_BRIDGE_HOST_PATH` to point at this directory.

### With HomelabARR CLI

Clone into your HomelabARR install:

```bash
git clone https://github.com/smashingtags/homelabarr-templates.git /opt/homelabarr/apps
```

### Standalone

Each YAML is a standard Docker Compose file. Deploy directly:

```bash
docker compose -f ai/ollama.yml up -d
```

Templates use environment variables (`${DOMAIN}`, `${TZ}`, `${ID}`, etc.) — set them in your `.env` file or export before deploying.

## Template Structure

Each template follows the HomelabARR convention:

```yaml
---
services:
  app-name:
    hostname: "app-name"
    container_name: "app-name"
    image: "vendor/image:tag"
    environment:
      - "PGID=${ID}"
      - "PUID=${ID}"
      - "TZ=${TZ}"
    volumes:
      - "${APPFOLDER}/app-name:/config:rw"
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.app-rtr.rule=Host(`app.${DOMAIN}`)"
      # ... traefik config
```

## Contributing

1. Fork the repo
2. Add your template to the appropriate category directory
3. Follow the naming convention: `app-name.yml`
4. Ensure LSIO images are preferred when available
5. Submit a PR

## License

MIT
