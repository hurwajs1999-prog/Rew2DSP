// Prevents an additional console window on Windows in release.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    if rew2dsp_lib::maybe_elevate() {
        return;
    }
    rew2dsp_lib::run()
}
