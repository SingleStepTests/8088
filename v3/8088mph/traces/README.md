# 8088 MPH execution traces

These traces accompany the [CPU test source files](../sources/). Each CSV contains a header and 6,699 clock samples.

| Local copy                                         | Source                                                                                                                                         |
| -------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| [8088_cycle_trace_02.txt](8088_cycle_trace_02.txt) | [Arduino8088 trace without DMA](https://gist.github.com/dbalsom/0e6a3aa8a9a1c3686ba09635d1b23587)                                              |
| [xtserver.csv](xtserver.csv)                       | [IBM XT hardware trace](https://docs.google.com/spreadsheets/d/1ZgNkTEHVbSulKUHC_IPrpmRIz_3nFvVN1hzXBS1z7Aw/edit?gid=935268367#gid=935268367)  |
| [martypc.csv](martypc.csv)                         | [MartyPC emulator trace](https://docs.google.com/spreadsheets/d/1bHCCSa8Eu0qO4Mi1Pvv9S0dJOlj2C9OA9-L-N3xv8TQ/edit?gid=397810124#gid=397810124) |

The [READY schedule](../ready.csv) uses row numbers from `xtserver.csv`, counting the header as row 1. See [trace alignment](../README.md#trace-alignment-and-verification) for the mapping to MOO clocks.
