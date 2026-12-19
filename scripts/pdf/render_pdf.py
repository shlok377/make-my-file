#!/usr/bin/env python3
"""Render a practical report JSON manifest into an institutional PDF via WeasyPrint."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any
import weasyprint
import yaml

FALLBACK_CSS_PATH = Path(__file__).resolve().parent / "report_base.css"

LANG_DISPLAY = {
    "c": "C",
    "cpp": "C++",
    "c++": "C++",
    "py": "Python",
    "python": "Python",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "html": "HTML",
    "css": "CSS",
    "java": "Java",
    "php": "PHP",
    "sql": "SQL",
    "sqlite": "SQL",
    "sh": "Shell",
    "bash": "Bash",
    "asm": "Assembly",
}

EMPTY_MARKERS = {"", "na", "n/a", "none", "null", "-", "nil"}


def clean_val(raw: Any) -> str:
    val = str(raw or "").strip()
    return "" if val.lower() in EMPTY_MARKERS else val


def css_escape_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def format_template(template: str, tokens: dict[str, str]) -> str:
    class SafeDict(dict):
        def __missing__(self, key: str) -> str:
            return ""

    return template.format_map(SafeDict(tokens)).strip(" |—-,")


def resolve_path(raw: str, base_dir: Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (base_dir / p).resolve()


def load_css(css_path: Path | None) -> str:
    if css_path and css_path.exists():
        return css_path.read_text(encoding="utf-8")
    for candidate in (
        FALLBACK_CSS_PATH,
        Path(__file__).resolve().parents[2] / "templates" / "report_base.css",
    ):
        if candidate.exists():
            return candidate.read_text(encoding="utf-8")
    return "body { font-family: sans-serif; font-size: 10.5pt; color: #000; }"


def build_tokens(manifest: dict[str, Any], personal: dict[str, Any]) -> dict[str, str]:
    student = personal.get("student", {}) if isinstance(personal.get("student"), dict) else {}
    raw_roll = clean_val(student.get("roll_no", manifest.get("roll_no", "")))
    raw_enroll = clean_val(
        student.get(
            "enrollment_number",
            manifest.get("enrollment_number", student.get("enrollment_no", manifest.get("enrollment_no", ""))),
        )
    )
    primary_id = raw_enroll or raw_roll

    academic_year = clean_val(student.get("academic_year", manifest.get("academic_year", "")))
    degree = clean_val(student.get("degree", manifest.get("degree", "")))
    year = clean_val(student.get("year", manifest.get("year", "")))
    branch = clean_val(student.get("branch", manifest.get("branch", "")))
    division = clean_val(student.get("division", manifest.get("division", "")))
    semester = clean_val(student.get("semester", manifest.get("semester", "")))
    batch = clean_val(student.get("batch", manifest.get("batch", "")))
    subject_code = clean_val(manifest.get("subject_code", ""))
    subject_name = clean_val(manifest.get("subject_name", ""))
    subject_slug = clean_val(manifest.get("subject_slug", ""))
    subject_abbr = clean_val(manifest.get("subject_abbr", "")) or subject_slug.upper()

    college = clean_val(student.get("college", manifest.get("college", "")))
    department = clean_val(student.get("department", manifest.get("department", "")))
    city = clean_val(student.get("city", manifest.get("city", "")))

    class_parts = [p for p in (degree, year, branch) if p]
    if division:
        class_parts.append(f"DIV-{division}")
    class_str = "_".join(class_parts)

    batch_prefix = academic_year or batch
    sem_str = f"Sem-{semester}" if semester else ""
    footer_left_auto = "/".join(p for p in (batch_prefix, class_str, sem_str, subject_abbr) if p)
    footer_right_auto = ", ".join(p for p in (department, college, city) if p)

    header_left_auto = f"Enrollment No. : {primary_id}" if primary_id else ""
    if subject_name and subject_code:
        header_right_auto = f"{subject_name} ({subject_code})"
    else:
        header_right_auto = subject_name or subject_code

    return {
        "student_name": clean_val(student.get("name", manifest.get("student_name", ""))),
        "roll_no": raw_roll or primary_id,
        "enrollment_number": raw_enroll or primary_id,
        "enrollment_no": raw_enroll or primary_id,
        "student_id": primary_id,
        "college": college,
        "department": department,
        "city": city,
        "academic_year": academic_year,
        "degree": degree,
        "year": year,
        "branch": branch,
        "division": division,
        "semester": semester,
        "batch": batch,
        "subject_code": subject_code,
        "subject_name": subject_name,
        "subject_slug": subject_slug,
        "subject_abbr": subject_abbr,
        "practical_id": clean_val(manifest.get("practical_id", "")),
        "title": clean_val(manifest.get("title", "")),
        "date": clean_val(manifest.get("date", "")),
        "header_left_auto": header_left_auto,
        "header_right_auto": header_right_auto,
        "footer_left_auto": footer_left_auto,
        "footer_right_auto": footer_right_auto,
    }


def render_figures(entries: list[dict[str, Any]], base_dir: Path, default_alt: str) -> list[str]:
    """Validate image paths and render <figure> blocks."""
    blocks: list[str] = []
    for entry in entries:
        img_path = resolve_path(entry["image"], base_dir)
        if not img_path.is_file() or img_path.stat().st_size == 0:
            raise FileNotFoundError(f"Image missing or empty: {img_path}")
        caption = clean_val(entry.get("caption", ""))
        cap_html = f"<figcaption>{html.escape(caption)}</figcaption>" if caption else ""
        blocks.append(
            f'<figure class="output-figure">'
            f'<img src="{html.escape(img_path.as_uri(), quote=True)}" alt="{html.escape(caption or default_alt, quote=True)}" />'
            f"{cap_html}"
            f"</figure>"
        )
    return blocks


def render_table(table: dict[str, Any]) -> str:
    headers = table.get("headers", [])
    rows = table.get("rows", [])
    caption = table.get("caption", "")
    parts = ['<table class="data-table">']
    if caption:
        parts.append(f"<caption>{html.escape(str(caption))}</caption>")
    if headers:
        ths = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
        parts.append(f"<thead><tr>{ths}</tr></thead>")
    parts.append("<tbody>")
    for row in rows:
        tds = "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row)
        parts.append(f"<tr>{tds}</tr>")
    parts.append("</tbody></table>")
    return "\n".join(parts)


def format_code_heading(entry: dict[str, Any], src_path: Path, lang_counts: dict[str, int]) -> str:
    if clean_val(entry.get("heading")):
        return f"{clean_val(entry['heading']).rstrip(':')}:"
    raw_lang = clean_val(entry.get("language", ""))
    disp = LANG_DISPLAY.get(raw_lang.lower(), raw_lang.upper() if len(raw_lang) <= 4 else raw_lang.capitalize())
    label = clean_val(entry.get("label")) or src_path.name
    if disp and disp.lower() != "text":
        if lang_counts.get(disp.lower(), 0) > 1 and label:
            return f"{disp} ({label}):"
        return f"{disp}:"
    return f"{label}:" if label else "Code :"


def build_html(
    manifest: dict[str, Any],
    personal: dict[str, Any],
    base_dir: Path,
    base_css: str,
) -> str:
    defaults = personal.get("defaults", {}) if isinstance(personal.get("defaults"), dict) else {}
    layout = manifest.get("layout", {}) if isinstance(manifest.get("layout"), dict) else {}
    merged_layout = {**defaults, **layout}

    tokens = build_tokens(manifest, personal)
    accent = str(merged_layout.get("accent_color", "#1560bd"))
    code_style = str(merged_layout.get("code_style", "plain")).lower()
    is_boxed = code_style in {"light", "dark"}
    if code_style == "dark":
        code_bg, code_fg, code_border = "#1e293b", "#f8fafc", "#334155"
    elif code_style == "light":
        code_bg, code_fg, code_border = "#f7fafc", "#1a202c", "#cbd5e0"
    else:
        code_bg, code_fg, code_border = "transparent", "#000000", "none"

    show_meta_grid = bool(merged_layout.get("show_meta_grid", False))

    header_left = format_template(
        str(merged_layout.get("header_left_template", merged_layout.get("header_template", "{header_left_auto}"))),
        tokens,
    ) or tokens["header_left_auto"]
    header_right = format_template(
        str(merged_layout.get("header_right_template", "{header_right_auto}")),
        tokens,
    )
    footer_left = format_template(
        str(merged_layout.get("footer_left_template", merged_layout.get("footer_template", "{footer_left_auto}"))),
        tokens,
    ) or (f"{tokens['student_id']} | {tokens['student_name']}".strip(" |"))
    footer_right = format_template(
        str(merged_layout.get("footer_right_template", "{footer_right_auto}")),
        tokens,
    )

    pattern = str(manifest.get("pattern", merged_layout.get("pdf_pattern", "standard"))).lower()

    source_entries = manifest.get("source_files", [])
    lang_counts: dict[str, int] = {}
    for entry in source_entries:
        raw_lang = clean_val(entry.get("language", ""))
        disp = LANG_DISPLAY.get(raw_lang.lower(), raw_lang)
        if disp:
            lang_counts[disp.lower()] = lang_counts.get(disp.lower(), 0) + 1

    source_blocks: list[str] = []
    for entry in source_entries:
        src_path = resolve_path(entry["path"], base_dir)
        if not src_path.is_file():
            raise FileNotFoundError(f"Source file not found: {src_path}")
        lang = entry.get("language", "text")
        heading = format_code_heading(entry, src_path, lang_counts)
        raw_code = src_path.read_text(encoding="utf-8", errors="replace")
        escaped_code = html.escape(raw_code, quote=True)
        block_cls = "code-block boxed" if is_boxed else "code-block"
        source_blocks.append(
            f'<div class="{block_cls}">'
            f'<div class="code-heading">{html.escape(heading)}</div>'
            f'<pre><code class="language-{html.escape(str(lang))}">{escaped_code}</code></pre>'
            f"</div>"
        )

    schematic_blocks = render_figures(manifest.get("schematics", []), base_dir, "Circuit Schematic")
    output_blocks = render_figures(manifest.get("outputs", []), base_dir, "Execution Output")

    sections: list[str] = []
    if pattern == "extended" and manifest.get("aim"):
        sections.append(f"<section><h2 class='accent-heading'>Aim :</h2><p>{html.escape(str(manifest['aim']))}</p></section>")
    if manifest.get("problem_statement"):
        sections.append(
            f"<p class='problem-stmt'><span class='ps-label'>Problem Statement :</span> {html.escape(str(manifest['problem_statement']))}</p>"
        )
    if pattern == "extended" and manifest.get("theory"):
        sections.append(
            f"<section><h2>Theory :</h2><p>{html.escape(str(manifest['theory']))}</p></section>"
        )
    if pattern == "extended" and manifest.get("tasks"):
        items = "".join(f"<li>{html.escape(str(t))}</li>" for t in manifest["tasks"])
        sections.append(f"<section><h2>Tasks :</h2><ol>{items}</ol></section>")
    if pattern == "extended" and schematic_blocks:
        sections.append(f"<section><h2>Circuit Diagram :</h2>{''.join(schematic_blocks)}</section>")
    if pattern == "extended" and manifest.get("tables"):
        tables_html = "\n".join(render_table(tbl) for tbl in manifest["tables"])
        sections.append(f"<section><h2>Tables &amp; Observations :</h2>{tables_html}</section>")
    if pattern == "extended" and manifest.get("boolean_expressions"):
        expr_items = "".join(f"<li><code>{html.escape(str(e))}</code></li>" for e in manifest["boolean_expressions"])
        sections.append(f"<section><h2>Boolean Expression :</h2><ul>{expr_items}</ul></section>")
    if source_blocks:
        sections.append(f"<section>{''.join(source_blocks)}</section>")
    if output_blocks:
        sections.append(f"<section><h2>Output :</h2>{''.join(output_blocks)}</section>")
    if pattern == "extended" and manifest.get("conclusion"):
        sections.append(
            f"<section><h2>Conclusion :</h2><p>{html.escape(str(manifest['conclusion']))}</p></section>"
        )

    eyebrow = " | ".join(p for p in (tokens["college"], tokens["department"]) if p)
    header_cls = "doc-header" if show_meta_grid else "doc-header minimal"
    p_num = tokens["practical_id"]
    if p_num.upper().startswith("P") and p_num[1:].isdigit():
        p_num = str(int(p_num[1:]))
    title_line = f"Practical No : {p_num}" if not show_meta_grid else f"{tokens['practical_id']} : {tokens['title']}".strip(" :")

    meta_block = ""
    if show_meta_grid:
        meta_rows = [
            ("Student", tokens["student_name"], "ID", tokens["student_id"]),
            ("Subject", f"{tokens['subject_code']} {tokens['subject_name']}".strip(), "Practical", tokens["practical_id"]),
        ]
        batch_sem = " / ".join(p for p in (tokens["batch"], tokens["semester"]) if p)
        if batch_sem or tokens["date"]:
            meta_rows.append(("Batch / Sem", batch_sem, "Date", tokens["date"]))
        meta_html = "".join(
            f"<tr><td class='meta-label'>{html.escape(l1)}</td><td>{html.escape(v1)}</td>"
            f"<td class='meta-label'>{html.escape(l2)}</td><td>{html.escape(v2)}</td></tr>"
            for l1, v1, l2, v2 in meta_rows
            if v1 or v2
        )
        meta_block = f'<table class="meta-grid">{meta_html}</table>'

    override_css = f"""
