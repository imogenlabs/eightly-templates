#!/usr/bin/env python3
"""Unraid Community Apps database importer.

Downloads the CA feed from GitHub and imports it into a local SQLite database.
Supports incremental updates, forced re-imports, and change logging.
"""

import argparse
import json
import logging
import os
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE_URL = "https://raw.githubusercontent.com/Squidly271/AppFeed/master"
DATA_DIR = Path(__file__).parent / "data"
DB_PATH = DATA_DIR / "unraid-ca.db"
STATE_FILE = DATA_DIR / "import-state.json"

FEED_FILES = {
    "applicationFeed.json": f"{BASE_URL}/applicationFeed.json",
    "repositoryList.json": f"{BASE_URL}/repositoryList.json",
    "repoInfo.json": f"{BASE_URL}/repoInfo.json",
    "containerStats.json": f"{BASE_URL}/containerStats.json",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("unraid-ca-import")

SCHEMA = """
CREATE TABLE IF NOT EXISTS repositories (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    url             TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    profile_url     TEXT,
    bio             TEXT,
    icon_url        TEXT,
    donate_link     TEXT,
    donate_text     TEXT,
    created_at      TEXT DEFAULT (datetime('now')),
    updated_at      TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS apps (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    repository_id   INTEGER REFERENCES repositories(id),
    repo_name       TEXT,
    docker_image    TEXT,
    registry_url    TEXT,
    network_mode    TEXT,
    privileged      INTEGER DEFAULT 0,
    shell           TEXT,
    support_url     TEXT,
    project_url     TEXT,
    overview        TEXT,
    web_ui_pattern  TEXT,
    template_url    TEXT,
    icon_url        TEXT,
    screenshot_url  TEXT,
    donate_link     TEXT,
    donate_text     TEXT,
    license         TEXT,
    maintainer      TEXT,
    extra_params    TEXT,
    requires        TEXT,
    extra_search    TEXT,
    is_beta         INTEGER DEFAULT 0,
    is_official     INTEGER DEFAULT 0,
    is_plugin       INTEGER DEFAULT 0,
    plugin_url      TEXT,
    plugin_author   TEXT,
    plugin_version  TEXT,
    min_version     TEXT,
    max_version     TEXT,
    is_blacklisted  INTEGER DEFAULT 0,
    blacklist_reason TEXT,
    is_deprecated   INTEGER DEFAULT 0,
    deprecation_msg TEXT,
    downloads       INTEGER,
    stars           INTEGER,
    trending_score  REAL,
    top_performing  REAL,
    top_trending    REAL,
    first_seen      INTEGER,
    last_update_scan INTEGER,
    feed_key        TEXT UNIQUE,
    created_at      TEXT DEFAULT (datetime('now')),
    updated_at      TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS app_categories (
    app_id      INTEGER REFERENCES apps(id) ON DELETE CASCADE,
    category    TEXT NOT NULL,
    PRIMARY KEY (app_id, category)
);

CREATE TABLE IF NOT EXISTS app_configs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    app_id      INTEGER REFERENCES apps(id) ON DELETE CASCADE,
    name        TEXT,
    target      TEXT,
    default_val TEXT,
    mode        TEXT,
    description TEXT,
    type        TEXT,
    display     TEXT,
    required    INTEGER DEFAULT 0,
    mask        INTEGER DEFAULT 0,
    value       TEXT
);

CREATE TABLE IF NOT EXISTS container_stats (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    docker_image    TEXT NOT NULL UNIQUE,
    downloads       INTEGER,
    stars           INTEGER,
    trending_score  REAL,
    last_updated    INTEGER
);

CREATE TABLE IF NOT EXISTS container_trends (
    container_stats_id INTEGER REFERENCES container_stats(id) ON DELETE CASCADE,
    trend_date         INTEGER,
    trend_score        REAL,
    download_count     INTEGER,
    PRIMARY KEY (container_stats_id, trend_date)
);

CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,
    description TEXT,
    parent_code TEXT
);

CREATE INDEX IF NOT EXISTS idx_apps_name ON apps(name);
CREATE INDEX IF NOT EXISTS idx_apps_docker_image ON apps(docker_image);
CREATE INDEX IF NOT EXISTS idx_apps_repo ON apps(repository_id);
CREATE INDEX IF NOT EXISTS idx_apps_feed_key ON apps(feed_key);
CREATE INDEX IF NOT EXISTS idx_app_categories_cat ON app_categories(category);
CREATE INDEX IF NOT EXISTS idx_app_configs_app ON app_configs(app_id);
CREATE INDEX IF NOT EXISTS idx_container_stats_image ON container_stats(docker_image);

CREATE VIRTUAL TABLE IF NOT EXISTS apps_fts USING fts5(
    name, overview, extra_search, repo_name,
    content='apps',
    content_rowid='id'
);

CREATE TRIGGER IF NOT EXISTS apps_ai AFTER INSERT ON apps BEGIN
    INSERT INTO apps_fts(rowid, name, overview, extra_search, repo_name)
    VALUES (new.id, new.name, new.overview, new.extra_search, new.repo_name);
END;

CREATE TRIGGER IF NOT EXISTS apps_ad AFTER DELETE ON apps BEGIN
    INSERT INTO apps_fts(apps_fts, rowid, name, overview, extra_search, repo_name)
    VALUES ('delete', old.id, old.name, old.overview, old.extra_search, old.repo_name);
END;

CREATE TRIGGER IF NOT EXISTS apps_au AFTER UPDATE ON apps BEGIN
    INSERT INTO apps_fts(apps_fts, rowid, name, overview, extra_search, repo_name)
    VALUES ('delete', old.id, old.name, old.overview, old.extra_search, old.repo_name);
    INSERT INTO apps_fts(rowid, name, overview, extra_search, repo_name)
    VALUES (new.id, new.name, new.overview, new.extra_search, new.repo_name);
END;
"""


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))


