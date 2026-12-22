# 0x42277d UnitListContainsUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42277d |
| Name | UnitListContainsUnit |
| Range | 0x42277d-0x4227a4 39 sha256:8da8f850cedef41eeb3c6c23695770c58b318bcf7c368c82d9f0942aaa83d301 |
| System | 8 |
| File | 08_units_movement/0x42277d_UnitListContainsUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 769 |
| Rules |  |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); list_head:ptr@[ebp+0xc] (address of a list-head pointer, such as territory + 0x76 defenders or + 0x7a invaders) |
| Returns | i32@eax 1 when the unit is in the list, else 0 |
| Reads | list_head + 0 (ptr first unit of the list); unit + 0x54 (ptr next unit of the list) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4227fb UnitRemoveWithCargo; 0x434387 UnitDropOnWorldMapTerritory; 0x4560ad MissionAllowedForUnitGroup; 0x456535 UnitOrdersDialogCommand |
| Data | none |
| Tests | T3-0x42277d-01 |

## What it does

Walks a unit list from its head along the next links (unit + 0x54) and gives 1 when the given unit is in it, 0 when the list ends without it.

## How it is used

Used to tell whether a unit is in its territory's defender list (+ 0x76) or the invader list (+ 0x7a).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42277d-0x42277e
ptr unit = argument 1                                            ; 0x422780
ptr list_head = argument 2     # address of a list head, such as territory + 0x76 ; 0x422783
ptr entry = u32[list_head]     # first unit of the list          ; 0x422786
while entry != 0     # tested before the first pass at 0x422788-0x42278a and after each pass at 0x42279a-0x42279c ; 0x422788-0x42278a, 0x42279a-0x42279c
    if unit == entry                                             ; 0x42278c-0x42278e
        return 1     # jumps to the frame exit                   ; 0x422790-0x422795
    end
    entry = u32[entry + 0x54]     # next unit of the list        ; 0x422797
end
return 0                                                         ; 0x42279e
frame pop ebp; ret 8                                             ; 0x4227a0-0x4227a1
```
