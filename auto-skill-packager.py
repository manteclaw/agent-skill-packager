#!/usr/bin/env python3
"""
Auto Skill Packager — detect unpackaged scripts in a workspace and turn
each into a skill package (SKILL.md with frontmatter, usage, file list)
ready for review.

Discovery: a script is a candidate when it lives in the scripts dir, is
substantial (>500 bytes), carries a docstring, and no skill with its
derived name exists yet in the skills dir.

Submission: print-only STUB. For each configured marketplace target the
packager prints what would be submitted where; it performs no network
calls and no uploads. Listing/submission is bring-your-own.

Usage:
    python3 auto-skill-packager.py [--dry-run]
        [--scripts-dir DIR] [--skills-dir DIR]
        [--marketplaces FILE]

Paths also via $SKILL_PACKAGER_SCRIPTS_DIR / $SKILL_PACKAGER_SKILLS_DIR.
Marketplace targets: --marketplaces JSON file, else
./marketplaces.json next to this script when present, else none
(packaging only). See marketplaces.example.json for the format.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN_SCRIPT_BYTES = 500


def skill_name_for(script_path):
    return script_path.stem.replace("_", "-")


def discover_scripts(scripts_dir, skills_dir):
    """Find substantial, docstringed scripts not yet packaged as skills."""
    packaged = set()
    if skills_dir.exists():
        for skill_dir in skills_dir.glob("*/"):
            if (skill_dir / "SKILL.md").exists():
                packaged.add(skill_dir.name)

    candidates = []
    if not scripts_dir.exists():
        return candidates
    for script in sorted(scripts_dir.glob("*.py")):
        if skill_name_for(script) in packaged:
            continue  # already a skill — not a candidate
        content = script.read_text(errors="replace")
        if '"""' in content and len(content) > MIN_SCRIPT_BYTES:
            candidates.append(script)
    return candidates


def extract_docstring(content):
    if '"""' in content:
        parts = content.split('"""')
        if len(parts) >= 2:
            return parts[1].strip()
    return ""


def package_skill(script_path, skills_dir):
    """Create the skill package (SKILL.md) for one script."""
    name = skill_name_for(script_path)
    skill_dir = skills_dir / name
    skill_dir.mkdir(parents=True, exist_ok=True)

    docstring = extract_docstring(
        script_path.read_text(errors="replace"))

    skill_md = f"""---
type: skill
name: {name}
description: |
  {docstring[:200]}
created: "{datetime.now(timezone.utc).isoformat()}"
---

# {name}

{docstring}

## Usage

```bash
python3 scripts/{script_path.name}
```

## Files

- `scripts/{script_path.name}` — main script
"""

    (skill_dir / "SKILL.md").write_text(skill_md)
    print(f"📦 Packaged: {skill_dir}/SKILL.md")
    return skill_dir


def submit_to_marketplaces(skill_dir, marketplaces):
    """STUB — prints the intended submission per target, sends nothing.

    Marketplace submission APIs/flows differ per venue and change often;
    wire your own submitter here. Nothing in this function performs a
    network call.
    """
    if not marketplaces:
        print("  (no marketplace targets configured — packaging only)")
        return True
    for mp in marketplaces:
        print(f"  📤 Would submit to {mp['name']}: {mp.get('url', '')}")
        print(f"     Package: {skill_dir} (submission is a stub — "
              f"nothing was sent)")
    return True


def load_marketplaces(cli_path):
    path = cli_path
    if not path and (HERE / "marketplaces.json").exists():
        path = HERE / "marketplaces.json"
    if not path:
        return []
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(
        description="Detect unpackaged scripts and package them as skills.")
    parser.add_argument("--dry-run", action="store_true",
                        help="report candidates without writing anything")
    parser.add_argument("--scripts-dir",
                        default=os.environ.get(
                            "SKILL_PACKAGER_SCRIPTS_DIR", "scripts"),
                        help="directory scanned for candidate scripts")
    parser.add_argument("--skills-dir",
                        default=os.environ.get(
                            "SKILL_PACKAGER_SKILLS_DIR", "skills"),
                        help="directory skill packages are written to")
    parser.add_argument("--marketplaces",
                        help="JSON file of submission targets (stub)")
    args = parser.parse_args()

    scripts_dir = Path(args.scripts_dir)
    skills_dir = Path(args.skills_dir)
    marketplaces = load_marketplaces(args.marketplaces)

    scripts = discover_scripts(scripts_dir, skills_dir)
    print(f"🔍 Found {len(scripts)} script(s) to package")

    if not scripts:
        print("✅ No new scripts to package")
        return 0

    for script in scripts:
        print(f"\n📄 {script.name}")
        if args.dry_run:
            print("  (dry-run — would package; submission step is a stub)")
            continue
        skill_dir = package_skill(script, skills_dir)
        submit_to_marketplaces(skill_dir, marketplaces)

    return 0


if __name__ == "__main__":
    sys.exit(main())
