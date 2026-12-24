# AMD 8088 V3 minimal undefined tests

**1,058 tests in 26 MOO 1.2 files, covering 59,160 clocks.**
The [8086 minimal suite](https://github.com/SingleStepTests/8086/tree/main/v2/minimal/undefined)
determines which cases run and in what order. Each result comes from a
hardware capture that passed replay in the [full 8088 suite](../../full/undefined/README.md).

| Group | Files | Tests | 8088 clocks | Differences from 8086 | Resources |
| --- | ---: | ---: | ---: | ---: | --- |
| [core](core/) | 16 | 640 | 22,274 | 112 | [Index](core/index.csv) · [HTML](core/moo_report.html) · [CSV](core/moo_report.csv) |
| [tin_cycle](tin_cycle/) | 5 | 216 | 20,927 | 36 | [Index](tin_cycle/index.csv) · [HTML](tin_cycle/moo_report.html) · [CSV](tin_cycle/moo_report.csv) |
| [tin_instruction](tin_instruction/) | 5 | 202 | 15,959 | 0 | [Index](tin_instruction/index.csv) · [HTML](tin_instruction/moo_report.html) · [CSV](tin_instruction/moo_report.csv) |

## Running the cases

Execute the entire `BYTS` sequence from a single initialization. In 448
core cases a preceding `MOV` prepares the state for the next instruction.
All 112 core differences are in `FE /2` through `FE /5`. The
[full suite guide](../../full/undefined/README.md#where-the-processors-differ)
explains the high byte of CS and IP in these transfers.

For timed inputs follow the [8088 replay instructions](../../../README.md#using-the-tests).
For the other six groups, see the [main minimal suite](../README.md).

## Tracing a test back to its capture

Match the 8086 minimal test by filename and zero-based test number.
Use [selection.csv](selection.csv) for the full-file index and hashes.
For example, [core/8C.MOO.gz](core/8C.MOO.gz), test 0 is [v3/full/undefined/core/8C.MOO.gz](../../full/undefined/core/8C.MOO.gz), test 46. Only the file counts, test numbers and dependent
hashes change when the 8088 records are repacked.

The [manifest](manifest.csv) lists archive hashes and clock counts.
The [comparison](differences.csv) uses the minimal test numbers and hashes.
This selection preserves the 8086 inputs. It may omit behaviors specific
to the 8088, especially when interrupt timing matters.
