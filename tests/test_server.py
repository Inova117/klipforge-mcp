"""End-to-end stdio tests for the klipforge-mcp server."""

from __future__ import annotations

import json
import os
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

EXPECTED_TOOLS = {
    "doctor",
    "list_styles",
    "plan_reference",
    "scan_video",
    "start_edit",
    "start_story",
    "get_project",
    "update_plan",
    "undo",
    "change_style",
    "fork_project",
    "check_edit",
    "look",
    "render",
    "render_cover",
    "export_timeline",
    "batch_ugc",
    "ugc_stitch",
    "ugc_wall",
    "ugc_compare",
    "list_projects",
    "probe_video",
    "clone_creator",
    "save_style",
    "slideshow_blueprints",
    "check_slideshow",
    "render_slideshow",
    "clone_slideshow",
    "publish_slideshow",
    "license_status",
    "activate_license",
    "deactivate_license",
}


@pytest.mark.asyncio
async def test_stdio_handshake_lists_all_32_tools_and_runs_native_tools() -> None:
    env = dict(os.environ)
    env["PATH"] = os.path.dirname(sys.executable) + os.pathsep + env.get("PATH", "")
    # Disable external engine bridge so native server diagnostics & schemas are tested deterministically
    env["KLIPFORGE_MCP_DISABLE_BRIDGE"] = "1"

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "klipforge_mcp"],
        env=env,
    )

    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            assert init.serverInfo.name == "klipforge"

            tools_result = await session.list_tools()
            tool_names = {tool.name for tool in tools_result.tools}
            assert len(tool_names) == 32
            assert tool_names == EXPECTED_TOOLS

            doctor_res = await session.call_tool("doctor", {})
            doctor_payload = json.loads(doctor_res.content[0].text)
            assert "platform" in doctor_payload
            assert "ffmpeg" in doctor_payload

            styles_res = await session.call_tool("list_styles", {})
            styles_payload = json.loads(styles_res.content[0].text)
            assert len(styles_payload["styles"]) >= 10

            plan_res = await session.call_tool("plan_reference", {})
            plan_payload = json.loads(plan_res.content[0].text)
            assert "9:16" in plan_payload["formats"]

            qa_res = await session.call_tool(
                "check_slideshow",
                {"slides": [{"text": "3 hooks that worked", "y": 0.9}]},
            )
            qa_payload = json.loads(qa_res.content[0].text)
            assert qa_payload["ok"] is False
            assert qa_payload["warnings"]

            probe_res = await session.call_tool("probe_video", {"video_path": "/nonexistent/clip.mp4"})
            probe_payload = json.loads(probe_res.content[0].text)
            assert "error" in probe_payload

            edit_res = await session.call_tool("start_edit", {"video_path": "/nonexistent/clip.mp4"})
            edit_payload = json.loads(edit_res.content[0].text)
            assert edit_payload["error"] == "klipforge_engine_not_installed"
            assert "install" in edit_payload
