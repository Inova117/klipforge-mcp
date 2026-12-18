#!/usr/bin/env bash
# KlipForge 2.0 installer for macOS and Linux.
#   curl -fsSL https://klipforge.dev/install.sh | bash
# Installs into your user folder (no sudo): uv, KlipForge 2.0, an ffmpeg with libass if yours lacks it,
# the speech model, and connects KlipForge to Claude Code, Claude Desktop, Codex, OpenCode, Gemini CLI, Cursor, Antigravity and Windsurf.
set -euo pipefail
WHEEL_URL="${KLIPFORGE_WHEEL:-https://klipforge.dev/dl/klipforge-latest-py3-none-any.whl}"
PY="${KLIPFORGE_PYTHON:-3.11}"

if [ "$(id -u)" = "0" ]; then echo "Run as your normal user, not root." >&2; exit 1; fi
OS="$(uname -s)"; ARCH="$(uname -m)"
case "$OS" in Darwin) DATA="$HOME/Library/Application Support/KlipForge";; Linux) DATA="${XDG_DATA_HOME:-$HOME/.local/share}/klipforge";; *) echo "Unsupported OS: $OS (use install.ps1 on Windows)" >&2; exit 1;; esac
mkdir -p "$DATA/bin"

echo "==> 1/5 uv (Python manager)"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi

echo "==> 2/5 KlipForge"
uv tool install --force --python "$PY" "klipforge @ $WHEEL_URL" >/dev/null
export PATH="$HOME/.local/bin:$PATH"

echo "==> 3/5 ffmpeg"
has_ass() { "$1" -hide_banner -filters 2>/dev/null | grep -q " ass "; }
FF="$(command -v ffmpeg || true)"
if [ -n "$FF" ] && has_ass "$FF"; then
  echo "    using $FF"
else
  TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
  if [ "$OS" = "Darwin" ]; then
    if command -v brew >/dev/null 2>&1; then brew install ffmpeg >/dev/null
    else
      for b in ffmpeg ffprobe; do curl -fsSL "https://evermeet.cx/ffmpeg/getrelease/$b/zip" -o "$TMP/$b.zip"; unzip -oq "$TMP/$b.zip" -d "$DATA/bin"; done
      xattr -dr com.apple.quarantine "$DATA/bin" 2>/dev/null || true
    fi
  else
    case "$ARCH" in x86_64) A=amd64;; aarch64|arm64) A=arm64;; *) A=amd64;; esac
    curl -fsSL "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-$A-static.tar.xz" -o "$TMP/ff.tar.xz"
    tar -xf "$TMP/ff.tar.xz" -C "$TMP"; cp "$TMP"/ffmpeg-*-static/ffmpeg "$TMP"/ffmpeg-*-static/ffprobe "$DATA/bin/"
  fi
  echo "    installed ffmpeg"
fi

echo "==> 4/5 speech model (one time, ~1.5 GB)"
klipforge doctor >/dev/null 2>&1 || true
"$(uv tool dir)/klipforge/bin/python" -c "from klipforge.transcribe import _load; _load('turbo')" >/dev/null 2>&1 || echo "    (will download on first edit)"

echo "==> 5/5 Connecting to your AI apps"
klipforge setup

echo ""
echo "Done. KlipForge 2.0 is installed. Start a NEW chat in Claude Code / Codex / Gemini CLI / Cursor / OpenCode (restart Claude Desktop) and say:"
echo "  /klipforge-spotlight ~/Desktop/take1.mov"
echo "  /klipforge-story \"3 mistakes killing your retention\""
echo "Optional offline neural voiceovers for Faceless Story mode: klipforge install-voice"
echo "Your first 3 renders are free. Lifetime licence: https://klipforge.dev/#pricing  (then: klipforge activate <key>)"