def download_file(name, url):
    log.info(f"Downloading {name}...")
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    return resp.json()


def make_feed_key(app):
    """Create a stable unique key for an app entry."""
    name = app.get("Name", "")
    repo = app.get("Repository", "") or app.get("PluginURL", "") or ""
    template = app.get("TemplateURL", "") or ""
    return f"{name}|{repo}|{template}"


def bool_val(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, str):
        return 1 if v.lower() in ("true", "1", "yes") else 0
    return int(bool(v)) if v is not None else 0


def _to_str(val):
    """Coerce any value to a string suitable for a TEXT column."""
    if val is None:
        return None
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        return "|".join(str(v) for v in val if v)
    if isinstance(val, dict):
        return json.dumps(val)
    return str(val)


def init_db(conn):
    conn.executescript(SCHEMA)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")


def import_categories(conn, cat_list):
    log.info(f"Importing {len(cat_list)} categories...")
    for cat in cat_list:
        code = cat.get("Cat", "").rstrip(":")
        if not code:
            continue
        conn.execute(
            """INSERT INTO categories (code, description, parent_code)
               VALUES (?, ?, ?)
               ON CONFLICT(code) DO UPDATE SET
                 description=excluded.description,
                 parent_code=excluded.parent_code""",
            (code, cat.get("Des", ""), cat.get("parentCat")),
        )


def import_repositories(conn, repo_list):
    log.info(f"Importing {len(repo_list)} repositories...")
    for repo in repo_list:
        url = repo.get("url", "")
        if not url:
            continue
        conn.execute(
            """INSERT INTO repositories (url, title, profile_url, bio, icon_url, donate_link, donate_text)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(url) DO UPDATE SET
                 title=excluded.title, profile_url=excluded.profile_url,
                 bio=excluded.bio, icon_url=excluded.icon_url,
                 donate_link=excluded.donate_link, donate_text=excluded.donate_text,
                 updated_at=datetime('now')""",
            (
                url,
                repo.get("title", "Unknown"),
                repo.get("profile"),
                repo.get("bio"),
                repo.get("icon"),
                repo.get("DonateLink"),
                repo.get("DonateText"),
            ),
        )


def import_repo_info(conn, repo_info):
    log.info(f"Importing stats for {len(repo_info)} containers...")
    for image, info in repo_info.items():
        conn.execute(
            """INSERT INTO container_stats (docker_image, downloads, stars, trending_score, last_updated)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(docker_image) DO UPDATE SET
                 downloads=excluded.downloads, stars=excluded.stars,
                 trending_score=excluded.trending_score, last_updated=excluded.last_updated""",
            (
                image,
                info.get("Downloads"),
                info.get("Stars"),
                info.get("trending"),
                info.get("Time"),
            ),
        )
        # Import trend data
        stats_id = conn.execute(
            "SELECT id FROM container_stats WHERE docker_image=?", (image,)
        ).fetchone()[0]

        trends = info.get("trends") or []
        dates = info.get("trendsDate") or []
        downloads = info.get("downloadtrend") or []

        for i, date in enumerate(dates):
            score = trends[i] if i < len(trends) else None
            dl = downloads[i] if i < len(downloads) else None
            conn.execute(
                """INSERT INTO container_trends (container_stats_id, trend_date, trend_score, download_count)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(container_stats_id, trend_date) DO UPDATE SET
                     trend_score=excluded.trend_score, download_count=excluded.download_count""",
                (stats_id, date, score, dl),
            )


