#!/usr/bin/env python3
"""Regression tests for generate_release_notes.py."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "generate_release_notes.py"
SPEC = importlib.util.spec_from_file_location("generate_release_notes_for_tests", SCRIPT_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Unable to load {SCRIPT_PATH}")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class GenerateReleaseNotesTests(unittest.TestCase):
    def test_cli_only_emits_an_explicit_release_date(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            repo = Path(temporary_directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                            "-c", "commit.gpgSign=false", "commit", "-qm", "Initial", "--allow-empty"],
                           cwd=repo, check=True)
            base = [sys.executable, str(SCRIPT_PATH), "--repo", str(repo), "--from-ref", "HEAD"]
            for date in (None, "2026-10-21"):
                args = base + (["--date", date] if date else [])
                markdown = subprocess.check_output(args, text=True)
                document = json.loads(subprocess.check_output(args + ["--output-format", "json"]))
                if date:
                    self.assertIn(f"Release date: {date}\n", markdown)
                    self.assertEqual(document["releaseDate"], date)
                else:
                    self.assertNotIn("Release date:", markdown)
                    self.assertNotIn("releaseDate", document)

    def test_modern_project_locales_from_bundle_or_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            bundle = root / "Sources" / "Example.xcodeproj"
            bundle.mkdir(parents=True)
            project = bundle / "project.xcproj"
            project.write_text('''{
                // Xcode project files can contain trailing commas and comments.
                "note": "https://example.invalid/a,] /* literal */",
                "localizations": {
                    "development": "fr",
                    "supported": ["Base", "ja", "zh-Hans", "es", "en", /* note */ ],
                },
            }''')
            self.assertEqual(MODULE.detect_default_project(root), bundle)
            for path in (bundle, project):
                source, locales = MODULE.load_project_locales(path)
                self.assertEqual(source, "fr")
                self.assertEqual(MODULE.normalize_locale_order(locales, source),
                                 ["en", "es", "fr", "zh-Hans", "ja"])

    def test_legacy_project_locales(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            bundle = Path(temporary_directory) / "Example.xcodeproj"
            bundle.mkdir()
            project = bundle / "project.pbxproj"
            project.write_text('knownRegions = (\n Base,\n en,\n "zh-Hans",\n);')
            for path in (bundle, project):
                self.assertEqual(MODULE.load_project_locales(path), (None, {"Base", "en", "zh-Hans"}))

    def notes(self, value: str) -> object:
        return MODULE.LocaleNotes(intro=None, items=[value], outro=None)

    def test_rejects_locale_path_traversal_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            output_directory = root / "output"

            with self.assertRaisesRegex(RuntimeError, "Invalid locale identifier"):
                MODULE.write_locale_files(
                    output_directory,
                    {"../escaped": self.notes("Unsafe")},
                )

            self.assertFalse((root / "escaped.txt").exists())
            self.assertFalse(output_directory.exists())

    def test_rewrites_owned_locale_set_without_touching_unrelated_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "output"
            MODULE.write_locale_files(
                output_directory,
                {
                    "en": self.notes("English"),
                    "ja": self.notes("Japanese"),
                },
            )
            unrelated_path = output_directory / "review-notes.txt"
            unrelated_path.write_text("keep\n", encoding="utf-8")

            MODULE.write_locale_files(
                output_directory,
                {"en": self.notes("Updated English")},
            )

            self.assertEqual(
                (output_directory / "en.txt").read_text(encoding="utf-8"),
                "- Updated English\n",
            )
            self.assertFalse((output_directory / "ja.txt").exists())
            self.assertEqual(unrelated_path.read_text(encoding="utf-8"), "keep\n")
            manifest = json.loads(
                (output_directory / MODULE.OUTPUT_MANIFEST_NAME).read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["files"], ["en.txt"])

    def test_rejects_case_insensitive_locale_filename_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "output"

            with self.assertRaisesRegex(RuntimeError, "filenames collide"):
                MODULE.write_locale_files(
                    output_directory,
                    {
                        "en-US": self.notes("One"),
                        "EN-us": self.notes("Two"),
                    },
                )


if __name__ == "__main__":
    unittest.main()
