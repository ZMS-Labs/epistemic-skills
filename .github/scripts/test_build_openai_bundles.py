#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("build_openai_bundles.py")


def load_builder():
    spec = importlib.util.spec_from_file_location("build_openai_bundles", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def skill_text(name: str, description: str = "Use when this fixture applies.") -> str:
    return f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n"


def write_fixture(root: Path) -> None:
    package = root / "plugins" / "epistemic-skills"
    (root / ".agents" / "plugins").mkdir(parents=True)
    (package / ".codex-plugin").mkdir(parents=True)
    (root / "packaging" / "openai" / "chatgpt-skill").mkdir(parents=True)
    (package / "contracts").mkdir(parents=True)
    for name in ("alpha", "beta"):
        target = package / "skills" / name
        target.mkdir(parents=True)
        (target / "SKILL.md").write_text(skill_text(name), encoding="utf-8")
        (target / "reference.md").write_text(f"reference for {name}\n", encoding="utf-8")
    (package / "contracts" / "schema.json").write_text('{"type":"object"}\n', encoding="utf-8")
    schema = Path("contracts/skill-run-ledger.schema.json")
    (package / schema).write_bytes((SCRIPT.parents[2] / "plugins/epistemic-skills" / schema).read_bytes())
    (package / ".codex-plugin" / "plugin.json").write_text(
        json.dumps({"name": "epistemic-skills", "version": "0.0.0", "skills": "./skills/"}) + "\n",
        encoding="utf-8",
    )
    (root / ".agents" / "plugins" / "marketplace.json").write_text(
        json.dumps({
            "name": "epistemic-skills",
            "plugins": [{
                "name": "epistemic-skills",
                "source": {"source": "local", "path": "./plugins/epistemic-skills"},
            }],
        }) + "\n",
        encoding="utf-8",
    )
    (root / "packaging" / "openai" / "chatgpt-skill" / "SKILL.md").write_text(
        "---\nname: epistemic-skills\ndescription: Dynamic fixture bridge.\n---\n\n# Bridge\n",
        encoding="utf-8",
    )
    (root / "LICENSE").write_text("fixture license\n", encoding="utf-8")
    (package / "LICENSE").write_bytes((root / "LICENSE").read_bytes())


class OpenAIBundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        write_fixture(self.root)
        self.builder = load_builder()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def build(self, destination: str = "dist"):
        return self.builder.build_bundles(
            repo_root=self.root,
            out_dir=self.root / destination,
            source_revision="fixture-sha",
        )

    def read_json_from_zip(self, archive: Path, member: str) -> dict:
        with zipfile.ZipFile(archive) as bundle:
            return json.loads(bundle.read(member).decode("utf-8"))

    def test_discovers_added_skill_without_inventory_edit(self) -> None:
        first = self.build("first")
        first_index = self.read_json_from_zip(
            first.chatgpt_skill,
            "epistemic-skills/skill-index.json",
        )
        self.assertEqual(["alpha", "beta"], [item["name"] for item in first_index["skills"]])

        gamma = self.root / "plugins" / "epistemic-skills" / "skills" / "gamma"
        gamma.mkdir()
        (gamma / "SKILL.md").write_text(skill_text("gamma"), encoding="utf-8")

        second = self.build("second")
        second_index = self.read_json_from_zip(
            second.chatgpt_skill,
            "epistemic-skills/skill-index.json",
        )
        self.assertEqual(
            ["alpha", "beta", "gamma"],
            [item["name"] for item in second_index["skills"]],
        )
        self.assertEqual(3, second_index["skill_count"])

    def test_rejects_unindexed_skill_entries(self) -> None:
        package = self.root / self.builder.CANONICAL_PACKAGE
        # A case-insensitive filesystem may merge this alias into the existing root.
        self.assertTrue(self.builder.is_unindexed_skill(Path("Skills/gamma/SKILL.md")))
        self.assertFalse(self.builder.is_unindexed_skill(Path("examples/skills/demo/SKILL.md")))
        for name in (
            "skills/alpha/reference/helper/SKILL.md", "skills/fixtures/demo/SKILL.md",
            "skills/SKILL.md", "skills/alpha/sample/Skill.md", "skills/gamma/skill.md",
            "skills/.hidden/SKILL.md",
        ):
            with self.subTest(name=name):
                path = package / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(skill_text(path.parent.name), encoding="utf-8")
                try:
                    with self.assertRaisesRegex(self.builder.BundleError, "UNEXPECTED_SKILL_PATH") as caught:
                        self.build()
                    self.assertIn(name, str(caught.exception))
                finally:
                    path.unlink()

    def test_build_is_byte_deterministic_for_same_inputs(self) -> None:
        first = self.build("first")
        second = self.build("second")
        self.assertEqual(first.chatgpt_skill.read_bytes(), second.chatgpt_skill.read_bytes())
        self.assertEqual(first.openai_plugin.read_bytes(), second.openai_plugin.read_bytes())
        self.assertEqual(first.checksums.read_text(), second.checksums.read_text())

    def test_metadata_must_survive_a_yaml_reader(self) -> None:
        # An embedded ": " made a published plain description invalid YAML.
        path = self.root / "SKILL.md"
        for raw in ("Use for this: review it.", "Use only # here", "Use it:\tthen check",
                    "Use it.\ndescription: Second description."):
            with self.subTest(raw=raw), self.assertRaises(self.builder.BundleError):
                self.builder.parse_skill_frontmatter(path, skill_text("alpha", raw).encode())
        for plain in ("Use for this: review it.", "Use only # here", "See https://example.com"):
            content = skill_text("alpha", json.dumps(plain)).encode()
            self.assertEqual(("alpha", plain), self.builder.parse_skill_frontmatter(path, content))
        nested = skill_text("alpha", "Use this.\nmetadata:\n  description: nested")
        self.assertEqual(("alpha", "Use this."), self.builder.parse_skill_frontmatter(path, nested.encode()))

    def test_private_state_cannot_change_either_bundle_or_its_index(self) -> None:
        package = self.root / self.builder.CANONICAL_PACKAGE
        before = self.build("before")
        for name in (
            "skills/alpha/runs/ledger.jsonl", "skills/alpha/runs/adjudication.log",
            "skills/alpha/runs/session/README.md", "pilot/runs/private.example.jsonl",
            "skills/alpha/LOCAL.md", "skills/alpha/nested/LOCAL.md",
            "skills/alpha/.ledger/entries.jsonl", "skills/alpha/outputs/report.md",
            "skills/alpha/outputs/session/SKILL.md",
            "skills/alpha/.staging/data", "skills/beta/__pycache__/x.pyc",
            "skills/.pytest_cache/SKILL.md", "missions/checkpoint.json",
            ".epistemic-events/outcome.json", "artifacts/uat/live/screenshots/page.png",
        ):
            path = package / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("private runtime data", encoding="utf-8")
        after = self.build("after")
        self.assertEqual(before.chatgpt_skill.read_bytes(), after.chatgpt_skill.read_bytes())
        self.assertEqual(before.openai_plugin.read_bytes(), after.openai_plugin.read_bytes())
        self.assertEqual(before.checksums.read_bytes(), after.checksums.read_bytes())

    def test_run_files_need_a_public_name_and_an_indexed_owner(self) -> None:
        package = self.root / self.builder.CANONICAL_PACKAGE
        before = self.build("before")
        for name in (
            "skills/alpha/runs/notes.example.jsonl",
            "skills/alpha/runs/Ledger.example.jsonl",
            "skills/unindexed/runs/ledger.example.jsonl",
            "skills/unindexed/runs/README.md",
        ):
            path = package / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('{"synthetic_control":true}\n', encoding="utf-8")
        after = self.build("after")
        for archive in ("chatgpt_skill", "openai_plugin", "checksums"):
            with self.subTest(archive=archive):
                self.assertEqual(getattr(before, archive).read_bytes(), getattr(after, archive).read_bytes())
        # A case-insensitive filesystem may merge these aliases into the originals.
        for name in ("Skills/alpha/runs/README.md", "skills/alpha/Runs/ledger.example.jsonl"):
            with self.subTest(name=name):
                self.assertFalse(self.builder.is_package_source(Path(name)))

    def example(self) -> str:
        return json.dumps(dict(schema="skill-run@1", ts="2026-08-07T00:00:00Z", skill="alpha",
                               decision="declined", discipline_engaged=None, action_changed=False,
                               example=True))

    def test_public_filename_alone_cannot_mark_a_run_synthetic(self) -> None:
        example = self.root / self.builder.CANONICAL_PACKAGE / "skills/alpha/runs/ledger.example.jsonl"
        example.parent.mkdir()
        marked = self.example()
        for index, raw in enumerate((
            "", marked + "\n" + marked.replace(', "example": true', ''),
            marked.replace('true}', 'false}'), marked.replace('true}', 'false, "example": true}'),
            marked.replace('alpha', 'beta'), "unreadable control",
        )):
            with self.subTest(case=index):
                example.write_text(raw, encoding="utf-8")
                with self.assertRaisesRegex(self.builder.BundleError, "INVALID_RUN_EXAMPLE") as caught:
                    self.build("bad")
                self.assertNotIn(raw or "private", str(caught.exception))
                self.assertFalse((self.root / "bad").exists())

    def test_invalid_run_stops_cli_before_output(self) -> None:
        scripts = self.root / ".github/scripts"
        scripts.mkdir(parents=True)
        for name in (SCRIPT.name, "check_skill_run_ledger.py"):
            (scripts / name).write_bytes(SCRIPT.with_name(name).read_bytes())
        example = self.root / self.builder.CANONICAL_PACKAGE / "skills/alpha/runs/ledger.example.jsonl"
        example.parent.mkdir()
        example.write_text('{"test-control":true}\n', encoding="utf-8")
        for args in (["--check"], ["--out-dir", "dist"]):
            run = subprocess.run([sys.executable, "-IBS", scripts / SCRIPT.name, *args],
                                 cwd=self.root, capture_output=True, timeout=15)
            self.assertEqual(1, run.returncode)
            self.assertIn(b"INVALID_RUN_EXAMPLE", run.stderr)
            self.assertNotIn(b"test-control", run.stderr)
            self.assertNotIn(b"Traceback", run.stderr)
            self.assertFalse((self.root / "dist").exists())

    def test_index_distinguishes_changes_outside_all_skills_at_the_same_revision(self):
        def index(build):
            a = self.read_json_from_zip(build.chatgpt_skill, "epistemic-skills/skill-index.json")
            b = self.read_json_from_zip(build.openai_plugin, "epistemic-skills-openai/BUNDLE-INDEX.json")
            self.assertEqual(a, b)
            return a

        first = index(self.build("first"))
        shared = self.root / self.builder.CANONICAL_PACKAGE / "contracts/schema.json"
        shared.write_bytes(b'{"type":"string"}\n')
        second = index(self.build("second"))
        self.assertEqual(first["skills"], second["skills"])
        self.assertEqual(first["source"]["revision"], second["source"]["revision"])
        self.assertNotEqual(first["source"]["package_tree_sha256"],
                            second["source"]["package_tree_sha256"])

    def test_tree_hashes_cover_the_public_examples_and_overlay(self) -> None:
        package = self.root / self.builder.CANONICAL_PACKAGE
        overlay = Path("skills/decision-ledger/LOCAL.md")
        examples = [
            "skills/alpha/runs/ledger.example.jsonl", "skills/alpha/runs/README.md",
            "skills/alpha/evals/fixtures/app/.ledger/entries.jsonl",
            "skills/alpha/reference/helper/SKILL.md.txt",
            "skills/alpha/reference/helper/METHOD.md",
        ]
        for name in examples:
            path = package / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.example() if name.endswith("/ledger.example.jsonl") else "synthetic",
                            encoding="utf-8")
        (package / overlay).parent.mkdir()
        (package / overlay).with_name("SKILL.md").write_text(
            skill_text("decision-ledger"), encoding="utf-8")
        (package / overlay).write_bytes(
            (SCRIPT.parents[2] / self.builder.CANONICAL_PACKAGE / overlay).read_bytes())
        result = self.build()
        for path, prefix, index in [
            (result.chatgpt_skill, "epistemic-skills/package/", "epistemic-skills/skill-index.json"),
            (result.openai_plugin, "epistemic-skills-openai/plugins/epistemic-skills/",
             "epistemic-skills-openai/BUNDLE-INDEX.json"),
        ]:
            with zipfile.ZipFile(path) as archive:
                for name in examples + [overlay.as_posix()]:
                    self.assertIn(prefix + name, archive.namelist())
                document = json.loads(archive.read(index))
                expected = {prefix: document["source"]["package_tree_sha256"]}
                for skill in document["skills"]:
                    expected[prefix + "skills/" + skill["name"] + "/"] = skill["tree_sha256"]
                for directory, claimed in expected.items():
                    tree = hashlib.sha256()
                    for member in sorted(archive.namelist()):
                        if member.startswith(directory):
                            tree.update(member.removeprefix(directory).encode() + b"\0")
                            tree.update(hashlib.sha256(archive.read(member)).digest() + b"\n")
                    self.assertEqual(tree.hexdigest(), claimed)

        (package / overlay).write_text("local edits", encoding="utf-8")
        with self.assertRaisesRegex(self.builder.BundleError, "UNREVIEWED_OVERLAY"):
            self.build("private")

    def test_chatgpt_skill_wraps_the_complete_canonical_package(self) -> None:
        result = self.build()
        with zipfile.ZipFile(result.chatgpt_skill) as bundle:
            names = set(bundle.namelist())
        self.assertIn("epistemic-skills/SKILL.md", names)
        self.assertIn("epistemic-skills/skill-index.json", names)
        self.assertIn("epistemic-skills/package/skills/alpha/SKILL.md", names)
        self.assertIn("epistemic-skills/package/skills/beta/reference.md", names)
        self.assertIn("epistemic-skills/package/contracts/schema.json", names)

    def test_plugin_bundle_preserves_marketplace_and_package_layout(self) -> None:
        result = self.build()
        with zipfile.ZipFile(result.openai_plugin) as bundle:
            names = set(bundle.namelist())
        self.assertIn("epistemic-skills-openai/.agents/plugins/marketplace.json", names)
        self.assertIn(
            "epistemic-skills-openai/plugins/epistemic-skills/.codex-plugin/plugin.json",
            names,
        )
        self.assertIn(
            "epistemic-skills-openai/plugins/epistemic-skills/skills/alpha/SKILL.md",
            names,
        )
        self.assertIn("epistemic-skills-openai/BUNDLE-INDEX.json", names)

    def test_compare_installed_covers_both_layouts_and_the_whole_package(self) -> None:
        build = self.build()
        installed = self.root / "installed"
        shutil.copytree(self.root / self.builder.CANONICAL_PACKAGE, installed)
        for archive in (build.openai_plugin, build.chatgpt_skill):
            with self.subTest(name=archive.name):
                check = self.builder.compare_installed(archive, installed)
                self.assertTrue(check["match"])
                self.assertEqual(check["archive_sha256"], hashlib.sha256(archive.read_bytes()).hexdigest())
                self.assertEqual(check["matching"], len([p for p in installed.rglob("*") if p.is_file()]))
        # Neither a version nor a skill description changed.
        body = installed / "skills/alpha/SKILL.md"
        body.write_bytes(body.read_bytes().replace(b"# alpha", b"# wrong"))
        (installed / "contracts/schema.json").unlink()
        changed = self.builder.compare_installed(build.chatgpt_skill, installed)
        self.assertFalse(changed["match"])
        self.assertEqual(changed["changed"], ["skills/alpha/SKILL.md"])
        self.assertEqual(changed["missing"], ["contracts/schema.json"])

    def test_compare_checks_declared_package_digest_and_accepts_legacy_indexes(self):
        build = self.build()
        package = self.root / self.builder.CANONICAL_PACKAGE
        copy = self.root / "copy.zip"
        index = "epistemic-skills/skill-index.json"
        with zipfile.ZipFile(build.chatgpt_skill) as source:
            files = {name: source.read(name) for name in reversed(source.namelist())}
        legacy = json.loads(files[index])
        del legacy["source"]["package_tree_sha256"]
        for name, change in [
            ("shared file", {"epistemic-skills/package/contracts/schema.json": b"{}"}),
            ("bad index", {index: b"not json"}),
            ("legacy", {index: json.dumps(legacy).encode()}),
            ("reordered", {}),
        ]:
            with self.subTest(name=name):
                with zipfile.ZipFile(copy, "w") as target:
                    for member, data in (files | change).items():
                        target.writestr(member, data)
                if name in {"legacy", "reordered"}:
                    self.assertTrue(self.builder.compare_installed(copy, package)["match"])
                else:
                    with self.assertRaisesRegex(self.builder.BundleError, "REFERENCE_INVALID"):
                        self.builder.compare_installed(copy, package)

    def test_installed_extras_are_counted_without_reading_or_naming_them(self) -> None:
        archive = self.build().openai_plugin
        installed = self.root / self.builder.CANONICAL_PACKAGE
        private = installed / "skills/beta/runs"
        private.mkdir()
        (private / "not-public.jsonl").write_text("private note")
        (installed / "local.tmp").write_text("other private note")
        with mock.patch.object(Path, "read_bytes", autospec=True, side_effect=Path.read_bytes) as reads:
            check = self.builder.compare_installed(archive, installed)
        self.assertFalse(check["match"])
        self.assertEqual(check["unexpected"], 2)
        self.assertEqual(check["missing"], [])
        self.assertEqual(check["changed"], [])
        for call in reads.call_args_list:
            self.assertNotIn("not-public", str(call))
            self.assertNotIn("local.tmp", str(call))
        self.assertNotIn("private", json.dumps(check))
        self.assertNotIn("local.tmp", json.dumps(check))
        self.assertEqual((private / "not-public.jsonl").read_text(), "private note")

    def test_link_cannot_supply_expected_files(self) -> None:
        archive = self.build().openai_plugin
        installed = self.root / self.builder.CANONICAL_PACKAGE
        original = installed / "skills/alpha"
        moved = self.root / "elsewhere"
        original.rename(moved)
        try:
            original.symlink_to(moved, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        check = self.builder.compare_installed(archive, installed)
        self.assertFalse(check["match"])
        self.assertEqual(check["unexpected"], 1)
        self.assertEqual(check["missing"], ["skills/alpha/SKILL.md", "skills/alpha/reference.md"])

    def test_compare_command_has_no_build_side_effects(self) -> None:
        archive = self.build("reference").openai_plugin
        installed = self.root / self.builder.CANONICAL_PACKAGE

        def run(*extra):
            return subprocess.run(
                [sys.executable, "-IB", SCRIPT, "--compare-installed", archive, installed, *extra],
                cwd=self.root, capture_output=True, text=True, timeout=15,
            )
        first = run()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertTrue(json.loads(first.stdout)["match"])
        for flags in (("--check",), ("--out-dir", "other"), ("--source-revision", "misleading")):
            self.assertEqual(run(*flags).returncode, 2)
        extra = installed / "extra"
        extra.mkdir()
        result = run()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["unexpected"], 1)
        self.assertFalse((self.root / "dist").exists())
        self.assertFalse((self.root / "other").exists())
        archive.write_bytes(b"not a ZIP")
        unavailable = run()
        self.assertEqual(unavailable.returncode, 2)
        self.assertEqual(unavailable.stdout, "")
        self.assertNotIn(str(self.root), unavailable.stderr)

    def test_comparison_requires_one_bundle_and_a_readable_installation(self) -> None:
        build = self.build()
        invalid = self.root / "other.zip"
        with zipfile.ZipFile(invalid, "w") as bundle:
            bundle.writestr("other", b"anything")
        with self.assertRaises(self.builder.BundleError):
            self.builder.compare_installed(invalid, self.root)
        with self.assertRaises(self.builder.BundleError):
            self.builder.compare_installed(build.openai_plugin, self.root / "absent")
        with zipfile.ZipFile(invalid, "w") as combined:
            for archive in [build.openai_plugin, build.chatgpt_skill]:
                with zipfile.ZipFile(archive) as z:
                    for name in z.namelist():
                        combined.writestr(name, z.read(name))
        with self.assertRaises(self.builder.BundleError):
            self.builder.compare_installed(invalid, self.root)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX special file")
    def test_special_file_is_never_opened(self) -> None:
        archive = self.build().openai_plugin
        installed = self.root / self.builder.CANONICAL_PACKAGE
        path = installed / "skills/alpha/SKILL.md"
        path.unlink()
        os.mkfifo(path)
        result = subprocess.run(
            [sys.executable, "-IB", SCRIPT, "--compare-installed", archive, installed],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["missing"], ["skills/alpha/SKILL.md"])

    def test_package_and_root_license_stay_together(self) -> None:
        package = self.root / self.builder.CANONICAL_PACKAGE
        license_file = package / "LICENSE"
        result = self.build("same")
        for archive, prefix, folder in [
            (result.chatgpt_skill, "epistemic-skills", "package"),
            (result.openai_plugin, "epistemic-skills-openai", "plugins/epistemic-skills"),
        ]:
            with zipfile.ZipFile(archive) as bundle:
                self.assertEqual(bundle.read(f"{prefix}/LICENSE"), bundle.read(f"{prefix}/{folder}/LICENSE"))
        license_file.write_text("inconsistent")
        with self.assertRaisesRegex(self.builder.BundleError, "LICENSE_MISMATCH"):
            self.build("different")
        license_file.unlink()
        with self.assertRaisesRegex(self.builder.BundleError, "LICENSE_MISMATCH"):
            self.build("absent")

    def test_preserves_yaml_single_quoted_apostrophe_in_description(self) -> None:
        target = self.root / "plugins" / "epistemic-skills" / "skills" / "alpha" / "SKILL.md"
        target.write_text(
            "---\nname: alpha\ndescription: 'Gauntlet''s ledger.'\n---\n\n# alpha\n",
            encoding="utf-8",
        )
        result = self.build()
        index = self.read_json_from_zip(result.chatgpt_skill, "epistemic-skills/skill-index.json")
        self.assertEqual("Gauntlet's ledger.", index["skills"][0]["description"])

    def test_rejects_skill_name_that_disagrees_with_directory(self) -> None:
        target = self.root / "plugins" / "epistemic-skills" / "skills" / "alpha" / "SKILL.md"
        target.write_text(skill_text("not-alpha"), encoding="utf-8")
        with self.assertRaisesRegex(self.builder.BundleError, "FRONTMATTER_NAME_MISMATCH"):
            self.build()

    def test_rejects_marketplace_source_that_bypasses_canonical_package(self) -> None:
        marketplace = self.root / ".agents" / "plugins" / "marketplace.json"
        payload = json.loads(marketplace.read_text(encoding="utf-8"))
        payload["plugins"][0]["source"]["path"] = "./copied-snapshot"
        marketplace.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(self.builder.BundleError, "MARKETPLACE_SOURCE_DRIFT"):
            self.build()


class ReplaySourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = SCRIPT.resolve().parents[2]
        if (not (root / ".git").exists() or
                subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"], cwd=root).strip() != b"false"):
            raise unittest.SkipTest("recording checks require full Git history")

    def probe(self, revision, code):
        key = "resolve/probe/evals/trigger-and-scope"
        result = subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("check_replay_sources.py")),
                                 "--show", key, "2026-08-04-v4-tier1", revision],
                                capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertEqual(result.stdout, "")
            return result.stderr
        return json.loads(result.stdout)[key]

    def test_recording_retains_the_public_copy_label(self):
        revision = "8b27503293ba8b6ad317d4d50db70ac663281cf4"
        record = self.probe(revision, 0)
        self.assertIs(record["public_copy"], True)
        self.assertRegex(record["guide_sha256"]["skills/resolve/probe/METHOD.md"], r"^[a-f0-9]{64}$")
        tree = subprocess.check_output(["git", "rev-parse", revision + "^{tree}"],
                                       cwd=SCRIPT.resolve().parents[2], encoding="ascii").strip()
        self.assertIn("must be a commit", self.probe(tree, 1))

    def test_a_later_commit_cannot_replace_the_recording_commit(self):
        later = "16b4708a1404b43efd4a1efdfda4065d0d9c6d9e"
        self.assertIn("already present", self.probe(later, 1))


