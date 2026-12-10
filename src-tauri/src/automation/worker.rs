use crate::automation::input::InputBackend;
#[cfg(not(windows))]
use crate::automation::input::MockBackend;
use crate::automation::{AutomationEvent, emit};
use crate::state::AppState;
use rew2dsp_core::{Action, Point, WritePlan};
use std::io::Write;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use tauri::{AppHandle, Manager};

const FAILSAFE_MARGIN: i32 = 2;

pub(crate) fn log_line(message: &str) {
    let dir = crate::platform::config_dir();
    let _ = std::fs::create_dir_all(&dir);
    if let Ok(mut file) = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(dir.join("worker.log"))
    {
        let seconds = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|value| value.as_secs())
            .unwrap_or(0);
        let _ = writeln!(file, "{seconds} {message}");
    }
}

enum Interrupt {
    Cancelled,
    Failsafe,
    Error(String),
}

fn make_backend() -> Box<dyn InputBackend> {
    #[cfg(windows)]
    {
        Box::new(crate::automation::windows::WindowsBackend::new())
    }
    #[cfg(not(windows))]
    {
        Box::new(MockBackend::new())
    }
}

fn in_corner(backend: &mut dyn InputBackend) -> Result<bool, String> {
    let (x, y) = backend.position()?;
    let (width, height) = backend.screen_size()?;
    Ok(x <= FAILSAFE_MARGIN
        || y <= FAILSAFE_MARGIN
        || x >= width - FAILSAFE_MARGIN - 1
        || y >= height - FAILSAFE_MARGIN - 1)
}

fn check_interrupt(cancel: &AtomicBool, backend: &mut dyn InputBackend) -> Result<(), Interrupt> {
    if cancel.load(Ordering::SeqCst) {
        return Err(Interrupt::Cancelled);
    }
    match in_corner(backend) {
        Ok(true) => Err(Interrupt::Failsafe),
        Ok(false) => Ok(()),
        Err(error) => Err(Interrupt::Error(error)),
    }
}

fn sleep_cancellable(
    milliseconds: u64,
    cancel: &AtomicBool,
    backend: &mut dyn InputBackend,
) -> Result<(), Interrupt> {
    let mut remaining = milliseconds;
    while remaining > 0 {
        check_interrupt(cancel, backend)?;
        let chunk = remaining.min(25);
        thread::sleep(Duration::from_millis(chunk));
        remaining -= chunk;
    }
    Ok(())
}

fn emit_status(app: &AppHandle, key: &str, params: serde_json::Value, kind: &str) {
    emit(
        app,
        AutomationEvent::Status {
            key: key.to_string(),
            params,
            kind: kind.to_string(),
        },
    );
}

fn emit_interrupt(app: &AppHandle, interrupt: Interrupt, running: &AtomicBool) {
    running.store(false, Ordering::SeqCst);
    match interrupt {
        Interrupt::Cancelled => emit(
            app,
            AutomationEvent::Cancelled {
                reason: "user".to_string(),
            },
        ),
        Interrupt::Failsafe => emit(
            app,
            AutomationEvent::Cancelled {
                reason: "failsafe".to_string(),
            },
        ),
        Interrupt::Error(error) => emit(
            app,
            AutomationEvent::Failed {
                key: "status.failed".to_string(),
                params: serde_json::json!({ "error": error }),
            },
        ),
    }
}

pub fn spawn_calibration(
    app: AppHandle,
    cancel: Arc<AtomicBool>,
    running: Arc<AtomicBool>,
) -> thread::JoinHandle<()> {
    thread::spawn(move || {
        log_line("calibration: start");
        let mut backend = make_backend();
        let mut points = Vec::with_capacity(4);

        for index in 0..4 {
            for seconds_left in (1..=3).rev() {
                emit(
                    &app,
                    AutomationEvent::CalibrationStep {
                        index,
                        total: 4,
                        seconds_left,
                    },
                );
                if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt, &running);
                    return;
                }
            }

            match backend.position() {
                Ok((x, y)) => {
                    let point = Point::new(x as f64, y as f64);
                    let _ = backend.beep(1600, 200);
                    points.push(point);
                    emit(&app, AutomationEvent::CalibrationPoint { index, point });
                }
                Err(error) => {
                    running.store(false, Ordering::SeqCst);
                    emit(
                        &app,
                        AutomationEvent::Failed {
                            key: "status.calibration_failed".to_string(),
                            params: serde_json::json!({ "error": error }),
                        },
                    );
                    return;
                }
            }

            if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                emit_interrupt(&app, interrupt, &running);
                return;
            }
        }

        let state = app.state::<AppState>();
        let save_result = state.set_calibration(points.clone());
        log_line(&format!(
            "calibration: save result ok={}",
            save_result.is_ok()
        ));
        running.store(false, Ordering::SeqCst);
        if let Err(error) = save_result {
            emit(
                &app,
                AutomationEvent::Failed {
                    key: "status.calibration_failed".to_string(),
                    params: serde_json::json!({ "error": error }),
                },
            );
        } else {
            emit(
                &app,
                AutomationEvent::CalibrationFinished {
                    points: points.clone(),
                },
            );
            emit_status(
                &app,
                "status.calibrated_message",
                serde_json::json!({}),
                "ok",
            );
        }
    })
}

