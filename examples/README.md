# Gold Reference Templates

Fully-commented, production-ready Docker Compose templates. Every line explained. Copy, customize, deploy.

| Template | Category | Port | Description |
|----------|----------|------|-------------|
| [jellyfin.yml](jellyfin.yml) | Media Servers | 8096 | Free media server (Plex alternative) |
| [sonarr.yml](sonarr.yml) | Media Management | 8989 | TV series automation (Arr stack) |
| [nextcloud.yml](nextcloud.yml) | Cloud | 80 | Self-hosted cloud storage and office suite |
| [vaultwarden.yml](vaultwarden.yml) | Security | 80 | Bitwarden-compatible password manager |
| [uptime-kuma.yml](uptime-kuma.yml) | Monitoring | 3001 | Uptime monitoring with notifications |
| [ollama.yml](ollama.yml) | AI | 11434 | Local LLM inference server |
| [home-assistant.yml](home-assistant.yml) | Home Automation | 8123 | Smart home control hub |
| [gitea.yml](gitea.yml) | Tools | 3000 | Lightweight Git hosting |
| [pihole.yml](pihole.yml) | Networking | 80 | Network-wide DNS ad blocker |
| [grafana.yml](grafana.yml) | Monitoring | 3000 | Dashboards and observability |
| [immich.yml](immich.yml) | Media Management | 2283 | Self-hosted Google Photos alternative |
| [n8n.yml](n8n.yml) | Productivity | 5678 | Workflow automation (Zapier alternative) |

Each template includes Traefik labels, Authelia middleware, health checks, resource limits, and inline comments.
