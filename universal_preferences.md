# Universal Preferences — MMF: Make My File

Student-agnostic defaults applied across all workspaces and subjects unless overridden by `personal.yaml` or `<vault_root>/learning/subjects/<subject_slug>/`.

## Precedence Order
`Subject Profile & Learnings > Personal Preferences > Universal Preferences`

## Core Operating Rules
1. **Workspace Lock**: Store all inputs, source code, captures, reports, and exports strictly inside `<vault_root>`. Keep host project folders and system temp paths untouched.
2. **Docker Hygiene**: Execute every compilation, runtime test, capture, and PDF render inside ephemeral `docker run --rm` containers. Keep the host free of extra language toolchains and PDF libraries.
3. **Verified Real Outputs**: Capture outputs strictly from executing the final code in `src/` against real inputs. Visually inspect every captured PNG before embedding it into the PDF.
4. **Safe Code Escaping**: Render all source files through `scripts/pdf/render_pdf.py` so HTML, XML, and script tags are HTML-escaped and displayed verbatim.
5. **Interactive Choice & Copyable Form Prompts**: Prefer the harness's interactive question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `request_user_input` in Codex CLI) for discrete selections, grouped-practical confirmations, and approval gates; whenever collecting multi-field onboarding text, always present it in a single one-click copyable fenced code block specifying Full vs. Short forms.
6. **Approval Before Purge**: Present the audited PDF to the student and wait for explicit approval before creating the export `.zip` and purging `<vault_root>/work/<subject>/<P_ID>/`.
7. **Terse Learnings**: Record each subject-specific user revision or preference correction as a single imperative line in that subject's own folder (`<vault_root>/learning/subjects/<subject_slug>/learnings.md`), and record cross-subject rules in `<vault_root>/learning/global.md`.

## Anti-Creativity & Output Defaults
1. **Bare-Bones Code**: Implement strictly what the practical asks for—no over-engineering, extra libraries, or unsolicited features.
2. **Natural Student-Written Style**: Keep code raw, straightforward, and natural like a student-written program—avoid overly polished boilerplate, unnecessary abstractions, or enterprise-style formatting.
3. **No Comment Spam**: Omit redundant, obvious, or boilerplate comments.
4. **Zero UI Animations & Filler Copy**: For Web/UI labs, use plain, functional styling with zero animations/transitions and zero "Lorem Ipsum", marketing fluff, or filler descriptions.
5. **No Generic Demo Placeholders**: Never write lazy placeholder labels like `"Demo Name 1"`, `"Demo Container"`, `"Person 1"`, `"Person 2"`, or `"Test Item"`; use concise, realistic domain values when sample data is required.
6. **Strict Template Fidelity**: Never invent custom PDF designs. Unless overridden by the student's uploaded sample PDF, follow `templates/reference_placeholder.pdf` strictly by populating `report.json` placeholders into `scripts/pdf/render_pdf.py` + `templates/report_base.css`. Never invent extra sections (like Aim, Algorithm, Complexity, or Theory) in `standard` mode.
7. **No Dividers or Duplicate Headers/Footers**: Never insert `---`, `***`, or `<hr>` dividers, and never duplicate headers/footers inside the body (`@page` handles them).
8. **Grouped Practicals Gate**: If a practical is grouped with others (e.g., Practicals 6–9), ask which ones to include before starting.

## Default Layout Tokens
When the student does not provide a custom sample PDF, match `templates/reference_placeholder.pdf` strictly:
```yaml
pdf_pattern: standard          # standard | extended
code_style: plain              # plain | light | dark
show_meta_grid: false          # false (minimal centered underlined title) | true
terminal_theme: dark           # dark | light
accent_color: "#1560bd"
header_left_template: "{header_left_auto}"
header_right_template: "{header_right_auto}"
footer_left_template: "{footer_left_auto}"
footer_right_template: "{footer_right_auto}"
export_naming: "{enrollment_number}_{subject_slug}_{practical_id}"
```
