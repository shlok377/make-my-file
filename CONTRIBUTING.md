# Contributing to MMF: Make My File

Contributions are welcome! Because `main` is protected, **no one can push directly to `main`**—all changes go through a Pull Request and automated CI checks.

## How to Contribute

1. **Fork** `shlok377/make-my-file` to your GitHub account.
2. **Create a branch** from `main` (e.g., `fix/pdf-margin` or `feat/rust-recipe`).
3. **Make focused changes** and test them locally with Docker (`scripts/pdf/Dockerfile`).
4. **Open a Pull Request** targeting `main` using the PR template.
5. Wait for the **CI workflow** to pass and maintainer review.

## Repository Rules

- **Never commit personal data:** Do not include personal enrollment numbers, college-specific headers/footers, local `vault/` files, or `pointer.yaml` / `personal.yaml` files.
- **Respect `universal_preferences.md`:** Keep defaults student-agnostic, anti-creativity (no filler text, no comment spam, no unrequested UI animations), and preserve `templates/reference_placeholder.pdf` as the locked fallback format.
- **Keep host machines clean:** Any new runtime or capture recipe must run inside ephemeral `docker run --rm` containers.
- **Version bumps:** Bump `VERSION` (semver `MAJOR.MINOR.PATCH`) in PRs that change skill instructions, scripts, or templates.
- **License:** By contributing, you agree that your contributions will be licensed under the **GNU General Public License v3.0 (GPL-3.0)** (see [LICENSE](LICENSE)).
