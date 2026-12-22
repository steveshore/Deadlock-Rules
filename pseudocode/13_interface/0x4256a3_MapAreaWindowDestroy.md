# 0x4256a3 MapAreaWindowDestroy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4256a3 |
| Name | MapAreaWindowDestroy |
| Range | 0x4256a3-0x4256bd 26 sha256:5042a12f142dc9b0c5aa060ce2418abd9dc4eacdc286cb551159c6ef53a31cef |
| System | 13 |
| File | 13_interface/0x4256a3_MapAreaWindowDestroy.md |
| Status | written |
| Build order | 4 |
| Tracker | 833 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the map-area window) |
| Returns | none |
| Reads | none |
| Writes | none (the window's stored picture through 0x421115) |
| Random | none |
| Calls | 0x465941; 0x421115 OffScreenPictureWindowSurfaceFree |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Stops the map-area window's 66-millisecond timer 1 and frees its off-screen picture (0x421115).

## How it is used

The WM_DESTROY step of the map-area window procedure 0x425ebc.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4256a3-0x4256a6
u32 window = argument 1                                      ; 0x4256a7
KillTimer 0x465941(window, 1)     # timer 1, started by 0x42568e ; 0x4256aa-0x4256ad
OffScreenPictureWindowSurfaceFree 0x421115(window)           ; 0x4256b2-0x4256b3
frame pop ebx; pop ebp; ret 4                                ; 0x4256b8-0x4256ba
```
