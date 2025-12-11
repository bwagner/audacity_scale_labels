#!/usr/bin/env python

import argparse
import sys
from pathlib import Path
from typing import Iterable, Iterator, Optional, TextIO

DEFAULT_PRECISION = 6


def format_time(value: float, precision: int = DEFAULT_PRECISION) -> str:
    """Format a float time value nicely for Audacity label files."""
    formatted = f"{value:.{precision}f}"
    # Strip trailing zeros and possible trailing dot
    return formatted.rstrip("0").rstrip(".") or "0"


def scale_label_line(
    line: str,
    factor: float,
    precision: int = DEFAULT_PRECISION,
) -> str:
    """Scale the time columns of a single Audacity label line."""

    # Preserve newline exactly as given
    newline = ""
    if line.endswith("\r\n"):
        newline = "\r\n"
        core = line[:-2]
    elif line.endswith("\n"):
        newline = "\n"
        core = line[:-1]
    else:
        core = line

    if not core.strip():
        return line  # Empty or whitespace-only line unchanged

    parts = core.split("\t")

    # Scale first two columns if they parse as floats
    for idx in (0, 1):
        if idx < len(parts) and parts[idx].strip():
            try:
                original = float(parts[idx])
            except ValueError:
                # Not a numeric field, leave unchanged
                continue
            scaled = original * factor
            parts[idx] = format_time(scaled, precision=precision)

    return "\t".join(parts) + newline


def scale_label_lines(
    lines: Iterable[str],
    factor: float,
    precision: int = DEFAULT_PRECISION,
) -> Iterator[str]:
    """Generator that yields scaled label lines."""
    for line in lines:
        yield scale_label_line(line, factor=factor, precision=precision)


def process_file_in_place(
    path: Path,
    factor: float,
    precision: int = DEFAULT_PRECISION,
) -> None:
    """Read a label file, scale times, and overwrite it."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    scaled_lines = scale_label_lines(lines, factor=factor, precision=precision)
    new_text = "".join(scaled_lines)
    path.write_text(new_text, encoding="utf-8")


def process_stream_to_stream(
    infile: TextIO,
    outfile: TextIO,
    factor: float,
    precision: int = DEFAULT_PRECISION,
) -> None:
    """Stream labels from infile to outfile, scaling times on the fly."""
    for line in scale_label_lines(infile, factor=factor, precision=precision):
        outfile.write(line)


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Scale time indications in an Audacity label file.\n\n"
            "If LABEL_FILE is omitted or '-', read from stdin.\n"
            "Without -o/--output, write to stdout.\n"
            "With -i/--in-place, modify the input file in-place."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "factor",
        type=float,
        help="Multiplicative factor for all time indications.",
    )
    parser.add_argument(
        "label_file",
        nargs="?",
        help="Audacity label file to read. Use '-' or omit to read from stdin.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Optional output file. Defaults to stdout.",
    )
    parser.add_argument(
        "-i",
        "--in-place",
        action="store_true",
        help="Modify the input file in place.",
    )
    parser.add_argument(
        "--precision",
        type=int,
        default=DEFAULT_PRECISION,
        metavar="N",
        help=f"Number of decimal places for times (default: {DEFAULT_PRECISION}).",
    )

    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)

    if args.in_place:
        if not args.label_file or args.label_file == "-":
            print(
                "Error: --in-place requires a real LABEL_FILE (not stdin).",
                file=sys.stderr,
            )
            return 1
        if args.output is not None:
            print(
                "Error: --in-place cannot be combined with --output.",
                file=sys.stderr,
            )
            return 1

        path = Path(args.label_file)
        try:
            process_file_in_place(
                path=path,
                factor=args.factor,
                precision=args.precision,
            )
        except OSError as exc:
            print(f"Error processing {path}: {exc}", file=sys.stderr)
            return 1

        return 0

    # Non in-place: choose input and output streams
    infile: TextIO
    close_infile = False

    if args.label_file is None or args.label_file == "-":
        infile = sys.stdin
    else:
        try:
            infile = Path(args.label_file).open("r", encoding="utf-8")
            close_infile = True
        except OSError as exc:
            print(
                f"Error opening {args.label_file} for reading: {exc}",
                file=sys.stderr,
            )
            return 1

    outfile: TextIO
    close_outfile = False

    if args.output is None:
        outfile = sys.stdout
    else:
        try:
            outfile = Path(args.output).open("w", encoding="utf-8")
            close_outfile = True
        except OSError as exc:
            if close_infile:
                infile.close()
            print(
                f"Error opening {args.output} for writing: {exc}",
                file=sys.stderr,
            )
            return 1

    try:
        process_stream_to_stream(
            infile=infile,
            outfile=outfile,
            factor=args.factor,
            precision=args.precision,
        )
    finally:
        if close_infile:
            infile.close()
        if close_outfile:
            outfile.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
