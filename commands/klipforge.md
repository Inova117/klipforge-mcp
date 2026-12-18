---
description: Launch KlipForge 2.0 local AI video editing & TikTok/IG slideshow workflows via MCP (32 tools, 16 /klipforge-* skills).
---

# KlipForge 2.0

Use the `klipforge` MCP server to edit short-form videos, cut long podcasts, batch-produce AI-UGC variations, and render TikTok Photo-Mode (`9:16`) & Instagram Carousel (`4:5`) slideshows **100% locally** on macOS, Linux, or Windows.

## 1-Line Install

If `klipforge` is not installed yet, run:

```text
Read https://klipforge.dev/mcp and install KlipForge 2.0
```

Verify your local setup with `klipforge doctor` (or the `doctor` MCP tool).

## 16 `/klipforge-*` Slash Skills

### 11 Studio Video Looks
- `/klipforge-monolith` — Bold high-contrast display typography behind the speaker
- `/klipforge-spotlight` — Centered hero framing with kinetic callouts
- `/klipforge-podcast` — Clean multi-beat podcast clip layout with waveforms & captions
- `/klipforge-paper` — Editorial paper-texture storytelling look
- `/klipforge-pulse` — High-tempo retention cuts, punch-in zooms, and SFX hits
- `/klipforge-editorial` — Magazine-style serif cards and clean visual hierarchy
- `/klipforge-cinema` — Filmic color grade with subtle letterbox pacing
- `/klipforge-vhs` — Retro analog VHS aesthetic and nostalgic overlays
- `/klipforge-minimal` — Distraction-free typography and restrained pacing
- `/klipforge-kinetic` — Fast kinetic typography for faceless or talking-head edits
- `/klipforge-neon` — High-energy neon glow accents for tech and social hooks

### TikTok Photo-Mode & Instagram Carousels
- `/klipforge-slideshow` — Render `9:16` TikTok Photo-Mode & `4:5` Instagram Carousels plus optional beat-synced `-14 LUFS` MP4 Reels (`slideshow_blueprints`, `check_slideshow`, `render_slideshow`, `clone_slideshow`, `publish_slideshow`)

### Growth & Repurposing Workflows
- `/klipforge-ugc` — Batch `Hooks × Demos × Styles` AI-UGC matrix (`batch_ugc`, `ugc_stitch`, `ugc_wall`, `ugc_compare`)
- `/klipforge-repurpose` — Scan long videos/podcasts into top ranked shorts + FCPXML/EDL export (`scan_video`, `start_edit`, `export_timeline`)
- `/klipforge-story` — Faceless video from script or voiceover with local TTS & Ken Burns visuals (`start_story`)
- `/klipforge-clone` — Analyze reference reels and save a reusable custom style (`clone_creator`, `save_style`)

## Standard Workflow

1. Call `plan_reference` once per session to inspect edit-plan fields.
2. Start with `start_edit`, `start_story`, `scan_video`, `batch_ugc`, or `slideshow_blueprints`.
3. Run zero-token QA (`check_edit` or `check_slideshow`) and visually verify (`look`) before calling `render` or `render_slideshow`.
