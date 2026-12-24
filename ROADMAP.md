# Roadmap

This document tracks the planned evolution of **ContextPill** from a local Windows utility into a polished, extensible context-packaging tool.

## Phase 1 — Foundation (`v0.1` · Current)
- [x] Core data models (`ContextPill`, `Message`, `Attachment`) with SHA-256 deduplication
- [x] Windows UI Automation capture with companion **Make context pill** overlay
- [x] WhatsApp `.txt` export and clipboard line parser
- [x] Review & curate UI (edit, exclude, attach images)
- [x] Multi-format export (`.docx`, Markdown, JSON, `assets/`)
- [x] System tray background mode & optional **Start with Windows**
- [x] PyInstaller build script (`build.ps1`)
- [x] Initial pytest suite for parser and exporters

## Phase 2 — Capture Resilience & UX (`v0.2`)
- [ ] Improve selector heuristics for newer WhatsApp Desktop (WebView2 / UWP) builds
- [ ] Add OCR fallback option for image-heavy or low-metadata message ranges
- [ ] Keyboard shortcuts for starting/stopping capture and opening the review window
- [ ] Better progress indicator and cancel button during long auto-scroll captures
- [ ] Drag-and-drop image attachment in the review UI

## Phase 3 — Richer Exports & Templates (`v0.3`)
- [ ] Customizable `.docx` themes (brand color, logo, header/footer)
- [ ] Prompt templates for exported Markdown (Bug Report, Feature Spec, Design QA, Codex/Claude Code)
- [ ] Redaction / anonymization toggle (mask phone numbers, emails, or client names)
- [ ] Export history panel with one-click reopen of previous packages

## Phase 4 — Collaboration & Extensibility (`v1.0`)
- [ ] Support additional messaging apps (Telegram Desktop, Slack, Discord)
- [ ] Plugin/hook API for custom exporters (Notion, Linear, GitHub Issues, PDF)
- [ ] GitHub Actions CI workflow (linting, pytest on Windows, release artifact builds)
- [ ] Signed Windows installer (Inno Setup / MSIX)

---

Want to help build one of these items? Check [CONTRIBUTING.md](CONTRIBUTING.md) and open an issue to claim a task!
