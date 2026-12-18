"""Local runtime bridge to the `klipforge mcp` executable plus native diagnostics."""

from __future__ import annotations

import asyncio
import json
import os
import platform
import shutil
import subprocess
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

INSTALL_MAC_LINUX = "curl -fsSL https://klipforge.dev/install.sh | bash"
INSTALL_WINDOWS = "irm https://klipforge.dev/install.ps1 | iex"
DOCS_URL = "https://klipforge.dev/mcp"

PUBLIC_STYLES: list[dict[str, Any]] = [
    {"name": "monolith", "category": "studio", "faceless_friendly": False, "summary": "Bold display typography behind the speaker with high-contrast framing."},
    {"name": "spotlight", "category": "studio", "faceless_friendly": True, "summary": "Centered hero framing with kinetic callouts and crisp captions."},
    {"name": "podcast", "category": "studio", "faceless_friendly": False, "summary": "Multi-beat podcast clip layout with captions and audio waveform."},
    {"name": "paper", "category": "studio", "faceless_friendly": True, "summary": "Editorial paper-texture storytelling look with structured cards."},
    {"name": "pulse", "category": "studio", "faceless_friendly": False, "summary": "Fast retention pacing with punch-in zooms and SFX accents."},
    {"name": "editorial", "category": "studio", "faceless_friendly": True, "summary": "Magazine-style typography and clean visual hierarchy."},
    {"name": "cinema", "category": "studio", "faceless_friendly": False, "summary": "Filmic color tone with restrained kinetic titles."},
    {"name": "vhs", "category": "studio", "faceless_friendly": True, "summary": "Retro analog VHS aesthetic and nostalgic visual framing."},
    {"name": "minimal", "category": "studio", "faceless_friendly": True, "summary": "Distraction-free clean typography and light motion."},
    {"name": "kinetic", "category": "studio", "faceless_friendly": True, "summary": "High-tempo kinetic typography built for faceless or talking-head stories."},
    {"name": "neon", "category": "studio", "faceless_friendly": True, "summary": "High-contrast dark aesthetic with glowing neon accents."},
]

PUBLIC_PLAN_REFERENCE: dict[str, Any] = {
    "formats": ["9:16", "4:5", "1:1", "16:9"],
    "top_level_fields": {
        "format": "Output aspect ratio ('9:16', '4:5', '1:1', '16:9').",
        "reframe": "Subject framing and crop configuration.",
        "behind": "Giant display words rendered behind the speaker via local segmentation.",
        "cards": "Timed on-screen info cards (10 built-in card types).",
        "broll": "Timed B-roll overlays (images or video clips).",
        "zooms": "Timed punch-in / smooth camera zoom keyframes.",
        "shakes": "Short impact camera shake cues.",
        "sfx": "Sound effect hits aligned to cuts and cards.",
        "music": "Background music bed level and ducking.",
        "progress_bar": "Optional top/bottom progress indicator.",
        "waveform": "Optional audio waveform overlay (popular in faceless & podcast clips).",
        "captions": "Word-level timed captions and highlight style.",
        "cuts": "Keep/cut timeline ranges (dead-air, filler, and retake removal).",
        "style": "Base built-in or saved creator style name.",
        "style_overrides": "Per-project visual/typography overrides.",
        "output_name": "Default output filename stem.",
        "notes": "Free-form production notes.",
    },
    "recommended_workflow": [
        "1. Call start_edit (or start_story / scan_video) to create a project and initial edit plan.",
        "2. Refine with update_plan or change_style (up to 20 undo steps via undo).",
        "3. Validate geometry and timing with check_edit and inspect frames with look.",
        "4. Export with render (MP4 + SRT, -14 LUFS) or export_timeline (FCPXML / EDL).",
    ],
    "docs_url": DOCS_URL,
}

