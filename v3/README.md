# 8088 V3 tests

Choose [full](full/) for the complete collection or [minimal](minimal/) for a smaller, curated set designed to still have full flag coverage. 

The minimal suite is a subset of the full suite, so don't waste time running both. The minimal suite is designed to be small enough to check into a repo or include in CI build tasks.

| Collection           | MOO 1.2 files |     Tests | Recorded clocks |
| -------------------- | ------------: | --------: | --------------: |
| [full/](full/)       |         1,007 | 2,077,296 |     132,871,288 |
| [minimal/](minimal/) |           990 |    30,213 |       3,064,369 |
| [acid88/](acid88/)   |             1 |       623 |         151,988 |
| [8088mph/](8088mph/) |             2 |         2 |          13,053 |

The [archive manifest](manifest.csv) lists every file relative to this directory, with its test count, recorded clocks, compressed size in bytes and SHA-256.

Before running a test, check the test's `HASH` against the [revocation list](revocation_list.txt). The list uses one hexadecimal hash per line. Lines starting with `#` are comments.
