"""Offline tests of the two separately distributed T3 discovery helpers."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SCRIPT = SKILLS / "team-up/scripts/t3_catalog.py"
COMPANION = SKILLS / "model-sommelier/scripts/t3_catalog.py"
spec = importlib.util.spec_from_file_location("t3_catalog", SCRIPT)
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


def timestamp(hours=0):
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat().replace("+00:00", "Z")


def model(slug, **features):
    return {"slug": slug, "name": slug, "isCustom": False, "capabilities": None, **features}


def provider(instance="lab_2", **fields):
    return {
        "providerInstanceId": instance,
        "driverKind": "newDriver",
        "canRunChildTask": True,
        "canRunCrossProviderChildTask": True,
        "constraints": [],
        "omittedModels": 1,
        "models": [{"id": "listed", "options": [{"id": "live", "values": [True]}]}],
        **fields,
    }


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "T3 data"
        (self.home / "caches").mkdir(parents=True)
        (self.home / "userdata").mkdir()
        self.settings = self.home / "userdata/settings.json"
        self.write_prefs({})
        self.write_cache()

    def write_prefs(self, prefs):
        self.settings.write_text(
            json.dumps({"providerModelPreferences": prefs, "other": "PRIVATE-SETTING"}), encoding="utf-8"
        )

    def write_cache(self, instance="lab_2", **fields):
        path = self.home / "caches" / (instance + ".json")
        data = {
            "instanceId": instance,
            "driver": "newDriver",
            "enabled": True,
            "installed": True,
            "status": "ready",
            "checkedAt": timestamp(),
            "auth": {"account": "PRIVATE-ID"},
            "message": "PRIVATE-MESSAGE",
            "skills": [{"name": "PRIVATE-SKILL"}],
            "models": [model("listed"), model("lab/v2:code", isLegacy=True)],
            **fields,
        }
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def expand(self, **fields):
        broker = {"providers": [provider(**fields)]}
        return catalog.reconcile(self.home, broker)["providers"][0]

    def command(self, *args, stdin="", script=SCRIPT, home=None):
        return subprocess.run(
            [sys.executable, str(script), *args],
            input=stdin,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
            env=dict(os.environ, T3CODE_HOME=str(home or self.home)),
        )

    def test_each_bundle_works_alone_and_does_not_persist_results(self):
        self.assertEqual(SCRIPT.read_bytes(), COMPANION.read_bytes())
        broker = {"providers": [provider()], "parentThreadId": "PRIVATE-THREAD"}
        before = {path: path.read_bytes() for path in self.home.rglob("*") if path.is_file()}
        for script in (SCRIPT, COMPANION):
            result = self.command("--unfiltered", stdin=json.dumps(broker), script=script)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("PRIVATE", result.stdout + result.stderr)
            (item,) = json.loads(result.stdout)["providers"]
            self.assertEqual(item["additionalModels"], [])
            self.assertEqual(item["hiddenLegacy"], 1)
            self.assertNotIn("lab/v2:code", result.stdout)
            self.assertEqual(item["unresolved"], 0)
            self.assertIn("checkedAt", item)
            result = self.command(
                "--unfiltered", "--include-legacy", stdin=json.dumps(broker), script=script
            )
            (item,) = json.loads(result.stdout)["providers"]
            self.assertEqual(item["additionalModels"], [{"id": "lab/v2:code", "isLegacy": True}])
            self.assertNotIn("hiddenLegacy", item)
        self.assertEqual(before, {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()})

    def test_no_fixed_limit_or_provider_allowlist(self):
        rows = [model(f"gateway/org/engine-{i}:trial") for i in range(517)]
        self.write_cache("Studio-3", driver="newGateway", models=rows)
        extra = self.expand(
            providerInstanceId="Studio-3",
            driverKind="newGateway",
            models=[{"id": m["slug"]} for m in rows[:8]],
            omittedModels=509,
        )
        self.assertEqual([m["id"] for m in extra["additionalModels"]], [m["slug"] for m in rows[8:]])

    def test_documented_broker_example_is_executable(self):
        guide = (SKILLS / "team-up/references/harnesses.md").read_text(encoding="utf-8")
        sample = guide.split("## Expand a local T3 shortlist")[1].split("```json\n")[1].split("```")[0]
        row = json.loads(sample)["providers"][0]
        listed = [model(m["id"]) for m in row["models"]]
        self.write_cache(
            row["providerInstanceId"], driver=row["driverKind"], models=listed + [model("extra")]
        )
        for script in (SCRIPT, COMPANION):
            result = self.command("--unfiltered", stdin=sample, script=script)
            self.assertEqual(result.returncode, 0, result.stderr)
            (item,) = json.loads(result.stdout)["providers"]
            self.assertEqual(item["additionalModels"], [{"id": "extra"}])
            self.assertEqual(item["unresolved"], 0)

    def test_options_are_model_specific_typed_and_selectable(self):
        descriptors = [
            {
                "type": "select",
                "id": "depth",
                "promptInjectedValues": ["prompt-only"],
                "options": [{"id": "auto", "isDefault": True}, {"id": "high"}, {"id": "prompt-only"}],
            },
            {"type": "boolean", "id": "stream", "currentValue": False},
            {
                "type": "select",
                "id": "level",
                "options": [{"id": "a"}, {"id": "b"}],
                "currentValue": "b",
            },
        ]
        self.write_cache(
            models=[
                model("listed"),
                model(
                    "lab/v2:code",
                    name="Example Code",
                    capabilities={"optionDescriptors": descriptors, "other": "PRIVATE"},
                ),
            ]
        )
        (entry,) = self.expand()["additionalModels"]
        self.assertEqual(
            entry,
            {
                "id": "lab/v2:code",
                "label": "Example Code",
                "options": [
                    {"id": "depth", "values": ["auto", "high"], "default": "auto"},
                    {"id": "stream", "values": [False, True], "default": False},
                    {"id": "level", "values": ["a", "b"], "default": "b"},
                ],
            },
        )

    def test_visibility_order_and_pinned_custom_model(self):
        self.write_prefs(
            {
                "lab_2": {
                    "hiddenModels": ["hidden", "custom"],
                    "modelOrder": ["custom", "z", "listed", "a"],
                }
            }
        )
        self.write_cache(
            models=[
                model("listed"),
                model("hidden"),
                model("a"),
                model("custom", isCustom=True),
                model("z"),
            ]
        )
        out = self.expand(models=[{"id": "custom"}, {"id": "listed"}], omittedModels=2)
        self.assertEqual(out["additionalModels"], [{"id": "z"}, {"id": "a"}])
        self.assertNotIn("hidden", self.command("--local").stdout)

    def test_removed_custom_model_cannot_reappear_from_cache(self):
        self.write_cache(models=[model("listed"), model("removed", isCustom=True)])
        self.assertEqual(self.expand()["unresolved"], 1)

    def test_distinct_instances_and_independent_fallback(self):
        self.write_cache("lab", models=[model("listed"), model("lab/v2:code")])
        self.write_cache("lab_3", driver="renamed")
        response = {"providers": [provider(), provider("lab"), provider("lab_3")]}
        a, b, c = catalog.reconcile(self.home, response, include_legacy=True)["providers"]
        self.assertEqual([a["providerInstanceId"], b["providerInstanceId"]], ["lab_2", "lab"])
        self.assertEqual(a["additionalModels"][0]["id"], b["additionalModels"][0]["id"])
        self.assertNotIn("isLegacy", b["additionalModels"][0])
        self.assertEqual(c["unresolved"], 1)
        self.assertEqual(c["additionalModels"], [])

    def test_blocked_or_complete_routes_do_not_touch_local_data(self):
        rows = [
            provider("one", canRunChildTask=False),
            provider("two", constraints=["limited"]),
            provider("three", omittedModels=0),
            provider("four", omittedModels=None),
            provider("five", canRunChildTask="false"),
            provider("six", constraints=None),
        ]
        with patch.object(catalog, "read_object", side_effect=AssertionError("unnecessary read")):
            self.assertEqual(catalog.reconcile(self.home, {"providers": rows}), {"providers": []})

    def test_missing_or_different_live_ids_and_count_mismatch(self):
        for inputs in [
            {"omittedModels": 2},
            {"models": [{"id": "workspace-only"}]},
            {"models": [{"id": "listed"}, {"id": "listed"}]},
        ]:
            with self.subTest(inputs=inputs):
                result = self.expand(**inputs)
                self.assertEqual(result["additionalModels"], [])
                self.assertEqual(result["unresolved"], inputs.get("omittedModels", 1))

    def test_stale_disabled_retained_or_inconsistent_snapshots(self):
        for changes in [
            {"driver": "other"},
            {"instanceId": "other"},
            {"status": "disabled"},
            {"enabled": False},
            {"installed": False},
            {"availability": "unavailable"},
            {"modelsRetained": True},
            {"modelsIncomplete": True},
            {"checkedAt": timestamp(-25)},
            {"checkedAt": timestamp(1)},
            {"checkedAt": "unrecognized"},
            {"checkedAt": "2026-12-17T12:22:11"},
            {"auth": {"status": "unauthenticated"}},
            {"models": [model("listed"), model("listed")]},
        ]:
            with self.subTest(keys=changes.keys()):
                self.write_cache(**changes)
                result = self.expand()
                self.assertEqual(result["unresolved"], 1)
                self.assertEqual(result["additionalModels"], [])
                self.assertTrue(result["reason"])

    def test_unknown_control_does_not_hide_other_models_or_invent_values(self):
        controls = [{"type": "number", "id": "depth"}]
        self.write_cache(
            status="warning",
            models=[
                model("listed"),
                model("new", capabilities={"optionDescriptors": controls}),
                model("other"),
            ],
        )
        result = self.expand(omittedModels=2)
        self.assertTrue(result["warning"])
        self.assertEqual(
            result["additionalModels"], [{"id": "new", "optionsUnknown": True}, {"id": "other"}]
        )

    def test_same_ids_in_different_order_are_not_a_match(self):
        self.write_cache(models=[model("first"), model("listed"), model("other")])
        out = self.expand(models=[{"id": "listed"}, {"id": "first"}])
        self.assertEqual(out["unresolved"], 1)
        self.assertFalse(out["additionalModels"])

    def test_invalid_or_absent_files_do_not_disclose_raw_data(self):
        for path in [self.write_cache(), self.settings]:
            self.write_cache()
            path.write_text("PRIVATE-unparseable", encoding="utf-8")
            response = self.expand()
            self.assertEqual(response["unresolved"], 1)
            self.assertNotIn("PRIVATE", str(response))
            path.unlink()
            if path == self.settings:
                path.parent.rmdir()
            self.assertEqual(self.expand()["unresolved"], 1)

    def test_defaults_and_client_preferences_when_server_settings_are_absent(self):
        self.settings.unlink()
        self.assertEqual(self.expand()["unresolved"], 0)
        hidden = {"lab_2": {"hiddenModels": ["lab/v2:code"]}}
        client = self.settings.with_name("client-settings.json")
        client.write_text(json.dumps({"providerModelPreferences": hidden}), encoding="utf-8")
        self.assertEqual(self.expand()["unresolved"], 1)
        self.assertNotIn("lab/v2:code", self.command("--local").stdout)
        self.write_prefs({})
        self.assertEqual(self.expand()["unresolved"], 0)

    def test_unreadable_preferences_do_not_expose_hidden_models(self):
        self.write_prefs({"lab_2": {"hiddenModels": ["lab/v2:code"]}})
        with patch.object(Path, "open", side_effect=PermissionError("PRIVATE")):
            result = self.expand()
            self.assertEqual(result["unresolved"], 1)
            self.assertNotIn("PRIVATE", str(result))
            self.assertFalse(result["additionalModels"])

    def test_rejects_filtered_remote_duplicate_and_malformed_broker_input(self):
        data = {"providers": [provider()]}
        for value in [
            None,
            [],
            {"search": "v2", **data},
            {"environmentId": "other", **data},
            {"providers": [provider(), provider()]},
            {"providers": [provider("../outside")]},
            {"providers": [provider(omittedModels=True)]},
        ]:
            result = self.command("--unfiltered", stdin=json.dumps(value))
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)

    def test_file_links_are_not_read(self):
        path = self.write_cache()
        other = path.rename(self.home / "elsewhere.json")
        try:
            path.symlink_to(other)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.expand()["unresolved"], 1)

    def test_local_browse_excludes_disabled_placeholders_and_uses_explicit_home(self):
        self.write_cache("unavailable", enabled=False, models=[model("inaccessible")])
        result = self.command("--local", "--base-dir", str(self.home), home=self.home / "other")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("lab/v2:code", result.stdout)
        self.assertIn("1 legacy hidden", result.stdout)
        self.assertIn("--include-legacy", result.stdout)
        self.assertIn("listed  |  no reasoning selector listed", result.stdout)
        self.assertNotIn("inaccessible", result.stdout)
        result = self.command("--local", "--include-legacy")
        self.assertIn("lab/v2:code [legacy]", result.stdout)
        self.assertIn("2 instance/model pairs", result.stdout)
        self.assertNotIn("inaccessible", result.stdout)
        self.assertNotIn("PRIVATE", result.stdout)

    def test_current_entries_and_omission_counts_survive_legacy_filtering(self):
        self.write_cache(
            models=[
                model("listed"),
                model("old", isLegacy=True),
                model("v1"),
                model("v9", isLegacy=True),
                model("live"),
            ]
        )
        item = self.expand(omittedModels=4)
        self.assertEqual(item["additionalModels"], [{"id": "v1"}, {"id": "live"}])
        self.assertEqual((item["unresolved"], item["hiddenLegacy"]), (0, 2))
        self.assertEqual(self.expand(omittedModels=2)["unresolved"], 2)
        self.write_prefs({"lab_2": {"hiddenModels": ["v9"]}})
        self.assertNotIn("v9", self.command("--local", "--include-legacy").stdout)
        self.assertEqual(self.expand(omittedModels=3)["hiddenLegacy"], 1)

    def test_favorite_and_inherited_legacy_models_are_annotated_without_leaking_ids(self):
        self.write_cache(models=[model("listed"), model("retired", isLegacy=True)])
        for favorite in [False, True]:
            broker = {
                "providers": [
                    provider(
                        omittedModels=0,
                        models=[{"id": "listed"}, {"id": "retired", "favorite": favorite}],
                    )
                ]
            }
            if not favorite:
                broker["inheritedProviderInstanceId"] = "lab_2"
            (row,) = catalog.reconcile(self.home, broker)["providers"]
            self.assertEqual(row["listedLegacyIndexes"], [1])
            self.assertEqual(row["hiddenLegacy"], 1)
            self.assertNotIn("retired", json.dumps(row))
            self.assertEqual(row["unresolved"], 0)
            (revealed,) = catalog.reconcile(self.home, broker, include_legacy=True)["providers"]
            self.assertNotIn("hiddenLegacy", revealed)
            self.assertEqual(revealed["listedLegacyIndexes"], [1])

    def test_legacy_only_snapshot_is_available_on_request(self):
        self.write_cache(models=[model("previous", isLegacy=True)])
        out = self.command("--local")
        self.assertEqual(out.returncode, 0)
        self.assertIn("0 shown, 1 legacy hidden", out.stdout)
        self.assertNotIn("previous", out.stdout)
        self.assertIn("previous [legacy]", self.command("--local", "--include-legacy").stdout)

    def test_reasoning_uses_model_specific_selectors_and_defaults(self):
        for key in ["effort", "reasoningEffort", "thought_level", "thinkingLevel", "reasoning_effort"]:
            with self.subTest(key=key):
                descriptor = {
                    "id": key,
                    "type": "select",
                    "currentValue": "Deep",
                    "options": [{"id": "Light"}, {"id": "Deep"}, {"id": "prompt-only"}],
                    "promptInjectedValues": ["prompt-only"],
                }
                self.write_cache(models=[model("x", capabilities={"optionDescriptors": [descriptor]})])
                out = self.command("--local")
                self.assertIn(f"{key} = Light, Deep (default Deep)", out.stdout)
                self.assertNotIn("prompt-only", out.stdout)

    def test_provider_role_overrides_names_and_mode_and_tier_stay_separate(self):
        descriptors = [
            {"id": "effort", "type": "select", "role": "mode", "options": [{"id": "admin"}]},
            {"id": "serviceTier", "type": "select", "options": [{"id": "priority"}]},
            {"id": "fastMode", "type": "boolean"},
            {"id": "variant", "type": "select", "options": [{"id": "code"}]},
            {
                "id": "vendor/depth",
                "role": "reasoning",
                "type": "select",
                "options": [{"id": "balanced", "isDefault": True}, {"id": "intense"}],
            },
        ]
        self.write_cache(
            models=[model("listed"), model("custom", capabilities={"optionDescriptors": descriptors})]
        )
        self.assertIn(
            "vendor/depth = balanced, intense (default balanced)", self.command("--local").stdout
        )
        for noise in ("admin", "fastMode", "variant", "priority"):
            self.assertNotIn(noise, self.command("--local").stdout)
        options = self.expand()["additionalModels"][0]["options"]
        self.assertEqual([o["id"] for o in options if o.get("role") == "reasoning"], ["vendor/depth"])
        self.assertEqual(len(options), 5)

    def test_same_id_can_have_different_reasoning_levels_on_two_instances(self):
        for instance, levels in [("lab_2", ["low", "high"]), ("lab", ["none", "intense"])]:
            controls = [
                {
                    "type": "select",
                    "id": "variant",
                    "label": "Reasoning effort",
                    "options": [{"id": x} for x in levels],
                }
            ]
            self.write_cache(
                instance, models=[model("same", capabilities={"optionDescriptors": controls})]
            )
        out = self.command("--local").stdout
        self.assertEqual(out.count("Provider newDriver"), 1)
        self.assertIn("2 instance/model pairs shown, 1 distinct model ID", out)
        self.assertIn("same  |  variant = none, intense", out.split("lab_2 (")[0])
        self.assertIn("same  |  variant = low, high", out.split("lab_2 (")[1])

    def test_instances_group_by_provider_and_requested_legacy_ids_follow_current(self):
        self.write_cache("a", driver="one", models=[model("old", isLegacy=True), model("now")])
        self.write_cache("b", driver="two", models=[model("other")])
        self.write_cache("c", driver="one", models=[model("third")])
        out = self.command("--local", "--include-legacy").stdout
        group = out.split("Provider one\n")[1].split("Provider two\n")[0]
        self.assertIn("Instance a (", group)
        self.assertIn("Instance c (", group)
        self.assertNotIn("Instance b (", group)
        self.assertLess(group.index("now  |"), group.index("old [legacy]"))

    def test_unknown_control_does_not_erase_a_verified_reasoning_setting(self):
        controls = [
            {"type": "number", "id": "unrelated"},
            {"type": "boolean", "id": "think", "role": "reasoning", "currentValue": False},
        ]
        self.write_cache(models=[model("reasoner", capabilities={"optionDescriptors": controls})])
        out = self.command("--local").stdout
        self.assertIn("think = false, true (default false)", out)
        self.assertIn("some controls unknown", out)

    def test_thinking_control_without_role_is_recognized_as_reasoning(self):
        controls = [{"type": "boolean", "id": "thinking", "label": "Thinking", "currentValue": True}]
        self.write_cache(
            models=[
                model("listed"),
                model("legacy-thinker", isLegacy=True, capabilities={"optionDescriptors": controls}),
            ]
        )
        out = self.command("--local", "--include-legacy").stdout
        self.assertIn("legacy-thinker [legacy]  |  thinking = false, true (default true)", out)
        broker = {"providers": [provider()]}
        (entry,) = catalog.reconcile(self.home, broker, include_legacy=True)["providers"][0][
            "additionalModels"
        ]
        self.assertEqual(
            entry["options"],
            [{"id": "thinking", "values": [False, True], "role": "reasoning", "default": True}],
        )

    def test_prompt_injected_current_value_falls_back_to_selectable_default(self):
        controls = [
            {
                "type": "select",
                "id": "effort",
                "currentValue": "prompt-only",
                "promptInjectedValues": ["prompt-only"],
                "options": [
                    {"id": "low"},
                    {"id": "medium", "isDefault": True},
                    {"id": "prompt-only"},
                ],
            }
        ]
        self.write_cache(
            models=[model("listed"), model("extra", capabilities={"optionDescriptors": controls})]
        )
        (entry,) = self.expand()["additionalModels"]
        self.assertEqual(
            entry["options"],
            [{"id": "effort", "values": ["low", "medium"], "role": "reasoning", "default": "medium"}],
        )

    def test_explicit_null_optional_fields_and_variable_precision_timestamps(self):
        controls = [
            {
                "type": "select",
                "id": "effort",
                "promptInjectedValues": None,
                "options": [{"id": "low"}, {"id": "high", "isDefault": True}],
            }
        ]
        self.write_prefs({"lab_2": {"hiddenModels": None, "modelOrder": None}})
        for frac in ("", ".5", ".48", ".4891", ".123456789"):
            stamp = (
                (datetime.now(timezone.utc) - timedelta(minutes=5))
                .strftime("%Y-%m-%dT%H:%M:%S")
                + frac
                + "z"
            )
            with self.subTest(stamp=stamp):
                self.write_cache(
                    auth=None,
                    checkedAt=stamp,
                    models=[
                        model("listed", isLegacy=None, capabilities={"optionDescriptors": None}),
                        model("extra", isLegacy=None, capabilities={"optionDescriptors": controls}),
                    ],
                )
                result = self.expand()
                self.assertEqual(result["unresolved"], 0)
                self.assertEqual(
                    result["additionalModels"],
                    [
                        {
                            "id": "extra",
                            "options": [
                                {
                                    "id": "effort",
                                    "values": ["low", "high"],
                                    "role": "reasoning",
                                    "default": "high",
                                }
                            ],
                        }
                    ],
                )
        # Non-null invalid types must still fail closed.
        self.write_cache(auth="invalid")
        self.assertEqual(self.expand()["unresolved"], 1)
        self.write_cache(models=[model("listed"), model("extra", isLegacy="yes")])
        self.assertEqual(self.expand()["unresolved"], 1)


if __name__ == "__main__":
    unittest.main()