pub fn spawn_channel_calibration(
    app: AppHandle,
    count: usize,
    cancel: Arc<AtomicBool>,
    running: Arc<AtomicBool>,
) -> thread::JoinHandle<()> {
    thread::spawn(move || {
        log_line(&format!("channel-calibration: start count={count}"));
        let mut backend = make_backend();
        let mut points = Vec::with_capacity(count);

        for index in 0..count {
            for seconds_left in (1..=3).rev() {
                emit(
                    &app,
                    AutomationEvent::ChannelCalibrationStep {
                        index,
                        total: count,
                        seconds_left,
                    },
                );
                if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt, &running);
                    return;
                }
            }

            match backend.position() {
                Ok((x, y)) => {
                    let point = Point::new(x as f64, y as f64);
                    let _ = backend.beep(1600, 200);
                    points.push(point);
                    emit(
                        &app,
                        AutomationEvent::ChannelCalibrationPoint { index, point },
                    );
                }
                Err(error) => {
                    running.store(false, Ordering::SeqCst);
                    emit(
                        &app,
                        AutomationEvent::Failed {
                            key: "status.channel_calibration_failed".to_string(),
                            params: serde_json::json!({ "error": error }),
                        },
                    );
                    return;
                }
            }

            if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                emit_interrupt(&app, interrupt, &running);
                return;
            }
        }

        let state = app.state::<AppState>();
        let save_result = state.set_channel_calibration(points.clone());
        log_line(&format!(
            "channel-calibration: save result ok={}",
            save_result.is_ok()
        ));
        running.store(false, Ordering::SeqCst);
        if let Err(error) = save_result {
            emit(
                &app,
                AutomationEvent::Failed {
                    key: "status.channel_calibration_failed".to_string(),
                    params: serde_json::json!({ "error": error }),
                },
            );
        } else {
            emit(
                &app,
                AutomationEvent::ChannelCalibrationFinished {
                    points: points.clone(),
                },
            );
            emit_status(
                &app,
                "status.channel_calibration_saved",
                serde_json::json!({ "count": points.len() }),
                "ok",
            );
        }
    })
}

pub fn spawn_write(
    app: AppHandle,
    plan: WritePlan,
    cancel: Arc<AtomicBool>,
    running: Arc<AtomicBool>,
) -> thread::JoinHandle<()> {
    thread::spawn(move || {
        log_line(&format!(
            "write: start channels={} actions={}",
            plan.channels.len(),
            plan.channels
                .iter()
                .map(|channel| channel.actions.len())
                .sum::<usize>()
        ));
        let mut backend = make_backend();
        let total_channels = plan.channels.len();

        for channel in &plan.channels {
            log_line(&format!("write: channel {}", channel.name));
            for seconds_left in (1..=channel.countdown_sec.min(10)).rev() {
                log_line(&format!("write: countdown {seconds_left}"));
                emit(
                    &app,
                    AutomationEvent::Countdown {
                        channel_index: channel.channel_index,
                        name: channel.name.clone(),
                        seconds_left,
                        auto_switch: channel.auto_switch,
                    },
                );
                if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt, &running);
                    return;
                }
            }

            emit_status(
                &app,
                "status.writing_message",
                serde_json::json!({
                    "channel": channel.name,
                    "index": channel.channel_index + 1,
                    "total": total_channels,
                }),
                "err",
            );

            for action in &channel.actions {
                log_line(&format!("write: action {action:?}"));
                if let Err(interrupt) = check_interrupt(&cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt, &running);
                    return;
                }

                let result = match action {
                    Action::MoveTo { x, y, duration_ms } => backend.move_to(*x, *y, *duration_ms),
                    Action::Click => backend.click(),
                    Action::Clear(method) => backend.clear(*method),
                    Action::Write(text) => backend.write(text),
                    Action::PressEnter => backend.press_enter(),
                    Action::PressTab => backend.press_tab(),
                    Action::Sleep(milliseconds) => {
                        match sleep_cancellable(*milliseconds, &cancel, backend.as_mut()) {
                            Ok(()) => Ok(()),
                            Err(interrupt) => {
                                emit_interrupt(&app, interrupt, &running);
                                return;
                            }
                        }
                    }
                    Action::Beep { freq, duration_ms } => backend.beep(*freq, *duration_ms),
                    Action::Progress(value) => {
                        emit(&app, AutomationEvent::Progress { value: *value });
                        Ok(())
                    }
                    Action::Band {
                        band,
                        total,
                        freq,
                        q,
                        gain,
                    } => {
                        emit_status(
                            &app,
                            "status.band",
                            serde_json::json!({
                                "channel": channel.name,
                                "band": band,
                                "total": total,
                                "freq": freq,
                                "q": q,
                                "gain": gain,
                            }),
                            "accent",
                        );
                        Ok(())
                    }
                };

                if let Err(error) = result {
                    running.store(false, Ordering::SeqCst);
                    emit(
                        &app,
                        AutomationEvent::Failed {
                            key: "status.failed".to_string(),
                            params: serde_json::json!({ "error": error }),
                        },
                    );
                    return;
                }
            }
        }

        log_line("write: finished");
        running.store(false, Ordering::SeqCst);
        emit(
            &app,
            AutomationEvent::Finished {
                key: "status.done_message".to_string(),
                params: serde_json::json!({ "total": total_channels }),
            },
        );
    })
}
