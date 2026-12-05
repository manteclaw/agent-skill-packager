#!/usr/bin/env python3
"""Offline tests for auto-skill-packager.py (stdlib unittest).

Verifies, against fixture dirs in a temp directory:
  - discovery finds a substantial docstringed script, and skips both a
    tiny script and an already-packaged one;
  - --dry-run writes nothing;
  - a real run writes SKILL.md carrying the script's docstring;
  - a second run finds nothing new (packaged skills are excluded).

Run: python3 test_packager.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "auto-skill-packager.py"

BIG_SCRIPT = '''#!/usr/bin/env python3
"""Fixture Tool — does a fixture thing, at some length.

Second paragraph of the docstring, so the generated package has a
real description to carry.
"""
import sys

''' + "\n".join(f"# filler line {i} to clear the size threshold"
                for i in range(30)) + '''

def main():
    print("fixture")
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''

TINY_SCRIPT = '"""Tiny."""\nprint("hi")\n'


class PackagerTest(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        root = Path(self._td.name)
        self.scripts = root / "scripts"
        self.skills = root / "skills"
        self.scripts.mkdir()
        self.skills.mkdir()
        (self.scripts / "fixture_tool.py").write_text(BIG_SCRIPT)
        (self.scripts / "tiny.py").write_text(TINY_SCRIPT)
        (self.scripts / "already_done.py").write_text(BIG_SCRIPT)
        done = self.skills / "already-done"
        done.mkdir()
        (done / "SKILL.md").write_text("# already packaged\n")

    def tearDown(self):
        self._td.cleanup()

    def run_packager(self, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPT),
             "--scripts-dir", str(self.scripts),
             "--skills-dir", str(self.skills), *extra],
            capture_output=True, text=True)

    def test_dry_run_finds_one_and_writes_nothing(self):
        r = self.run_packager("--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Found 1 script(s)", r.stdout)
        self.assertFalse((self.skills / "fixture-tool").exists())

    def test_real_run_packages_then_dedupes(self):
        r = self.run_packager()
        self.assertEqual(r.returncode, 0, r.stderr)
        skill_md = self.skills / "fixture-tool" / "SKILL.md"
        self.assertTrue(skill_md.exists())
        self.assertIn("Fixture Tool", skill_md.read_text())
        r2 = self.run_packager("--dry-run")
        self.assertIn("Found 0 script(s)", r2.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
