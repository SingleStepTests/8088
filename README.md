# 8088 V3

This is a set of 8088 CPU tests produced by [Daniel Balsom](https://github.com/dbalsom) using the [ArduinoX86](https://github.com/dbalsom/arduinoX86) interface and test generator.


## Check out the interactive [8088 CPU Test Explorer!](https://singlesteptests.github.io/8088/)
<a href="./img/browser-screenshot-01.png"><img src="./img/browser-screenshot-01.png" alt="8088 CPU Test Explorer screenshot" width="66%"></a>

## Directory Index

| Directory                                             | Description                                                                                             |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| [v2](./v2/)                                           | Version 2.0.1 of the 8088 test suite in JSON format.                                                    |
| [v2_binary](./v2_binary/)                             | Version 2.0.1 of the 8088 test suite in binary MOO 1.0 format.                                          |
| [v3/full/core](./v3/full/core/)                       | Version 3 of the main test suite in binary MOO 1.2 format.                                              |
| [v3/full/tin_cycle](./v3/full/tin_cycle/)             | A test suite for cycle-accurate emulators that exercises the trap flag and the INTR and NMI pins.       |
| [v3/full/tin_instruction](./v3/full/tin_instruction/) | A test suite for instruction-accurate emulators that exercises the trap flag and the INTR and NMI pins. |
| [v3/full/tin_rep_prefix](./v3/full/tin_rep_prefix/)   | A test suite that exercises various REP-prefixed string instructions.                                   |
| [v3/full/tin_halt_tf](./v3/full/tin_halt_tf/)         | HLT pairs with initial or POPF-loaded TF.                                                               |
| [v3/full/wait](./v3/full/wait/)                       | WAIT with scheduled TEST, TF, INTR and NMI coverage.                                                    |
| [v3/full/supplemental](./v3/full/supplemental/)       | ADD followed by DAS, plus shifts and rotates with large CL values.                                      |
| [v3/full/undefined](./v3/full/undefined/)             | Reserved ModR/M fields, undefined operands and timed inputs.                                            |
| [v3/minimal](./v3/minimal/)                           | Selected tests from all six groups under v3, in 8086 minimal order.                                     |
| [v3/minimal/undefined](./v3/minimal/undefined/)       | Selected undefined encodings and timed inputs, in 8086 minimal order.                                   |
| [v3/acid88](./v3/acid88/README.md)                    | Captures of reenigne's 623 Acid88 timing tests on a D8088-2.                                            |
| [v3/8088mph](./v3/8088mph/README.md)                  | The 8088 MPH CPU test with IBM XT refresh timing and the timed body alone without wait states.          |

## Current version: 3.1

> [!NOTE]
> The v1 test suite was forcibly purged from Git history to reduce the disk space required for a fresh checkout. Deleting the files alone would have left the old tests in every full clone. Before adding v3, the rewrite reduced a fresh clone with its working tree from **3.88 GiB to 2.42 GiB**, saving **1.46 GiB (37.6%)**.
>
> The v1 suite has been preserved as a binary release if you still wish to download it.

## Differences from V2

- **File format.** V3 is encoded as MOO 1.2. No external metadata is required; read the flag mask from each test's `FINA/RMSK` chunk.
- **Coverage.** V3 significantly improves test coverage, adding tests for `LOCK`, `HLT`, `WAIT` and dedicated tests for traps, hardware interrupts and interrupted string instructions.

## Test Suite Statistics

Each row counts the test files in that directory, the number of tests represented, and the total number of CPU cycles represented.

| Directory                                             | Test files |         Tests |          Cycles |
| ----------------------------------------------------- | ---------: | ------------: | --------------: |
| [v2](./v2/)                                           |        323 |     3,007,000 |      84,150,872 |
| [v2_binary](./v2_binary/)                             |        323 |     3,007,000 |      84,150,872 |
| [v3/full/core](./v3/full/core/)                       |        317 |     1,356,116 |      45,832,604 |
| [v3/full/tin_cycle](./v3/full/tin_cycle/)             |        318 |       339,091 |      42,036,816 |
| [v3/full/tin_instruction](./v3/full/tin_instruction/) |        317 |       333,275 |      40,923,593 |
| [v3/full/tin_rep_prefix](./v3/full/tin_rep_prefix/)   |         10 |         6,200 |         709,416 |
| [v3/full/tin_halt_tf](./v3/full/tin_halt_tf/)         |          1 |           192 |          26,678 |
| [v3/full/wait](./v3/full/wait/)                       |          1 |         5,672 |         544,528 |
| [v3/full/supplemental](./v3/full/supplemental/)       |         17 |         6,400 |       1,488,384 |
| [v3/full/undefined](./v3/full/undefined/)             |         26 |        30,350 |       1,309,269 |
| [v3/minimal](./v3/minimal/)                           |        964 |        29,155 |       3,005,209 |
| [v3/minimal/undefined](./v3/minimal/undefined/)       |         26 |         1,058 |          59,160 |
| [v3/acid88](./v3/acid88/)                             |          1 |           623 |         151,988 |
| [v3/8088mph](./v3/8088mph/)                           |          2 |             2 |          13,053 |
| **Total**                                             |  **2,646** | **8,122,134** | **304,402,442** |

## About the Tests

### V2

> [!NOTE]
> V2 is now deprecated. The original [v2 README](./v2/README.md) is preserved for your reference. It describes the earlier tests, their JSON format and the cycle traces.

The v2 tests were captured on an `AMD D8088 (8441DMA)` running in *maximum mode*, with an emulated 8288 bus controller. They use the [Arduino8088](https://github.com/dbalsom/arduino_8088) interface and the [MartyPC](https://github.com/dbalsom/martypc) emulator. Half of the v2 tests start with a full prefetch queue.

### V3

> [!NOTE]
> The 8088 V3 suite is the sister suite of the [8086 V2 suite](https://github.com/singleStepTests/8086/). The 8086 V2 suite test inputs were replayed on an 8088 to create this suite; therefore tests across both suites are directly comparable. No architectural differences in register values or flags exist between the two suites in the core tests. Differences in instruction execution time cause various differences in handler execution when starting from identical initial states in interrupt-enabled tests. The two suites share relative filenames and zero-based test numbers.

The tests in `v3/full` and `v3/minimal` are produced with an `AMD D8088 (8441DMA)` CPU, running in *maximum mode*, using an [ArduinoX86](https://github.com/dbalsom/arduinox86) **8088 Shield V1.1**. Bus signals are provided via an `OKI M82C88` bus controller.

Each test records an execution sequence consisting of one or more instructions. The test records the initial and final registers, memory and instruction queue, together with per-clock bus activity. 

All tests assume a writable **1 MiB address space**, with physical addresses wrapping at `0xFFFFF`.

This test suite exercises the 8088's **prefetch queue**. Some instructions execute from a full queue.

The randomized tests start with the register and memory inputs from the corresponding [8086 V2 suite](https://github.com/singleStepTests/8086/). The generator favors register values near the ends of the range and occasionally injects interesting bit patterns such as `0x0000` and `0xFFFF`. The 8088 captures include any additional memory bytes the processor read on its own bus.

> [!NOTE]
> The [SingleStepTests](https://github.com/SingleStepTests) organization name reflects the original design intent that each test represents a *single* instruction execution. However, x86 CPU quirks can make testing all behavior with a single instruction intractable. Therefore, some tests in this repository may contain multiple instructions that execute sequentially.

### Accuracy

The tests are derived directly from hardware, using CPU control hardware and software that is now quite mature. Errors in the test suites are usually caused by test generator bugs or electrical capture issues. Each test in the corpus is replayed against the CPU after generation to ensure that the test is reproducible. This eliminates many issues.

All **1,356,116 core tests** agreed with the 8086 on final registers, memory and recorded exceptions. The same tests took 45,832,604 clocks on the 8088 and 42,555,478 on the 8086. In the interrupt and `WAIT` tests, a difference in timing can change which interrupt the CPU services or the return address it saves. See [Comparing the 8088 and 8086](#comparing-the-8088-and-8086) and the [per-test differences](./v3/full/differences.csv).

In the event that a problematic test is discovered within the test corpus, the hexadecimal string of the faulty test's `hash` key will be added to a [revocation list](v3/revocation_list.txt), one hash per line.

You are encouraged to [open an issue](https://github.com/SingleStepTests/8088/issues/new) for any suspect tests you may encounter, or if you simply have a question. Please include the filename, test index and SHA-1 hash when reporting an issue with any test.

### Comparing the 8088 and 8086

The main `v3/full` profiles come from [8086 V2](https://github.com/SingleStepTests/8086/tree/main/v2/full) and share relative paths and zero-based test numbers. Across those profiles, **23,539 tests** differ from the 8086 in final registers, memory, exception vector, or stacked `FLAGS` address (excluding differences in timing or queue length alone).

| Suite | Differences from 8086 | Notes |
| --- | ---: | --- |
| `core` | 0 | All 1,356,116 tests agree (45,832,604 clocks on 8088 vs. 42,555,478 on 8086). |
| `tin_instruction` | 0 | All 333,275 tests agree. In [v3/full/tin_instruction/FA.MOO.gz](./v3/full/tin_instruction/FA.MOO.gz), test 4, both CPUs take NMI right after `CLI` and push return IP `5F38h`. |
| `tin_rep_prefix` | 0 | All 6,200 interrupted `REP` prefix tests agree. |
| `tin_cycle` | 23,516 | With identical clock-indexed inputs, execution-time differences can change which interrupt fires before the capture ends (10,500 took vector 2/NMI on 8086 vs. vector 1/trap on 8088; 113 went the other way). |
| `tin_halt_tf` | 13 | Differences in `HLT` pair interrupt timing. |
| `wait` | 10 | In [v3/full/wait/9B.MOO.gz](./v3/full/wait/9B.MOO.gz), four tests switched from vector 2 to vector 1 and six kept the vector with a different stack frame. |

See [v3/full/differences.csv](./v3/full/differences.csv) for both test hashes, recorded vectors, clock counts, and affected registers.

### v3/full/core

The main test corpus of the v3 suite. The interrupt and trap flags are not exercised. The suite covers all defined opcodes and instruction forms except `HLT` and `WAIT`.

### v3/full/tin_cycle

A **TIN** (**T**rap, **I**nterrupt, **N**MI) test suite exercises the Trap Flag along with the `INTR` and `NMI` pins.

In the `tin_cycle` test suite, these signals may assert between the first queue read of the instruction under test and the terminating queue read. Directed NMI cases can assert during prefix processing, before the target opcode is consumed. Replay the recorded CYCL input levels, including those early assertions.

### v3/full/tin_instruction

In `tin_instruction`, assert the requested `INTR` and `NMI` inputs one clock before the first guest queue read. See [instruction-entry timing](#instruction-entry-timing).

### v3/full/tin_rep_prefix

These tests exercise a variety of prefix combinations with REP-prefixed string instructions. The 8088 has a bug when resuming interrupted string instructions, in that it only accounts for a single prefix when adjusting IP to resume the interrupted instruction. These tests are designed to ensure 8088-accurate modeling of this bug. If you've designed your 8088 emulator to not have this bug, you can skip these tests.

### v3/full/wait

This directory contains a single test file with 5,672 tests for `WAIT` (`9Bh`). See [Testing WAIT on the 8088](docs/wait.md).

### v3/full/tin_halt_tf

The [192 HLT pairs](./v3/full/tin_halt_tf/F4.MOO.gz) put `POPF`, `POP SS`, `MOV SS,AX` or `NOP` immediately before `HLT`. Each pair has 48 cases. Run each pair without resetting the CPU between instructions. An interrupt can occur before the CPU reads `HLT`.

### v3/full/supplemental

The [supplemental tests](./v3/full/supplemental/README.md) run `ADD AX,AX` immediately before `DAS` and exercise `D2` and `D3` shifts and rotates with `CL` set to 64, 128 or 255.

### v3/full/undefined

The [undefined tests](./v3/full/undefined/README.md) cover reserved ModR/M fields, register forms of `LEA`, `LES`, `LDS` and far transfers, and `FE /2` through `/7`. Run the setup instruction whenever it appears in `BYTS`. The [comparison](./v3/full/undefined/differences.csv) lists each result that differs from the 8086.

### v3/acid88

The [Acid88 tests](./v3/acid88/README.md) were captured separately on a `D8088-2`. Each case begins with `JMP FAR [CS:0800h]` at `10A7:000B`. Replay `READY` from clock 0 and execute the jump to `10A8:0000` as part of the test. The file uses the original Acid88 case numbers, 0 through 622.

### v3/8088mph

Each [8088 MPH CPU test](./v3/8088mph/README.md) runs as one continuous sequence on a D8088-2. Replay `READY` from clock 0 in `8088mph.MOO.gz` to reproduce the IBM XT's refresh delays. `8088mph_raw.MOO.gz` contains only the 6,328 clocks of the timed body with `READY` high throughout.

## Test Methodology

The tests are created by directly manipulating the 8088's bus and status pins by connecting them to the GPIO lines of an [ArduinoX86](https://github.com/dbalsom/arduinoX86) interface. In this manner every cycle of the CPU's activity is known and can be captured.

A randomized initial CPU state can be loaded onto the CPU via means of a small register setup program, and the final register state dumped by writing each register in turn to a special IO port address.

Since the 8088 exposes the `QS0` and `QS1` status pins, the exact cycle boundaries of instruction execution can be determined, allowing only the cycles representing instruction execution to be captured. There is a bit more to it, since setting up prefetched tests requires a bit more work. See the [ArduinoX86](https://github.com/dbalsom/arduinox86) project for more details.

## Using the Tests

To run a SST:

  - Write the values in the initial RAM state to your emulator's memory.
  - Use the values in the initial register state to set your emulator's CPU registers.
  - Execute a far jump to the `CS:IP` specified by the test's initial state.

### Prefetched Tests

The instructions below apply to tests that start with a full queue. The [raw 8088 MPH test](./v3/8088mph/README.md) starts with one queued byte and a fetch already in progress.

  - If cycle-accurate verification of bus activity is desired, the provided initial queue contents should be set after the prefetch queue is flushed by jumping to the `CS:IP` in the initial test state. This should trigger your emulator to suspend prefetching since the queue is full.

  - You will need to add the length of the queue contents to your `PC` register (or adjust the reset vector `IP`) so that fetching begins at the correct address.

  - Once you read the first instruction byte out of the queue to begin test execution, prefetching should be resumed since there is now room in the queue. It takes two cycles to begin a fetch after reading from a full queue. Tests with a full initial queue start with two `Ti` cycle states.

  - If you're not interested in per-cycle validation, you can ignore the queue fields and not strictly validate code fetch bus transfers.

### TIN Tests

For v3 TIN tests, read all instruction bytes from RAM, including prefetches after a branch or interrupt. Apply writes in order. A [HALT](docs/halt.md) indication is a single `T1` followed by `Ti` until the next bus transfer.

**TIN tests** (**T**rap, **I**nterrupt, **N**MI) can be used to test your emulator's handling of said signals.

TIN test suites contain two additional `pin_bitfield0` values in the captured cycles, `INTR` and `NMI`. These pins were added to the MOO v1.2 specification.

| Bit | Description        |
| --- | ------------------ |
| 0   | `ALE` pin          |
| 1   | Unused on the 8088 |
| 2   | `READY` pin        |
| 3   | `LOCK` pin         |
| 4   | `INTR` pin         |
| 5   | `NMI` pin          |
| 6   | `BUSY` pin         |
| 7   | Reserved           |

Both of these signals are active-high. In the `tin_cycle` test suite, these signals may assert between the first queue read of the instruction under test and the terminating queue read. Directed NMI cases can assert during prefix processing, before the target opcode is consumed. Replay the recorded CYCL input levels, including those early assertions.

For `tin_instruction`, an initially high `NMI` in a prefetched test has already risen during queue setup. Latch it before clock 0. With an empty queue, the assertion occurs on clock 4 and the first queue read on clock 5. Instruction-stepped emulators should start the instruction with the requested inputs pending.

See [Testing 8088 Interrupts, NMI and the Trap Flag](docs/interrupts.md) for details on interrupt timing and priority.

#### Instruction-entry timing

In `tin_instruction`, assert the requested `INTR` and `NMI` inputs one clock before the first guest queue read and keep them high through the end of the test. For an instruction-stepped emulator, mark them pending at instruction entry and honor `IF` and interrupt shadows.

| Initial queue | First guest queue read | When to assert the requested inputs |
| --- | ---: | --- |
| Empty | Clock 5 | Clock 4, during the first fetch |
| Prefetched | Clock 0 | Clock -1, during queue setup |

Clocks are zero-based. On a prefetched test, a high `NMI` on clock 0 means the rising edge has already happened; raising it on clock 0 puts it a clock late. When using ArduinoX86, run firmware with `INITIAL_PINS` and pass `--mirror-initial-pins` for mirroring or `--replay-initial-pins` for validation (only for `tin_instruction`; replay `tin_cycle` at the recorded clock positions).

#### TIN cycle corrections

A `HALT` indication is a single `T1` with `ALE` asserted, followed by `Ti` idle clocks until the next bus transfer starts (keeping that next `T1` even if the CPU wakes early). Speculative fetches that overlapped existing writes now show the byte that was in RAM at the time of the fetch; clock counts, pin inputs, queue events, and final states are unchanged. For example, in [v3/full/tin_cycle/E8.MOO.gz](./v3/full/tin_cycle/E8.MOO.gz), test 1623, the fetch at `0F94Bh` reads `1Dh` from an earlier stack write.

## Segment Override Prefixes

Random segment override prefixes have been prepended to a percentage of instructions, even if they may not do anything. This isn't completely useless - a few bugs have been found in emulators where segment overrides had an effect when they should not have.

## String Prefixes

`REP`, `REPE`, or `REPNE` prefixes may be prepended to string instructions. In this event, `CX` is masked to 6 bits in the randomized v3 tests to produce reasonably sized tests (a string instruction with `CX`==`65535` would be over a million cycles in execution). The directed [v3/full/tin_rep_prefix](./v3/full/tin_rep_prefix/) tests use `CX` values of 0, 1 and 8.

## Instruction Prefetching

The generator normally supplies `0x90` (`NOP`) after the instruction sequence. If an interrupted `WAIT` restarts, the CPU can fetch `WAIT` again.

## Test Formats

Test loaders should select `*.MOO.gz`, not every `*.gz` file: the
[core index](./v3/full/core/index.csv.gz) is also gzip-compressed. Per-test
`FINA/RMSK` masks are authoritative for v3, including count-dependent flags.

The `v2` 8088 test suite was distributed in two formats: `JSON`, and a simple chunked binary format I call `MOO` (Machine Opcode Operation). The `v3` test suite is only distributed here as `MOO`, but a [conversion script is available](https://github.com/dbalsom/moo/blob/main/python/moo2json.py) if you prefer the traditional `JSON` format.

If your language of choice (such as C) lacks a convenient facility for parsing `JSON`, you may prefer the binary `MOO` format tests.

You can find more information about the binary `MOO` format at the [MOO repository here](https://github.com/dbalsom/moo).
This repository contains a Rust library crate for working with `MOO` files as well as code for parsing `MOO` files in C, C++ and Python.

See [8088 SST JSON Format](docs/json_format.md) for a sample test and field descriptions, or refer to the [original v2 documentation](./v2/README.md#test-format).

## Undefined Instructions

Note that these tests include many undocumented/undefined opcodes and instruction forms. The 8088 has no concept of an invalid instruction, and will perform some task for any provided sequence of instruction bytes. Additionally, flags may be changed by documented instructions in ways that are officially undefined.

## Per-Instruction Notes

| Opcode(s)                      | Notes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **0F**                         | `v2` omits `POP CS`. `v3/full/core` includes 5,000 tests.<br/>`POP CS` will replace the value of `CS` without flushing the prefetch queue, which will likely cause unintended opcodes to execute unless the queue was emptied by jumping to this instruction.                                                                                                                                                                                                                                                                                                         |
| **8F**                         | Only ModR/M `reg` = 0 is documented for `POP r/m16`. The 5,000 tests in `v3/full/core` use `reg` = 0. The [v3 undefined tests](./v3/full/undefined/core/8F.MOO.gz) cover nonzero `reg` values.                                                                                                                                                                                                                                                                                                                                                                        |
| **9B**                         | The [v3/full/wait](./v3/full/wait/) suite exercises scheduled `TEST` levels, prefixes, TF, INTR and NMI.                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **8C, 8E**                     | Only the low two bits of the ModR/M segment-register selector are checked. The regular v3 profiles use `reg` values 0-3. The v2 tests also include higher values.                                                                                                                                                                                                                                                                                                                                                                                                     |
| **8D, C4, C5**                 | The register forms of `LEA`, `LES`, and `LDS` are undefined. The core tests use memory operands.                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **A4-A7, AA-AF**               | For `REP`-prefixed string instructions, `CX` is masked to 6 bits in the randomized v3 tests. This provides a reasonable test length, as the full 65535 value in `CX` with a `REP` prefix could result in over one million cycles.                                                                                                                                                                                                                                                                                                                                     |
| **C6, C7**                     | Only ModR/M `reg` = 0 is documented for these immediate `MOV` encodings. The 8088 ignores this field. The regular v3 profiles use `reg` = 0. The v2 tests also exercise nonzero values.                                                                                                                                                                                                                                                                                                                                                                               |
| **D0.6, D1.6, D2.6, D3.6**     | On the 8088, `SETMO` (D0.6, D1.6) sets all destination bits to one. `SETMOC` (D2.6, D3.6) does the same if `CL` is nonzero. With `CL = 0`, the operand and flags are unchanged.                                                                                                                                                                                                                                                                                                                                                                                       |
| **D2, D3**                     | The `OF` flag is undefined in the case that `CL > 1`. Using the flag mask from `metadata.json` will not validate correctness when `CL` is `0` or `1`.<br/>Later Intel CPUs limited the number of shifts possible by masking `CL` to 5 bits. However, the 8088 does not mask the value of `CL`, so shifts of up to 255 are possible.<br/>`CL` is masked to 6 bits in the main suite to shorten the possible test length while still hopefully catching the case where `CL` may be improperly masked to 5 bits.                                                         |
| **E4, E5, EC, ED**             | All reads of IO port addresses should return `0xFF` or `0xFFFF` and incur no wait states. A word `IN` performs two byte reads and returns `0xFFFF`.                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **F0**                         | The `LOCK` prefix is not exercised in the `v2` test suite. It is exercised in the `v3` test suite at a 2.5% probability.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **F1**                         | `F1` is an alias for the `LOCK` prefix. It is not exercised in this test suite.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **F4**                         | `v2` and `v3/full/core` omit `HLT`. A halted CPU needs an interrupt before it can read the next opcode from the queue. The [cycle-timed HLT tests](./v3/full/tin_cycle/F4.MOO.gz) vary interrupt timing. The [HLT pairs](./v3/full/tin_halt_tf/) exercise trap behavior across the preceding instruction.                                                                                                                                                                                                                                                             |
| **D4, F6.6, F6.7, F7.6, F7.7** | These instructions can generate a divide exception (more accurately, a Type-0 Interrupt).<br/>When this occurs, cycle traces continue until the first byte of the exception handler is fetched and read from the queue. The IVT entry for INT0 varies by test in `v3`. The `v2` tests used a fixed handler at physical address `0x0400`.<br/>**NOTE:** On the 8088 specifically, the return address pushed to the stack on a divide exception is the address of the next instruction. This differs from the behavior of later CPUs and generic Intel IA-32 emulators. |
| **F6.5, F7.5**                 | Presence of a `REP` prefix preceding `IMUL` will invert the sign of the product. This was not tested in `v2`. In `v3`, `REP` prefixes are prepended to 10% of `IMUL` tests.                                                                                                                                                                                                                                                                                                                                                                                           |
| **F6.7, F7.7**                 | Presence of a `REP` prefix preceding `IDIV` will invert the sign of the quotient. Therefore, `REP` prefixes are prepended to 10% of `IDIV` tests.                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **FE**                         | Forms with a ModR/M `reg` field of 2-7 are undefined. See [v3/full/undefined](./v3/full/undefined/README.md) for those cases.                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **FF**                         | `v3/full/core` tests both register and memory operands for near `CALL` (`FF.2`), near `JMP` (`FF.4`), and `PUSH` (`FF.6` and the undocumented `FF.7`). Its far `CALL` (`FF.3`) and far `JMP` (`FF.5`) tests use only memory operands.                                                                                                                                                                                                                                                                                                                                 |

## FAQs and General Advice

### Why Are Instructions Longer Than Expected?

Instruction cycles begin from the cycle in which the CPU's queue status lines indicate that an instruction "First Byte" has been fetched (`QS`==`0b01`).

Instruction cycles end when the queue status lines indicate that the first byte of the next instruction has been read from the queue. If the instruction started fully prefetched and the next instruction byte was present in the queue at the end of the instruction, the instruction cycles should reflect the documented best-case timings. If the queue was empty at the end of execution, the extra cycles spent fetching the next instruction byte may make the instruction take longer than the documented timings. There is no indication from the CPU when an instruction ends - only when a new one begins. The 8088 can execute the final cycle of an instruction on the same cycle the first byte of the next instruction is read via the `NXT` microcode flag.

### ModR/M Handling

One simple thing that is easy to miss: when `BP` is referenced in an EA calculation, the default base register is `SS`, not `DS`.

### Segment Wrapping

The 8088 has wrapping semantics for segment addressing math. This means that a word accessed at segment `1000h` and offset `FFFFh` will access one byte at `1FFFFh` (`1000:FFFF`) and the second at `10000h` (`1000:0000`). The 8088 will wrap the entire address space as well at `FFFFFh`, rolling over to address `0` (in the IVT). This is the reason for the IBM AT's infamous [A20 gate](https://en.wikipedia.org/wiki/A20_line).

The stack on the 8088 grows downwards, and thus the stack pointer (`SP`) is decremented by 2 on each `PUSH`. `SP` can therefore wrap from `0` to `FFFE` or from `1` to `FFFF` if unaligned.

### How Do I Handle Undefined Flags?

The 8088 ISA specifies that certain instructions leave one or more flags in an undefined state after execution. These flags are not indeterminate, but their state across steppings, models and CPU generations was not guaranteed.

It is up to you if you wish to emulate undefined flags. There is real software that depends on them, such as Microsoft Flight Simulator 2. In addition, utilities such as CheckIt may fail to correctly identify your emulated CPU. In the worst case scenario, this could lead to incorrect code selection and crashes.

If you wish to skip validation of undefined flags, you can use one of the provided **flag masks**. In the v3 suite, an [`RMSK`](https://github.com/dbalsom/moo/blob/main/doc/moo_format_v1.md#a-rmsk) chunk provides a mask for the `FLAGS` register in each test, so no external reference is required.

See [Undefined Flags on the 8088](docs/undefined_flags.md) for the behavior of each instruction.

### Handling Divide Exceptions

If you are validating memory operations for both addresses and values, you might struggle a bit with `IDIV` exceptions. When the CPU enters the divide-exception handler, it pushes the `FLAGS` register, including several undefined flag bits, onto the stack. It is annoying to emulate the undefined flags for `IDIV` in a traditional instruction-stepped emulator, as flags are repeatedly calculated in a loop within the microcode division algorithm.

The v3 `MOO` format files contain an [`EXCP` chunk](https://github.com/dbalsom/moo/blob/main/doc/moo_format_v1.md#4-excp) in the event that a interrupt 0 divide exception occurs; this chunk provides the physical address of the `FLAGS` word pushed to the stack.

One good way to detect a divide exception is if a test suddenly performs four successive reads at addresses `00000`, `00001`, `00002` and `00003`.

## metadata.json

The included [v2/metadata.json](./v2/metadata.json) file lists which instructions are undocumented or undefined and provides masks for undefined flags.

```json
{
    "url": "https://github.com/SingleStepTests/8088/",
    "version": "2.0.1",
    "syntax_version": 2,
    "cpu": "8088",
    "cpu_detail": "AMD D8088 8441DMA (C)1982",
    "generator": "arduino8088",
    "date": "2024",
    "opcodes": {
        "00": {
            "status": "normal"
        },
        "D2": {
            "reg": {
                "4": {
                    "status": "normal",
                    "flags": "o....a..",
                    "flags-mask": 63471
                }
            }
        }
    }
}
```

In metadata.json, opcodes are listed as object keys under the `opcodes` field. Each key is the opcode written as a two-digit hexadecimal string. Each opcode entry has a `status` field which may be `normal`, `prefix`, `alias`, `undocumented`, `undefined`, or `fpu`.

An opcode marked `prefix` is an instruction prefix. These opcodes will not have individual tests.
An opcode marked `alias` is simply an alias for another instruction. These exist because the mask that determines which microcode address maps to which opcode is not always perfectly specific.
An opcode marked `undocumented` has well-defined and potentially useful behavior, such as SETMO and SETMOC.
An opcode marked `undefined` likely has unusual or unpredictable behavior of limited usefulness.
An opcode marked `fpu` is an FPU instruction (ESC opcode).

If present, the `flags` field indicates which flags are undefined after the instruction has executed. A flag is either a letter from the pattern `odiszapc` indicating it is undefined, or a period, indicating it is defined. The `flags-mask` field is a 16-bit value that can be applied with an AND to the flags register after instruction execution to clear any flags left undefined.

An opcode may have a `reg` field which will be an object of opcode extensions/register specifiers represented by single-digit string keys - this is the "reg" field of the ModR/M byte.  Certain opcodes may be defined or undefined depending on their register specifier or opcode extension. Therefore, each entry within this `reg` object will have the same fields as a top-level opcode object.

## Special Thanks To

- **Thomas Harte** for developing the first SingleStepTests
- **Andreas Jonsson** for the idea of hardware validation
- **Ken Shirriff** for his work reverse-engineering the 8088 and 8086
- **reenigne** for reverse-engineering the 8088 microcode
- **Folkert van Heusden** for helping generate the v1 test suite
- **Everyone** who has used these tests and given me feedback!

## Related x86 Test Suites

- [NEC V20](https://github.com/SingleStepTests/v20)
- [NEC V30](https://github.com/SingleStepTests/v30)
- [Intel 8086](https://github.com/SingleStepTests/8086)
