# Testing HLT on the 8088

The TIN cycle-accurate test suites include testing `HLT` (opcode `F4`).

`HLT` is a problematic instruction to validate in a cycle-accurate emulator. It is non-microcoded, implemented in miscellaneous logic, and has some annoying edge cases.

Before attempting to validate `HLT`, read Ken Shirriff's excellent analysis here: [Reverse-engineering the Intel 8086 processor's HALT circuits](https://www.righto.com/2023/01/reverse-engineering-intel-8086.html). It describes the 8086, but the analysis is applicable to the 8088 as well.

## HALT Timing

The process of executing HALT is as follows, summarizing Ken's analysis:

1. **Decode `HLT`.** When `F4` is available at the head of the queue, the loader issues *first clock* (`FC`) and latches the opcode into the Instruction Register. The Group Decode ROM asserts both the one-byte logic signal (`1BL`) and the internal `HALT` signal.

2. **Suspend queue reads and prefetches.** `HALT` blocks the Execution Unit from reading another opcode, even if the queue still contains bytes. The loader waits with `F4` in the Instruction Register, which keeps `HALT` asserted. If the Bus Interface Unit (BIU) has a transfer in `T1`, the halt logic waits for its `T2` before blocking new prefetches. The transfer already in progress runs to completion.

3. **Signal HALT on the bus.** Once the bus is idle, the halt logic sets the `T1` flip-flop directly, bypassing the internal `T0`. On this clock we see `ALE` high with `S2:S1:S0 = 011` (`HALT`). The logic blocks propagation to `T2` and prevents `T1` from repeating. The following idle clocks are `Ti`. If another device takes the bus, the 8088 issues the HALT `T1` again when it regains ownership.

4. **Release the loader.** An accepted interrupt overrides the signal that tells the loader the queue is unavailable. The loader can now issue `FC` even though queue reads are suspended. On this `FC`, the Instruction Register latches its ninth bit, which marks an interrupt, and the microcode address register selects the interrupt entry routine. One clock later the Group Decode ROM sees the interrupt bit, suppresses opcode decoding and drops `HALT`.

5. **Enter the interrupt handler.** With `HALT` clear, the BIU can use the bus again. On `INTR`, a prefetch can reach the internal `T0` before the first `INTA` preempts it. The interrupt microcode issues `SUSP` between the two `INTA` cycles. `NMI` uses vector 2 directly. In both cases prefetching resumes at the handler address. [Ken's interrupt microcode breakdown](https://www.righto.com/2023/02/8086-interrupt.html)

## Suppressing HALT

It is possible to execute `HLT` without ever seeing `HALT` on the bus. The clue is in the queue status pins. In [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), test 276, we see a first-byte queue read of `F4` on clock 2, a code fetch on clock 2, and the first `INTA` on clock 8. The BIU finishes the fetch, but there is no `HALT` `T1` in between. The return `IP` on the stack points to the byte following `HLT`.

Whether we see `HALT` depends on what the BIU is doing when the interrupt arrives. An asserted `INTR` with `IF` set, or a latched `NMI`, can start interrupt entry while the BIU is still finishing a transfer. If the decoder drops `HALT` before the BIU can start the special `T1`, the bus indication is suppressed. If the BIU has already committed to `T1`, we still see it. Bear in mind that `NMI` takes two clocks to latch.

Of the 5,000 tests in [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), 437 consume `HLT` and suppress its bus indication. In another 1,689 tests, the preceding instruction takes the interrupt before the loader reads `F4`. In those tests `HLT` never executes.

## HALT resume timing

If you wake a halted 8088 with `INTR`, the first `INTA` can take an extra clock. What matters is how many bytes are left in the four-byte prefetch queue when `HALT` is released. Count from the first captured clock with `INTR` high (clock 0) to `ALE` on the first `INTA` `T1`.

| Queue at wake         | First `INTA` `T1` | Example                                                                  |
| --------------------- | ----------------- | ------------------------------------------------------------------------ |
| 4 bytes occupied      | Clock 6           | [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), test 111   |
| At least 1 byte free  | Clock 7           | [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), test 249   |

The BIU needs room for a byte to start a prefetch. As Ken describes in his die analysis, releasing `HALT` lets the BIU start preparing that fetch in its internal `T0`. The interrupt microcode then preempts the fetch to issue `INTA`. The prefetch never reaches `T1`, so you won't see a code fetch in the trace. With a full queue, `INTA` gets the bus a clock earlier. [Ken's analysis, note 6](https://www.righto.com/2023/01/reverse-engineering-intel-8086.html)

You can see the prefetch directly if you wake the CPU with `NMI`. With room for a byte, the first `ALE` is a code fetch six clocks after `NMI` goes high. With four bytes queued, the first `ALE` is the vector 2 read at `00008h`, eleven clocks after `NMI` goes high. [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), test 4185 and [v3/full/tin_cycle/F4.MOO.gz](../v3/full/tin_cycle/F4.MOO.gz), test 31

## Capturing HLT

We normally end a v3 test when the CPU reads the first opcode of the register-save routine from the queue. A halted CPU will never make that read on its own, so the core suite omits `HLT`.

In a TIN test, a scheduled `NMI` can wake the halted CPU, as can `INTR` if `IF` is set. The `IP` on the stack then points to the byte following `HLT`. Queue status monitoring allows termination as usual at the handler address. The first prefetch of the register-save routine is visible in the trace. When the queue status pins report a first-byte read of the save opcode, the harness stops logging before recording that clock.

TIN `HLT` tests may include only an asserted `INTR` signal. In this event, `IF` will always be set in the initial state, to allow the CPU to wake. Tests with an `NMI` assertion may include a simultaneous `INTR` with `IF` clear.

TIN `HLT` tests include instruction pairs, as exact `HLT` timings are dependent on BIU state. The initial setup instruction is random and simply allows `HLT` to execute from varied states.

Randomized pairs in `tin_cycle/F4` keep TF clear. The separate [`v3/full/tin_halt_tf`](../v3/full/tin_halt_tf/) exercises initial TF and `POPF; HLT`, with its own minimal selection.

## Minimal selection

`v3/minimal/tin_cycle/F4.MOO.gz` has 319 selected captures replayed from the 8086 suite. The selection preserves HLT consumption versus pre-HLT interrupt entry, HALT bus suppression and the observed wake latencies. It covers 78 of the 106 distinct offsets from `HALT` `T1` to the first interrupt pin assertion.
