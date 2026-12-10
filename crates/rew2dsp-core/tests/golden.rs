use rew2dsp_core::curve::response;
use rew2dsp_core::grid::{GridCell, mouse_grid};
use rew2dsp_core::matching::{match_batch_target, normalize_text, parse_tags};
use rew2dsp_core::model::{ChannelProfile, Filter, Order, Point, TabMode};
use rew2dsp_core::rew::parse_rew_text;
use rew2dsp_core::sequence::keyboard_sequence;
use serde::Deserialize;
use std::path::PathBuf;

#[derive(Debug, Deserialize)]
struct Golden {
    parse: Vec<ParseCase>,
    curve: Vec<CurveCase>,
    grid: Vec<GridCase>,
    sequence: Vec<SequenceCase>,
    matching: Vec<MatchingCase>,
    tags: Vec<TagsCase>,
    normalize: Vec<NormalizeCase>,
}

#[derive(Debug, Deserialize)]
struct ParseCase {
    name: String,
    input: String,
    output: Vec<Filter>,
}

#[derive(Debug, Deserialize)]
struct CurveCase {
    name: String,
    filters: Vec<Filter>,
    points: usize,
    output: Vec<(f64, f64)>,
}

#[derive(Debug, Deserialize)]
struct GridCase {
    name: String,
    points: Vec<Point>,
    filter_count: usize,
    lock_axis: bool,
    max_filters: u32,
    output: Vec<GridCell>,
}

#[derive(Debug, Deserialize)]
struct SequenceCase {
    name: String,
    filters: Vec<Filter>,
    max_filters: u32,
    order: Order,
    tab_mode: TabMode,
    use_comma: bool,
    output: Vec<String>,
}

#[derive(Debug, Deserialize)]
struct MatchingCase {
    name: String,
    file_name: String,
    profiles: Vec<ChannelProfile>,
    expected: Option<usize>,
}

#[derive(Debug, Deserialize)]
struct TagsCase {
    input: String,
    output: Vec<String>,
}

#[derive(Debug, Deserialize)]
struct NormalizeCase {
    input: String,
    output: String,
}

fn golden() -> Golden {
    let path = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("tests")
        .join("fixtures")
        .join("golden.json");
    let content = std::fs::read_to_string(&path)
        .unwrap_or_else(|error| panic!("cannot read {}: {error}", path.display()));
    serde_json::from_str(&content).expect("valid golden fixture")
}

#[test]
fn parser_matches_python() {
    for case in golden().parse {
        let actual = parse_rew_text(&case.input);
        assert_eq!(actual, case.output, "parse case failed: {}", case.name);
    }
}

#[test]
fn curve_matches_python() {
    for case in golden().curve {
        let actual = response(&case.filters, case.points);
        assert_eq!(
            actual.len(),
            case.output.len(),
            "curve length: {}",
            case.name
        );
        for (index, (got, expected)) in actual.iter().zip(case.output.iter()).enumerate() {
            assert!(
                (got.freq - expected.0).abs() < 1e-9,
                "curve frequency mismatch in {} at {index}: {} != {}",
                case.name,
                got.freq,
                expected.0
            );
            assert!(
                (got.gain - expected.1).abs() < 1e-9,
                "curve gain mismatch in {} at {index}: {} != {}",
                case.name,
                got.gain,
                expected.1
            );
        }
    }
}

#[test]
fn grid_matches_python() {
    for case in golden().grid {
        let actual = mouse_grid(
            &case.points,
            case.filter_count,
            case.lock_axis,
            Some(case.max_filters),
        )
        .unwrap();
        assert_eq!(actual, case.output, "grid case failed: {}", case.name);
    }
}

#[test]
fn keyboard_sequence_matches_python() {
    for case in golden().sequence {
        let actual = keyboard_sequence(
            &case.filters,
            case.max_filters,
            case.order,
            case.tab_mode,
            case.use_comma,
        );
        assert_eq!(actual, case.output, "sequence case failed: {}", case.name);
    }
}

#[test]
fn bulk_matching_matches_python() {
    for case in golden().matching {
        let actual = match_batch_target(&case.file_name, &case.profiles);
        assert_eq!(actual, case.expected, "matching case failed: {}", case.name);
    }
}

#[test]
fn tag_parsing_matches_python() {
    for case in golden().tags {
        assert_eq!(parse_tags(&case.input), case.output, "tags: {}", case.input);
    }
}

#[test]
fn text_normalization_matches_python() {
    for case in golden().normalize {
        assert_eq!(
            normalize_text(&case.input),
            case.output,
            "normalize: {}",
            case.input
        );
    }
}
