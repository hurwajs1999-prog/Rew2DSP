use crate::automation;
use crate::state::{AppState, ImportSummary, StateDto};
use rew2dsp_core::model::{ChannelProfile, NavMode, Settings, WindowState};
use rew2dsp_core::{Config, build_plan, ordered_profiles};
use tauri::{AppHandle, State};

#[tauri::command]
pub fn get_state(state: State<'_, AppState>) -> StateDto {
    state.snapshot()
}

#[tauri::command]
pub fn select_channel(state: State<'_, AppState>, index: usize) -> Result<StateDto, String> {
    state.select_channel(index)
}

#[tauri::command]
pub fn add_channel(
    state: State<'_, AppState>,
    name: String,
    tags: String,
) -> Result<StateDto, String> {
    state.add_channel(name, tags)
}

#[tauri::command]
pub fn update_channel(
    state: State<'_, AppState>,
    index: usize,
    name: String,
    tags: String,
) -> Result<StateDto, String> {
    state.update_channel(index, name, tags)
}

#[tauri::command]
pub fn delete_channel(state: State<'_, AppState>, index: usize) -> Result<StateDto, String> {
    state.delete_channel(index)
}

#[tauri::command]
pub fn update_settings(state: State<'_, AppState>, settings: Settings) -> Result<StateDto, String> {
    state.update_settings(settings)
}

#[tauri::command]
pub fn load_rew_file(state: State<'_, AppState>, path: String) -> Result<StateDto, String> {
    state.load_rew_file(path)
}

#[tauri::command]
pub fn bulk_import(
    state: State<'_, AppState>,
    paths: Vec<String>,
) -> Result<ImportSummary, String> {
    state.bulk_import(paths)
}

#[tauri::command]
pub fn save_window_state(
    state: State<'_, AppState>,
    window: WindowState,
) -> Result<StateDto, String> {
    state.save_window_state(window)
}

#[tauri::command]
pub fn get_log_path() -> Option<String> {
    crate::logging::path().map(|path| path.to_string_lossy().to_string())
}

#[tauri::command]
pub fn start_calibration(app: AppHandle, state: State<'_, AppState>) -> Result<StateDto, String> {
    if state.automation_running() {
        return Err("Automatizace už běží.".to_string());
    }
    crate::logging::info("calibration requested");
    let handle = automation::start_calibration(app);
    state.set_automation(handle)?;
    Ok(state.snapshot())
}

#[tauri::command]
pub fn start_channel_calibration(
    app: AppHandle,
    state: State<'_, AppState>,
    count: usize,
) -> Result<StateDto, String> {
    if state.automation_running() {
        return Err("Automatizace už běží.".to_string());
    }
    if !(1..=31).contains(&count) {
        return Err("Počet kanálů pro kalibraci musí být 1–31.".to_string());
    }
    crate::logging::info(&format!("channel calibration requested count={count}"));
    let handle = automation::start_channel_calibration(app, count);
    state.set_automation(handle)?;
    Ok(state.snapshot())
}

#[tauri::command]
pub fn start_write(
    app: AppHandle,
    state: State<'_, AppState>,
    scope: String,
) -> Result<StateDto, String> {
    if state.automation_running() {
        return Err("Automatizace už běží.".to_string());
    }

    let config = state.config_clone();
    if config.settings.nav_mode == NavMode::Mouse && !calibration_valid(&config) {
        return Err("Nejprve proveďte kalibraci myši (4 body).".to_string());
    }

    let is_wizard = scope == "all";
    crate::logging::info(&format!(
        "write requested scope={scope} profiles_with_filters={}",
        config
            .profiles
            .iter()
            .filter(|p| !p.filters.is_empty())
            .count()
    ));
    let profiles: Vec<ChannelProfile> = if is_wizard {
        ordered_profiles(&config.profiles, &config.settings)
    } else {
        config.active_profile().cloned().into_iter().collect()
    };

    if is_wizard
        && config.settings.nav_mode == NavMode::Mouse
        && config.settings.auto_channel_switch
        && config.channel_points.len() < profiles.len()
    {
        return Err(
            "Nejprve zkalibrujte přepínání kanálů pro všechny zapisované kanály.".to_string(),
        );
    }

    crate::logging::info(&format!(
        "write order={:?} limit={} auto_switch={}",
        profiles
            .iter()
            .map(|profile| profile.name.as_str())
            .collect::<Vec<_>>(),
        config.settings.channel_limit,
        config.settings.auto_channel_switch && is_wizard
    ));

    let plan = build_plan(
        &profiles,
        &config.settings,
        &config.calibration_points,
        &config.channel_points,
        is_wizard,
    )
    .map_err(|error| error.to_string())?;

    let handle = automation::start_write(app, plan);
    state.set_automation(handle)?;
    Ok(state.snapshot())
}

#[tauri::command]
pub fn cancel_automation(state: State<'_, AppState>) -> Result<StateDto, String> {
    state.cancel_automation();
    Ok(state.snapshot())
}

fn calibration_valid(config: &Config) -> bool {
    config.calibration_points.len() == 4 && config.calibration_scheme == "first_last_max"
}
