use crate::automation::AutomationHandle;
use crate::platform;
use rew2dsp_core::config::{self, ConfigError};
use rew2dsp_core::curve::{CurvePoint, response};
use rew2dsp_core::matching::{match_batch_target, parse_tags};
use rew2dsp_core::model::{ChannelProfile, Config, Filter, Point, Settings, WindowState};
use rew2dsp_core::rew::parse_rew_text;
use rew2dsp_core::stats::{Stats, stats};
use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Mutex;

#[derive(Debug, Clone, Serialize)]
pub struct StateDto {
    pub config: Config,
    pub active_filters: Vec<Filter>,
    pub stats: Stats,
    pub curve: Vec<CurvePoint>,
    pub calibration_valid: bool,
    pub automation_running: bool,
    pub config_path: String,
    pub warning: Option<String>,
    pub version: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct AssignedFile {
    pub file: String,
    pub channel: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct SkippedFile {
    pub file: String,
    pub reason: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct ImportSummary {
    pub loaded: usize,
    pub assigned: Vec<AssignedFile>,
    pub skipped: Vec<SkippedFile>,
    pub state: StateDto,
}

struct Inner {
    config: Config,
    config_path: PathBuf,
    warning: Option<String>,
    automation: Option<AutomationHandle>,
}

pub struct AppState {
    inner: Mutex<Inner>,
}

impl AppState {
    pub fn new() -> Self {
        let config_path = platform::config_path();
        match platform::migrate_legacy_config(&config_path, &platform::legacy_config_path()) {
            Ok(true) => crate::logging::info(&format!(
                "legacy config migrated to {}",
                config_path.display()
            )),
            Ok(false) => {}
            Err(error) => crate::logging::warn(&format!("legacy config migration failed: {error}")),
        }
        Self::with_config_path(config_path)
    }

    pub fn with_config_path(config_path: PathBuf) -> Self {
        let _ = config::ensure_python_backup(&config_path);

        let (config, warning) = match config::load(&config_path) {
            Ok(config) => (config, None),
            Err(error) => (
                Config::default(),
                Some(format!(
                    "Konfiguraci se nepodařilo načíst ({}). Používám výchozí nastavení.",
                    error
                )),
            ),
        };
        match &warning {
            Some(warning) => crate::logging::warn(warning),
            None => crate::logging::info(&format!(
                "config loaded profiles={} calibration_points={}",
                config.profiles.len(),
                config.calibration_points.len()
            )),
        }

        Self {
            inner: Mutex::new(Inner {
                config,
                config_path,
                warning,
                automation: None,
            }),
        }
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, Inner> {
        self.inner
            .lock()
            .unwrap_or_else(|poisoned| poisoned.into_inner())
    }

    pub fn snapshot(&self) -> StateDto {
        let inner = self.lock();
        snapshot(&inner)
    }

    pub fn config_clone(&self) -> Config {
        self.lock().config.clone()
    }

    pub fn automation_running(&self) -> bool {
        self.lock()
            .automation
            .as_ref()
            .map(AutomationHandle::is_running)
            .unwrap_or(false)
    }

    pub fn set_automation(&self, handle: AutomationHandle) -> Result<(), String> {
        let mut inner = self.lock();
        if let Some(old) = &inner.automation
            && old.is_running()
        {
            return Err("Automatizace už běží.".to_string());
        }
        if let Some(old) = inner.automation.take()
            && let Some(join) = old.join
        {
            let _ = join.join();
        }
        inner.automation = Some(handle);
        Ok(())
    }

    pub fn cancel_automation(&self) {
        let inner = self.lock();
        if let Some(handle) = &inner.automation {
            handle.cancel();
        }
    }

    pub fn set_calibration(&self, points: Vec<Point>) -> Result<(), String> {
        if points.len() != 4 {
            return Err("Kalibrace musí obsahovat přesně 4 body.".to_string());
        }
        let mut inner = self.lock();
        inner.config.calibration_points = points;
        inner.config.calibration_scheme = "first_last_max".to_string();
        persist(&mut inner)
    }

    pub fn set_channel_calibration(&self, points: Vec<Point>) -> Result<(), String> {
        if points.is_empty() {
            return Err("Kalibrace přepínání musí obsahovat alespoň 1 bod.".to_string());
        }
        if points.len() > 31 {
            return Err("Kalibrace přepínání může mít nejvýše 31 bodů.".to_string());
        }
        let mut inner = self.lock();
        inner.config.channel_points = points;
        persist(&mut inner)
    }

    pub fn select_channel(&self, index: usize) -> Result<StateDto, String> {
        let mut inner = self.lock();
        if index >= inner.config.profiles.len() {
            return Err("Neplatný index kanálu.".to_string());
        }
        inner.config.active_profile_idx = index as i64;
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn add_channel(&self, name: String, tags: String) -> Result<StateDto, String> {
        let name = name.trim().to_string();
        if name.is_empty() {
            return Err("Název kanálu nesmí být prázdný.".to_string());
        }
        let mut inner = self.lock();
        let profile = ChannelProfile::new(name).with_tags(parse_tags(&tags));
        inner.config.profiles.push(profile);
        inner.config.active_profile_idx = (inner.config.profiles.len() - 1) as i64;
        let count = inner.config.profiles.len();
        inner.config.settings.normalize_order(count);
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn update_channel(
        &self,
        index: usize,
        name: String,
        tags: String,
    ) -> Result<StateDto, String> {
        let name = name.trim().to_string();
        if name.is_empty() {
            return Err("Název kanálu nesmí být prázdný.".to_string());
        }
        let mut inner = self.lock();
        let profile = inner
            .config
            .profiles
            .get_mut(index)
            .ok_or_else(|| "Neplatný index kanálu.".to_string())?;
        profile.name = name;
        profile.tags = parse_tags(&tags);
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn delete_channel(&self, index: usize) -> Result<StateDto, String> {
        let mut inner = self.lock();
        if inner.config.profiles.len() <= 1 {
            return Err("Nelze smazat jediný zbývající kanál.".to_string());
        }
        if index >= inner.config.profiles.len() {
            return Err("Neplatný index kanálu.".to_string());
        }
        inner.config.profiles.remove(index);
        inner.config.active_profile_idx = index.saturating_sub(1) as i64;
        let count = inner.config.profiles.len();
        inner.config.settings.normalize_order(count);
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn update_settings(&self, settings: Settings) -> Result<StateDto, String> {
        let mut inner = self.lock();
        inner.config.settings = settings;
        inner.config.settings.normalize();
        let count = inner.config.profiles.len();
        inner.config.settings.normalize_order(count);
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn save_window_state(&self, window: WindowState) -> Result<StateDto, String> {
        let mut inner = self.lock();
        inner.config.window = Some(window);
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn load_rew_file(&self, path: String) -> Result<StateDto, String> {
        let mut inner = self.lock();
        let index = usize::try_from(inner.config.active_profile_idx)
            .map_err(|_| "Neplatný aktivní kanál.".to_string())?;
        load_into_profile(&mut inner.config, index, &path)?;
        persist(&mut inner)?;
        Ok(snapshot(&inner))
    }

    pub fn bulk_import(&self, paths: Vec<String>) -> Result<ImportSummary, String> {
        let mut inner = self.lock();
        let mut assigned = Vec::new();
        let mut skipped = Vec::new();
        let mut loaded = 0usize;

        for path in paths {
            let file_name = Path::new(&path)
                .file_name()
                .map(|name| name.to_string_lossy().to_string())
                .unwrap_or_else(|| path.clone());

            let Some(index) = match_batch_target(&file_name, &inner.config.profiles) else {
                skipped.push(SkippedFile {
                    file: file_name,
                    reason: "no_channel".to_string(),
                });
                continue;
            };

            let filters = match read_rew_file(&path) {
                Ok(filters) => filters,
                Err(_) => {
                    skipped.push(SkippedFile {
                        file: file_name,
                        reason: "no_filters".to_string(),
                    });
                    continue;
                }
            };

            let profile = &mut inner.config.profiles[index];
            profile.file_path = path;
            profile.filters = filters;

            if profile.filters.is_empty() {
                skipped.push(SkippedFile {
                    file: file_name,
                    reason: "no_filters".to_string(),
                });
            } else {
                loaded += 1;
                assigned.push(AssignedFile {
                    file: file_name,
                    channel: profile.name.clone(),
                });
            }
        }

        persist(&mut inner)?;
        let state = snapshot(&inner);
        Ok(ImportSummary {
            loaded,
            assigned,
            skipped,
            state,
        })
    }
}

impl Default for AppState {
    fn default() -> Self {
        Self::new()
    }
}

fn snapshot(inner: &Inner) -> StateDto {
    let config = &inner.config;
    let active_filters = config
        .active_profile()
        .map(|profile| profile.filters.clone())
        .unwrap_or_default();
    let calibration_valid =
        config.calibration_points.len() == 4 && config.calibration_scheme == "first_last_max";

    StateDto {
        config: config.clone(),
        stats: stats(&active_filters),
        curve: response(&active_filters, 260),
        active_filters,
        calibration_valid,
        automation_running: inner
            .automation
            .as_ref()
            .map(AutomationHandle::is_running)
            .unwrap_or(false),
        config_path: inner.config_path.to_string_lossy().to_string(),
        warning: inner.warning.clone(),
        version: env!("CARGO_PKG_VERSION").to_string(),
    }
}

fn persist(inner: &mut Inner) -> Result<(), String> {
    match config::save(&inner.config_path, &mut inner.config) {
        Ok(()) => {
            crate::logging::info("config saved");
            inner.warning = None;
            Ok(())
        }
        Err(error) => {
            let message = match error {
                ConfigError::Io(error) => format!("Konfiguraci se nepodařilo uložit: {error}"),
                ConfigError::Json(error) => {
                    format!("Konfiguraci se nepodařilo serializovat: {error}")
                }
            };
            crate::logging::error(&message);
            Err(message)
        }
    }
}

fn read_rew_file(path: &str) -> Result<Vec<Filter>, String> {
    let bytes = fs::read(path).map_err(|error| format!("Soubor nelze přečíst: {error}"))?;
    let content = String::from_utf8_lossy(&bytes);
    Ok(parse_rew_text(&content))
}

fn load_into_profile(config: &mut Config, index: usize, path: &str) -> Result<bool, String> {
    let filters = read_rew_file(path)?;
    let profile = config
        .profiles
        .get_mut(index)
        .ok_or_else(|| "Neplatný index kanálu.".to_string())?;
    profile.file_path = path.to_string();
    profile.filters = filters;
    Ok(!profile.filters.is_empty())
}

#[cfg(test)]
mod tests {
    use super::*;
    use rew2dsp_core::model::Filter;
    use tempfile::tempdir;

    fn app() -> (tempfile::TempDir, AppState) {
        let dir = tempdir().unwrap();
        let state = AppState::with_config_path(dir.path().join("config.json"));
        (dir, state)
    }

    #[test]
    fn starts_with_default_profiles_and_persists_channels() {
        let (_dir, state) = app();
        let snapshot = state.snapshot();
        assert_eq!(snapshot.config.profiles.len(), 6);

        let snapshot = state
            .add_channel("Tweeter".into(), "TWT, TW".into())
            .unwrap();
        assert_eq!(snapshot.config.profiles.len(), 7);
        assert_eq!(snapshot.config.profiles[6].tags, vec!["TWT", "TW"]);
        assert_eq!(snapshot.config.active_profile_idx, 6);

        let snapshot = state
            .update_channel(6, "Tweeter L".into(), "TW".into())
            .unwrap();
        assert_eq!(snapshot.config.profiles[6].name, "Tweeter L");
        assert_eq!(snapshot.config.profiles[6].tags, vec!["TW"]);

        let snapshot = state.delete_channel(6).unwrap();
        assert_eq!(snapshot.config.profiles.len(), 6);
    }

    #[test]
    fn refuses_to_delete_last_channel() {
        let (_dir, state) = app();
        for index in (1..6).rev() {
            state.delete_channel(index).unwrap();
        }
        assert!(state.delete_channel(0).is_err());
    }

    #[test]
    fn loads_rew_file_into_active_profile() {
        let (dir, state) = app();
        let path = dir.path().join("FL.txt");
        fs::write(
            &path,
            "Filter 1: ON Fc 63.2 Hz Gain -4.5 dB Q 1.4\nFilter 2: OFF Fc 100 Hz Gain 1 dB Q 1\n",
        )
        .unwrap();

        let snapshot = state
            .load_rew_file(path.to_string_lossy().to_string())
            .unwrap();
        assert_eq!(snapshot.active_filters.len(), 1);
        assert_eq!(snapshot.active_filters[0].freq, "63.2");
        assert_eq!(snapshot.stats.count, 1);
        assert_eq!(snapshot.curve.len(), 260);
    }

    #[test]
    fn bulk_import_assigns_by_tag_and_falls_back() {
        let (dir, state) = app();
        state
            .update_channel(0, "Left".into(), "FLT".into())
            .unwrap();
        state
            .update_channel(1, "Right".into(), "FRT".into())
            .unwrap();

        let left = dir.path().join("my_FLT_file.txt");
        let unknown = dir.path().join("unknown.txt");
        fs::write(&left, "Filter 1: ON Fc 100 Hz Gain 1 dB Q 1\n").unwrap();
        fs::write(&unknown, "Filter 1: ON Fc 200 Hz Gain -1 dB Q 2\n").unwrap();

        let summary = state
            .bulk_import(vec![
                left.to_string_lossy().to_string(),
                unknown.to_string_lossy().to_string(),
            ])
            .unwrap();
        assert_eq!(summary.loaded, 2);
        assert_eq!(summary.assigned[0].channel, "Left");
        assert_eq!(summary.assigned[1].channel, "Right");
        assert_eq!(summary.state.config.profiles[0].filters.len(), 1);
    }

    #[test]
    fn calibration_is_persisted_and_validated() {
        let (dir, state) = app();
        let points = vec![
            Point::new(1.0, 2.0),
            Point::new(3.0, 2.0),
            Point::new(5.0, 2.0),
            Point::new(7.0, 2.0),
        ];
        state.set_calibration(points.clone()).unwrap();
        assert!(state.snapshot().calibration_valid);
        assert_eq!(state.snapshot().config.calibration_points, points);
        assert!(state.set_calibration(points[..3].to_vec()).is_err());

        let loaded = config::load(&dir.path().join("config.json")).unwrap();
        assert_eq!(loaded.calibration_points.len(), 4);
        assert_eq!(loaded.calibration_scheme, "first_last_max");
    }

    #[test]
    fn settings_are_normalized_and_persisted() {
        let (dir, state) = app();
        let mut settings = state.snapshot().config.settings;
        settings.max_filters = 0;
        settings.delay_ms = 9999;
        settings.lang = "xx".into();
        let snapshot = state.update_settings(settings).unwrap();
        assert_eq!(snapshot.config.settings.max_filters, 1);
        assert_eq!(snapshot.config.settings.delay_ms, 500);
        assert_eq!(snapshot.config.settings.lang, "en");

        let loaded = config::load(&dir.path().join("config.json")).unwrap();
        assert_eq!(loaded.settings.max_filters, 1);
    }

    #[test]
    fn window_state_roundtrip() {
        let (dir, state) = app();
        let window = WindowState {
            x: 10,
            y: 20,
            width: 1200,
            height: 900,
            maximized: true,
            last_view: 1,
            scale: 1.25,
        };
        state.save_window_state(window).unwrap();
        let loaded = config::load(&dir.path().join("config.json")).unwrap();
        assert_eq!(loaded.window, Some(window));
    }

    #[test]
    fn channel_calibration_roundtrip() {
        let (dir, state) = app();
        let points = vec![Point::new(10.0, 20.0), Point::new(30.0, 40.0)];
        state.set_channel_calibration(points.clone()).unwrap();
        let loaded = config::load(&dir.path().join("config.json")).unwrap();
        assert_eq!(loaded.channel_points, points);
    }

    #[test]
    fn write_order_is_normalized_after_settings_update() {
        let (_dir, state) = app();
        let mut settings = state.config_clone().settings;
        settings.write_order = vec![2, 0];
        settings.channel_limit = 3;
        let snapshot = state.update_settings(settings).unwrap();
        assert_eq!(snapshot.config.settings.write_order, vec![2, 0, 1, 3, 4, 5]);
        assert_eq!(snapshot.config.settings.channel_limit, 3);
    }

    #[test]
    fn filter_helper_is_used_in_tests() {
        // Keep the import meaningful and document the filter shape used above.
        let filter = Filter::new(1, "1000", "0", "1");
        assert!(filter.enabled);
    }
}
