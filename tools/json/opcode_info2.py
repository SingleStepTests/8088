#!/usr/bin/env python3
# opcode_info2.py
#
# Given either an input file or directory, computes a CSV of opcode statistics
# including cycle counts, and registers and flags changed

import sys
import os
import gzip
import json
import re
import csv
import argparse

from collections import Counter

# Define the flags of the Intel 8088 CPU by their bit positions
FLAGS_8088 = [
    "c", "R", "p", "R", "a", "R", "z", "s",
    "t", "i", "d", "o", "R", "R", "R", "R"
]

FLAGS_SHORT = ["o", "d", "i", "s", "z", "a", "p", "c"]

def make_flag_str(flag_list):
    return ''.join(flag if flag in flag_list else '.' for flag in FLAGS_SHORT)

def strip_prefixes(arr):
    prefixes = {0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65, 0xF0, 0xF2, 0xF3}
    for i, v in enumerate(arr):
        if v not in prefixes:
            return arr[i:]
    return []

def min_max_keys(d):
    keys = [k for k, v in d.items() if v > 0]
    return (min(keys), max(keys)) if keys else (0, 0)

def sort_flag_list(flags):
    order = 'odiszapc'
    return sorted(flags, key=lambda x: order.find(x) if x in order else 99)

def detect_exceptions(mem_list, cpu_type="8088"):
    ivt_reads = set(a for a in mem_list if a < 0x400)
    found = []
    for vec in range(256):
        base = vec * 4
        if cpu_type == "8088":
            if all((base + i) in ivt_reads for i in range(4)):
                found.append(vec)
        elif cpu_type == "286":
            if (base in ivt_reads) and ((base + 2) in ivt_reads):
                found.append(vec)
    return found

