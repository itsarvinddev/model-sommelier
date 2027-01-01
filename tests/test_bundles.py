"""Local checks for both distributable skills. No agent or model runs."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SCENARIOS = {"team-up": "evals.json", "model-sommelier": "routing-evals.json"}
LINK = re.compile(r"\]\(([^()\s]+)\)")


def read(path):
    return path.read_text(encoding="utf-8")


class BundleTests(unittest.TestCase):
    def test_distributed_files_exclude_personal_paths_and_session_links(self):
        private_locations = {
            "home directory": rb"(?:/(?:Users|home)/|[a-z]:[\\/]+Users[\\/]+)[\w.-]+[\\/]",
            "local session": rb"t3-thread://|thread_[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}",
            "checkout path": re.escape(str(ROOT).encode()),
        }
        for name in SCENARIOS:
            for path in (SKILLS / name).rglob("*"):
                if not path.is_file() or "__pycache__" in path.parts:
                    continue
                contents = path.read_bytes()
                with self.subTest(file=path.relative_to(SKILLS)):
                    for label, pattern in private_locations.items():
                        # Keep any private match out of the failure report.
                        if re.search(pattern, contents, re.I):
                            self.fail(f"Found a private {label} in a skill file")

    def test_standalone_skills_share_the_same_interruption_and_inventory_guides(self):
        team = SKILLS / "team-up/references"
        routing = SKILLS / "model-sommelier/references"
        self.assertEqual(read(team / "continuity.md"), read(routing / "continuity.md"))

        def catalog_section(path):
            return read(path).split("## Expand a local T3 shortlist\n")[1].split("\n## ")[0]

        team_guide = catalog_section(team / "harnesses.md")
        self.assertEqual(team_guide, catalog_section(routing / "t3-code.md"))
        self.assertIn("--include-legacy", team_guide)

    def test_portable_entry_points(self):
        for name in SCENARIOS:
            with self.subTest(skill=name):
                folder = SKILLS / name
                entry = read(folder / "SKILL.md")
                self.assertTrue(entry.startswith("---\n"))
                header, body = entry[4:].split("\n---\n", 1)
                self.assertTrue(body.strip())
                self.assertIn("name: " + name, header.splitlines())
                self.assertRegex(header, r"(?m)^description: \S.{0,1023}$")
                self.assertNotRegex(header, r"(?m)^(model|effort|context):")
                # Antigravity truncates longer bodies, dropping instructions at the end.
                self.assertLessEqual(len(body.encode("utf-8")), 24_000)
                linked = {urlsplit(link).path for link in LINK.findall(body)}
                for ref in (folder / "references").iterdir():
                    if ref.suffix in {".md", ".json"}:
                        self.assertIn(ref.relative_to(folder).as_posix(), linked)

    def test_local_links_and_headings(self):
        for folder in (ROOT, *(SKILLS / name for name in SCENARIOS)):
            files = [ROOT / "README.md", *ROOT.glob("docs/*.md")] if folder == ROOT else folder.rglob("*.md")
            for doc in files:
                for link in LINK.findall(read(doc)):
                    url = urlsplit(link)
                    if url.scheme:
                        continue
                    with self.subTest(doc=doc.relative_to(ROOT), link=link):
                        dest = (doc.parent / unquote(url.path)).resolve() if url.path else doc
                        self.assertTrue(dest.is_relative_to(folder), "link leaves the installed bundle")
                        self.assertTrue(dest.exists(), "missing target")
                        if url.fragment:
                            headings = re.findall(r"^#{1,6} (.+)$", read(dest), re.MULTILINE)
                            anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                            self.assertIn(unquote(url.fragment), anchors)

    def test_blind_evaluation_inputs(self):
        for name, filename in SCENARIOS.items():
            cases = json.loads(read(SKILLS / name / "references" / filename))["cases"]
            self.assertTrue(cases)
            self.assertEqual(len(cases), len({c["id"] for c in cases}))
            self.assertEqual(len(cases), len({c["prompt"].strip() for c in cases}))
            for case in cases:
                with self.subTest(skill=name, case=case["id"]):
                    self.assertTrue(case["id"].strip() and case["prompt"].strip())
                    self.assertIsInstance(case["criteria"], list)
                    self.assertTrue(case["criteria"] and all(item.strip() for item in case["criteria"]))
        activation = json.loads(read(ROOT / "tests" / "activation.json"))["cases"]
        self.assertEqual({c["expected"] for c in activation}, {None, *SCENARIOS})
        self.assertTrue(all(c["prompt"].strip() for c in activation))
        self.assertEqual(len(activation), len({c["prompt"].strip() for c in activation}))

    def run_loader(self, cli, profile, manifest_dir):
        if not shutil.which(cli):
            self.skipTest(f"{cli} CLI unavailable")
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            manifest = {"name": "routing-check", "description": "Local validation of the two routing skills.",
                        "version": "1.0.0"}
            if cli == "claude":
                manifest.update({"skills": "./skills/", "author": {"name": "Local validation"}})
            (stage / manifest_dir).mkdir()
            (stage / manifest_dir / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
            for name in SCENARIOS:
                shutil.copytree(SKILLS / name, stage / "skills" / name,
                                ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
            shutil.copytree(SKILLS / "model-sommelier" / "assets" / "agents" / profile, stage / "agents")
            result = subprocess.run([cli, "plugin", "validate", str(stage), "--strict", "--json"],
                                    capture_output=True, text=True, timeout=30, check=False)
            self.assertEqual(result.returncode, 0, result.stdout or result.stderr)
            return json.loads(result.stdout)

    def test_claude_discovers_both_skills_and_profiles(self):
        report = self.run_loader("claude", "claude-code", ".claude-plugin")
        self.assertIs(report["success"], True)
        if "provides" not in report:
            self.skipTest("This Claude CLI does not report component discovery")
        found = report["provides"]
        self.assertIsInstance(found, dict)
        self.assertCountEqual(found["skills"], ["routing-check:" + name for name in SCENARIOS])
        self.assertCountEqual(found["agents"], ["routing-check:economy-" + role
                                                for role in ("reader", "analyst", "worker")])

    def test_antigravity_discovers_both_skills_and_profiles(self):
        report = self.run_loader("agy", "antigravity", ".antigravity-plugin")
        self.assertEqual(report["components"]["skills"], len(SCENARIOS))
        self.assertEqual(report["components"]["agents"], 3)


if __name__ == "__main__":
    unittest.main()
