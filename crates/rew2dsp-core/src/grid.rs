use crate::model::Point;
use serde::{Deserialize, Serialize};
use thiserror::Error;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct GridCell {
    pub freq: (i32, i32),
    pub q: (i32, i32),
    pub gain: (i32, i32),
}

#[derive(Debug, Error, PartialEq, Eq)]
pub enum GridError {
    #[error("Je vyžadováno 4 kalibrační body (F1, Q1, G1, F_max).")]
    NotEnoughPoints,
}

/// Computes pixel coordinates for every band from four calibration points.
///
/// The band step is derived from the first and the last band, so a small click
/// error stays bounded instead of accumulating across the whole row.
pub fn mouse_grid(
    points: &[Point],
    filter_count: usize,
    lock_axis: bool,
    max_filters: Option<u32>,
) -> Result<Vec<GridCell>, GridError> {
    if points.len() < 4 {
        return Err(GridError::NotEnoughPoints);
    }

    let p_f1 = points[0];
    let p_q1 = points[1];
    let p_g1 = points[2];
    let p_flast = points[3];

    let span = max_filters
        .filter(|value| *value > 0)
        .unwrap_or(filter_count as u32)
        .max(2) as f64;

    let mut vec_band_x = (p_flast.x - p_f1.x) / (span - 1.0);
    let mut vec_band_y = (p_flast.y - p_f1.y) / (span - 1.0);

    if lock_axis {
        if vec_band_x.abs() >= vec_band_y.abs() {
            vec_band_y = 0.0;
        } else {
            vec_band_x = 0.0;
        }
    }

    let delta_q_x = p_q1.x - p_f1.x;
    let delta_q_y = p_q1.y - p_f1.y;
    let delta_g_x = p_g1.x - p_f1.x;
    let delta_g_y = p_g1.y - p_f1.y;

    let mut grid = Vec::with_capacity(filter_count);
    for i in 0..filter_count {
        let base_x = p_f1.x + i as f64 * vec_band_x;
        let base_y = p_f1.y + i as f64 * vec_band_y;

        grid.push(GridCell {
            freq: (round_ties_even(base_x), round_ties_even(base_y)),
            q: (
                round_ties_even(base_x + delta_q_x),
                round_ties_even(base_y + delta_q_y),
            ),
            gain: (
                round_ties_even(base_x + delta_g_x),
                round_ties_even(base_y + delta_g_y),
            ),
        });
    }

    Ok(grid)
}

/// Python's `round()` uses banker's rounding; keep parity with it.
fn round_ties_even(value: f64) -> i32 {
    value.round_ties_even() as i32
}

#[cfg(test)]
mod tests {
    use super::*;

    fn points() -> Vec<Point> {
        vec![
            Point::new(100.0, 100.0),
            Point::new(300.0, 100.0),
            Point::new(500.0, 100.0),
            Point::new(700.0, 100.0),
        ]
    }

    #[test]
    fn requires_four_points() {
        assert_eq!(
            mouse_grid(&points()[..3], 3, true, Some(3)),
            Err(GridError::NotEnoughPoints)
        );
    }

    #[test]
    fn step_is_derived_from_first_and_last_band() {
        let grid = mouse_grid(&points(), 3, false, Some(3)).unwrap();
        assert_eq!(grid[0].freq, (100, 100));
        assert_eq!(grid[0].q, (300, 100));
        assert_eq!(grid[0].gain, (500, 100));
        assert_eq!(grid[1].freq, (400, 100));
        assert_eq!(grid[2].freq, (700, 100));
    }

    #[test]
    fn axis_lock_zeroes_the_smaller_component() {
        let mut p = points();
        p[3] = Point::new(700.0, 106.0);
        let grid = mouse_grid(&p, 2, true, Some(3)).unwrap();
        assert_eq!(grid[1].freq, (400, 100));
    }

    #[test]
    fn max_filters_controls_the_span() {
        let grid = mouse_grid(&points(), 3, false, Some(7)).unwrap();
        assert_eq!(grid[1].freq, (200, 100));
        assert_eq!(grid[2].freq, (300, 100));
    }

    #[test]
    fn rounds_ties_to_even() {
        let p = vec![
            Point::new(0.5, 0.0),
            Point::new(0.5, 0.0),
            Point::new(0.5, 0.0),
            Point::new(2.5, 0.0),
        ];
        let grid = mouse_grid(&p, 2, false, Some(3)).unwrap();
        assert_eq!(grid[0].freq.0, 0); // 0.5 -> 0
        assert_eq!(grid[1].freq.0, 2); // 1.5 -> 2
    }
}
