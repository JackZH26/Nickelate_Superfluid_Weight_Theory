# Public Release Checklist

Use this checklist before pushing the repository to a public remote.

## Required

- Confirm `private_literature/` is not tracked by git.
- Confirm no full-text PDFs or source archives are staged.
- Confirm `git status --ignored` only shows `private_literature/` as ignored
  local working material.
- Choose a repository license before public release.
- Add a citation file if the project is released publicly.
- Re-run the key scripts or document the exact CSV/figure provenance.
- Review all manuscript files for the authorship rules in `AGENTS.md`.

## Suggested

- Add a short `docs/REPRODUCIBILITY.md` with exact commands for each figure.
- Decide whether large generated figures should be tracked or regenerated.
- Add a compact abstract and title once Phase 4 interpretation is complete.
- Create a clean `paper/` directory only when manuscript drafting begins.
