# 8088 MPH CPU test

Each file contains one MOO 1.2 test, index 0, captured and replayed on an AMD D8088-2 with [ArduinoX86](https://github.com/dbalsom/arduinoX86).

| Capture | READY | Total clocks | Timed body |
| --- | --- | ---: | ---: |
| [8088mph.MOO.gz](./8088mph.MOO.gz) | IBM XT refresh and I/O waits | 6,725 | 6,676 |
| [8088mph_raw.MOO.gz](./8088mph_raw.MOO.gz) | Always high | 6,328 | 6,328 |

Both captures run the timed CPU test from the PC demo [8088 MPH](https://www.pouet.net/prod.php?which=65371). The XT capture includes 49 clocks of timer setup. The raw capture contains only the timed body.

See my article, [The 8088MPH CPU Test](https://martypc.blogspot.com/2023/08/the-8088mph-cpu-test.html), for more information about the demo and CPU test.

## Raw assembly without wait states

The 827 bytes in `BYTS` run from `MOV AX,1234h` through `POP word [BX]`. They correspond to offsets `0028h` through `0362h` inclusive in the binary assembled from [8088raw.asm](./sources/8088raw.asm) with `nasm -f bin`. The setup code and trailing `RET` are omitted.

Load the registers and RAM from `INIT` and hold `READY` high throughout. The test uses the [Arduino8088 trace](./traces/8088_cycle_trace_02.txt)'s memory layout, with the program at `F000:0100` and `DS`, `ES` and `SS` set to zero.

- At clock 0 the CPU reads the single queued byte `B8h` from `INIT.QUEU` while the fetch at physical address `F0101h` is in T2.
- To reproduce this state from an empty queue, start fetching at `F000:0100` without preloading `B8h`. Skip the five initial fetch clocks and start comparing `CYCL` on the first opcode queue read.
- Clock 6,327 is T3 of the final write to `0000Bh`. Stop before the first padding `NOP` at `F000:043B`.

Trace clocks 5–6,332 correspond to MOO clocks 0–6,327. All 6,328 clocks match for bus status, ALE, T states and memory strobes, treating idle `T1` rows without ALE as `Ti`. All 1,199 transfer addresses and data bytes, 841 queue reads and six queue flushes match on the same clocks.

## IBM XT refresh timing

The timed body in `8088mph.MOO.gz` runs for **6,676 CPU clocks** (1,669 PIT ticks), exactly matching the [IBM XT trace](https://docs.google.com/spreadsheets/d/1ZgNkTEHVbSulKUHC_IPrpmRIz_3nFvVN1hzXBS1z7Aw/edit?gid=935268367#gid=935268367) from reenigne's xtserver.

### Running the test

Load `INIT` and start with an empty prefetch queue at `00AB:0590` (physical `01040h`). Run the 835-byte program in `BYTS` as one sequence, following the branches and loops. Keep the queue and bus state intact across the timer setup and the timed code.

| Capture clocks (zero-based, inclusive) |     Count | Execution                                                                                                            |
| -------------------------------------- | --------: | -------------------------------------------------------------------------------------------------------------------- |
| 0–48                                   |        49 | Program PIT channel 1 with `OUT 43h,AL` (`54h`) and `OUT 41h,AL` (`12h`).                                            |
| 49–6724                                |     6,676 | From the first queue read of `MOV AX,1234h` at `00AB:0598` through the last write of `POP word [BX]` at `00AB:08D1`. |
| **Entire capture**                     | **6,725** | Compare all clocks in `CYCL`.                                                                                        |

The final clock is T3 of the write to `7000Bh`. Stop before executing the first prefetched `NOP` at `00AB:08D3`. The four padding bytes in `INIT` replace the XT harness's return sequence. Compare the final registers and memory in `FINA` using the full `FFFFh` `FLAGS` mask.

### Replaying READY

Drive `READY` from bit 2 of `CYCL.pin_bitfield0` on every clock starting at 0. A 1 bit means ready. Apply the level for the indexed clock before advancing to the next clock. Disable any additional refresh or port wait states. The two port writes need no PIT model, and the test performs no actual DMA memory transfers.

The [READY schedule](./ready.csv) lists each falling edge (`low_clock`) and the clock when READY rises again (`high_clock`). Start high and hold low on the half-open interval `[low_clock, high_clock)`. The 92 refresh pulses last six clocks each. Their effect depends on the bus phase. For example, the pulse at clock 131 adds five wait states, the one at 203 adds six, and 19 pulses add none. The capture has 369 refresh wait states and one wait state per port write.

### Trace alignment and verification

The XT sheet starts at capture clock 26, on T4 of the write to port `43h`. Add 24 to a sheet row number to get its MOO clock. The `xt_row` column gives the row where each low interval starts. The wait for `OUT 43h,AL` falls just before the log begins. We used one wait state at clock 24, following the timing of the logged write to port `41h`.

All 6,699 overlapping clocks match the XT sheet's `signals` column for both READY (`z` in the fourth position means low) and queue status (`.`, `I`, `E`, `S` in the first position). Replaying the saved file on the same CPU reproduced the registers, memory writes and every cycle.

The [published assembly](https://gist.github.com/dbalsom/96f5f504a7fbd921a951496751cc56ff) and [MartyPC trace](https://docs.google.com/spreadsheets/d/1bHCCSa8Eu0qO4Mi1Pvv9S0dJOlj2C9OA9-L-N3xv8TQ/edit?gid=397810124#gid=397810124) provide a cross-check on the instruction stream. This capture uses the XT's addresses and byte order for the two register exchanges at `01208h` (`86 C2 86 D0`). At `01320h`, the XT fetch column disagrees with its queue decode. The capture uses `D7 B8 34 12` (`XLATB`, then `MOV AX,1234h`), consistent with the queue, assembly and MartyPC.

Jim Leonard (Trixter) released the [original CPU test](https://gist.github.com/dbalsom/5f13bab9a2582c9df003ddda508279e5) under the [MIT license](./sources/LICENSE). 