class OpcodeInfo:
    def __init__(self, test_data, base, extension=None, cpu_type="8088"):
        self.op_data = test_data
        self.opcode = base
        self.extension = extension
        self.cpu_type = cpu_type

        self.b_idx = 7 if cpu_type == "8088" else 6
        self.t_idx = 8 if cpu_type == "8088" else 8
        self.write_cycle = "T3" if cpu_type == "8088" else "Tc"
        self.stats = {}

    def format_opcode(self):
        out_string = f"{self.opcode:02X}"
        if self.extension is not None and self.extension != -1:
            out_string += f".{self.extension}"
        return out_string
    
    def get_extension(self):
        if self.extension is not None and self.extension != -1:
            return self.extension
        return "0"

    def process(self):
        stripped = strip_prefixes(self.op_data[0]['bytes'])
        if not stripped:
            raise ValueError("Invalid opcode")
        self.stats['opcode'] = hex(stripped[0])[2:]
        self.stats['op_ext'] = self.get_extension()
        self.stats['mnemonic'] = self.mnemonic()
        self.stats['total'] = len(self.op_data)
        self.stats['exceptions'] = self.all_exceptions()
        self.stats['exceptions_seen'] = self.exceptions_seen
        self.stats['cycles_hist'] = self.cycle_stats()
        self.stats['min_cycles'], self.stats['max_cycles'] = min_max_keys(self.stats['cycles_hist'])
        self.stats['regschanged'] = sorted(self.registers_changed())
        f, fh, nf, nfh = self.all_fetches()
        self.stats.update(dict(fetches=f, fetches_hist=fh, next_fetches=nf, next_fetches_hist=nfh))
        r, rh = self.all_reads()
        w, wh = self.all_writes()
        self.stats.update(dict(mem_reads=r, mem_reads_hist=rh, mem_writes=w, mem_writes_hist=wh))
        self.stats['avg_next_fetches'] = nf / len(self.op_data)
        self.stats['min_reads'], self.stats['max_reads'] = min_max_keys(rh)
        self.stats['min_writes'], self.stats['max_writes'] = min_max_keys(wh)
        self.stats['min_fetches'], self.stats['max_fetches'] = min_max_keys(fh)
        self.stats['min_next_fetches'], self.stats['max_next_fetches'] = min_max_keys(nfh)
        m, c, ac, s, aset = self.all_flags()
        self.stats['modified_flags'] = sort_flag_list(m)
        self.stats['cleared_flags'] = sort_flag_list(c)
        self.stats['always_cleared_flags'] = sort_flag_list(ac)
        self.stats['set_flags'] = sort_flag_list(s)
        self.stats['always_set_flags'] = sort_flag_list(aset)

    def results(self):
        return self.stats

    def all_exceptions(self):
        seen = set()
        count = 0
        for test in self.op_data:
            if 'exception' in test and 'number' in test['exception']:
                seen.add(test['exception']['number'])
                count += 1
        self.exceptions_seen = sorted(seen)
        return count

    def cycle_stats(self):
        return Counter(len(t['cycles']) for t in self.op_data)

    def registers_changed(self):
        changed = set()
        for t in self.op_data:
            changed.update(k for k in t['final']['regs'].keys() if k not in ('ip', 'flags'))
        return list(changed)

    def test_fetches(self, t):
        f = 0
        if self.cpu_type == "8088":
          in_fetch = t['cycles'][0][2] == "CS"
        else:
          in_fetch = True; # 286 starts with fetch
        for cyc in t['cycles']:
            if cyc[self.b_idx] == "CODE": 
                in_fetch = True
            elif cyc[self.b_idx] != "PASV": 
                in_fetch = False
            if in_fetch and cyc[self.t_idx] == self.write_cycle: f += 1
        return f

    def test_read_addrs(self, t):
        r = []
        in_memr = False
        for cyc in t['cycles']:
            if cyc[self.b_idx] == "MEMR": in_memr = True
            elif cyc[self.b_idx] != "PASV": in_memr = False
            if in_memr and cyc[self.t_idx] == self.write_cycle: r.append(cyc[1])
        return r

    def test_reads(self, t):
        r = 0
        in_read = False
        for cyc in t['cycles']:
            if cyc[self.b_idx] == "MEMW": 
                in_read = True
            elif cyc[self.b_idx] != "PASV": 
                in_read = False
            if in_read and cyc[self.t_idx] == self.write_cycle: r += 1
        return r

    def test_writes(self, t):
        w = 0
        in_write = False
        for cyc in t['cycles']:
            if cyc[self.b_idx] == "MEMW": 
                in_write = True
            elif cyc[self.b_idx] != "PASV": 
                in_write = False
            if in_write and cyc[self.t_idx] == self.write_cycle: w += 1
        return w

    def all_fetches(self):
        total, nextf = 0, 0
        fhist, nfhist = Counter(), Counter()
        for t in self.op_data:
            f = self.test_fetches(t)
            nf = f - (len(t['bytes']) - 1) - 1
            nf = max(0, nf)
            total += f
            nextf += nf
            fhist[f] += 1
            nfhist[nf] += 1
        return total, fhist, nextf, nfhist

    def all_reads(self):
        hist = Counter()
        total = 0
        for t in self.op_data:
            r = self.test_reads(t)
            hist[r] += 1
            total += r
        return total, hist

    def all_writes(self):
        hist = Counter()
        total = 0
        for t in self.op_data:
            w = self.test_writes(t)
            hist[w] += 1
            total += w
        return total, hist
    
    def mnemonic(self):
        """
        Return the first‐word (mnemonic) that appears most often in self.op_data['name'].
        Optionally skip any in exclude_prefixes (e.g. ['rep','lock']).
        """
        exclude = set(["(bad)", "lock", "rep", "repne", "repe"] or ())
        cnt = Counter()

        for t in self.op_data:
            name = t.get('name')
            if not name:
                continue
            first = name.split()[0]
            if first in exclude:
                continue
            cnt[first] += 1

        if not cnt:
            return None
        # most_common returns [(item, count), …]
        return cnt.most_common(1)[0][0]

    def all_flags(self):
        mod, setf, clrf = {}, {}, {}
        aset, aclr = {}, {}
        for f in FLAGS_8088:
            mod[f] = setf[f] = clrf[f] = False
            aset[f] = aclr[f] = True
        for t in self.op_data:
            if 'exception' in t:
                continue
            i, f = get_flags_from_state(t)
            m, c, s, _ = compare_flags(i, f)
            final = get_flag_states_from_flags(f)
            for fl in c: mod[fl] = clrf[fl] = True
            for fl in s: mod[fl] = setf[fl] = True
            for fl in FLAGS_8088:
                if final[fl] == '0': aset[fl] = False
                if final[fl] == '1': aclr[fl] = False
        return ([k for k,v in mod.items() if v],
                [k for k,v in clrf.items() if v],
                [k for k,v in aclr.items() if v and mod[k]],
                [k for k,v in setf.items() if v],
                [k for k,v in aset.items() if v and mod[k]])

def get_flags_from_state(test_obj):
    ini = test_obj['initial']['regs']['flags']
    final = test_obj['final']['regs'].get('flags', ini)
    return (ini, final)

