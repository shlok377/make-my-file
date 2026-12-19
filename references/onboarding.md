# Onboarding Reference

Two-tier setup: **Tier 1 (Global)** initializes the student's vault and baseline style once; **Tier 2 (Subject)** initializes each subject lazily on first use.

## Tier 1: Global Onboarding

Run when `~/.config/make-my-file/pointer.yaml` (and legacy `~/.config/do-my-practical/pointer.yaml`) is missing or unreadable.

### 1. Gather Baseline Info
Prefer the harness's interactive question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `request_user_input` in Codex CLI) for discrete choices, and **ALWAYS** present free-text metadata inside a **single one-click copyable fenced code block** (` ```text `) with explicit Full vs. Short form labels:
- **Interactive choices** (via `ask_question` / `AskUserQuestion` / `request_user_input` when available):
  - Reference layout: `Use bundled reference_placeholder.pdf (Recommended)` vs `Upload my own sample PDF`
  - Default `pdf_pattern`: `standard (Recommended)` vs `extended`
  - Output terminal card theme: `dark (Recommended)` vs `light`
- **Student & vault text fields** — output this exact fenced block so the student can click Copy once and fill the blanks (`Department` and `Branch` are the same thing: Full goes into `student.department` for the bottom-right footer, Short goes into `student.branch` for the bottom-left footer path; never store literal `"NA"`):
```text
Full Name (Full form, e.g. Jane Doe):
Enrollment Number (Exact ID, e.g. 990001010001):
Roll Number (Short form, leave blank if none):
College Name (Short or Full as preferred in footer, e.g. SIT or Sample Institute of Technology):
Department / Branch — Full (Full form for footer right, e.g. Computer Engineering):
Department / Branch — Short (Short form for footer path, e.g. CO, CSE, IT):
City (Full form, e.g. Example City):
Academic Year (e.g. 2026-27):
Degree (Short form, e.g. BTECH, BE, BCA):
Year of Study (Short Roman numeral, e.g. I, II, III, IV):
Division (Short form, e.g. I, II, A):
Semester (Number, e.g. 3, 4):
Batch (Short form, optional, e.g. A1, B2):
Vault Folder (Full path, default ~/Documents/PracticalsVault): ~/Documents/PracticalsVault
```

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
Use the harness's interactive question tool (`ask_question` / `AskUserQuestion` / `request_user_input`) when available for `runtime` (`python`, `c`, `cpp`, `node`, `php`, `java`, `sqlite`, `web`, `logisim`), optional `circuit_tool: logisim` (for hybrid subjects), and `pdf_pattern` (`standard (Recommended)` vs `extended`).

**ALWAYS** present the remaining subject fields inside a **single one-click copyable fenced code block** (` ```text `) specifying Full vs. Short forms:
```text
Subject Name (Full form, e.g. Data Structures & Algorithms):
Subject Abbr (Short form for footer path, e.g. DSA, WT, COA):
Subject Code (Exact code, e.g. CS301):
Faculty Name (Full form, optional):
Portal / Classroom URL (Full URL, optional):
Combine grouped sub-practicals into one PDF? (yes / ask): ask
```

### 2. Initialize Subject Memory
Create `<vault_root>/learning/subjects/<subject_slug>/`:
- `profile.md` (using `templates/subject_profile.example.md`)
- `learnings.md` (header `# Learnings: <subject_code>`)
- `ledger.md` (table tracking `Practical ID | Title | Status | Export Zip | Updated`)

Register `<subject_slug>` in `<vault_root>/index.md`.

**Completion criterion**: Subject directory contains `profile.md`, `learnings.md`, `ledger.md`, and `index.md` includes the subject row.
