# Security policy

This policy covers Dino, the build of DeskDive in this repository. The `SECURITY.md` in the repository root comes from upstream DeskDive and describes DeskDive's own process.

## Reporting a vulnerability

Please report security issues privately, not in a public issue. Use **[Report a vulnerability](https://github.com/AbhijeetKumar1505/Dino/security/advisories/new)** on this repository's Security tab (GitHub private vulnerability reporting).

Examples of what to report: credentials that appear in logs or diagnostics, a way to bypass the local Confirm gate, input injected while a session is paused or stopped, or HUD spoofing.

Please include the Dino version (`dino --version`), your OS and display setup, and steps to reproduce. Remove API keys, private screen text and personal paths first.

If the problem is in code Dino shares with DeskDive, it probably affects DeskDive users too. Please also report it through [DeskDive's security policy](https://github.com/lymvista/DeskDive/blob/main/SECURITY.md), or say in your Dino report that you would like it passed on.

## Supported versions

Fixes land on `main` and ship in the next `dino-v*` release. Only the latest release is supported.

## Security model

- **Credentials:** API keys are read from environment variables or `~/.config/deskdive/env`, and are redacted from logs and diagnostics. Don't put secrets in TOML config files.
- **Physical takeover and emergency stop:** moving the mouse or pressing a key yourself pauses a running session and releases held synthetic input. Pressing Escape twice or clicking **Stop** ends the session.
- **Confirm gate:** potentially destructive actions wait for your click on **Confirm** on the desktop. If the deadline passes, the action is discarded.
- **No remote confirmation:** MCP tools and model responses cannot confirm, bypass or clear the Confirm gate.

## Release binaries

Dino's Windows release binaries are built locally by the maintainer and are **not code-signed**. The SignPath code signing described in the upstream policy applies to DeskDive's releases, not Dino's. Check each download against the `SHA256SUMS` file attached to its release.

## Privacy

- **MCP mode (`dino mcp`):** with the default settings Dino calls no model. Your agent makes the decisions, and screenshots go only to the MCP client that requested them. If you configure models for MCP mode (for example a grounding model), they receive the screenshots they need.
- **Standalone mode (`dino run`):** screenshots, audio and text go only to the model endpoints you configure.
- Dino collects no analytics or crash reports. The `dino usage` and `dino history` reports are read from daily files in a `telemetry` folder inside Dino's local config directory. They are not sent anywhere.
