#!/usr/bin/env python3
"""Read local T3 Code model metadata. No network, launches or writes.

Keep this file identical in both independently installable skills.
"""

import argparse
import json
import os
import re
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# T3's provider instance and driver slug grammar. Model IDs are much less restricted.
INSTANCE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
MAX_AGE = timedelta(hours=24)  # Local confidence limit, not a T3 expiry guarantee.


class Unavailable(Exception):
    """Only fixed, non-sensitive messages may be returned to the caller."""


def require(condition, message="invalid model metadata"):
    if not condition:
        raise Unavailable(message)


def identifier(value):
    require(isinstance(value, str) and value.strip() == value and value and value.isprintable())
    return value


def strings(values):
    require(isinstance(values, list))
    return [identifier(value) for value in values]


def read_object(path, *, optional=False):
    try:
        require(not path.parent.is_symlink(), "unsafe metadata directory")
        require(stat.S_ISREG(path.lstat().st_mode), "unsafe metadata file")
        with path.open(encoding="utf-8") as stream:
            data = json.load(stream)
    except FileNotFoundError:
        if optional and path.parent.is_dir():
            return {}
        raise Unavailable("missing local metadata") from None
    except (OSError, ValueError, RecursionError):
        raise Unavailable("unreadable local metadata") from None
    require(isinstance(data, dict))
    return data


def preferences(home):
    # An untouched installation can have no settings file. An unreadable one
    # might contain hidden models, so never treat a failed read as defaults.
    for filename in ("settings.json", "client-settings.json"):
        prefs = read_object(home / "userdata" / filename, optional=True).get("providerModelPreferences")
        if prefs is not None:
            require(isinstance(prefs, dict), "invalid model preferences")
            return prefs
    return {}


def reasoning_control(descriptor):
    """Prefer the provider's role. Older catalogs use an ID or a descriptive label."""
    if descriptor.get("role") is not None:
        return descriptor["role"] == "reasoning"
    for field in ("id", "label"):
        name = descriptor.get(field)
        if isinstance(name, str) and re.sub(r"[ _-]", "", name).casefold() in {
            "effort",
            "reasoning",
            "reasoningeffort",
            "reasoninglevel",
            "thinking",
            "thinkinglevel",
            "thinkingeffort",
            "thoughtlevel",
        }:
            return True
    return False


def option(descriptor):
    require(isinstance(descriptor, dict))
    result = {"id": identifier(descriptor.get("id"))}
    default = descriptor.get("currentValue")
    fallback_default = None
    if descriptor.get("type") == "boolean":
        values = [False, True]
    else:
        require(descriptor.get("type") == "select")
        raw_excluded = descriptor.get("promptInjectedValues")
        excluded = set() if raw_excluded is None else set(strings(raw_excluded))
        choices = descriptor.get("options")
        require(isinstance(choices, list))
        values = []
        for choice in choices:
            require(isinstance(choice, dict))
            name = identifier(choice.get("id"))
            if name not in excluded:
                values.append(name)
                if fallback_default is None and choice.get("isDefault") is True:
                    fallback_default = name
    result["values"] = values
    if reasoning_control(descriptor):
        result["role"] = "reasoning"
    if isinstance(default, (str, bool)) and default in values:
        result["default"] = default
    elif isinstance(fallback_default, str) and fallback_default in values:
        result["default"] = fallback_default
    return result


def model_entry(model):
    entry = {"id": model["slug"]}
    name = model.get("name")
    if isinstance(name, str) and name.isprintable() and name.strip() and name != entry["id"]:
        entry["label"] = name
    if model.get("isLegacy") is True:
        entry["isLegacy"] = True
    capabilities = model.get("capabilities")
    if capabilities is None:
        return entry
    try:
        require(isinstance(capabilities, dict))
        raw_descriptors = capabilities.get("optionDescriptors")
        descriptors = [] if raw_descriptors is None else raw_descriptors
        require(isinstance(descriptors, list))
        options = []
        for descriptor in descriptors:
            try:
                options.append(option(descriptor))
            except Unavailable:
                entry["optionsUnknown"] = True
        if options:
            require(len({item["id"] for item in options}) == len(options))
            entry["options"] = options
    except Unavailable:
        # An unfamiliar option type should not hide the model or its siblings.
        entry["optionsUnknown"] = True
    return entry


