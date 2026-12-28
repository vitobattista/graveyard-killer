# Agent instructions

- This is a light fork of andreadorizza/graveyard-killer: no Instagram login, no import of old saves, no Codex or OpenCode route. Do not bring them back when merging from the original.
- A push to `main` is a release. Installed copies get new files only when `version` in `plugin/.claude-plugin/plugin.json` changes: raise it whenever `plugin/` changes.
- A release that changes what a Library holds adds a step under its own version in `plugin/skills/graveyard-killer/references/upgrade.md`.
- Jobs read and write the Library only through the operations in `references/library.md`; each app's rules go in its own `library-<app>.md`.
- Before a push: `uv run pytest`, `uv run mypy`, `python3 simulazione/simula.py`.
