# Dino architecture

This page explains how Dino is built, how AI agents and LLMs connect to it, and what travels over each channel. Claims point at the source files they come from.

## The idea in one paragraph

A language model can reason about a screen but has no eyes or hands. Dino supplies both. It **observes** (takes a screenshot plus exact monitor geometry), **navigates** (focuses windows, opens URLs, launches apps) and **acts** (moves the mouse, clicks, drags, scrolls and types), all through the operating system's own APIs. Something else does the thinking. That is either an **agent harness** such as Claude Code, which connects over MCP, or Dino's own optional model loop.

## Two ways to run it

| Mode | Command | Who decides what to do | Does Dino call an LLM? |
| --- | --- | --- | --- |
| **MCP server** | `dino mcp` | The harness's LLM (Claude, GPT and others) | **No**, by default. Routes are speech `disabled`, brain `disabled`, motor `direct`, verify `os` (`src/models/routing.rs`, `RoutingConfig::default`). |
| **Standalone agent** | `dino run` | Dino's own configured model | Yes, if you set an API key or a config file (Gemini Live, DeepSeek, OpenAI-compatible, Anthropic, Ollama and others). |

Most people use the first mode. Your coding agent stays the brain, and Dino is its eyes and hands.

## How an agent harness connects (MCP mode)

**MCP** (Model Context Protocol) is a standard way for an AI app to discover and call external tools. Dino is an MCP *server*, and the harness is the MCP *client*.

```mermaid
flowchart LR
    subgraph H["Agent harness (Claude Code, Codex, Cursor, OpenCode...)"]
        LLM["LLM"]
        C["MCP client"]
        LLM <--> C
    end
    C <-->|"stdin / stdout: newline-delimited JSON-RPC 2.0"| M["dino mcp (src/mcp.rs)"]
    M --> O["Control owner: one actor that owns all session state (src/control/owner.rs)"]
    O --> G["Safety gate and local review (gate.rs, owner/review.rs)"]
    O --> W["Work: capture, motor, verify (work.rs, motion.rs)"]
    W --> D["Desktop backend: win32, x11, wayland, macos (src/desktop/)"]
    D --> S[("Screen, mouse, keyboard")]
    O <--> U["HUD overlay: status, Stop, Confirm (src/overlay/)"]
    Y(("You")) -->|"physical mouse or keys = takeover"| D
    Y -->|"Stop / Confirm"| U
```

**The channel.**
- The harness starts `dino mcp` as a child process. They exchange one JSON-RPC 2.0 message per line over stdin and stdout. Only the transport writes to stdout, and logs go to stderr (`src/mcp.rs`).
- Supported protocol versions: `2024-11-05`, `2025-03-26` and `2025-06-18`. Anything else is answered with `2025-11-25`. The server reports itself as `dino` (`src/mcp.rs`, `initialize`).
- No network port is opened. The connection is a private pipe between the two processes.

**The tools** (`src/mcp.rs`, `tools/list`):

| Tool | What it does |
| --- | --- |
| `desktop_observe {monitor_id?, max_size?}` | Captures a monitor. Returns a **text block** of JSON metadata (envelope, monitor bounds, active window, pointer) and an **image block** (`image/png`, base64). The HUD is excluded from the screenshot. |
| `desktop_act {action \| update, envelope?}` | One action: `click`, `move`, `drag`, `scroll`, `text`, `key`, `wait`, `inspect`, or annotation shapes. Targets are `{point: {x, y}}` in 0 to 1 coordinates on the observed monitor, or `{query}`. Alternatively a `semantic_action` with intent `open_url`, `launch_app`, `focus_window` or `clipboard_paste`. |
| `overlay_annotate {shapes}` | Draws temporary click-through highlights. An empty list clears them. |
| `session_status`, `session_resume`, `session_stop` | Read the state, resume after a pause, or stop and release held keys and buttons. |

**One agent step**, from the LLM's point of view:

```mermaid
sequenceDiagram
    participant L as LLM
    participant H as Harness (MCP client)
    participant D as dino mcp
    participant S as Desktop
    H->>D: tools/call desktop_observe {monitor_id}
    D->>S: capture the monitor (HUD excluded)
    D-->>H: JSON metadata + PNG (base64)
    H->>L: screenshot and metadata go into the model's context
    L-->>H: decides: desktop_act {click at x, y}
    H->>D: tools/call desktop_act
    D->>D: gate: stale envelope? destructive wording? repeated?
    D->>S: move and click through OS input APIs
    D-->>H: result {status, verdict, timings}
    H->>L: result; the loop continues with a new observation
```

So the LLM "sees" the desktop only through the PNG its harness forwards, and it "acts" only through tool calls Dino validates. Dino never sends your screen anywhere by itself in this mode.

**`{query}` targets need a grounding model.** A *grounding* model turns a description such as "the Save button" into coordinates. With the default `direct` motor there is none, so a free-text `query` returns "Target not found", and agents should click by `point` (`src/models/motor/mod.rs`). A grounding model is used only if you configure `motor = openai-grounding` or `vla-msgpack`.

## Standalone mode (`dino run`)

Here Dino runs the whole loop itself:

```mermaid
flowchart LR
    Mic["Microphone (16 kHz)"] --> SP["Speech: STT or passthrough"]
    Txt["Typed command"] --> BR
    SP --> BR["Brain: LLM with desktop tools"]
    Cap["Screen capture"] --> BR
    BR -->|"tool calls"| Gate["Safety gate"]
    Gate --> MO["Motor: grounding, if configured"]
    MO --> IN["Mouse and keyboard"]
    IN --> VE["Verify: OS checks or verifier model"]
    VE -->|"result + new screenshot"| BR
    BR --> Spk["Spoken or typed reply"]
```

Each model *role* (speech, brain, motor, verify) is routed to a *profile* in a TOML file (see `deskdive.example.toml`). Keys come from the environment, or from `~/.config/deskdive/env`. With no config, `dino run` picks Gemini Live for voice or DeepSeek for text, whichever keys exist (`src/models/routing.rs`, `interactive`).

| Adapter | Role | Transport |
| --- | --- | --- |
| `gemini-live` | brain and speech | duplex WebSocket (`BidiGenerateContent`) |
| `deepseek-chat`, `openai-compat`, `cerebras`, `anthropic` | brain | HTTPS chat APIs |
| `ollama` | brain | local HTTP (`127.0.0.1:11434`) |
| `openai-responses` | brain | HTTPS Responses API |
| `openai-transcribe` | speech | HTTPS audio transcription |
| `openai-grounding` | motor | HTTP chat with a screenshot (for example the local `engine/grounder`) |
| `vla-msgpack` | motor | local WebSocket and msgpack to the Python Dexter worker (`engine/dexter`, port 8765) |
| `systemone`, `os_then_vlx`, `cloud-verify` | verify | HTTP (local VLX worker in `engine/vlx`) |
| `aggregate` | all roles | one gateway over HTTP or WebSocket |

The Python workers in `engine/` are optional and run as separate local services. The core binary needs neither Python nor Node.

## Inside the binary

- **Control owner (`src/control/owner.rs`).** A single async task that owns all session state. Everything else sends it messages. It waits on several inputs at once in a fixed priority order: deadlines, then physical input, then HUD clicks, then control messages (status, stop, resume), then running work, then new requests. That ordering is why Stop wins over a pending action.
- **States.** `Ready`, `Listening`, `Running`, `Paused`, `Editing`, `Reviewing` and `Terminated` (`src/control/mod.rs`).
- **Desktop backends (`src/desktop/`).** One `Driver` per OS, all speaking physical pixels:
  - **Windows:** GDI capture, `SendInput` and low-level input hooks, all in a per-monitor DPI context. That keeps mixed-scale monitor layouts pixel-exact.
  - **X11:** XInput2.
  - **Wayland:** capture only.
  - **macOS:** Quartz.
  - **Fake:** an in-memory backend used by tests.
- **HUD (`src/overlay/`).** A small always-on-top pill showing state, with Stop and Confirm. It runs on its own thread and is excluded from screenshots (on Windows through `WDA_EXCLUDEFROMCAPTURE`).
- **Threads.** A tokio runtime for the owner and the transport, a dedicated input-hook thread, an overlay thread, and blocking tasks for capture and PNG encoding.

## Safety model

| Guard | Behaviour | Where |
| --- | --- | --- |
| Physical takeover | While Dino is acting, any key press, click outside the HUD, scroll, or mouse movement beyond 6 px pauses it. Dino's own injected input is ignored. | `owner.rs` `input`, `control/mod.rs` |
| Double Escape | Two physical Escape presses within 400 ms terminate the session. | `owner.rs` |
| Stop button | Terminates and releases held keys and buttons. | `owner.rs` |
| Local review | Actions with risky wording (delete, remove, send, submit, pay, buy, checkout, publish, grant, revoke, permission, approve, allow and others), destructive key chords, or shell-like text wait for **your click on Confirm** in the HUD. The MCP caller can't confirm. It expires after 10 s. | `gate.rs`, `owner/review.rs` |
| Drift check | On Confirm, the screen is captured again and the action is cancelled if the screen changed. | `gate.rs`, `owner/review.rs` |
| Stale-action fencing | An `envelope` from an older observation or session generation is rejected. | `owner.rs`, `desktop/driver.rs` |
| HUD excluded from captures | The model never sees, or clicks, Dino's own controls. | `desktop/win32.rs`, `overlay/` |

## Known gaps (candidates for improvement)

These were found by reading the code, and the first one was also confirmed live:
1. **The session stays `running` after an MCP action**, so your next keystroke (even typing the next prompt) pauses it until `session_resume` (`owner.rs` `execute`, `owner/dialogue.rs` `finish_if_idle`).
2. **MCP calls skip the repeated-action guard.** MCP requests carry no `command_id` (`owner.rs` `submit`).
3. **Review results don't reach the MCP caller.** The caller gets `reviewing`, and the outcome after Confirm is not reported back. In `--headless` mode there is no Confirm button, so reviewed actions always expire.
4. **`session_resume` also lifts a user's Stop or double Escape** (`owner.rs` `resume`).
5. **The envelope is optional.** Without it, there is no stale-action fencing.
6. **Windows `caps()` is expensive** (it creates a probe window and installs hooks), and it runs on every submitted action.
7. **`{query}` targets fail without a grounding model**, which the default MCP setup doesn't have.

See [`DINO.md`](../../DINO.md) for how Dino differs from upstream DeskDive.
