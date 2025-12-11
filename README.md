# audacity_scale_labels.py

Scale the time indications in an Audacity label file by a given factor.

Audacity label files are tab-separated text files with each line typically of the form:

- `start`
- `start<TAB>end`
- `start<TAB>end<TAB>label text`

This tool multiplies the numeric time fields (first and optionally second column) by a given factor and writes the modified labels to stdout, an output file, or back into the input file (in-place).

## Features

- Reads from:
  - a label file path
  - or stdin (when no file is given or `-` is used)
- Writes to:
  - stdout (default)
  - a specified output file
  - or in-place modification of the input file (`-i/--in-place`)
- Preserves:
  - label text
  - line endings (`\n` vs `\r\n`)
  - empty and whitespace-only lines
- Configurable decimal precision for output times.

## Requirements

- Python 3.8+ (no external dependencies)
- Optional: `pytest` for running the tests.

## Installation

Just copy `audacity_scale_labels.py` somewhere on your `PATH`, for example:

```bash
cp audacity_scale_labels.py ~/.local/bin/
chmod +x ~/.local/bin/audacity_scale_labels.py
```

Then you can call it directly as `audacity_scale_labels.py` (depending on your shell setup).

## Usage

Basic syntax:

```bash
python audacity_scale_labels.py FACTOR [LABEL_FILE] [options]
```

- `FACTOR` – float. Multiplicative factor for all time indications.
- `LABEL_FILE` – optional. Path to the Audacity label file, or `-` for stdin.  
  If omitted, input is read from stdin.

### Examples

#### 1. Scale a label file by 2 and write to stdout

```bash
python audacity_scale_labels.py 2.0 labels.txt
```

#### 2. Read from stdin and write to stdout

```bash
cat labels.txt | python audacity_scale_labels.py 0.5
```

or explicitly:

```bash
python audacity_scale_labels.py 0.5 - < labels.txt
```

#### 3. Scale and write to an output file

```bash
python audacity_scale_labels.py 2.0 labels.txt -o labels_scaled.txt
```

#### 4. Modify a file in place

```bash
python audacity_scale_labels.py 1.25 labels.txt -i
```

This overwrites `labels.txt` with the scaled times.

> Note: `--in-place` cannot be combined with `--output` and requires a real file path (not stdin).

#### 5. Control decimal precision

By default, times are printed with up to 6 decimal places, with trailing zeros and a trailing dot stripped.

You can change this with `--precision`:

```bash
python audacity_scale_labels.py 2.0 labels.txt --precision 3
```

For example, `0.123456` with precision 3 becomes `0.123`.

## Behaviour details

- First column (start time) is always considered a time field if it parses as a float.
- Second column (end time), if present and parsable as float, is also scaled.
- Non-numeric values in those positions are left as-is.
- The rest of the columns (e.g., label text) are not modified.

## Testing

Tests are written using `pytest`.

From the project directory (where `test_audacity_scale_labels.py` and `audacity_scale_labels.py` live), run:

```bash
pytest
```

This will run unit tests for:

- `format_time`
- `scale_label_line`
- `scale_label_lines`
- `process_file_in_place`

## Exit codes

- `0` – success
- `1` – error (e.g., I/O errors, invalid options)

## License

This project is licensed under the MIT License – see the [LICENSE](LICENSE) file for details.
