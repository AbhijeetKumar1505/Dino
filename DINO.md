# Dino

Dino is Abhijeet Kumar's customized build of [DeskDive](https://github.com/lymvista/DeskDive). It gives coding agents and agent harnesses (Claude Code, Codex, any MCP client) eyes and hands on a real desktop: they can see the screen, move between apps and windows, and use the mouse and keyboard.

This repository is for personal customization. Upstream contributions go through the separate fork [AbhijeetKumar1505/DeskDive](https://github.com/AbhijeetKumar1505/DeskDive) instead.

## Why the name "Dino"

1. **It says what the tool does.** Dino stands for **D**esktop **I**nput, **N**avigation and **O**bservation, the three things it gives an agent:
   - **Input:** mouse and keyboard actions (`desktop_act`: click, type, drag, scroll, keys).
   - **Navigation:** getting around the desktop (`focus_window`, `open_url`, `launch_app`, moving across monitors).
   - **Observation:** seeing the screen (`desktop_observe`: screenshots with exact monitor geometry).

   Every agent loop on a desktop is observe, then navigate, then act, then observe again. The name is the loop.
2. **It works well with voice.** It's two short syllables and hard to mishear. In its first voice session, dictation transcribed "DeskDive" as "desktop". "Dino" is far less likely to be confused with an ordinary word that is also the tool's own subject.
3. **It keeps the lineage visible.** It starts with the same "Di" sound as DeskDive, so the origin stays easy to recognize.
4. **It's a clean break in identity.** The licenses don't grant use of the DeskDive name (Apache-2.0, section 6), so a customized build should carry its own name.

And yes, it's also a dinosaur: sharp eyes, strong claws, and it doesn't stop until the job is done.

## Relationship to DeskDive

| Remote | Points to | Used for |
| --- | --- | --- |
| `origin` | `AbhijeetKumar1505/Dino` (private) | Dino's own history and releases |
| `upstream` | `lymvista/DeskDive` | pulling new DeskDive releases and fixes |
| `contrib` | `AbhijeetKumar1505/DeskDive` (public fork) | moving fixes to and from upstream contributions |

To pull upstream updates: `git fetch upstream` then `git merge upstream/main`. Keep customizations in new files or modules where possible, so upstream merges stay easy.

## Differences from upstream

- Windows mixed-DPI pointer fix: moves, clicks, drags and scrolls land exactly on monitors that mix scale factors, and the reported pointer position is correct. Submitted upstream as [lymvista/DeskDive#71](https://github.com/lymvista/DeskDive/pull/71). Once that merges, the duplicate change resolves on the next upstream merge.

- Since v0.2.0 the binary is `dino` and the MCP server identifies itself as `dino`. `dino --version` prints Dino's release and the DeskDive version it is built on, for example `dino 0.2.0 (DeskDive 0.3.0)`. Help text and `dino doctor` fixes name the `dino` command.

These deliberately keep the upstream `deskdive` name, so existing settings keep working and upstream merges stay easy:
- the library crate (`deskdive::` paths)
- environment variables (`DESKDIVE_*`)
- config files in `~/.config/deskdive/`
- the example config `deskdive.example.toml`
- the Linux KDE desktop entry `deskdive.desktop`

The upstream README, docs and installer scripts still describe DeskDive. Dino's own documentation is this file.

## License

Dino inherits DeskDive's license: `MIT OR Apache-2.0` (see `LICENSE-MIT`, `LICENSE-APACHE`, `NOTICE` and `THIRD_PARTY_LICENSES`, all kept unchanged). Dino's changes are under the same terms. If Dino is ever distributed, keep the license and notice files, and keep stating which files were changed (Apache-2.0, section 4).
