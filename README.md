# Eight.ly Templates

<p align="center">
  <img width="200" alt="Eight.ly" src="https://raw.githubusercontent.com/smashingtags/eightly/main/wiki/docs/img/homelabarr-octopus-v3b.png" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/apps-3%2C368-blue?style=flat-square" alt="Apps" />
  <img src="https://img.shields.io/badge/groups-14-green?style=flat-square" alt="Groups" />
  <img src="https://img.shields.io/badge/subcategories-115-orange?style=flat-square" alt="Subcategories" />
</p>

Curated Docker Compose templates for the Eight.ly platform.

**Over 3,000 apps** across 14 groups and 115 subcategories, each with a `docker-compose.yml` and `metadata.json`.

## Structure

```
templates/
  {group}/                    # ai, media, tools, network, etc.
    {subcategory}/            # streaming, databases, dns, etc.
      {app-name}/
        docker-compose.yml    # Standard Docker Compose file
        metadata.json         # Name, description, icon, URLs, author
```

## Groups

| Group | Apps | Subcategories |
|-------|------|---------------|
| AI & Machine Learning | 116 | LLMs, Image Gen, Speech, Vision, Research, Tools |
| Media | 374 | Music, Photos, Books, Podcasts, Comics, Companions, Arr Tools |
| Video & TV | 175 | Streaming, PVR, Transcoding, Subtitles, Requests |
| Downloaders | 129 | Torrent, Usenet, Indexers, Download Managers |
| Network & Web | 410 | Web Servers, DNS, VPN, Messaging, File Transfer |
| Cloud & Storage | 110 | File Sync, Nextcloud, Object Storage, File Transfer |
| Backup & Recovery | 63 | Snapshot, Sync, Cloud Backup, Database, Disaster Recovery |
| Security & Identity | 108 | Auth/SSO, Passwords, Firewall, Scanning, Certs, VPN |
| Home Automation | 116 | Hubs, MQTT, Cameras, Energy, Voice, Sensors |
| Productivity | 527 | Office, Notes, Tasks, Email, Finance, Communication, Automation |
| Tools & System | 650 | System Admin, Databases, Dev Tools, Dashboards, Search |
| Game Servers | 270 | Minecraft, Survival, FPS, Strategy, Emulation, Management |
| Crypto & Blockchain | 39 | Mining, Nodes, Wallets, Trading |
| Other | 281 | Recipes, Inventory, 3D Printing, Maps, Health, Analytics |

## metadata.json

```json
{
  "name": "plex-rewind",
  "displayName": "Plex Rewind",
  "description": "Present Plex user statistics and habits in a beautiful and organized manner.",
  "projectUrl": "https://github.com/RaunoT/plex-rewind",
  "supportUrl": "https://github.com/RaunoT/plex-rewind/issues",
  "iconUrl": "https://raw.githubusercontent.com/...",
  "author": "grtgbln"
}
```

---

Built by [Imogen Labs AI](https://imogenlabs.ai) · © 2026
