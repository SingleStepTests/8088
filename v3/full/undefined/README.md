# 8088 V3 Undefined Instruction Tests

This suite tests undefined and reserved instruction encodings on the 8088. All 30,350 tests across 26 MOO 1.2 files were captured and verified by hardware replay on a real 8088, and each relative filename and zero-based test index matches the sister [8086 undefined suite](https://github.com/SingleStepTests/8086/tree/main/v2/full/undefined) so you can compare results directly between the two chips.

| Group | Files | Tests | 8088 clocks | Differences from 8086 | Resources |
| --- | ---: | ---: | ---: | ---: | --- |
| [Core](core/) | 16 | 24,198 | 638,865 | 1,408 | [Index](core/index.csv) · [HTML](core/moo_report.html) · [CSV](core/moo_report.csv) |
| [Cycle-timed TIN](tin_cycle/) | 5 | 3,076 | 335,993 | 245 | [Index](tin_cycle/index.csv) · [HTML](tin_cycle/moo_report.html) · [CSV](tin_cycle/moo_report.csv) |
| [Instruction-timed TIN](tin_instruction/) | 5 | 3,076 | 334,411 | 0 | [Index](tin_instruction/index.csv) · [HTML](tin_instruction/moo_report.html) · [CSV](tin_instruction/moo_report.csv) |

## Running the Tests

The `8C` and `8E` files exercise segment-register selectors 4 through 7, while `8F`, `C6`, and `C7` exercise non-zero ModR/M `reg` fields. The two TIN groups add Trap Flag, `INTR`, and `NMI` activity on top of those five opcodes. In `tin_cycle`, apply the pin levels recorded in `CYCL` at the listed clocks. In `tin_instruction`, assert the requested inputs one clock before the first guest queue read (which falls during prefill if the test starts with a full prefetch queue).

Run all of `BYTS` from a single initialization without resetting the CPU between instructions. In 5,440 core tests, a short setup instruction runs first to prime internal CPU state before the target encoding executes:

- Register forms of `LEA`, `LES`, `LDS`, `FE /2` through `/7`, and far `FF /3` and `/5` start with `MOV AX, [BX]`.
- The 576 memory forms of the `FE` extensions start with `MOV AX, [0200h]`.

Compare the final state after both instructions complete.

## Where the 8088 and 8086 Differ

All 1,408 differences in the core group come from the undefined byte forms of `CALL` and `JMP`. In every case the low byte of the affected register matches the 8086, while the high byte comes out as `FFh` on the 8088. For example, [core/FE.3.MOO.gz](core/FE.3.MOO.gz), test 0 lands at `FF69:4567` on the 8088 compared to `0369:4567` on the 8086.

| Encoding | Register operand | Memory operand |
| --- | --- | --- |
| `FE /2` and `FE /4` | All 512 cases per file agreed | IP differed in all 96 cases per file |
| `FE /3` and `FE /5` | CS differed in all 512 cases per file | CS and IP differed in all 96 cases per file |

In `tin_cycle`, the 8088's narrower bus changes instruction timing relative to the clock-indexed pin inputs. Out of the 245 differences, 117 tests took an `NMI` (vector 2) on the 8086 and a single-step trap (vector 1) on the 8088. Another 128 took the same vector on both processors, with 94 differing only in memory and 34 also differing in `SP` and the recorded exception state.

All 3,076 tests in `tin_instruction` agreed with the 8086 on final registers, memory, and recorded exceptions.

See [differences.csv](differences.csv) for per-test details (affected registers, vectors, and cycle counts), [manifest.csv](manifest.csv) for replay counts and archive hashes, and [Using the Tests](../../../README.md#using-the-tests) for prefetch queue and flag mask handling.
