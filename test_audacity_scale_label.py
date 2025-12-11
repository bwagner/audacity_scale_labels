#!/usr/bin/env python

from pathlib import Path

import pytest

import audacity_scale_labels


def test_format_time_default_precision():
    assert audacity_scale_labels.format_time(1.23456789) == "1.234568"
    # Trailing zeros stripped
    assert audacity_scale_labels.format_time(1.200000) == "1.2"
    # Trailing dot stripped
    assert audacity_scale_labels.format_time(1.0) == "1"
    # Zero edge case
    assert audacity_scale_labels.format_time(0.0) == "0"


def test_format_time_custom_precision():
    assert audacity_scale_labels.format_time(1.23456789, precision=3) == "1.235"
    assert audacity_scale_labels.format_time(1.2, precision=0) == "1"


@pytest.mark.parametrize(
    ("line", "factor", "expected"),
    [
        # Simple start/end, no label
        ("0.0\t1.0\n", 2.0, "0\t2\n"),
        # With label text that must be preserved
        ("0.5\t1.25\tLabel text\n", 2.0, "1\t2.5\tLabel text\n"),
        # Only start time present
        ("1.0\t\tOnly start\n", 0.5, "0.5\t\tOnly start\n"),
        # Empty line stays empty
        ("\n", 2.0, "\n"),
        # Whitespace-only line preserved
        ("   \t   \n", 3.0, "   \t   \n"),
    ],
)
def test_scale_label_line_basic(line, factor, expected):
    assert audacity_scale_labels.scale_label_line(line, factor=factor) == expected


def test_scale_label_line_preserves_crlf():
    line = "0.0\t1.0\tLabel\r\n"
    result = audacity_scale_labels.scale_label_line(line, factor=2.0)
    assert result.endswith("\r\n")
    assert result == "0\t2\tLabel\r\n"


def test_scale_label_line_non_numeric_untouched():
    # First column not numeric -> left as is
    line = "start\t1.0\tLabel\n"
    result = audacity_scale_labels.scale_label_line(line, factor=2.0)
    assert result == "start\t2\tLabel\n"

    # Second column not numeric -> left as is
    line = "1.0\tend\tLabel\n"
    result = audacity_scale_labels.scale_label_line(line, factor=2.0)
    assert result == "2\tend\tLabel\n"


def test_scale_label_line_precision_argument():
    line = "0.123456\t0.654321\tLabel\n"
    result = audacity_scale_labels.scale_label_line(line, factor=1.0, precision=3)
    assert result == "0.123\t0.654\tLabel\n"


def test_scale_label_lines_iterable_roundtrip():
    lines = [
        "0.0\t1.0\tA\n",
        "1.0\t2.0\tB\n",
        "\n",
        "2.0\t3.0\tC\n",
    ]
    factor = 2.0

    out_lines = list(
        audacity_scale_labels.scale_label_lines(lines, factor=factor, precision=6)
    )

    assert out_lines == [
        "0\t2\tA\n",
        "2\t4\tB\n",
        "\n",
        "4\t6\tC\n",
    ]


def test_process_file_in_place(tmp_path: Path):
    original_content = "0.0\t1.0\tA\n1.0\t2.0\tB\n2.0\t3.0\tC\n"

    label_file = tmp_path / "labels.txt"
    label_file.write_text(original_content, encoding="utf-8")

    audacity_scale_labels.process_file_in_place(
        path=label_file,
        factor=2.0,
        precision=6,
    )

    new_content = label_file.read_text(encoding="utf-8").splitlines()
    assert new_content == [
        "0\t2\tA",
        "2\t4\tB",
        "4\t6\tC",
    ]


def test_negative_factor(tmp_path: Path):
    original_content = "0.5\t1.0\tLabel\n"
    label_file = tmp_path / "labels_negative.txt"
    label_file.write_text(original_content, encoding="utf-8")

    audacity_scale_labels.process_file_in_place(
        path=label_file,
        factor=-2.0,
        precision=6,
    )

    new_content = label_file.read_text(encoding="utf-8")
    # (0.5 * -2) = -1, (1.0 * -2) = -2
    assert new_content == "-1\t-2\tLabel\n"
