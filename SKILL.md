---
name: make-my-file
description: Solve, execute, verify, and package college lab practicals inside isolated Docker containers and a locked student vault. Use when a student asks to complete or revise a practical or lab report, run onboarding or 1-sample PDF calibration, or update practical layout and universal preferences.
---

# MMF: Make My File

Execute college practicals inside isolated Docker containers and a **locked** student vault, producing audited institutional PDFs and clean `.zip` submissions.

## Core Execution Loop

Follow these eight steps in strict order. Every step ends on its checkable completion criterion before advancing.

**Interactive Questions Rule:** Whenever the harness exposes a clickable/TUI question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `request_user_input` in Codex CLI, or equivalent), prefer it for discrete choices, scope confirmations, and approval gates (putting the recommended option first). Fall back to one concise text message only when no interactive question tool exists or for multi-field free-text metadata.

### 1. Pointer & Workspace Lock
Resolve `~/.config/make-my-file/pointer.yaml` (or legacy `~/.config/do-my-practical/pointer.yaml`) to obtain `vault_root` (expanding `~`). Lock all file creation, compilation, capture, and export strictly inside `<vault_root>`.
- When `pointer.yaml` is missing or unreadable, run Tier 1 Global Onboarding in [`references/onboarding.md`](references/onboarding.md) before doing practical work.
- **Done when**: `<vault_root>` resolves to an existing directory containing `personal.yaml` and `index.md`.

### 2. Universal Preferences Sync & Version Check
Fetch latest universal defaults with silent local fallback, and check the remote `VERSION` against `<skill_dir>/VERSION`:
```bash
curl -fsSL --max-time 3 https://raw.githubusercontent.com/shlok377/make-my-file/main/universal_preferences.md 2>/dev/null \
  || cat universal_preferences.md
LOCAL_VER="$(cat "<skill_dir>/VERSION" 2>/dev/null | tr -d '[:space:]')"
REMOTE_VER="$(curl -fsSL --max-time 2 https://raw.githubusercontent.com/shlok377/make-my-file/main/VERSION 2>/dev/null | tr -d '[:space:]' || true)"
```
- When `REMOTE_VER` is empty or matches `LOCAL_VER`, continue silently.
- When `REMOTE_VER` is newer than `LOCAL_VER`, show a 1-line notice and offer via your interactive question tool (`ask_question` / `AskUserQuestion` / `request_user_input`): `Skip for now (Recommended)` vs `Update now (git pull + rebuild Docker)`. Only if the student chooses update, run `git -C "<skill_dir>" pull --ff-only && docker build -t make-my-file-pdf:latest "<skill_dir>/scripts/pdf"`.
- Apply strict precedence: `Subject Profile & Learnings > Personal Preferences > Universal Preferences`.
- **Done when**: Active preference tokens (`pdf_pattern`, `code_style`, `terminal_theme`, `accent_color`) are resolved for this session and any update check is complete.

### 3. Context-Isolated Memory Load
Read only `<vault_root>/index.md`, `<vault_root>/personal.yaml`, and `<vault_root>/learning/global.md`.
- Check `<vault_root>/learning/subjects/<subject_slug>/`:
  - If absent, run Tier 2 Subject Micro-Onboarding in [`references/onboarding.md`](references/onboarding.md).
  - If present, read **only** that subject's `profile.md`, `learnings.md`, and `ledger.md`.
- Check `ledger.md` for `<P_ID>`. When `<P_ID>` is marked `approved`, confirm with the student before revising or overwriting.
- **Done when**: Subject profile, rules, and `ledger.md` status for `<P_ID>` are loaded without reading unrelated subjects.

### 4. Acquire Practical Prompt
Prepare `<vault_root>/work/<subject_slug>/<P_ID>/inputs/`.
- If browser control is available and `portal_url` is set in `profile.md`, navigate to the portal and save the prompt text, instructor comments, and attachments into `inputs/`.
- If gated by login/2FA, pause and ask the student to sign in (or paste/upload the prompt when working remotely).
- If no browser tool is available, ask the student directly for the prompt and attachments.
- Batch all ambiguities (grouped sub-practicals, missing constraints, target runtime) into one concise message. Update `ledger.md` to `in_progress`.
- **Done when**: `inputs/` holds the full verified prompt and every ambiguity is resolved.

