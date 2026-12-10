#!/usr/bin/env python3
"""Generate golden parity fixtures from the original Python Rew2DSP.

The Python project is used only as a reference oracle. It is never modified and
it is never a runtime dependency of the Rust application.

Usage:
    python3 tools/gen_golden.py [path-to-Rew2DSP]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_PYTHON_PROJECT = Path(os.environ.get("REW2DSP_PYTHON", str(ROOT.parent / "Rew2DSP")))
OUTPUT = ROOT / "crates" / "rew2dsp-core" / "tests" / "fixtures" / "golden.json"


def load_python_module(project: Path):
    sys.path.insert(0, str(project))
    import Rew2DSP  # type: ignore

    return Rew2DSP


def filter_dict(band: int, freq: str, gain: str, q: str, enabled: bool = True) -> dict:
    return {"band": band, "freq": freq, "gain": gain, "q": q, "enabled": enabled}


def main() -> None:
    project = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PYTHON_PROJECT
    if not (project / "Rew2DSP.py").exists():
        raise SystemExit(f"Rew2DSP.py not found in {project}")

    rw = load_python_module(project)

    parse_cases = [
        {
            "name": "typical",
            "input": "Filter 1: ON  Fc 63.2 Hz  Gain -4.5 dB  Q 1.40\n"
            "Filter 2: ON  Fc 1000 Hz  Gain +2 dB  Q 0.90\n",
        },
        {
            "name": "off_and_none",
            "input": "Filter 1: ON Fc 63.2 Hz Gain -4.5 dB Q 1.4\n"
            "Filter 2: OFF Fc 1000 Hz Gain None Q None\n"
            "Filter 3: off Fc 2000 Hz Gain 1 dB Q 2\n",
        },
        {
            "name": "missing_values",
            "input": "Filter 1: ON\nFilter 2: ON Fc 200 Hz\n",
        },
        {
            "name": "unrelated_lines",
            "input": "Some header\n\nFilter 7: ON Fc 20 Hz Gain 0 dB Q 0.7\nnonsense\n",
        },
        {
            "name": "empty",
            "input": "",
        },
        {
            "name": "case_insensitive_fc",
            "input": "Filter 1: ON fc 123.4 hz gain -1.2 db q 1.1\n",
        },
    ]

    curve_filters = [
        [],
        [filter_dict(1, "63.2", "-4.5", "1.4"), filter_dict(2, "1000", "2", "0.9")],
        [
            filter_dict(1, "63.2", "-4.5", "1.4"),
            filter_dict(2, "1000", "2", "0.9", enabled=False),
        ],
        [filter_dict(1, "not-a-number", "x", "1")],
        [filter_dict(1, "1000", "6", "0")],
        [filter_dict(1, "20", "-12", "0.1"), filter_dict(2, "20000", "12", "10")],
    ]
    curve_cases = [
        {
            "name": f"curve_{index}",
            "filters": filters,
            "points": 250,
            "output": rw.calculate_eq_response_curve(filters, 250),
        }
        for index, filters in enumerate(curve_filters)
    ]

    grid_cases = []
    for index, (points, count, lock, max_filters) in enumerate(
        [
            ([(100, 100), (300, 100), (500, 100), (700, 100)], 3, True, 3),
            ([(100, 104), (300, 100), (500, 100), (700, 106)], 3, True, 3),
            ([(100.5, 100.5), (300.5, 100.5), (500.5, 100.5), (700.5, 100.5)], 5, False, 5),
            ([(0, 0), (10, 0), (20, 0), (100, 0)], 7, False, 7),
            ([(10, 10), (20, 10), (30, 10), (100, 10)], 2, True, 1),
        ]
    ):
        point_objects = [rw.Point(x, y) for x, y in points]
        result = rw.calculate_mouse_grid(point_objects, count, lock, max_filters)
        grid_cases.append(
            {
                "name": f"grid_{index}",
                "points": [{"x": x, "y": y} for x, y in points],
                "filter_count": count,
                "lock_axis": lock,
                "max_filters": max_filters,
                "output": result,
            }
        )

    sequence_filters = [
        filter_dict(1, "63.2", "-4.5", "1.4"),
        filter_dict(2, "1000", "2", "0.9"),
    ]
    sequence_cases = []
    for order in ("freq_q_gain", "freq_gain_q"):
        for tab_mode in ("filters", "rows"):
            for max_filters in (1, 2, 4):
                for use_comma in (False, True):
                    sequence_cases.append(
                        {
                            "name": f"seq_{order}_{tab_mode}_{max_filters}_{int(use_comma)}",
                            "filters": sequence_filters,
                            "max_filters": max_filters,
                            "order": order,
                            "tab_mode": tab_mode,
                            "use_comma": use_comma,
                            "output": rw.generate_keyboard_sequence(
                                sequence_filters, max_filters, order, tab_mode, use_comma
                            ),
                        }
                    )

    def profile(name: str, tags: list[str], filters: list[dict]) -> object:
        return rw.ChannelProfile(name=name, tags=tags, filters=filters)

    matching_cases = []
    matching_sets = [
        (
            [profile("Left", ["FLT"], []), profile("Right", ["FRT"], [])],
            [
                ("my-FLT-final.txt", 0),
                ("FLT_levy.txt", 0),
                ("FLT2.txt", None),
                ("my_FRT_file.txt", 1),
            ],
        ),
        (
            [
                profile("Levy predni", [], []),
                profile("Pravy predni", [], []),
                profile("Levy zadni", [], []),
                profile("Pravy zadni", [], []),
                profile("Stredovy", [], []),
                profile("Subwoofer", [], []),
            ],
            [
                ("FL_measurement.txt", 0),
                ("FR_measurement.txt", 1),
                ("RL_measurement.txt", 2),
                ("RR_measurement.txt", 3),
                ("center.txt", 4),
                ("sub_woofer.txt", 5),
            ],
        ),
        (
            [
                profile("A", [], [filter_dict(1, "1000", "0", "1")]),
                profile("B", [], []),
                profile("C", [], []),
            ],
            [("unknown.txt", 1)],
        ),
        (
            [profile("A", [], [filter_dict(1, "1000", "0", "1")])],
            [("unknown.txt", None)],
        ),
        (
            [profile("Přední levý", ["FLT"], []), profile("Přední pravý", ["FRT"], [])],
            [("FLT_levý.txt", 0), ("FRT_pravý.txt", 1)],
        ),
    ]
    for set_index, (profiles, filenames) in enumerate(matching_sets):
        for filename, _expected in filenames:
            matching_cases.append(
                {
                    "name": f"match_{set_index}_{filename}",
                    "file_name": filename,
                    "profiles": [p.to_dict() for p in profiles],
                    # Use the Python implementation as the oracle instead of a
                    # hand-written expectation.
                    "expected": rw.match_batch_target(filename, profiles),
                }
            )

    tags_cases = [
        {"input": "FLT, TW", "output": rw.parse_tags("FLT, TW")},
        {"input": "FLT; TW / flt tw", "output": rw.parse_tags("FLT; TW / flt tw")},
        {"input": "", "output": rw.parse_tags("")},
    ]

    normalize_cases = [
        {"input": "Přední", "output": rw._norm_text("Přední")},
        {"input": "STŘEDOVÝ", "output": rw._norm_text("STŘEDOVÝ")},
        {"input": "FLT_levy", "output": rw._norm_text("FLT_levy")},
    ]

    commit = "unknown"
    try:
        commit = subprocess.check_output(
            ["git", "-C", str(project), "rev-parse", "HEAD"], text=True
        ).strip()
    except Exception:
        pass

    payload = {
        "python_commit": commit,
        "parse": [
            {
                "name": case["name"],
                "input": case["input"],
                "output": rw.parse_rew_text(case["input"]),
            }
            for case in parse_cases
        ],
        "curve": curve_cases,
        "grid": grid_cases,
        "sequence": sequence_cases,
        "matching": matching_cases,
        "tags": tags_cases,
        "normalize": normalize_cases,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes) from Python {commit}")


if __name__ == "__main__":
    main()
