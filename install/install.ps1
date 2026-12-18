# KlipForge 2.0 installer for Windows 10/11 (64-bit).   irm https://klipforge.dev/install.ps1 | iex
$ErrorActionPreference = "Stop"
$WheelUrl = if ($env:KLIPFORGE_WHEEL) { $env:KLIPFORGE_WHEEL } else { "https://klipforge.dev/dl/klipforge-latest-py3-none-any.whl" }
$Data = Join-Path $env:APPDATA "KlipForge"; $Bin = Join-Path $Data "bin"
New-Item -ItemType Directory -Force -Path $Bin | Out-Null

Write-Host "==> 1/5 uv (Python manager)"
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex" | Out-Null
  $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
Write-Host "==> 2/5 KlipForge"
uv tool install --force --python 3.11 "klipforge @ $WheelUrl" | Out-Null
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"

Write-Host "==> 3/5 ffmpeg"
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
$hasAss = $false
if ($ff) { $hasAss = (& $ff.Source -hide_banner -filters 2>$null | Select-String " ass ") -ne $null }
if (-not $hasAss) {
  $zip = Join-Path $env:TEMP "kf-ffmpeg.zip"
  Invoke-WebRequest "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $zip
  $tmp = Join-Path $env:TEMP "kf-ffmpeg"; Expand-Archive $zip -DestinationPath $tmp -Force
  Get-ChildItem $tmp -Recurse -Include ffmpeg.exe, ffprobe.exe | Copy-Item -Destination $Bin -Force
  Remove-Item $zip, $tmp -Recurse -Force
  Write-Host "    installed ffmpeg"
} else { Write-Host "    using $($ff.Source)" }

Write-Host "==> 4/5 speech model (one time, ~1.5 GB)"
try { & "$(uv tool dir)\klipforge\Scripts\python.exe" -c "from klipforge.transcribe import _load; _load('turbo')" | Out-Null } catch { Write-Host "    (will download on first edit)" }

Write-Host "==> 5/5 Connecting to your AI apps"
klipforge setup
Write-Host ""
Write-Host "Done. Start a NEW chat in Claude Code / Codex / Gemini CLI / Cursor / OpenCode (restart Claude Desktop) and say:"
Write-Host "  /klipforge-spotlight C:\Users\$env:USERNAME\Desktop\take1.mp4"
Write-Host "  /klipforge-story '3 mistakes killing your retention'"
Write-Host "Your first 3 renders are free. Lifetime: https://klipforge.dev/#pricing  (then: klipforge activate <key>)"
