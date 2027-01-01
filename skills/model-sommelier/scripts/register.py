#!/usr/bin/env python3
"""Register, check, uninstall, or validate the model-sommelier skill and subagents."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import Any
from urllib.parse import unquote, urlsplit

try:
    import tomllib
except ImportError:
    tomllib = None


SKILL_NAME = "model-sommelier"
EXPECTED_AGENTS = (
    "economy-reader.md",
    "economy-analyst.md",
    "economy-worker.md",
)
ALLOWED_SKILL_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "allowed-tools",
    "metadata",
}
ALLOWED_AGENT_FRONTMATTER_KEYS = {
    "name",
    "description",
    "tools",
    "disallowedTools",
    "model",
    "effort",
    "permissionMode",
    "maxTurns",
    "skills",
    "mcpServers",
    "hooks",
    "memory",
    "background",
    "isolation",
    "initialPrompt",
    "color",
    "omitClaudeMd",
    "autoCompactWindow",
}


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def invoked_skill_root() -> Path:
    """Skill folder as invoked, without resolving a top-level skill symlink."""
    folder = Path(os.path.abspath(__file__)).parent.parent
    return folder.parent.resolve() / folder.name


# extension, personal base, project base, override option, register skill folder,
# loads agent files that are symbolic links
RUNTIMES = {
    "claude-code": (".md", ".claude", ".claude", "claude_dir", True, True),
    "codex": (".toml", ".codex", ".codex", "codex_dir", False, True),
    # Gemini CLI lists its agents directory with Dirent.isFile(), which is false
    # for a symbolic link, so a linked profile is silently never loaded.
    "gemini-cli": (".md", ".gemini", ".gemini", "gemini_dir", False, False),
    "antigravity": (".md", ".gemini/config", ".agents", "antigravity_dir", False, True),
}
GEMINI_KEYS = {"name", "description", "display_name", "kind", "tools", "mcp_servers", "model",
               "temperature", "max_turns", "timeout_mins"}
ANTIGRAVITY_KEYS = {"name", "description", "tools", "mainAgent", "subagent", "model",
                    "commandExecutionPolicy", "mcpServers", "skills", "plugins", "hooks",
                    "rules", "agents", "inheritCustomizations", "excludeDefaultComponents",
                    "hidden", "inheritMcp"}
CODEX_KEYS = {"name", "description", "developer_instructions", "model",
              "model_reasoning_effort", "model_reasoning_summary", "model_verbosity"}


def expected_entries(source_root: Path, target_dir: Path, runtime: str = "claude-code",
                     agents_only: bool = False) -> list[tuple[str, Path, Path]]:
    extension, _, _, _, register_skill, _ = RUNTIMES[runtime]
    entries: list[tuple[str, Path, Path]] = []
    if register_skill and not agents_only:
        entries.append(("skill", source_root, target_dir / "skills" / SKILL_NAME))
    for name in EXPECTED_AGENTS:
        filename = Path(name).stem + extension
        entries.append(("agent", source_root / "assets" / "agents" / runtime / filename,
                        target_dir / "agents" / filename))
    return entries


def _safe_resolve(path: Path) -> Path | None:
    try:
        return path.resolve(strict=True)
    except (OSError, RuntimeError):
        return None


IGNORED_NAMES = {"__pycache__", ".DS_Store"}
VALIDATION_TIMEOUT_SECONDS = 30
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def _tree_snapshot(root: Path) -> dict[str, str]:
    """Compare bytes, including empty directories; never follow internal symlinks."""
    snapshot: dict[str, str] = {}

    def visit(path: Path) -> None:
        mode = path.lstat().st_mode
        relative = str(path.relative_to(root))
        if stat.S_ISDIR(mode):
            snapshot[relative] = "directory"
            for child in sorted(path.iterdir()):
                if child.name not in IGNORED_NAMES:
                    visit(child)
        elif stat.S_ISREG(mode):
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
            snapshot[relative] = digest.hexdigest()
        else:
            raise ValueError(f"Symlink or special file is not a materialized bundle entry: {path}")

    visit(root)
    return snapshot


def _trees_match(source_dir: Path, dest_dir: Path) -> bool:
    try:
        return _tree_snapshot(source_dir) == _tree_snapshot(dest_dir)
    except (OSError, ValueError, RuntimeError):
        return False


def _files_match(source_file: Path, dest_file: Path) -> bool:
    if not source_file.is_file() or not dest_file.is_file() or dest_file.is_symlink():
        return False
    try:
        return _tree_snapshot(source_file) == _tree_snapshot(dest_file)
    except (OSError, ValueError, RuntimeError):
        return False


def inspect_entry(kind: str, source: Path, destination: Path) -> dict[str, Any]:
    target = _safe_resolve(source)
    if target is None or (kind == "skill" and not (target / "SKILL.md").is_file()):
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(source),
            "status": "missing-source",
            "managed": False,
            "mode": None,
        }

    try:
        is_link = destination.is_symlink()
        exists = destination.exists()
    except OSError as exc:
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(target),
            "status": "conflict-oserror",
            "managed": False,
            "mode": None,
            "detail": str(exc),
        }

    if not exists and not is_link:
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(target),
            "status": "missing",
            "managed": False,
            "mode": None,
        }

    if is_link:
        resolved_dest = _safe_resolve(destination)
        if resolved_dest is None:
            return {
                "kind": kind,
                "destination": str(destination),
                "source": str(target),
                "status": "conflict-broken-symlink",
                "managed": False,
                "mode": "symlink",
            }
        if resolved_dest != target:
            return {
                "kind": kind,
                "destination": str(destination),
                "source": str(target),
                "status": "conflict-wrong-target",
                "actual_target": str(resolved_dest),
                "managed": False,
                "mode": "symlink",
            }
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(target),
            "status": "ok",
            "managed": True,
            "mode": "symlink",
        }

    if kind == "skill" and _trees_match(target, destination):
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(target),
            "status": "ok",
            "managed": True,
            "mode": "copy",
        }
    if kind == "agent" and _files_match(target, destination):
        return {
            "kind": kind,
            "destination": str(destination),
            "source": str(target),
            "status": "ok",
            "managed": True,
            "mode": "copy",
        }

    return {
        "kind": kind,
        "destination": str(destination),
        "source": str(target),
        "status": "conflict-existing-path",
        "managed": False,
        "mode": "copy" if destination.exists() else None,
    }


def _remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def _link_target(source: Path, destination: Path, relative: bool) -> str:
    if not relative:
        return str(source.resolve())
    # A relative link is read from the directory that physically holds it, so
    # resolve linked ancestors (macOS /tmp, a linked home) before measuring.
    return os.path.relpath(source.resolve(), os.path.realpath(destination.parent))


def _registration_root(entries: list[tuple[str, Path, Path]]) -> Path:
    root = Path(os.path.commonpath([str(dst.parent.absolute()) for _, _, dst in entries]))
    # Full Claude and --agents-only operations must share the same lock.
    if root.name == "agents" and all(dst.parent.absolute() == root for _, _, dst in entries):
        return root.parent
    return root


def _preflight(entries: list[tuple[str, Path, Path]], *, validate_metadata: bool = True) -> list[dict[str, Any]]:
    """Check every source, destination and component parent before mutation."""
    statuses = [inspect_entry(kind, src, dst) for kind, src, dst in entries]
    try:
        source_paths = [src.resolve() for _, src, _ in entries]
        # Profiles-only registration must protect the bundle too, while allowing
        # sibling .agents/agents and .agents/skills/model-sommelier directories.
        for _, src, _ in entries:
            if src.parent.name in RUNTIMES and src.parent.parent.name == "agents":
                source_paths.append(src.parent.parent.parent.parent.resolve())
    except (OSError, RuntimeError) as exc:
        return [{**item, "status": "conflict-unsafe-layout", "managed": False, "detail": str(exc)} for item in statuses]
    root = _registration_root(entries)
    for (kind, source, destination), status in zip(entries, statuses):
        try:
            # Leaf registration symlinks are safe to replace; directory aliases are not.
            parent = destination.parent.absolute()
            while parent == root or root in parent.parents:
                if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                    raise ValueError(f"Registration parent must be a real directory: {parent}")
                parent = parent.parent
            resolved_parent = destination.parent.resolve()
            resolved_dest = resolved_parent / destination.name
            for src in source_paths:
                if resolved_parent == src or src in resolved_parent.parents:
                    raise ValueError(f"Registration would write inside its source: {destination}")
                if not destination.is_symlink() and (
                    resolved_dest == src or resolved_dest in src.parents
                ):
                    raise ValueError(f"Registration would replace its source or an ancestor: {destination}")
            if validate_metadata:
                # Installing rejects special files and internal links in source bundles.
                # Removing a registration must not depend on what the source looks like now.
                _tree_snapshot(source)
                metadata_path = source / "SKILL.md" if kind == "skill" else source
                metadata, body = _read_profile(metadata_path)
                expected_name = SKILL_NAME if kind == "skill" else source.stem
                description = metadata.get("description")
                if (metadata.get("name") != expected_name
                        or not isinstance(description, str) or not description.strip()
                        or not isinstance(body, str) or not body.strip()):
                    raise ValueError(f"Missing or invalid registration metadata: {source}")
                if kind == "agent" and source.parent.name in RUNTIMES:
                    # Same rules as --validate, so install never registers a profile validate rejects.
                    _validate_profile(source, source.parent.name)
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            status.update(status="conflict-unsafe-layout", managed=False, detail=str(exc))
    return statuses


def _change_entries(
    entries: list[tuple[str, Path, Path]],
    *,
    uninstall: bool = False,
    copy_mode: bool = False,
    relative_symlinks: bool = False,
    force: bool = False,
) -> tuple[bool, list[dict[str, Any]]]:
    statuses = _preflight(entries, validate_metadata=not uninstall)
    if any(
        item["status"] in {"missing-source", "conflict-unsafe-layout"}
        or (item["status"].startswith("conflict-") and not force)
        for item in statuses
    ):
        return False, statuses

    root = _registration_root(entries)
    created: list[Path] = []
    stage: Path | None = None
    lock = root / ".model-sommelier.lock"
    locked = False
    changed: list[tuple[Path, Path, bool]] = []
    committed = False

    def make_directory(path: Path) -> None:
        missing: list[Path] = []
        while not path.exists():
            missing.append(path)
            path = path.parent
        for directory in reversed(missing):
            directory.mkdir()
            created.append(directory)

    try:
        make_directory(root)
        lock.mkdir()  # Atomic coordination between instances; do not steal stale locks.
        locked = True
        current = _preflight(entries, validate_metadata=not uninstall)
        if current != statuses:
            raise ValueError("Registration changed during preflight; rerun the operation")
        stage = Path(tempfile.mkdtemp(prefix=".model-sommelier-stage-", dir=root))
        (stage / "new").mkdir()
        (stage / "old").mkdir()
        pending: list[int] = []
        preserve_backups = False
        for index, ((kind, source, destination), status) in enumerate(zip(entries, statuses)):
            if uninstall and status["status"] == "missing":
                continue
            if not uninstall and status["status"] == "ok":
                if copy_mode and status["mode"] == "copy":
                    continue
                if not copy_mode and status["mode"] == "symlink":
                    target = _link_target(source, destination, relative_symlinks)
                    if os.readlink(destination) == target:
                        continue
            pending.append(index)
            preserve_backups |= status["status"].startswith("conflict-")
            if uninstall:
                continue
            replacement = stage / "new" / str(index)
            if copy_mode:
                if kind == "skill":
                    shutil.copytree(source, replacement, ignore=shutil.ignore_patterns(*IGNORED_NAMES))
                else:
                    shutil.copy2(source, replacement)
            else:
                target = _link_target(source, destination, relative_symlinks)
                replacement.symlink_to(target, target_is_directory=source.is_dir())

        # Recheck content and parents after staging, before moving any destinations.
        if _preflight(entries, validate_metadata=not uninstall) != statuses:
            raise ValueError("Registration changed while staging replacements; nothing applied")
        # Recovery map survives an interrupted process; never automatically steal its lock.
        (stage / "restore-map.json").write_text(
            json.dumps({str(i): str(entries[i][2].absolute()) for i in pending}, indent=2), encoding="utf-8"
        )
        for index in pending:
            _, _, destination = entries[index]
            make_directory(destination.parent)
            backup = stage / "old" / str(index)
            existed = os.path.lexists(destination)
            if existed:
                os.replace(destination, backup)
            changed.append((destination, backup, False))
            if not uninstall:
                os.replace(stage / "new" / str(index), destination)
                changed[-1] = (destination, backup, True)

        if uninstall:
            results = [{**status, "status": "removed" if i in pending else "absent", "managed": False} for i, status in enumerate(statuses)]
        else:
            results = [inspect_entry(kind, src, dst) for kind, src, dst in entries]
            if any(item["status"] != "ok" for item in results):
                raise ValueError("Replacement verification failed")
        if preserve_backups:
            # --force quarantines conflicts instead of destroying third-party content.
            backup_dir = root / stage.name.replace("-stage-", "-backup-", 1)
            os.replace(stage, backup_dir)
            stage = None
            for result in results:
                result["backup_dir"] = str(backup_dir)
        committed = True
        return True, results
    except (OSError, ValueError, RuntimeError) as exc:
        rollback_errors = []
        for destination, backup, published in reversed(changed):
            try:
                if published:
                    _remove_path(destination)
                if os.path.lexists(backup):
                    os.replace(backup, destination)
            except OSError as rollback_exc:
                rollback_errors.append(str(rollback_exc))
        if rollback_errors and stage is not None:
            # Keep the only recovery copies if rollback itself fails.
            recovery = str(stage)
            stage = None
            detail = f"{exc}; rollback incomplete: {rollback_errors}; recovery copies: {recovery}"
        else:
            detail = str(exc)
        return False, [{**item, "detail": detail, "operation_failed": True} for item in statuses]
    finally:
        try:
            if stage is not None:
                shutil.rmtree(stage)
        finally:
            if locked:
                lock.rmdir()
        if not committed:
            for directory in reversed(created):
                try:
                    directory.rmdir()
                except OSError:
                    pass  # Keep nonempty directories and recovery files.


def install_entries(
    entries: list[tuple[str, Path, Path]],
    *,
    copy_mode: bool = False,
    relative_symlinks: bool = False,
    force: bool = False,
) -> tuple[bool, list[dict[str, Any]]]:
    return _change_entries(entries, copy_mode=copy_mode, relative_symlinks=relative_symlinks, force=force)


def uninstall_entries(
    entries: list[tuple[str, Path, Path]],
    *,
    force: bool = False,
) -> tuple[bool, list[dict[str, Any]]]:
    return _change_entries(entries, uninstall=True, force=force)


def _parse_simple_frontmatter(md_path: Path) -> tuple[dict[str, Any], str]:
    """Parse flat scalars and string lists; reject nested YAML."""
    text = md_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{md_path}: missing opening YAML frontmatter delimiter '---'")
    end_idx = text.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError(f"{md_path}: missing closing YAML frontmatter delimiter '---'")
    raw_fm = text[4:end_idx]
    body = text[end_idx + 5 :]
    data: dict[str, Any] = {}
    list_key = None
    for line_no, line in enumerate(raw_fm.splitlines(), start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith("  - ") and list_key is not None:
            data[list_key].append(_plain_list_scalar(line[4:].strip()))
            continue
        list_key = None
        if ":" not in line or line[0].isspace():
            raise ValueError(f"{md_path}:{line_no}: unsupported or indented frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if key in data:
            raise ValueError(f"{md_path}:{line_no}: duplicate frontmatter key {key!r}")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key):
            raise ValueError(f"{md_path}:{line_no}: expected a nonempty scalar field")
        if not value:
            data[key] = []
            list_key = key
            continue
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [_plain_list_scalar(x.strip()) for x in inner.split(",")] if inner else []
            continue
        if value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("'"):
            if not value.endswith("'") or len(value) < 2:
                raise ValueError(f"{md_path}:{line_no}: unterminated quoted scalar")
            inner = value[1:-1]
            if "'" in inner.replace("''", ""):
                raise ValueError(f"{md_path}:{line_no}: single quotes must be doubled inside a quoted scalar")
            value = inner.replace("''", "'")
        elif value[0] in "[{&*!|>@%`#" or ": " in value or " #" in value:
            raise ValueError(f"{md_path}:{line_no}: quote scalar values containing YAML syntax")
        elif key in _STRING_KEYS and (
            value.lower() in {"null", "~", "true", "false", "yes", "no", "on", "off"}
            or _YAML_NUMBER.fullmatch(value)
        ):
            raise ValueError(f"{md_path}:{line_no}: {key} must be a string; YAML reads {value!r} as another type")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{md_path}:{line_no}: expected a nonempty string scalar")
        data[key] = value
    return data, body


# Keys whose value must be a string. An unquoted value that a YAML loader would
# read as another type is rejected, so the runtime never sees a number or a date.
_STRING_KEYS = ("name", "description", "model", "effort", "kind")
# Plain scalars a YAML loader reads as a number or a date: decimal, exponent, hex,
# octal, binary, .inf, .nan, base-60 (1:30) and timestamps (2026-11-28).
_YAML_NUMBER = re.compile(
    r"[-+]?(?:\.inf|\.nan|0x[0-9a-f_]+|0o[0-7_]+|0b[01_]+"
    r"|[0-9][0-9_]*(?:\.[0-9_]*)?(?:e[-+]?[0-9]+)?|\.[0-9_]+(?:e[-+]?[0-9]+)?"
    r"|[0-9][0-9_]*(?::[0-5]?[0-9])+(?:\.[0-9_]*)?)"
    r"|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}(?:[Tt ].*)?",
    re.IGNORECASE,
)


def _plain_list_scalar(value: str) -> str:
    if (not value or value[0] in "[{&*!|>@%`#\"'" or ": " in value
            or " #" in value or value in {"null", "true", "false", "~"}
            or re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value)):
        raise ValueError("expected a plain string list item")
    return value


def _fallback_toml(text: str) -> dict[str, Any]:
    """Check a conservative TOML subset on Python 3.9; fail closed otherwise.

    Supports strings (including multiline instructions), scalar controls, flat
    JSON-style arrays and named tables. Full TOML syntax requires Python 3.11+.
    """
    data: dict[str, Any] = {}
    current = data
    lines = iter(text.splitlines())
    tables: set[str] = set()
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            if not re.fullmatch(r"\[[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\]", line):
                raise ValueError("unsupported or malformed TOML table")
            table = line[1:-1]
            if table in tables:
                raise ValueError("duplicate TOML table")
            tables.add(table)
            current = data
            for part in table.split("."):
                current = current.setdefault(part, {})
                if not isinstance(current, dict):
                    raise ValueError("TOML table conflicts with scalar")
            continue
        match = re.fullmatch(r"([A-Za-z0-9_-]+)\s*=\s*(.*)", line)
        if not match:
            raise ValueError("malformed TOML assignment")
        key, value = match.groups()
        if key in current:
            raise ValueError(f"duplicate TOML key {key}")
        if value.startswith(('"""', "'''")):
            quote = value[:3]
            value = value[3:]
            chunks = []
            while quote not in value:
                chunks.append(value)
                try:
                    value = next(lines)
                except StopIteration:
                    raise ValueError("unterminated TOML multiline string")
            content, tail = value.split(quote, 1)
            if tail.strip() and not tail.lstrip().startswith("#"):
                raise ValueError("unexpected text after TOML string")
            chunks.append(content)
            value = "\n".join(chunks)
            if quote == '"""':
                remainder = re.sub(r'\\(?:["\\btnfr]|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|[ \t]*\n[ \t\n]*)', "", value)
                if "\\" in remainder:
                    raise ValueError("unsupported or malformed TOML string escape")
        elif value.startswith('"'):
            original = value
            value, end = json.JSONDecoder().raw_decode(original)
            tail = original[end:].strip()
            if tail and not tail.startswith("#"):
                raise ValueError("unexpected text after TOML string")
        elif value.startswith("'"):
            parsed = re.fullmatch(r"'([^'\n]*)'\s*(?:#.*)?", value)
            if not parsed:
                raise ValueError("malformed TOML literal string")
            value = parsed.group(1)
        else:
            value = value.split("#", 1)[0].strip()
            if value.startswith("["):
                try:
                    value = json.loads(value)
                except ValueError:
                    raise ValueError("unsupported TOML array (multi-line arrays and trailing commas need Python 3.11+)")
            elif value in {"true", "false"}:
                value = value == "true"
            elif re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
                value = float(value) if "." in value else int(value)
            else:
                raise ValueError("unsupported TOML value; use Python 3.11+ for full TOML")
        current[key] = value
    return data


