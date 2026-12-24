# JSON utility scripts

These Python utilities work with the [V2 JSON test suites](../../v2/). Run the examples from the repository root.

## Viewing and extracting tests

```sh
python tools/json/simple_viewer.py --file v2/FA.json.gz --index 0
python tools/json/extract.py v2/FA.json.gz 0 test.json
```

| Script | Purpose |
| --- | --- |
| [simple_viewer.py](simple_viewer.py) | Display one test with hexadecimal values and a table of cycle states. |
| [gui_viewer.py](gui_viewer.py) | Browse tests in a Tkinter window. |
| [extract.py](extract.py) | Write one test to a JSON file by index or hash. |
| [remove.py](remove.py) | Write a copy of a test file with the specified index or hash removed. |
| [subset.py](subset.py) | Copy the first `--limit N` tests or the first `--percent P` percent from each file to a separate directory. |

## Flags and opcode statistics

| Script | Purpose |
| --- | --- |
| [diff_flags.py](diff_flags.py) | Report flag changes in one test file. |
| [diff_flags_dir.py](diff_flags_dir.py) | Summarize flag changes for each file in a directory. |
| [diff_flags_dir2.py](diff_flags_dir2.py) | Print a table of flag changes, skipping tests with exceptions. |
| [find_flags.py](find_flags.py) | Find tests in a plain JSON file where a specified flag changes or stays the same. |
| [opcode_info.py](opcode_info.py) | Summarize opcode statistics and optionally write a CSV report. |
| [opcode_info2.py](opcode_info2.py) | Generate opcode statistics with `--cpu 8088` or `--cpu 286`. |

## Hashes, formatting and comparison

Work on copies when using `addhash.py`, `checkdups.py` or `condense.py`. The first two extract gzip files into the input directory and remove the temporary JSON files. Keep plain and gzipped copies of the same file in separate directories.

| Script | Purpose |
| --- | --- |
| [addhash.py](addhash.py) | Add a SHA-1 hash to each test in place. |
| [checkdups.py](checkdups.py) | Check a test suite for duplicate tests. |
| [condense.py](condense.py) | Rewrite plain JSON test files in a condensed format. |
| [compare_json.py](compare_json.py) | Compare two plain JSON files, ignoring whitespace and object key order. |
| [json2toml.py](json2toml.py) | Convert JSON metadata to TOML. Requires the Python `toml` package. |
