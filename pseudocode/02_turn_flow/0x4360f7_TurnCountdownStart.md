# 0x4360f7 TurnCountdownStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4360f7 |
| Name | TurnCountdownStart |
| Range | 0x4360f7-0x43611a 35 sha256:c91e69c6f76288da78a148b61d7fbf93cb6815e54577a160d1e3e700d47e509f |
| System | 2 |
| File | 02_turn_flow/0x4360f7_TurnCountdownStart.md |
| Status | written |
| Build order | 6 |
| Tracker | 1150 |
| Rules | T2 |
| Arguments | stdcall ret 4; seconds:u32@[ebp+8] (the countdown length in seconds, shown on the toolbar: Auto End seconds 0x47fb7c or Last Player seconds 0x47fb84) |
| Returns | none (eax is left as 0x44c16c left it) |
| Reads | none |
| Writes | 0x4d1e88:u32 countdown start time (milliseconds from timeGetTime); 0x47a748:u32 countdown running (1) |
| Random | none |
| Calls | 0x465b81; 0x44c16c ToolbarCountdownSecondsSet |
| Called by | 0x4361eb LastPlayerCountdownStartWhenDue; 0x438579 SavedGameFileRead; 0x4424e5 NetworkSynchronizationWait |
| Data | none |
| Tests |  |

## What it does

Starts the turn countdown (spec T2): stores the current time from timeGetTime as the start time (0x4d1e88), sets the running flag (0x47a748) to 1, and shows the given seconds on the toolbar through 0x44c16c.

## How it is used

Auto End starts it at every turn start (NetworkSynchronizationWait 0x4424e5) and at game start (0x438579), with the Auto End seconds; LastPlayerCountdownStartWhenDue 0x4361eb starts it with the Last Player seconds. The tick 0x43611a measures the time left from the start time.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4360f7-0x4360f8
u32 now = timeGetTime 0x465b81()     # milliseconds since Windows started ; 0x4360fa
u32[0x4d1e88] = now     # countdown start time                   ; 0x4360ff
u32[0x47a748] = 1     # countdown running                        ; 0x436104
ToolbarCountdownSecondsSet 0x44c16c(seconds)     # show the countdown seconds on the toolbar (seconds = argument 1) ; 0x43610e-0x436111
frame pop ebp; ret 4                                             ; 0x436116-0x436117
```
