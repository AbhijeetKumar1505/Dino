# draw.io demo

This folder holds the scripted MCP session behind the demo video in the main README, where Dino draws its own agent loop (Observe, Navigate, Act) in draw.io.

| File | What it does |
| --- | --- |
| `dino_mcp.py` | A minimal MCP client (Python standard library only). It starts `dino mcp`, performs the handshake, and calls Dino's tools, exactly as an agent harness does. |
| `drawio_demo.py` | The demo steps: insert shapes, type labels, connect them, close the loop, fit the view, add the title and apply a style. |
| `open-drawio.ps1` | Opens draw.io in a **throwaway Chrome profile** (no tabs, bookmarks or accounts), maximized on the primary monitor. |

## Run it

Requirements: Windows, Chrome, `dino` on PATH, Python 3, and a 1920x1080 primary monitor at 100% scale. The coordinates were planned against draw.io's layout as of December 2026.

```powershell
.\open-drawio.ps1
python .\drawio_demo.py            # or: python .\drawio_demo.py C:\path\to\dino.exe
```

Keep your hands off the mouse and keyboard while it runs. Physical input pauses Dino by design, and the script then stops.

## How it was recorded

The video in `assets/dino/` was captured with FFmpeg while `drawio_demo.py` ran:

```powershell
ffmpeg -f gdigrab -framerate 30 -offset_x 0 -offset_y 56 -video_size 1920x1024 -draw_mouse 1 -i desktop -c:v libx264 -crf 16 -pix_fmt yuv420p demo-raw.mp4
```

It was then encoded at 1280 px wide (MP4) and as a 900 px, 12 fps GIF for the README.

## Scripted vs agent-driven

The steps are fixed coordinates, planned by looking at Dino's own screenshots of the real draw.io screen. An LLM agent such as Claude Code does the same job dynamically: it calls `desktop_observe`, reads the screenshot, picks the next `desktop_act`, and repeats. This script exists so the demo can be reproduced.
