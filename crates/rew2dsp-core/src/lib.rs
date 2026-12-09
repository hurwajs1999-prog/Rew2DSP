//! Pure domain logic for Rew2DSP.
//!
//! This crate deliberately has no GUI, file-dialog or Windows dependencies.
//! Everything here is testable on any platform and is used by the Tauri backend.

pub mod config;
pub mod curve;
pub mod grid;
pub mod matching;
pub mod model;
pub mod plan;
pub mod rew;
pub mod sequence;
pub mod stats;

pub use config::{ConfigError, ConfigResult};
pub use model::{
    ChannelProfile, ClearMethod, Config, Filter, NavMode, Order, Point, Settings, TabMode,
    WindowState,
};
pub use plan::{Action, ChannelPlan, PlanError, WritePlan, build_plan, ordered_profiles};
