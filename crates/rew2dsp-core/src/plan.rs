use crate::grid::{GridError, mouse_grid};
use crate::model::{ChannelProfile, ClearMethod, NavMode, Order, Point, Settings};
use crate::rew::format_value;
use crate::sequence::keyboard_sequence;
use serde::{Deserialize, Serialize};
use thiserror::Error;

pub const MOUSE_MOVE_MS: u32 = 150;
pub const KEY_SLEEP_MS: u64 = 40;
pub const WIZARD_PAUSE_MS: u64 = 1500;

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub enum Action {
    MoveTo {
        x: i32,
        y: i32,
        duration_ms: u32,
    },
    Click,
    Clear(ClearMethod),
    Write(String),
    PressEnter,
    PressTab,
    Sleep(u64),
    Beep {
        freq: u32,
        duration_ms: u32,
    },
    Progress(f32),
    Band {
        band: usize,
        total: usize,
        freq: String,
        q: String,
        gain: String,
    },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ChannelPlan {
    pub name: String,
    pub channel_index: usize,
    pub total_channels: usize,
    pub total_bands: usize,
    pub countdown_sec: u32,
    /// True when the worker will click a calibrated channel selector before
    /// writing this channel.
    pub auto_switch: bool,
    pub actions: Vec<Action>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct WritePlan {
    pub is_wizard: bool,
    pub channels: Vec<ChannelPlan>,
}

#[derive(Debug, Error, PartialEq)]
pub enum PlanError {
    #[error("No profile has filters loaded.")]
    NoFilters,
    #[error(transparent)]
    Grid(#[from] GridError),
}

/// Returns the profiles the wizard should write, in the configured order and
/// limited by `channel_limit`. Empty profiles are skipped.
pub fn ordered_profiles(profiles: &[ChannelProfile], settings: &Settings) -> Vec<ChannelProfile> {
    let mut order = settings.write_order.clone();
    order.retain(|&index| index < profiles.len());

    let mut seen = vec![false; profiles.len()];
    let mut normalized = Vec::with_capacity(profiles.len());
    for index in order {
        if !seen[index] {
            seen[index] = true;
            normalized.push(index);
        }
    }
    for (index, was_seen) in seen.iter().enumerate() {
        if !was_seen {
            normalized.push(index);
        }
    }

    let limit = if settings.channel_limit == 0 {
        usize::MAX
    } else {
        settings.channel_limit as usize
    };

    normalized
        .into_iter()
        .filter_map(|index| profiles.get(index))
        .filter(|profile| !profile.filters.is_empty())
        .take(limit)
        .cloned()
        .collect()
}

/// Builds the exact action sequence for the automation worker. This function is
/// pure: it never touches the OS, which makes it fully unit-testable.
pub fn build_plan(
    profiles: &[ChannelProfile],
    settings: &Settings,
    calibration: &[Point],
    channel_points: &[Point],
    is_wizard: bool,
) -> Result<WritePlan, PlanError> {
    let runnable: Vec<&ChannelProfile> = profiles
        .iter()
        .filter(|profile| !profile.filters.is_empty())
        .collect();
    if runnable.is_empty() {
        return Err(PlanError::NoFilters);
    }

    let total_channels = runnable.len();
    let mut channels = Vec::with_capacity(total_channels);
    for (channel_index, profile) in runnable.iter().enumerate() {
        let active_filters: Vec<_> = profile
            .filters
            .iter()
            .take(settings.max_filters as usize)
            .cloned()
            .collect();
        let total_bands = active_filters.len();
        if total_bands == 0 {
            continue;
        }

        let mut actions = Vec::new();
        let switch_point =
            if is_wizard && settings.auto_channel_switch && settings.nav_mode == NavMode::Mouse {
                channel_points.get(channel_index).copied()
            } else {
                None
            };
        if let Some(point) = switch_point {
            actions.push(Action::MoveTo {
                x: point.x.round() as i32,
                y: point.y.round() as i32,
                duration_ms: MOUSE_MOVE_MS,
            });
            actions.push(Action::Sleep(KEY_SLEEP_MS));
            actions.push(Action::Click);
            actions.push(Action::Sleep(300));
        }

        match settings.nav_mode {
            crate::model::NavMode::Mouse => {
                let grid = mouse_grid(
                    calibration,
                    total_bands,
                    settings.lock_axis,
                    Some(settings.max_filters),
                )?;
                for (band_index, (filter, cell)) in
                    active_filters.iter().zip(grid.iter()).enumerate()
                {
                    actions.push(Action::Band {
                        band: band_index + 1,
                        total: total_bands,
                        freq: filter.freq.clone(),
                        q: filter.q.clone(),
                        gain: filter.gain.clone(),
                    });

                    let values = match settings.order {
                        Order::FreqQGain => [
                            (cell.freq, format_value(&filter.freq, settings.use_comma)),
                            (cell.q, format_value(&filter.q, settings.use_comma)),
                            (cell.gain, format_value(&filter.gain, settings.use_comma)),
                        ],
                        Order::FreqGainQ => [
                            (cell.freq, format_value(&filter.freq, settings.use_comma)),
                            (cell.gain, format_value(&filter.gain, settings.use_comma)),
                            (cell.q, format_value(&filter.q, settings.use_comma)),
                        ],
                    };

                    for ((x, y), value) in values {
                        actions.push(Action::MoveTo {
                            x,
                            y,
                            duration_ms: MOUSE_MOVE_MS,
                        });
                        actions.push(Action::Sleep(KEY_SLEEP_MS));
                        actions.push(Action::Click);
                        actions.push(Action::Sleep(KEY_SLEEP_MS));
                        actions.push(Action::Clear(settings.clear_mode));
                        actions.push(Action::Sleep(KEY_SLEEP_MS));
                        actions.push(Action::Write(value));
                        actions.push(Action::Sleep(settings.delay_ms as u64));
                        if settings.enter_after {
                            actions.push(Action::PressEnter);
                            actions.push(Action::Sleep(KEY_SLEEP_MS));
                        }
                    }

                    let progress = ((channel_index as f32
                        + (band_index + 1) as f32 / total_bands as f32)
                        / total_channels as f32)
                        * 100.0;
                    actions.push(Action::Progress(progress));
                }
            }
            crate::model::NavMode::Keyboard => {
                let sequence = keyboard_sequence(
                    &active_filters,
                    settings.max_filters,
                    settings.order,
                    settings.tab_mode,
                    settings.use_comma,
                );
                let total = sequence.len().max(1);
                for (index, value) in sequence.into_iter().enumerate() {
                    actions.push(Action::Write(value));
                    actions.push(Action::Sleep(settings.delay_ms as u64));
                    actions.push(Action::PressTab);
                    actions.push(Action::Sleep(settings.delay_ms as u64));
                    let progress = ((channel_index as f32 + (index + 1) as f32 / total as f32)
                        / total_channels as f32)
                        * 100.0;
                    actions.push(Action::Progress(progress));
                }
            }
        }

        actions.push(Action::Beep {
            freq: 1200,
            duration_ms: 150,
        });
        if is_wizard && channel_index + 1 < total_channels {
            actions.push(Action::Sleep(WIZARD_PAUSE_MS));
        }

        channels.push(ChannelPlan {
            name: profile.name.clone(),
            channel_index,
            total_channels,
            total_bands,
            countdown_sec: settings.countdown_sec,
            auto_switch: switch_point.is_some(),
            actions,
        });
    }

    // Final double beep, matching the Python worker.
    if let Some(last) = channels.last_mut() {
        last.actions.push(Action::Progress(100.0));
        last.actions.push(Action::Sleep(100));
        last.actions.push(Action::Beep {
            freq: 1000,
            duration_ms: 150,
        });
        last.actions.push(Action::Sleep(100));
        last.actions.push(Action::Beep {
            freq: 1600,
            duration_ms: 300,
        });
    }

    Ok(WritePlan {
        is_wizard,
        channels,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::{Filter, NavMode, TabMode};

    fn profiles() -> Vec<ChannelProfile> {
        let mut profile = ChannelProfile::new("Front");
        profile.filters = vec![
            Filter::new(1, "63.2", "-4.5", "1.4"),
            Filter::new(2, "1000", "2", "0.9"),
        ];
        vec![profile]
    }

    fn calibration() -> Vec<Point> {
        vec![
            Point::new(100.0, 100.0),
            Point::new(300.0, 100.0),
            Point::new(500.0, 100.0),
            Point::new(700.0, 100.0),
        ]
    }

    #[test]
    fn mouse_plan_has_move_click_write_sequence() {
        let settings = Settings {
            max_filters: 2,
            lock_axis: false,
            ..Settings::default()
        };
        let plan = build_plan(&profiles(), &settings, &calibration(), &[], false).unwrap();
        let actions = &plan.channels[0].actions;
        assert!(matches!(
            actions[0],
            Action::Band {
                band: 1,
                total: 2,
                ..
            }
        ));
        assert!(matches!(actions[1], Action::MoveTo { x: 100, y: 100, .. }));
        assert_eq!(actions[2], Action::Sleep(KEY_SLEEP_MS));
        assert_eq!(actions[3], Action::Click);
        assert_eq!(actions[4], Action::Sleep(KEY_SLEEP_MS));
        assert_eq!(actions[5], Action::Clear(ClearMethod::CtrlA));
        assert_eq!(actions[6], Action::Sleep(KEY_SLEEP_MS));
        assert_eq!(actions[7], Action::Write("63.2".into()));
        assert_eq!(actions[8], Action::Sleep(settings.delay_ms as u64));
    }

    #[test]
    fn keyboard_plan_writes_full_matrix() {
        let settings = Settings {
            nav_mode: NavMode::Keyboard,
            max_filters: 4,
            tab_mode: TabMode::Filters,
            ..Settings::default()
        };
        let plan = build_plan(&profiles(), &settings, &[], &[], false).unwrap();
        let writes: Vec<String> = plan.channels[0]
            .actions
            .iter()
            .filter_map(|action| match action {
                Action::Write(value) => Some(value.clone()),
                _ => None,
            })
            .collect();
        assert_eq!(writes.len(), 12);
        assert_eq!(&writes[9..12], &["20", "1", "0"]);
        assert!(
            plan.channels[0]
                .actions
                .iter()
                .any(|action| matches!(action, Action::Progress(p) if (*p - 100.0).abs() < 0.01))
        );
    }

    #[test]
    fn empty_profiles_are_rejected() {
        let profile = ChannelProfile::new("Empty");
        assert_eq!(
            build_plan(&[profile], &Settings::default(), &calibration(), &[], false),
            Err(PlanError::NoFilters)
        );
    }

    #[test]
    fn ordered_profiles_respects_order_and_limit() {
        let mut a = ChannelProfile::new("A");
        a.filters = vec![Filter::new(1, "100", "1", "1")];
        let mut b = ChannelProfile::new("B");
        b.filters = vec![Filter::new(1, "200", "1", "1")];
        let mut c = ChannelProfile::new("C");
        c.filters = vec![Filter::new(1, "300", "1", "1")];
        let mut empty = ChannelProfile::new("Empty");
        empty.filters.clear();

        let settings = Settings {
            write_order: vec![2, 0, 3, 1],
            channel_limit: 2,
            ..Settings::default()
        };
        let ordered = ordered_profiles(&[a, b, c, empty], &settings);
        let names: Vec<&str> = ordered
            .iter()
            .map(|profile| profile.name.as_str())
            .collect();
        assert_eq!(names, vec!["C", "A"]);
    }

    #[test]
    fn wizard_adds_calibrated_channel_clicks() {
        let mut a = ChannelProfile::new("A");
        a.filters = vec![Filter::new(1, "100", "1", "1")];
        let mut b = ChannelProfile::new("B");
        b.filters = vec![Filter::new(1, "200", "1", "1")];
        let settings = Settings {
            nav_mode: NavMode::Mouse,
            auto_channel_switch: true,
            max_filters: 1,
            ..Settings::default()
        };
        let channels = vec![Point::new(10.0, 20.0), Point::new(100.0, 20.0)];
        let plan = build_plan(&[a, b], &settings, &calibration(), &channels, true).unwrap();
        assert!(plan.channels[0].auto_switch);
        assert!(plan.channels[1].auto_switch);
        assert!(matches!(
            plan.channels[1].actions[0],
            Action::MoveTo { x: 100, y: 20, .. }
        ));
        assert_eq!(plan.channels[1].actions[2], Action::Click);
    }

    #[test]
    fn active_write_does_not_switch_channels() {
        let settings = Settings {
            nav_mode: NavMode::Mouse,
            auto_channel_switch: true,
            max_filters: 1,
            ..Settings::default()
        };
        let channels = vec![Point::new(10.0, 20.0)];
        let plan = build_plan(&profiles(), &settings, &calibration(), &channels, false).unwrap();
        assert!(!plan.channels[0].auto_switch);
        assert!(matches!(
            plan.channels[0].actions[0],
            Action::Band { band: 1, .. }
        ));
    }

    #[test]
    fn comma_is_used_in_plan() {
        let settings = Settings {
            nav_mode: NavMode::Keyboard,
            max_filters: 1,
            use_comma: true,
            ..Settings::default()
        };
        let plan = build_plan(&profiles(), &settings, &[], &[], false).unwrap();
        assert_eq!(plan.channels[0].actions[0], Action::Write("63,2".into()));
    }
}
