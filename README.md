<p align="center">
  <img src="https://eight.ly/octopus-192.webp" alt="Eight.ly" width="120">
</p>

<h1 align="center">Eight.ly Templates</h1>

<p align="center">
  <img src="https://img.shields.io/badge/apps-3%2C247-blue?style=flat-square" alt="Apps" />
  <img src="https://img.shields.io/badge/groups-14-green?style=flat-square" alt="Groups" />
  <img src="https://img.shields.io/badge/subcategories-115-orange?style=flat-square" alt="Subcategories" />
</p>

Curated Docker Compose templates for the Eight.ly platform.

## Where catalogue changes go

App Store changes ship from `main`. Open pull requests against `main`; `dev`
does not publish to updates.eight.ly. CI flags catalogue differences between
the branches and pull requests aimed at a branch that does not publish.

**3,247 apps** across 14 groups and 113 subcategories. Everything an app needs lives in that app's own folder.

## Structure

```
templates/
  {group}/                    # ai, media, tools, network, etc.
    {subcategory}/            # streaming, databases, dns, etc.
      {app-name}/
        docker-compose.yml    # Standard Docker Compose file
        metadata.json         # Name, description, publisher, URLs, author
        icon.webp             # The app's icon, beside what it belongs to
```

**One folder per app, and nothing about an app lives anywhere else.** Icons
used to sit in a parallel `icons/` tree keyed by category path, with a central
`icons/index.json` mapping one to the other. Moving an app to a better category
then took the compose file and the metadata and left the picture behind: twelve
media servers rendered as blank tiles on `main` because of exactly that. Since
EOS-1708 a recategorisation is a single `git mv` and there is no index to keep
in step.

## Groups

| Group | Apps | Subcategories |
|-------|------|---------------|
| AI & Machine Learning | 108 | LLMs, Image Gen, Speech, Vision, Research, Tools |
| Media | 375 | Music, Photos, Books, Podcasts, Comics, Companions, Arr Tools |
| Video & TV | 182 | Streaming, PVR, Transcoding, Subtitles, Requests |
| Downloaders | 127 | Torrent, Usenet, Indexers, Download Managers |
| Network & Web | 402 | Web Servers, DNS, VPN, Messaging, File Transfer |
| Cloud & Storage | 95 | File Sync, Nextcloud, Object Storage, File Transfer |
| Backup & Recovery | 65 | Snapshot, Sync, Cloud Backup, Database, Disaster Recovery |
| Security & Identity | 100 | Auth/SSO, Passwords, Firewall, Scanning, Certs, VPN |
| Home Automation | 118 | Hubs, MQTT, Cameras, Energy, Voice, Sensors |
| Productivity | 493 | Office, Notes, Tasks, Email, Finance, Communication, Automation |
| Tools & System | 621 | System Admin, Databases, Dev Tools, Dashboards, Search |
| Game Servers | 269 | Minecraft, Survival, FPS, Strategy, Emulation, Management |
| Crypto & Blockchain | 31 | Mining, Nodes, Wallets, Trading |
| Other | 261 | Recipes, Inventory, 3D Printing, Maps, Health, Analytics |

## Media-chain storage layout (EOS-1301)

Every template in the media chain — download clients, the *arrs, and the tools
between them — carries a single union-backed content mount:

```yaml
services:
  app:
    volumes:
      - unionfs_data:/data
volumes:
  unionfs_data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ${POOL_ROOT:-/mnt}/data
```

`POOL_ROOT` resolves to the storage array's union mount, and Eight.ly OS seeds
the [TRaSH-Guides layout](https://trash-guides.info/File-and-Folder-Structure/)
there when the array is created: `data/{torrents,usenet/{complete,incomplete},media/{movies,tv,music}}`.
Because every container in the chain sees the same filesystem at the same
`/data` path, imports are hardlinks instead of copies, moves are atomic, and
downloads land on the array instead of the OS disk. App *state* (`/config`,
databases, session files) stays on appdata — never the other way around.

`scripts/check-media-chain-mounts.py` enforces this in CI: a media or
downloader template that binds appdata (or any boot-disk path) at a content
path fails the build.

Containers deployed from older versions of these templates keep the mounts
they were created with — nothing rewrites an existing deployment or its
in-app paths. To adopt the shared layout, redeploy the app from the App Store
and move its content onto the array deliberately.

## metadata.json

```json
{
  "name": "plex-rewind",
  "displayName": "Plex Rewind",
  "description": "Present Plex user statistics and habits in a beautiful and organized manner.",
  "projectUrl": "https://github.com/RaunoT/plex-rewind",
  "supportUrl": "https://github.com/RaunoT/plex-rewind/issues",
  "iconUrl": "https://raw.githubusercontent.com/...",
  "iconSource": "https://raw.githubusercontent.com/...",
  "iconSha256": "2947e259...",
  "author": "grtgbln",
  "publisher": "linuxserver"
}
```

`author` is who wrote the template. `publisher` is who builds the image, and
they are usually not the same person — 3,241 entries carry it, derived from the
image registry. `iconUrl` is the upstream address the icon came from, kept as
provenance; `iconSource` and `iconSha256` describe the copy actually shipped in
`icon.webp`, which is what the product loads. Nothing is hotlinked at runtime.

Leave `author` absent when the template repository is unknown, even when the
image publisher is known. A publisher is never a stand-in for an author: the
importer records `publisher` from the image namespace and never copies it
into `author`.

---

Built by [Imogen Labs AI](https://imogenlabs.ai) · © 2026

## Releases in Jira

Whoever cuts a release records it in Jira with `keen release sync --repo-path . --project TMPL --tag <tag> --head origin/main` (EOS-2718).
