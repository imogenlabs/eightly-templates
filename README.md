<p align="center">
  <img src="https://eight.ly/octopus-192.webp" alt="Eight.ly" width="120">
</p>

<h1 align="center">Eight.ly Docker Templates</h1>

The apps in the Eight.ly App Store. Each app is one folder holding a Docker Compose file, its listing
and its icon. An owner picks an app, answers the few questions it asks, and Eight.ly runs it.

## How an app reaches a box

```mermaid
flowchart LR
    feeds["App feeds<br/>Unraid Community Apps,<br/>linuxserver, hotio"] --> import["Weekly import<br/>scripts/import.py"]
    import --> testbox["Test box<br/>installs each waiting app<br/>through the App Store screens"]
    hand["A fix or a new app<br/>written by hand"] --> pr
    testbox -- "page or port answered" --> pr["Pull request to main<br/>checks + CHANGELOG entry"]
    testbox -- "failed" --> held["Held back,<br/>with the reason"]
    pr --> main["main"]
    main --> publish["Publish to<br/>updates.eight.ly"]
    publish --> release["GitHub release<br/>catalog-YYYY.MM.DD"]
    publish --> boxes["Eight.ly boxes<br/>refresh their App Store"]
    main --> image["Install image<br/>built with the catalogue"]
```

Only `main` publishes. A green publish creates a release whose notes list every app added, changed,
hidden or removed, and [CHANGELOG.md](CHANGELOG.md) says why.

## Add or fix an app

1. Put three files in `{group}/{subcategory}/{app-name}/`:
   - `docker-compose.yml`, built from the app's own current upstream compose;
   - `metadata.json`, its name, description, links, author and publisher;
   - `icon.webp`, its icon.
2. Run the checks in `scripts/` that cover what you changed. CI runs all of them.
3. Prove it installs: start it on a test box running the current Eight.ly release, through the App Store.
4. Add a line to `CHANGELOG.md` under the next release's heading.
5. Open a pull request against `main`.

To hide an app from the store without breaking installs, set `"deprecated": true` in its metadata.json.
To move an app to another category, `git mv` its folder: nothing about an app lives anywhere else.

## More

- [How templates are written](docs/templates.md): folders, groups, metadata.json, storage paths
- [Releases and the changelog](docs/releases.md)
- [The importer and its test box](scripts/README.md)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

---

Built by [Imogen Labs](https://imogenlabs.ai)
