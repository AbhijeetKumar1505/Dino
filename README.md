# Dino

**Desktop Input, Navigation and Observation for AI agents.** Dino gives coding agents and agent harnesses (Claude Code, Codex, Cursor, OpenCode, or any MCP client) eyes and hands on a real desktop. They can see the screen, move between apps and windows, and use the mouse and keyboard, with you staying in control.

[![Dino draws its own agent loop in draw.io](assets/dino/dino-drawio-demo.gif)](assets/dino/dino-drawio-demo.mp4)

*Dino draws its own agent loop in draw.io: it inserts shapes, types labels, connects them, fits the view and styles the result. This is a real recording on Windows 11 ([MP4](assets/dino/dino-drawio-demo.mp4)), made by a short [scripted MCP session](examples/drawio-demo/) that sends Dino the same `desktop_observe` and `desktop_act` calls an agent makes. In normal use your agent's LLM decides each step from the screenshots.*

## Why Dino

- **Eyes:** `desktop_observe` returns a PNG screenshot of a monitor plus exact geometry (monitor bounds, active window, pointer). Dino's own HUD never appears in it.
- **Hands:** `desktop_act` moves, clicks, drags, scrolls, types and presses keys through the OS input APIs, accurate to the pixel even on multi-monitor setups that mix scale factors.
- **Navigation:** focus a window, open a URL or launch an app with one semantic action.
- **You stay in charge:**
  - Touching the mouse or keyboard pauses Dino instantly.
  - The HUD **Stop** button, or Escape pressed twice, stops it.
  - Risky actions (delete, send, pay, publish and similar) wait for *your* click on **Confirm**.
- **No LLM required by Dino itself.** In MCP mode your agent is the brain. Dino doesn't call any model or send your screen anywhere on its own.
- **One native binary** (Rust, about 18 MB on Windows), with no Python or Node needed at runtime.

## Quick start (Windows)