def reasoning_summary(entry):
    controls = []
    for control in entry.get("options", []):
        if control.get("role") != "reasoning":
            continue
        values = ", ".join(str(v).lower() if isinstance(v, bool) else v for v in control["values"])
        summary = f"{control['id']} = {values or 'no selectable levels'}"
        if "default" in control:
            default = control["default"]
            summary += f" (default {str(default).lower() if isinstance(default, bool) else default})"
        controls.append(summary)
    if entry.get("optionsUnknown"):
        controls.append("some controls unknown")
    return " | ".join(controls) or "no reasoning selector listed"


def parse_timestamp(value):
    text = identifier(value)
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    match = re.fullmatch(
        r"(\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}:\d{2})(?:\.(\d+))?([+-]\d{2}:\d{2})",
        text,
    )
    require(match is not None, "invalid snapshot date")
    base, frac, offset = match.groups()
    if frac is not None:
        # Python 3.9's fromisoformat only accepts 3 or 6 fractional digits.
        frac = (frac + "000000")[:6]
        text = f"{base}.{frac}{offset}"
    else:
        text = f"{base}{offset}"
    try:
        return datetime.fromisoformat(text)
    except (TypeError, ValueError, OverflowError):
        raise Unavailable("invalid snapshot date") from None


def snapshot(home, instance, prefs, driver=None):
    require(INSTANCE.fullmatch(instance), "invalid provider instance")
    data = read_object(home / "caches" / (instance + ".json"))
    require(
        data.get("instanceId") == instance
        and INSTANCE.fullmatch(identifier(data.get("driver")))
        and (driver is None or data["driver"] == driver),
        "provider identity mismatch",
    )
    raw_auth = data.get("auth")
    auth = {} if raw_auth is None else raw_auth
    require(
        data.get("enabled") is True
        and data.get("installed") is True
        and data.get("status") in ("ready", "warning")
        and data.get("availability") != "unavailable"
        and isinstance(auth, dict)
        and auth.get("status") != "unauthenticated",
        "provider snapshot not ready",
    )
    require(
        not data.get("modelsRetained") and not data.get("modelsIncomplete"),
        "retained or incomplete snapshot",
    )
    checked = identifier(data.get("checkedAt"))
    try:
        age = datetime.now(timezone.utc) - parse_timestamp(checked)
    except (TypeError, ValueError, OverflowError):
        raise Unavailable("invalid snapshot date") from None
    require(timedelta(0) <= age <= MAX_AGE, "stale snapshot or clock mismatch")

    raw_pref = prefs.get(instance)
    pref = {} if raw_pref is None else raw_pref
    require(isinstance(pref, dict), "invalid model preferences")
    raw_hidden = pref.get("hiddenModels")
    raw_order = pref.get("modelOrder")
    hidden = set() if raw_hidden is None else set(strings(raw_hidden))
    order = [] if raw_order is None else strings(raw_order)
    rank = {slug: i for i, slug in enumerate(order)}
    rows = data.get("models")
    require(isinstance(rows, list))
    visible = {}
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("isCustom"), bool))
        is_legacy = row.get("isLegacy")
        require(is_legacy is None or isinstance(is_legacy, bool))
        slug = identifier(row.get("slug"))
        if slug in hidden and not row["isCustom"]:
            continue
        require(slug not in visible, "duplicate model ID")
        visible[slug] = row
    ordered = sorted(visible, key=lambda slug: rank.get(slug, len(order)))
    return checked, [visible[slug] for slug in ordered], data["status"], data["driver"]