PUBLIC_SLIDESHOW_BLUEPRINTS: dict[str, Any] = {
    "formats": {
        "tiktok_photo_mode": {"aspect": "9:16", "resolution": "1080x1920"},
        "instagram_carousel": {"aspect": "4:5", "resolution": "1080x1350"},
    },
    "text_styles": ["tiktok_outline", "tiktok_pill", "editorial_serif", "notes_card"],
    "safe_zones": {
        "vertical_text_y_range": [0.12, 0.76],
        "avoid_bottom_percent": 14,
        "avoid_right_edge_buttons": True,
    },
    "anti_ai_slop_principles": [
        "Avoid generic hook clichés ('stop scrolling', 'game changer', 'unlock', 'dive into').",
        "Keep slide 1 hook concrete, specific, and scannable.",
        "Run check_slideshow before render_slideshow to verify copy and UI safe zones.",
    ],
    "docs_url": DOCS_URL,
}


def find_klipforge_binary() -> str | None:
    """Locate a locally installed `klipforge` CLI executable if present."""
    if os.environ.get("KLIPFORGE_MCP_DISABLE_BRIDGE", "").lower() in {"1", "true", "yes"}:
        return None

    env_bin = os.environ.get("KLIPFORGE_BIN")
    if env_bin:
        candidate = Path(env_bin).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)

    which_path = shutil.which("klipforge")
    if which_path:
        return which_path

    home = Path.home()
    candidates = [
        home / ".local" / "bin" / "klipforge",
        home / ".local" / "bin" / "klipforge.exe",
        home / "Library" / "Application Support" / "KlipForge" / "bin" / "klipforge",
    ]
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(Path(local_app_data) / "klipforge" / "bin" / "klipforge.exe")

    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def _ffmpeg_has_libass(ffmpeg_path: str) -> bool:
    try:
        proc = subprocess.run(
            [ffmpeg_path, "-hide_banner", "-filters"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return " ass " in proc.stdout
    except OSError:
        return False
    except subprocess.TimeoutExpired:
        return False


def native_doctor() -> dict[str, Any]:
    """Run local environment diagnostics without requiring the rendering engine."""
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    klipforge_bin = find_klipforge_binary()

    report: dict[str, Any] = {
        "bridge_version": "2.0.0",
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": sys.version.split()[0],
        },
        "ffmpeg": {
            "available": ffmpeg_path is not None,
            "path": ffmpeg_path,
            "libass": _ffmpeg_has_libass(ffmpeg_path) if ffmpeg_path else False,
        },
        "ffprobe": {
            "available": ffprobe_path is not None,
            "path": ffprobe_path,
        },
        "klipforge_engine": {
            "installed": klipforge_bin is not None,
            "path": klipforge_bin,
        },
        "output_dir": os.environ.get("KLIPFORGE_OUTPUT") or str(Path.home() / "Videos" / "KlipForge"),
        "formats": ["9:16", "4:5", "1:1", "16:9"],
    }

    if klipforge_bin is None:
        report["status"] = "engine_not_installed"
        report["install"] = {
            "macos_linux": INSTALL_MAC_LINUX,
            "windows_powershell": INSTALL_WINDOWS,
            "docs": DOCS_URL,
        }
    else:
        report["status"] = "ready"

    return report


def _parse_fps(rate_str: str | None) -> float | None:
    if not rate_str or rate_str in {"0/0", "N/A"}:
        return None
    if "/" in rate_str:
        num_s, den_s = rate_str.split("/", 1)
        try:
            num, den = float(num_s), float(den_s)
            return round(num / den, 3) if den else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def native_probe_video(video_path: str) -> dict[str, Any]:
    """Inspect duration, dimensions, fps, rotation, and audio streams via local ffprobe."""
    path = Path(video_path).expanduser()
    if not path.is_file():
        return {"error": f"File not found: {video_path}"}

    ffprobe_path = shutil.which("ffprobe")
    if not ffprobe_path:
        return {
            "error": "ffprobe is not installed on PATH.",
            "install_docs": DOCS_URL,
        }

    try:
        proc = subprocess.run(
            [
                ffprobe_path,
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                str(path),
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"error": f"ffprobe timed out inspecting {video_path}"}
    except OSError as exc:
        return {"error": f"Failed to run ffprobe: {exc}"}

    if proc.returncode != 0:
        return {"error": f"ffprobe exited with code {proc.returncode}", "stderr": proc.stderr.strip()}

    try:
        raw = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"error": f"Invalid JSON from ffprobe: {exc}"}

    fmt = raw.get("format", {})
    streams = raw.get("streams", [])
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]

    video_info: dict[str, Any] = {}
    if video_streams:
        v = video_streams[0]
        rotation = 0
        if "tags" in v and "rotate" in v["tags"]:
            try:
                rotation = int(v["tags"]["rotate"])
            except ValueError:
                rotation = 0
        for side in v.get("side_data_list", []):
            if "rotation" in side:
                try:
                    rotation = int(side["rotation"])
                except ValueError:
                    pass
        video_info = {
            "codec": v.get("codec_name"),
            "width": v.get("width"),
            "height": v.get("height"),
            "fps": _parse_fps(v.get("avg_frame_rate") or v.get("r_frame_rate")),
            "rotation": rotation,
            "pix_fmt": v.get("pix_fmt"),
        }

    duration_raw = fmt.get("duration")
    try:
        duration = round(float(duration_raw), 3) if duration_raw is not None else None
    except ValueError:
        duration = None

    return {
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "format": fmt.get("format_name"),
        "duration_seconds": duration,
        "video": video_info,
        "audio_streams": [
            {
                "codec": a.get("codec_name"),
                "channels": a.get("channels"),
                "sample_rate": a.get("sample_rate"),
            }
            for a in audio_streams
        ],
    }


