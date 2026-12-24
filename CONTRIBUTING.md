# Contributing to ContextPill

Thanks for your interest in contributing! ContextPill is designed to be lightweight, local-first, and easy to hack on.

## Development Setup

1. Fork and clone the repository:
   ```powershell
   git clone https://github.com/ejajmahmud/ContextPill.git
   cd ContextPill
   ```
2. (Recommended) Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the test suite:
   ```powershell
   python -m pytest -q
   ```

## Branching & Pull Requests

1. Create a feature branch from `main`:
   - `feat/<short-name>` for new features
   - `fix/<short-name>` for bug fixes
   - `docs/<short-name>` for documentation updates
2. Keep changes focused and small.
3. Add or update tests in `tests/` whenever you change parsing, models, or export logic.
4. Make sure `python -m pytest -q` passes before submitting your PR.
5. Open a pull request describing **what** changed, **why**, and any manual testing done on Windows.

## Guidelines

- **Local-first always:** Do not introduce cloud uploads, telemetry, or WhatsApp database decryption.
- **Keep dependencies minimal:** Only add packages when standard library / existing deps cannot do the job cleanly.
- **Cross-build awareness:** If you modify `contextpill/`, verify whether `ContextPill.spec` or `build.ps1` needs updates.

## Good First Issues

- Adding more edge-case tests in `tests/test_parser.py` (24-hour timestamps, multiline messages, RTL text, emojis)
- Adding export tests for notes and missing-attachment fallbacks in `tests/test_export.py`
- Improving Markdown formatting and prompt templates in `contextpill/exporters.py`
- Documenting tested WhatsApp Desktop versions and capture behavior
