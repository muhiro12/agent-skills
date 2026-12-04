import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_xcode_plugin as plugin
from xcode_source import XcodeInstallation, SyncError


class PluginSyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "market"
        self.source = self.base / "apple"
        self.cache = self.base / "cache"
        manifest = self.source / ".codex-plugin/plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"name": plugin.PLUGIN, "version": "1.0", "skills": "./skills/"}))
        self.skill = self.source / "skills/example/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text("Original guidance")
        self.new = XcodeInstallation(Path("/New.app"), "2.0", "200", "2A1")
        self.old = XcodeInstallation(Path("/Old.app"), "1.0", "100", "1A1")
        self.registered = None
        self.failures = []
        commands = patch.object(plugin, "checked_json", side_effect=self.codex)
        commands.start()
        self.addCleanup(commands.stop)

    def codex(self, command):
        if command[2] == "list":
            installed = [{"pluginId": plugin.IDENTITY}] if self.cache.exists() else []
            return {"installed": installed}
        if command[2:4] == ["marketplace", "list"]:
            entries = [{"name": plugin.MARKETPLACE, "root": self.registered}] if self.registered else []
            return {"marketplaces": entries}
        if command[2:4] == ["marketplace", "add"]:
            self.registered = command[4]
            return {"marketplaceName": plugin.MARKETPLACE, "installedRoot": self.registered}
        self.assertEqual(command[2:], ["add", plugin.IDENTITY, "--json"])
        if self.cache.exists():
            shutil.rmtree(self.cache)
        shutil.copytree(Path(self.registered) / plugin.PLUGIN, self.cache)
        if self.failures:
            failure = self.failures.pop(0)
            if failure == "wrong content":
                (self.cache / "extra").touch()
            else:
                raise failure
        return {"pluginId": plugin.IDENTITY, "installedPath": str(self.cache)}

    def sync(self, installation=None, allow_downgrade=False):
        return plugin.synchronize(self.source, self.root, installation or self.new,
                                  "codex", allow_downgrade)

    def test_refresh_uses_same_identity_and_removes_obsolete_files(self):
        first = self.sync()
        self.skill.unlink()
        added = self.source / "skills/replacement/SKILL.md"
        added.parent.mkdir()
        added.write_text("New guidance")
        second = self.sync()
        self.assertEqual(first["installed_path"], second["installed_path"])
        self.assertNotEqual(first["digest"], second["digest"])
        self.assertFalse((self.cache / "skills/example/SKILL.md").exists())
        self.assertEqual((self.cache / "skills/replacement/SKILL.md").read_text(), "New guidance")

    def test_mode_only_update_reaches_the_installed_cache(self):
        self.sync()
        self.skill.chmod(0o755)
        self.sync()
        self.assertEqual((self.cache / "skills/example/SKILL.md").stat().st_mode & 0o777, 0o755)

    def test_older_and_ambiguous_builds_require_explicit_override(self):
        first = self.sync()
        for version in (self.old, XcodeInstallation(self.new.app, "2.0", "200", "2A0")):
            with self.assertRaisesRegex(SyncError, "older or unverifiable"):
                self.sync(version)
        self.assertEqual(plugin.read_object(self.root / plugin.STATE)["xcode_version"], first["xcode_version"])
        self.assertEqual(self.sync(self.old, True)["xcode_version"], self.old.version_text)

    def test_first_install_failure_keeps_registered_source_for_retry(self):
        self.failures = [SyncError("install failed")]
        with self.assertRaisesRegex(SyncError, "install failed"):
            self.sync()
        self.assertTrue((Path(self.registered) / plugin.PLUGIN).is_dir())
        self.assertEqual(self.sync()["digest"], plugin.digest_tree(self.cache))

    def test_failed_readback_restores_previous_source_and_cache(self):
        original = self.sync()
        self.skill.write_text("Changed")
        self.failures = ["wrong content"]
        with self.assertRaisesRegex(SyncError, "differs"):
            self.sync()
        self.assertEqual(original["digest"], plugin.digest_tree(self.cache))
        self.assertEqual(original["digest"], plugin.digest_tree(self.root / plugin.PLUGIN))
        self.assertEqual(original["digest"], plugin.read_object(self.root / plugin.STATE)["digest"])

    def test_retry_after_interruption_or_failed_reinstall(self):
        original = self.sync()
        self.skill.write_text("Changed")
        self.failures = [KeyboardInterrupt(), SyncError("reinstall failed")]
        with self.assertRaisesRegex(SyncError, "reinstall failed"):
            self.sync()
        self.assertEqual(original["digest"], plugin.digest_tree(self.root / plugin.PLUGIN))
        self.assertEqual(self.sync()["digest"], plugin.digest_tree(self.cache))
        self.assertFalse((self.root / ".pending-sync").exists())

    def test_recovery_after_process_exit_with_new_source_in_place(self):
        first = self.sync()
        self.skill.write_text("Changed")
        # Skip the exception handler as would happen on immediate process exit.
        self.failures = [SystemExit()]
        recover = plugin.recover
        with patch.object(plugin, "recover", side_effect=[None, SystemExit()]):
            with self.assertRaises(SystemExit):
                self.sync()
        recover(self.root, "codex")
        self.assertEqual(first["digest"], plugin.digest_tree(self.cache))
        self.assertEqual(first["digest"], plugin.digest_tree(self.root / plugin.PLUGIN))

    def test_missing_marketplace_does_not_downgrade_an_installed_plugin(self):
        self.sync()
        shutil.rmtree(self.root)
        self.skill.write_text("Older guidance")
        with self.assertRaisesRegex(SyncError, "provenance is missing"):
            self.sync(self.old)
        self.assertEqual((self.cache / "skills/example/SKILL.md").read_text(), "Original guidance")

    def test_missing_provenance_and_registration_collision_preserve_existing_data(self):
        self.registered = str(self.base / "other")
        with self.assertRaisesRegex(SyncError, "already registered"):
            self.sync()
        self.assertEqual(self.registered, str(self.base / "other"))
        self.assertFalse(self.cache.exists())
        self.registered = None
        self.sync()
        (self.root / plugin.STATE).unlink()
        self.skill.write_text("Changed")
        with self.assertRaisesRegex(SyncError, "no recorded provenance"):
            self.sync()
        self.assertEqual((self.cache / "skills/example/SKILL.md").read_text(), "Original guidance")


if __name__ == "__main__":
    unittest.main()
