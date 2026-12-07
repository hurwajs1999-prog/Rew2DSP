use crate::model::ChannelProfile;
use regex::Regex;
use unicode_normalization::UnicodeNormalization;
use unicode_normalization::char::is_combining_mark;

/// Lower-case without diacritics — used for file names and tags.
pub fn normalize_text(input: &str) -> String {
    input
        .to_lowercase()
        .nfkd()
        .filter(|c| !is_combining_mark(*c))
        .collect()
}

/// Splits tags on commas, semicolons or whitespace.
pub fn parse_tags(text: &str) -> Vec<String> {
    text.split(|c: char| c == ',' || c == ';' || c.is_whitespace())
        .map(str::trim)
        .filter(|part| !part.is_empty())
        .map(ToOwned::to_owned)
        .collect()
}

fn contains_whole_word(haystack: &str, needle: &str) -> bool {
    if needle.is_empty() {
        return false;
    }

    let mut search_from = 0;
    while search_from <= haystack.len() {
        let Some(relative) = haystack[search_from..].find(needle) else {
            return false;
        };
        let start = search_from + relative;
        let end = start + needle.len();
        let before_ok = haystack[..start]
            .chars()
            .next_back()
            .map(|c| !c.is_ascii_alphanumeric())
            .unwrap_or(true);
        let after_ok = haystack[end..]
            .chars()
            .next()
            .map(|c| !c.is_ascii_alphanumeric())
            .unwrap_or(true);
        if before_ok && after_ok {
            return true;
        }
        search_from = end.max(start + 1);
    }
    false
}

struct Pattern {
    regex: &'static str,
    keywords: &'static [&'static str],
}

const PATTERNS: [Pattern; 6] = [
    Pattern {
        regex: r"FL|front.*left|lev.*pred",
        keywords: &["levy predni", "left front", "front left"],
    },
    Pattern {
        regex: r"FR|front.*right|prav.*pred",
        keywords: &["pravy predni", "right front", "front right"],
    },
    Pattern {
        regex: r"RL|rear.*left|lev.*zad",
        keywords: &["levy zadni", "left rear", "rear left"],
    },
    Pattern {
        regex: r"RR|rear.*right|prav.*zad",
        keywords: &["pravy zadni", "right rear", "rear right"],
    },
    Pattern {
        regex: r"C|center|stred",
        keywords: &["stredovy", "center", "centre"],
    },
    Pattern {
        regex: r"SW|sub|subwoofer",
        keywords: &["subwoofer", "sub"],
    },
];

/// Finds the channel for a bulk-imported file. Priority:
///
/// 1. channel tags (whole word, longest wins),
/// 2. fixed patterns (FL/FR/RL/RR/C/SW + Czech/English channel keywords),
/// 3. first channel without filters.
pub fn match_batch_target(file_name: &str, profiles: &[ChannelProfile]) -> Option<usize> {
    let file_norm = normalize_text(file_name);

    let mut best_idx: Option<usize> = None;
    let mut best_len = 0usize;
    for (idx, profile) in profiles.iter().enumerate() {
        for tag in &profile.tags {
            let tag_norm = normalize_text(tag);
            if tag_norm.is_empty() {
                continue;
            }
            if tag_norm.len() > best_len && contains_whole_word(&file_norm, &tag_norm) {
                best_idx = Some(idx);
                best_len = tag_norm.len();
            }
        }
    }
    if best_idx.is_some() {
        return best_idx;
    }

    for pattern in PATTERNS {
        let regex = Regex::new(&format!("(?i){}", pattern.regex)).expect("valid matching regex");
        if regex.is_match(&file_norm) {
            for (idx, profile) in profiles.iter().enumerate() {
                let name_norm = normalize_text(&profile.name);
                if pattern
                    .keywords
                    .iter()
                    .any(|keyword| name_norm.contains(keyword))
                {
                    return Some(idx);
                }
            }
            // Keep the Python behavior: once a pattern matches, no later pattern
            // is tried, even if no channel name matched.
            break;
        }
    }

    profiles
        .iter()
        .position(|profile| profile.filters.is_empty())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::Filter;

    fn profile(name: &str, tags: &[&str], filters: usize) -> ChannelProfile {
        let mut profile = ChannelProfile::new(name);
        profile.tags = tags.iter().map(|tag| tag.to_string()).collect();
        profile.filters = (0..filters)
            .map(|i| Filter::new(i as u32 + 1, "1000", "0", "1"))
            .collect();
        profile
    }

    #[test]
    fn strips_diacritics_and_case() {
        assert_eq!(normalize_text("Přední"), "predni");
        assert_eq!(normalize_text("STŘEDOVÝ"), "stredovy");
    }

    #[test]
    fn parses_tags_on_all_separators() {
        assert_eq!(
            parse_tags("FLT, TW / flt tw;sub"),
            vec!["FLT", "TW", "/", "flt", "tw", "sub"]
        );
    }

    #[test]
    fn tag_must_be_a_whole_word() {
        let profiles = vec![profile("Left", &["FLT"], 1)];
        assert_eq!(match_batch_target("my-FLT-final.txt", &profiles), Some(0));
        assert_eq!(match_batch_target("FLT_levy.txt", &profiles), Some(0));
        assert_eq!(match_batch_target("FLT2.txt", &profiles), None);
    }

    #[test]
    fn longest_tag_wins() {
        let profiles = vec![profile("A", &["FL"], 0), profile("B", &["FLT"], 0)];
        assert_eq!(match_batch_target("my_FLT_file.txt", &profiles), Some(1));
    }

    #[test]
    fn fixed_patterns_use_channel_keywords() {
        let profiles = vec![
            profile("Levy predni", &[], 0),
            profile("Pravy predni", &[], 0),
            profile("Stredovy", &[], 0),
        ];
        assert_eq!(match_batch_target("FL_measurement.txt", &profiles), Some(0));
        assert_eq!(match_batch_target("FR_measurement.txt", &profiles), Some(1));
        assert_eq!(
            match_batch_target("center_measurement.txt", &profiles),
            Some(2)
        );
    }

    #[test]
    fn falls_back_to_first_empty_channel() {
        let profiles = vec![
            profile("A", &[], 2),
            profile("B", &[], 0),
            profile("C", &[], 0),
        ];
        assert_eq!(match_batch_target("unknown.txt", &profiles), Some(1));
    }

    #[test]
    fn returns_none_when_everything_is_full() {
        let profiles = vec![profile("A", &[], 1)];
        assert_eq!(match_batch_target("unknown.txt", &profiles), None);
    }
}