1. Download the latest `dino-v*-x86_64-pc-windows-msvc.zip` and its `SHA256SUMS` from [Releases](https://github.com/AbhijeetKumar1505/Dino/releases). Check the zip against the checksum file with `Get-FileHash -Algorithm SHA256 <zip>`.
2. Unzip `dino.exe` to a folder such as `%LOCALAPPDATA%\Dino\bin`, and add that folder to your PATH.
3. Check that your machine is ready:
   ```powershell
   dino --version
   dino doctor
   ```
   `doctor` checks screen capture, input injection, input monitoring and your monitors. Missing model keys are optional for MCP use.
4. Connect your agent (next section).

**Build from source** (any OS, Rust 1.89+). The binary is installed as `dino`:

```sh
cargo install --locked --git https://github.com/AbhijeetKumar1505/Dino
```

## Connect your agent (MCP)

`dino mcp` speaks MCP over stdin and stdout. Use the absolute path to `dino` (`dino mcp --print-config` prints it).

**Shortcut:** `dino connect claude-code` (or `codex`, `cursor`, `opencode`) adds a user-level `dino` entry that points at the `dino` you ran. It leaves an existing `dino` entry alone, and `dino disconnect <host>` removes only an entry that points at that binary. To set it up by hand instead:

- **Claude Code**, for all your projects:
  ```sh
  claude mcp add --scope user --transport stdio dino -- "C:\path\to\dino.exe" mcp
  ```
  Then run `/mcp` inside Claude Code to confirm it shows as connected.
- **Claude Code project file (`.mcp.json`) or Cursor (`.cursor/mcp.json`)**:
  ```json
  { "mcpServers": { "dino": { "command": "C:\\path\\to\\dino.exe", "args": ["mcp"] } } }
  ```
- **Codex (`~/.codex/config.toml`)**:
  ```toml
  [mcp_servers.dino]
  command = "C:\\path\\to\\dino.exe"
  args = ["mcp"]
  ```
- **OpenCode**: paste the `dino` block printed by `dino mcp --print-config`.

Keep the HUD on (don't pass `--headless`) when you use Dino day to day. The HUD holds the Stop and Confirm buttons.

### Tools

| Tool | Purpose |
| --- | --- |
| `desktop_observe` | Screenshot one monitor (`monitor_id`, optional `max_size`). Returns JSON metadata and a PNG. |
| `desktop_act` | One action: `click`, `move`, `drag`, `scroll`, `text`, `key`, `wait`, `inspect`, or a `semantic_action` (`open_url`, `launch_app`, `focus_window`, `clipboard_paste`). Points are 0 to 1 on the observed monitor. Pass the latest `envelope` to reject stale actions. |
| `overlay_annotate` | Draw temporary highlights (`circle`, `box`, `arrow`, `label`). An empty list clears them. |
| `session_status` / `session_resume` / `session_stop` | Read the state, resume after a pause, or stop and release held input. |

### Tips for agents (and for prompting them)

- **Always pass `monitor_id`.** Without it, `desktop_observe` captures every monitor at once.
- **Observe, act once, then observe again to verify.** Click verdicts are often `uncertain`, so the next screenshot is the ground truth.
- **Pauses are expected.** While Dino is active, any physical input pauses it. That includes the user typing the next prompt or pressing Space to dictate. At the start of a new instruction, call `session_status` and `session_resume` once if paused. If it pauses *in the middle* of a task, the user took over, so stop and report.
- **Click by `point`.** Free-text `{query}` targets need a grounding model, and the default MCP setup has none.
- **Voice:** Claude Code's `/voice` dictation works well with Dino. Space only reaches the terminal while it has focus, so end each task with `desktop_act` → `semantic_action {intent: "focus_window", target: "<terminal window title>"}`.

## How it works

```mermaid
flowchart LR
    A["Agent harness + LLM"] <-->|"stdio JSON-RPC (MCP)"| M["dino mcp"]
    M --> O["Control owner (single actor)"]
    O --> G["Safety gate + local Confirm"]
    O --> D["Desktop backend: capture + input"]
    D --> S[("Screen, mouse, keyboard")]
    U(("You")) -->|"takeover / Stop / Confirm"| O
```

The harness's LLM looks at Dino's screenshots and decides which tool to call next. Dino validates and performs each action through the OS. Dino can also run as a standalone voice and vision agent with its own models (`dino run`, which needs an API key or a config file). **Read the full [architecture guide](docs/dino/architecture.md)** for the channels, the model adapters, the safety model and known gaps.

## Platform status

| Platform | Status in Dino |
| --- | --- |
| Windows 10/11 x64 | **Tested** (Windows 11, three monitors at 100%, 100% and 125%). Release binaries are published. |
| Linux X11, Wayland (capture only), macOS | Inherited from DeskDive and builds from source. Not yet tested in Dino. |

## What Dino changes from DeskDive

Dino is built on [DeskDive](https://github.com/lymvista/DeskDive) v0.4.0 by the DeskDive contributors, and keeps its history and license. On top of it, Dino:
- **Fixed Windows pointer accuracy on mixed-DPI layouts first.** Clicks used to land up to 269 px off, sometimes on the wrong monitor. The fix was submitted upstream as [lymvista/DeskDive#71](https://github.com/lymvista/DeskDive/pull/71). DeskDive v0.4.0 now ships an equivalent fix, and Dino keeps a hardware test for it.
- **Ships as `dino`.** The binary and the MCP server are named `dino`, and `dino --version` shows both versions, for example `dino 0.2.1 (DeskDive 0.4.0)`.
- **Adds** this documentation, the architecture guide and the reproducible draw.io demo.

Details are in [`DINO.md`](DINO.md). Upstream DeskDive documentation, including translations, is kept in `docs/` and `README.zh-CN.md` for reference. It describes DeskDive, so substitute `dino` for `deskdive` in its commands.

## Contributing

Issues and pull requests are welcome: see the [contributing guide](.github/CONTRIBUTING.md). Report security issues privately, as the [security policy](.github/SECURITY.md) describes. Please run the checks before submitting:

```sh
cargo fmt --all --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
```

On a multi-monitor Windows machine, also run the hardware pointer test, which moves your real cursor: `cargo test --locked pointer_lands_and_reads_back -- --ignored`. If a fix would help DeskDive too, consider sending it upstream as well.

## License

Dual-licensed under **MIT OR Apache-2.0**, the same as DeskDive. See [`LICENSE-MIT`](LICENSE-MIT), [`LICENSE-APACHE`](LICENSE-APACHE) and [`NOTICE`](NOTICE) (which includes third-party credits). "DeskDive" is the name of the upstream project, and Dino is not affiliated with or endorsed by it.
