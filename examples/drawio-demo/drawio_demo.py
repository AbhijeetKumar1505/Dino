"""Dino draws its own agent loop in draw.io: the demo in the README.

This is a scripted MCP session. It sends Dino the same tool calls an agent
harness such as Claude Code makes (`desktop_observe`, then `desktop_act`
moves, clicks, drags, typing and keys) over stdio JSON-RPC. The steps were
planned by observing the real draw.io screen through Dino. In normal use an
LLM agent decides these steps itself from each screenshot.

Requirements: Windows, the `dino` binary, Chrome, and a 1920x1080 primary
monitor at 100% scale. The coordinates match draw.io's layout as of
2026-12-17. Run `open-drawio.ps1` first, then:

    python drawio_demo.py [path-to-dino.exe]

Don't touch the mouse or keyboard while it runs: physical input pauses Dino by
design, and the script then stops.
"""
import sys
import time

from dino_mcp import Dino, pause

MONITOR = r"\\.\DISPLAY6"  # the primary monitor on the recording machine
W, H = 1600, 900  # screenshot space the coordinates below were planned in

# draw.io targets, in screenshot pixels
ROUNDED_RECT = (74, 296)   # General shapes: rounded rectangle
TEXT_SHAPE = (110, 296)    # General shapes: text
EMPTY = (560, 760)         # empty canvas, used to finish editing
OBSERVE = (768, 492)       # where draw.io inserts the first shape
NAVIGATE = (968, 492)      # the clone to the right of Observe
ACT = (968, 642)           # the clone below Navigate
QUICK_STYLE_GREEN = (1492, 222)
PAGE_VIEW_TOGGLE = (1564, 384)  # right panel, shown when nothing is selected
EMPTY_AFTER_FIT = (300, 830)


def at(point):
    return point[0] / W, point[1] / H


def run(dino, step_pause=0.7):
    dino.observe(MONITOR, max_size=(W, H))
    if dino.status().get("state") == "paused":
        dino.resume()

    # 1. Observe: insert a rounded rectangle and label it.
    dino.click(*at(ROUNDED_RECT)); pause(step_pause)
    dino.type("Observe"); pause(step_pause)
    dino.click(*at(EMPTY)); pause(step_pause)

    # 2. Navigate: hover Observe, click its right arrow to clone and connect.
    dino.move(*at(OBSERVE)); pause(step_pause)
    dino.click(*at((OBSERVE[0] + 68, OBSERVE[1]))); pause(step_pause)
    dino.type("Navigate"); pause(step_pause)
    dino.click(*at(EMPTY)); pause(step_pause)

    # 3. Act: hover Navigate, click its bottom arrow.
    dino.move(*at(NAVIGATE)); pause(step_pause)
    dino.click(*at((NAVIGATE[0], NAVIGATE[1] + 43))); pause(step_pause)
    dino.type("Act"); pause(step_pause)
    dino.click(*at(EMPTY)); pause(step_pause)

    # 4. Close the loop: drag from Act's left arrow onto Observe.
    dino.move(*at(ACT)); pause(step_pause)
    dino.drag(*at((ACT[0] - 68, ACT[1])), *at((OBSERVE[0], OBSERVE[1] + 8))); pause(step_pause)
    dino.click(*at(EMPTY)); pause(step_pause)

    # 5. Turn off page view, so Fit frames the diagram rather than the A4 page.
    dino.click(*at(PAGE_VIEW_TOGGLE)); pause(step_pause)
    dino.click(*at(EMPTY)); pause(step_pause)  # give keyboard focus back to the canvas
    dino.key("Ctrl", "Shift", "h"); pause(step_pause * 1.5)

    # 6. Put "Dino" in the middle of the loop.
    dino.click(*at(TEXT_SHAPE)); pause(step_pause)
    dino.type("Dino"); pause(step_pause)
    dino.click(*at(EMPTY_AFTER_FIT)); pause(step_pause)

    # 7. Select everything and apply a quick style.
    dino.key("Ctrl", "a"); pause(step_pause)
    dino.click(*at(QUICK_STYLE_GREEN)); pause(step_pause)
    dino.click(*at(EMPTY_AFTER_FIT)); pause(step_pause)


if __name__ == "__main__":
    exe = sys.argv[1] if len(sys.argv) > 1 else "dino"
    dino = Dino(exe=exe)
    print("connected to", dino.server)
    started = time.time()
    try:
        run(dino)
    finally:
        dino.close()
    print(f"done in {time.time() - started:.1f} s")
