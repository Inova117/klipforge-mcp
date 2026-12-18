# Installing KlipForge 2.0 MCP Server (Agent Guide)

KlipForge 2.0 (`https://klipforge.dev`) is a 100% local AI video editing & TikTok Photo-Mode slideshow MCP server and CLI (32 MCP tools, 16 `/klipforge-*` slash skills) for macOS, Linux, and Windows.

## Step 1: Install KlipForge locally (user folder, no sudo)

- **macOS / Linux:**
```bash
curl -fsSL https://klipforge.dev/install.sh | bash
```

- **Windows (PowerShell):**
```powershell
irm https://klipforge.dev/install.ps1 | iex
```

## Step 2: Verify local installation

```bash
klipforge doctor
```

Confirm `ffmpeg`, `segmentation_model: true`, and `whisper: ok`.

## Step 3: Register MCP Server in Cline / Claude / Cursor

Add the following entry to your MCP settings JSON (`cline_mcp_settings.json`, `.cursor/mcp.json`, or `claude_desktop_config.json`):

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

Trial includes unlimited 720p drafts + 3 full 1080p renders with zero sign-up or credit card.
