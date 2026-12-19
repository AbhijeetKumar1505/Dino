# Contributing to Dino

Thanks for helping. Dino is a small build of [DeskDive](https://github.com/lymvista/DeskDive) with one maintainer. This guide covers Dino. The `CONTRIBUTING.md` in the repository root comes from upstream and describes contributing to DeskDive.

## Where a change belongs

- **Dino-specific** (the `dino` name, Dino's docs, the demo): open an issue or a pull request here.
- **Also useful to DeskDive** (bugs in shared code, platform fixes, model adapters): consider sending it to DeskDive too, following [their contributing guide](https://github.com/lymvista/DeskDive/blob/main/CONTRIBUTING.md). Dino picks up upstream fixes when it merges a new DeskDive release.
- **Security issues:** don't open a public issue. See [SECURITY.md](SECURITY.md).

## Making a change

1. Fork [AbhijeetKumar1505/Dino](https://github.com/AbhijeetKumar1505/Dino), branch from `main`, and keep each pull request to one concern.
2. Keep Dino's changes small, and put them in new files where you can, so upstream merges stay easy. Keep the upstream `deskdive` names that [DINO.md](../DINO.md) lists (the library crate, `DESKDIVE_*` variables, config paths).
3. Run the checks:
   ```sh
   cargo fmt --all --check
   cargo clippy --locked --all-targets -- -D warnings
   cargo test --locked
   ```
   On a Windows machine with several monitors, also run the hardware pointer test. It moves your real cursor: `cargo test --locked pointer_lands_and_reads_back -- --ignored`.
4. Open a pull request against `main` and fill in the template. Say what you verified on real hardware and what you could not test.

GitHub Actions are turned off in this repository, so checks don't run automatically on pull requests. Please include the results of the commands above.

## License

Unless you explicitly state otherwise, any contribution you intentionally submit for inclusion in Dino, as defined in the Apache-2.0 license, is dual-licensed as `MIT OR Apache-2.0`, without any additional terms or conditions.
