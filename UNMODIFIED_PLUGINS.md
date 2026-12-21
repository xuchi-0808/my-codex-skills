# Unmodified third-party plugins

This is the setup checklist for third-party plugins I use directly from their official distributions. The repository does not copy, fork, patch, or pin these projects, and `scripts/install.py` does not install them. Install, enable, and update them from the linked upstream project or its plugin marketplace.

An entry belongs here only when I use the official original without local changes. If I later need to adapt one, remove it from this list and maintain the adapted Skill under `skills/<name>/` with pinned provenance in [SOURCES.md](SOURCES.md).

| Plugin | Official GitHub repository | What I use it for | Setup notes |
| --- | --- | --- | --- |
| Obsidian | [github.com/obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | Obsidian's official Codex plugin for note and vault workflows: Defuddle, JSON Canvas, Knap, Bases, the desktop CLI, Headless Sync/Publish, and Obsidian Markdown. | Install the official Codex plugin `obsidian`. The desktop `obsidian` CLI ships with Obsidian; the `defuddle` and `knap` Skills require their own CLIs, and Headless `ob` is only needed for Sync or Publish without the app. |
