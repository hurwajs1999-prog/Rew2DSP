use crate::model::Filter;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct Stats {
    pub count: usize,
    pub min_freq: f64,
    pub max_freq: f64,
    pub min_gain: f64,
    pub max_gain: f64,
}

/// Computes the statistics shown above the band table. The numeric test mirrors
/// the Python implementation, which removes a single decimal point (and a minus
/// for gains) before checking `isdigit`.
pub fn stats(filters: &[Filter]) -> Stats {
    let freqs: Vec<f64> = filters
        .iter()
        .filter(|filter| is_simple_number(&filter.freq, false))
        .filter_map(|filter| filter.freq_f64())
        .collect();

    let gains: Vec<f64> = filters
        .iter()
        .filter(|filter| is_simple_number(&filter.gain, true))
        .filter_map(|filter| filter.gain_f64())
        .collect();

    Stats {
        count: filters.len(),
        min_freq: freqs.iter().copied().reduce(f64::min).unwrap_or(0.0),
        max_freq: freqs.iter().copied().reduce(f64::max).unwrap_or(0.0),
        min_gain: gains.iter().copied().reduce(f64::min).unwrap_or(0.0),
        max_gain: gains.iter().copied().reduce(f64::max).unwrap_or(0.0),
    }
}

fn is_simple_number(value: &str, allow_minus: bool) -> bool {
    let mut dot_removed = false;
    let mut minus_removed = !allow_minus;
    let filtered: String = value
        .chars()
        .filter(|c| {
            if *c == '.' && !dot_removed {
                dot_removed = true;
                false
            } else if *c == '-' && !minus_removed {
                minus_removed = true;
                false
            } else {
                true
            }
        })
        .collect();

    !filtered.is_empty() && filtered.chars().all(|c| c.is_ascii_digit())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn computes_range_and_gain() {
        let filters = vec![
            Filter::new(1, "63.2", "-4.5", "1.4"),
            Filter::new(2, "1000", "2", "0.9"),
            Filter::new(3, "8000", "-1.0", "2"),
        ];
        let stats = stats(&filters);
        assert_eq!(stats.count, 3);
        assert_eq!(stats.min_freq, 63.2);
        assert_eq!(stats.max_freq, 8000.0);
        assert_eq!(stats.min_gain, -4.5);
        assert_eq!(stats.max_gain, 2.0);
    }

    #[test]
    fn ignores_non_numeric_values() {
        let filters = vec![Filter::new(1, "abc", "x", "1")];
        let stats = stats(&filters);
        assert_eq!(stats.count, 1);
        assert_eq!(stats.min_freq, 0.0);
        assert_eq!(stats.max_gain, 0.0);
    }

    #[test]
    fn empty_stats_are_zero() {
        let stats = stats(&[]);
        assert_eq!(stats.count, 0);
        assert_eq!(stats.min_freq, 0.0);
    }
}
