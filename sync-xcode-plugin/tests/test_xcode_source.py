from __future__ import annotations

from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT_DIRECTORY = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIRECTORY))

import xcode_source  # noqa: E402


class XcodeSourceSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name)

    def write_xcode(
        self, name: str, version: str, bundle_version: str, build: str = "TEST123"
    ) -> Path:
        app = self.root / f"{name}.app"
        contents = app / "Contents"
        contents.mkdir(parents=True)
        for filename, data in (
            ("Info.plist", {"CFBundleIdentifier": "com.apple.dt.Xcode"}),
            ("version.plist", {
                "CFBundleShortVersionString": version,
                "CFBundleVersion": bundle_version,
                "ProductBuildVersion": build,
            }),
        ):
            with (contents / filename).open("wb") as stream:
                plistlib.dump(data, stream)
        executable = contents / "Developer/usr/bin/xcodebuild"
        executable.parent.mkdir(parents=True)
        executable.touch()
        executable.chmod(0o755)
        return app.resolve()

    def discover(self, apps: list[Path], *, selected: Path | None = None):
        with mock.patch.object(Path, "glob", return_value=[]), mock.patch.object(
            xcode_source, "selected_developer_dir", return_value=selected
        ), mock.patch.object(xcode_source, "run_command", return_value=(
            xcode_source.CommandResult(0, "\n".join(str(app) for app in apps), "")
        )):
            return xcode_source.discover_xcodes()

    def test_discovery_ranks_numeric_versions_instead_of_names_or_selected_xcode(self) -> None:
        old = self.write_xcode("Xcode Latest", "27.2", "500")
        middle = self.write_xcode("Xcode", "27.9", "600")
        newest = self.write_xcode("Xcode beta", "27.10", "100")
        discovered = self.discover([old, newest, middle], selected=old / "Contents/Developer")
        self.assertEqual([item.app for item in discovered], [newest, middle, old])
        with mock.patch.object(xcode_source, "discover_xcodes", return_value=discovered):
            chosen = xcode_source.resolve_xcode(None)
        self.assertEqual(chosen.app, newest)

    def test_discovery_ranks_builds_with_equal_marketing_versions(self) -> None:
        beta = self.write_xcode("Beta", "27.2", "25400.9")
        newer_beta = self.write_xcode("Beta Two", "27.2.0", "25400.10")
        release = self.write_xcode("Release", "27.2", "25400.10.1")
        discovered = self.discover([release, newer_beta, beta])
        self.assertEqual([item.app for item in discovered], [release, newer_beta, beta])

    def test_discovery_deduplicates_paths_and_ignores_incomplete_installations(self) -> None:
        app = self.write_xcode("Xcode", "27.2", "100")
        alias = self.root / "Alias.app"
        alias.symlink_to(app, target_is_directory=True)
        incomplete = self.write_xcode("Incomplete", "99.0", "999")
        (incomplete / "Contents/Developer/usr/bin/xcodebuild").unlink()
        discovered = self.discover([app, alias, incomplete], selected=app / "Contents/Developer")
        self.assertEqual([item.app for item in discovered], [app])

    def test_standard_directories_work_when_spotlight_is_unavailable(self) -> None:
        app = self.write_xcode("Xcode", "27.2", "100")
        with mock.patch.object(Path, "glob", return_value=[app]), mock.patch.object(
            xcode_source, "selected_developer_dir", return_value=None
        ), mock.patch.object(xcode_source, "run_command", return_value=(
            xcode_source.CommandResult(1, "", "Spotlight unavailable")
        )):
            discovered = xcode_source.discover_xcodes()
        self.assertEqual([item.app for item in discovered], [app])

    def test_explicit_source_overrides_newest_discovery(self) -> None:
        app = self.write_xcode("Requested", "27.0", "100")
        with mock.patch.object(xcode_source, "discover_xcodes") as discover:
            chosen = xcode_source.resolve_xcode(app)
        discover.assert_not_called()
        self.assertEqual(chosen.app, app)

    def test_no_local_xcode_produces_actionable_error(self) -> None:
        with mock.patch.object(xcode_source, "discover_xcodes", return_value=[]):
            with self.assertRaisesRegex(xcode_source.SyncError, "No complete local Xcode"):
                xcode_source.resolve_xcode(None)


if __name__ == "__main__":
    unittest.main()
