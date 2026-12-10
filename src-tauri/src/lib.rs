pub mod automation;
pub mod commands;
pub mod logging;
pub mod platform;
pub mod state;

use state::AppState;

/// Called from `main` before Tauri starts. On Windows this relaunches the app
/// elevated (with a guard flag) and returns true, so the original process can
/// exit.
pub fn maybe_elevate() -> bool {
    platform::relaunch_as_admin()
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    logging::init();
    platform::set_dpi_awareness();
    logging::info(&format!("Tauri starting; admin={}", platform::is_admin()));

    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(AppState::new())
        .invoke_handler(tauri::generate_handler![
            commands::get_state,
            commands::select_channel,
            commands::add_channel,
            commands::update_channel,
            commands::delete_channel,
            commands::update_settings,
            commands::load_rew_file,
            commands::bulk_import,
            commands::save_window_state,
            commands::start_calibration,
            commands::start_channel_calibration,
            commands::start_write,
            commands::cancel_automation,
            commands::get_log_path,
        ])
        .run(tauri::generate_context!())
        .expect("error while running Rew2DSP");
}
