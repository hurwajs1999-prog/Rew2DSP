use crate::model::{Filter, Order, TabMode};
use crate::rew::format_value;

/// Builds the flat list of strings typed in keyboard (TAB) mode.
///
/// The DSP always has exactly `max_filters` bands, so missing bands are padded
/// with `freq=20`, `q=1`, `gain=0`. Without padding every subsequent value
/// would land one slot too far to the right.
pub fn keyboard_sequence(
    filters: &[Filter],
    max_filters: u32,
    order: Order,
    tab_mode: TabMode,
    use_comma: bool,
) -> Vec<String> {
    let max_filters = max_filters as usize;
    let is_freq_q_gain = order == Order::FreqQGain;
    let mut result = Vec::with_capacity(max_filters * 3);

    match tab_mode {
        TabMode::Rows => {
            let keys: [&str; 3] = if is_freq_q_gain {
                ["freq", "q", "gain"]
            } else {
                ["freq", "gain", "q"]
            };

            for key in keys {
                for band_idx in 0..max_filters {
                    let value = filters
                        .get(band_idx)
                        .map(|filter| field_value(filter, key))
                        .unwrap_or_else(|| default_value(key));
                    result.push(format_value(value, use_comma));
                }
            }
        }
        TabMode::Filters => {
            for band_idx in 0..max_filters {
                let (freq, gain, q) = match filters.get(band_idx) {
                    Some(filter) => (filter.freq.clone(), filter.gain.clone(), filter.q.clone()),
                    None => (
                        default_value("freq").to_string(),
                        default_value("gain").to_string(),
                        default_value("q").to_string(),
                    ),
                };

                if is_freq_q_gain {
                    result.push(format_value(&freq, use_comma));
                    result.push(format_value(&q, use_comma));
                    result.push(format_value(&gain, use_comma));
                } else {
                    result.push(format_value(&freq, use_comma));
                    result.push(format_value(&gain, use_comma));
                    result.push(format_value(&q, use_comma));
                }
            }
        }
    }

    result
}

fn field_value<'a>(filter: &'a Filter, key: &str) -> &'a str {
    match key {
        "freq" => &filter.freq,
        "gain" => &filter.gain,
        _ => &filter.q,
    }
}

fn default_value(key: &str) -> &'static str {
    match key {
        "freq" => "20",
        "gain" => "0",
        _ => "1",
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn filters() -> Vec<Filter> {
        vec![
            Filter::new(1, "63.2", "-4.5", "1.4"),
            Filter::new(2, "1000", "2", "0.9"),
        ]
    }

    #[test]
    fn pads_to_max_filters() {
        let seq = keyboard_sequence(&filters(), 4, Order::FreqQGain, TabMode::Filters, false);
        assert_eq!(seq.len(), 12);
        assert_eq!(&seq[0..3], &["63.2", "1.4", "-4.5"]);
        assert_eq!(&seq[9..12], &["20", "1", "0"]);
    }

    #[test]
    fn rows_mode_fills_one_column_at_a_time() {
        let seq = keyboard_sequence(&filters(), 3, Order::FreqQGain, TabMode::Rows, false);
        assert_eq!(
            seq,
            vec![
                "63.2", "1000", "20", // frequencies
                "1.4", "0.9", "1", // Q values
                "-4.5", "2", "0", // gains
            ]
        );
    }

    #[test]
    fn freq_gain_q_order() {
        let seq = keyboard_sequence(&filters(), 1, Order::FreqGainQ, TabMode::Filters, false);
        assert_eq!(seq, vec!["63.2", "-4.5", "1.4"]);
    }

    #[test]
    fn comma_is_applied_at_write_time() {
        let seq = keyboard_sequence(&filters(), 1, Order::FreqQGain, TabMode::Filters, true);
        assert_eq!(seq, vec!["63,2", "1,4", "-4,5"]);
    }
}
