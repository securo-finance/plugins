import contextlib
import hashlib
import http.client
import io
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_index  # noqa: E402

EXAMPLE = ROOT / "examples" / "streaming"
CODE_EXAMPLE = ROOT / "examples" / "hello-sync"
MCP_EXAMPLE = ROOT / "examples" / "mcp-server"


def build(*folders: Path) -> tuple[subprocess.CompletedProcess, Path]:
    out = Path(tempfile.mkdtemp())
    result = subprocess.run(
        [sys.executable, str(ROOT / "build_index.py"), "local", *map(str, folders), "--out", str(out)],
        capture_output=True, text=True,
    )
    return result, out / "v1"


class LocalIndex(unittest.TestCase):
    def build(self, *folders: Path) -> tuple[subprocess.CompletedProcess, Path]:
        return build(*folders)

    def test_copies_are_named_by_their_checksum(self):
        result, v1 = self.build(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        [entry] = json.loads((v1 / "index.json").read_text())["plugins"]
        self.assertEqual(entry["id"], "your-name/streaming")
        self.assertEqual(entry["contributes"], {"categories": 1, "rules": 1})
        self.assertEqual(entry["locales"], ["en", "pt-BR"])
        self.assertEqual(entry["workspaces"], ["personal", "business"])
        for path, digest in ((entry["manifest"], entry["manifest_sha256"]), (entry["readme"], entry["readme_sha256"])):
            self.assertEqual(hashlib.sha256((v1 / path).read_bytes()).hexdigest(), digest)
        self.assertEqual((v1 / entry["manifest"]).read_bytes(), (EXAMPLE / "securo-plugin.json").read_bytes())

    def test_a_broken_plugin_fails_the_build(self):
        folder = Path(tempfile.mkdtemp())
        (folder / "securo-plugin.json").write_text(json.dumps({"id": "a/b", "runtime": "node"}))
        result, _ = self.build(folder)
        self.assertEqual(result.returncode, 1)
        self.assertIn("runtime", result.stderr)

    def test_a_plugin_with_code_ships_its_source(self):
        import io
        import tarfile

        result, v1 = self.build(CODE_EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        [entry] = json.loads((v1 / "index.json").read_text())["plugins"]
        self.assertEqual(entry["contributes"], {"integrations": 1})
        archive = (v1 / entry["archive"]).read_bytes()
        self.assertEqual(hashlib.sha256(archive).hexdigest(), entry["archive_sha256"])
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            names = tar.getnames()
        self.assertIn("plugin/hello_sync/plugin.py", names)
        self.assertIn("plugin/securo-plugin.json", names)

    def test_data_plugins_ship_no_source(self):
        _, v1 = self.build(EXAMPLE)
        [entry] = json.loads((v1 / "index.json").read_text())["plugins"]
        self.assertNotIn("archive", entry)

    def test_a_plugin_that_brings_mcp_servers_is_listed_without_code(self):
        result, v1 = self.build(MCP_EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        [entry] = json.loads((v1 / "index.json").read_text())["plugins"]
        self.assertEqual(entry["contributes"], {"mcp_servers": 1})
        self.assertNotIn("archive", entry)


PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"\x00" * 24


class Icons(unittest.TestCase):
    def plugin(self, icon: bytes | None, name: str = "icon.png") -> Path:
        folder = Path(tempfile.mkdtemp())
        (folder / "securo-plugin.json").write_bytes((EXAMPLE / "securo-plugin.json").read_bytes())
        if icon is not None:
            (folder / name).write_bytes(icon)
        return folder

    def build(self, folder: Path) -> tuple[subprocess.CompletedProcess, dict, Path]:
        result, v1 = build(folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        [entry] = json.loads((v1 / "index.json").read_text())["plugins"]
        return result, entry, v1

    def test_the_icon_at_the_root_is_copied_under_its_checksum(self):
        for icon, name, extension in ((PNG, "icon.png", "png"), (WEBP, "icon.webp", "webp")):
            with self.subTest(name):
                _, entry, v1 = self.build(self.plugin(icon, name))
                digest = hashlib.sha256(icon).hexdigest()
                self.assertEqual(entry["icon"], f"icons/{digest}.{extension}")  # named by its checksum
                self.assertEqual((v1 / entry["icon"]).read_bytes(), icon)

    def test_a_plugin_without_an_icon_is_listed_without_one(self):
        result, entry, _ = self.build(self.plugin(None))
        self.assertNotIn("icon", entry)
        self.assertEqual(result.stderr, "")
        _, entry, _ = self.build(self.plugin(PNG, "logo.png"))  # only icon.png or icon.webp, at the root
        self.assertNotIn("icon", entry)

    def test_an_icon_that_breaks_a_rule_is_left_out_and_the_plugin_still_listed(self):
        for icon, reason in ((b"<svg/>", "not a PNG or WebP"), (b"GIF89a" + b"\x00" * 32, "not a PNG or WebP"),
                             (PNG + b"\x00" * build_index.MAX_ICON_BYTES, "larger than 64 KB")):
            with self.subTest(reason):
                result, entry, _ = self.build(self.plugin(icon))
                self.assertNotIn("icon", entry)
                self.assertIn(reason, result.stderr)

    def test_an_icon_that_is_a_link_is_left_out(self):
        outside = Path(tempfile.mkdtemp()) / "icon.png"
        outside.write_bytes(PNG)
        folder = self.plugin(None)
        (folder / "icon.png").symlink_to(outside)
        _, entry, _ = self.build(folder)
        self.assertNotIn("icon", entry)

    def test_the_manifest_is_left_as_it_is(self):
        folder = self.plugin(PNG)
        _, entry, v1 = self.build(folder)
        self.assertEqual((v1 / entry["manifest"]).read_bytes(), (EXAMPLE / "securo-plugin.json").read_bytes())


class FakeGitHub:
    """Answers `get` from a map of file name to bytes, or to the error fetching it raises."""

    def __init__(self, files: dict) -> None:
        self.files, self.asked = files, []

    def get(self, url: str, *, accept: str = "", limit: int | None = None) -> bytes:
        name = url.rsplit("/", 1)[-1]
        self.asked.append(name)
        found = self.files.get(name, 404)
        if isinstance(found, int):
            raise urllib.error.HTTPError(url, found, "error", None, None)  # type: ignore[arg-type]
        if limit and len(found) > limit:
            raise build_index.Invalid(f"{url} is larger than {limit} bytes")
        return found


class GitHubIcons(unittest.TestCase):
    def icon(self, files: dict) -> tuple[bytes | None, list[str], str]:
        gh, errors = FakeGitHub(files), io.StringIO()
        with contextlib.redirect_stderr(errors):
            found = build_index._github_icon(gh, "maria/casa", "1" * 40)  # type: ignore[arg-type]
        return found, gh.asked, errors.getvalue()

    def test_the_first_icon_the_repository_has_is_read_at_the_release_commit(self):
        self.assertEqual(self.icon({"icon.png": PNG, "icon.webp": WEBP}), (PNG, ["icon.png"], ""))
        self.assertEqual(self.icon({"icon.webp": WEBP}), (WEBP, ["icon.png", "icon.webp"], ""))

    def test_a_repository_without_an_icon_has_none_and_no_warning(self):
        self.assertEqual(self.icon({}), (None, ["icon.png", "icon.webp"], ""))

    def test_an_icon_that_is_too_large_or_cant_be_read_is_left_out_as_in_a_local_folder(self):
        for png, reason in ((PNG + b"\x00" * build_index.MAX_ICON_BYTES, "larger than"), (500, "500")):
            with self.subTest(reason):
                found, asked, errors = self.icon({"icon.png": png, "icon.webp": WEBP})
                self.assertIsNone(found)
                self.assertEqual(asked, ["icon.png"])  # the other name isn't a fallback
                self.assertIn(reason, errors)


class Manifest(unittest.TestCase):
    def manifest(self, **changes) -> bytes:
        data = json.loads((EXAMPLE / "securo-plugin.json").read_text()) | changes
        return json.dumps(data).encode()

    def test_must_be_the_repository_it_was_found_in(self):
        with self.assertRaisesRegex(build_index.Invalid, "expected someone/streaming"):
            build_index.check_manifest(self.manifest(), plugin_id="someone/streaming")
        with self.assertRaisesRegex(build_index.Invalid, "repository"):
            build_index.check_manifest(self.manifest(), repository="https://github.com/someone/streaming")

    def test_malformed_fields(self):
        for changes in ({"version": "1.0"}, {"contributes": {"rules": []}}, {"name": {"pt-BR": "x"}},
                        {"workspaces": []}, {"workspaces": ["family"]}, {"workspaces": ["business", "business"]}):
            with self.subTest(changes), self.assertRaises(build_index.Invalid):
                build_index.check_manifest(self.manifest(**changes))


    def test_network_without_code_is_only_for_mcp_servers(self):
        hosts = [{"host": "api.example.com", "purpose": "x"}]
        with self.assertRaisesRegex(build_index.Invalid, "runtime"):
            build_index.check_manifest(self.manifest(network=hosts))
        mcp = json.loads((MCP_EXAMPLE / "securo-plugin.json").read_text())
        self.assertEqual(build_index.check_manifest(json.dumps(mcp).encode())["network"], mcp["network"])
        with self.assertRaisesRegex(build_index.Invalid, "runtime"):
            build_index.check_manifest(json.dumps(mcp | {"contributes": {"mcp_servers": [], "rules": [{}]}}).encode())

    def test_a_plugin_can_be_limited_to_one_workspace_type(self):
        self.assertEqual(build_index.check_manifest(self.manifest(workspaces=["business"]))["workspaces"], ["business"])


def _nested(depth: int) -> list:
    value: list = []
    for _ in range(depth):
        value = [value]
    return value


class OneBadPlugin(unittest.TestCase):
    """A manifest that would stop the build, or make the index unreadable, skips its release only."""

    BAD = {
        "endless version": {"version": "9" * 5000 + ".0.0"},  # more digits than int() reads
        "endless min_securo_version": {"min_securo_version": "9" * 5000 + ".0.0"},
        "deep contributes": {"contributes": {"rules": _nested(2_000)}},
        "deep name": {"name": {"en": "Home", "pt": _nested(500)}},
        "list in workspaces": {"workspaces": [[]]},
        "object in workspaces": {"workspaces": [{}]},
        "half a character in the name": {"name": "\ud800"},
        "half a character in the license": {"license": "MIT\ud800"},
        "half a character in a kind": {"contributes": {"rules\ud800": [{}]}},
        "a locale that isn't text": {"name": {"en": "Home", "pt": float("nan")}},
        "a description that fills the index": {"description": "x" * 1_000_000},
        "a description over the limit in bytes, not in characters": {"description": "é" * 10_000},
        "locales that fill the index": {"name": {"en": "Home"} | {"".join(k): "" for k in itertools.product("abcdefghij", repeat=3)}},
        "a mistyped locale": {"name": {"en": "Home", "pt-br": "Casa"}},
    }

    def run_index(self, *releases: dict) -> tuple[list[tuple[str, str]], int]:
        return self.run_github(FakeIndexGitHub({"maria/casa": {"releases": list(releases)}, "joao/ok": {}}))

    def run_github(self, gh: "FakeIndexGitHub") -> tuple[list[tuple[str, str]], int]:
        out, log = build_index.Output(Path(tempfile.mkdtemp())), io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            failed, *_ = build_index.build_github(gh, out, {}, build_index.load_hidden("acme"))  # type: ignore[arg-type]
            listed = json.loads(out.write({}).read_text())["plugins"]
        # A release that's skipped leaves nothing behind.
        self.assertCountEqual([f"manifests/{path.name}" for path in (out.v1 / "manifests").iterdir()],
                              [e["manifest"] for e in listed])
        return [(e["id"], e["version"]) for e in listed], failed

    def test_as_the_latest_release_it_skips_the_plugin(self):
        for name, manifest in self.BAD.items():
            with self.subTest(name):
                listed, failed = self.run_index({"tag": "v2.0.0", "manifest": manifest})
                self.assertEqual((listed, failed), ([("joao/ok", "1.0.0")], 1))

    def test_as_an_earlier_release_it_is_left_out_alone(self):
        for name, manifest in self.BAD.items():
            with self.subTest(name):
                listed, failed = self.run_index(
                    _release("v2.0.0", "0.21.0"), {"tag": "v1.0.0", "manifest": {"min_securo_version": "0.20.0"} | manifest})
                self.assertCountEqual(listed, [("maria/casa", "2.0.0"), ("joao/ok", "1.0.0")])
                self.assertEqual(failed, 0)

    def test_an_earlier_release_does_not_take_the_place_of_a_good_one(self):
        good = _release("v1.5.0", "0.21.0")  # the one listed when 2.0.0, for the same Securo, isn't there
        for name, manifest in self.BAD.items():
            with self.subTest(name):
                bad = {"tag": "v2.0.0", "manifest": {"min_securo_version": "0.21.0"} | manifest}
                listed, _ = self.run_index(_release("v3.0.0", "0.22.0"), bad, good)
                self.assertCountEqual(listed, [("maria/casa", "3.0.0"), ("maria/casa", "1.5.0"), ("joao/ok", "1.0.0")])

    def test_a_manifest_just_within_the_limits_is_listed(self):
        manifest = {"description": {"en": "x" * 15_000, "pt-BR": "Casa"}}
        self.assertIn(("maria/casa", "1.0.0"), self.run_index({"tag": "v1.0.0", "manifest": manifest})[0])

    def test_any_error_while_reading_a_release_skips_it_alone(self):
        """Such as nesting the JSON parser gives up on, or GitHub hanging up halfway."""
        class Failing(FakeIndexGitHub):
            def get(self, url: str, **options) -> bytes:
                if "/maria/casa/" in url and url.endswith("/securo-plugin.json") and self.failing in url:
                    if isinstance(self.error, bytes):
                        return self.error
                    raise self.error
                return super().get(url, **options)

        releases = [_release("v2.0.0", "0.21.0"), _release("v1.0.0", "0.20.0")]
        latest = FakeIndexGitHub.commit("maria/casa", "v2.0.0")
        for error in (b"[" * 200_000, TimeoutError("timed out"), http.client.RemoteDisconnected(), http.client.IncompleteRead(b"")):
            for failing, expected in ((latest, []), ("/v1.0.0/", [("maria/casa", "2.0.0")])):
                with self.subTest(error=str(error)[:20], failing=failing):
                    gh = Failing({"maria/casa": {"releases": releases}, "joao/ok": {}})
                    gh.error, gh.failing = error, failing
                    listed, _ = self.run_github(gh)
                    self.assertCountEqual(listed, [*expected, ("joao/ok", "1.0.0")])

    def test_the_log_does_not_repeat_the_text_it_failed_on(self):
        with self.assertRaises(UnicodeEncodeError) as caught:
            build_index.check_manifest(json.dumps(
                json.loads((EXAMPLE / "securo-plugin.json").read_text()) | {"description": "x" * 1_000 + "\ud800"}).encode())
        self.assertLess(len(build_index.reason(caught.exception)), 200)

    def test_when_no_plugin_can_be_read_nothing_is_published(self):
        gh, out = FakeIndexGitHub({"maria/casa": {}, "joao/ok": {}}), Path(tempfile.mkdtemp())
        with mock.patch.object(gh, "json", side_effect=TimeoutError("timed out")), \
                mock.patch.object(build_index, "GitHub", lambda token: gh), \
                mock.patch.object(sys, "argv", ["build_index.py", "github", "--out", str(out)]), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build_index.main(), 1)
        self.assertFalse((out / "v1" / "index.json").exists())

    def test_a_broken_folder_does_not_stop_the_others(self):
        folder = Path(tempfile.mkdtemp())
        manifest = json.loads((EXAMPLE / "securo-plugin.json").read_text()) | {"workspaces": [{}]}
        (folder / "securo-plugin.json").write_text(json.dumps(manifest))
        result, v1 = build(folder, CODE_EXAMPLE)
        self.assertEqual(result.returncode, 1)
        self.assertEqual([e["id"] for e in json.loads((v1 / "index.json").read_text())["plugins"]], ["your-name/hello-sync"])

    def test_a_version_as_long_as_securo_accepts_is_listed(self):
        longest = "1" * 28 + ".0.0"
        self.assertIn(("maria/casa", longest), self.run_index({"tag": "v1.0.0", "manifest": {"version": longest}})[0])
        self.assertEqual(self.run_index({"tag": "v1.0.0", "manifest": {"version": "1" + longest}})[1], 1)


class Stars(unittest.TestCase):
    def test_gained_against_the_newest_count_a_week_old(self):
        today = datetime(2026, 11, 10, tzinfo=timezone.utc)
        day = lambda n: build_index.iso(today - timedelta(days=n))  # noqa: E731
        history = [[day(10), 5], [day(8), 7], [day(3), 20]]
        self.assertEqual(build_index.stars_gained(history, 30, today), 23)
        self.assertEqual(build_index.stars_gained([[day(2), 5]], 30, today), 0)


class Revoked(unittest.TestCase):
    def test_marks_the_entry(self):
        out = build_index.Output(Path(tempfile.mkdtemp()))
        body = (EXAMPLE / "securo-plugin.json").read_bytes()
        out.add(json.loads(body), body, None, commit="1" * 40, release="v1.0.0")
        index = json.loads(out.write({"your-name/streaming": "Matches far too much"}).read_text())
        self.assertTrue(index["plugins"][0]["revoked"])
        self.assertEqual(index["plugins"][0]["revoked_reason"], "Matches far too much")


class FakeIndexGitHub(FakeGitHub):
    """Repositories with the topic, each with releases and the example manifest under its own id.

    A repository's `releases` lists them as GitHub does, by date: `{"tag": "v1.1.0", "manifest":
    {...}}`, plus `draft`, `prerelease` or `latest` (the author's choice of Latest; otherwise the
    first published one). One release, v1.0.0, when left out. `broken` lists URLs that fail.
    """

    def __init__(self, repos: dict[str, dict]) -> None:
        super().__init__({})
        self.repos = repos

    def repositories(self) -> list[dict]:
        return [{"full_name": full, "html_url": f"https://github.com/{full}", "stargazers_count": 0,
                 "topics": ["securo-plugin", *info.get("topics", [])], "description": info.get("about")}
                for full, info in self.repos.items()]

    def releases(self, full: str) -> list[dict]:
        return self.repos[full].get("releases", [{"tag": "v1.0.0"}])

    @staticmethod
    def commit(full: str, tag: str) -> str:
        return hashlib.sha1(f"{full}@{tag}".encode()).hexdigest()

    def _repo(self, url: str) -> str:
        return next(full for full in self.repos if f"/{full}/" in url)

    @staticmethod
    def _release(r: dict) -> dict:
        return {"tag_name": r["tag"], "published_at": r.get("published_at"), "draft": r.get("draft", False),
                "body": r.get("body"),
                "prerelease": r.get("prerelease", False)}

    def json(self, url: str):
        self.asked.append(url)
        full = self._repo(url)
        published = [r for r in self.releases(full) if not r.get("draft") and not r.get("prerelease")]
        if url.endswith("/releases/latest"):
            latest = next((r for r in published if r.get("latest")), published[0] if published else None)
            if latest is None:
                raise urllib.error.HTTPError(url, 404, "error", None, None)  # type: ignore[arg-type]
            return self._release(latest)
        if "/releases?" in url:
            return [self._release(r) for r in self.releases(full)]
        tag = urllib.parse.unquote(url.rsplit("/", 1)[1])
        return {"sha": self.commit(full, tag)}

    def get(self, url: str, *, accept: str = "", limit: int | None = None) -> bytes:
        self.asked.append(url)
        for full, info in self.repos.items():
            if url in info.get("broken", []):
                raise urllib.error.HTTPError(url, 403, "error", None, None)  # type: ignore[arg-type]
            if url.startswith(f"https://raw.githubusercontent.com/{full}/") and url.endswith("/securo-plugin.json"):
                ref = urllib.parse.unquote(url.split("/")[-2])
                release = next(r for r in self.releases(full) if ref in (r["tag"], self.commit(full, r["tag"])))
                data = json.loads((EXAMPLE / "securo-plugin.json").read_text())
                data |= {"id": full.lower(), "repository": f"https://github.com/{full}", "version": release["tag"][1:]}
                return json.dumps(data | info.get("manifest", {}) | release.get("manifest", {})).encode()
            if url.startswith(f"https://codeload.github.com/{full}/"):
                return b"source"
        raise urllib.error.HTTPError(url, 404, "error", None, None)  # type: ignore[arg-type]


class Hidden(unittest.TestCase):
    def run_index(self, repos: dict, rules: str):
        gh, out, log = FakeIndexGitHub(repos), build_index.Output(Path(tempfile.mkdtemp())), io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            failed, hidden, state = build_index.build_github(  # type: ignore[arg-type]
                gh, out, {}, build_index.load_hidden(rules))
        self.assertEqual(failed, 0, log.getvalue())
        return [e["id"] for e in out.entries], hidden, state, log.getvalue(), gh, out

    def test_no_list_hides_nothing(self):
        ids, hidden, *_ = self.run_index({"maria/casa": {}, "rival/sync": {}}, "")
        self.assertEqual((ids, hidden), (["maria/casa", "rival/sync"], 0))

    def test_an_exact_id_is_hidden_before_anything_of_it_is_fetched(self):
        ids, hidden, state, log, gh, _ = self.run_index({"maria/casa": {}, "Rival/Sync": {}}, "rival/sync")
        self.assertEqual((ids, hidden), (["maria/casa"], 1))
        self.assertNotIn("rival/sync", log.lower())
        self.assertEqual(list(state), ["maria/casa"])
        self.assertFalse([url for url in gh.asked if "rival/" in url.lower()])

    def test_a_word_in_the_name_description_or_topics_hides_it_in_any_case_or_accent(self):
        for repo in ({"manifest": {"name": {"en": "Sync", "pt-BR": "Sincroniza com a ACMÉ"}}},
                     {"manifest": {"description": "Try Acme Finance instead"}},
                     {"topics": ["acme"]}, {"about": "Made by ACME"}):
            with self.subTest(repo):
                ids, hidden, state, log, _, _ = self.run_index({"maria/casa": {}, "x/y": repo}, "# a note\nacme\n")
                self.assertEqual((ids, hidden), (["maria/casa"], 1))
                self.assertNotIn("x/y", log)
                self.assertEqual(list(state), ["maria/casa"])

    def test_the_hidden_plugin_leaves_no_file_in_the_output(self):
        *_, out = self.run_index({"rival/sync": {}}, "rival")
        out.write({})
        self.assertEqual([p.name for p in out.v1.rglob("*") if p.is_file()], ["index.json"])
        self.assertEqual(json.loads((out.v1 / "index.json").read_text())["plugins"], [])

    def test_rules_split_on_commas_and_lines(self):
        self.assertEqual(build_index.load_hidden(" Acme , rival/sync\n\nÔmega "),
                         (frozenset({"rival/sync"}), ("acme", "omega")))


def _release(tag: str, min_securo: str, **extra) -> dict:
    return {"tag": tag, "manifest": {"min_securo_version": min_securo}, **extra}


class EarlierReleases(unittest.TestCase):
    """The latest release, and the earlier ones an older Securo still needs (securo#2383)."""

    def run_index(self, releases: list[dict], rules: str = "", **repo) -> tuple[list[dict], str]:
        self.gh, out, log = FakeIndexGitHub({"maria/casa": {"releases": releases, **repo}}), \
            build_index.Output(Path(tempfile.mkdtemp())), io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            failed, _, self.state = build_index.build_github(  # type: ignore[arg-type]
                self.gh, out, {}, build_index.load_hidden(rules))
        self.assertEqual(failed, 0, log.getvalue())
        return out.entries, log.getvalue()

    def listed(self, entries: list[dict]) -> list[tuple[str, str]]:
        return [(e["version"], e["min_securo_version"]) for e in entries]

    def test_an_earlier_release_for_an_older_securo_is_listed_beside_the_latest(self):
        entries, _ = self.run_index([_release("v6.0.0", "0.21.0"), _release("v5.0.0", "0.20.0")])
        self.assertEqual(self.listed(entries), [("6.0.0", "0.21.0"), ("5.0.0", "0.20.0")])
        self.assertEqual(entries[1]["commit"], FakeIndexGitHub.commit("maria/casa", "v5.0.0"))
        self.assertEqual(entries[1]["release"], "v5.0.0")

    def test_only_the_newest_release_for_each_older_securo_is_kept(self):
        entries, _ = self.run_index([
            _release("v7.0.0", "0.22.0"), _release("v6.1.0", "0.21.0"), _release("v6.0.0", "0.21.0"),
            _release("v5.0.0", "0.22.0"), _release("v4.0.0", "0.20.0"),
        ])
        self.assertEqual(self.listed(entries), [("7.0.0", "0.22.0"), ("6.1.0", "0.21.0"), ("4.0.0", "0.20.0")])

    def test_one_release_lists_one_entry(self):
        entries, _ = self.run_index([_release("v1.0.0", "0.18.0")])
        self.assertEqual(self.listed(entries), [("1.0.0", "0.18.0")])

    def test_drafts_and_pre_releases_are_never_listed(self):
        entries, _ = self.run_index([
            _release("v3.0.0", "0.19.0", prerelease=True), _release("v2.1.0", "0.19.0", draft=True),
            _release("v2.0.0", "0.20.0"), _release("v1.0.0", "0.19.0"),
        ])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.20.0"), ("1.0.0", "0.19.0")])

    def test_only_drafts_and_pre_releases_is_no_release_yet(self):
        gh, out, log = FakeIndexGitHub({"maria/casa": {"releases": [_release("v1.0.0", "0.19.0", prerelease=True)]}}), \
            build_index.Output(Path(tempfile.mkdtemp())), io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            failed, *_ = build_index.build_github(gh, out, {})  # type: ignore[arg-type]
        self.assertEqual((failed, out.entries), (1, []))
        self.assertIn("no release yet", log.getvalue())

    def test_an_earlier_release_that_cant_be_listed_is_left_out_alone(self):
        entries, log = self.run_index([
            _release("v3.0.0", "0.21.0"),
            {"tag": "v2.0.0", "manifest": {"min_securo_version": "0.20.0", "license": ""}},
            _release("v1.0.0", "0.19.0"),
        ])
        self.assertEqual(self.listed(entries), [("3.0.0", "0.21.0"), ("1.0.0", "0.19.0")])
        self.assertIn("v2.0.0: left out", log)

    def test_an_earlier_release_with_a_higher_version_is_not_listed(self):
        """A backport published after the author's Latest is no older release."""
        entries, _ = self.run_index([_release("v2.5.0", "0.20.0"), _release("v2.0.0", "0.21.0", latest=True)])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.21.0")])

    def test_the_latest_is_the_one_the_author_marked_latest(self):
        entries, _ = self.run_index([_release("v1.9.1", "0.19.0"), _release("v2.0.0", "0.21.0", latest=True)])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.21.0"), ("1.9.1", "0.19.0")])

    def test_pre_releases_after_the_latest_never_hide_it(self):
        betas = [_release(f"v3.0.{n}", "0.22.0", prerelease=True) for n in range(12)]
        entries, _ = self.run_index([*betas, _release("v2.0.0", "0.21.0"), _release("v1.0.0", "0.20.0")])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.21.0"), ("1.0.0", "0.20.0")])

    def test_releases_are_ordered_by_version_not_date(self):
        """v6 runs wherever v4 does and is newer: v4 is never needed."""
        entries, _ = self.run_index([_release("v7.0.0", "0.22.0"), _release("v4.0.0", "0.21.0"),
                                     _release("v6.0.0", "0.20.0")])
        self.assertEqual(self.listed(entries), [("7.0.0", "0.22.0"), ("6.0.0", "0.20.0")])

    def test_two_releases_with_one_version_are_listed_once(self):
        entries, _ = self.run_index([
            _release("v2.0.1", "0.20.0") | {"manifest": {"min_securo_version": "0.20.0", "version": "2.0.0"}},
            _release("v2.0.0", "0.19.0"),
        ])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.20.0")])

    def test_an_earlier_release_whose_code_cant_be_copied_is_left_out_alone(self):
        runtime = {"runtime": {"entrypoint": "plugin.main"}}
        broken = f"https://codeload.github.com/maria/casa/tar.gz/{FakeIndexGitHub.commit('maria/casa', 'v1.0.0')}"
        entries, log = self.run_index([
            {"tag": "v2.0.0", "manifest": {"min_securo_version": "0.21.0", **runtime}},
            {"tag": "v1.0.0", "manifest": {"min_securo_version": "0.20.0", **runtime}},
        ], broken=[broken])
        self.assertEqual(self.listed(entries), [("2.0.0", "0.21.0")])
        self.assertIn("v1.0.0: left out", log)
        self.assertEqual(list(self.state), ["maria/casa"])  # still known: its first-seen date and stars stay

    def test_an_earlier_release_costs_api_calls_only_when_listed(self):
        releases = [_release("v10.0.0", "0.22.0")] + [_release(f"v{n}.0.0", "0.22.0") for n in range(9, 0, -1)]
        self.run_index(releases)
        api = [url for url in self.gh.asked if not url.startswith("https://raw.githubusercontent.com/")]
        self.assertEqual(len(api), 4, api)  # latest, its commit, its README, the list of releases

    def test_at_most_a_few_releases_are_listed(self):
        releases = [_release(f"v{n}.0.0", f"0.{n}.0") for n in range(20, 10, -1)]
        entries, _ = self.run_index(releases)
        self.assertEqual(len(entries), build_index.RELEASES_KEPT)
        self.assertEqual(entries[0]["version"], "20.0.0")

    def test_the_latest_release_comes_first_for_a_securo_that_reads_only_one(self):
        gh, out = FakeIndexGitHub({
            "zeca/b": {"releases": [_release("v2.0.0", "0.21.0"), _release("v1.0.0", "0.20.0")]},
            "ana/a": {"releases": [_release("v9.0.0", "0.22.0"), _release("v8.0.0", "0.19.0")]},
        }), build_index.Output(Path(tempfile.mkdtemp()))
        with contextlib.redirect_stdout(io.StringIO()):
            build_index.build_github(gh, out, {})  # type: ignore[arg-type]
        index = json.loads(out.write({}).read_text())
        self.assertEqual([(e["id"], e["version"]) for e in index["plugins"]],
                         [("ana/a", "9.0.0"), ("ana/a", "8.0.0"), ("zeca/b", "2.0.0"), ("zeca/b", "1.0.0")])

    def test_revoking_a_plugin_revokes_every_release(self):
        gh, out = FakeIndexGitHub({"maria/casa": {"releases": [_release("v2.0.0", "0.21.0"), _release("v1.0.0", "0.20.0")]}}), \
            build_index.Output(Path(tempfile.mkdtemp()))
        with contextlib.redirect_stdout(io.StringIO()):
            build_index.build_github(gh, out, {})  # type: ignore[arg-type]
        index = json.loads(out.write({"maria/casa": "Matches far too much"}).read_text())
        self.assertEqual([e.get("revoked") for e in index["plugins"]], [True, True])

    def test_an_earlier_release_matching_the_hidden_list_is_left_out_without_a_trace(self):
        entries, log = self.run_index([
            _release("v2.0.0", "0.21.0"),
            {"tag": "v1.0.0", "manifest": {"min_securo_version": "0.20.0", "description": "Made by ACME"}},
        ], rules="acme")
        self.assertEqual(self.listed(entries), [("2.0.0", "0.21.0")])
        self.assertNotIn("v1.0.0", log)


class ReleaseNotes(unittest.TestCase):
    """What each release changed, for people with an older one installed (securo#2455)."""

    def run_index(self, releases: list[dict], rules: str = "", **repo) -> tuple[list[dict], list[dict] | None, str]:
        self.gh, out, log = FakeIndexGitHub({"maria/casa": {"releases": releases, **repo}}), \
            build_index.Output(Path(tempfile.mkdtemp())), io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            failed, *_ = build_index.build_github(  # type: ignore[arg-type]
                self.gh, out, {}, build_index.load_hidden(rules))
        self.assertEqual(failed, 0, log.getvalue())
        if "release_notes" not in out.entries[0]:
            self.assertEqual([p.name for p in out.v1.rglob("release-notes/*")], [])
            return out.entries, None, log.getvalue()
        body = (out.v1 / out.entries[0]["release_notes"]).read_bytes()
        self.assertEqual(hashlib.sha256(body).hexdigest(), out.entries[0]["release_notes_sha256"])
        return out.entries, json.loads(body), log.getvalue()

    def test_every_release_is_there_newest_first_even_one_with_no_entry_of_its_own(self):
        entries, notes, _ = self.run_index([
            _release("v0.6.0", "0.20.0", body="Adds rules.\r\n", published_at="2026-12-03T10:00:00Z"),
            _release("v0.4.0", "0.20.0", body="Fixes a crash."), _release("v0.5.0", "0.20.0"),
        ])
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["release_notes"], "release-notes/maria--casa.json")
        self.assertEqual(notes, [
            {"version": "0.6.0", "release": "v0.6.0", "published_at": "2026-12-03T10:00:00Z", "notes": "Adds rules."},
            {"version": "0.5.0", "release": "v0.5.0", "published_at": None, "notes": ""},
            {"version": "0.4.0", "release": "v0.4.0", "published_at": None, "notes": "Fixes a crash."},
        ])

    def test_every_entry_of_the_plugin_names_the_same_file(self):
        entries, _, _ = self.run_index([_release("v2.0.0", "0.21.0", body="Two."), _release("v1.0.0", "0.20.0")])
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["release_notes_sha256"], entries[1]["release_notes_sha256"])

    def test_a_plugin_whose_releases_say_nothing_has_no_file(self):
        _, notes, _ = self.run_index([_release("v2.0.0", "0.20.0", body="  \n"), _release("v1.0.0", "0.20.0")])
        self.assertIsNone(notes)

    def test_drafts_and_pre_releases_are_left_out(self):
        _, notes, _ = self.run_index([
            _release("v3.0.0", "0.20.0", body="Draft.", draft=True),
            _release("v2.1.0", "0.20.0", body="Beta.", prerelease=True), _release("v2.0.0", "0.20.0", body="Two."),
        ])
        self.assertEqual([n["version"] for n in notes or []], ["2.0.0"])

    def test_a_release_matching_the_hidden_list_is_left_out(self):
        _, notes, _ = self.run_index([
            _release("v2.0.0", "0.20.0", body="Two."),
            {"tag": "v1.0.0", "body": "One.", "manifest": {"description": "Made by ACME"}},
        ], rules="acme")
        self.assertEqual([n["version"] for n in notes or []], ["2.0.0"])

    def test_two_releases_with_one_version_are_there_once(self):
        _, notes, _ = self.run_index([
            _release("v2.0.0", "0.20.0", body="Two."),
            {"tag": "v1.0.1", "body": "Again.", "manifest": {"version": "1.0.0"}}, _release("v1.0.0", "0.20.0", body="One."),
        ])
        self.assertEqual([(n["version"], n["notes"]) for n in notes or []], [("2.0.0", "Two."), ("1.0.0", "Again.")])

    def test_the_oldest_are_dropped_when_the_file_is_too_large(self):
        long = "x" * (build_index.MAX_NOTES_BYTES // 3)
        _, notes, log = self.run_index([_release(f"v{n}.0.0", "0.20.0", body=long) for n in range(5, 0, -1)])
        self.assertEqual([n["version"] for n in notes or []], ["5.0.0", "4.0.0"])
        self.assertIn("3 oldest", log)

    def test_the_notes_cost_no_api_call(self):
        self.run_index([_release(f"v{n}.0.0", "0.20.0", body="Notes.") for n in range(9, 0, -1)])
        api = [url for url in self.gh.asked if not url.startswith("https://raw.githubusercontent.com/")]
        self.assertEqual(len(api), 4, api)  # latest, its commit, its README, the list of releases


if __name__ == "__main__":
    unittest.main()