def _read_profile(path: Path) -> tuple[dict[str, Any], str]:
    if path.suffix != ".toml":
        return _parse_simple_frontmatter(path)
    text = path.read_text(encoding="utf-8")
    data = tomllib.loads(text) if tomllib is not None else _fallback_toml(text)
    return data, data.get("developer_instructions", "")


def _validate_profile(path: Path, runtime: str) -> None:
    fm, body = _read_profile(path)
    allowed = {"claude-code": ALLOWED_AGENT_FRONTMATTER_KEYS,
               "gemini-cli": GEMINI_KEYS, "antigravity": ANTIGRAVITY_KEYS,
               "codex": CODEX_KEYS}[runtime]
    unexpected = set(fm) - allowed
    if runtime == "codex":
        unexpected = {key for key in unexpected if not isinstance(fm[key], dict)}
    if unexpected:
        raise ValueError(f"unknown profile keys: {sorted(unexpected)}")
    if fm.get("name") != path.stem:
        raise ValueError(f"name must equal file stem {path.stem!r}")
    if not isinstance(fm.get("description"), str) or not fm["description"].strip():
        raise ValueError("description must be a nonempty string")
    if not isinstance(body, str) or not body.strip():
        raise ValueError("body/developer_instructions must be nonempty")
    for key in ("model", "effort", "model_reasoning_effort", "kind"):
        if key in fm and not isinstance(fm[key], str):
            raise ValueError(f"{key} must be a string")
    if runtime == "claude-code":
        if fm.get("model") not in {"haiku", "sonnet", "opus", "fable", "inherit"}:
            raise ValueError("unexpected model")
        if fm.get("effort") not in {"low", "medium", "high", "xhigh", "max"}:
            raise ValueError("unexpected effort")
        if "maxTurns" in fm and int(fm["maxTurns"]) <= 0:
            raise ValueError("maxTurns must be > 0")
        if "autoCompactWindow" in fm and int(fm["autoCompactWindow"]) < 100000:
            raise ValueError("autoCompactWindow must be >= 100000")