def reconcile(home, broker, *, include_legacy=False):
    """Annotate the live list and return additions without changing its launch permissions."""
    require(
        isinstance(broker, dict)
        and not broker.get("search")
        and not broker.get("environmentId")
        and isinstance(broker.get("providers"), list),
        "expected unfiltered local providers",
    )
    output = []
    seen = set()
    prefs = None
    for provider in broker["providers"]:
        require(isinstance(provider, dict), "invalid broker provider")
        instance = identifier(provider.get("providerInstanceId"))
        require(INSTANCE.fullmatch(instance) and instance not in seen, "invalid or repeated instance")
        seen.add(instance)
        if provider.get("canRunChildTask") is not True or provider.get("constraints") != []:
            continue
        omitted = provider.get("omittedModels")
        if omitted is None:
            omitted = 0
        require(type(omitted) is int and omitted >= 0, "invalid omission count")
        listed = provider.get("models")
        require(isinstance(listed, list) and all(isinstance(m, dict) for m in listed))
        # T3 can include favorites and the inherited model despite their legacy status.
        pinned = instance == broker.get("inheritedProviderInstanceId") or any(
            m.get("favorite") is True for m in listed
        )
        if not omitted and not (listed and pinned):
            continue
        result = {"providerInstanceId": instance, "unresolved": omitted, "additionalModels": []}
        output.append(result)
        try:
            driver = identifier(provider.get("driverKind"))
            ids = [identifier(m.get("id")) for m in listed]
            known = set(ids)
            require(len(known) == len(ids), "duplicate broker ID")
            if prefs is None:
                prefs = preferences(home)
            checked, rows, status, _ = snapshot(home, instance, prefs, driver)
            # Workspace models are not persisted. A matching count alone is insufficient.
            require(
                [m["slug"] for m in rows if m["slug"] in known] == ids,
                "listed models differ from snapshot",
            )
            extra = [m for m in rows if m["slug"] not in known]
            require(len(extra) == omitted, "omission count differs from snapshot")
            require(not any(m["isCustom"] for m in extra), "unlisted custom model")
            # Count every matching omission before filtering. Never return the
            # names of hidden models, even if a pinned one is already listed.
            legacy = {m["slug"] for m in rows if m.get("isLegacy")}
            indexes = [i for i, slug in enumerate(ids) if slug in legacy]
            if indexes:
                result["listedLegacyIndexes"] = indexes
            if legacy and not include_legacy:
                result["hiddenLegacy"] = len(legacy)
                extra = [m for m in extra if m["slug"] not in legacy]
            result.update(
                checkedAt=checked, additionalModels=[model_entry(m) for m in extra], unresolved=0
            )
            if status == "warning":
                result["warning"] = True
        except Unavailable as exc:
            result["reason"] = str(exc)
    return {"providers": output}


def browse(home, *, include_legacy=False):
    """Standalone human-readable machine inventory, with no delegation claims."""
    prefs = preferences(home)
    directory = home / "caches"
    require(directory.is_dir() and not directory.is_symlink(), "no local provider snapshots")
    print("Local T3 snapshots only. Project access and workspace-specific models are unknown.")
    instances = []
    for path in directory.glob("*.json"):
        try:
            checked, models, status, driver = snapshot(home, path.stem, prefs)
        except Unavailable:
            continue
        if models:
            instances.append((driver, path.stem, checked, status, models))

    total = hidden = 0
    distinct = set()
    previous = None
    for driver, instance, checked, status, models in sorted(instances):
        if driver != previous:
            print(f"\nProvider {driver}")
            previous = driver
        shown = [m for m in models if not m.get("isLegacy")]
        if include_legacy:
            shown.extend(m for m in models if m.get("isLegacy"))
        skipped = len(models) - len(shown)
        hidden += skipped
        total += len(shown)
        counts = f"{len(shown)} shown" + (f", {skipped} legacy hidden" if skipped else "")
        print(
            f"  Instance {instance} ({counts})  {checked}"
            + (" [warning]" if status == "warning" else "")
        )
        for model in shown:
            distinct.add(model["slug"])
            label = model["slug"] + (" [legacy]" if model.get("isLegacy") else "")
            print(f"    {label}  |  {reasoning_summary(model_entry(model))}")
    pair_word = "pair" if total == 1 else "pairs"
    id_word = "ID" if len(distinct) == 1 else "IDs"
    print(f"\n{total} instance/model {pair_word} shown, {len(distinct)} distinct model {id_word}.")
    print("Stale or unavailable data is excluded.")
    if hidden:
        print(f"{hidden} legacy entries hidden. Use --include-legacy to show them.")
    return 0 if total or hidden else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, help="T3 data directory (T3CODE_HOME or ~/.t3)")
    parser.add_argument(
        "--include-legacy", action="store_true", help="also show models T3 marks as legacy"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--local", action="store_true", help="list models and reasoning levels by instance"
    )
    mode.add_argument(
        "--unfiltered",
        action="store_true",
        help="read unfiltered local broker JSON on stdin and print additions as JSON",
    )
    args = parser.parse_args()
    try:
        home = (args.base_dir or Path(os.environ.get("T3CODE_HOME") or "~/.t3")).expanduser()
        if args.local:
            return browse(home, include_legacy=args.include_legacy)
        result = reconcile(home, json.load(sys.stdin), include_legacy=args.include_legacy)
        print(json.dumps(result, separators=(",", ":")))
        return 0
    except Unavailable as exc:
        print(str(exc), file=sys.stderr)
    except (OSError, ValueError, RuntimeError):
        print("Cannot read local T3 metadata or broker JSON.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
