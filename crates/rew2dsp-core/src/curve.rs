use crate::model::Filter;
use serde::{Deserialize, Serialize};

pub const F_MIN: f64 = 20.0;
pub const F_MAX: f64 = 20_000.0;

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct CurvePoint {
    pub freq: f64,
    pub gain: f64,
}

/// Summed magnitude response of all enabled peaking filters on a logarithmic
/// grid, using the same approximation as the Python application.
pub fn response(filters: &[Filter], num_points: usize) -> Vec<CurvePoint> {
    if num_points == 0 {
        return Vec::new();
    }
    if num_points == 1 {
        return vec![CurvePoint {
            freq: F_MIN,
            gain: 0.0,
        }];
    }

    let min_log = F_MIN.log10();
    let max_log = F_MAX.log10();
    let freqs: Vec<f64> = (0..num_points)
        .map(|i| 10f64.powf(min_log + (max_log - min_log) * (i as f64 / (num_points - 1) as f64)))
        .collect();

    let parsed: Vec<(f64, f64, f64)> = filters
        .iter()
        .filter(|f| f.enabled)
        .filter_map(|f| {
            let fc = f.freq_f64()?;
            let gain = f.gain_f64()?;
            let q = f.q_f64()?.max(0.1);
            if fc > 0.0 { Some((fc, gain, q)) } else { None }
        })
        .collect();

    if parsed.is_empty() {
        return freqs
            .into_iter()
            .map(|freq| CurvePoint { freq, gain: 0.0 })
            .collect();
    }

    freqs
        .into_iter()
        .map(|freq| {
            let mut total = 0.0;
            for (fc, gain, q) in &parsed {
                let ratio = (freq * freq - fc * fc) / (freq * fc);
                let denom = 1.0 + (q * ratio).powi(2);
                total += gain / denom;
            }
            CurvePoint { freq, gain: total }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn flat_without_filters() {
        let curve = response(&[], 250);
        assert_eq!(curve.len(), 250);
        assert!(curve.iter().all(|p| p.gain.abs() < 1e-12));
        assert!((curve[0].freq - 20.0).abs() < 1e-9);
        assert!((curve.last().unwrap().freq - 20_000.0).abs() < 1e-6);
    }

    #[test]
    fn disabled_and_invalid_filters_are_ignored() {
        let mut disabled = Filter::new(1, "1000", "6", "1");
        disabled.enabled = false;
        let invalid = Filter::new(2, "not-a-number", "6", "1");
        let curve = response(&[disabled, invalid], 10);
        assert!(curve.iter().all(|p| p.gain.abs() < 1e-12));
    }

    #[test]
    fn boost_at_center_frequency() {
        let filter = Filter::new(1, "1000", "6", "1");
        let curve = response(&[filter], 1000);
        let at_center = curve
            .iter()
            .min_by(|a, b| {
                (a.freq - 1000.0)
                    .abs()
                    .partial_cmp(&(b.freq - 1000.0).abs())
                    .unwrap()
            })
            .unwrap();
        assert!((at_center.gain - 6.0).abs() < 0.01);
    }

    #[test]
    fn q_is_clamped_to_minimum() {
        let filter = Filter::new(1, "1000", "6", "0");
        let curve = response(&[filter], 10);
        assert!(curve.iter().all(|p| p.gain.is_finite()));
    }

    #[test]
    fn zero_points() {
        assert!(response(&[], 0).is_empty());
    }
}
