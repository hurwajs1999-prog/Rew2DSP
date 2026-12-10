use serde::de::{self, Visitor};
use serde::{Deserialize, Deserializer, Serialize};
use std::fmt;

/// REW filter values are kept as strings on purpose: they are typed verbatim
/// into the DSP editor. They are parsed to `f64` only for curve/statistics.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Filter {
    #[serde(default)]
    pub band: u32,
    #[serde(
        default = "default_freq",
        deserialize_with = "deserialize_flexible_string"
    )]
    pub freq: String,
    #[serde(
        default = "default_gain",
        deserialize_with = "deserialize_flexible_string"
    )]
    pub gain: String,
    #[serde(
        default = "default_q",
        deserialize_with = "deserialize_flexible_string"
    )]
    pub q: String,
    #[serde(default = "default_true")]
    pub enabled: bool,
}

fn default_freq() -> String {
    "1000.0".to_string()
}
fn default_gain() -> String {
    "0.0".to_string()
}
fn default_q() -> String {
    "1.0".to_string()
}
fn default_true() -> bool {
    true
}

impl Filter {
    pub fn new(
        band: u32,
        freq: impl Into<String>,
        gain: impl Into<String>,
        q: impl Into<String>,
    ) -> Self {
        Self {
            band,
            freq: freq.into(),
            gain: gain.into(),
            q: q.into(),
            enabled: true,
        }
    }

    pub fn freq_f64(&self) -> Option<f64> {
        self.freq.trim().parse().ok()
    }

    pub fn gain_f64(&self) -> Option<f64> {
        self.gain.trim().parse().ok()
    }

    pub fn q_f64(&self) -> Option<f64> {
        self.q.trim().parse().ok()
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ChannelProfile {
    #[serde(default = "default_profile_name")]
    pub name: String,
    #[serde(default)]
    pub file_path: String,
    #[serde(default)]
    pub filters: Vec<Filter>,
    #[serde(default)]
    pub tags: Vec<String>,
}

fn default_profile_name() -> String {
    "Nový kanál".to_string()
}

impl ChannelProfile {
    pub fn new(name: impl Into<String>) -> Self {
        Self {
            name: name.into(),
            file_path: String::new(),
            filters: Vec::new(),
            tags: Vec::new(),
        }
    }

    pub fn with_tags(mut self, tags: Vec<String>) -> Self {
        self.tags = tags;
        self
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct Point {
    pub x: f64,
    pub y: f64,
}

impl Point {
    pub fn new(x: f64, y: f64) -> Self {
        Self { x, y }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Default)]
pub enum Order {
    #[default]
    #[serde(rename = "freq_q_gain")]
    FreqQGain,
    #[serde(rename = "freq_gain_q")]
    FreqGainQ,
}

impl<'de> Deserialize<'de> for Order {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        let value = String::deserialize(deserializer)?;
        Ok(match value.as_str() {
            "freq_gain_q" | "Frekvence -> Gain -> Q" | "Frequency -> Gain -> Q" => Self::FreqGainQ,
            _ => Self::FreqQGain,
        })
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Default)]
pub enum TabMode {
    #[default]
    #[serde(rename = "filters")]
    Filters,
    #[serde(rename = "rows")]
    Rows,
}

impl<'de> Deserialize<'de> for TabMode {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        let value = String::deserialize(deserializer)?;
        Ok(match value.as_str() {
            "rows"
            | "Po řadách (Freq1->Freq2->Freq3)"
            | "By rows (Freq1->Freq2->Freq3)"
            | "Po sloupcích"
            | "Po sloupcích (Freq->Gain->Q)" => Self::Rows,
            _ => Self::Filters,
        })
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Default)]
pub enum ClearMethod {
    #[default]
    #[serde(rename = "ctrla")]
    CtrlA,
    #[serde(rename = "dblclick")]
    DblClick,
    #[serde(rename = "none")]
    None,
}

impl<'de> Deserialize<'de> for ClearMethod {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        let value = String::deserialize(deserializer)?;
        Ok(match value.as_str() {
            "dblclick" | "Dvojklik" | "Double-click" => Self::DblClick,
            "none" | "Nic (jen kliknout)" | "Nothing (just click)" => Self::None,
            _ => Self::CtrlA,
        })
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Default)]
pub enum NavMode {
    #[default]
    #[serde(rename = "mouse")]
    Mouse,
    #[serde(rename = "keyboard")]
    Keyboard,
}

impl<'de> Deserialize<'de> for NavMode {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        let value = String::deserialize(deserializer)?;
        Ok(match value.as_str() {
            "keyboard" => Self::Keyboard,
            _ => Self::Mouse,
        })
    }
}

