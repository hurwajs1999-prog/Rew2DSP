use crate::model::Config;
use serde_json::Error as JsonError;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum ConfigError {
    #[error("I/O error: {0}")]
    Io(#[from] io::Error),
    #[error("JSON error: {0}")]
    Json(#[from] JsonError),
}

pub type ConfigResult<T> = Result<T, ConfigError>;

/// Loads a config file; a missing file is not an error and yields defaults.
pub fn load(path: &Path) -> ConfigResult<Config> {
    if !path.exists() {
        let mut config = Config::default();
        config.normalize();
        return Ok(config);
    }

    let content = fs::read_to_string(path)?;
    // Windows PowerShell's `Set-Content -Encoding UTF8` prepends a BOM.
    // Accept it so a hand-edited config does not fall back to defaults.
    let content = content.strip_prefix('\u{feff}').unwrap_or(&content);
    let mut config: Config = serde_json::from_str(content)?;
    config.normalize();
    Ok(config)
}

/// Saves the config as pretty JSON. The write is done through a temporary file
/// in the same directory so a crash cannot leave a half-written config.
pub fn save(path: &Path, config: &mut Config) -> ConfigResult<()> {
    config.normalize();
    config.schema_version = Some(2);

    if let Some(parent) = path.parent()
        && !parent.as_os_str().is_empty()
    {
        fs::create_dir_all(parent)?;
    }

    let json = serde_json::to_string_pretty(config)?;
    let temp_path = temporary_path(path);
    {
        use std::io::Write;
        let mut file = fs::File::create(&temp_path)?;
        file.write_all(json.as_bytes())?;
        file.sync_all()?;
    }

    #[cfg(windows)]
    {
        // std::fs::rename does not replace an existing file on Windows.
        if path.exists() {
            fs::remove_file(path)?;
        }
    }
    fs::rename(&temp_path, path)?;
    Ok(())
}

/// Keeps a one-time copy of the original Python config before the Rust app
/// writes anything. This is intentionally best-effort; a failed backup must not
/// prevent the application from starting.
pub fn ensure_python_backup(path: &Path) -> io::Result<Option<PathBuf>> {
    if !path.exists() {
        return Ok(None);
    }
    let backup = backup_path(path);
    if backup.exists() {
        return Ok(Some(backup));
    }
    fs::copy(path, &backup)?;
    Ok(Some(backup))
}

fn temporary_path(path: &Path) -> PathBuf {
    path.with_extension("json.tmp")
}

fn backup_path(path: &Path) -> PathBuf {
    path.with_extension("json.python-backup")
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::{Point, Settings};
    use tempfile::tempdir;

    #[test]
    fn missing_file_returns_defaults() {
        let dir = tempdir().unwrap();
        let config = load(&dir.path().join("config.json")).unwrap();
        assert_eq!(config.profiles.len(), 6);
        assert_eq!(config.schema_version, None);
    }

    #[test]
    fn roundtrip_preserves_profiles_and_settings() {
        let dir = tempdir().unwrap();
        let path = dir.path().join("nested").join("config.json");
        let mut config = Config::default();
        config.profiles[0].tags = vec!["FLT".into()];
        config.profiles[0].filters = vec![crate::model::Filter::new(1, "63.2", "-4.5", "1.4")];
        config.settings = Settings {
            max_filters: 12,
            use_comma: true,
            ..Settings::default()
        };
        config.active_profile_idx = 2;
        config.calibration_points = vec![
            Point::new(10.0, 20.0),
            Point::new(30.0, 20.0),
            Point::new(50.0, 20.0),
            Point::new(70.0, 20.0),
        ];
        save(&path, &mut config).unwrap();

        let loaded = load(&path).unwrap();
        assert_eq!(loaded.profiles.len(), 6);
        assert_eq!(loaded.profiles[0].tags, vec!["FLT"]);
        assert_eq!(loaded.profiles[0].filters[0].freq, "63.2");
        assert_eq!(loaded.settings.max_filters, 12);
        assert!(loaded.settings.use_comma);
        assert_eq!(loaded.active_profile_idx, 2);
        assert_eq!(loaded.calibration_points.len(), 4);
        assert_eq!(loaded.schema_version, Some(2));
    }

    #[test]
    fn legacy_calibration_is_dropped_on_load() {
        let dir = tempdir().unwrap();
        let path = dir.path().join("config.json");
        fs::write(
            &path,
            r#"{
              "calibration_scheme": "first_two",
              "calibration_points": [{"x":1,"y":2},{"x":3,"y":4},{"x":5,"y":6},{"x":7,"y":8}],
              "profiles": [{"name":"A"}]
            }"#,
        )
        .unwrap();

        let loaded = load(&path).unwrap();
        assert!(loaded.calibration_points.is_empty());
        assert_eq!(loaded.calibration_scheme, "first_last_max");
        assert_eq!(loaded.profiles.len(), 1);
    }

    #[test]
    fn accepts_utf8_bom() {
        let dir = tempdir().unwrap();
        let path = dir.path().join("config.json");
        fs::write(&path, "\u{feff}{\"profiles\":[{\"name\":\"A\"}]}").unwrap();
        let loaded = load(&path).unwrap();
        assert_eq!(loaded.profiles.len(), 1);
        assert_eq!(loaded.profiles[0].name, "A");
    }

    #[test]
    fn creates_python_backup_once() {
        let dir = tempdir().unwrap();
        let path = dir.path().join("config.json");
        fs::write(&path, "{}").unwrap();
        let backup = ensure_python_backup(&path).unwrap().unwrap();
        assert!(backup.exists());
        assert_eq!(fs::read_to_string(&backup).unwrap(), "{}");

        fs::write(&path, "changed").unwrap();
        ensure_python_backup(&path).unwrap();
        assert_eq!(fs::read_to_string(&backup).unwrap(), "{}");
    }
}
