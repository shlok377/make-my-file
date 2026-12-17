# MMF: Make My File

```text
Install this skill from https://github.com/shlok377/make-my-file.git and start onboarding.
```

---

## Agent Instructions

Everything below is for the AI agent executing installation and setup.

### 1. Check Prerequisites

- **Docker (Required):** Verify both the CLI and running daemon before installing:
  ```bash
  docker --version && docker info >/dev/null
  ```
- **Zero other host dependencies:** Language compilers, runtimes, Xvfb/Chromium, and WeasyPrint run exclusively inside `docker run --rm` containers.
- **If Docker is missing or stopped:** Stop setup, give the user the official download link for their OS, and resume after Docker is running:
  - **Windows:** https://docs.docker.com/desktop/install/windows-install/
  - **Mac:** https://docs.docker.com/desktop/install/mac-install/
  - **Linux:** https://docs.docker.com/desktop/install/linux-install/
  - **All platforms:** https://docs.docker.com/get-docker/

### 2. Install Skill & Build Container

1. Clone the repository into a persistent local directory (or use the existing clone) and run `./install.sh`:
   ```bash
   git clone https://github.com/shlok377/make-my-file.git
   cd make-my-file
   ./install.sh
   ```
   - `./install.sh` (default `--all`) symlinks the skill to `~/.agents/skills/make-my-file` (Antigravity / Codex) and `~/.claude/skills/make-my-file` (Claude Code).
   - Optional runtime flags: `--antigravity`, `--codex`, `--claude`, `--all`.
2. Build the PDF builder image once:
   ```bash
   docker build -t make-my-file-pdf:latest ./scripts/pdf
   ```

### 3. Immediately Start Onboarding

After installation and `docker build` succeed, do not stop to ask if the user wants to begin—immediately read `SKILL.md` and run **Tier 1: Global Onboarding** in `references/onboarding.md`:

1. Check `~/.config/make-my-file/pointer.yaml` (and legacy `~/.config/do-my-practical/pointer.yaml`).
2. When missing, gather baseline layout choices via your interactive question tool (`ask_question` / `AskUserQuestion` / `request_user_input` when available) and present the copyable metadata block from `references/onboarding.md`.
3. Initialize `pointer.yaml`, `<vault_root>/personal.yaml`, `<vault_root>/index.md`, and `<vault_root>/learning/global.md`.
4. Offer **Tier 2: Subject Micro-Onboarding**, and let the user know they can skip it now and start creating practicals right away (Tier 2 still auto-triggers the first time a prompt targets an unconfigured subject).
