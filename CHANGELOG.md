## V3.1 2026/12/24

- Added the [v3](v3/) test suite.
- Ported 8086 documentation
- Added the [Acid88](v3/acid88/) test suite.
- Added the [8088 MPH CPU test](v3/8088mph/) with IBM XT refresh timing.
- Purged v1 suite from Git history to save ~1.4GiB on checkout.
- Added preliminary `moo-browser` deployment.

## V2.0.1 2024/07/04
 - Updated metadata.json to correct undefined flag states.

## V2.0.0
 - Generated new test set, V2. 
 - Switched CPU types to AMD D8088
 - Tests now exercise the 8088's prefetch queue.
 - Tests now properly include undefined flag state from the CPU.

## v1.2.1 2024/05/25
 - Fixed some final IP addresses formatted as negative decimals

## v1.2.0 2024/05/09
 - Renamed 8088.json to metadata.json, moved opcodes to 'opcodes' key of parent object, and added additional metadata fields to parent object.
 - Renamed 'test_hash' key to 'hash' and 'test_num' key to 'idx'
 - Changed hash algorithm from SHA256 to SHA1 to save space
 - Removed register entries from 'final' state that didn't change
 - Removed ram entries from 'final' state that didn't change
 - Corrected final IP for F6.7 and F7.7 when an exception occured
 
## v1.1.1 2023/01/07
 - Fixed incorrect final register state in some tests within F6.7

## v1.1.0 2023/10/21
 - Improved disassembler; validated disassembly against iced-x86
 - Added test hashes

## v1.0.1 2023/09/12
 - Update 8D to remove reg, reg forms

## v1.0.0 Initial Release
 - Initial release of 8088 CPU Test Suite