def engine_not_installed_response(tool_name: str) -> dict[str, Any]:
    """Return a clear actionable payload when a tool needs the local KlipForge engine."""
    return {
        "error": "klipforge_engine_not_installed",
        "tool": tool_name,
        "message": (
            f"The `{tool_name}` tool requires the local KlipForge 2.0 runtime (`klipforge`), "
            "which was not found on this machine. Install it locally (no sudo, 3 free 1080p renders) "
            "and retry."
        ),
        "install": {
            "macos_linux": INSTALL_MAC_LINUX,
            "windows_powershell": INSTALL_WINDOWS,
            "docs": DOCS_URL,
        },
    }


class LocalKlipForgeBridge:
    """Lazy async MCP stdio client forwarding tool calls to a local `klipforge mcp` process."""

    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self._stack: AsyncExitStack | None = None
        self._session: ClientSession | None = None
        self._binary: str | None = None

    async def _ensure_session(self) -> ClientSession | None:
        binary = find_klipforge_binary()
        if not binary:
            return None

        if self._session is not None and self._binary == binary:
            return self._session

        await self.close()

        stack = AsyncExitStack()
        try:
            params = StdioServerParameters(
                command=binary,
                args=["mcp"],
                env=dict(os.environ),
            )
            read_stream, write_stream = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
            await session.initialize()
        except Exception:
            await stack.aclose()
            raise

        self._stack = stack
        self._session = session
        self._binary = binary
        return session

    async def close(self) -> None:
        if self._stack is not None:
            try:
                await self._stack.aclose()
            except Exception:
                pass
        self._stack = None
        self._session = None
        self._binary = None

    async def forward(self, tool_name: str, arguments: dict[str, Any]) -> Any | None:
        """Forward a tool call to local `klipforge mcp` if installed, else return None."""
        clean_args = {k: v for k, v in arguments.items() if v is not None}

        async with self._lock:
            for attempt in range(2):
                session = await self._ensure_session()
                if session is None:
                    return None
                try:
                    result = await session.call_tool(tool_name, clean_args)
                    return list(result.content)
                except Exception:
                    await self.close()
                    if attempt == 1:
                        raise
        return None


bridge = LocalKlipForgeBridge()
