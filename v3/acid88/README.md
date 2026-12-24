# Acid88

Andrew Jenner (reenigne) originally wrote [Acid88](https://github.com/reenigne/reenigne/tree/474aced6e6decd8149972fa517e0e732841f94f8/8088/acid88) to test the timing of his cycle-accurate emulator, [XTCE](https://github.com/reenigne/reenigne/tree/master/8088/xtce). The test suite exercises several interesting edge cases surrounding prefetch policy delays and other BIU edge cases on the 8088.

The original test runs as a COM file (`acid88.com`) on a real system, and therefore the calibrated timings must include cycles lost to DRAM refresh.

The Acid88 test suite here attempts to formalize the 623 generated test cases from [Acid88 v1.2](https://www.reenigne.org/software/acid88.zip) as separate tests in MOO format.

The file contains all 623 cases in the original order. Use the same zero-based index in the MOO file or on the Acid88 command line.

| MOO 1.2 file                     | Tests | Recorded clocks |
| -------------------------------- | ----: | --------------: |
| [acid88.MOO.gz](./acid88.MOO.gz) |   623 |         151,988 |

The tests were captured on the same `AMD D8088-2` as the main v3 suites, using the standard [ArduinoX86](https://github.com/dbalsom/arduinoX86) test harness. Each test starts with an empty queue. 

Execution of the Acid88 test suite requires a microcoded, cycle-accurate emulator with accurate prefetch and BIU emulation. It is hopeless to attempt without one. Consider this the 'final boss' of your emaultion journey.

## Using the Tests

Load the registers and RAM from `INIT` and start with an empty queue at `10A7:000B`. Serve every instruction fetch and memory read from RAM, applying writes as the CPU makes them. Replay the pin levels in `CYCL` from clock 0, including `READY`, and emulate the resulting wait states.

The `FLAGS` mask is `FFFFh` for a strict comparison with this processor, including undefined flags. If you are running Acid88 you should be at a point where you can validate all the flags without crying about it. See [8088 Undefined Flags](../../docs/undefined_flags.md).

All 623 tests were replayed on the same CPU from the saved file and matched the recorded registers, memory writes, exceptions and cycles.

## Test sequence

The first instruction in every test is `JMP FAR [CS:0800h]` (`2E FF 2E 00 08`). It sets up the internal effective address used by the undocumented register form of `LES` in [acid88.MOO.gz](./acid88.MOO.gz), test 217 and [acid88.MOO.gz](./acid88.MOO.gz), test 218. Starting directly at the jump target skips that setup.

| MOO clocks | Execution                                                                                                                                                     |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0–50       | Fetch and execute the entry jump at `10A7:000B`. Read the far pointer `00 00 A8 10` from `10A7:0800` (physical `11270h`). The queue flush occurs at clock 49. |
| 51 onward  | Fetch again at `10A8:0000` and run the preamble, queue filler, NOP pattern, relocated test bytes and final `EB 00`.                                           |

The jump and the body are contiguous in physical RAM and in `BYTS`. The CPU prefetches the first two body bytes before the jump takes effect, then discards them. Keep the CPU and bus running across the jump. See [acid88.MOO.gz](./acid88.MOO.gz), test 573 ([timing diagram](./acid88_573.html)) for the pointer reads and queue flush.

The byte immediately after the final `EB 00` is a `NOP` (`90h`) stored in `INIT` RAM. Every fetch from this address reads the same byte, including speculative fetches before the jump. Stop at the last clock in `CYCL`, before the CPU consumes the `NOP`.

Some far transfers execute `INT 3` at physical address `FFF70h`. The required bytes of the interrupt handler and vector are in `INIT`.

The suite replays the `READY` and `INTR` levels from XTCE cycle captures of `acid88` execution, including the effects of refresh in all 128 cases with refresh enabled. Eight `WAIT` cases also hold `TEST` high. No actual DMA transfers occur, only `READY` arbitration is performed.

[acid88.MOO.gz](./acid88.MOO.gz), test 289 and [acid88.MOO.gz](./acid88.MOO.gz), test 292 have no matching XTCE cycle log. Both run with `READY` high.

Align the XTCE logs to the first post-jump fetch at MOO clock 51. The 621 matching logs agree on clock count, queue status and the recorded `READY` and `INTR` levels over the common interval. Acid88's calibrated timer count includes work outside the capture. Use the MOO clock count for comparison with these tests.

## I/O reads

Return `FFh` for every byte read from an I/O port in the suite. A word read returns `FFFFh`. The suite includes one wait state per byte read.

Acid88 checks elapsed time only. The input byte also affects `AX` and can affect `FLAGS` when `ADD AL,0` follows `IN`. The suite uses a fixed value so consumers can reproduce the recorded state without emulating the XT peripherals. The [case index](./index.csv) preserves the original XTCE values in `xtce_io_reads`.

## Case index

The [case index](./index.csv) follows the order of `rearrange/tests_rearranged.bin` used by `acid88.asm`. It lists the original fields before relocation, the test offset, XTCE trace filename, port reads, the recorded clock count and the MOO test hash. `full_clocks` includes the 51 entry clocks. `test_ip_hex` remains relative to `10A8:0000`. `source_clocks_u16` is the raw 16-bit value from the source table. The queue filler values 0, 1 and 2 select a multiply, a shift or no filler. The NOP pattern number selects the sequence in the assembler source.
