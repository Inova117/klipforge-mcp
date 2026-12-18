# KlipForge 2.0 — Local AI Video & TikTok Slideshow MCP Server (`32` Tools · `16` Skills)

[![Website](https://img.shields.io/badge/Website-klipforge.dev-111827?style=flat-square)](https://klipforge.dev)
[![Platforms](https://img.shields.io/badge/OS-macOS%20%7C%20Linux%20%7C%20Windows-2563eb?style=flat-square)](https://klipforge.dev/mcp)
[![MCP Tools](https://img.shields.io/badge/MCP%20Tools-32%20Local-10b981?style=flat-square)](https://klipforge.dev/mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-6366f1?style=flat-square)](./LICENSE)
[![Trial](https://img.shields.io/badge/Free%20Trial-3%20Full%201080p%20Renders-f59e0b?style=flat-square)](https://klipforge.dev/#pricing)

**Turn Claude Code, Cursor, OpenAI Codex, Gemini CLI, Windsurf, OpenCode, Claude Desktop & Antigravity into a 100% local short-form video studio and TikTok Photo-Mode slideshow factory — zero cloud uploads, zero cloud rendering credits, zero monthly SaaS rent.**

![KlipForge 2.0 Preview](assets/og-klipforge-2.jpg)

---

## Glama MCP Server Listing

[![KlipForge MCP server](https://glama.ai/mcp/servers/Inova117/klipforge-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Inova117/klipforge-mcp)

View KlipForge 2.0 on [Glama](https://glama.ai/mcp/servers/Inova117/klipforge-mcp) to:
- browse all 32 local MCP tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

---

## What Is In This Repository

This repository contains the **MIT-licensed Python MCP server (`klipforge-mcp`)**, container build definition, and installer tooling for KlipForge 2.0:

- **[`src/klipforge_mcp/server.py`](./src/klipforge_mcp/server.py)** — Standard `FastMCP` (`stdio`) MCP server declaring all **32 KlipForge MCP tools** with typed schemas and docstrings.
- **[`src/klipforge_mcp/bridge.py`](./src/klipforge_mcp/bridge.py)** — Native local diagnostics (`doctor`), `ffprobe` media inspection (`probe_video`), style/plan references, basic slideshow safe-zone QA, and a transparent async MCP stdio bridge to the locally installed `klipforge` rendering runtime for full 1080p video/slideshow rendering.
- **[`pyproject.toml`](./pyproject.toml)** & **[`Dockerfile`](./Dockerfile)** — Reproducible Python (`uv` / `pip`) package and non-root Docker image (with `ffmpeg`/`ffprobe` preinstalled).
- **[`tests/test_server.py`](./tests/test_server.py)** — Automated end-to-end `stdio` MCP handshake and tool tests.
- **[`.mcp.json`](./.mcp.json)** & **[`commands/klipforge.md`](./commands/klipforge.md)** — Cursor Open Plugins auto-detection manifests.
- **[`install/`](./install/)** — Auditable macOS/Linux (`install.sh`) and Windows (`install.ps1`) local engine installers.

---

## Run the MCP Server Directly From This Repo

### Option 1 — Run with `uv` (Python 3.10+)
```bash
git clone https://github.com/Inova117/klipforge-mcp.git
cd klipforge-mcp
uv sync --extra dev
uv run pytest
uv run klipforge-mcp
```

### Option 2 — Run with Docker (`stdio`)
```bash
docker build -t klipforge-mcp .
docker run --rm -i klipforge-mcp
```

Standalone mode immediately supports `initialize`, `tools/list` (all 32 tools), `doctor`, `probe_video` (via `ffprobe`), `list_styles`, `plan_reference`, `slideshow_blueprints`, and basic `check_slideshow` QA. To enable full local 1080p video rendering, Whisper transcription, MediaPipe behind-speaker segmentation, and TikTok/IG slideshow rendering, install the local KlipForge engine below — `klipforge-mcp` automatically detects and bridges to it over `stdio`.

---

## Why KlipForge 2.0?

Asking an AI coding agent to write raw `ffmpeg` filtergraphs burns 30k–40k tokens on broken syntax and overflowing captions. Cloud editors charge `$174–$420/yr` with metered credits. Standalone Mac-only slideshow tools charge `$249` just for static PNGs.

**KlipForge 2.0** replaces raw FFmpeg guessing with a deterministic `~2k-token` JSON edit plan executed **100% locally on your own CPU/GPU** across **macOS, Linux, and Windows**:

- **32 Local MCP Tools + 16 `/klipforge-*` Slash Skills**
- **Local `faster-whisper` word-level timestamps** + automatic dead-air (`>0.35s`) and repeated n-gram retake cutting
- **Multi-worker local MediaPipe person segmentation** to composite giant display typography **behind your head**
- **Skill #16 `/klipforge-slideshow`:** Native **TikTok Photo-Mode (`9:16`)**, **Instagram Carousels (`4:5`)**, and beat-synced `-14 LUFS` `BT.709` MP4 Reels — with **12 viral blueprints** and a **42-phrase Anti-AI-Slop copy guardrail**
- **Batch AI-UGC Matrix (`/klipforge-ugc`):** Multiply `Hooks × App Demos × Styles` locally at `$0/render` + `2×2`/`3×3` mosaic walls
- **60-Minute Podcast Clipper (`/klipforge-repurpose`):** Scan hour-long recordings in `~500` tokens → top 5 ranked shorts + **FCPXML 1.9 / EDL** export for DaVinci Resolve & Final Cut Pro
- **Faceless Story Engine (`/klipforge-story`):** Plain-text script or voice note → offline Piper neural TTS + kinetic captions + waveform + Ken Burns slides
- **Zero-Token Geometric Auto-QA (`check_edit` / `check_slideshow`):** Verifies face/card collisions and TikTok/Reels UI dead-zone overlaps before encoding, plus 20-step Undo

---

## Full Local Engine Install (No `sudo`, No Login, No Credit Card)

### Option A — Paste into Claude Code, Cursor, Codex, or Windsurf
```text
Read https://klipforge.dev/mcp and install KlipForge 2.0
```

### Option B — Terminal Installer (Auditable Scripts Included in [`install/`](./install/))

**macOS & Linux:**
```bash
curl -fsSL https://klipforge.dev/install.sh | bash
```

**Windows (PowerShell):**
```powershell
irm https://klipforge.dev/install.ps1 | iex
```

Verify your local setup:
```bash
klipforge doctor
```

### MCP Client Configuration (`claude_desktop_config.json` / `.cursor/mcp.json`)

Using the locally installed KlipForge engine:
```json
{
  "mcpServers": {
    "klipforge": {
      "command": "klipforge",
      "args": ["mcp"]
    }
  }
}
```

Or using this repository's Python MCP server package (`klipforge-mcp`):
```json
{
  "mcpServers": {
    "klipforge": {
      "command": "klipforge-mcp",
      "args": []
    }
  }
}
```

---

## 16 Included `/klipforge-*` Slash Skills

| Category | Slash Commands |
| :--- | :--- |
| **11 Studio Video Looks** | `/klipforge-monolith`, `/klipforge-spotlight`, `/klipforge-podcast`, `/klipforge-paper`, `/klipforge-pulse`, `/klipforge-editorial`, `/klipforge-cinema`, `/klipforge-vhs`, `/klipforge-minimal`, `/klipforge-kinetic`, `/klipforge-neon` |
| **TikTok Photo-Mode & IG Carousels** | `/klipforge-slideshow` (`slideshow_blueprints`, `check_slideshow`, `render_slideshow`, `clone_slideshow`, `publish_slideshow`) |
| **Growth & Repurposing Workflows** | `/klipforge-ugc`, `/klipforge-repurpose`, `/klipforge-story`, `/klipforge-clone` |

---

## Free Trial & Pricing

- **Free Trial (No account, no card):** Unlimited `720p` drafts + **3 full-resolution `1080p` exports** + free `ugc_wall` & `ugc_compare`
- **Lifetime Licence:** One-time payment starting at **$59 Early-Bird Batch #1** (2 computers, 14-day refund guarantee, portable key — no Google OAuth lock-in)
- **Agency / Studio:** **$149 one-time** (5 computers, commercial rights, 100 Viral AI-UGC Hooks CSV)

👉 Full before/after demo gallery & docs: **[https://klipforge.dev](https://klipforge.dev?utm_source=github&utm_medium=readme&utm_campaign=klipforge_mcp)**

---

## Support & Issues

Found a bug or want a new style/skill? Open an issue in this repository or email `hello@klipforge.dev`.
