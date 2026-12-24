# Testing WAIT on the 8088

## v3/full/wait

This directory contains a single test file with 5,672 tests for `WAIT` (`9Bh`).

The Arduino drives the `TEST` input and records its level in bit 6 (`BUSY`) of each cycle's `pin_bitfield0`. A high level holds the CPU in `WAIT`. When the CPU samples a low level, it proceeds to the next opcode. The capture ends at the usual queue boundary.

Test 0 holds `TEST` low throughout. Tests 1 through 7 hold it high and then release it. Tests 8 through 12 pulse it low for one clock at five consecutive positions. If the CPU misses the pulse, the Arduino drives `TEST` low again and holds it there.

The remaining original cases (through index 4999) vary the initial registers, `IP` alignment, and prefetch queue. They cover short and long holds, one or two low pulses, and pulses wide enough to span a polling interval. The same waveforms are applied with an empty queue and a prefilled queue at even and odd instruction addresses.

## Minimal selection

`v3/minimal/wait/9B.MOO.gz` contains 64 selected captures, including source tests 0–12. It includes examples of the original `TEST#` waveforms and the added interrupt timing, prefix and restart behaviors.

## Interrupted and prefixed WAIT

Indices 5000–5671 of [`v3/full/wait/9B.MOO.gz`](../v3/full/wait/9B.MOO.gz) contain 672 interrupted and prefixed captures. They exercise TF, INTR, NMI, masked INTR controls and nested interrupt entry while TEST# is high. Prefix patterns are none, `ES`, `LOCK`, `ES`+`LOCK`, `REP` and `ES`+`LOCK`+`REP`.

Initial TF cases use an empty queue; other cases cover both queue states. Both IP alignments are represented.

Interrupted `WAIT` can save the address of `WAIT` itself, discarding its prefixes. The CPU can refetch `WAIT` before reading the vector. Capture firmware preserves these restart bytes. MOO 1.2 EXCP records the final detected frame; `CYCL` retains earlier nested entries. Drive `TEST`/`BUSY` as well as `INTR`/`NMI` from the `CYCL` pin states.
