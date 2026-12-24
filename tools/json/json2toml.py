import argparse
import json
import toml
import os

def convert_json_to_toml(json_path: str, toml_path: str) -> None:
    """
    Reads a JSON file, wraps its contents under a [metadata] table,
    converts to TOML format, and writes the result.
    """
    with open(json_path, 'r', encoding='utf-8') as f_json:
        data = json.load(f_json)

    wrapped = {"metadata": data}
    toml_str = toml.dumps(wrapped)

    with open(toml_path, 'w', encoding='utf-8') as f_toml:
        f_toml.write(toml_str)

def main():
    parser = argparse.ArgumentParser(
        description="Convert a JSON file to TOML format, wrapping in [metadata]."
    )
    parser.add_argument(
        "input",
        help="Path to the input JSON file."
    )
    parser.add_argument(
        "-o", "--output",
        help="Path to the output TOML file. Defaults to the input filename with .toml extension."
    )
    args = parser.parse_args()

    input_path = args.input
    if not os.path.isfile(input_path):
        parser.error(f"Input file not found: {input_path}")

    output_path = args.output
    if not output_path:
        base, _ = os.path.splitext(input_path)
        output_path = base + ".toml"

    convert_json_to_toml(input_path, output_path)
    print(f"Conversion complete: '{output_path}' generated.")

if __name__ == "__main__":
    main()