fn default_max_filters() -> u32 {
    31
}
fn default_delay_ms() -> u32 {
    100
}
fn default_countdown_sec() -> u32 {
    5
}
fn default_lang() -> String {
    "en".to_string()
}
fn default_theme() -> String {
    "dark".to_string()
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Settings {
    #[serde(default = "default_lang")]
    pub lang: String,
    #[serde(default = "default_theme")]
    pub theme: String,
    #[serde(default = "default_max_filters")]
    pub max_filters: u32,
    #[serde(default)]
    pub use_comma: bool,
    #[serde(default)]
    pub order: Order,
    #[serde(default = "default_delay_ms")]
    pub delay_ms: u32,
    #[serde(default = "default_countdown_sec")]
    pub countdown_sec: u32,
    #[serde(default)]
    pub nav_mode: NavMode,
    #[serde(default)]
    pub tab_mode: TabMode,
    #[serde(default)]
    pub clear_mode: ClearMethod,
    #[serde(default = "default_true")]
    pub enter_after: bool,
    #[serde(default = "default_true")]
    pub lock_axis: bool,
    /// Automatically click the calibrated DSP channel selector before each
    /// channel during the wizard (mouse mode only).
    #[serde(default)]
    pub auto_channel_switch: bool,
    /// Maximum number of channels the wizard writes. `0` means all runnable
    /// profiles.
    #[serde(default)]
    pub channel_limit: u32,
    /// Profile indices in the order the wizard should write them.
    #[serde(default)]
    pub write_order: Vec<usize>,
}

impl Default for Settings {
    fn default() -> Self {
        Self {
            lang: default_lang(),
            theme: default_theme(),
            max_filters: default_max_filters(),
            use_comma: false,
            order: Order::default(),
            delay_ms: default_delay_ms(),
            countdown_sec: default_countdown_sec(),
            nav_mode: NavMode::default(),
            tab_mode: TabMode::default(),
            clear_mode: ClearMethod::default(),
            enter_after: true,
            lock_axis: true,
            auto_channel_switch: false,
            channel_limit: 0,
            write_order: Vec::new(),
        }
    }
}

impl Settings {
    /// Mirrors the clamping done by the Python widgets when values are restored.
    pub fn normalize(&mut self) {
        if self.lang != "en" && self.lang != "cs" {
            self.lang = "en".to_string();
        }
        self.theme = if self.theme.eq_ignore_ascii_case("light") {
            "light".to_string()
        } else {
            "dark".to_string()
        };
        self.max_filters = self.max_filters.clamp(1, 31);
        self.delay_ms = self.delay_ms.clamp(10, 500);
        self.countdown_sec = self.countdown_sec.clamp(3, 10);
    }

    /// Keeps `write_order` a complete permutation of profile indices and
    /// clamps the channel limit to the available profile count.
    pub fn normalize_order(&mut self, profile_count: usize) {
        let mut seen = vec![false; profile_count];
        let mut order = Vec::with_capacity(profile_count);
        for index in self.write_order.drain(..) {
            if index < profile_count && !seen[index] {
                seen[index] = true;
                order.push(index);
            }
        }
        for (index, was_seen) in seen.iter().enumerate() {
            if !was_seen {
                order.push(index);
            }
        }
        self.write_order = order;
        if self.channel_limit > 0 {
            self.channel_limit = self.channel_limit.min(profile_count as u32);
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct WindowState {
    #[serde(default)]
    pub x: i32,
    #[serde(default)]
    pub y: i32,
    #[serde(default = "default_window_width")]
    pub width: u32,
    #[serde(default = "default_window_height")]
    pub height: u32,
    #[serde(default)]
    pub maximized: bool,
    #[serde(default)]
    pub last_view: u8,
    /// DPI scale factor at the time the geometry was saved. Geometry is stored
    /// in logical pixels, so the same logical window size is restored at any
    /// display scaling.
    #[serde(default)]
    pub scale: f64,
}

fn default_window_width() -> u32 {
    1180
}
fn default_window_height() -> u32 {
    860
}

impl Default for WindowState {
    fn default() -> Self {
        Self {
            x: 0,
            y: 0,
            width: default_window_width(),
            height: default_window_height(),
            maximized: false,
            last_view: 0,
            scale: 0.0,
        }
    }
}

pub const DEFAULT_PROFILE_NAMES: [&str; 6] = [
    "🚗 Left Front (FL)",
    "🚗 Right Front (FR)",
    "🔊 Left Rear (RL)",
    "🔊 Right Rear (RR)",
    "📢 Center",
    "🔊 Subwoofer (SW)",
];

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Config {
    #[serde(default)]
    pub schema_version: Option<u32>,
    #[serde(default)]
    pub active_profile_idx: i64,
    #[serde(default)]
    pub profiles: Vec<ChannelProfile>,
    #[serde(default)]
    pub calibration_points: Vec<Point>,
    #[serde(default)]
    pub calibration_scheme: String,
    /// Cursor positions of the DSP channel selectors, in write order. Used by
    /// the wizard when automatic channel switching is enabled.
    #[serde(default)]
    pub channel_points: Vec<Point>,
    #[serde(default)]
    pub settings: Settings,
    #[serde(default)]
    pub window: Option<WindowState>,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            schema_version: None,
            active_profile_idx: 0,
            profiles: DEFAULT_PROFILE_NAMES
                .iter()
                .map(|name| ChannelProfile::new(*name))
                .collect(),
            calibration_points: Vec::new(),
            calibration_scheme: "first_last_max".to_string(),
            channel_points: Vec::new(),
            settings: Settings::default(),
            window: None,
        }
    }
}

impl Config {
    /// Normalizes values the same way the Python application does on load.
    pub fn normalize(&mut self) {
        if self.profiles.is_empty() {
            self.profiles = DEFAULT_PROFILE_NAMES
                .iter()
                .map(|name| ChannelProfile::new(*name))
                .collect();
        }

        let last = self.profiles.len().saturating_sub(1) as i64;
        self.active_profile_idx = self.active_profile_idx.clamp(0, last);

        self.settings.normalize();
        self.settings.normalize_order(self.profiles.len());

        // Old calibration scheme (neighbouring bands F1->F2) has different
        // semantics and would write bands to wrong positions. Ignore it, exactly
        // like the Python application does.
        let valid_calibration =
            self.calibration_points.len() == 4 && self.calibration_scheme == "first_last_max";
        if !valid_calibration {
            self.calibration_points.clear();
        }
        self.calibration_scheme = "first_last_max".to_string();
    }

    pub fn active_profile(&self) -> Option<&ChannelProfile> {
        usize::try_from(self.active_profile_idx)
            .ok()
            .and_then(|idx| self.profiles.get(idx))
    }

    pub fn active_profile_mut(&mut self) -> Option<&mut ChannelProfile> {
        usize::try_from(self.active_profile_idx)
            .ok()
            .and_then(|idx| self.profiles.get_mut(idx))
    }
}

/// Accepts a JSON string or number for the filter fields. The Python app keeps
/// them as strings, but hand-edited configs sometimes contain numbers.
fn deserialize_flexible_string<'de, D>(deserializer: D) -> Result<String, D::Error>
where
    D: Deserializer<'de>,
{
    struct FlexibleStringVisitor;

    impl Visitor<'_> for FlexibleStringVisitor {
        type Value = String;

        fn expecting(&self, formatter: &mut fmt::Formatter) -> fmt::Result {
            formatter.write_str("a string or a number")
        }

        fn visit_str<E: de::Error>(self, value: &str) -> Result<Self::Value, E> {
            Ok(value.to_string())
        }

        fn visit_string<E: de::Error>(self, value: String) -> Result<Self::Value, E> {
            Ok(value)
        }

        fn visit_i64<E: de::Error>(self, value: i64) -> Result<Self::Value, E> {
            Ok(value.to_string())
        }

        fn visit_u64<E: de::Error>(self, value: u64) -> Result<Self::Value, E> {
            Ok(value.to_string())
        }

        fn visit_f64<E: de::Error>(self, value: f64) -> Result<Self::Value, E> {
            Ok(format_float(value))
        }

        fn visit_bool<E: de::Error>(self, value: bool) -> Result<Self::Value, E> {
            Ok(value.to_string())
        }
    }

    deserializer.deserialize_any(FlexibleStringVisitor)
}

/// Python's `str(float)` drops a trailing `.0`; `serde_json` numbers arrive as
/// f64, so mirror that behavior for hand-edited config files.
fn format_float(value: f64) -> String {
    if value.fract() == 0.0 && value.is_finite() {
        format!("{value:.0}")
    } else {
        value.to_string()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn default_config_has_six_profiles() {
        let config = Config::default();
        assert_eq!(config.profiles.len(), 6);
        assert_eq!(config.profiles[0].name, "🚗 Left Front (FL)");
        assert_eq!(config.profiles[5].name, "🔊 Subwoofer (SW)");
        assert!(config.profiles.iter().all(|p| p.tags.is_empty()));
    }

    #[test]
    fn flexible_string_accepts_numbers() {
        let json = r#"{"band":1,"freq":63.2,"gain":-4,"q":1.4,"enabled":true}"#;
        let filter: Filter = serde_json::from_str(json).unwrap();
        assert_eq!(filter.freq, "63.2");
        assert_eq!(filter.gain, "-4");
        assert_eq!(filter.q, "1.4");
    }

    #[test]
    fn legacy_combo_values_are_normalized() {
        let json =
            r#"{"order":"Po sloupcích","tab_mode":"Po sloupcích","clear_mode":"Double-click"}"#;
        let settings: Settings = serde_json::from_str(json).unwrap();
        assert_eq!(settings.order, Order::FreqQGain);
        assert_eq!(settings.tab_mode, TabMode::Rows);
        assert_eq!(settings.clear_mode, ClearMethod::DblClick);
    }

    #[test]
    fn write_order_is_normalized_to_a_permutation() {
        let mut settings = Settings {
            write_order: vec![2, 2, 99, 0],
            channel_limit: 99,
            ..Settings::default()
        };
        settings.normalize_order(4);
        assert_eq!(settings.write_order, vec![2, 0, 1, 3]);
        assert_eq!(settings.channel_limit, 4);
    }

    #[test]
    fn settings_are_clamped() {
        let mut settings = Settings {
            max_filters: 0,
            delay_ms: 9999,
            countdown_sec: 1,
            lang: "de".into(),
            theme: "blue".into(),
            ..Settings::default()
        };
        settings.normalize();
        assert_eq!(settings.max_filters, 1);
        assert_eq!(settings.delay_ms, 500);
        assert_eq!(settings.countdown_sec, 3);
        assert_eq!(settings.lang, "en");
        assert_eq!(settings.theme, "dark");
    }

    #[test]
    fn old_calibration_is_dropped() {
        let mut config = Config {
            calibration_scheme: "old_scheme".into(),
            calibration_points: vec![Point::new(1.0, 2.0); 4],
            ..Config::default()
        };
        config.normalize();
        assert!(config.calibration_points.is_empty());
        assert_eq!(config.calibration_scheme, "first_last_max");
    }

    #[test]
    fn active_index_is_clamped() {
        let mut config = Config {
            active_profile_idx: 99,
            ..Config::default()
        };
        config.normalize();
        assert_eq!(config.active_profile_idx, 5);
        config.active_profile_idx = -4;
        config.normalize();
        assert_eq!(config.active_profile_idx, 0);
    }
}
