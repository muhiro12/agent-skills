#!/usr/bin/env python3
"""Install Apple's unmodified Xcode plugin using the Codex CLI."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from xcode_source import (
    SyncError, XcodeInstallation, can_replace_source, discover_xcodes,
    resolve_xcode, run_command, xcode_environment, xcode_version_text,
)

MARKETPLACE = "apple-xcode-local"
PLUGIN = "xcode-integration"
IDENTITY = f"{PLUGIN}@{MARKETPLACE}"
DEFAULT_ROOT = Path.home() / ".agents/plugins" / MARKETPLACE
STATE = "source.json"
MARKETPLACE_METADATA = Path(".agents/plugins/marketplace.json")
MARKETPLACE_CONTENT = {"name": MARKETPLACE, "plugins": [{
    "name": PLUGIN, "source": {"source": "local", "path": f"./{PLUGIN}"},
    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
    "category": "Developer Tools",
}]}


def digest_tree(root: Path) -> str:
    if root.is_symlink() or not root.is_dir():
        raise SyncError(f"Not a real plugin directory: {root}")
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise SyncError(f"Unexpected plugin entry: {path}")
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode() + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def layout_digest(root: Path) -> str:
    # Include empty directories and executable permissions in the package comparison.
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.stat().st_mode.to_bytes(4, "big"))
    return digest.hexdigest()


def read_object(path: Path) -> dict:
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise SyncError(f"Expected a JSON object in {path}")
    return data


def write_object(path: Path, data: dict) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temporary:
        staged = Path(temporary.name)
        try:
            json.dump(data, temporary, indent=2)
            temporary.write("\n")
            temporary.flush()
            os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)


def checked_json(command: list[str]) -> dict:
    result = run_command(command, timeout=120)
    if result.returncode:
        raise SyncError(result.combined_output)
    data = json.loads(result.stdout)
    if not isinstance(data, dict):
        raise SyncError(f"Unexpected response from {command[0]}")
    return data


def register(codex: str, root: Path) -> None:
    entries = checked_json([codex, "plugin", "marketplace", "list", "--json"])
    for entry in entries["marketplaces"]:
        if entry["name"] == MARKETPLACE:
            if Path(entry["root"]).resolve() != root:
                raise SyncError(f"{MARKETPLACE} is already registered at {entry['root']}")
            return
    receipt = checked_json([codex, "plugin", "marketplace", "add", str(root), "--json"])
    if receipt["marketplaceName"] != MARKETPLACE or Path(receipt["installedRoot"]).resolve() != root:
        raise SyncError("Codex registered an unexpected marketplace")


def install(codex: str, root: Path, expected_digest: str) -> Path:
    register(codex, root)
    receipt = checked_json([codex, "plugin", "add", IDENTITY, "--json"])
    if receipt["pluginId"] != IDENTITY:
        raise SyncError("Unexpected installed plugin identity")
    installed = Path(receipt["installedPath"])
    if (not installed.is_absolute() or digest_tree(installed) != expected_digest
            or layout_digest(installed) != layout_digest(root / PLUGIN)):
        raise SyncError("Installed Codex package differs from Apple's output")
    return installed


@contextmanager
def locked_marketplace(root: Path):
    root.mkdir(parents=True, exist_ok=True)
    fd = os.open(root, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def finish_transaction(pending: Path) -> None:
    # Detach the journal atomically so interrupted cleanup cannot break the next run.
    with tempfile.TemporaryDirectory(dir=pending.parent) as work:
        pending.rename(Path(work) / "finished")


def recover(root: Path, codex: str) -> None:
    """Resolve an interrupted swap using the last committed source provenance."""
    pending = root / ".pending-sync"
    if not pending.exists():
        return
    if pending.is_symlink() or any(
        entry.is_symlink() or entry.name not in {STATE, "candidate", "previous"}
        for entry in pending.iterdir()
    ):
        raise SyncError(f"Preserving unrecognized transaction contents at {pending}")
    candidate = read_object(pending / STATE)
    if not all(isinstance(candidate.get(key), str)
               for key in ("digest", "layout_digest", "xcode_version", "bundle_version")):
        raise SyncError(f"Missing source provenance in {pending}")
    state_file = root / STATE
    prior = read_object(state_file) if state_file.exists() else None
    target = root / PLUGIN
    backup = pending / "previous"
    if (prior == candidate and digest_tree(target) == candidate["digest"]
            and layout_digest(target) == candidate["layout_digest"]):
        # The state rename committed the update before cleanup was interrupted.
        finish_transaction(pending)
        return
    if backup.exists():
        if not prior or digest_tree(backup) != prior["digest"]:
            raise SyncError(f"Cannot verify the previous source in {pending}")
        if target.exists():
            if digest_tree(target) != candidate["digest"]:
                raise SyncError(f"Preserving unexpected marketplace contents at {target}")
            target.rename(pending / "candidate")
        backup.rename(target)
    if prior:
        if digest_tree(target) != prior["digest"]:
            raise SyncError("Cannot verify the last recorded source for recovery")
        install(codex, root, prior["digest"])
    elif target.exists():
        # A first install can register the marketplace before the CLI fails.
        # Keep its source usable and let the next invocation retry installation.
        if digest_tree(target) != candidate["digest"]:
            raise SyncError(f"Cannot verify the initial source at {target}")
        write_object(state_file, candidate)
    finish_transaction(pending)


def synchronize(source: Path, root: Path, installation: XcodeInstallation,
                codex: str, allow_downgrade: bool) -> dict:
    root = root.expanduser().resolve()
    discovery_roots = (Path(__file__).resolve().parents[2], Path.home() / ".agents/skills",
                       Path.home() / ".codex/skills")
    if any(root.is_relative_to(directory.resolve()) for directory in discovery_roots):
        raise SyncError("Keep the marketplace outside skill discovery directories")
    if root.is_relative_to(source.resolve()) or source.resolve().is_relative_to(root):
        raise SyncError("Keep the marketplace separate from Apple's exported package")
    source_hash = digest_tree(source)
    manifest = read_object(source / ".codex-plugin/plugin.json")
    if manifest["name"] != PLUGIN or not isinstance(manifest["version"], str):
        raise SyncError("Unexpected Apple plugin identity or version")
    skills = (source / manifest["skills"]).resolve()
    if not skills.is_relative_to(source.resolve()):
        raise SyncError("Plugin skills must belong to the Apple package")
    count = sum(entry.is_file() for entry in skills.glob("*/SKILL.md"))
    if not count:
        raise SyncError("The Apple plugin contains no skills")
    candidate = {
        "xcode_version": installation.version_text, "bundle_version": installation.bundle_version,
        "digest": source_hash, "layout_digest": layout_digest(source),
    }
    with locked_marketplace(root):
        for entry in (root / STATE, root / PLUGIN, root / ".pending-sync", root / ".agents",
                      root / ".agents/plugins", root / MARKETPLACE_METADATA):
            if entry.is_symlink():
                raise SyncError(f"Preserving unexpected symbolic link at {entry}")
        recover(root, codex)
        target = root / PLUGIN
        state_path = root / STATE
        prior = read_object(state_path) if state_path.exists() else None
        if prior is not None:
            if (prior.get("digest") != digest_tree(target)
                    or ("layout_digest" in prior and prior["layout_digest"] != layout_digest(target))):
                raise SyncError("Existing package differs from its recorded provenance")
            if not allow_downgrade and not can_replace_source(
                installation, prior["xcode_version"], prior["bundle_version"]
            ):
                raise SyncError("Refusing an older or unverifiable Xcode source")
        elif os.path.lexists(target):
            raise SyncError("Existing marketplace package has no recorded provenance")
        metadata = root / MARKETPLACE_METADATA
        if metadata.exists():
            if read_object(metadata) != MARKETPLACE_CONTENT:
                raise SyncError("Existing marketplace metadata differs")
        else:
            metadata.parent.mkdir(parents=True, exist_ok=True)
            write_object(metadata, MARKETPLACE_CONTENT)

        if prior is None and not allow_downgrade:
            inventory = checked_json([codex, "plugin", "list", "--marketplace", MARKETPLACE, "--json"])
            if any(entry["pluginId"] == IDENTITY for entry in inventory["installed"]):
                raise SyncError("Codex already has this plugin but its Xcode provenance is missing")

        if prior and prior["digest"] == source_hash and layout_digest(target) == candidate["layout_digest"]:
            installed = install(codex, root, source_hash)
            write_object(state_path, candidate)
        else:
            pending = root / ".pending-sync"
            # Publish a complete recovery directory before touching the live source.
            with tempfile.TemporaryDirectory(dir=root) as work:
                prepared = Path(work) / "transaction"
                prepared.mkdir()
                staged = prepared / "candidate"
                shutil.copytree(source, staged, symlinks=True)
                if digest_tree(staged) != source_hash or layout_digest(staged) != candidate["layout_digest"]:
                    raise SyncError("Staged plugin differs from Apple's output")
                write_object(prepared / STATE, candidate)
                prepared.rename(pending)
            try:
                if prior:
                    target.rename(pending / "previous")
                (pending / "candidate").rename(target)
                installed = install(codex, root, source_hash)
                write_object(state_path, candidate)
            except BaseException:
                recover(root, codex)
                raise
            finish_transaction(pending)
    return {**candidate, "plugin_id": IDENTITY, "manifest_version": manifest["version"],
            "installed_path": str(installed), "skills_count": count}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-xcodes", action="store_true")
    parser.add_argument("--developer-dir", type=Path)
    parser.add_argument("--marketplace-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--codex", default="codex", help="Path to the Codex CLI")
    parser.add_argument("--allow-downgrade", action="store_true")
    args = parser.parse_args()
    try:
        if args.list_xcodes:
            print(json.dumps([{"app": str(i.app), "developer_dir": str(i.developer_dir),
                               "version": i.version, "bundle_version": i.bundle_version,
                               "build": i.build} for i in discover_xcodes()], indent=2))
            return 0
        installation = resolve_xcode(args.developer_dir)
        if xcode_version_text(installation.developer_dir) != installation.version_text:
            raise SyncError("Selected Xcode version could not be verified")
        result = run_command(
            ["xcrun", "agent", "plugin", "path", "--plugin-format", "codex"],
            env=xcode_environment(installation.developer_dir), timeout=120,
        )
        if result.returncode:
            raise SyncError(result.combined_output)
        source = Path(result.stdout.strip())
        if not source.is_absolute() or installation.build not in source.parts:
            raise SyncError(f"Cannot match the exported plugin path to Xcode build {installation.build}")
        state = synchronize(source, args.marketplace_root, installation, args.codex, args.allow_downgrade)
        print(json.dumps(state, indent=2))
        return 0
    except (SyncError, OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Xcode plugin sync failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
