"""FastMCP server exposing KlipForge 2.0's 32 local video & slideshow tools."""

from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from klipforge_mcp.bridge import (
    PUBLIC_PLAN_REFERENCE,
    PUBLIC_SLIDESHOW_BLUEPRINTS,
    PUBLIC_STYLES,
    bridge,
    engine_not_installed_response,
    native_doctor,
    native_probe_video,
)

mcp = FastMCP(
    "klipforge",
    instructions=(
        "KlipForge 2.0 local AI short-form video editing and TikTok/Instagram slideshow MCP server. "
        "Call `plan_reference` once per session before editing plans, run `check_edit` or `check_slideshow` "
        "before rendering, and run `doctor` to inspect local dependencies."
    ),
)


def _json(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


async def _call_or_fallback(
    tool_name: str,
    arguments: dict[str, Any],
    fallback: Any = None,
) -> Any:
    forwarded = await bridge.forward(tool_name, arguments)
    if forwarded is not None:
        return forwarded
    if callable(fallback):
        return _json(fallback())
    return _json(engine_not_installed_response(tool_name))


def _native_check_slideshow(
    slides: list[dict[str, Any]],
    format: str | None = None,
    strict_anti_slop: bool | None = None,
) -> dict[str, Any]:
    warnings: list[str] = []
    if not slides:
        warnings.append("Slideshow has no slides.")
    for idx, slide in enumerate(slides, start=1):
        text = str(slide.get("text") or "").strip()
        if not text:
            warnings.append(f"Slide {idx}: missing primary `text`.")
        y = slide.get("y")
        if isinstance(y, (int, float)) and not (0.12 <= float(y) <= 0.76):
            warnings.append(
                f"Slide {idx}: y={y} is outside the safe vertical zone [0.12, 0.76] (TikTok/Reels UI overlap risk)."
            )
    return {
        "ok": len(warnings) == 0,
        "format": format or "9:16",
        "strict_anti_slop": True if strict_anti_slop is None else strict_anti_slop,
        "slide_count": len(slides),
        "warnings": warnings,
        "mode": "bridge_basic_qa",
        "note": "Install the local KlipForge engine for full geometric & 42-phrase Anti-AI-Slop QA.",
    }


@mcp.tool()
async def doctor() -> Any:
    """Check this computer can edit: ffmpeg, models, fonts, TTS voices, formats, output folder, and licence."""
    return await _call_or_fallback("doctor", {}, fallback=native_doctor)


@mcp.tool()
async def list_styles() -> Any:
    """List built-in studio looks plus saved/cloned styles, with layout and faceless capability."""
    return await _call_or_fallback(
        "list_styles",
        {},
        fallback=lambda: {
            "styles": PUBLIC_STYLES,
            "mode": "bridge_catalog",
            "note": "Install local `klipforge` to include user-saved and cloned styles.",
        },
    )


@mcp.tool()
async def plan_reference() -> Any:
    """Reference for KlipForge 2.0 edit plan fields (formats, cards, big words, zooms, sound, waveform, cuts). Read once per session."""
    return await _call_or_fallback(
        "plan_reference",
        {},
        fallback=lambda: PUBLIC_PLAN_REFERENCE,
    )


@mcp.tool()
async def scan_video(
    video_path: str,
    target_seconds: float | None = None,
    language: str | None = None,
) -> Any:
    """Scan a long video or podcast into natural, sentence-aligned candidate short blocks ranked by hook strength and pace."""
    return await _call_or_fallback(
        "scan_video",
        {"video_path": video_path, "target_seconds": target_seconds, "language": language},
    )


@mcp.tool()
async def start_edit(
    video_path: str,
    style: str | None = None,
    format: str | None = None,
    start: float | None = None,
    end: float | None = None,
    language: str | None = None,
    cut_pauses: bool | None = None,
    max_pause: float | None = None,
    remove_fillers: bool | None = None,
    remove_retakes: bool | None = None,
) -> Any:
    """Start editing a video clip: detects rotation, transcribes locally, cuts dead air/fillers/retakes, and builds an initial edit plan."""
    return await _call_or_fallback(
        "start_edit",
        {
            "video_path": video_path,
            "style": style,
            "format": format,
            "start": start,
            "end": end,
            "language": language,
            "cut_pauses": cut_pauses,
            "max_pause": max_pause,
            "remove_fillers": remove_fillers,
            "remove_retakes": remove_retakes,
        },
    )


@mcp.tool()
async def start_story(
    script: str | None = None,
    audio_path: str | None = None,
    images: list[str] | None = None,
    style: str | None = None,
    format: str | None = None,
    language: str | None = None,
    voice: str | None = None,
    speed: float | None = None,
    waveform: bool | None = None,
) -> Any:
    """Create a faceless video from a written script (local TTS) or voiceover audio with optional Ken Burns visuals and waveform."""
    return await _call_or_fallback(
        "start_story",
        {
            "script": script,
            "audio_path": audio_path,
            "images": images,
            "style": style,
            "format": format,
            "language": language,
            "voice": voice,
            "speed": speed,
            "waveform": waveform,
        },
    )


@mcp.tool()
async def get_project(
    project_id: str,
    include_transcript: bool | None = None,
) -> Any:
    """Return the current edit plan, format, undo depth, and optional output transcript of a project."""
    return await _call_or_fallback(
        "get_project",
        {"project_id": project_id, "include_transcript": include_transcript},
    )


@mcp.tool()
async def update_plan(
    project_id: str,
    changes: dict[str, Any],
) -> Any:
    """Update a project's edit plan (saves an undo step). Top-level lists replace and dicts merge."""
    return await _call_or_fallback(
        "update_plan",
        {"project_id": project_id, "changes": changes},
    )


@mcp.tool()
async def undo(project_id: str) -> Any:
    """Undo the last `update_plan` or `change_style` operation on a project (up to 20 steps)."""
    return await _call_or_fallback("undo", {"project_id": project_id})


@mcp.tool()
async def change_style(
    project_id: str,
    style: str,
    keep_cards: bool | None = None,
) -> Any:
    """Switch a project to another look and rebuild its automatic styling layers."""
    return await _call_or_fallback(
        "change_style",
        {"project_id": project_id, "style": style, "keep_cards": keep_cards},
    )


@mcp.tool()
async def fork_project(
    project_id: str,
    format: str | None = None,
    style: str | None = None,
) -> Any:
    """Clone a project (keeping cuts, transcript fixes, cards, and B-roll) into another aspect ratio or look."""
    return await _call_or_fallback(
        "fork_project",
        {"project_id": project_id, "format": format, "style": style},
    )


@mcp.tool()
async def check_edit(project_id: str) -> Any:
    """Zero-token geometric and timing QA: checks face/card collisions, UI safe zones, hook timing, and pacing."""
    return await _call_or_fallback("check_edit", {"project_id": project_id})


@mcp.tool()
async def look(
    project_id: str,
    times: list[float] | None = None,
) -> Any:
    """Render up to 9 moments of the current edit into one contact sheet image plus automatic QA hints."""
    return await _call_or_fallback("look", {"project_id": project_id, "times": times})


@mcp.tool()
async def render(
    project_id: str,
    quality: str | None = None,
    name: str | None = None,
) -> Any:
    """Render the finished MP4 (+ .srt) in the project's format (-14 LUFS). Quality: 'final' or 'draft'."""
    return await _call_or_fallback(
        "render",
        {"project_id": project_id, "quality": quality, "name": name},
    )


@mcp.tool()
async def render_cover(
    project_id: str,
    time: float | None = None,
    title: str | None = None,
) -> Any:
    """Render a full-resolution cover/thumbnail PNG from one moment of the edit with an optional punchy title."""
    return await _call_or_fallback(
        "render_cover",
        {"project_id": project_id, "time": time, "title": title},
    )


@mcp.tool()
async def export_timeline(
    project_id: str,
    out_dir: str | None = None,
) -> Any:
    """Export an editable NLE timeline bundle (.fcpxml, .edl, .srt, .plan.json) with frame-accurate cuts and markers."""
    return await _call_or_fallback(
        "export_timeline",
        {"project_id": project_id, "out_dir": out_dir},
    )


@mcp.tool()
async def batch_ugc(
    hooks: list[Any],
    demos: list[str] | None = None,
    styles: list[str] | None = None,
    mode: str | None = None,
    broll_mode: str | None = None,
    hook_hold_s: float | None = None,
    hook_bw_until: float | None = None,
    alternate_bw: bool | None = None,
    cta_card: dict[str, Any] | None = None,
    format: str | None = None,
    language: str | None = None,
    quality: str | None = None,
    campaign: str | None = None,
) -> Any:
    """Batch-produce an H x D x S matrix of AI-UGC & short-form ad creatives locally."""
    return await _call_or_fallback(
        "batch_ugc",
        {
            "hooks": hooks,
            "demos": demos,
            "styles": styles,
            "mode": mode,
            "broll_mode": broll_mode,
            "hook_hold_s": hook_hold_s,
            "hook_bw_until": hook_bw_until,
            "alternate_bw": alternate_bw,
            "cta_card": cta_card,
            "format": format,
            "language": language,
            "quality": quality,
            "campaign": campaign,
        },
    )


@mcp.tool()
async def ugc_stitch(
    chunks: list[str],
    audio_path: str | None = None,
    out_path: str | None = None,
) -> Any:
    """Join multi-chunk talking-head generations into one 30 fps A-roll video with seam timestamps and punch-in zoom hints."""
    return await _call_or_fallback(
        "ugc_stitch",
        {"chunks": chunks, "audio_path": audio_path, "out_path": out_path},
    )


@mcp.tool()
async def ugc_wall(
    videos: list[str],
    cols: int | None = None,
    duration: float | None = None,
    format: str | None = None,
    name: str | None = None,
) -> Any:
    """Render a synchronized N-up mosaic video wall (e.g. 2x2 or 3x3) from rendered variants."""
    return await _call_or_fallback(
        "ugc_wall",
        {
            "videos": videos,
            "cols": cols,
            "duration": duration,
            "format": format,
            "name": name,
        },
    )


@mcp.tool()
async def ugc_compare(
    raw_video: str,
    edited_video: str,
    layout: str | None = None,
    left_label: str | None = None,
    right_label: str | None = None,
    duration: float | None = None,
    name: str | None = None,
) -> Any:
    """Render a synchronized side-by-side (hstack) or top-bottom (vstack) before-vs-after comparison video."""
    return await _call_or_fallback(
        "ugc_compare",
        {
            "raw_video": raw_video,
            "edited_video": edited_video,
            "layout": layout,
            "left_label": left_label,
            "right_label": right_label,
            "duration": duration,
            "name": name,
        },
    )


@mcp.tool()
async def list_projects(limit: int | None = None) -> Any:
    """List recent KlipForge projects (id, source clip, kind, style, format, last render)."""
    return await _call_or_fallback("list_projects", {"limit": limit})


@mcp.tool()
async def probe_video(video_path: str) -> Any:
    """Inspect duration, dimensions, fps, rotation, and audio streams of a local media file."""
    return await _call_or_fallback(
        "probe_video",
        {"video_path": video_path},
        fallback=lambda: native_probe_video(video_path),
    )


@mcp.tool()
async def clone_creator(
    sources: list[str],
    name: str,
    max_reels: int | None = None,
) -> Any:
    """Analyze reference reels or local clips to measure cut rhythm, pacing, and colour, returning contact sheets."""
    return await _call_or_fallback(
        "clone_creator",
        {"sources": sources, "name": name, "max_reels": max_reels},
    )


@mcp.tool()
async def save_style(
    name: str,
    base: str,
    overrides: dict[str, Any],
    notes: str | None = None,
) -> Any:
    """Save a reusable named style layered on top of any built-in KlipForge look."""
    return await _call_or_fallback(
        "save_style",
        {"name": name, "base": base, "overrides": overrides, "notes": notes},
    )


@mcp.tool()
async def slideshow_blueprints(niche: str | None = None) -> Any:
    """List TikTok Photo-Mode & Instagram Carousel slideshow blueprints, text styles, aura palettes, and Anti-AI-Slop rules."""
    return await _call_or_fallback(
        "slideshow_blueprints",
        {"niche": niche},
        fallback=lambda: {
            **PUBLIC_SLIDESHOW_BLUEPRINTS,
            "niche": niche,
            "mode": "bridge_reference",
        },
    )


@mcp.tool()
async def check_slideshow(
    slides: list[dict[str, Any]],
    format: str | None = None,
    strict_anti_slop: bool | None = None,
) -> Any:
    """Zero-token copy & geometric QA for TikTok/IG slideshows: checks clichés, hook length, and UI safe zones."""
    return await _call_or_fallback(
        "check_slideshow",
        {"slides": slides, "format": format, "strict_anti_slop": strict_anti_slop},
        fallback=lambda: _native_check_slideshow(slides, format=format, strict_anti_slop=strict_anti_slop),
    )


@mcp.tool()
async def render_slideshow(
    slides: list[dict[str, Any]],
    name: str | None = None,
    format: str | None = None,
    also_4x5: bool | None = None,
    also_video: bool | None = None,
    text_style: str | None = None,
    aura: str | None = None,
    seconds_per_slide: float | None = None,
    music_bed: str | None = None,
    app_badge: dict[str, Any] | None = None,
    quality: str | None = None,
    strict_anti_slop: bool | None = None,
) -> Any:
    """Render a TikTok Photo-Mode (9:16) & Instagram Carousel (4:5) slideshow pack plus optional beat-synced MP4 Reel."""
    return await _call_or_fallback(
        "render_slideshow",
        {
            "slides": slides,
            "name": name,
            "format": format,
            "also_4x5": also_4x5,
            "also_video": also_video,
            "text_style": text_style,
            "aura": aura,
            "seconds_per_slide": seconds_per_slide,
            "music_bed": music_bed,
            "app_badge": app_badge,
            "quality": quality,
            "strict_anti_slop": strict_anti_slop,
        },
    )


@mcp.tool()
async def clone_slideshow(
    sources: list[str],
    name: str | None = None,
) -> Any:
    """Analyze reference slideshow screenshots to measure brightness, warmth, contrast, and recommended text_style/aura."""
    return await _call_or_fallback(
        "clone_slideshow",
        {"sources": sources, "name": name},
    )


@mcp.tool()
async def publish_slideshow(
    slide_paths: list[str],
    caption: str,
    account_ids: list[str],
    tiktok_title: str | None = None,
    first_comment: str | None = None,
    scheduled_at: str | None = None,
) -> Any:
    """Optional BYO connector to upload and publish/schedule rendered slide JPGs via AdaptlyPost."""
    return await _call_or_fallback(
        "publish_slideshow",
        {
            "slide_paths": slide_paths,
            "caption": caption,
            "account_ids": account_ids,
            "tiktok_title": tiktok_title,
            "first_comment": first_comment,
            "scheduled_at": scheduled_at,
        },
    )


@mcp.tool()
async def license_status() -> Any:
    """Check KlipForge licence and free trial status (3 free 1080p renders, then Lifetime)."""
    return await _call_or_fallback("license_status", {})


@mcp.tool()
async def activate_license(key: str) -> Any:
    """Activate KlipForge Lifetime with a licence key."""
    return await _call_or_fallback("activate_license", {"key": key})


@mcp.tool()
async def deactivate_license() -> Any:
    """Deactivate this computer's licence slot to transfer KlipForge to another machine."""
    return await _call_or_fallback("deactivate_license", {})


def main() -> None:
    """Entry point for the `klipforge-mcp` stdio MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
