use std::fs;
use std::path::{Path, PathBuf};

/// Name of the new per-user config directory.
const CONFIG_DIR_NAME: &str = "rew2dsp";
/// Directory used by the original Python application before the rename.
/// Read only for the one-time migration; the new config never uses this name.
const LEGACY_CONFIG_DIR_NAME: &str = "nakamichi_dsp";

fn home_config_dir(name: &str) -> PathBuf {
    match dirs::home_dir() {
        Some(home) => home.join(".config").join(name),
        None => PathBuf::from("."),
    }
}

/// Canonical config path used by the Rust application.
pub fn config_dir() -> PathBuf {
    home_config_dir(CONFIG_DIR_NAME)
}

pub fn config_path() -> PathBuf {
    config_dir().join("config.json")
}

/// Legacy directory used by the Python application. Kept only for the
/// one-time migration; the files are copied, never moved or deleted.
pub fn legacy_config_dir() -> PathBuf {
    home_config_dir(LEGACY_CONFIG_DIR_NAME)
}

pub fn legacy_config_path() -> PathBuf {
    legacy_config_dir().join("config.json")
}

/// Copies a legacy config (and its backups/logs) into the new directory when
/// the new config does not exist yet. The legacy directory is left untouched
/// so the Python application keeps working.
pub fn migrate_legacy_config(new_path: &Path, legacy_path: &Path) -> std::io::Result<bool> {
    if new_path.exists() || !legacy_path.exists() {
        return Ok(false);
    }

    let Some(new_dir) = new_path.parent() else {
        return Ok(false);
    };
    let Some(legacy_dir) = legacy_path.parent() else {
        return Ok(false);
    };

    fs::create_dir_all(new_dir)?;
    fs::copy(legacy_path, new_path)?;

    for name in ["config.json.python-backup", "worker.log"] {
        let source = legacy_dir.join(name);
        let target = new_dir.join(name);
        if source.exists() && !target.exists() {
            let _ = fs::copy(source, target);
        }
    }

    let legacy_logs = legacy_dir.join("logs");
    if legacy_logs.is_dir() {
        let new_logs = new_dir.join("logs");
        let _ = fs::create_dir_all(&new_logs);
        if let Ok(entries) = fs::read_dir(legacy_logs) {
            for entry in entries.flatten() {
                let source = entry.path();
                if source.is_file() {
                    let target = new_logs.join(entry.file_name());
                    if !target.exists() {
                        let _ = fs::copy(source, target);
                    }
                }
            }
        }
    }

    Ok(true)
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

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use tempfile::tempdir;

    #[test]
    fn migrates_config_and_backup_without_touching_legacy() {
        let temp = tempdir().unwrap();
        let legacy = temp.path().join(LEGACY_CONFIG_DIR_NAME);
        let new = temp.path().join(CONFIG_DIR_NAME);
        fs::create_dir_all(&legacy).unwrap();
        fs::write(legacy.join("config.json"), r#"{"profiles":[]}"#).unwrap();
        fs::write(legacy.join("config.json.python-backup"), "backup").unwrap();
        fs::create_dir_all(legacy.join("logs")).unwrap();
        fs::write(legacy.join("logs").join("rew2dsp.log"), "log").unwrap();

        let migrated =
            migrate_legacy_config(&new.join("config.json"), &legacy.join("config.json")).unwrap();

        assert!(migrated);
        assert_eq!(
            fs::read_to_string(new.join("config.json")).unwrap(),
            r#"{"profiles":[]}"#
        );
        assert_eq!(
            fs::read_to_string(new.join("config.json.python-backup")).unwrap(),
            "backup"
        );
        assert_eq!(
            fs::read_to_string(new.join("logs").join("rew2dsp.log")).unwrap(),
            "log"
        );
        assert!(legacy.join("config.json").exists());
    }

    #[test]
    fn never_overwrites_existing_new_config() {
        let temp = tempdir().unwrap();
        let legacy = temp.path().join(LEGACY_CONFIG_DIR_NAME);
        let new = temp.path().join(CONFIG_DIR_NAME);
        fs::create_dir_all(&legacy).unwrap();
        fs::create_dir_all(&new).unwrap();
        fs::write(legacy.join("config.json"), "legacy").unwrap();
        fs::write(new.join("config.json"), "current").unwrap();

        let migrated =
            migrate_legacy_config(&new.join("config.json"), &legacy.join("config.json")).unwrap();

        assert!(!migrated);
        assert_eq!(
            fs::read_to_string(new.join("config.json")).unwrap(),
            "current"
        );
    }
}
