# agent-skill-packager

Detect the unpackaged scripts in a workspace and turn each into a skill
package.

Anyone who runs an agent long enough ends up with a `scripts/` folder
that has quietly become a product catalogue: dozens of working,
docstringed tools that were written for one job and never packaged for
anyone else. This is the discovery + packaging half of the pipeline that
turns that folder into listable skills: scan, filter, extract the
docstring, generate a `SKILL.md` package ready for review.

## What counts as a candidate

A script in the scripts dir is a candidate when **all** of these hold:

- it is substantial (over 500 bytes — one-liners and stubs are skipped);
- it carries a docstring (the docstring becomes the package description,
  so a script that can't describe itself isn't packaged);
- no skill with its derived name (`underscores_to-dashes`) already
  exists in the skills dir with a `SKILL.md` — already-packaged scripts
  are never re-packaged.

For each candidate it writes `<skills-dir>/<name>/SKILL.md` with
frontmatter (name, description from the docstring, creation timestamp),
the full docstring as the body, a usage line, and a file list.

## Quick start

```bash
python3 auto-skill-packager.py --dry-run     # see what would be packaged
python3 auto-skill-packager.py               # package them
python3 test_packager.py                     # offline fixture tests
```

Paths: `--scripts-dir` / `--skills-dir`, or
`$SKILL_PACKAGER_SCRIPTS_DIR` / `$SKILL_PACKAGER_SKILLS_DIR`
(defaults: `./scripts`, `./skills`).

## The submission step is a stub — honestly

For each configured marketplace target, the packager **prints what
would be submitted and where, and sends nothing**. There are no network
calls in this tool. Submission flows differ per venue and change often;
`submit_to_marketplaces()` is the seam where you wire your own.

Targets come from `--marketplaces FILE`, else a `marketplaces.json`
next to the script when present, else none (packaging only). Format is
a JSON list of `{"name", "url"}` objects — see
`marketplaces.example.json`.

## Limits

- The heuristic is deliberately simple: size + docstring + not-yet-
  packaged. It will surface scripts that turn out to be internal-only;
  the generated package is a *draft for review*, not a listing.
- The docstring is truncated to 200 characters in the frontmatter
  description; the full text lands in the body.
- Only top-level `*.py` files in the scripts dir are scanned — no
  recursion, no other languages.
- Stdlib-only Python 3.10+, no dependencies.

## License

MIT — see `LICENSE`.