def validate_bundle(source_root: Path) -> tuple[bool, dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}

    skill_md = source_root / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"Missing SKILL.md at {skill_md}")
    else:
        try:
            fm, body = _parse_simple_frontmatter(skill_md)
            unexpected = sorted(set(fm.keys()) - ALLOWED_SKILL_FRONTMATTER_KEYS)
            if unexpected:
                errors.append(f"SKILL.md has unsupported frontmatter keys for quick_validate: {unexpected}")
            name = fm.get("name")
            if not isinstance(name, str) or name != source_root.name:
                errors.append("SKILL.md name must equal the skill directory name")
            if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
                errors.append("SKILL.md name must be kebab-case and at most 64 characters")
            if isinstance(name, str) and any(word in name for word in ("claude", "anthropic")):
                errors.append("SKILL.md name must not contain claude or anthropic")
            description = fm.get("description")
            if not isinstance(description, str) or not description.strip() or len(description) > 1024:
                errors.append("SKILL.md description must be non-empty and at most 1024 characters")
            checks["skill_frontmatter"] = "failed" if errors else "ok"
        except Exception as exc:
            errors.append(str(exc))
            checks["skill_frontmatter"] = "failed"

    agents_dir = source_root / "assets" / "agents" / "claude-code"
    prior_errors = len(errors)
    for runtime in RUNTIMES:
        for _, path, _ in expected_entries(source_root, Path("."), runtime, agents_only=True):
            try:
                _validate_profile(path, runtime)
            except (OSError, ValueError, TypeError) as exc:
                errors.append(f"{runtime}/{path.name}: {exc}")
    checks["agent_profiles"] = "ok" if len(errors) == prior_errors else "failed"

    prior_errors = len(errors)
    try:
        _tree_snapshot(source_root)
        for markdown in source_root.rglob("*.md"):
            for match in MARKDOWN_LINK.finditer(markdown.read_text(encoding="utf-8")):
                link = match.group(1).strip().strip("<>")
                parts = urlsplit(link)
                if parts.scheme in {"http", "https", "mailto"} or not parts.path:
                    continue
                resolved = (markdown.parent / unquote(parts.path)).resolve()
                if source_root.resolve() not in resolved.parents and resolved != source_root.resolve():
                    errors.append(f"{markdown.name} reference escapes the bundle: {link}")
                elif not resolved.exists():
                    errors.append(f"{markdown.name} broken relative link: {link}")
        checks["markdown_links"] = "failed" if len(errors) != prior_errors else "ok"
    except (OSError, ValueError, RuntimeError) as exc:
        errors.append(f"Bundle files: {exc}")
        checks["markdown_links"] = "failed"

    evals_path = source_root / "references" / "routing-evals.json"
    if not evals_path.is_file():
        errors.append(f"Missing {evals_path}")
    else:
        try:
            evals_data = json.loads(evals_path.read_text(encoding="utf-8"))
            cases = evals_data.get("cases")
            if not isinstance(cases, list) or not cases:
                errors.append("routing-evals.json must contain a nonempty 'cases' list")
            else:
                seen_ids: set[str] = set()
                for idx, case in enumerate(cases):
                    if not isinstance(case, dict):
                        errors.append(f"routing-evals.json case[{idx}] must be an object")
                        continue
                    cid = case.get("id")
                    prompt = case.get("prompt")
                    criteria = case.get("criteria")
                    if not cid or not isinstance(cid, str):
                        errors.append(f"routing-evals.json case[{idx}] missing string id")
                    elif cid in seen_ids:
                        errors.append(f"routing-evals.json duplicate case id: {cid}")
                    else:
                        seen_ids.add(cid)
                    if not prompt or not isinstance(prompt, str):
                        errors.append(f"routing-evals.json case[{cid}] missing prompt")
                    if not isinstance(criteria, list) or not criteria or not all(isinstance(x, str) and x.strip() for x in criteria):
                        errors.append(f"routing-evals.json case[{cid}] must have non-empty string criteria list")
                checks["routing_evals_count"] = len(cases)
        except Exception as exc:
            errors.append(f"routing-evals.json: {exc}")

    checks["routing_behavior"] = "not-run; evaluation scenarios were checked for structure only"
    if errors:
        checks["claude_schema_validation"] = "skipped; local prerequisites failed"
        return False, {"ok": False, "errors": errors, "warnings": warnings, "checks": checks}

    claude_bin = shutil.which("claude")
    if claude_bin:
        with tempfile.TemporaryDirectory(prefix="model-sommelier-validate-") as tmp:
            tmp_root = Path(tmp)
            staged_skills = tmp_root / "skills"
            staged_agents = tmp_root / "agents"
            shutil.copytree(
                source_root,
                staged_skills / SKILL_NAME,
                ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"),
            )
            shutil.copytree(
                agents_dir,
                staged_agents,
                ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"),
            )
            # Bare directories can validate successfully without discovering any components.
            # Stage a local plugin so this checks the same names a user would actually see.
            plugin = SKILL_NAME + "-check"
            manifest = tmp_root / ".claude-plugin" / "plugin.json"
            manifest.parent.mkdir()
            manifest.write_text(json.dumps({
                "name": plugin, "version": "1.0.0", "skills": "./skills/",
                "description": "Temporary local validation of the skill and its worker profiles.",
                "author": {"name": "Local validation"},
            }), encoding="utf-8")
            try:
                proc = subprocess.run(
                    [claude_bin, "plugin", "validate", str(tmp_root), "--strict", "--json"],
                    capture_output=True, text=True, check=False, timeout=VALIDATION_TIMEOUT_SECONDS,
                )
                cli_report = json.loads(proc.stdout)
                checks["claude_schema_validation"] = {"returncode": proc.returncode, "report": cli_report}
                if proc.returncode != 0 or not isinstance(cli_report, dict) or cli_report.get("success") is not True:
                    errors.append(f"claude plugin validate --strict failed: {proc.stdout or proc.stderr}")
                elif "provides" not in cli_report:
                    warnings.append("This Claude CLI did not report component discovery. Only its schema result is available.")
                else:
                    provides = cli_report["provides"]
                    expected = {"skills": [SKILL_NAME], "agents": [Path(f).stem for f in EXPECTED_AGENTS]}
                    for kind, names in expected.items():
                        found = provides.get(kind) if isinstance(provides, dict) else None
                        if not isinstance(found, list) or any(f"{plugin}:{name}" not in found for name in names):
                            errors.append(f"Claude did not discover all expected {kind}: {', '.join(names)}")
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                checks["claude_schema_validation"] = "failed"
                errors.append(f"Claude schema validation could not complete: {exc}")
    else:
        # The Claude Code CLI is optional: people who use only another runtime do not have it.
        warnings.append("claude CLI not found on PATH; the Claude Code plugin check was skipped")
        checks["claude_schema_validation"] = "unavailable"

    ok = len(errors) == 0
    return ok, {"ok": ok, "errors": errors, "warnings": warnings, "checks": checks}


