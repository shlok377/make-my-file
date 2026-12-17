# Onboarding Reference

Two-tier setup: **Tier 1 (Global)** initializes the student's vault and baseline style once; **Tier 2 (Subject)** initializes each subject lazily on first use.

## Tier 1: Global Onboarding

Run when `~/.config/make-my-file/pointer.yaml` (and legacy `~/.config/do-my-practical/pointer.yaml`) is missing or unreadable.

### 1. Gather Baseline Info
Prefer the harness's interactive question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `request_user_input` in Codex CLI) for discrete choices, and gather free-text metadata in one concise prompt:
- **Interactive choices** (via `ask_question` / `AskUserQuestion` / `request_user_input` when available):
  - Reference layout: `Use bundled reference_placeholder.pdf (Recommended)` vs `Upload my own sample PDF`
  - Default `pdf_pattern`: `standard (Recommended)` vs `extended`
  - Output terminal card theme: `dark (Recommended)` vs `light`
- **Student & vault text fields** (one batched message):
  - Full name, Enrollment/Roll number (never store literal `"NA"`), College, Department, City, Academic Year, Degree/Branch/Division, Semester, Batch, and target `<vault_root>` path (default `~/Documents/PracticalsVault`).

### 2. Initialize Pointer & Vault
1. Create `~/.config/make-my-file/pointer.yaml` using `templates/pointer.example.yaml`:
   ```yaml
   vault_root: <resolved_vault_path>
   ```
2. Create the `<vault_root>` tree (see `references/vault-schema.md`):
   - `<vault_root>/personal.yaml` (from `templates/personal.example.yaml` filled with student responses)
   - `<vault_root>/index.md`
   - `<vault_root>/learning/global.md`
   - `<vault_root>/learning/subjects/`
   - `<vault_root>/work/`
   - `<vault_root>/exports/`

### 3. Build PDF Docker Image
Verify `make-my-file-pdf:latest` is built from `<skill_dir>/scripts/pdf`:
```bash
docker build -t make-my-file-pdf:latest "<skill_dir>/scripts/pdf"
```

### 4. 1-Sample PDF Calibration
Generate and present one sample PDF matching `templates/reference_placeholder.pdf` (or the student's uploaded sample) and `universal_preferences.md` rules before running real practicals:
1. Create a tiny temporary calibration folder inside `<vault_root>/work/_calibration/` with a plain, raw 3-line student script (`sample.py`, no type annotations or filler comments) and `stdout.txt`.
2. Render `term.png` with `render_terminal.py` and `CALIBRATION_SAMPLE.pdf` with `render_pdf.py` + `personal.yaml` using `pattern: "standard"` (`problem_statement`, `source_files`, `outputs` — strictly matching `templates/reference_placeholder.pdf` visuals).
3. Present `CALIBRATION_SAMPLE.pdf` to the student and ask for quick sign-off or layout tweaks (accent color, header/footer text, `standard` vs `extended`, `code_style`, `show_meta_grid`).
4. Apply any feedback to `personal.yaml` and `learning/global.md`, then delete `<vault_root>/work/_calibration/`.

**Completion criterion**: `pointer.yaml` exists, `<vault_root>/personal.yaml` and `index.md` are populated, `make-my-file-pdf:latest` builds cleanly, and the student approves the calibration sample.

---

## Tier 2: Subject Micro-Onboarding

Run lazily when `<vault_root>/learning/subjects/<subject_slug>/` does not exist.

### 1. Gather Subject Details
Use the harness's interactive question tool (`ask_question` / `AskUserQuestion` / `request_user_input`) when available for `runtime` (`python`, `c`, `cpp`, `node`, `php`, `java`, `sqlite`, `web`, `logisim`) and `pdf_pattern` (`standard (Recommended)` vs `extended`), and ask concisely for:
- `subject_code`, `subject_name`, `subject_abbr` (e.g., `WT`, `DSA`, `COA`), `faculty` (optional)
- `portal_url` (Google Classroom / LMS URL, if applicable)
- Optional `circuit_tool: logisim` for hybrid subjects, or grouping rules (whether sub-tasks combine into one PDF).

### 2. Initialize Subject Memory
Create `<vault_root>/learning/subjects/<subject_slug>/`:
- `profile.md` (using `templates/subject_profile.example.md`)
- `learnings.md` (header `# Learnings: <subject_code>`)
- `ledger.md` (table tracking `Practical ID | Title | Status | Export Zip | Updated`)

Register `<subject_slug>` in `<vault_root>/index.md`.

**Completion criterion**: Subject directory contains `profile.md`, `learnings.md`, `ledger.md`, and `index.md` includes the subject row.
