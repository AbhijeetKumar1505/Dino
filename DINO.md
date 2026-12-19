# Dino

Dino is an open-source build of [DeskDive](https://github.com/lymvista/DeskDive), maintained by Abhijeet Kumar. It gives coding agents and agent harnesses (Claude Code, Codex, any MCP client) eyes and hands on a real desktop: they can see the screen, move between apps and windows, and use the mouse and keyboard. Start with the [README](README.md) and the [architecture guide](docs/dino/architecture.md).

Fixes meant for upstream DeskDive go through the separate fork [AbhijeetKumar1505/DeskDive](https://github.com/AbhijeetKumar1505/DeskDive).

## Why the name "Dino"

1. **It says what the tool does.** Dino stands for **D**esktop **I**nput, **N**avigation and **O**bservation, the three things it gives an agent:
   - **Input:** mouse and keyboard actions (`desktop_act`: click, type, drag, scroll, keys).
   - **Navigation:** getting around the desktop (`focus_window`, `open_url`, `launch_app`, moving across monitors).
   - **Observation:** seeing the screen (`desktop_observe`: screenshots with exact monitor geometry).

   Every agent loop on a desktop is observe, then navigate, then act, then observe again. The name is the loop, and the demo shows Dino drawing exactly that loop.
2. **It works well with voice.** It's two short syllables and hard to mishear. In its first voice session, dictation transcribed "DeskDive" as "desktop". "Dino" is far less likely to be confused with an ordinary word that is also the tool's own subject.
3. **It keeps the lineage visible.** It starts with the same "Di" sound as DeskDive, so the origin stays easy to recognize.
4. **It's a clean break in identity.** The licenses don't grant use of the DeskDive name (Apache-2.0, section 6), so a modified build should carry its own name.

And yes, it's also a dinosaur: sharp eyes, strong claws, and it doesn't stop until the job is done.

## Relationship to DeskDive

| Remote | Points to | Used for |
| --- | --- | --- |
| `origin` | `AbhijeetKumar1505/Dino` | Dino's own history and releases |
| `upstream` | `lymvista/DeskDive` | pulling new DeskDive releases and fixes |
| `contrib` | `AbhijeetKumar1505/DeskDive` (fork) | moving fixes to and from upstream contributions |

Dino is currently based on DeskDive v0.4.0. To pull upstream updates: run `git fetch upstream`, then `git merge upstream/main`. `.gitattributes` keeps Dino's `README.md` during merges, once a clone has run `git config merge.ours.driver true`. Keep customizations in new files or modules where possible, so upstream merges stay easy.

## Differences from upstream

- **Windows mixed-DPI pointer test.** Dino fixed moves, clicks, drags and scrolls landing off target on monitors that mix scale factors, and submitted the fix upstream as [lymvista/DeskDive#71](https://github.com/lymvista/DeskDive/pull/71). DeskDive v0.4.0 ships an equivalent fix of its own (pointer reads and `SendInput` both run inside the physical-pixel guard), so the pointer code now matches upstream. Dino keeps the hardware regression test `pointer_lands_and_reads_back_on_every_monitor` in `src/desktop/win32.rs`.
- **Named `dino`.** Since v0.2.0 the binary is `dino`, and the MCP server identifies itself as `dino`. `dino --version` prints Dino's release and the DeskDive version it is built on, for example `dino 0.2.1 (DeskDive 0.4.0)`. Help text, usage messages and `dino doctor` fixes name the `dino` command. `dino connect <host>` and `dino mcp --print-config` register the server under the name `dino`. Since v0.2.1, log lines from the `dino` binary are no longer filtered out, and errors start with `Dino:`.
- **Documentation and demo.** A new README, the architecture guide (`docs/dino/`), and the draw.io demo with its recording (`examples/drawio-demo/`, `assets/dino/`).
- **Dino's own project policies.** `.github/SECURITY.md`, `.github/CODE_OF_CONDUCT.md` and `.github/CONTRIBUTING.md` send security reports, conduct reports and contributions to this repository. GitHub reads `.github/` before the repository root, so upstream's root copies stay unchanged and upstream merges stay clean. The issue templates point to Dino's guides and ask for `dino --version` and `dino doctor --json`.

These deliberately keep the upstream `deskdive` name, so existing settings keep working and upstream merges stay easy:
- the library crate (`deskdive::` paths)
- environment variables (`DESKDIVE_*`)
- config files in `~/.config/deskdive/`
- the example config `deskdive.example.toml`
- the Linux KDE desktop entry `deskdive.desktop`

Upstream documentation in `docs/` (other than `docs/dino/`), `README.zh-CN.md` and the installer scripts in `scripts/` still describe DeskDive. The terminal console (`dino ui`), the tray tooltip and the setup screen titles still show the DeskDive name. The root `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` and `GOVERNANCE.md` are upstream's and describe DeskDive. Dino's versions of the first three are in `.github/`.

### Files Dino modified or added

As Apache-2.0 section 4(b) asks, these are the files changed from upstream DeskDive. The git history records each change.

- **Modified:** `Cargo.toml`, `src/lib.rs`, `src/main.rs`, `src/cli/mod.rs`, `src/connect/mod.rs`, `src/config/persist.rs`, `src/mcp.rs`, `src/doctor.rs`, `src/desktop/win32.rs` (adds the hardware test), `src/desktop/kwin.rs`, `src/desktop/wayland.rs`, `tests/cli_suite.rs`, `tests/config_v04_suite.rs`, `tests/contracts_suite.rs`, `tests/host_suite.rs`, `tests/native_linux_suite.rs`, `tests/routing_suite.rs` (these run the `dino` binary), `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/platform_field_report.yml`, `README.md`, `NOTICE`, `LICENSE-MIT` (added a copyright line)
- **Added:** `DINO.md`, `.gitattributes`, `.github/SECURITY.md`, `.github/CODE_OF_CONDUCT.md` (adapted from upstream's copy of the Contributor Covenant), `.github/CONTRIBUTING.md`, `docs/dino/`, `examples/drawio-demo/`, `assets/dino/`

## License

Dino inherits DeskDive's license, `MIT OR Apache-2.0` (see `LICENSE-MIT`, `LICENSE-APACHE`, `NOTICE` and `THIRD_PARTY_LICENSES`). Dino's changes are under the same terms. When redistributing Dino, keep the license and notice files and this list of changes.
