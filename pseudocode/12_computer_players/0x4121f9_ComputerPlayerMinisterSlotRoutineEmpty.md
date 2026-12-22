# 0x4121f9 ComputerPlayerMinisterSlotRoutineEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4121f9 |
| Name | ComputerPlayerMinisterSlotRoutineEmpty |
| Range | 0x4121f9-0x412200 7 sha256:a3f42c7c1cf34805a06c2d564bca0ffc9f0d3eeacd55f65ab1c8024692ea64b5 |
| System | 12 |
| File | 12_computer_players/0x4121f9_ComputerPlayerMinisterSlotRoutineEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 473 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, not read); slot:ptr@[ebp+0xc] (minister slot, not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr in 0x4120a4 |
| Data | none |
| Tests |  |

## What it does

Does nothing. It is the placeholder put in all three routine pointers (score, orders, follow-up) of every minister slot by the personality setup 0x4120a4; the save layout treats 0x4121f9 as 'none' (.511193).

## How it is used

Its address is stored by 0x4120a4 (0x412117, 0x412122, 0x41212d) and is called by the phase runner 0x412eef through a slot pointer for any slot whose routines the personality's setup did not replace.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4121f9-0x4121fa
# does nothing: both arguments (player number, minister slot) are left unread
frame pop ebp; ret 8                                             ; 0x4121fc-0x4121fd
```