:root {{
  --accent-color: {accent};
  --code-bg: {code_bg};
  --code-fg: {code_fg};
  --code-border: {code_border};
}}
@page {{
  @top-left {{ content: "{css_escape_string(header_left)}"; }}
  @top-right {{ content: "{css_escape_string(header_right)}"; }}
  @bottom-left {{ content: "{css_escape_string(footer_left)}"; }}
  @bottom-right {{ content: "{css_escape_string(footer_right)}"; }}
}}
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{html.escape(tokens['practical_id'])} - {html.escape(tokens['title'])}</title>
  <style>{base_css}\n{override_css}</style>
</head>
<body>
  <header class="{header_cls}">
    {f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if (show_meta_grid and eyebrow) else ''}
    <h1>{html.escape(title_line)}</h1>
    {meta_block}
  </header>
  <main>
    {''.join(sections)}
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render practical manifest JSON to PDF.")
    parser.add_argument("--manifest", required=True, help="Path to report.json manifest.")
    parser.add_argument("--personal", help="Path to personal.yaml.")
    parser.add_argument("--css", help="Optional path to report_base.css.")
    parser.add_argument("--output", required=True, help="Output PDF path.")
    parser.add_argument("--html-out", help="Optional path to save generated HTML for auditing.")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    personal: dict[str, Any] = {}
    if args.personal:
        personal = yaml.safe_load(Path(args.personal).read_text(encoding="utf-8")) or {}

    base_css = load_css(Path(args.css) if args.css else None)
    html_str = build_html(manifest, personal, manifest_path.parent, base_css)

    if args.html_out:
        html_out = Path(args.html_out)
        html_out.parent.mkdir(parents=True, exist_ok=True)
        html_out.write_text(html_str, encoding="utf-8")

    out_pdf = Path(args.output)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(string=html_str, base_url=str(manifest_path.parent)).write_pdf(str(out_pdf))
    print(f"Rendered PDF: {out_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
