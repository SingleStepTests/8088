#!/usr/bin/env python3
import argparse
import json
import sys
from typing import List, Dict

# 8088 flag names by bit position
FLAGS_8088 = [
    "c",  # Carry Flag (bit 0)
    "R",  # Reserved    (bit 1)
    "p",  # Parity Flag (bit 2)
    "R",  # Reserved    (bit 3)
    "a",  # Aux Carry   (bit 4)
    "R",  # Reserved    (bit 5)
    "z",  # Zero Flag   (bit 6)
    "s",  # Sign Flag   (bit 7)
    "t",  # Trap Flag   (bit 8)
    "i",  # Interrupt   (bit 9)
    "d",  # Direction   (bit 10)
    "o",  # Overflow    (bit 11)
    "R",  # Reserved    (bit 12)
    "R",  # Reserved    (bit 13)
    "R",  # Reserved    (bit 14)
    "R",  # Reserved    (bit 15)
]

def build_flag_map(flags: List[str]) -> Dict[str, int]:
    """Map each non-reserved flag character to its bit position."""
    return {ch: idx for idx, ch in enumerate(flags) if ch != "R"}

def parse_args():
    p = argparse.ArgumentParser(
        description="Find tests where a given 8088 flag transitions or remains the same."
    )
    grp = p.add_mutually_exclusive_group(required=True)
    grp.add_argument("-set",      metavar="FLAG", help="find tests that set this flag (0→1)")
    grp.add_argument("-clear",    metavar="FLAG", help="find tests that clear this flag (1→0)")
    grp.add_argument("-notset",   metavar="FLAG", help="find tests where flag is 0→0")
    grp.add_argument("-notclear", metavar="FLAG", help="find tests where flag is 1→1")
    p.add_argument("infile", help="path to JSON tests file")
    if len(sys.argv) == 1:
        p.print_help(sys.stderr)
        sys.exit(1)
    return p.parse_args()

def load_tests(path: str):
    try:
        with open(path, "r") as f:
            data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("top‐level JSON is not an array")
            return data
    except Exception as e:
        sys.exit(f"Error loading JSON from {path}: {e}")

def main():
    args = parse_args()
    # Determine mode and the flag character
    if args.set:
        mode, flag_char = "set", args.set
    elif args.clear:
        mode, flag_char = "clear", args.clear
    elif args.notset:
        mode, flag_char = "notset", args.notset
    else:  # args.notclear
        mode, flag_char = "notclear", args.notclear

    flag_map = build_flag_map(FLAGS_8088)
    if flag_char not in flag_map:
        sys.exit(f"Unknown or reserved flag '{flag_char}'. Valid flags: {', '.join(sorted(flag_map.keys()))}")

    bitpos = flag_map[flag_char]
    mask = 1 << bitpos

    tests = load_tests(args.infile)
    hits = []

    for test in tests:
        idx = test.get("idx", None)
        regs_i = test.get("initial", {}).get("regs", {})
        regs_f = test.get("final",   {}).get("regs", {})
        if "flags" not in regs_i or "flags" not in regs_f:
            continue

        init_f = regs_i["flags"]
        fin_f  = regs_f["flags"]

        if mode == "set":
            if not (init_f & mask) and (fin_f & mask):
                hits.append(idx)
        elif mode == "clear":
            if (init_f & mask) and not (fin_f & mask):
                hits.append(idx)
        elif mode == "notset":
            if not (init_f & mask) and not (fin_f & mask):
                hits.append(idx)
        else:  # notclear
            if (init_f & mask) and (fin_f & mask):
                hits.append(idx)

    for i in hits:
        print(i)

if __name__ == "__main__":
    main()