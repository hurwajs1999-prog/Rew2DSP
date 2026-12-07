pub mod automation;
pub mod commands;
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
    platform::set_dpi_awareness();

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
            commands::start_write,
            commands::cancel_automation,
        ])
        .run(tauri::generate_context!())
        .expect("error while running Rew2DSP");
}
