#!/usr/bin/env python3

# MIT License
#
# Copyright (c) 2025 Daniel Balsom
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import argparse
import gzip
import os
import shutil
import sys
import tempfile
from contextlib import suppress


SKIP_NAMES = {"metadata.json", "readme.md"}

def gzip_one_file(src_path: str, force: bool = False) -> str:
    """Publish a complete gzip archive in the source directory."""
    dst_path = src_path + ".gz"
    directory = os.path.dirname(src_path) or "."

    with open(src_path, "rb") as src:
        mtime = int(os.fstat(src.fileno()).st_mtime)
        
        # The gzip header stores seconds since 1970 in an unsigned 32-bit field.
        if not 0 <= mtime <= 0xFFFFFFFF:
            mtime = 0
        
        tmp = tempfile.NamedTemporaryFile(dir=directory, delete=False)

        try:
            with tmp, gzip.GzipFile(
                filename=os.path.basename(src_path),
                mode="wb",
                fileobj=tmp,
                compresslevel=9,
                mtime=mtime,
            ) as archive:
                shutil.copyfileobj(src, archive)

            if os.path.getsize(tmp.name) == 0:
                raise OSError("Temporary gzip output is empty")

            # A competing writer may have created the archive during compression.
            # On Windows rename refuses to overwrite; POSIX needs a hard link.
            if force:
                os.replace(tmp.name, dst_path)
            elif os.name == "nt":
                os.rename(tmp.name, dst_path)
            else:
                os.link(tmp.name, dst_path)
        finally:
            with suppress(FileNotFoundError):
                os.remove(tmp.name)
    return dst_path

def gzip_files_in_directory(
    dir_path: str, remove_original: bool = False, force: bool = False
) -> int:
    try:
        filenames = os.listdir(dir_path)
    except OSError as error:
        print(f"Cannot read directory '{dir_path}': {error}", file=sys.stderr)
        return 1

    exit_code = 0
    for filename in filenames:
        filepath = os.path.join(dir_path, filename)
        if filename.lower() in SKIP_NAMES or filename.lower().endswith(".gz"):
            continue
        if not os.path.isfile(filepath):
            continue

        gz_path = filepath + ".gz"
        if not force and os.path.lexists(gz_path):
            print(f"Skip: {filename} (found existing {filename}.gz)")
            try:
                if os.path.getsize(gz_path) == 0:
                    print(f"Warning: '{gz_path}' is empty. Use --force to replace it.", file=sys.stderr)
            except OSError as error:
                print(f"Warning: cannot inspect '{gz_path}': {error}", file=sys.stderr)
            continue

        try:
            created_gz = gzip_one_file(filepath, force=force)
        except Exception as error:
            print(f"Error gzipping '{filename}': {error}", file=sys.stderr)
            exit_code = 1
            continue

        print(f"Gzipped {filename} -> {os.path.basename(created_gz)}")
        if remove_original:
            try:
                os.remove(filepath)
                print(f"Removed original: {filename}")
            except OSError as error:
                print(f"Archive created but could not remove '{filename}': {error}", file=sys.stderr)
                exit_code = 1

    return exit_code

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Gzip files in one directory. Skip subdirectories, .gz files, metadata.json and README.md."
    )
    parser.add_argument("directory", help="Directory containing the files to compress")
    parser.add_argument("--force", action="store_true", help="Replace existing gzip archives")
    parser.add_argument(
        "--remove", action="store_true",
        help="Delete each original only after successfully creating its archive",
    )
    return parser.parse_args(argv)

def main():
    args = parse_args()
    sys.exit(gzip_files_in_directory(args.directory, remove_original=args.remove, force=args.force))

if __name__ == "__main__":
    main()
