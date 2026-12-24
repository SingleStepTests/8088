#!/usr/bin/env python3
"""
Display summary of flag changes per opcode for all JSON test files in a directory.
"""
import json
import sys
import gzip
from pathlib import Path

# Intel 8088 flags by bit position (bit0 = CF, bit1 = R, bit2 = PF, bit3 = R, ...)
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
    "R"   # Reserved    (bit 15)
]

# Opcodes that legitimately modify the direction flag: FC (CLD), FD (STD)
D_DIRECTION_OPCODES = {0xFC, 0xFD}

# Which bits to show in the 8-character summary (O, D, I, S, Z, A, P, C)
SHORT_BITS  = [11, 10, 9, 7, 6, 4, 2, 0]
SHORT_NAMES = [FLAGS_8088[i] for i in SHORT_BITS]

def make_flag_str(changed_flags):
    """
    Build an 8-character summary string.  Each position corresponds to one of SHORT_NAMES;
    if that flag was changed (included in changed_flags), show its letter, otherwise a dot.
    """
    return ''.join(name if name in changed_flags else '.' for name in SHORT_NAMES)


def compare_flags(initial: int, final: int):
    """
    Compare two 16-bit flag-words and return three lists:
      - flags cleared  (1→0)
      - flags set      (0→1)
      - flags unchanged
    Reserved bits ('R') are skipped.
    """
    cleared, set_, same = [], [], []
    for bit, name in enumerate(FLAGS_8088):
        if name == 'R':
            continue
        init_bit  = (initial >> bit) & 1
        final_bit = (final   >> bit) & 1
        if init_bit != final_bit:
            (set_ if final_bit else cleared).append(name)
        else:
            same.append(name)
    return cleared, set_, same

def process_file(path: Path):
    """
    Read a single JSON (or .json.gz) test file, accumulate flag-change data,
    validate direction-flag modifications, and print a one-line summary.
    """
    # Prepare trackers for each *unique* non-reserved flag
    tracked = [f for f in FLAGS_8088 if f != 'R']
    seen_set       = {f: False for f in tracked}
    seen_cleared   = {f: False for f in tracked}
    seen_modified  = {f: False for f in tracked}
    always_set     = {f: True  for f in tracked}
    always_cleared = {f: True  for f in tracked}

    # Open JSON or gzipped JSON
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as fh:
        data = json.load(fh)

    if not isinstance(data, list):
        print(f"Skipping {path.name}: not a JSON array.")
        return

    for item in data:
        
        # Skip test if there's an 'exception' key
        if 'exception' in item:
            continue

        raw_ini = item['initial']['regs']['flags']
        raw_fin = item['final']['regs'].get('flags', raw_ini)
        # Coerce to int (string or numeric)
        initial = raw_ini if isinstance(raw_ini, int) else int(raw_ini, 0)
        final   = raw_fin if isinstance(raw_fin, int) else int(raw_fin, 0)

        cleared, set_, same = compare_flags(initial, final)

        # Validate direction-flag ('d') changes
        if 'd' in cleared or 'd' in set_:
            # opcode is first byte in the 'bytes' list
            opcode = item.get('bytes', [None])[0]
            if opcode not in D_DIRECTION_OPCODES:
                idx = item.get('idx', '<unknown>')
                print(f"Error: test idx {idx} in {path.name} modified 'd' but opcode 0x{opcode:02X} is not FC/FD.")

        # Mark which flags were ever set/cleared/modified
        for f in set_:
            seen_set[f] = True
            seen_modified[f] = True
        for f in cleared:
            seen_cleared[f] = True
            seen_modified[f] = True

        # Update always_set/always_cleared: if ever opposite, flip to False
        for f in tracked:
            if f in set_:
                always_cleared[f] = False
            elif f in cleared:
                always_set[f] = False
            else:
                # unchanged: if initial was 1, can’t be always_cleared; if 0, can’t be always_set
                bitpos = FLAGS_8088.index(f)
                if (initial >> bitpos) & 1:
                    always_cleared[f] = False
                else:
                    always_set[f] = False

    # Build final lists
    final_set      = [f for f,v in seen_set.items()      if v]
    final_cleared  = [f for f,v in seen_cleared.items()  if v]
    final_mod      = [f for f,v in seen_modified.items() if v]
    always_s       = [f for f,v in always_set.items()     if v and f in final_mod]
    always_c       = [f for f,v in always_cleared.items() if v and f in final_mod]

    # One-line summary
    row = f"{path.name:<16}  " \
        f"{make_flag_str(final_set):<8}  " \
        f"{make_flag_str(final_cleared):<8}  " \
        f"{make_flag_str(final_mod):<8}  " \
        f"{make_flag_str(always_s):<8}  " \
        f"{make_flag_str(always_c):<8}"
    print(row)


def print_header():
    print(f"{'File':<16}  {'Set':<8}  {'Cleared':<8}  {'Modified':<8}  {'AlwaysS':<8}  {'AlwaysC':<8}")

def process_directory(directory: str):
    print_header()
    for p in Path(directory).iterdir():
        if p.is_file() and p.suffix in ('.json', '.gz'):
            process_file(p)


def main():
    if len(sys.argv) != 2:
        print("Usage: python diff_flags_dir2.py <directory>")
        sys.exit(1)
    process_directory(sys.argv[1])


if __name__ == '__main__':
    main()
