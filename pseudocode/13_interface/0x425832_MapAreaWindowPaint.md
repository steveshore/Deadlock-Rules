# 0x425832 MapAreaWindowPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425832 |
| Name | MapAreaWindowPaint |
| Range | 0x425832-0x425841 15 sha256:c092ce807e41029afa6a1bc7bc8501cdfc815df459b7d123002b6bb068c96925 |
| System | 13 |
| File | 13_interface/0x425832_MapAreaWindowPaint.md |
| Status | written |
| Build order | 1 |
| Tracker | 838 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the map-area window) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x421153 OffScreenPictureWindowPaint |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Copies the map-area window's off-screen picture to the window (0x421153).

## How it is used

The WM_PAINT step of the map-area window procedure 0x425ebc, run whether or not the busy flags 0x47fa90 are set.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x425832-0x425833
OffScreenPictureWindowPaint 0x421153(argument 1)     # the window ; 0x425835-0x425838
frame pop ebp; ret 4                                         ; 0x42583d-0x42583e
```