def resolve_target_dir(args: argparse.Namespace) -> Path:
    _, user_dir, project_dir, override_name, _, _ = RUNTIMES[args.runtime]
    override = getattr(args, override_name)
    if override is not None:
        return override.expanduser()
    if args.scope == "project":
        project_root = (args.project_dir or Path.cwd()).expanduser().resolve()
        return project_root / project_dir
    if args.runtime == "codex" and os.environ.get("CODEX_HOME"):
        return Path(os.environ["CODEX_HOME"]).expanduser()
    return Path.home() / user_dir


def resolve_target_claude_dir(args: argparse.Namespace) -> Path:
    return resolve_target_dir(args)


def t3_antigravity_profiles(t3_dir: Path | None = None) -> list[Path]:
    """Antigravity base directories inside T3 Code's private provider profiles.

    T3 Code starts Antigravity with GEMINI_HOME set to a profile of its own, one
    per Antigravity instance, so agents registered under ~/.gemini/config are not
    loaded there. Each profile keeps its agents in <profile>/config/agents.
    """
    root = (t3_dir or Path.home() / ".t3" / "userdata").expanduser() / "providers" / "antigravity"
    if not root.is_dir():
        return []
    return sorted(
        profile / "config"
        for profile in root.iterdir()
        if profile.is_dir() and not profile.is_symlink() and (profile / "config").is_dir()
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check, install, uninstall, or validate the model-sommelier skill and subagents."
    )
    parser.add_argument("--runtime", choices=tuple(RUNTIMES), default="claude-code")
    parser.add_argument("--agents-only", action="store_true",
                        help="Skip skill-folder registration (implied outside Claude Code).")
    for option in ("codex", "gemini", "antigravity"):
        parser.add_argument(f"--{option}-dir", type=Path, default=None,
                            help="Explicit runtime base directory containing agents/.")
    parser.add_argument(
        "--t3-code",
        action="store_true",
        help="With --runtime antigravity: act on every Antigravity profile T3 Code keeps "
             "(<t3-dir>/providers/antigravity/*/config) instead of ~/.gemini/config.",
    )
    parser.add_argument(
        "--t3-dir",
        type=Path,
        default=None,
        help="T3 Code's data directory for --t3-code (default: ~/.t3/userdata).",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Verify registration status without creating or modifying files (default).",
    )
    mode.add_argument(
        "--install",
        action="store_true",
        help="Create or repair skill and subagent registrations.",
    )
    mode.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove managed skill and subagent registrations.",
    )
    mode.add_argument(
        "--validate",
        action="store_true",
        help="Validate SKILL.md, every runtime's profiles, relative links and routing-evals.json; also runs claude plugin validate --strict when the Claude Code CLI is installed.",
    )
    parser.add_argument(
        "--scope",
        choices=("user", "project"),
        default="user",
        help="Target runtime user or project configuration (default: user).",
    )
    parser.add_argument(
        "--claude-dir",
        type=Path,
        default=None,
        help="Explicit Claude configuration directory (overrides --scope and --project-dir).",
    )
    parser.add_argument(
        "--project-dir",
        type=Path,
        default=None,
        help="Project root directory when using --scope project (default: current working directory).",
    )
    parser.add_argument(
        "--copy",
        action="store_true",
        help="Install materialized file/directory copies instead of symlinks.",
    )
    parser.add_argument(
        "--relative",
        action="store_true",
        help="Use relative symlinks instead of absolute symlinks during --install.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace conflicting registrations, preserving their prior contents in a private backup directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    args = parser.parse_args()
    if args.copy and args.relative:
        parser.error("--copy and --relative are mutually exclusive")
    if (args.copy or args.relative) and not args.install:
        parser.error("--copy and --relative require --install")
    if args.force and not (args.install or args.uninstall):
        parser.error("--force requires --install or --uninstall")
    if args.project_dir is not None and args.scope != "project":
        parser.error("--project-dir requires --scope project")
    if args.t3_dir is not None and not args.t3_code:
        parser.error("--t3-dir requires --t3-code")
    if args.t3_code:
        if args.runtime != "antigravity":
            parser.error("--t3-code requires --runtime antigravity")
        if args.scope != "user" or args.antigravity_dir is not None:
            parser.error("--t3-code cannot be combined with --scope project or --antigravity-dir")
        if args.validate:
            parser.error("--t3-code does not apply to --validate")
    return args


def _emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
        return
    action = payload.get("action")
    for err in payload.get("errors", []):
        print(f"ERROR\t{err}")
    if action == "validate":
        for warn in payload.get("warnings", []):
            print(f"WARN\t{warn}")
        status = "OK" if payload.get("ok") else "FAILED"
        print(f"VALIDATE\t{status}\tchecks={len(payload.get('checks', {}))}")
        return
    for note in payload.get("notes", []):
        print(f"NOTE\t{note}")
    for item in payload.get("entries", []):
        src = item.get("source", "")
        suffix = f" -> {src}" if src else ""
        mode = f" [{item['mode']}]" if item.get("mode") else ""
        print(f"{item['status']}\t{item['kind']}{mode}\t{item['destination']}{suffix}")
        if item.get("detail"):
            print(f"DETAIL\t{item['detail']}")
        if item.get("backup_dir"):
            print(f"BACKUP\t{item['backup_dir']}")
    if action != "validate":
        print(f"{str(action).upper()}\t{'OK' if payload.get('ok') else 'FAILED'}")


def _run(args: argparse.Namespace) -> int:
    source_root = skill_root()

    if args.validate:
        ok, report = validate_bundle(source_root)
        report["action"] = "validate"
        _emit(report, args.json)
        return 0 if ok else 1

    if not args.t3_code:
        code, payload = _run_target(args, source_root, resolve_target_dir(args))
        _emit(payload, args.json)
        return code

    action = "install" if args.install else "uninstall" if args.uninstall else "check"
    t3_dir = (args.t3_dir or Path.home() / ".t3" / "userdata").expanduser()
    profiles = t3_antigravity_profiles(t3_dir)
    merged: dict[str, Any] = {
        "action": action,
        "ok": True,
        "scope": args.scope,
        "notes": [],
        "runtime": args.runtime,
        "target_dir": str(t3_dir / "providers" / "antigravity"),
        "target_dirs": [str(profile) for profile in profiles],
        "entries": [],
    }
    if not profiles:
        message = (f"no T3 Code Antigravity profile under {merged['target_dir']}; "
                   "T3 Code creates one the first time an Antigravity thread runs")
        if args.install:
            merged.update(ok=False, errors=[message])
            _emit(merged, args.json)
            return 1
        merged["notes"].append(message)
        _emit(merged, args.json)
        return 0
    worst = 0
    for profile in profiles:
        code, payload = _run_target(args, source_root, profile)
        worst = max(worst, code)
        merged["ok"] = merged["ok"] and bool(payload.get("ok"))
        merged["notes"].extend(payload.get("notes", []))
        merged["entries"].extend(payload.get("entries", []))
        if payload.get("errors"):
            merged.setdefault("errors", []).extend(payload["errors"])
    _emit(merged, args.json)
    return worst


def _run_target(args: argparse.Namespace, source_root: Path, claude_dir: Path) -> tuple[int, dict[str, Any]]:
    agents_only = args.agents_only
    notes: list[str] = []
    if RUNTIMES[args.runtime][4] and not agents_only:
        skill_destination = claude_dir / "skills" / SKILL_NAME
        try:
            same_target = skill_destination.resolve() == source_root.resolve()
            dest_entry = skill_destination.parent.resolve() / skill_destination.name
            in_place = same_target and (
                not skill_destination.is_symlink() or invoked_skill_root() == dest_entry
            )
        except (OSError, RuntimeError):
            in_place = False
        if in_place:
            # The helper is running from the installed skill folder (copied or linked
            # there by hand or by another installer), so leave the skill folder alone.
            agents_only = True
            notes.append(f"this helper is running from the installed skill folder {skill_destination}; only the profiles are handled")
    entries = expected_entries(source_root, claude_dir, args.runtime, agents_only)
    follows_links = RUNTIMES[args.runtime][5]

    if args.install:
        if args.relative and not follows_links:
            return 2, (
                {
                    "action": "install",
                    "ok": False,
                    "runtime": args.runtime,
                    "errors": [f"{args.runtime} does not load linked agent files; --relative is not supported for it"],
                }
            )
        ok, results = install_entries(
            entries,
            # A runtime that ignores links gets real files even without --copy.
            copy_mode=args.copy or not follows_links,
            relative_symlinks=args.relative,
            force=args.force,
        )
        return 0 if ok else 1, (
            {
                "action": "install",
                "ok": ok,
                "scope": args.scope,
                "notes": notes,
                "runtime": args.runtime,
                "target_dir": str(claude_dir),
                **({"claude_dir": str(claude_dir)} if args.runtime == "claude-code" else {}),
                "entries": results,
            }
        )

    if args.uninstall:
        ok, results = uninstall_entries(entries, force=args.force)
        return 0 if ok else 1, (
            {
                "action": "uninstall",
                "ok": ok,
                "scope": args.scope,
                "notes": notes,
                "runtime": args.runtime,
                "target_dir": str(claude_dir),
                **({"claude_dir": str(claude_dir)} if args.runtime == "claude-code" else {}),
                "entries": results,
            }
        )

    results = [inspect_entry(kind, src, dst) for kind, src, dst in entries]
    if not follows_links:
        for item in results:
            if item["status"] == "ok" and item.get("mode") == "symlink":
                item.update(
                    status="conflict-link-not-loaded",
                    detail=f"{args.runtime} ignores linked agent files; rerun --install to replace the link with a copy",
                )
    ok = all(item["status"] == "ok" for item in results)
    return 0 if ok else 1, (
        {
            "action": "check",
            "ok": ok,
            "scope": args.scope,
            "notes": notes,
            "runtime": args.runtime,
            "target_dir": str(claude_dir),
            **({"claude_dir": str(claude_dir)} if args.runtime == "claude-code" else {}),
            "entries": results,
        }
    )


def main() -> int:
    args = parse_args()
    try:
        return _run(args)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        action = "validate" if args.validate else "install" if args.install else "uninstall" if args.uninstall else "check"
        _emit({"action": action, "ok": False, "errors": [str(exc)]}, args.json)
        return 1


if __name__ == "__main__":
    sys.exit(main())
