<p align="center">
  <img src="https://eight.ly/octopus-192.webp" alt="Eight.ly" width="120">
</p>

<h1 align="center">Eight.ly App Catalog</h1>

Thousands of self-hosted apps, each ready to run from a Docker Compose file. One folder per app holds
the compose file, a listing and an icon, so you can read exactly what an app will do before you
install it.

[Eight.ly OS](https://eight.ly) installs these with one click from its App Store: pick an app, answer
the few questions it asks, and it runs. You can also read any folder here and use the compose file on
your own Docker host.

## How it fits together

```mermaid
flowchart LR
    authors["App authors and maintainers"] --> folder["One folder per app<br/>docker-compose.yml<br/>metadata.json<br/>icon.webp"]
    folder --> catalog["This catalog"]
    catalog --> store["Eight.ly OS App Store<br/>one-click install"]
    catalog --> hl["HomelabARR CE<br/>built from catalog.lock"]
    you["You<br/>or any Docker host"] --> folder
```

Only `main` is published to Eight.ly boxes. Every change reaches it through a pull request.

## Use an app yourself

1. Find the app in its folder: `{group}/{subcategory}/{app-name}/`.
2. Open `docker-compose.yml`. Settings written as `${NAME}` are yours to fill in.
3. Run it with `docker compose up -d`.

Apps that keep content (media, downloads) expect it on one shared storage path, so your download
client and media tools see the same files. App settings and databases live in a separate app folder.
Both locations are variables you can point anywhere.

## Add or fix an app

Authors are welcome to submit and correct their own apps. [CONTRIBUTING.md](CONTRIBUTING.md) has the
steps, the folder layout and the rules every template follows.

## HomelabARR

[HomelabARR CE](https://github.com/imogenlabs/homelabarr-ce) is the free, open-source project that
feeds Eight.ly. It reads this catalog (pinned in `catalog.lock` and bumped weekly), so a fix merged
here reaches HomelabARR CE and Eight.ly OS alike.

## License

The license for Imogen Labs' work here is [Apache-2.0](LICENSE). It covers our own work only: the
template format, the way apps are generated, grouped and checked, and our curation.

It does not cover the apps. App names, icons, container images and much of each listing come from the
apps' authors and from the metadata published by Unraid Community Applications, each under its own
terms. [NOTICE](NOTICE) says where things come from and how to ask for a credit to be fixed or an app
to be removed.

Security reports: [SECURITY.md](SECURITY.md).

---

Built by [Imogen Labs](https://imogenlabs.ai)
