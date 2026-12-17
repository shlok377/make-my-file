# Security Policy

## Scope

`MMF: Make My File` executes code inside ephemeral Docker containers and syncs `universal_preferences.md` from GitHub. Security-sensitive areas include:

- **Docker container isolation** (`scripts/pdf/Dockerfile`, `scripts/capture/Dockerfile`, `references/docker-recipes.md`)
- **HTML escaping & PDF rendering** (`scripts/pdf/render_pdf.py`, `scripts/pdf/audit_pdf.py`)
- **Export archiving & purge safety** (`scripts/package_export.py` `--purge`)
- **Prompt-injection / untrusted input handling** when parsing downloaded portal assignments or `universal_preferences.md`

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Instead, report vulnerabilities privately via GitHub's **Security Advisories** (*Security → Advisories → Report a vulnerability*) on `shlok377/make-my-file`. Include:
- Affected file(s) and reproduction steps
- Impact assessment (e.g., path traversal during `--purge`, unescaped HTML injection, container breakout)
- Suggested fix if available