def import_apps(conn, feed_data):
    applist = feed_data.get("applist", [])
    blacklisted = feed_data.get("blacklisted", {})
    deprecated = feed_data.get("deprecated", {})

    # Build repo URL -> id lookup from feed's repositories section
    repo_name_to_id = {}
    for row in conn.execute("SELECT id, title FROM repositories"):
        repo_name_to_id[row[1]] = row[0]

    existing_keys = {
        row[0]: row[1]
        for row in conn.execute("SELECT feed_key, id FROM apps WHERE feed_key IS NOT NULL")
    }

    new_count = 0
    updated_count = 0
    seen_keys = set()

    log.info(f"Importing {len(applist)} apps...")

    for idx, app in enumerate(applist):
        feed_key = make_feed_key(app)
        if not feed_key.replace("|", ""):
            # Skip completely empty entries
            continue
        if feed_key in seen_keys:
            # Duplicate in feed — keep the first occurrence
            continue
        seen_keys.add(feed_key)

        docker_image = app.get("Repository", "")
        bl_reason = blacklisted.get(docker_image)
        dep_msg = deprecated.get(docker_image)

        # Also check plugin URLs for blacklist/deprecation
        plugin_url = app.get("PluginURL", "")
        if not bl_reason and plugin_url:
            bl_reason = blacklisted.get(plugin_url)
        if not dep_msg and plugin_url:
            dep_msg = deprecated.get(plugin_url)

        # Check in-app blacklist/deprecation fields
        if not bl_reason and (app.get("Blacklist") or app.get("CABlacklist")):
            bl_reason = _to_str(app.get("Blacklist") or app.get("CABlacklist"))
        if not dep_msg and app.get("Deprecated"):
            dep_msg = _to_str(app.get("Deprecated"))

        license_val = app.get("License") or app.get("Licence") or app.get("license") or ""
        repo_name = app.get("Repo", "")
        repo_id = repo_name_to_id.get(repo_name)

        values = (
            _to_str(app.get("Name", "")),
            repo_id,
            repo_name,
            docker_image,
            _to_str(app.get("Registry")),
            _to_str(app.get("Network")),
            bool_val(app.get("Privileged")),
            _to_str(app.get("Shell")),
            _to_str(app.get("Support")),
            _to_str(app.get("Project")),
            _to_str(app.get("Overview")),
            _to_str(app.get("WebUI")),
            _to_str(app.get("TemplateURL")),
            _to_str(app.get("Icon")),
            _to_str(app.get("Screenshot") or app.get("Screenshots")),
            _to_str(app.get("DonateLink")),
            _to_str(app.get("DonateText")),
            _to_str(license_val),
            _to_str(app.get("Maintainer")),
            _to_str(app.get("ExtraParams")),
            _to_str(app.get("Requires")),
            _to_str(app.get("ExtraSearchTerms")),
            bool_val(app.get("Beta")),
            bool_val(app.get("Official")),
            bool_val(app.get("Plugin")),
            _to_str(plugin_url),
            _to_str(app.get("PluginAuthor")),
            _to_str(app.get("pluginVersion")),
            _to_str(app.get("MinVer")),
            _to_str(app.get("MaxVer") or app.get("DeprecatedMaxVer")),
            1 if bl_reason else 0,
            bl_reason,
            1 if dep_msg else 0,
            dep_msg,
            app.get("downloads"),
            app.get("stars"),
            app.get("trending"),
            app.get("topPerforming"),
            app.get("topTrending"),
            app.get("FirstSeen"),
            app.get("LastUpdateScan"),
            feed_key,
        )

        if feed_key in existing_keys:
            app_id = existing_keys[feed_key]
            conn.execute(
                """UPDATE apps SET
                    name=?, repository_id=?, repo_name=?, docker_image=?,
                    registry_url=?, network_mode=?, privileged=?, shell=?,
                    support_url=?, project_url=?, overview=?, web_ui_pattern=?,
                    template_url=?, icon_url=?, screenshot_url=?, donate_link=?,
                    donate_text=?, license=?, maintainer=?, extra_params=?,
                    requires=?, extra_search=?, is_beta=?, is_official=?,
                    is_plugin=?, plugin_url=?, plugin_author=?, plugin_version=?,
                    min_version=?, max_version=?, is_blacklisted=?, blacklist_reason=?,
                    is_deprecated=?, deprecation_msg=?, downloads=?, stars=?,
                    trending_score=?, top_performing=?, top_trending=?,
                    first_seen=?, last_update_scan=?, feed_key=?,
                    updated_at=datetime('now')
                WHERE id=?""",
                values + (app_id,),
            )
            updated_count += 1
        else:
            cursor = conn.execute(
                """INSERT INTO apps (
                    name, repository_id, repo_name, docker_image,
                    registry_url, network_mode, privileged, shell,
                    support_url, project_url, overview, web_ui_pattern,
                    template_url, icon_url, screenshot_url, donate_link,
                    donate_text, license, maintainer, extra_params,
                    requires, extra_search, is_beta, is_official,
                    is_plugin, plugin_url, plugin_author, plugin_version,
                    min_version, max_version, is_blacklisted, blacklist_reason,
                    is_deprecated, deprecation_msg, downloads, stars,
                    trending_score, top_performing, top_trending,
                    first_seen, last_update_scan, feed_key
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                values,
            )
            app_id = cursor.lastrowid
            new_count += 1

        # Categories
        conn.execute("DELETE FROM app_categories WHERE app_id=?", (app_id,))
        for cat in app.get("CategoryList", []):
            if cat:
                conn.execute(
                    "INSERT OR IGNORE INTO app_categories (app_id, category) VALUES (?, ?)",
                    (app_id, cat),
                )

        # Configs
        conn.execute("DELETE FROM app_configs WHERE app_id=?", (app_id,))
        raw_config = app.get("Config", [])
        if isinstance(raw_config, dict):
            raw_config = [raw_config]
        elif not isinstance(raw_config, list):
            raw_config = []
        for cfg in raw_config:
            if not isinstance(cfg, dict):
                continue
            attrs = cfg.get("@attributes", cfg)
            conn.execute(
                """INSERT INTO app_configs (app_id, name, target, default_val, mode, description, type, display, required, mask, value)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    app_id,
                    attrs.get("Name"),
                    attrs.get("Target"),
                    attrs.get("Default"),
                    attrs.get("Mode"),
                    attrs.get("Description"),
                    attrs.get("Type"),
                    attrs.get("Display"),
                    bool_val(attrs.get("Required")),
                    bool_val(attrs.get("Mask")),
                    cfg.get("value") if isinstance(cfg, dict) and "@attributes" in cfg else attrs.get("value"),
                ),
            )

    # Mark removed apps
    removed_keys = set(existing_keys.keys()) - seen_keys
    removed_count = len(removed_keys)
    if removed_keys:
        for key in removed_keys:
            conn.execute(
                "UPDATE apps SET is_blacklisted=1, blacklist_reason='Removed from feed', updated_at=datetime('now') WHERE feed_key=?",
                (key,),
            )

    return new_count, updated_count, removed_count


