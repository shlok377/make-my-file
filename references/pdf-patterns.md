# PDF Patterns & Manifest Reference

`scripts/pdf/render_pdf.py` compiles a JSON manifest (`report.json`), `personal.yaml`, and `templates/report_base.css` into an A4 PDF via WeasyPrint.

**Locked Template Rule:** When a student has not provided a custom sample PDF, treat `templates/reference_placeholder.pdf` as a strict fill-in-the-blanks form. Never write custom HTML/CSS or invent extra visual styling—populate `report.json` placeholders and run `render_pdf.py` with `templates/report_base.css`.

## Layout Patterns

### `standard`
Focused code-and-output submission matching `templates/reference_placeholder.pdf` (strictly excludes Aim, Theory, Tasks, Tables, and Conclusion):
1. Running header (`@top-left`: `Enrollment No. : <ID>`, `@top-right`: `<Subject Name> (<Subject Code>)`) and running footer (`@bottom-left`: `<Batch>/<Degree>_<Year>_<Branch>_DIV-<Div>/Sem-<Sem>/<SubjAbbr>`, `@bottom-right`: `<Department>, <College>, <City>`)
2. Centered blue underlined title (`Practical No : <N>`)
3. Inline blue label **`Problem Statement :`** followed by black statement text
4. Bold black **`<Language>:`** headings (`HTML:`, `Python:`, `C:`, etc.) with plain unboxed black monospace code
5. Bold black **`Output :`** heading with clean output screenshot(s)

### `extended`
Full lab-report structure:
1. Document header (+ optional `show_meta_grid`)
2. **Aim :** (`aim`)
3. **Problem Statement :** (`problem_statement`)
4. **Theory :** (`theory`)
5. **Tasks :** (`tasks` — numbered list)
6. **Circuit Diagram :** (`schematics` — optional centered schematic images, e.g., Logisim `.png`)
7. **Tables & Observations :** (`tables` — truth tables, complexity tables, or comparison matrices)
8. **Boolean Expression :** (`boolean_expressions` — optional list of boolean equations)
9. **Code :** (`source_files` — omit `.circ` XML files)
10. **Output :** (`outputs`)
11. **Conclusion :** (`conclusion`)

## `report.json` Schema

```json
{
  "subject_code": "CS301",
  "subject_name": "Web Technology",
  "subject_slug": "web",
  "practical_id": "P01",
  "title": "Interactive DOM Events",
  "date": "2026-12-05",
  "pattern": "standard",
  "problem_statement": "Create a page with an interactive button.",
  "aim": "",
  "theory": "",
  "tasks": [],
  "schematics": [
    {"image": "outputs/schematic.png", "caption": "Half Adder Circuit"}
  ],
  "tables": [
    {
      "caption": "Observation Table",
      "headers": ["Input", "Expected", "Observed"],
      "rows": [["Click", "Alert shown", "Alert shown"]]
    }
  ],
  "boolean_expressions": ["Sum = A ⊕ B", "Carry = A · B"],
  "source_files": [
    {"path": "src/app.html", "label": "app.html", "language": "html"}
  ],
  "outputs": [
    {"image": "outputs/term.png", "caption": "Execution Output", "surface": "terminal"}
  ],
  "conclusion": "",
  "layout": {
    "code_style": "plain",
    "show_meta_grid": false,
    "accent_color": "#1a365d",
    "header_template": "{subject_code} — {subject_name} | {practical_id}",
    "footer_template": "{student_id} | {student_name}"
  }
}
```

## Configuration Knobs & Precedence
`report.json["layout"]` > subject `profile.md` > `personal.yaml["defaults"]` > `universal_preferences.md`:
- `accent_color`: Hex color for headings and table headers.
- `code_style`: `plain` (default: unboxed, transparent background, no border), `light` (`#f7fafc` boxed), or `dark` (`#1e293b` boxed).
- `show_meta_grid`: `false` (default minimal centered underlined title) or `true` (2-column metadata table).
- `header_template` / `footer_template`: Supports `{student_name}`, `{student_id}` (auto-falls back from `roll_no` to `enrollment_no` when `roll_no` is blank or `NA`), `{roll_no}`, `{enrollment_no}`, `{college}`, `{department}`, `{semester}`, `{batch}`, `{subject_code}`, `{subject_name}`, `{subject_slug}`, `{practical_id}`, `{title}`, `{date}`.
- `@page` automatically adds `Page X of Y` in `@bottom-right`.

## HTML Escaping Guarantee
`render_pdf.py` passes every text field, table cell, and source file through `html.escape(text, quote=True)`. HTML/XML/JSX tags inside `src/` render literally inside `<pre><code>` and never execute or corrupt document layout.
