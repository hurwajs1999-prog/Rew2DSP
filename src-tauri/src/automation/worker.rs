use crate::automation::input::InputBackend;
#[cfg(not(windows))]
use crate::automation::input::MockBackend;
use crate::automation::{AutomationEvent, emit};
use crate::state::AppState;
use rew2dsp_core::{Action, Point, WritePlan};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::Duration;
use tauri::{AppHandle, Manager};

const FAILSAFE_MARGIN: i32 = 2;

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

fn emit_interrupt(app: &AppHandle, interrupt: Interrupt) {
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
                    emit_interrupt(&app, interrupt);
                    running.store(false, Ordering::SeqCst);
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
                    emit(
                        &app,
                        AutomationEvent::Failed {
                            key: "status.calibration_failed".to_string(),
                            params: serde_json::json!({ "error": error }),
                        },
                    );
                    running.store(false, Ordering::SeqCst);
                    return;
                }
            }

            if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                emit_interrupt(&app, interrupt);
                running.store(false, Ordering::SeqCst);
                return;
            }
        }

        let state = app.state::<AppState>();
        if let Err(error) = state.set_calibration(points.clone()) {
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
        running.store(false, Ordering::SeqCst);
    })
}

pub fn spawn_write(
    app: AppHandle,
    plan: WritePlan,
    cancel: Arc<AtomicBool>,
    running: Arc<AtomicBool>,
) -> thread::JoinHandle<()> {
    thread::spawn(move || {
        let mut backend = make_backend();
        let total_channels = plan.channels.len();

        for channel in &plan.channels {
            for seconds_left in (1..=channel.countdown_sec.min(10)).rev() {
                emit(
                    &app,
                    AutomationEvent::Countdown {
                        channel_index: channel.channel_index,
                        name: channel.name.clone(),
                        seconds_left,
                    },
                );
                if let Err(interrupt) = sleep_cancellable(1000, &cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt);
                    running.store(false, Ordering::SeqCst);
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
                if let Err(interrupt) = check_interrupt(&cancel, backend.as_mut()) {
                    emit_interrupt(&app, interrupt);
                    running.store(false, Ordering::SeqCst);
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
                                emit_interrupt(&app, interrupt);
                                running.store(false, Ordering::SeqCst);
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
                    emit(
                        &app,
                        AutomationEvent::Failed {
                            key: "status.failed".to_string(),
                            params: serde_json::json!({ "error": error }),
                        },
                    );
                    running.store(false, Ordering::SeqCst);
                    return;
                }
            }
        }

        emit(
            &app,
            AutomationEvent::Finished {
                key: "status.done_message".to_string(),
                params: serde_json::json!({ "total": total_channels }),
            },
        );
        running.store(false, Ordering::SeqCst);
    })
}
