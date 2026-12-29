#!/usr/bin/env python3
"""Build the Securo plugin index: static files a Securo instance reads.

Two modes, one output:

    build_index.py github --out site       # every repository with the `securo-plugin` topic
    build_index.py local PATH... --out site  # plugin folders on disk, to test your own

The output is `site/v1/index.json` plus a copy of each plugin's manifest,
README and icon and, for plugins with code, of its source at the pinned
commit, each named in the index with its sha256. In github mode, the notes of
each plugin's releases are copied the same way. Serve `site/` with any static
file server and point `PLUGINS_INDEX_URL` at `.../v1/index.json`.

Only the standard library is used, so authors can run this as is (Python 3.11+).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import io
import subprocess
import sys
import tarfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

TOPIC = "securo-plugin"
MANIFEST_FILE = "securo-plugin.json"
MAX_MANIFEST_BYTES = 2 << 20
#: What an index entry may take from a manifest: Securo refuses an index over 4 MB.
MAX_ENTRY_BYTES = 16 << 10
#: As long as Securo accepts for `version`. Python refuses to read a number of thousands of digits.
MAX_VERSION_LENGTH = 32
MAX_README_BYTES = 256 << 10
MAX_ARCHIVE_BYTES = 20 << 20
MAX_ICON_BYTES = 64 << 10
MAX_NOTES_BYTES = 256 << 10
README_NAMES = ("README.md", "readme.md", "Readme.md")
#: A plugin's icon, at the root of its repository like its README.
ICON_NAMES = ("icon.png", "icon.webp")

# The same patterns Securo checks; Securo validates the whole manifest again
# before anything is installed, so these only keep obviously broken entries out.
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,38}/[a-z0-9][a-z0-9-]{0,63}$")
VERSION_PATTERN = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
REPOSITORY_PATTERN = re.compile(r"^https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")
LOCALE_PATTERN = re.compile(r"^[a-z]{2,3}(-[A-Z]{2})?$")
CODE_FIELDS = ("runtime", "network", "api_scopes")


class Invalid(Exception):
    """A plugin that can't be listed, and why."""


def reason(exc: Exception) -> str:
    """Why a plugin was skipped: an error nobody expected also says its kind."""
    # Not its repr: a Unicode error's holds the whole text it failed on.
    return str(exc) if isinstance(exc, Invalid) else f"{type(exc).__name__}: {exc}"


class BadIcon(Exception):
    """An icon that can't be listed: the plugin still is, with Securo's generated badge."""


def now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(moment: datetime) -> str:
    return moment.isoformat().replace("+00:00", "Z")


