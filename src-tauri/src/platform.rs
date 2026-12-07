use std::path::PathBuf;

/// The Python application stores its config in `~/.config/nakamichi_dsp`.
/// Keeping the exact same path lets users switch between the Python and Rust
/// versions without migrating their profiles manually.
pub fn config_path() -> PathBuf {
    match dirs::home_dir() {
        Some(home) => home
            .join(".config")
            .join("nakamichi_dsp")
            .join("config.json"),
        None => PathBuf::from("config.json"),
    }
}

pub fn config_dir() -> PathBuf {
    config_path()
        .parent()
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("."))
}

pub fn set_dpi_awareness() {
    #[cfg(windows)]
    {
        crate::automation::windows::set_dpi_awareness();
    }
}

pub fn is_admin() -> bool {
    #[cfg(windows)]
    {
        crate::automation::windows::is_admin()
    }
    #[cfg(not(windows))]
    {
        true
    }
}

/// On Windows, relaunch with the `runas` verb unless the process already has
/// the guard flag. On other platforms this is a no-op.
pub fn relaunch_as_admin() -> bool {
    #[cfg(windows)]
    {
        if std::env::args().any(|arg| arg == "--admin-elevated") {
            return false;
        }
        crate::automation::windows::relaunch_as_admin()
    }
    #[cfg(not(windows))]
    {
        false
    }
}
