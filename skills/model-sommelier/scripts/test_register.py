"""Filesystem regression tests for registration; no live Claude configuration is touched.

Run with: python3 -m unittest discover -s scripts -p 'test_register.py' -v
"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


MODULE_PATH = Path(__file__).with_name("register.py")
SPEC = importlib.util.spec_from_file_location("economy_register_under_test", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
register = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = register
SPEC.loader.exec_module(register)


def make_bundle(root: Path) -> Path:
    root.mkdir(parents=True)
    (root / "SKILL.md").write_text(
        "---\nname: model-sommelier\n"
        "description: Route scoped project work to capable workers.\n---\n"
        "# Test skill\nRead [runtime](references/claude-code-runtime.md) when configuring workers.\n",
        encoding="utf-8",
    )
    references = root / "references"
    references.mkdir()
    (references / "claude-code-runtime.md").write_text("# Runtime\nUse supported controls.\n", encoding="utf-8")
    (references / "source-notes.md").write_text("# Sources\nFixture only.\n", encoding="utf-8")
    (references / "routing-evals.json").write_text(
        json.dumps({"cases": [
            {"id": f"case-{number}", "prompt": "Inspect the supplied scoped source.",
             "criteria": ["Return evidence without modifying source."]}
            for number in range(24)
        ]}), encoding="utf-8",
    )
    agents = root / "assets" / "agents"
    agents = agents / "claude-code"
    agents.mkdir(parents=True)
    for name in register.EXPECTED_AGENTS:
        (agents / name).write_text(
            f"---\nname: {Path(name).stem}\n"
            "description: Complete a scoped task and return evidence.\n"
            "model: sonnet\neffort: medium\nmaxTurns: 12\n---\n"
            "Complete only the assigned task. Follow supplied project constraints. "
            "Return concrete evidence, actual verification results, and unresolved "
            "questions without making unsupported completion claims.\n",
            encoding="utf-8",
        )
    for runtime in ("codex", "gemini-cli", "antigravity"):
        directory = root / "assets" / "agents" / runtime
        directory.mkdir()
        for name in register.EXPECTED_AGENTS:
            stem = Path(name).stem
            if runtime == "codex":
                text = f'name = "{stem}"\ndescription = "Scoped worker"\ndeveloper_instructions = "Do scoped work."\n'
            else:
                text = f"---\nname: {stem}\ndescription: Scoped worker\ntools:\n  - read_file\n  - grep\n---\nDo scoped work.\n"
            extension = register.RUNTIMES[runtime][0]
            (directory / (stem + extension)).write_text(text, encoding="utf-8")
    return root


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="economy-register-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.source = make_bundle(self.root / "model-sommelier")
        self.target = self.root / "config"
        self.entries = register.expected_entries(self.source, self.target)

    def assert_registered(self, entries, mode):
        for kind, source, destination in entries:
            status = register.inspect_entry(kind, source, destination)
            self.assertEqual(status["status"], "ok", status)
            self.assertEqual(status["mode"], mode, status)

    def assert_no_registrations(self, entries):
        for _, _, destination in entries:
            self.assertFalse(os.path.lexists(destination), str(destination))

    def test_inspection_does_not_create_missing_configuration(self):
        for kind, source, destination in self.entries:
            self.assertNotEqual(register.inspect_entry(kind, source, destination)["status"], "ok")
        self.assertFalse(self.target.exists())

    def test_symlink_and_relative_lifecycle_preserves_unrelated_agent(self):
        for relative in (False, True):
            with self.subTest(relative=relative):
                target = self.root / f"config-{relative}"
                entries = register.expected_entries(self.source, target)
                for _ in range(2):
                    ok, results = register.install_entries(entries, relative_symlinks=relative)
                    self.assertTrue(ok, results)
                self.assert_registered(entries, "symlink")
                for _, _, destination in entries:
                    self.assertEqual(os.path.isabs(os.readlink(destination)), not relative)
                unrelated = target / "agents" / "other-agent.md"
                unrelated.write_text("unrelated agent", encoding="utf-8")
                ok, results = register.uninstall_entries(entries)
                self.assertTrue(ok, results)
                self.assert_no_registrations(entries)
                self.assertEqual(unrelated.read_text(), "unrelated agent")
                ok, results = register.uninstall_entries(entries)
                self.assertTrue(ok, results)
                self.assertTrue((self.source / "SKILL.md").is_file())

    def test_copy_installation_is_idempotent_and_uninstall_is_selective(self):
        for _ in range(2):
            ok, results = register.install_entries(self.entries, copy_mode=True)
            self.assertTrue(ok, results)
        self.assert_registered(self.entries, "copy")
        unrelated = self.target / "agents" / "other-agent.md"
        unrelated.write_text("preserve", encoding="utf-8")
        ok, results = register.uninstall_entries(self.entries)
        self.assertTrue(ok, results)
        self.assert_no_registrations(self.entries)
        self.assertEqual(unrelated.read_text(), "preserve")

    def test_registration_mode_conversion_preserves_the_source(self):
        for copy_mode in (False, True, False):
            ok, results = register.install_entries(self.entries, copy_mode=copy_mode)
            self.assertTrue(ok, results)
            self.assert_registered(self.entries, "copy" if copy_mode else "symlink")
            self.assertTrue((self.source / "SKILL.md").is_file())

    def test_same_size_same_mtime_modified_copy_is_not_managed(self):
        ok, results = register.install_entries(self.entries, copy_mode=True)
        self.assertTrue(ok, results)
        destination = self.entries[0][2]
        changed = destination / "SKILL.md"
        previous = changed.stat()
        data = changed.read_bytes()
        changed.write_bytes(b"!" + data[1:])
        os.utime(changed, ns=(previous.st_atime_ns, previous.st_mtime_ns))
        status = register.inspect_entry("skill", self.source, destination)
        self.assertNotEqual(status["status"], "ok", status)
        ok, _ = register.uninstall_entries(self.entries)
        self.assertFalse(ok)
        self.assertEqual(changed.read_bytes(), b"!" + data[1:])

    def test_modified_copy_requires_force_and_force_repairs_it(self):
        ok, results = register.install_entries(self.entries, copy_mode=True)
        self.assertTrue(ok, results)
        changed = self.entries[1][2]
        changed.write_text("local modification", encoding="utf-8")
        ok, _ = register.install_entries(self.entries, copy_mode=True)
        self.assertFalse(ok)
        self.assertEqual(changed.read_text(), "local modification")
        ok, results = register.install_entries(self.entries, copy_mode=True, force=True)
        self.assertTrue(ok, results)
        self.assert_registered(self.entries, "copy")

    def test_materialized_copy_with_nested_symlink_is_not_managed(self):
        ok, results = register.install_entries(self.entries, copy_mode=True)
        self.assertTrue(ok, results)
        destination = self.entries[0][2]
        nested = destination / "references" / "claude-code-runtime.md"
        nested.unlink()
        nested.symlink_to(self.source / "references" / "claude-code-runtime.md")
        status = register.inspect_entry("skill", self.source, destination)
        self.assertNotEqual(status["status"], "ok", status)
        ok, _ = register.uninstall_entries(self.entries)
        self.assertFalse(ok)
        self.assertTrue(nested.is_symlink())

    def test_symlink_cycle_is_reported_without_exception(self):
        destination = self.entries[0][2]
        destination.parent.mkdir(parents=True)
        destination.symlink_to(destination)
        status = register.inspect_entry("skill", self.source, destination)
        self.assertNotEqual(status["status"], "ok", status)
        ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)

    def test_broken_destination_link_is_preserved_without_force(self):
        destination = self.entries[0][2]
        destination.parent.mkdir(parents=True)
        destination.symlink_to(self.root / "missing")
        ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)
        self.assertEqual(os.readlink(destination), str(self.root / "missing"))
        ok, results = register.install_entries(self.entries, force=True)
        self.assertTrue(ok, results)
        self.assert_registered(self.entries, "symlink")

    def test_blocked_later_parent_prevents_all_writes(self):
        self.target.mkdir()
        blocker = self.target / "agents"
        blocker.write_text("existing file", encoding="utf-8")
        for force in (False, True):
            with self.subTest(force=force):
                ok, _ = register.install_entries(self.entries, force=force)
                self.assertFalse(ok)
                self.assert_no_registrations(self.entries)
                self.assertEqual(blocker.read_text(), "existing file")

    def test_source_equal_to_destination_is_not_deleted(self):
        for copy_mode in (False, True):
            with self.subTest(copy_mode=copy_mode):
                config = self.root / f"self-config-{copy_mode}"
                source = make_bundle(config / "skills" / "model-sommelier")
                entries = register.expected_entries(source, config)
                before = (source / "SKILL.md").read_bytes()
                register.install_entries(entries, copy_mode=copy_mode, force=True)
                self.assertEqual((source / "SKILL.md").read_bytes(), before)
                self.assertFalse(source.is_symlink())

    def test_uninstall_cannot_delete_its_source_even_with_force(self):
        config = self.root / "self-config"
        source = make_bundle(config / "skills" / "model-sommelier")
        entries = register.expected_entries(source, config)
        ok, _ = register.uninstall_entries(entries, force=True)
        self.assertFalse(ok)
        self.assertTrue((source / "SKILL.md").is_file())

    def test_force_retains_conflicting_content_in_a_private_backup(self):
        destination = self.entries[1][2]
        destination.parent.mkdir(parents=True)
        destination.write_text("local agent work", encoding="utf-8")
        ok, results = register.install_entries(self.entries, force=True)
        self.assertTrue(ok, results)
        backup = Path(results[0]["backup_dir"])
        self.assertEqual((backup / "old" / "1").read_text(), "local agent work")
        self.assertEqual(backup.stat().st_mode & 0o777, 0o700)
        self.assertEqual(json.loads((backup / "restore-map.json").read_text())["1"], str(destination))

    def test_destination_inside_source_is_rejected(self):
        entries = register.expected_entries(self.source, self.source / "nested" / ".claude")
        ok, _ = register.install_entries(entries, copy_mode=True, force=True)
        self.assertFalse(ok)
        self.assertFalse((self.source / "nested").exists())
        self.assertTrue((self.source / "SKILL.md").is_file())

    def test_destination_ancestor_of_source_is_never_removed(self):
        sentinel = self.root / "unrelated.txt"
        sentinel.write_text("preserve", encoding="utf-8")
        entries = [("skill", self.source, self.root)]
        ok, _ = register.install_entries(entries, force=True)
        self.assertFalse(ok)
        self.assertEqual(sentinel.read_text(), "preserve")
        self.assertTrue((self.source / "SKILL.md").is_file())

    def test_one_destination_cannot_contain_another_entry_source(self):
        first_destination = self.root / "first-destination"
        first_destination.mkdir()
        second_source = first_destination / "incoming.md"
        second_source.write_text("other source", encoding="utf-8")
        second_destination = self.root / "other" / "economy-reader.md"
        entries = [
            ("skill", self.source, first_destination),
            ("agent", second_source, second_destination),
        ]
        ok, _ = register.install_entries(entries, copy_mode=True, force=True)
        self.assertFalse(ok)
        self.assertEqual(second_source.read_text(), "other source")
        self.assertFalse(second_destination.exists())

    def test_missing_skill_file_blocks_entire_install(self):
        (self.source / "SKILL.md").unlink()
        ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)
        self.assert_no_registrations(self.entries)

    def test_malformed_registration_metadata_blocks_entire_install(self):
        (self.source / "SKILL.md").write_text("# Missing frontmatter", encoding="utf-8")
        ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)
        self.assert_no_registrations(self.entries)

    def test_missing_source_prevents_successful_uninstall(self):
        destination = self.root / "existing-agent.md"
        destination.write_text("preserve", encoding="utf-8")
        entries = [("agent", self.root / "absent-agent.md", destination)]
        ok, _ = register.uninstall_entries(entries)
        self.assertFalse(ok)
        self.assertEqual(destination.read_text(), "preserve")

    def test_symlink_creation_failure_leaves_no_partial_install(self):
        original = Path.symlink_to
        count = 0

        def failing_symlink(path, *args, **kwargs):
            nonlocal count
            count += 1
            if count == 2:
                raise OSError("injected symlink failure")
            return original(path, *args, **kwargs)

        with patch.object(Path, "symlink_to", new=failing_symlink):
            ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)
        self.assert_no_registrations(self.entries)

    def test_copy_failure_preserves_existing_conflicts_during_forced_install(self):
        for kind, _, destination in self.entries:
            destination.parent.mkdir(parents=True, exist_ok=True)
            if kind == "skill":
                destination.mkdir()
                (destination / "local.txt").write_text("preserve skill", encoding="utf-8")
            else:
                destination.write_text("preserve agent", encoding="utf-8")
        original = register.shutil.copy2

        def failing_copy(source, *args, **kwargs):
            if Path(source).name == "economy-worker.md":
                raise OSError("injected copy failure")
            return original(source, *args, **kwargs)

        with patch.object(register.shutil, "copy2", side_effect=failing_copy):
            ok, _ = register.install_entries(self.entries, copy_mode=True, force=True)
        self.assertFalse(ok)
        for kind, _, destination in self.entries:
            if kind == "skill":
                self.assertEqual((destination / "local.txt").read_text(), "preserve skill")
            else:
                self.assertEqual(destination.read_text(), "preserve agent")

    def test_publish_failure_rolls_back_already_replaced_entries(self):
        for kind, _, destination in self.entries:
            destination.parent.mkdir(parents=True, exist_ok=True)
            if kind == "skill":
                destination.mkdir()
                (destination / "local.txt").write_text("preserve skill", encoding="utf-8")
            else:
                destination.write_text("preserve agent", encoding="utf-8")
        original = register.os.replace
        injected = False

        def failing_replace(source, destination, *args, **kwargs):
            nonlocal injected
            if Path(destination) == self.entries[2][2] and not injected:
                injected = True
                raise OSError("injected publish failure after earlier replacements")
            return original(source, destination, *args, **kwargs)

        with patch.object(register.os, "replace", side_effect=failing_replace):
            ok, _ = register.install_entries(self.entries, copy_mode=True, force=True)
        self.assertTrue(injected)
        self.assertFalse(ok)
        for kind, _, destination in self.entries:
            if kind == "skill":
                self.assertEqual((destination / "local.txt").read_text(), "preserve skill")
            else:
                self.assertEqual(destination.read_text(), "preserve agent")

    def test_uninstall_failure_restores_earlier_removed_registrations(self):
        ok, results = register.install_entries(self.entries)
        self.assertTrue(ok, results)
        original = register.os.replace
        injected = False

        def failing_replace(source, destination, *args, **kwargs):
            nonlocal injected
            if Path(source) == self.entries[2][2] and not injected:
                injected = True
                raise OSError("injected uninstall failure after earlier removals")
            return original(source, destination, *args, **kwargs)

        with patch.object(register.os, "replace", side_effect=failing_replace):
            ok, _ = register.uninstall_entries(self.entries)
        self.assertTrue(injected)
        self.assertFalse(ok)
        self.assert_registered(self.entries, "symlink")

    def test_symlinked_destination_parent_is_not_followed(self):
        outside = self.root / "outside"
        outside.mkdir()
        sentinel = outside / "economy-reader.md"
        sentinel.write_text("preserve outside", encoding="utf-8")
        self.target.mkdir()
        (self.target / "agents").symlink_to(outside, target_is_directory=True)
        ok, _ = register.install_entries(self.entries, force=True)
        self.assertFalse(ok)
        self.assertEqual(sentinel.read_text(), "preserve outside")
        self.assertFalse(os.path.lexists(self.entries[0][2]))

    def test_existing_operation_lock_is_not_stolen(self):
        self.target.mkdir()
        lock = self.target / ".model-sommelier.lock"
        lock.mkdir()
        marker = lock / "owner.txt"
        marker.write_text("another operation", encoding="utf-8")
        ok, _ = register.install_entries(self.entries)
        self.assertFalse(ok)
        self.assert_no_registrations(self.entries)
        self.assertEqual(marker.read_text(), "another operation")

    def test_invalid_bundle_validation_returns_a_report_without_launching_claude(self):
        empty = self.root / "empty"
        empty.mkdir()
        with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                patch.object(register.subprocess, "run") as runner:
            ok, report = register.validate_bundle(empty)
        self.assertFalse(ok, report)
        self.assertTrue(report["errors"])
        runner.assert_not_called()

    def test_duplicate_frontmatter_keys_are_rejected(self):
        skill = self.source / "SKILL.md"
        skill.write_text(skill.read_text().replace("name: model-sommelier", "name: first\nname: model-sommelier"))
        with patch.object(register.shutil, "which", return_value=None):
            ok, report = register.validate_bundle(self.source)
        self.assertFalse(ok, report)

    def test_quoted_flat_scalar_metadata_parses(self):
        skill = self.source / "SKILL.md"
        skill.write_text(skill.read_text().replace("name: model-sommelier", 'name: "model-sommelier"'))
        metadata, _ = register._parse_simple_frontmatter(skill)
        self.assertEqual(metadata["name"], "model-sommelier")

    def test_missing_claude_skips_the_plugin_check_with_a_warning(self):
        with patch.object(register.shutil, "which", return_value=None), \
                patch.object(register.subprocess, "run") as runner:
            ok, report = register.validate_bundle(self.source)
        self.assertTrue(ok, report)
        runner.assert_not_called()
        self.assertEqual(report["checks"]["claude_schema_validation"], "unavailable")
        self.assertTrue(any("claude CLI not found" in item for item in report["warnings"]), report)

    def test_reference_link_errors_prevent_external_validation(self):
        (self.source / "references" / "claude-code-runtime.md").write_text('[missing](missing.md)', encoding="utf-8")
        with patch.object(register.subprocess, "run") as runner:
            ok, report = register.validate_bundle(self.source)
        self.assertFalse(ok, report)
        self.assertEqual(report["checks"]["markdown_links"], "failed")
        runner.assert_not_called()

    def test_failed_or_unreadable_external_validation_is_not_success(self):
        for output in ('{"success":false}', 'not JSON', '[]'):
            with self.subTest(output=output):
                result = subprocess.CompletedProcess([], 0, stdout=output, stderr="")
                with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                        patch.object(register.subprocess, "run", return_value=result):
                    ok, report = register.validate_bundle(self.source)
                self.assertFalse(ok, report)
                self.assertTrue(report["errors"])

    def test_external_schema_validation_has_a_timeout_and_reports_it(self):
        with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                patch.object(register.subprocess, "run", side_effect=subprocess.TimeoutExpired("claude", 30)) as runner:
            ok, report = register.validate_bundle(self.source)
        self.assertFalse(ok, report)
        self.assertTrue(report["errors"])
        for call in runner.call_args_list:
            self.assertEqual(call.kwargs["timeout"], register.VALIDATION_TIMEOUT_SECONDS)

    def test_cli_filesystem_error_is_a_nonzero_json_report(self):
        # Copy only the executable plus fixtures so subprocess source discovery
        # cannot access the user's actual skill or configuration.
        scripts = self.source / "scripts"
        scripts.mkdir()
        isolated_script = scripts / "register.py"
        shutil.copy2(MODULE_PATH, isolated_script)
        self.target.mkdir()
        (self.target / "agents").write_text("blocker", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(isolated_script), "--install", "--claude-dir", str(self.target), "--json"],
            capture_output=True, text=True, check=False, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"], report)
        self.assertNotIn("Traceback", result.stderr)
        self.assert_no_registrations(self.entries)

    def cli(self, *arguments):
        with patch.object(register.sys, "argv", ["register.py", *map(str, arguments)]):
            return register.parse_args()

    def validate_fixture(self):
        result = subprocess.CompletedProcess([], 0, stdout='{"success":true}', stderr="")
        with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                patch.object(register.subprocess, "run", return_value=result):
            return register.validate_bundle(self.source)

    def test_valid_complete_fixture_and_claude_only_external_profiles(self):
        def inspect(command, **kwargs):
            root = Path(command[3])
            manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
            self.assertTrue((root / manifest["skills"] / "model-sommelier" / "SKILL.md").is_file())
            self.assertEqual(sorted(p.name for p in (root / "agents").iterdir()), sorted(register.EXPECTED_AGENTS))
            prefix = manifest["name"] + ":"
            provides = {"skills": [prefix + "model-sommelier"],
                        "agents": [prefix + Path(f).stem for f in register.EXPECTED_AGENTS]}
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps({"success": True, "provides": provides}))
        with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                patch.object(register.subprocess, "run", side_effect=inspect) as runner:
            ok, report = register.validate_bundle(self.source)
        self.assertTrue(ok, report)
        self.assertFalse(report["warnings"])
        runner.assert_called_once()

    def test_success_with_empty_or_partial_discovery_fails(self):
        prefix = "model-sommelier-check:"
        skill = [prefix + "model-sommelier"]
        agents = [prefix + Path(f).stem for f in register.EXPECTED_AGENTS]
        for provides in (None, {}, {"skills": [], "agents": agents}, {"skills": skill, "agents": agents[:-1]}):
            with self.subTest(provides=provides):
                output = json.dumps({"success": True, "provides": provides})
                result = subprocess.CompletedProcess([], 0, stdout=output)
                with patch.object(register.shutil, "which", return_value="/mock/claude"), \
                        patch.object(register.subprocess, "run", return_value=result):
                    ok, report = register.validate_bundle(self.source)
                self.assertFalse(ok, report)
                self.assertIn("did not discover", report["errors"][0])

    def test_old_cli_without_discovery_fields_warns(self):
        ok, report = self.validate_fixture()
        self.assertTrue(ok, report)
        self.assertTrue(any("discovery" in warning for warning in report["warnings"]))

    def test_runtime_cli_lifecycle_project_scope_and_conflicts(self):
        from contextlib import redirect_stdout
        import io
        for runtime, config in register.RUNTIMES.items():
            for project in (False, True):
                for mode in ([], ["--copy"], ["--relative"]):
                    if mode == ["--relative"] and not config[5]:
                        continue  # covered by test_runtime_without_link_support_gets_copies
                    with self.subTest(runtime=runtime, project=project, mode=mode):
                        base = self.root / (runtime + str(project) + str(mode))
                        options = ["--runtime", runtime, "--json"]
                        if project:
                            options += ["--scope", "project", "--project-dir", str(base)]
                            target = base / config[2]
                        else:
                            options += ["--" + config[3].replace("_", "-"), str(base)]
                            target = base
                        with patch.object(register, "skill_root", return_value=self.source):
                            for action, expected in (("--check", 1), ("--install", 0),
                                                     ("--check", 0), ("--uninstall", 0)):
                                output = io.StringIO()
                                args = self.cli(action, *options, *(mode if action == "--install" else []))
                                with redirect_stdout(output):
                                    status = register._run(args)
                                self.assertEqual(status, expected, output.getvalue())
                        entries = register.expected_entries(self.source, target, runtime)
                        destination = entries[-1][2]
                        destination.write_text("local content")
                        ok, _ = register.install_entries(entries)
                        self.assertFalse(ok)
                        self.assertEqual(destination.read_text(), "local content")
                        self.assertFalse(os.path.lexists(entries[-2][2]))

    def test_runtime_without_link_support_gets_copies(self):
        from contextlib import redirect_stdout
        import io
        unlinked = [name for name, config in register.RUNTIMES.items() if not config[5]]
        self.assertEqual(unlinked, ["gemini-cli"])
        base = self.root / "gemini-home"
        options = ["--runtime", "gemini-cli", "--gemini-dir", str(base), "--json"]
        entries = register.expected_entries(self.source, base, "gemini-cli")

        def run(*arguments):
            output = io.StringIO()
            with patch.object(register, "skill_root", return_value=self.source), redirect_stdout(output):
                status = register._run(self.cli(*arguments, *options))
            return status, json.loads(output.getvalue())

        # --relative would create links the runtime never loads.
        status, report = run("--install", "--relative")
        self.assertEqual(status, 2, report)
        self.assert_no_registrations(entries)

        # A plain install writes real files, not links.
        status, report = run("--install")
        self.assertEqual(status, 0, report)
        for _, source, destination in entries:
            self.assertFalse(destination.is_symlink())
            self.assertEqual(destination.read_bytes(), source.read_bytes())
        self.assertEqual(run("--check")[0], 0)
        self.assertEqual(run("--uninstall")[0], 0)

        # A link left by an older install or made by hand is reported, not accepted.
        for _, source, destination in entries:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.symlink_to(source)
        status, report = run("--check")
        self.assertEqual(status, 1, report)
        self.assertEqual({item["status"] for item in report["entries"]}, {"conflict-link-not-loaded"})
        status, report = run("--install", "--force")
        self.assertEqual(status, 0, report)
        for _, _, destination in entries:
            self.assertFalse(destination.is_symlink())
        self.assertEqual(run("--check")[0], 0)

    def test_gemini_cli_keys_follow_its_loader_schema(self):
        self.assertIn("mcp_servers", register.GEMINI_KEYS)
        self.assertIn("display_name", register.GEMINI_KEYS)
        self.assertNotIn("mcpServers", register.GEMINI_KEYS)
        path = register.expected_entries(self.source, self.target, "gemini-cli", True)[0][1]
        original = path.read_text()
        path.write_text(original.replace("tools:", "mcpServers: value\ntools:"))
        ok, report = self.validate_fixture()
        self.assertFalse(ok, report)
        self.assertTrue(any("unknown" in error for error in report["errors"]), report)
        path.write_text(original)

    def test_documented_destinations_and_profile_names(self):
        # Written out by hand on purpose: these are the paths the documentation promises.
        home = self.root / "home"
        repo = self.root / "repo"
        documented = {
            "claude-code": (home / ".claude" / "agents", repo / ".claude" / "agents", ".md"),
            "codex": (home / ".codex" / "agents", repo / ".codex" / "agents", ".toml"),
            "gemini-cli": (home / ".gemini" / "agents", repo / ".gemini" / "agents", ".md"),
            "antigravity": (home / ".gemini" / "config" / "agents", repo / ".agents" / "agents", ".md"),
        }
        self.assertEqual(set(register.RUNTIMES), set(documented))
        stems = ["economy-reader", "economy-analyst", "economy-worker"]
        with patch.object(register.Path, "home", return_value=home), patch.dict(os.environ, {"CODEX_HOME": ""}):
            for runtime, (personal, project, extension) in documented.items():
                for scope_args, directory in (([], personal), (["--scope", "project", "--project-dir", repo], project)):
                    args = self.cli("--runtime", runtime, "--agents-only", *scope_args)
                    entries = register.expected_entries(self.source, register.resolve_target_dir(args), runtime, True)
                    self.assertEqual([kind for kind, _, _ in entries], ["agent"] * 3)
                    self.assertEqual([dst for _, _, dst in entries], [directory / (stem + extension) for stem in stems])
                    self.assertEqual([src for _, src, _ in entries],
                                     [self.source / "assets" / "agents" / runtime / (stem + extension) for stem in stems])
            full = register.expected_entries(self.source, home / ".claude", "claude-code")
            self.assertEqual(full[0][2], home / ".claude" / "skills" / "model-sommelier")
            for runtime in ("codex", "gemini-cli", "antigravity"):
                self.assertEqual(len(register.expected_entries(self.source, home, runtime)), 3)

    def test_relative_links_work_below_a_linked_ancestor(self):
        physical = self.root / "real" / "deep" / "er"
        physical.mkdir(parents=True)
        alias = self.root / "alias"
        alias.symlink_to(physical)
        for runtime in register.RUNTIMES:
            with self.subTest(runtime=runtime):
                entries = register.expected_entries(self.source, alias / runtime, runtime)
                ok, results = register.install_entries(entries, relative_symlinks=True)
                self.assertTrue(ok, results)
                for _, source, destination in entries:
                    self.assertFalse(os.path.isabs(os.readlink(destination)))
                    self.assertEqual(destination.resolve(), source.resolve())
                self.assertTrue(register.uninstall_entries(entries)[0])

    def test_uninstall_does_not_depend_on_the_current_source_layout(self):
        for copy_mode in (False, True):
            with self.subTest(copy_mode=copy_mode):
                target = self.root / ("layout" + str(copy_mode))
                entries = register.expected_entries(self.source, target, "claude-code")
                self.assertTrue(register.install_entries(entries, copy_mode=copy_mode)[0])
                extra = self.source / "references" / "extra-link.md"
                extra.symlink_to(self.source / "references" / "claude-code-runtime.md")
                try:
                    if copy_mode:
                        # A copy can no longer be proven to match, so removal needs --force.
                        self.assertFalse(register.uninstall_entries(entries)[0])
                        ok, results = register.uninstall_entries(entries, force=True)
                    else:
                        ok, results = register.uninstall_entries(entries)
                    self.assertTrue(ok, results)
                    self.assert_no_registrations(entries)
                finally:
                    extra.unlink()

    def test_install_applies_the_same_profile_rules_as_validate(self):
        path = self.source / "assets" / "agents" / "claude-code" / "economy-reader.md"
        original = path.read_text()
        model_line = next(line for line in original.splitlines() if line.startswith("model:"))
        path.write_text(original.replace(model_line, "model: nonsense"))
        entries = register.expected_entries(self.source, self.target, "claude-code")
        ok, results = register.install_entries(entries)
        self.assertFalse(ok, results)
        self.assert_no_registrations(entries)
        self.assertFalse(self.validate_fixture()[0])
        path.write_text(original)
        self.assertTrue(register.install_entries(entries)[0])

    def test_name_and_description_reject_yaml_non_strings(self):
        skill = self.source / "SKILL.md"
        original = skill.read_text()
        line = next(item for item in original.splitlines() if item.startswith("description:"))
        for value in ("null", "~", "true", "No", "123", "1.5", ".nan", "-.INF", "0x1F", "1e3",
                      "0b1010", "1:30", "2026-11-28", "2026-11-28T10:00:00Z"):
            with self.subTest(value=value):
                skill.write_text(original.replace(line, "description: " + value))
                ok, report = self.validate_fixture()
                self.assertFalse(ok, report)
                self.assertTrue(any("must be a string" in error for error in report["errors"]), report)
        skill.write_text(original.replace(line, 'description: "123"'))
        self.assertTrue(self.validate_fixture()[0])
        for value in ("y", "Version 2 routes work", "3 worker profiles"):
            skill.write_text(original.replace(line, "description: " + value))
            self.assertTrue(self.validate_fixture()[0], value)
        skill.write_text(original)
        # The same rule covers the other string fields of a profile.
        path = register.expected_entries(self.source, self.target, "antigravity", True)[0][1]
        profile = path.read_text()
        for field in ("model: 123", "model: true", "kind: 5"):
            with self.subTest(field=field):
                path.write_text(profile.replace("tools:", field + "\ntools:"))
                ok, report = self.validate_fixture()
                self.assertFalse(ok, report)
                self.assertTrue(any("must be a string" in error for error in report["errors"]), report)
        path.write_text(profile)

    def test_list_valued_numeric_field_is_a_clean_rejection(self):
        path = self.source / "assets" / "agents" / "claude-code" / "economy-reader.md"
        original = path.read_text()
        line = next(item for item in original.splitlines() if item.startswith("maxTurns:"))
        path.write_text(original.replace(line, "maxTurns: [twelve]"))
        entries = register.expected_entries(self.source, self.target, "claude-code")
        ok, results = register.install_entries(entries)
        self.assertFalse(ok, results)
        self.assert_no_registrations(entries)
        path.write_text(original)

    def test_toml_fallback_names_the_python_version_for_unsupported_arrays(self):
        for text in ('args = [\n  "one",\n]', 'args = ["one", "two",]'):
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as caught:
                    register._fallback_toml(text)
                self.assertIn("Python 3.11", str(caught.exception))
        self.assertEqual(register._fallback_toml('args = ["one", "two"]')["args"], ["one", "two"])

    def test_bundled_codex_profiles_parse_with_the_fallback(self):
        real = Path(__file__).resolve().parent.parent / "assets" / "agents" / "codex"
        files = sorted(real.glob("*.toml"))
        self.assertEqual(len(files), 3)
        for path in files:
            data = register._fallback_toml(path.read_text(encoding="utf-8"))
            self.assertEqual(data["name"], path.stem)
            self.assertTrue(data["developer_instructions"].strip())

    def test_running_from_the_installed_skill_folder_registers_profiles_only(self):
        from contextlib import redirect_stdout
        import io
        config = self.root / "in-place"
        source = make_bundle(config / "skills" / "model-sommelier")
        output = io.StringIO()
        with patch.object(register, "skill_root", return_value=source), redirect_stdout(output):
            status = register._run(self.cli("--install", "--claude-dir", config, "--json"))
        report = json.loads(output.getvalue())
        self.assertEqual(status, 0, report)
        self.assertEqual([item["kind"] for item in report["entries"]], ["agent"] * 3)
        self.assertTrue(report["notes"])
        self.assertTrue((source / "SKILL.md").is_file())
        for name in register.EXPECTED_AGENTS:
            self.assertTrue((config / "agents" / name).is_symlink())
        output = io.StringIO()
        with patch.object(register, "skill_root", return_value=source), redirect_stdout(output):
            status = register._run(self.cli("--uninstall", "--claude-dir", config, "--json"))
        self.assertEqual(status, 0, output.getvalue())
        self.assertTrue((source / "SKILL.md").is_file())

    def test_running_from_symlinked_installed_skill_folder_preserves_link(self):
        from contextlib import redirect_stdout
        import io
        shared = make_bundle(self.root / ".agents" / "skills" / "model-sommelier")
        config = self.root / ".claude"
        linked = config / "skills" / "model-sommelier"
        linked.parent.mkdir(parents=True)
        rel_target = os.path.relpath(shared, linked.parent)
        linked.symlink_to(rel_target, target_is_directory=True)
        invoked = linked.parent.resolve() / linked.name

        output = io.StringIO()
        with patch.object(register, "skill_root", return_value=shared.resolve()), \
                patch.object(register, "invoked_skill_root", return_value=invoked), \
                redirect_stdout(output):
            status = register._run(self.cli("--install", "--claude-dir", config, "--json"))
        report = json.loads(output.getvalue())
        self.assertEqual(status, 0, report)
        self.assertEqual([item["kind"] for item in report["entries"]], ["agent"] * 3)
        self.assertEqual(os.readlink(linked), rel_target)
        for name in register.EXPECTED_AGENTS:
            self.assertTrue((config / "agents" / name).is_symlink())

        output = io.StringIO()
        with patch.object(register, "skill_root", return_value=shared.resolve()), \
                patch.object(register, "invoked_skill_root", return_value=invoked), \
                redirect_stdout(output):
            status = register._run(self.cli("--uninstall", "--claude-dir", config, "--json"))
        self.assertEqual(status, 0, output.getvalue())
        self.assertTrue(linked.is_symlink())
        self.assertEqual(os.readlink(linked), rel_target)
        for name in register.EXPECTED_AGENTS:
            self.assertFalse((config / "agents" / name).exists())

    def test_wrongly_typed_profile_field_is_a_clean_rejection(self):
        path = self.source / "assets" / "agents" / "claude-code" / "economy-reader.md"
        original = path.read_text()
        model_line = next(line for line in original.splitlines() if line.startswith("model:"))
        path.write_text(original.replace(model_line, "model: [sonnet]"))
        entries = register.expected_entries(self.source, self.target, "claude-code")
        ok, results = register.install_entries(entries)
        self.assertFalse(ok, results)
        self.assertTrue(any("model must be a string" in item.get("detail", "") for item in results), results)
        self.assert_no_registrations(entries)
        ok, report = self.validate_fixture()
        self.assertFalse(ok, report)
        path.write_text(original)

    def test_antigravity_keys_cover_current_frontmatter(self):
        # Written out by hand so the test does not read its answer from the table under test.
        for key in ("name", "description", "tools", "mainAgent", "subagent", "model", "commandExecutionPolicy",
                    "mcpServers", "skills", "plugins", "hooks", "rules", "agents", "inheritCustomizations",
                    "excludeDefaultComponents", "hidden", "inheritMcp"):
            self.assertIn(key, register.ANTIGRAVITY_KEYS)
        path = register.expected_entries(self.source, self.target, "antigravity", True)[0][1]
        original = path.read_text()
        path.write_text(original.replace("tools:", "excludeDefaultComponents: enabled\nhidden: enabled\ntools:"))
        self.assertTrue(self.validate_fixture()[0])
        path.write_text(original.replace("tools:", "notAKey: value\ntools:"))
        self.assertFalse(self.validate_fixture()[0])
        path.write_text(original)

    def test_agents_only_does_not_register_or_remove_skill(self):
        args = self.cli("--agents-only", "--claude-dir", self.target)
        entries = register.expected_entries(self.source, register.resolve_target_dir(args),
                                            args.runtime, args.agents_only)
        self.assertEqual(len(entries), 3)
        destination = self.target / "skills" / "model-sommelier"
        destination.mkdir(parents=True)
        (destination / "local").write_text("preserve")
        self.assertTrue(register.install_entries(entries)[0])
        self.assertTrue(register.uninstall_entries(entries)[0])
        self.assertEqual((destination / "local").read_text(), "preserve")

    def test_personal_layouts_codex_home_and_overrides(self):
        fake_home = self.root / "home"
        with patch.object(register.Path, "home", return_value=fake_home), \
                patch.dict(os.environ, {"CODEX_HOME": ""}):
            for runtime, config in register.RUNTIMES.items():
                args = self.cli("--runtime", runtime)
                self.assertEqual(register.resolve_target_dir(args), fake_home / config[1])
                args = self.cli("--runtime", runtime, "--" + config[3].replace("_", "-"), self.target)
                self.assertEqual(register.resolve_target_dir(args), self.target)
            with patch.dict(os.environ, {"CODEX_HOME": str(self.target)}):
                self.assertEqual(register.resolve_target_dir(self.cli("--runtime", "codex")), self.target)
                args = self.cli("--runtime", "codex", "--scope", "project", "--project-dir", self.root)
                self.assertEqual(register.resolve_target_dir(args), self.root / ".codex")

    def run_json(self, *arguments):
        import io
        from contextlib import redirect_stdout
        output = io.StringIO()
        with patch.object(register, "skill_root", return_value=self.source), redirect_stdout(output):
            status = register._run(self.cli(*arguments, "--json"))
        return status, json.loads(output.getvalue())

    def test_t3_code_registers_every_antigravity_profile(self):
        t3 = self.root / "t3data"
        providers = t3 / "providers" / "antigravity"
        first, second = providers / "aaa" / "config", providers / "bbb" / "config"
        first.mkdir(parents=True)
        second.mkdir(parents=True)
        (providers / "no-config-yet").mkdir()
        (providers / "stray-file").write_text("not a profile")
        self.assertEqual(register.t3_antigravity_profiles(t3), [first, second])
        base = ("--runtime", "antigravity", "--t3-code", "--t3-dir", t3)

        status, report = self.run_json("--check", *base)
        self.assertEqual(status, 1)
        self.assertFalse(report["ok"])
        self.assertEqual(len(report["entries"]), 6)

        status, report = self.run_json("--install", *base)
        self.assertEqual(status, 0, report)
        self.assertEqual(report["target_dirs"], [str(first), str(second)])
        for config in (first, second):
            for name in register.EXPECTED_AGENTS:
                self.assertTrue((config / "agents" / name).is_symlink())
        self.assertFalse((providers / "no-config-yet" / "config").exists())
        self.assertEqual(self.run_json("--check", *base)[0], 0)

        status, report = self.run_json("--uninstall", *base)
        self.assertEqual(status, 0, report)
        for config in (first, second):
            for name in register.EXPECTED_AGENTS:
                self.assertFalse((config / "agents" / name).exists())

    def test_t3_code_one_blocked_profile_fails_the_run_and_spares_the_other(self):
        t3 = self.root / "t3data"
        providers = t3 / "providers" / "antigravity"
        # The blocked profile sorts first, so a later success must not hide it.
        blocked, good = providers / "aaa" / "config", providers / "bbb" / "config"
        good.mkdir(parents=True)
        blocked.mkdir(parents=True)
        (blocked / "agents").write_text("blocker")
        status, report = self.run_json("--install", "--runtime", "antigravity", "--t3-code", "--t3-dir", t3)
        self.assertEqual(status, 1)
        self.assertFalse(report["ok"])
        self.assertTrue((good / "agents" / "economy-reader.md").is_symlink())
        self.assertEqual((blocked / "agents").read_text(), "blocker")

    def test_t3_code_without_a_profile(self):
        t3 = self.root / "t3data"
        base = ("--runtime", "antigravity", "--t3-code", "--t3-dir", t3)
        status, report = self.run_json("--check", *base)
        self.assertEqual(status, 0)
        self.assertTrue(report["notes"])
        self.assertEqual(report["entries"], [])
        status, report = self.run_json("--install", *base)
        self.assertEqual(status, 1)
        self.assertFalse(report["ok"])
        self.assertTrue(report["errors"])
        self.assertFalse(t3.exists())

    def test_t3_code_argument_rules(self):
        import io
        from contextlib import redirect_stderr
        for arguments in (
            ("--t3-code",),
            ("--runtime", "codex", "--t3-code"),
            ("--runtime", "antigravity", "--t3-dir", self.root),
            ("--runtime", "antigravity", "--t3-code", "--antigravity-dir", self.target),
            ("--runtime", "antigravity", "--t3-code", "--scope", "project"),
            ("--runtime", "antigravity", "--t3-code", "--validate"),
        ):
            with self.subTest(arguments=arguments), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    self.cli(*arguments)

    def test_antigravity_project_next_to_installed_bundle(self):
        project = self.root / "repo"
        source = make_bundle(project / ".agents" / "skills" / "model-sommelier")
        entries = register.expected_entries(source, project / ".agents", "antigravity")
        self.assertTrue(register.install_entries(entries)[0])
        self.assertTrue(register.uninstall_entries(entries)[0])
        self.assertTrue((source / "SKILL.md").is_file())

    def test_profiles_only_still_rejects_destinations_inside_bundle(self):
        for runtime in register.RUNTIMES:
            entries = register.expected_entries(self.source, self.source / "nested", runtime, True)
            self.assertFalse(register.install_entries(entries, force=True)[0])
            self.assertFalse((self.source / "nested").exists())

    def test_skill_frontmatter_rules(self):
        skill = self.source / "SKILL.md"
        original = skill.read_text()
        cases = [
            ("name: model-sommelier", "name: wrong-name", "directory name"),
            ("name: model-sommelier", "name: Bad_Name", "kebab-case"),
            ("name: model-sommelier", "name: " + "a" * 65, "64 characters"),
            ("name: model-sommelier", "name: claude-helper", "must not contain"),
            ("name: model-sommelier", "name: anthropic-helper", "must not contain"),
            ("description: Route scoped project work to capable workers.", "description: " + "x" * 1025, "1024"),
            ("description: Route scoped project work to capable workers.", 'description: ""', "nonempty"),
            ("name: model-sommelier", "name: model-sommelier\nunknown: value", "unsupported"),
        ]
        for before, after, error in cases:
            with self.subTest(after=after[:80]):
                skill.write_text(original.replace(before, after))
                ok, report = self.validate_fixture()
                self.assertFalse(ok, report)
                self.assertTrue(any(error in item for item in report["errors"]), report)
        skill.write_text(original.replace("name: model-sommelier", "name: model-sommelier\ncompatibility: Python 3.9+"))
        self.assertTrue(self.validate_fixture()[0])

    def test_skill_name_directory_rule_independent_of_constant(self):
        moved = self.source.with_name("other-skill")
        self.source.rename(moved)
        self.source = moved
        skill = moved / "SKILL.md"
        skill.write_text(skill.read_text().replace("name: model-sommelier", "name: other-skill"))
        self.assertTrue(self.validate_fixture()[0])

    def test_all_runtime_profile_required_fields_names_and_unknown_keys(self):
        for runtime in register.RUNTIMES:
            path = register.expected_entries(self.source, self.target, runtime, True)[0][1]
            original = path.read_text()
            if runtime == "codex":
                cases = [('name = "economy-reader"', 'name = "wrong"', "file stem"),
                         ('description = "Scoped worker"', '', "description"),
                         ('developer_instructions = "Do scoped work."', '', "developer_instructions"),
                         ('name = "economy-reader"', 'name = "economy-reader"\nunknown = "value"', "unknown")]
            else:
                cases = [("name: economy-reader", "name: wrong", "file stem"),
                         (next(x for x in original.splitlines() if x.startswith("description:")), "", "description"),
                         ("name: economy-reader", "name: economy-reader\nunknown: value", "unknown")]
            for before, after, expected in cases:
                with self.subTest(runtime=runtime, expected=expected):
                    path.write_text(original.replace(before, after))
                    ok, report = self.validate_fixture()
                    self.assertFalse(ok, report)
                    self.assertTrue(any(expected in error for error in report["errors"]), report)
            path.write_text(original)

    def test_missing_profile_in_each_runtime_fails_whole_bundle(self):
        for runtime in register.RUNTIMES:
            path = register.expected_entries(self.source, self.target, runtime, True)[0][1]
            original = path.read_text()
            path.unlink()
            ok, report = self.validate_fixture()
            self.assertFalse(ok, report)
            self.assertTrue(any(runtime + "/" in error for error in report["errors"]), report)
            path.write_text(original)

    def test_block_and_inline_yaml_lists_and_rejection_of_nested_data(self):
        path = self.root / "metadata.md"
        for value in ("tools:\n  - read_file\n  - grep", "tools: [read_file, grep]"):
            path.write_text("---\n" + value + "\n---\nBody")
            self.assertEqual(register._parse_simple_frontmatter(path)[0]["tools"], ["read_file", "grep"])
        for value in ("tools:\n  - {nested: value}", "tools: [read_file, [nested]]",
                      "tools:\n  nested: value", "tools:\n  - true"):
            path.write_text("---\n" + value + "\n---\nBody")
            with self.assertRaises(ValueError):
                register._parse_simple_frontmatter(path)

    def test_codex_fallback_multiline_tables_optional_keys_and_malformed_input(self):
        path = register.expected_entries(self.source, self.target, "codex", True)[0][1]
        original = path.read_text()
        text = original.replace('"Do scoped work."', chr(34)*3 + "\nDo scoped\nwork.\n" + chr(34)*3)
        text += 'model = "gpt-test"\nmodel_reasoning_effort = "low"\nmodel_reasoning_summary = "auto"\nmodel_verbosity = "low"\n[mcp_servers.demo]\ncommand = "example"\nargs = ["one", "two"]\n'
        path.write_text(text)
        with patch.object(register, "tomllib", None):
            register._validate_profile(path, "codex")
            self.assertIn("Do scoped", register._read_profile(path)[1])
            for broken in ('name = "unterminated', 'name = "a"\nname = "b"', "name = nope",
                           'developer_instructions = ' + chr(34)*3 + 'unterminated',
                           '[demo]\n[demo]', "name = 42\n[name]"):
                with self.subTest(broken=broken):
                    with self.assertRaises(ValueError):
                        register._fallback_toml(broken)
        path.write_text(original)

    def test_codex_uses_tomllib_when_available(self):
        from unittest.mock import Mock
        parser = Mock()
        parser.loads.return_value = {"developer_instructions": "instructions"}
        path = register.expected_entries(self.source, self.target, "codex", True)[0][1]
        with patch.object(register, "tomllib", parser):
            self.assertEqual(register._read_profile(path)[1], "instructions")
        parser.loads.assert_called_once()

    def test_all_runtime_locks_coordinate_at_configuration_base(self):
        for runtime in register.RUNTIMES:
            for agents_only in (False, True):
                target = self.root / (runtime + str(agents_only))
                target.mkdir()
                lock = target / ".model-sommelier.lock"
                lock.mkdir()
                entries = register.expected_entries(self.source, target, runtime, agents_only)
                self.assertFalse(register.install_entries(entries)[0])
                self.assert_no_registrations(entries)
                self.assertTrue(lock.is_dir())

    def test_all_runtime_publish_failure_restores_conflicts(self):
        for runtime in register.RUNTIMES:
            with self.subTest(runtime=runtime):
                target = self.root / runtime
                entries = register.expected_entries(self.source, target, runtime, True)
                for _, _, destination in entries:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_text("preserve local work")
                original = register.os.replace
                injected = False
                def fail_once(source, destination, *args, **kwargs):
                    nonlocal injected
                    if Path(destination) == entries[-1][2] and not injected:
                        injected = True
                        raise OSError("injected publish failure")
                    return original(source, destination, *args, **kwargs)
                with patch.object(register.os, "replace", side_effect=fail_once):
                    ok, _ = register.install_entries(entries, force=True, copy_mode=True)
                self.assertFalse(ok)
                self.assertTrue(injected)
                for _, _, destination in entries:
                    self.assertEqual(destination.read_text(), "preserve local work")
                self.assertFalse((target / ".model-sommelier.lock").exists())

    def test_new_runtime_allowed_keys(self):
        for runtime, allowed in (("gemini-cli", register.GEMINI_KEYS),
                                 ("antigravity", register.ANTIGRAVITY_KEYS)):
            path = register.expected_entries(self.source, self.target, runtime, True)[0][1]
            original = path.read_text()
            extra = "".join(key + ": value\n" for key in sorted(allowed - {"name", "description", "tools"}))
            path.write_text(original.replace("tools:", extra + "tools:"))
            self.assertTrue(self.validate_fixture()[0])
            path.write_text(original)

    def test_codex_required_fields_must_be_strings(self):
        path = register.expected_entries(self.source, self.target, "codex", True)[0][1]
        original = path.read_text()
        for key, value in (("description", "Scoped worker"), ("developer_instructions", "Do scoped work.")):
            path.write_text(original.replace(f'{key} = "{value}"', f'{key} = ["value"]'))
            self.assertFalse(self.validate_fixture()[0])
        path.write_text(original)


if __name__ == "__main__":
    unittest.main()