def compare_flags(initial_flags, final_flags):
    ibin = format(initial_flags, '016b')
    fbin = format(final_flags, '016b')
    cleared = [FLAGS_8088[i] for i in range(16) if ibin[15-i] != fbin[15-i] and fbin[15-i] != '1']
    setf = [FLAGS_8088[i] for i in range(16) if ibin[15-i] != fbin[15-i] and fbin[15-i] != '0']
    modified = [FLAGS_8088[i] for i in range(16) if ibin[15-i] != fbin[15-i] and FLAGS_8088[i] != 'R']
    unmodified = [FLAGS_8088[i] for i in range(16) if ibin[15-i] == fbin[15-i] and FLAGS_8088[i] != 'R']
    return (modified, cleared, setf, unmodified)

def get_flag_states_from_flags(f):
    bits = format(f, '016b')
    return {FLAGS_8088[i]: bits[15-i] for i in range(16)}

def read_json_from_gzip(filename):
    if not (filename.endswith('.json') or filename.endswith('.json.gz') or filename.endswith('.gz')):
        print(f"Skipping unsupported file: {filename}")
        return None

    try:
        with (gzip.open(filename, 'rt') if filename.endswith('.gz') else open(filename, 'r')) as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading file {filename}: {e}")
        return None
    
def format_flags(chars):
    return ''.join(c if c in chars else '.' for c in 'odiszapc')

def parse_filename(path):
    base = os.path.basename(path)
    b = int(base[:2], 16)
    parts = base.split('.')
    if len(parts) >= 2 and parts[1].isdigit():
        return b, int(parts[1])
    return b, -1

def is_valid_filename(name):
    return re.match(r'^[0-9a-fA-F]{2}(\.[0-7])?', name) is not None

def process_file(filename, cpu):
    json_data = read_json_from_gzip(filename)
    b, s = parse_filename(filename)
    oi = OpcodeInfo(json_data, b, s, cpu)
    oi.process()
    print(json.dumps(oi.results(), indent=2))

def process_directory(path, out_csv=None, cpu="8088", dump_json=False):
    results = []

    if dump_json:
      print("[")

    files = sorted([f for f in os.listdir(path) if is_valid_filename(f)], key=parse_filename)
    for fname in files:
        full = os.path.join(path, fname)
        data = read_json_from_gzip(full)
        if data is None:
          continue
        base, suf = parse_filename(fname)
        if not dump_json:
            print(f"Processing {fname}...")
        oi = OpcodeInfo(data, base, suf, cpu)
        oi.process()
        res = oi.results()
        results.append(res)
        if dump_json:
          print(json.dumps(res, indent=2) + ",")

    if dump_json:
      print("]")

    if out_csv:
        with open(out_csv, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'op', 'ext', 'mnem', 'total','min_cycles','max_cycles','regschanged','ivt_hits','exceptions_seen',
                'min_reads','max_reads','min_writes','max_writes',
                'min_fetches','max_fetches','min_next_fetches','max_next_fetches','avg_next_fetches',
                'f_mod','f_set','f_clr'])
            writer.writeheader()
            for r in results:
                writer.writerow({
                    'op': r['opcode'].upper(),
                    'ext': r['op_ext'],
                    'mnem': r['mnemonic'],
                    'total': r['total'],
                    'min_cycles': r['min_cycles'],
                    'max_cycles': r['max_cycles'],
                    'regschanged': ','.join(r['regschanged']),
                    'ivt_hits': r['exceptions'],
                    'exceptions_seen': ','.join(map(str, r['exceptions_seen'])),
                    'min_reads': r['min_reads'],
                    'max_reads': r['max_reads'],
                    'min_writes': r['min_writes'],
                    'max_writes': r['max_writes'],
                    'min_fetches': r['min_fetches'],
                    'max_fetches': r['max_fetches'],
                    'min_next_fetches': r['min_next_fetches'],
                    'max_next_fetches': r['max_next_fetches'],
                    'avg_next_fetches': r['avg_next_fetches'],
                    'f_mod': format_flags(r['modified_flags']),
                    'f_set': format_flags(r['always_set_flags']),
                    'f_clr': format_flags(r['always_cleared_flags']),
                })

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", help="Input file or directory")
    parser.add_argument("csv", nargs='?', help="Optional CSV output")
    parser.add_argument("--cpu", choices=["8088", "286"], default="8088", help="CPU type")
    args = parser.parse_args()

    if os.path.isfile(args.path):
        process_file(args.path, args.cpu)
    elif os.path.isdir(args.path):
        process_directory(args.path, args.csv, args.cpu)
    else:
        print("Invalid input path.")
        sys.exit(1)

if __name__ == '__main__':
    main()
