"""Discover and verify installed Xcode sources without changing the global toolchain."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import plistlib
import re
import subprocess


class SyncError(Exception):
    """Raised when a source cannot be verified or syncing would overwrite unmanaged state."""


class CommandResult:
    def __init__(self, returncode: int, stdout: str, stderr: str) -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr

    @property
    def combined_output(self) -> str:
        return "\n".join(part for part in [self.stdout, self.stderr] if part)


def run_command(
    command: list[str],
    *,
    env: dict[str, str] | None = None,
    timeout: int | None = None,
) -> CommandResult:
    try:
        completed = subprocess.run(
            command,
            env=env,
            timeout=timeout,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return CommandResult(completed.returncode, completed.stdout, completed.stderr)
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout if isinstance(error.stdout, str) else ""
        stderr = error.stderr if isinstance(error.stderr, str) else ""
        stderr = f"{stderr}\nTimed out after {timeout} seconds".strip()
        return CommandResult(124, stdout, stderr)
    except PermissionError as error:
        return CommandResult(126, "", f"{command[0]}: {error}")
    except FileNotFoundError as error:
        return CommandResult(127, "", f"{command[0]}: {error}")


def selected_developer_dir() -> Path | None:
    if os.environ.get("DEVELOPER_DIR"):
        return Path(os.environ["DEVELOPER_DIR"]).expanduser()
    result = run_command(["xcode-select", "-p"])
    if result.returncode != 0:
        return None
    text = result.stdout.strip()
    return Path(text) if text else None


@dataclass(frozen=True)
class XcodeInstallation:
    app: Path
    version: str
    bundle_version: str
    build: str

    @property
    def developer_dir(self) -> Path:
        return self.app / "Contents" / "Developer"

    @property
    def version_text(self) -> str:
        return f"Xcode {self.version}\nBuild version {self.build}"

    @property
    def sort_key(self) -> tuple[tuple[int, ...], tuple[int, ...]]:
        return numeric_version(self.version), numeric_version(self.bundle_version)


def numeric_version(value: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+(?:\.\d+)*", value):
        raise ValueError(f"Invalid numeric version: {value!r}")
    parts = [int(part) for part in value.split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def xcode_installation(path: Path) -> XcodeInstallation | None:
    try:
        app = path.expanduser().resolve()
        if app.name == "Developer" and app.parent.name == "Contents":
            app = app.parent.parent
        with (app / "Contents" / "Info.plist").open("rb") as stream:
            info = plistlib.load(stream)
        if info.get("CFBundleIdentifier") != "com.apple.dt.Xcode":
            return None
        with (app / "Contents" / "version.plist").open("rb") as stream:
            version = plistlib.load(stream)
        installation = XcodeInstallation(
            app=app,
            version=version["CFBundleShortVersionString"],
            bundle_version=version["CFBundleVersion"],
            build=version["ProductBuildVersion"],
        )
        numeric_version(installation.version)
        numeric_version(installation.bundle_version)
        if not os.access(installation.developer_dir / "usr/bin/xcodebuild", os.X_OK):
            return None
        return installation
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError, plistlib.InvalidFileException):
        return None


def discover_xcodes() -> list[XcodeInstallation]:
    candidates: list[Path] = []
    for root in (Path("/Applications"), Path.home() / "Applications"):
        candidates.extend(root.glob("*.app"))
    spotlight = run_command(
        ["mdfind", "kMDItemCFBundleIdentifier == 'com.apple.dt.Xcode'"], timeout=15
    )
    if spotlight.returncode == 0:
        candidates.extend(Path(line) for line in spotlight.stdout.splitlines() if line)
    selected = selected_developer_dir()
    if selected is not None:
        candidates.append(selected)
    installations: dict[Path, XcodeInstallation] = {}
    for candidate in candidates:
        installation = xcode_installation(candidate)
        if installation is not None:
            installations[installation.app] = installation
    # The bundle build distinguishes newer betas and releases with the same version.
    return sorted(
        installations.values(),
        key=lambda item: (item.sort_key, str(item.app)),
        reverse=True,
    )


def xcode_environment(developer_dir: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["DEVELOPER_DIR"] = str(developer_dir)
    return env


def xcode_version_text(developer_dir: Path) -> str:
    result = run_command(["xcodebuild", "-version"], env=xcode_environment(developer_dir))
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def resolve_xcode(developer_dir: Path | None) -> XcodeInstallation:
    if developer_dir is not None:
        installation = xcode_installation(developer_dir)
        if installation is None:
            raise SyncError(f"Not a complete Xcode installation: {developer_dir}")
        return installation
    installations = discover_xcodes()
    if not installations:
        raise SyncError("No complete local Xcode found; specify --developer-dir explicitly.")
    return installations[0]


def can_replace_source(installation: XcodeInstallation, prior: str, bundle_version: str) -> bool:
    match = re.fullmatch(r"Xcode (\d+(?:\.\d+)*)\nBuild version (\S+)", prior)
    if not match:
        return False
    try:
        previous = (numeric_version(match[1]), numeric_version(bundle_version))
        return installation.sort_key > previous or (
            installation.sort_key == previous and prior == installation.version_text
        )
    except (ValueError, TypeError):
        return False