def sha256(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def _text(value, field: str) -> dict[str, str]:
    if isinstance(value, str):
        return {"en": value}
    if not isinstance(value, dict) or "en" not in value or not all(isinstance(text, str) for text in value.values()):
        raise Invalid(f"{field} needs text or a locale map with `en`")
    if bad := [locale for locale in value if not LOCALE_PATTERN.match(locale)]:
        raise Invalid(f"{field} has {', '.join(bad)[:80]!r}, not a locale like `en` or `pt-BR`")
    return value


def _locales(manifest: dict) -> list[str]:
    """Every locale the plugin's text is written in."""
    found: set[str] = set()

    def walk(value) -> None:
        if isinstance(value, dict):
            if "en" in value and all(isinstance(k, str) and LOCALE_PATTERN.match(k) for k in value):
                found.update(value)
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk({"name": manifest.get("name"), "description": manifest.get("description"), **manifest.get("contributes", {})})
    return sorted(found)


#: The workspace types a plugin can be meant for; both when the manifest leaves it out.
WORKSPACE_TYPES = ["personal", "business"]


def _listed(manifest: dict) -> dict:
    """What the plugin's index entry takes from its manifest."""
    return {
        "name": manifest["name"],
        "description": manifest["description"],
        "version": manifest["version"],
        "license": manifest["license"],
        "min_securo_version": manifest["min_securo_version"],
        "contributes": {kind: len(items) for kind, items in manifest["contributes"].items()},
        "workspaces": manifest.get("workspaces", WORKSPACE_TYPES),
        "locales": _locales(manifest),
    }


def check_manifest(body: bytes, *, plugin_id: str | None = None, repository: str | None = None) -> dict:
    """The manifest as JSON, if it's one this index can list."""
    if len(body) > MAX_MANIFEST_BYTES:
        raise Invalid(f"{MANIFEST_FILE} is larger than {MAX_MANIFEST_BYTES} bytes")
    try:
        manifest = json.loads(body)
    except ValueError as exc:
        raise Invalid(f"{MANIFEST_FILE} isn't JSON") from exc
    if not isinstance(manifest, dict):
        raise Invalid(f"{MANIFEST_FILE} isn't an object")
    # A plugin that brings MCP servers runs no code, yet declares the hosts
    # those servers are on: `network` without a `runtime` is fine for it.
    contributed = manifest.get("contributes")
    brings_mcp = isinstance(contributed, dict) and bool(contributed.get("mcp_servers"))
    code = [field for field in CODE_FIELDS if field in manifest and not (field == "network" and brings_mcp)]
    if code and not isinstance(manifest.get("runtime"), dict):
        raise Invalid(f"{', '.join(code)} need a `runtime` with an `entrypoint`")
    if code and not isinstance(manifest["runtime"].get("entrypoint"), str):
        raise Invalid("`runtime.entrypoint` is missing")
    for field, pattern in (("id", ID_PATTERN), ("version", VERSION_PATTERN),
                           ("min_securo_version", VERSION_PATTERN), ("repository", REPOSITORY_PATTERN)):
        if not isinstance(manifest.get(field), str) or not pattern.match(manifest[field]):
            raise Invalid(f"`{field}` is missing or malformed")
        if pattern is VERSION_PATTERN and len(manifest[field]) > MAX_VERSION_LENGTH:
            raise Invalid(f"`{field}` is longer than {MAX_VERSION_LENGTH} characters")
    if not isinstance(manifest.get("license"), str) or not 2 <= len(manifest["license"]) <= 64:
        raise Invalid("`license` is missing")
    _text(manifest.get("name"), "name")
    _text(manifest.get("description"), "description")
    contributes = manifest.get("contributes")
    if not isinstance(contributes, dict) or not all(isinstance(v, list) for v in contributes.values()):
        raise Invalid("`contributes` must map each kind to a list")
    if not any(contributes.values()):
        raise Invalid("contributes nothing")
    workspaces = manifest.get("workspaces", WORKSPACE_TYPES)
    if (not isinstance(workspaces, list) or not workspaces or len(set(workspaces)) != len(workspaces)
            or not set(workspaces) <= set(WORKSPACE_TYPES)):
        raise Invalid(f"`workspaces` must list one or both of: {', '.join(WORKSPACE_TYPES)}")
    if plugin_id is not None and manifest["id"] != plugin_id:
        raise Invalid(f"`id` is {manifest['id']}, expected {plugin_id}")
    if repository is not None and manifest["repository"].lower() != repository.lower():
        raise Invalid(f"`repository` is {manifest['repository']}, expected {repository}")
    # Here and not when it's written: a release refused later would already have taken another's place.
    if len(json.dumps(_listed(manifest), indent=2, ensure_ascii=False).encode()) > MAX_ENTRY_BYTES:
        raise Invalid(f"its name, description and lists take more than {MAX_ENTRY_BYTES // 1024} KB of the index")
    return manifest


def check_icon(body: bytes) -> str:
    """The icon's extension, from the file's own signature, if it's one Securo serves."""
    if len(body) > MAX_ICON_BYTES:
        raise BadIcon(f"larger than {MAX_ICON_BYTES // 1024} KB")
    if body.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(body) >= 12 and body[:4] == b"RIFF" and body[8:12] == b"WEBP":
        return "webp"
    raise BadIcon("not a PNG or WebP image")


class Output:
    """Writes `v1/` and collects its entries."""

    def __init__(self, root: Path):
        self.v1 = root / "v1"
        (self.v1 / "manifests").mkdir(parents=True, exist_ok=True)
        (self.v1 / "readmes").mkdir(parents=True, exist_ok=True)
        (self.v1 / "archives").mkdir(parents=True, exist_ok=True)
        (self.v1 / "icons").mkdir(parents=True, exist_ok=True)
        self.entries: list[dict] = []

    def add(self, manifest: dict, manifest_body: bytes, readme: bytes | None, *, commit: str, release: str,
            archive: bytes | None = None, icon: bytes | None = None, stars: int = 0, stars_7d: int = 0, topics: list[str] | None = None,
            added_at: datetime | None = None, updated_at: datetime | None = None) -> dict:
        stem = f"{manifest['id'].replace('/', '--')}--{commit}"
        (self.v1 / "manifests" / f"{stem}.json").write_bytes(manifest_body)
        entry = {
            "id": manifest["id"],
            "repository": manifest["repository"],
            "release": release,
            "commit": commit,
            "manifest": f"manifests/{stem}.json",
            "manifest_sha256": sha256(manifest_body),
            **_listed(manifest),
            "topics": topics or [],
            "stars": stars,
            "stars_7d": stars_7d,
            "added_at": iso(added_at) if added_at else None,
            "updated_at": iso(updated_at) if updated_at else None,
        }
        if readme is not None and len(readme) <= MAX_README_BYTES:
            (self.v1 / "readmes" / f"{stem}.md").write_bytes(readme)
            entry |= {"readme": f"readmes/{stem}.md", "readme_sha256": sha256(readme)}
        if icon is not None:
            try:
                extension = check_icon(icon)
            except BadIcon as exc:
                print(f"! {manifest['id']}: icon left out ({exc})", file=sys.stderr)
            else:
                # Named by its checksum: Securo serves this copy itself, asked for by that name
                # alone, and an icon that doesn't change keeps its address across releases.
                digest = sha256(icon)
                (self.v1 / "icons" / f"{digest}.{extension}").write_bytes(icon)
                entry |= {"icon": f"icons/{digest}.{extension}"}  # the name is its checksum
        if "runtime" in manifest:
            # Securo installs code only from this copy, checked against this sha256.
            if archive is None:
                raise Invalid("a plugin with code needs its source archive")
            if len(archive) > MAX_ARCHIVE_BYTES:
                raise Invalid(f"the source archive is larger than {MAX_ARCHIVE_BYTES} bytes")
            (self.v1 / "archives" / f"{stem}.tar.gz").write_bytes(archive)
            entry |= {"archive": f"archives/{stem}.tar.gz", "archive_sha256": sha256(archive)}
        self.entries.append(entry)
        return entry

    def add_release_notes(self, plugin_id: str, releases: list[dict]) -> None:
        """What each release of the plugin changed, newest first: one file, named in each of its entries.

        Over MAX_NOTES_BYTES the oldest releases are left out. No file when no release has notes."""
        kept = list(releases)
        while len(body := (json.dumps(kept, indent=1, ensure_ascii=False) + "\n").encode(errors="replace")) > MAX_NOTES_BYTES:
            kept.pop()
        if len(kept) < len(releases):
            print(f"! {plugin_id}: the notes of its {len(releases) - len(kept)} oldest release(s) left out "
                  f"(over {MAX_NOTES_BYTES // 1024} KB)", file=sys.stderr)
        if not any(release["notes"] for release in kept):
            return
        path = f"release-notes/{plugin_id.replace('/', '--')}.json"
        (self.v1 / "release-notes").mkdir(exist_ok=True)
        (self.v1 / path).write_bytes(body)
        for entry in self.entries:
            if entry["id"] == plugin_id:
                entry |= {"release_notes": path, "release_notes_sha256": sha256(body)}

    def write(self, revoked: dict[str, str], extra: dict | None = None) -> Path:
        for entry in self.entries:
            if entry["id"] in revoked:
                entry |= {"revoked": True, "revoked_reason": revoked[entry["id"]] or None}
        # By id, and in the order added within one (the latest release first): a Securo that
        # reads only the first entry of a plugin gets its latest release, as before.
        self.entries.sort(key=lambda e: e["id"])
        path = self.v1 / "index.json"
        # No timestamp: an index that didn't change is byte for byte the same, so publishing it is a no-op.
        path.write_text(json.dumps({"plugins": self.entries, **(extra or {})}, indent=2, ensure_ascii=False) + "\n")
        return path


def load_revoked(path: Path) -> dict[str, str]:
    """`revoked.json`: the one list kept by hand. id -> reason."""
    if not path.exists():
        return {}
    return {item["id"]: item.get("reason", "") for item in json.loads(path.read_text())}


#: The environment variable holding the hidden list. It is kept as a secret, never in this repository,
#: so the rules aren't public: the code below is, the list isn't.
HIDDEN_ENV = "HIDDEN_PLUGINS"


def _fold(text: str) -> str:
    """Lowercase without accents, so `Pierre`, `PIERRE` and `Piérre` read the same."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def load_hidden(value: str | None) -> tuple[frozenset[str], tuple[str, ...]]:
    """The hidden list, one rule per line (or comma separated): `owner/repo` hides that plugin,
    anything else is a word that hides every plugin whose id, name, description or topics contain it."""
    ids, words = set(), []
    for rule in re.split(r"[\n,]", value or ""):
        rule = _fold(rule.strip())
        if not rule or rule.startswith("#"):
            continue
        if ID_PATTERN.match(rule):
            ids.add(rule)
        else:
            words.append(rule)
    return frozenset(ids), tuple(words)


def _all_text(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [t for item in value.values() for t in _all_text(item)]
    if isinstance(value, list):
        return [t for item in value for t in _all_text(item)]
    return []


def is_hidden(hidden: tuple[frozenset[str], tuple[str, ...]], manifest: dict, repo: dict | None = None) -> bool:
    """Whether the plugin matches the hidden list, in any locale of its text."""
    ids, words = hidden
    if _fold(manifest["id"]) in ids:
        return True
    if not words:
        return False
    repo = repo or {}
    text = _fold(" ".join([manifest["id"], *_all_text(manifest.get("name")), *_all_text(manifest.get("description")),
                           repo.get("description") or "", *repo.get("topics", [])]))
    return any(word in text for word in words)


# --- local ------------------------------------------------------------------

def _git_commit(folder: Path) -> str:
    """The folder's git commit, or a hash of its manifest when it isn't a repository."""
    try:
        out = subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        commit = out.stdout.strip()
        if re.fullmatch(r"[0-9a-f]{40}", commit):
            return commit
    except (OSError, subprocess.CalledProcessError):
        pass
    return hashlib.sha1((folder / MANIFEST_FILE).read_bytes()).hexdigest()


def _archive_folder(folder: Path) -> bytes:
    """The folder's files as they are now, as a release tarball would hold them (no .git, no caches)."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for path in sorted(folder.rglob("*")):
            parts = path.relative_to(folder).parts
            if path.is_file() and not path.is_symlink() and not {".git", "__pycache__"} & set(parts):
                tar.add(path, arcname=f"plugin/{path.relative_to(folder).as_posix()}")
    return buffer.getvalue()


def _read_icon(folder: Path) -> bytes | None:
    """The folder's icon, read up to one byte past the limit (so a larger one is told apart)."""
    path = next((folder / n for n in ICON_NAMES if (folder / n).is_file() and not (folder / n).is_symlink()), None)
    if path is None:
        return None
    with path.open("rb") as file:
        return file.read(MAX_ICON_BYTES + 1)


def build_local(folders: list[Path], out: Output) -> int:
    failed = 0
    for folder in folders:
        try:
            body = (folder / MANIFEST_FILE).read_bytes()
            manifest = check_manifest(body)
            readme = next((folder / n for n in README_NAMES if (folder / n).exists()), None)
            icon = _read_icon(folder)
            stamp = now()
            archive = _archive_folder(folder) if "runtime" in manifest else None
            out.add(manifest, body, readme.read_bytes() if readme else None, commit=_git_commit(folder),
                    release=f"v{manifest['version']}", archive=archive, icon=icon, added_at=stamp, updated_at=stamp)
        except Exception as exc:  # whatever is wrong with one plugin, the others are still listed
            print(f"✗ {folder}: {reason(exc)}", file=sys.stderr)
            failed += 1
            continue
        print(f"✓ {manifest['id']} {manifest['version']}")
    return failed


# --- github -----------------------------------------------------------------

class GitHub:
    def __init__(self, token: str | None):
        self.token = token

    def get(self, url: str, *, accept: str = "application/vnd.github+json", limit: int | None = None) -> bytes:
        if not url.startswith("https://"):
            url = "https://api.github.com" + url
        headers = {"Accept": accept, "User-Agent": "securo-plugin-indexer", "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            body = response.read((limit or 0) + 1 if limit else -1)
        if limit and len(body) > limit:
            raise Invalid(f"{url} is larger than {limit} bytes")
        return body

    def json(self, url: str):
        return json.loads(self.get(url))

    def repositories(self) -> list[dict]:
        found, page = [], 1
        while True:
            q = urllib.parse.quote(f"topic:{TOPIC} fork:false archived:false")
            data = self.json(f"/search/repositories?q={q}&per_page=100&page={page}")
            found += data["items"]
            if len(data["items"]) < 100 or len(found) >= 1000:  # search stops at 1000
                return found
            page += 1


def _parse_time(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def stars_gained(history: list[list], stars: int, today: datetime) -> int:
    """Stars gained since the newest count at least 7 days old (0 until there is one)."""
    cutoff = today - timedelta(days=7)
    old = [count for day, count in history if _parse_time(day) <= cutoff]
    return max(stars - old[-1], 0) if old else 0


def _github_icon(gh: GitHub, full: str, commit: str) -> bytes | None:
    """The repository's icon at that commit: the first of ICON_NAMES it has, as in a local folder."""
    for name in ICON_NAMES:
        try:
            return gh.get(f"https://raw.githubusercontent.com/{full}/{commit}/{name}", accept="*/*",
                          limit=MAX_ICON_BYTES)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            print(f"! {full}: {name} left out ({exc})", file=sys.stderr)
        except Invalid as exc:  # too large
            print(f"! {full}: {name} left out ({exc})", file=sys.stderr)
        return None
    return None


#: Earlier releases looked at per plugin (one API page, drafts and pre-releases included),
#: and the most releases listed for one plugin, the latest included.
RELEASES_SEEN = 30
RELEASES_KEPT = 5


def version_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _copies(gh: GitHub, full: str, commit: str, manifest: dict) -> tuple[bytes | None, bytes | None, bytes | None]:
    """The README, icon and (for a plugin with code) source archive at that commit."""
    try:
        readme = gh.get(f"/repos/{full}/readme?ref={commit}", accept="application/vnd.github.raw")
    except (urllib.error.HTTPError, Invalid):
        readme = None
    icon = _github_icon(gh, full, commit)
    archive = None
    if "runtime" in manifest:
        archive = gh.get(f"https://codeload.github.com/{full}/tar.gz/{commit}", accept="application/gzip",
                         limit=MAX_ARCHIVE_BYTES)
    return readme, icon, archive


def _older_releases(gh: GitHub, full: str, repo: dict, latest: dict, manifest: dict,
                    hidden: tuple[frozenset[str], tuple[str, ...]]) -> list[tuple[dict, dict]]:
    """The repository's other published releases with an older version, newest first, each with its manifest.

    Manifests are read by tag from raw.githubusercontent.com (no API quota), and releases are
    ordered by version, not by date. One that can't be listed is left out on its own.
    """
    try:
        releases = gh.json(f"/repos/{full}/releases?per_page={RELEASES_SEEN}")
    except Exception as exc:
        print(f"! {full}: earlier releases left out ({reason(exc)})", file=sys.stderr)
        return []
    candidates = []
    for release in releases if isinstance(releases, list) else []:
        tag = release.get("tag_name") if isinstance(release, dict) else None
        if not isinstance(tag, str) or release.get("draft") or release.get("prerelease") or tag == latest["tag_name"]:
            continue
        try:
            candidate = _manifest_at(gh, full, repo, urllib.parse.quote(tag, safe=""))[1]
        except Exception as exc:
            print(f"! {full} {tag}: left out ({reason(exc)})", file=sys.stderr)
            continue
        if version_tuple(candidate["version"]) < version_tuple(manifest["version"]) and not is_hidden(hidden, candidate, repo):
            candidates.append((release, candidate))
    return sorted(candidates, key=lambda item: version_tuple(item[1]["version"]), reverse=True)


def _earlier_releases(gh: GitHub, full: str, repo: dict, candidates: list[tuple[dict, dict]], manifest: dict,
                      commit: str) -> list[tuple]:
    """Earlier releases an older Securo still needs, newest first, each with its copies.

    Going down from the latest, one of the `candidates` is kept only when it needs an
    older Securo than the last release kept: anywhere a newer one runs, it would be picked
    instead. Only a kept one is resolved to its commit. One that can't be listed is left
    out on its own: the plugin and its latest release stay.
    """
    kept: list[tuple] = []
    floor, commits = version_tuple(manifest["min_securo_version"]), {commit}
    for release, candidate in candidates:
        if len(kept) + 1 >= RELEASES_KEPT:
            break
        if version_tuple(candidate["min_securo_version"]) >= floor:
            continue
        try:
            pinned = gh.json(f"/repos/{full}/commits/{urllib.parse.quote(release['tag_name'], safe='')}")["sha"]
            # The copy is what that commit holds, even if the tag moved since it was read.
            body, pinned_manifest = _manifest_at(gh, full, repo, pinned)
            if pinned in commits or pinned_manifest != candidate:
                continue
            copies = _copies(gh, full, pinned, candidate)
        except Exception as exc:
            print(f"! {full} {release['tag_name']}: left out ({reason(exc)})", file=sys.stderr)
            continue
        kept.append((release, pinned, body, candidate, *copies))
        floor = version_tuple(candidate["min_securo_version"])
        commits.add(pinned)
    return kept


def _release_notes(releases: list[tuple[dict, dict]]) -> list[dict]:
    """What each release says it changed (its GitHub description), one per version: the first listed."""
    notes: dict[str, dict] = {}
    for release, manifest in releases:
        notes.setdefault(manifest["version"], {
            "version": manifest["version"],
            "release": release["tag_name"],
            "published_at": release.get("published_at"),
            "notes": (release.get("body") or "").strip(),
        })
    return list(notes.values())


def _manifest_at(gh: GitHub, full: str, repo: dict, ref: str) -> tuple[bytes, dict]:
    body = gh.get(f"https://raw.githubusercontent.com/{full}/{ref}/{MANIFEST_FILE}", limit=MAX_MANIFEST_BYTES)
    return body, check_manifest(body, plugin_id=full.lower(), repository=repo["html_url"])


def build_github(gh: GitHub, out: Output, state: dict,
                 hidden: tuple[frozenset[str], tuple[str, ...]] = (frozenset(), ())) -> tuple[int, int, dict]:
    """Lists every tagged repository at the commit of its latest release, but the hidden ones.

    Earlier releases an older Securo still needs are listed after it, each its own entry,
    so an instance that can't run the latest is offered the newest release it can. The notes of
    all its releases are copied too, so Securo can show what changed since the one installed.

    A hidden plugin leaves no trace in what is published: nothing of it is copied, the log doesn't
    name it and the state forgets it. Only the count is printed."""
    today, failed, skipped, seen = now(), 0, 0, {}
    for repo in gh.repositories():
        full = repo["full_name"]
        if _fold(full) in hidden[0]:
            skipped += 1
            continue
        try:
            try:
                release = gh.json(f"/repos/{full}/releases/latest")
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    raise Invalid("no release yet") from exc
                raise
            tag = release["tag_name"]
            commit = gh.json(f"/repos/{full}/commits/{urllib.parse.quote(tag, safe='')}")["sha"]
            body = gh.get(f"https://raw.githubusercontent.com/{full}/{commit}/{MANIFEST_FILE}", limit=MAX_MANIFEST_BYTES)
            manifest = check_manifest(body, plugin_id=full.lower(), repository=repo["html_url"])
            if is_hidden(hidden, manifest, repo):
                skipped += 1
                continue
            readme, icon, archive = _copies(gh, full, commit, manifest)
            known = state.get(manifest["id"], {})
            added_at = _parse_time(known.get("added_at")) or today
            history = [h for h in known.get("stars", []) if _parse_time(h[0]) > today - timedelta(days=30)]
            stars = repo["stargazers_count"]
            listing = dict(stars=stars, stars_7d=stars_gained(history, stars, today),
                           topics=sorted(t for t in repo.get("topics", []) if t != TOPIC), added_at=added_at)
            out.add(manifest, body, readme, commit=commit, release=tag, archive=archive, icon=icon,
                    updated_at=_parse_time(release.get("published_at")) or today, **listing)
            # One count a day is enough for a weekly trend, and keeps the file from changing every run.
            history = [h for h in history if h[0][:10] != iso(today)[:10]] + [[iso(today), stars]]
            seen[manifest["id"]] = {"added_at": iso(added_at), "stars": history}
            print(f"✓ {manifest['id']} {manifest['version']} ({tag})")
        except Exception as exc:  # whatever is wrong with one plugin, the others are still listed
            print(f"✗ {full}: {reason(exc)}", file=sys.stderr)
            failed += 1
            continue
        older = _older_releases(gh, full, repo, release, manifest, hidden)
        for earlier, pinned, body, candidate, readme, icon, archive in _earlier_releases(
                gh, full, repo, older, manifest, commit):
            try:
                out.add(candidate, body, readme, commit=pinned, release=earlier["tag_name"], archive=archive, icon=icon,
                        updated_at=_parse_time(earlier.get("published_at")) or today, **listing)
            except Exception as exc:
                print(f"! {full} {earlier['tag_name']}: left out ({reason(exc)})", file=sys.stderr)
                continue
            print(f"✓ {candidate['id']} {candidate['version']} ({earlier['tag_name']}, for Securo {candidate['min_securo_version']})")
        out.add_release_notes(manifest["id"], _release_notes([(release, manifest), *older]))
    return failed, skipped, seen


def load_state(source: str | None) -> dict:
    """What the last run remembered (first seen, star counts), read from the published site."""
    if not source:
        return {}
    try:
        if source.startswith("https://"):
            with urllib.request.urlopen(source, timeout=30) as response:
                return json.loads(response.read())
        return json.loads(Path(source).read_text())
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print(f"! no previous state ({exc}), starting fresh", file=sys.stderr)
        return {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("github", "local"))
    parser.add_argument("paths", nargs="*", type=Path, help="plugin folders (local mode)")
    parser.add_argument("--out", type=Path, default=Path("site"))
    parser.add_argument("--revoked", type=Path, default=Path(__file__).with_name("revoked.json"))
    parser.add_argument("--state", help="the previous run's v1/state.json, as a URL or a path (github mode)")
    args = parser.parse_args()

    out = Output(args.out)
    hidden_count = 0
    if args.mode == "local":
        if not args.paths:
            parser.error("local mode needs at least one plugin folder")
        failed = build_local(args.paths, out)
        index = out.write(load_revoked(args.revoked))
    else:
        failed, hidden_count, state = build_github(GitHub(os.environ.get("GITHUB_TOKEN")), out, load_state(args.state),
                                                   load_hidden(os.environ.get(HIDDEN_ENV)))
        if failed and not out.entries:  # GitHub is down, or this script is broken
            print("No plugin could be read: the published index stays as it is.", file=sys.stderr)
            return 1
        (out.v1 / "state.json").write_text(json.dumps(state, indent=1) + "\n")
        index = out.write(load_revoked(args.revoked))
    plugins = len({entry["id"] for entry in out.entries})
    print(f"{plugins} plugin(s), {len(out.entries)} release(s) in {index}, {failed} skipped, {hidden_count} hidden")
    return 1 if args.mode == "local" and failed else 0


if __name__ == "__main__":
    sys.exit(main())
