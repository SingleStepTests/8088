#!/usr/bin/env python3
import argparse
import json
import sys
from typing import Any

def load_json(path: str) -> Any:
    """Load JSON from a file and return the parsed Python object."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"Error: failed to parse JSON in {path}: {e}", file=sys.stderr)
        sys.exit(3)

def main():
    parser = argparse.ArgumentParser(
        description="Compare two JSON files for semantic equality (ignoring whitespace/key order)."
    )
    parser.add_argument('file1', help="First JSON file")
    parser.add_argument('file2', help="Second JSON file")
    args = parser.parse_args()

    obj1 = load_json(args.file1)
    obj2 = load_json(args.file2)

    if obj1 == obj2:
        print("The two JSON files are semantically identical.")
        sys.exit(0)
    else:
        print("The two JSON files differ.")
        # Optional: show a simple diff
        print("First file parsed as:", obj1)
        print("Second file parsed as:", obj2)
        sys.exit(1)

if __name__ == '__main__':
    main()