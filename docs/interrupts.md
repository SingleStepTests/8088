# Testing 8088 Interrupts, NMI and the Trap Flag

## Background

The 8088 has two external hardware pins that can cause normal instruction flow to be interrupted:
 - A maskable **hardware interrupt**, driven by the `INTR` pin and masked by the `I` flag
 - A **non-maskable interrupt**, driven by the `NMI` pin and latched after two cycles

In addition, the 8088 has a *single-step* function enabled by setting the **trap flag** (`TF`) in the `FLAGS` register. When set and accepted, this will cause trap exception vector `01` to be executed after each instruction.

There is no better deep dive into 8088 interrupt handling than Ken Shirriff's article, [Reverse-engineering the interrupt circuitry in the Intel 8086 processor](https://www.righto.com/2023/02/8086-interrupt.html). This document assumes you have read and understood this article.

I've reproduced the interrupt logic diagram here with Ken's permission, incorporating a small logic fix:

![interrupt-logic-fixed](https://raw.githubusercontent.com/SingleStepTests/8086/main/img/interrupt-logic-fixed.png)

## INTR vs NMI Considerations

The 8088 samples the immediate state of the `INTR` pin, whereas a rising `NMI` is *latched* once asserted for at least two CPU cycles. Therefore we will discuss the `INTR` *signal* but the `NMI` *latch*.

## Microcode Timing Considerations

Cycle-accurate interrupt timings require emulation of the 8088 microcode.

The 8088 tests the `INTR` signal and `NMI` latch at **instruction retirement**, when the next instruction byte is read from the queue. Ken calls this cycle *first clock* or `FC`.

First clock is triggered by two microcode signals, `NXT` (**N**e**xt**-To-Last) and `RNI` (**R**un **N**ext **I**nstruction). `NXT` will trigger `FC` if there is a byte available in the queue - if not, `FC` will occur at a subsequent `RNI`.

The `NXT` early-retirement functionality means an `INTR` signal asserted on the last cycle of an instruction may have already missed the sampling that occurred on `FC`. For certain instructions like `INC AX`, the `NXT` flag occurs on the first microcode word and thus an interrupt cannot occur during the instruction at all.

## Trap vs Interrupt Considerations

The 8088 tests the `TF` flag at first clock and latches it if set as a *pending trap*.

At the first clock of the next instruction, the asserted *pending trap* will cause execution of the trap vector.

Given this, there is a subtle but important difference in the behavior of a set trap flag vs an asserted interrupt signal. When sampled on *first clock*, the trap flag indicates whether the *new* instruction will be trapped, whereas a sampled `INTR` signal or `NMI` latch causes immediate execution of the interrupt vector.

This two-stage trap logic has ramifications concerning the timing of the `POPF` instruction, discussed below.

## SST Cycle Snapshots

The captured cycles are a snapshot of the CPU pins after the falling edge of a CPU cycle. An interrupt signal must be confidently asserted at the rising edge of a CPU cycle to be detected. The test harness sets the `INTR` or `NMI` pins after clocking the CPU via toggling the clock pin twice, thus these pins are set during the low period of the clock cycle. Therefore, the observed edge of the `INTR` and `NMI` pins in the cycles array will be recognized on the *following* cycle.

```plaintext
CLK
 ._____.     .____
 |     |     |
_|     |_____|
        ^ INTR/NMI assertion
          ^ cycle snapshot taken
             ^ INTR sampled
  |__________|
       ^ snapshot representation
```

For `instruction`-suffixed tests, an initially set `INTR` or `NMI` pin does not indicate an edge; the pins should be considered set prior to the start of instruction execution.

If all three interrupt sources are active, the 8088 services them in this order: `NMI`, `INTR`, trap flag.

## NMI Handling

Unlike the `INTR` pin which is sampled on instruction retirement, the `NMI` pin is latched and the latch itself tested at instruction retirement. The `NMI` latch is set on the cycle *after* a `0`->`1` transition occurs, if `NMI` remains high (`NMI` must be asserted for a minimum of two clock cycles to be recognized). The `NMI` latch is cleared when the `NMI` exception vector is executed.

## INTA Bus Cycles

When a hardware interrupt occurs due to assertion of the `INTR` pin, the 8088 executes two `INTA` bus cycles. In an 8088-based system it is normally the job of an Intel 8259 Programmable Interrupt Controller to respond to the second `INTA` bus cycle with a byte representing the interrupt vector to execute. An IBM PC is typically configured with a vector offset of `8h`, thus an `IRQ0` signal will produce a vector byte of `08`. In the TIN test corpus, `20h` is provided as a fixed value on the data bus for both `INTA` cycles. This is not intended to represent an accurate simulation of 8259 bus behavior. I was just lazy.

## Interrupt Handling Priority

## Interrupt Inhibition

Certain instructions may be observed to *inhibit* interrupt execution; that is to say an asserted interrupt signal will not result in the normally expected interrupt execution after that instruction's retirement on first clock. Instead, interrupt execution will occur at retirement of the *next* instruction.

This is sometimes referred to as an *interrupt shadow*.

The TIN test suites will supply `NOP` instructions following the instruction-under-test when an interrupt is inhibited to provide the necessary extra instruction(s).

The exact instruction forms that inhibit interrupts depend on the CPU model and even its stepping.

The `AMD 8088` deliberately inhibits interrupts during execution of the following instruction forms:

| Instruction | Opcode(s)              | Trap inhibited                 | `INTR` inhibited              | `NMI` inhibited |
| ----------- | ---------------------- | ------------------------------ | ----------------------------- | --------------- |
| `POP sreg`  | `07`, `0F`, `17`, `1F` | Yes                            | Yes                           | Yes             |
| `MOV sreg`  | `8E`                   | Yes                            | Yes                           | Yes             |
| `CLI`       | `FA`                   | No                             | Yes                           | No              |

The inhibition of interrupts for `POP sreg` and `MOV sreg` was not implemented in the first steppings of the 8086, which suffered from an unfortunate bug as a result. The `SS` and `SP` registers must be updated together to relocate the stack. However, an interrupt could occur after `SS` was updated but before `SP` was, leading to stack corruption in the interrupt handler.

See [Sergey Kiselev's writeup for more details](https://github.com/skiselev/vintage-computing/wiki/Intel-8086-8088,-and-NEC-V20-V30-Undocumented-Behavior#mov-sregrm16-and-pop-sreg).

Deliberate inhibition for `POP sreg` and `MOV sreg` is driven by columns of the 8088's [Group Decode ROM](https://www.righto.com/2023/05/8086-processor-group-decode-rom.html), which match the `POP sreg` and `MOV sreg` forms. See Ken's [excellent article](https://www.righto.com/2022/11/a-bug-fix-in-8086-microprocessor.html) for a deep dive into the circuitry involved.

Inhibition of `CLI` is controlled by a column output of the Group Decode ROM. The effect of this is to disable interrupts upon decoding of `CLI`. The purpose of inhibiting interrupts at the start of `CLI` is to prevent interrupt execution immediately after `CLI` on `FC`. `CLI` is a one-cycle, non-microcoded instruction that updates `IF` and retires on the same cycle, triggering `FC`. Without this special handling, an unmasked, active interrupt to execute since `FC` occurs before `FLAGS` is updated.

The `AMD 8088` has *implicit* inhibition of interrupts for the following instructions:

| Instruction | Opcode(s)              | Trap inhibited                 | `INTR` inhibited              | `NMI` inhibited |
| ----------- | ---------------------- | ------------------------------ | ----------------------------- | --------------- |
| `POPF`      | `9D`                   | When `TF` changes from 0 to 1* | When `IF` changes from 0 to 1 | No              |
| `STI`       | `FB`                   | No                             | When `IF` changes from 0 to 1 | No              |

`POPF` and `STI` do not actually deliberately inhibit anything, the observed delay after their execution is a consequence of first clock executing before `FLAGS` updates are realized. For `POPF` this occurs within the microcode at `NXT` or `RNI`. For the non-microcoded `STI` we must assume there is effectively an `RNI` on the first cycle, too early to detect the update to `IF`.

Deliberate inhibition of `POP sreg` and `MOV sreg` will delay trap execution along with `INTR` and `NMI`. Note that implicit inhibition has no effect whatsoever on trap execution or `NMI`.

### Trap Execution Inhibition

In the case where `TF` is clear and execution of `POPF` sets `TF`, neither `POPF` nor the following instruction will be trapped. This has been [previously observed](https://retrocomputing.stackexchange.com/questions/12693/how-does-single-stepping-on-the-8086-interact-with-internal-and-external-interru/12694#12694).

To explain, a quick analysis of the microcode for `POPF` may be useful:

```
03c | SP    -> IND | R     DS,P2    | 010011101.00  POPF
03d | IND   -> SP  | none  NXT      |
03e | OPR   -> F   | none  RNI      |
```

`OPR -> F` is performed on the last cycle, `03e`, whereas *first clock* of the next instruction may be triggered as early as `03d` at `NXT`. Even if first clock is triggered at `03e`, `TF` will be sampled before `OPR -> F` updates `FLAGS`.

See the chart in Ken Shirriff's article [The 8086 processor's microcode pipeline from die analysis](https://www.righto.com/2023/01/the-8086-processors-microcode-pipeline.html#instruction-execution), under "Instruction execution", which shows how the update of `FLAGS` can be delayed relative to first clock.

The instruction after `POPF` thus executes with the trap execution latch unset. On retirement of that instruction, `TF` is again sampled on first clock, and the trap execution latch set, which will cause the second instruction after `POPF` to be trapped at retirement.

### Digital Simulation Model

A digital logic simulation of the 8086's interrupt decision circuitry is available in the [/digital](https://github.com/SingleStepTests/8086/tree/main/digital/) directory.
