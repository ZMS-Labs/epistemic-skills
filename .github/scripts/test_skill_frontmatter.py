"""Cross-check discovery text and the boundary between source and host listings."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

import build_openai_bundles as bundles
import check_description_budget as budget
import check_loaded_descriptions as captures


class FrontmatterTests(unittest.TestCase):
    def test_kimi_paths_work_without_checkout_links(self):
        repository = budget.REPO_ROOT
        package = repository / "plugins" / "epistemic-skills"
        for root in (repository, package):
            with self.subTest(root=root):
                manifest = json.loads((root / ".kimi-plugin/plugin.json").read_bytes())
                for key in ("skills", "agents"):
                    # Do not resolve aliases. A copied alias can still point
                    # into the original checkout or be an ordinary file.
                    self.assertEqual(root / manifest.get(key, ""), package / key)
                self.assertTrue((package / "agents/gauntlet-adversary.md").is_file())
                self.assertTrue((package / "skills/gauntlet/scripts/materialize_role.py").is_file())
                [hook] = manifest["hooks"]
                self.assertEqual(hook["event"], "PreToolUse")
                script = package / "contracts/mission-custody/custody_hook.py"
                self.assertTrue(script.is_file())
                self.assertEqual(hook["command"],
                                 f"python ./{script.relative_to(root).as_posix()} --harness kimi")

    def test_discovery_readers_agree(self):
        sizes = budget.measure(budget.SKILLS_ROOT)
        listings = captures.packaged_descriptions()
        self.assertEqual(set(listings), set(sizes))
        files = {name: budget.SKILLS_ROOT / name / "SKILL.md" for name in sizes}
        bridge = budget.REPO_ROOT / bundles.CHATGPT_TEMPLATE
        for name, path in [*files.items(), ("epistemic-skills", bridge)]:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                front = bundles.FRONTMATTER.match(text)
                self.assertIsNotNone(front)
                metadata = yaml.safe_load(front.group(1))
                self.assertIsInstance(metadata, dict)
                self.assertEqual(metadata.get("name"), name)
                description = metadata.get("description")
                self.assertIsInstance(description, str)
                self.assertTrue(description.strip())
                self.assertEqual(bundles.parse_skill_frontmatter(path), (name, description))
                if path != bridge:
                    self.assertEqual(description, listings[name])
                    self.assertEqual(len(description.encode("utf-8")), sizes[name])


class CaptureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.skills = self.root / "skills"
        self.skill = self.skills / "sample" / "SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text("---\nname: sample\ndescription: Use café.\n---\n", encoding="utf-8")
        self.row = {"name": "sample", "description": "Use café."}

    def check_listing(self, data, expected, *, suffix=".json", plugin=False):
        capture = self.root / ("listing" + suffix)
        capture.write_text(json.dumps(data) if suffix == ".json" else data, encoding="utf-8")
        output = io.StringIO()
        with (
            patch.object(captures, "SKILLS", self.skills),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            args = ["--require-capture", "--capture", str(capture)]
            status = captures.main(args + (["--codex-plugin"] if plugin else []))
        self.assertEqual(status, expected, output.getvalue())
        return output.getvalue()

    def check_prompt(self, data, expected):
        output = io.StringIO()
        raw = data if isinstance(data, str) else json.dumps(data)
        with (
            patch.object(captures, "SKILLS", self.skills),
            patch.object(captures.sys, "stdin", io.TextIOWrapper(io.BytesIO(raw.encode()))),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            code = captures.main(["--codex-prompt", str(self.root)])
        self.assertEqual(code, expected, output.getvalue())
        self.assertNotIn(str(self.root), output.getvalue())
        self.assertNotIn("PRIVATE", output.getvalue())
        return output.getvalue()

    def prompt(self):
        return (
            "<skills_instructions>\n## Skills\n"
            "### Skill roots\n- `r0` = `/PRIVATE/addons`\n"
            f"- `r2` = `{self.skills}`\n"
            "### Available skills\n"
            "- another: PRIVATE (file: r0/another/SKILL.md)\n"
            "- epistemic-skills:sample: Use café. (file: r2/sample/SKILL.md)\n"
            "</skills_instructions>"
        )

    @staticmethod
    def message(text, role="developer", kind="input_text"):
        return {"type": "message", "role": role, "content": [{"type": kind, "text": text}]}

    def test_prompt_is_distinct_from_inventory_and_private_input_stays_local(self):
        block = self.prompt()
        other = self.message("PRIVATE", role="user")
        self.check_prompt([{"type": "additional_tools", "role": "developer", "tools": []},
                           other, self.message(block)], 0)
        clipped = block.replace("Use café.", "Use caf")
        self.assertIn("DESCRIPTION_MISMATCH", self.check_prompt(
            [self.message(block, "user"), self.message(clipped)], 1))
        self.assertIn("DROPPED_DESCRIPTION", self.check_prompt(
            [self.message(block.replace("Use café.", ""))], 1))
        missing = "\n".join(line for line in block.splitlines() if "epistemic-skills:" not in line)
        self.assertIn("MISSING_LOADED", self.check_prompt([self.message(missing)], 1))

    def test_prompt_requires_one_unambiguous_local_catalog(self):
        block = self.prompt()
        duplicate = block.splitlines()[-2]
        def extra(line):
            return block.replace(duplicate, duplicate + "\n" + line)
        invalid = [
            block.replace("file: r2/", "file: r0/"),
            block.replace("r2/sample/", "r2/PRIVATE/"),
            block.replace("r2/sample/", "r2/../sample/"),
            block.replace(str(self.skills), "/PRIVATE/same-name/skills"),
            block.replace("`r0`", "`r2`"),
            block.replace("/PRIVATE/addons", str(self.skills)),
            block.replace("### Available skills", "PRIVATE"),
            block.replace("</skills_instructions>", ""),
            block.replace("epistemic-skills:sample:", "epistemic-skills:sample"),
            block.replace("SKILL.md)", "SKILL.md) PRIVATE"),
            extra(duplicate), extra(duplicate.replace("sample", "private-new")),
        ]
        for bad in invalid:
            with self.subTest(bad=bad):
                self.check_prompt([self.message(bad)], 1)
        for data in ([], "invalid PRIVATE", '{"PRIVATE":1,"PRIVATE":2}', [None], [self.row],
                     [self.message(block, "user")], [self.message(block, kind="output_text")],
                     [{"type": "message", "role": "developer", "content": None}],
                     [dict(self.message(block), type="additional_tools")],
                     [self.message(block), self.message(block)]):
            with self.subTest(data=data):
                self.check_prompt(data, 1)

    def test_prompt_checker_uses_the_sibling_reader_in_isolated_python(self):
        run = subprocess.run(
            [sys.executable, "-IB", captures.__file__, "--codex-prompt", str(self.root)],
            input=b"[]", cwd=self.root, capture_output=True, timeout=20,
        )
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, b"")
        self.assertTrue(run.stderr.startswith(b"PROMPT_UNVERIFIED:"), run.stderr)

    def test_prompt_and_listing_require_distinct_inputs(self):
        for other in (["--codex-plugin"], ["--require-capture"], ["--capture", "file.json"], ["--self-test"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                captures.main(["--codex-prompt", str(self.root), *other])
            self.assertEqual(error.exception.code, 2)

    def test_build_index_and_extracted_rows_are_not_host_observations(self):
        files = {self.skill: self.skill.read_bytes()}
        records = bundles.discover_skills(self.root, files)
        index = json.loads(bundles.render_index(
            records, "local", package_tree_sha256=bundles.tree_sha256(self.root, files)))
        for data in (index, index["skills"], {"skills": index["skills"]},
                     {"schema": index["schema"], "skills": [self.row]},
                     {"source": index["source"], "skills": [self.row]}):
            with self.subTest(data=data):
                self.assertIn("PACKAGE_INDEX", self.check_listing(data, 1))

    def test_duplicate_json_keys_cannot_hide_a_discrepancy(self):
        capture = self.root / "listing.json"
        capture.write_text(
            '[{"name": "sample", "description": "", "description": "Use café."}]',
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            captures.load_capture(capture)

    def test_supported_listing_formats(self):
        self.check_listing([self.row], 0)
        self.check_listing({"skills": [dict(self.row, path="sample/SKILL.md")], "host": "sample"}, 0)
        self.check_listing("sample\tUse café.\n", 0, suffix=".tsv")
        self.check_listing("# Capture\nsample|Use café.\n", 0, suffix=".txt")

    def test_plugin_listing_requires_qualified_enabled_unique_entries(self):
        row = dict(self.row, name="epistemic-skills:sample", enabled=True,
                   pluginId="epistemic-skills@epistemic-skills")
        self.check_listing([row], 0, plugin=True)
        self.check_listing({"skills": [row], "errors": []}, 0, plugin=True)
        for errors in (["cannot read another file"], False, None, "invalid"):
            self.check_listing({"skills": [row], "errors": errors}, 1, plugin=True)
        self.check_listing([row], 1)
        self.check_listing([dict(self.row, enabled=False)], 1)
        self.check_listing("sample|Use café.", 1, suffix=".txt", plugin=True)
        for rows in ([row, row], [self.row], [dict(row, pluginId="elsewhere")],
                     [dict(row, name="sample")], [dict(row, enabled=False)],
                     [dict(row, enabled=1)], [dict(row, description="Use")],
                     [{k: v for k, v in row.items() if k != "enabled"}],
                     [row, dict(row, name="epistemic-skills:unexpected")]):
            with self.subTest(rows=rows):
                self.check_listing(rows, 1, plugin=True)

    def test_self_test_cannot_replace_a_required_capture(self):
        for args in (["--codex-plugin"], ["--capture", "missing.json"], ["--require-capture"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                captures.main(["--self-test", *args])
            self.assertEqual(error.exception.code, 2)

    def test_partial_or_empty_package_cannot_pass(self):
        other = self.skills / "other" / "SKILL.md"
        other.parent.mkdir()
        for text in ("no frontmatter", "---\nname: other\n---\n",
                     "---\nname: other\ndescription: ''\n---\n",
                     "---\nname: sample\ndescription: Use café.\n---\n",
                     "---\nname: other\ndescription: A\ndescription: B\n---\n"):
            with self.subTest(text=text):
                other.write_text(text, encoding="utf-8")
                self.assertIn("PACKAGE_INVALID", self.check_listing([self.row], 1))
        self.skills = other.parent / "empty"
        self.skills.mkdir()
        self.assertIn("PACKAGE_INVALID", self.check_listing([self.row], 1))
        self.assertTrue(captures.compare({}, {}))


if __name__ == "__main__":
    unittest.main()
