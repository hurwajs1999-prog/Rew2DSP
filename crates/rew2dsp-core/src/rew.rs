use crate::model::Filter;
use regex::Regex;
use std::sync::OnceLock;

fn filter_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)Filter\s+(\d+):").expect("valid filter regex"))
}

fn freq_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)Fc\s+([\d\.]+)\s*Hz").expect("valid freq regex"))
}

fn gain_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)Gain\s+([-\+\d\.]+)\s*dB").expect("valid gain regex"))
}

fn q_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"(?i)Q\s+([\d\.]+)").expect("valid q regex"))
}

/// Parses a REW export. Only enabled filters are returned; lines marked
/// `OFF`/`None` are skipped exactly like the Python implementation.
pub fn parse_rew_text(content: &str) -> Vec<Filter> {
    let mut filters = Vec::new();

    for line in content.lines() {
        let line_clean = line.trim();
        if line_clean.is_empty() {
            continue;
        }

        let Some(band_match) = filter_re().captures(line_clean) else {
            continue;
        };

        let band = band_match
            .get(1)
            .and_then(|m| m.as_str().parse::<u32>().ok())
            .unwrap_or(0);

        // Keep the Python behavior: "None" is case-sensitive, "OFF" is not.
        if line_clean.contains("None") || line_clean.to_uppercase().contains("OFF") {
            continue;
        }

        let mut filter = Filter::new(band, "1000.0", "0.0", "1.0");

        if let Some(caps) = freq_re().captures(line_clean)
            && let Some(value) = caps.get(1)
        {
            filter.freq = value.as_str().to_string();
        }

        if let Some(caps) = gain_re().captures(line_clean)
            && let Some(value) = caps.get(1)
        {
            filter.gain = value.as_str().trim_start_matches('+').to_string();
        }

        if let Some(caps) = q_re().captures(line_clean)
            && let Some(value) = caps.get(1)
        {
            filter.q = value.as_str().to_string();
        }

        filters.push(filter);
    }

    filters
}

/// Formats a value for the DSP editor. The decimal comma option is applied at
/// write time, never at parse time.
pub fn format_value(value: &str, use_comma: bool) -> String {
    if use_comma {
        value.replace('.', ",")
    } else {
        value.to_string()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SAMPLE: &str = r#"
Filter 1: ON  Fc 63.2 Hz  Gain -4.5 dB  Q 1.40
Filter 2: ON  Fc 1000 Hz  Gain +2 dB  Q 0.90
Filter 3: OFF Fc 8000 Hz  Gain None  Q None
Filter 4: ON  Fc 20 Hz  Gain 0 dB
some unrelated line
"#;

    #[test]
    fn parses_enabled_filters_only() {
        let filters = parse_rew_text(SAMPLE);
        assert_eq!(filters.len(), 3);
        assert_eq!(filters[0].band, 1);
        assert_eq!(filters[0].freq, "63.2");
        assert_eq!(filters[0].gain, "-4.5");
        assert_eq!(filters[0].q, "1.40");
        assert_eq!(filters[1].gain, "2");
        assert_eq!(filters[2].q, "1.0"); // default
    }

    #[test]
    fn skips_none_and_off() {
        let text = "Filter 1: ON Fc 100 Hz Gain None Q 1\nFilter 2: off Fc 200 Hz Gain 1 dB Q 2";
        assert!(parse_rew_text(text).is_empty());
    }

    #[test]
    fn empty_input_is_empty() {
        assert!(parse_rew_text("").is_empty());
    }

    #[test]
    fn missing_values_use_defaults() {
        let filters = parse_rew_text("Filter 1: ON\n");
        assert_eq!(filters.len(), 1);
        assert_eq!(filters[0].freq, "1000.0");
        assert_eq!(filters[0].gain, "0.0");
        assert_eq!(filters[0].q, "1.0");
    }

    #[test]
    fn formats_comma() {
        assert_eq!(format_value("63.2", false), "63.2");
        assert_eq!(format_value("63.2", true), "63,2");
        assert_eq!(format_value("-4.5", true), "-4,5");
    }
}
