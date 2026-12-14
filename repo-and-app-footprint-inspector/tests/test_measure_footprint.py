"""Check the file paths present in a tracked Xcode project."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import measure_footprint as footprint


class ProjectFootprintTests(unittest.TestCase):
    def test_track_project_contents_as_configuration_and_recognize_xcode(self):
        for name in ("project.pbxproj", "project.xcproj"):
            with self.subTest(name=name):
                path = Path("Apps/Example.xcodeproj") / name
                self.assertEqual(footprint.classify_role(path), "Config")
                signals = footprint.analyze_scope_signals([path], [])
                self.assertIn("Xcode project", signals["technologies"])

    def test_similar_path_is_not_an_xcode_project(self):
        path = Path("Docs/Example.xcodeproj.txt")
        signals = footprint.analyze_scope_signals([path], [])
        self.assertNotIn("Xcode project", signals["technologies"])


if __name__ == "__main__":
    unittest.main()
