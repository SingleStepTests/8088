# 8088 SST JSON Format

## Sample test

```json
{
  "idx": 0,
  "name": "daa",
  "bytes": [39],
  "initial": {
    "regs": {
      "ax": 1061,
      "bx": 64675,
      "cx": 10859,
      "dx": 55319,
      "cs": 3564,
      "ss": 21917,
      "ds": 22339,
      "es": 39341,
      "sp": 26756,
      "bp": 12930,
      "si": 64435,
      "di": 17153,
      "ip": 38765,
      "flags": 61651
    },
    "ram": [
      [95789, 39],
      [95790, 144],
      [95791, 144],
      [95792, 144],
      [95793, 144]
    ],
    "queue": [39, 144, 144, 144]
  },
  "final": {
    "regs": {
      "ax": 1163,
      "ip": 38766,
      "flags": 63639
    },
    "rmask": {
      "flags": 63487
    },
    "ram": [
    ],
    "queue": []
  },
  "cycles": [
    [12, 56613, "ES", "---", "---", 1, 37, "PASV", "Ti", "F", 39],
    [12, 56613, "ES", "---", "---", 1, 37, "PASV", "Ti", "-", 0],
    [13, 95793, "SS", "---", "---", 1, 37, "CODE", "T1", "-", 0],
    [12, 161329, "CS", "R--", "---", 1, 37, "CODE", "T2", "-", 0]
  ],
  "hash": "584f21be89f736edd16653af75bd758f1f897119"
}
```
- `name`: A user-readable disassembly of the instruction.
- `bytes`: The raw bytes that make up the instruction.
- `initial`: The register, memory and instruction queue state before instruction execution.
- `final`: Changes to registers and memory, and (in the `v2` test suite) the state of the instruction queue after instruction execution.
    - Registers and memory locations that are unchanged from the initial state are not included in the final state.
    - The entire value of `flags` is provided if any flag has changed.
- `hash`: A SHA-1 hash that uniquely identifies any test in the suite.
- `idx`: The numerical index of the test within the test file.

## Register Masks

The `rmask` key provides binary masks to apply to specified registers (via Boolean AND) to mask off undefined portions of registers. Typically this will be applied to the `FLAGS` register to mask off undefined flags before comparison with the final state. This key is only present in JSON files converted from the `v3` test suites. Using these masks makes looking up undefined flag masks in `metadata.json` unnecessary.

## Cycle Format

Even if you are not interested in writing a cycle-accurate emulator, you may be interested in parsing the CPU cycle states provided in the `cycles` list, so that you can verify that your emulator performs the same number of bus cycles in the same order.

One example of an emulator bug that cannot be uncovered by simply validating the initial and final memory and register states is the case where your instruction writes additional bytes that it **shouldn't**, such as doing an extra iteration of a string instruction. You can catch this by comparing the bus cycles your emulator performs to the bus cycles captured from the CPU.

The `cycles` list contains sublists, each corresponding to a single CPU cycle. Each contains several fields. From left to right, the cycle fields are:

 - Pin bitfield
 - Multiplexed bus
 - segment status
 - memory status
 - IO status
 - `BHE` (Byte high enable) status (unused on the 8088)
 - data bus
 - bus status
 - T-state
 - queue operation status
 - queue byte read

The first column is a bitfield representing certain chip pin states.

`v2` of the 8088 test suite only used the `ALE` bit in this field.
`v3` test suites define additional bits 2-6.

 - Bit #0 of this field represents the `ALE` (Address Latch Enable) pin output, which in Maximum Mode is output by the i8288. This signal is asserted on `T1` to instruct the PC's address latches to store the current address. This is necessary since the address and data lines of the 8088 are multiplexed, and a full, valid address is only on the bus while `ALE` is asserted.
 - Bit #1 of this field is unused on the 8088.
 - Bit #2 of this field represents the `READY` pin output.
 - Bit #3 of this field represents the `LOCK` pin output.

 - Bit #4 of this field represents the `INTR` pin input. This pin is exercised in **TIN**-enabled test suites.
 - Bit #5 of this field represents the `NMI` pin input. This pin is exercised in **TIN**-enabled test suites.
 - Bit #6 of this field represents the `BUSY` pin input. This pin is exercised in the `WAIT` test only.

The **multiplexed bus** is the value of the 20 address/data/status lines on the current cycle, read directly from the CPU. It contains a valid address only on T1 when ALE is active. During other T states it contains status pins and data bus contents.

The **segment status** indicates which segment is in use to calculate addresses by the CPU, using segment-offset addressing. This field represents the `S3` and `S4` status lines of the 8088. It may be `ES`, `DS`, `CS`, `SS`, or invalid (`--`).

The **memory status** field represents outputs of the attached i8288 Bus Controller. From left to right, this field will contain `RAW` or `---`.  `R` represents the `MRDC` status line, A represents the `AMWC` status line, and `W` represents the `MWTC` status line. These status lines are active-low. A memory read will occur on `T3` or the last `Tw` t-state when `MRDC` is active. A memory write will occur on `T3` or the last `Tw` t-state when `AMWC` is active. At this point, the value of the data bus field will be valid and will represent the byte read or written.

The **IO status** field represents outputs of the attached i8288 Bus Controller. From left to right, this field will contain `RAW` or `---`.  `R` represents the `IORC` status line. `A` represents the `AIOWC` status line. `W` represents the `IOWC` status line. These status lines are active-low. An IO read will occur on `T3` or the last `Tw` t-state when `IORC` is active. An IO write will occur on `T3` or the last `Tw` t-state when `AIOWC` is active. At this point, the value of the data bus field will be valid and will represent the byte read or written.

### BHE

The **BHE status** pin on the 8086 indicates whether the upper byte of the data bus is driven. This pin does not exist on the 8088, but is provided in the test format for compatibility with the [8086 Test Suite](https://github.com/SingleStepTests/8086).

The 8088 has an 8-bit data bus. A word transfer takes two bus cycles regardless of alignment.

The **data bus** indicates the value of the last 8 bits of the multiplexed bus. It is typically only valid on T3.

The **bus status** lines indicate the type of bus m-cycle currently in operation. The possible values are `INTA`, `IOR`, `IOW`, `MEMR`, `MEMW`, `HALT`, `CODE`, and `PASV`. These states represent the S0-S2 status lines of the 8088.

The **T-state** is the current T-state of the CPU. Since this state is not exposed by the CPU, it is calculated based on bus activity.

The **queue operation status** will contain either `F`, `S`, `E` or `-`. `F` indicates a "First Byte" of an instruction or instruction prefix has been read.  `S` indicates a "Subsequent" byte of an instruction has been read - either a ModR/M, displacement, or operand. `E` indicates that the instruction queue has been Emptied/Flushed. All queue operation statuses reflect an operation that actually occurred on the previous cycle.  This field represents the `QS0` and `QS1` status lines of the 8088.

When the queue operation status is not `-`, then the value of the **queue byte read** field is valid and represents the byte read from the queue.

For more information on the 8088 and 8288 status lines, see their respective white papers.
