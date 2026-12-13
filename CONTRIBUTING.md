# Contributing an app

You can add an app, fix one, or correct a listing you wrote. Open a pull request against `main`, the
only branch that is published to Eight.ly boxes. Small fixes are as welcome as new apps.

## If your template is already here

Much of this catalogue comes from metadata the self-hosting community published (see [NOTICE](NOTICE)).

- You are credited in the app's `metadata.json`. If the credit is wrong, open an issue.
- You can have your template removed. Open an issue; no reason needed.
- You can correct it. A pull request from the original author is the best version of the listing.

## One folder per app

```
{group}/{subcategory}/{app-name}/
  docker-compose.yml    the app and every service it needs
  metadata.json         its listing
  icon.webp             its icon
  seed/                 optional: starter config files the app needs on first start
```

Pick the closest existing group and subcategory (for example `media/streaming/`); use `other/` if
nothing fits. Nothing about an app lives outside its folder. To move an app, move the whole folder.
Never rename a folder that already exists: its name is the app's identity on every box that installed it.

`metadata.json` carries `name`, `displayName`, `description`, `projectUrl`, `supportUrl`, `iconUrl`
(where the icon came from), `author` (who wrote the template; leave it out if you do not know) and
`publisher` (who builds the image). These are two different people; never copy one into the other.
Ship the icon as `icon.webp` rather than linking to it.

## Rules for the compose file

- Build it from the app's own current upstream compose file and settings example, and keep its tag
  (`latest`, `alpine`, a rolling major). **Do not pin an old version to make something work.** If a new
  release wants a different mount, setting or companion service, change the template to give it that.
- The app brings every database, cache or broker it needs, private to the app. Do not point at a
  database you do not ship.
- **State on appdata, content on the array.** Config and databases go under `${APPFOLDER}/<app-name>/`.
  Media and downloads go on the shared storage array, never in appdata.
- **Media and downloader apps** (download clients, the *arr apps, the tools between them) mount one
  shared content volume at `/data` and keep `/config` on appdata, so imports are hardlinks and moves
  are instant:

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
- **No secrets in the file.** Write a password or key as `${NAME}`. The installer asks the owner for it
  or, when the name says the app owns it, generates one per install.
- Health checks call `127.0.0.1` with a program the image contains.
- If the app needs elevated access (host network, the Docker socket, privileged mode, extra
  capabilities), ask for only what it needs and say why in a comment. Eight.ly shows the request to
  the owner at install.
- If the app cannot start without a config file, declare it in `metadata.json` under `configFiles`
  (`path`, `reason`, and a `seed` file when a default genuinely works). Bind a directory, not a single
  file the app creates itself: Docker makes a missing bind target a folder.

## How a pull request is checked

1. A fork pull request gets a quick check on GitHub's own runners: the compose file against the
   template schema, and the folder shape.
2. A maintainer then reads it. The full audit (image reachability, storage paths, health checks and
   the rest) runs after that.
3. For a new app, we install it on a test box before it merges. If you can say how you ran it, it helps.

You can check the compose file yourself:

```bash
docker compose -f {group}/{subcategory}/{app-name}/docker-compose.yml config
```

Title your pull request `Add <app-name>` or `Fix <app-name>: <what>`.

## Questions

- [Discord](https://discord.gg/Pc7mXX786x)
- [GitHub issues](https://github.com/imogenlabs/eightly-templates/issues)
- Security problems: [SECURITY.md](SECURITY.md), not a public issue.
