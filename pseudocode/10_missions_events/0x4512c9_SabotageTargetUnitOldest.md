# 0x4512c9 SabotageTargetUnitOldest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4512c9 |
| Name | SabotageTargetUnitOldest |
| Range | 0x4512c9-0x45130a 65 sha256:7820524ee69716e45f92b3b5c6ac40d53ac6fb4f6a3ff2de9fb3528e0a1ef693 |
| System | 10 |
| File | 10_missions_events/0x4512c9_SabotageTargetUnitOldest.md |
| Status | written |
| Build order | 0 |
| Tracker | 1803 |
| Rules | F27.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the target) |
| Returns | ptr@eax the defender unit of class 2, 3 or 9 with the lowest unit number, or 0 when there is none |
| Reads | territory + 0x76 (ptr defenders list); unit + 0x0 (u16 unit number), + 0x7 (u8 unit class), + 0x54 (ptr next unit) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x451365 MissionPassResultsApply |
| Data | units.csv |
| Tests | T3-0x4512c9-01 |

## What it does

Walks the territory's defenders list and returns the artillery, aircraft or warhead (unit class 2, 3 or 9) with the lowest unit number (unit + 0, the oldest); the first of equal numbers is kept; 0 when the list holds none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4512c9-0x4512cc
ptr target = 0                                                   ; 0x4512cd
i32 lowest = 0x7fffffff                                          ; 0x4512cf
ptr territory = argument 1                                       ; 0x4512d4
ptr unit = u32[territory + 0x76]     # head of the defenders list ; 0x4512d7
while unit != 0     # tested before the first pass at 0x4512da and at the end of each pass ; 0x4512da-0x4512dc, 0x4512ff-0x451301
{
    u8 class = u8[unit + 0x7]                                    ; 0x4512de
    # class - 2 below 2 unsigned (class 2 artillery or 3 aircraft), or class - 2 - 2 - 5 == 0 (class 9 warhead)
    if trunc8(class - 2) < 2 (unsigned) or trunc8(class - 9) == 0     # add 0xfe, sub 2, sub 5 ; 0x4512e1-0x4512ee
        if zx16(u16[unit + 0x0]) < lowest (signed)     # unit number; the first of equal numbers is kept ; 0x4512f0-0x4512f5
            target = unit                                        ; 0x4512f7
            lowest = zx16(u16[unit + 0x0])                       ; 0x4512f9
        end
    end
    unit = u32[unit + 0x54]     # next unit in the list          ; 0x4512fc
}
return target     # 0 when there is none                         ; 0x451303
frame pop ebx; pop ebp; ret 4                                    ; 0x451305-0x451307
```
