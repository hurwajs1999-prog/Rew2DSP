pub mod input;
pub mod worker;

#[cfg(windows)]
pub mod windows;

use rew2dsp_core::{Point, WritePlan};
use serde::Serialize;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread::JoinHandle;
use tauri::{AppHandle, Emitter};
use worker::{spawn_calibration, spawn_channel_calibration, spawn_write};

#[derive(Debug, Clone, Serialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum AutomationEvent {
    Countdown {
        channel_index: usize,
        name: String,
        seconds_left: u32,
        auto_switch: bool,
    },
    Status {
        key: String,
        params: serde_json::Value,
        kind: String,
    },
    Progress {
        value: f32,
    },
    CalibrationStep {
        index: usize,
        total: usize,
        seconds_left: u32,
    },
    CalibrationPoint {
        index: usize,
        point: Point,
    },
    CalibrationFinished {
        points: Vec<Point>,
    },
    ChannelCalibrationStep {
        index: usize,
        total: usize,
        seconds_left: u32,
    },
    ChannelCalibrationPoint {
        index: usize,
        point: Point,
    },
    ChannelCalibrationFinished {
        points: Vec<Point>,
    },
    Finished {
        key: String,
        params: serde_json::Value,
    },
    Failed {
        key: String,
        params: serde_json::Value,
    },
    Cancelled {
        reason: String,
    },
}

pub struct AutomationHandle {
    pub cancel: Arc<AtomicBool>,
    pub running: Arc<AtomicBool>,
    pub join: Option<JoinHandle<()>>,
}

impl AutomationHandle {
    pub fn is_running(&self) -> bool {
        self.running.load(Ordering::SeqCst)
    }

    pub fn cancel(&self) {
        self.cancel.store(true, Ordering::SeqCst);
    }
}

pub fn start_calibration(app: AppHandle) -> AutomationHandle {
    let cancel = Arc::new(AtomicBool::new(false));
    let running = Arc::new(AtomicBool::new(true));
    let join = spawn_calibration(app, cancel.clone(), running.clone());
    AutomationHandle {
        cancel,
        running,
        join: Some(join),
    }
}

pub fn start_channel_calibration(app: AppHandle, count: usize) -> AutomationHandle {
    let cancel = Arc::new(AtomicBool::new(false));
    let running = Arc::new(AtomicBool::new(true));
    let join = spawn_channel_calibration(app, count, cancel.clone(), running.clone());
    AutomationHandle {
        cancel,
        running,
        join: Some(join),
    }
}

pub fn start_write(app: AppHandle, plan: WritePlan) -> AutomationHandle {
    let cancel = Arc::new(AtomicBool::new(false));
    let running = Arc::new(AtomicBool::new(true));
    let join = spawn_write(app, plan, cancel.clone(), running.clone());
    AutomationHandle {
        cancel,
        running,
        join: Some(join),
    }
}

pub fn emit(app: &AppHandle, event: AutomationEvent) {
    let debug = format!("{event:?}");
    if let Err(error) = app.emit("automation-event", event) {
        crate::automation::worker::log_line(&format!("emit error: {error} event={debug}"));
    }
}
