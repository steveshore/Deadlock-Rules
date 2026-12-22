# 0x42568e MapAreaWindowAnimationTimerStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42568e |
| Name | MapAreaWindowAnimationTimerStart |
| Range | 0x42568e-0x4256a3 21 sha256:7da4913099fef065f33d63e2627f6bdd67c8fec26e1c41476e71543d4bc93dba |
| System | 13 |
| File | 13_interface/0x42568e_MapAreaWindowAnimationTimerStart.md |
| Status | written |
| Build order | 0 |
| Tracker | 832 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the map-area window) |
| Returns | none (eax holds the result of SetTimer; not read) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465a37 |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Starts timer 1 of the map-area window at 66 milliseconds with no timer routine, so its ticks come as WM_TIMER messages.

## How it is used

The WM_CREATE step of the map-area window procedure 0x425ebc; each tick runs 0x4257c9.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x42568e-0x42568f
SetTimer 0x465a37(argument 1, 1, 66, 0)     # window, timer 1, every 66 milliseconds, no timer routine: the ticks come as WM_TIMER ; 0x425691-0x42569a
frame pop ebp; ret 4                                         ; 0x42569f-0x4256a0
```
