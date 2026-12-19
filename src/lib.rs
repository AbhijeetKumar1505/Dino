pub mod audio;
pub mod bench;
pub mod control;
pub mod desktop;
pub mod mcp;
pub mod models;
pub mod overlay;
#[cfg(target_os = "linux")]
pub mod session;
#[rustfmt::skip]
pub mod ui_copy;

/// Dino's release, then the upstream DeskDive version it is built on.
/// Bump the Dino number for each `dino-v*` release.
pub const VERSION: &str = concat!("0.2.1 (DeskDive ", env!("CARGO_PKG_VERSION"), ")");