### 5. Docker Execution & Output Capture
Implement clean, raw student-style solution files inside `<vault_root>/work/<subject_slug>/<P_ID>/src/`, following every coding and anti-creativity rule in `universal_preferences.md` (bare-bones implementation, no comment spam, no generic demo labels, no animations/filler copy).
- For `runtime: logisim`, `circuit_tool: logisim`, or prompts requiring digital logic circuits/schematics, follow [`references/logisim.md`](references/logisim.md) (`logisim.app` simulation + `.circ` in `src/` + Python truth-table verification).
- Run compilation, tests, and real executions inside `docker run --rm` using [`references/docker-recipes.md`](references/docker-recipes.md).
- Capture real outputs into `outputs/` by matching the task to one of the 3 Output Surfaces in [`references/output-capture.md`](references/output-capture.md) (Pure Page/DOM, Browser-Chrome/Window/Xvfb, or Terminal/Artifact via `scripts/pdf/render_terminal.py`).
- Inspect **every** generated PNG in `outputs/` with a vision/file-read tool to confirm readability, completeness, and match with real output.
- **Done when**: Code or circuit runs cleanly and every PNG in `outputs/` passes visual inspection.

### 6. PDF Build & Audit
Build `<vault_root>/work/<subject_slug>/<P_ID>/report.json` matching the subject's `pdf_pattern` and knobs in [`references/pdf-patterns.md`](references/pdf-patterns.md). Unless the student supplied a custom sample PDF, treat [`templates/reference_placeholder.pdf`](templates/reference_placeholder.pdf) (via `scripts/pdf/render_pdf.py` + `templates/report_base.css`) as a **locked fill-in-the-blanks template**—populate placeholder fields only and never invent custom HTML, CSS, sections, or dividers. Never dump `.circ` XML into `source_files` or pass `"NA"` as a student ID.
- Render `<ExportName>.pdf` and `report.html` inside `make-my-file-pdf:latest` using `scripts/pdf/render_pdf.py`.
- Run deterministic verification with `scripts/pdf/audit_pdf.py` (must exit `0`).
- When the runtime supports subagents, dispatch a fresh auditor subagent against [`references/audit-checklist.md`](references/audit-checklist.md); otherwise perform an independent checklist audit on the rendered artifacts. Resolve any `REVISION_REQUIRED` findings before continuing.
- Update `ledger.md` to `ready_for_approval`.
- **Done when**: `audit_pdf.py` exits `0` and the audit verdict is `APPROVED`.

### 7. Approval Gate, Zip & Purge
Present `<ExportName>.pdf` to the student and wait for **explicit** approval.
- On approval, run `scripts/package_export.py` to create `<vault_root>/exports/<subject_slug>/<Roll>_<Subj>_<P_ID>.zip` (containing **only** `<ExportName>.pdf` and filtered `src/`), verify zip integrity, and purge `<vault_root>/work/<subject_slug>/<P_ID>/` with `--purge`.
- Update `ledger.md` to `approved` with the export path.
- **Done when**: Verified `.zip` exists under `exports/`, `work/<subject_slug>/<P_ID>/` is purged, and `ledger.md` records `approved`.

### 8. Self-Learning Loop
On any user revision request or preference correction:
- Distill the fix into one terse, imperative rule in `<vault_root>/learning/subjects/<subject_slug>/learnings.md` (or `<vault_root>/learning/global.md` if cross-subject).
- When a learnings file exceeds 15 lines, compact overlapping or superseded rules down to <= 15 lines per [`references/vault-schema.md`](references/vault-schema.md).
- **Done when**: The new rule is persisted and the target learnings file stays <= 15 lines.
