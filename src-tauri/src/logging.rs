use chrono::Local;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::{Mutex, OnceLock};

static LOG_FILE: OnceLock<Mutex<fs::File>> = OnceLock::new();
static LOG_PATH: OnceLock<PathBuf> = OnceLock::new();
static INIT: OnceLock<()> = OnceLock::new();

const MAX_LOG_BYTES: u64 = 5 * 1024 * 1024;

/// Initialises the rotating local log used for diagnostics. It must never
/// prevent the application from starting; all failures are ignored.
pub fn init() {
    INIT.get_or_init(|| {
        let dir = crate::platform::config_dir().join("logs");
        let _ = fs::create_dir_all(&dir);
        let path = dir.join("rew2dsp.log");

        if let Ok(metadata) = fs::metadata(&path)
            && metadata.len() > MAX_LOG_BYTES
        {
            let old = dir.join("rew2dsp.log.1");
            let _ = fs::remove_file(&old);
            let _ = fs::rename(&path, &old);
        }

        if let Ok(file) = OpenOptions::new().create(true).append(true).open(&path) {
            let _ = LOG_PATH.set(path.clone());
            let _ = LOG_FILE.set(Mutex::new(file));
        }

        let default_hook = std::panic::take_hook();
        std::panic::set_hook(Box::new(move |info| {
            error(&format!("PANIC: {info}"));
            default_hook(info);
        }));

        info(&format!(
            "Rew2DSP {} starting; config={}",
            env!("CARGO_PKG_VERSION"),
            crate::platform::config_path().display()
        ));
    });
}

pub fn path() -> Option<&'static Path> {
    LOG_PATH.get().map(PathBuf::as_path)
}

pub fn info(message: &str) {
    write("INFO", message);
}

pub fn warn(message: &str) {
    write("WARN", message);
}

pub fn error(message: &str) {
    write("ERROR", message);
}

fn write(level: &str, message: &str) {
    let Some(file) = LOG_FILE.get() else {
        return;
    };
    let Ok(mut file) = file.lock() else {
        return;
    };
    let timestamp = Local::now().format("%Y-%m-%d %H:%M:%S%.3f");
    let _ = writeln!(file, "{timestamp} {level} {message}");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn log_path_is_under_config_dir() {
        init();
        let path = path().expect("log path");
        assert!(path.ends_with("rew2dsp.log"));
        info("test log line");
        assert!(path.exists());
    }
}