def print_stats(conn):
    print("\n" + "=" * 60)
    print("DATABASE STATISTICS")
    print("=" * 60)

    tables = [
        ("repositories", "Repositories"),
        ("apps", "Apps"),
        ("app_categories", "App-Category mappings"),
        ("app_configs", "App config entries"),
        ("container_stats", "Container stats"),
        ("container_trends", "Container trend points"),
        ("categories", "Categories"),
    ]
    for table, label in tables:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {label:.<40} {count:>8,}")

    print()

    # App type breakdown
    docker = conn.execute("SELECT COUNT(*) FROM apps WHERE is_plugin=0").fetchone()[0]
    plugins = conn.execute("SELECT COUNT(*) FROM apps WHERE is_plugin=1").fetchone()[0]
    print(f"  Docker containers ................ {docker:>8,}")
    print(f"  Plugins .......................... {plugins:>8,}")

    # Status
    bl = conn.execute("SELECT COUNT(*) FROM apps WHERE is_blacklisted=1").fetchone()[0]
    dep = conn.execute("SELECT COUNT(*) FROM apps WHERE is_deprecated=1").fetchone()[0]
    beta = conn.execute("SELECT COUNT(*) FROM apps WHERE is_beta=1").fetchone()[0]
    official = conn.execute("SELECT COUNT(*) FROM apps WHERE is_official=1").fetchone()[0]
    print(f"  Blacklisted ...................... {bl:>8,}")
    print(f"  Deprecated ....................... {dep:>8,}")
    print(f"  Beta ............................. {beta:>8,}")
    print(f"  Official ......................... {official:>8,}")

    # Top downloads
    print("\n  Top 10 by downloads:")
    for row in conn.execute(
        "SELECT name, downloads FROM apps WHERE downloads IS NOT NULL ORDER BY downloads DESC LIMIT 10"
    ):
        print(f"    {row[0]:.<40} {row[1]:>12,}")

    # DB file size
    if DB_PATH.exists():
        size_mb = DB_PATH.stat().st_size / (1024 * 1024)
        print(f"\n  Database size: {size_mb:.1f} MB")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Import Unraid CA feed into SQLite")
    parser.add_argument("--force", action="store_true", help="Force re-download even if feed hasn't changed")
    parser.add_argument("--stats", action="store_true", help="Print database statistics after import")
    parser.add_argument("--local", type=str, help="Use local data directory instead of downloading")
    parser.add_argument("--db", type=str, help="Override database path")
    args = parser.parse_args()

    global DB_PATH
    if args.db:
        DB_PATH = Path(args.db)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    if args.local:
        local_dir = Path(args.local)
        log.info(f"Loading from local directory: {local_dir}")
        data = {}
        for name in FEED_FILES:
            path = local_dir / name
            if path.exists():
                log.info(f"  Loading {name}...")
                data[name] = json.loads(path.read_text())
            else:
                log.warning(f"  {name} not found, skipping")
    else:
        state = load_state()
        last_ts = state.get("last_updated_timestamp", 0)

        # Check if feed has been updated
        if not args.force:
            log.info("Checking feed timestamp...")
            try:
                resp = requests.get(f"{BASE_URL}/applicationFeed.json", timeout=120, stream=True)
                resp.raise_for_status()
                # We have to download the whole thing anyway to parse it
                feed_data = resp.json()
                current_ts = feed_data.get("last_updated_timestamp", 0)
                if current_ts <= last_ts:
                    log.info(f"Feed unchanged (timestamp {current_ts}, last imported {last_ts}). Use --force to reimport.")
                    if args.stats:
                        conn = sqlite3.connect(str(DB_PATH))
                        print_stats(conn)
                        conn.close()
                    return 0
                data = {"applicationFeed.json": feed_data}
            except Exception as e:
                log.error(f"Failed to download feed: {e}")
                return 1
        else:
            data = {}

        # Download remaining files
        for name, url in FEED_FILES.items():
            if name not in data:
                try:
                    data[name] = download_file(name, url)
                except Exception as e:
                    log.error(f"Failed to download {name}: {e}")
                    if name == "applicationFeed.json":
                        return 1
                    log.warning(f"  Continuing without {name}")

    feed = data.get("applicationFeed.json")
    if not feed:
        log.error("No applicationFeed.json available")
        return 1

    # Import
    start = time.time()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")

    try:
        init_db(conn)

        # Categories from feed
        if "categories" in feed:
            import_categories(conn, feed["categories"])

        # Repositories
        repo_list = data.get("repositoryList.json", [])
        if repo_list:
            import_repositories(conn, repo_list)

        # Container stats from repoInfo
        repo_info = data.get("repoInfo.json", {})
        if repo_info:
            import_repo_info(conn, repo_info)

        # Apps
        new_count, updated_count, removed_count = import_apps(conn, feed)

        conn.commit()
        elapsed = time.time() - start

        log.info(f"Import complete in {elapsed:.1f}s")
        log.info(f"  New apps: {new_count}")
        log.info(f"  Updated apps: {updated_count}")
        log.info(f"  Removed apps: {removed_count}")

        # Save state
        if not args.local:
            save_state({
                "last_updated_timestamp": feed.get("last_updated_timestamp", 0),
                "last_updated": feed.get("last_updated", ""),
                "last_import": datetime.now(timezone.utc).isoformat(),
                "apps_imported": len(feed.get("applist", [])),
            })

        if args.stats:
            print_stats(conn)

    except Exception as e:
        conn.rollback()
        log.error(f"Import failed: {e}")
        raise
    finally:
        conn.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
