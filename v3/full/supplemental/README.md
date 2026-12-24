# 8088 V3 supplemental tests

Supplemental tests to the main test suite. They are here either because they require pairs of instructions, or because 
they execute counts normally masked in the main suite.

| Test              | Cases | Description                                             |
| ----------------- | ----: | ------------------------------------------------------- |
| [2F](2F.MOO.gz)   | 4,096 | `ADD AX,AX` followed immediately by `DAS`               |
| D2.0 through D2.7 | 1,152 | Byte shifts and rotates with `CL` set to 64, 128 or 255 |
| D3.0 through D3.7 | 1,152 | Word forms with the same counts                         |

## DAS Tests

Execute all three bytes (`01 C0 2F`) without resetting the CPU between instructions.
The word addition leaves a high byte in an internal temporary. The following decimal adjustment should operate on AL without interference from that byte.

Starting directly at `DAS` can hide a particular error found in a live emulator, where `AH` was used instead of `AL`. With the temporary initialized to 0 by reset, `DAS` was able to pass the conventional `DAS` SST file but fail in actual execution.

## Large counts

Use the full eight-bit count without masking `CL`. Each count occurs in 768 cases across register operands, even and odd memory addresses, both initial queue states and two
initial flag patterns. Apply the `FINA/RMSK` mask in each test, including for the `/6` encoding (`SETMOC`).