class PackagedToolsTests(unittest.TestCase):
    def test_both_real_archives_work_without_the_checkout(self):
        builder = load_builder()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            files = builder.build_bundles(SCRIPT.parents[2], root, "test-tree")
            reference = None
            for path, prefix in (
                (files.chatgpt_skill, "epistemic-skills/package"),
                (files.openai_plugin, "epistemic-skills-openai/plugins/epistemic-skills"),
            ):
                with self.subTest(archive=path.name):
                    with zipfile.ZipFile(path) as archive:
                        archive.extractall(root)
                    package = root / prefix
                    replay = subprocess.run(
                        [sys.executable, "-I", str(package / "evidence.py"), "--json"],
                        cwd=root, capture_output=True, encoding="utf-8", timeout=120,
                    )
                    report = json.loads(replay.stdout)
                    errors = [row for row in report.get("batteries", []) if "error" in row]
                    self.assertEqual(0, replay.returncode, (errors, report.get("error"), replay.stderr))
                    self.assertEqual(files.skill_count, report["skills"])
                    self.assertTrue(report["checks_passed"])
                    self.assertTrue(any(row["trial"] for row in report["batteries"]))
                    if reference is not None:
                        self.assertEqual(reference, report)
                    reference = report
                    lesson = subprocess.run(
                        [sys.executable, str(package / "examples/landing/demo.py"), "--json"],
                        cwd=root, capture_output=True, encoding="utf-8", timeout=30, check=True,
                    )
                    steps = json.loads(lesson.stdout)["steps"]
                    self.assertIn("REVERTED", [step["verdict"] for step in steps])
                    self.assertEqual("LANDED", steps[-1]["verdict"])
                    self.assertTrue(steps[-1]["restart"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
