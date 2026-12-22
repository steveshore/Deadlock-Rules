# 0x417676 ComputerPlayerBuildingOfTypeFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417676 |
| Name | ComputerPlayerBuildingOfTypeFind |
| Range | 0x417676-0x4176bd 71 sha256:3f50567f81c1ea5ace7eb3ccbfea0158245d185a44ab474ff2f0d25196bd7880 |
| System | 12 |
| File | 12_computer_players/0x417676_ComputerPlayerBuildingOfTypeFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 566 |
| Rules | F33.16 (.366860) |
| Arguments | stdcall ret 0xc; type:i32@[ebp+8] (building type); list:ptr@[ebp+0xc] (first node of a circular territory list; the callers pass the colony list 0x4b4d60); territory_out:ptr@[ebp+0x10] (32-bit place that receives the territory searched) |
| Returns | ptr@eax the first building of the type, finished or not, in list order and square order 0 to 35; 0 when there is none |
| Reads | node+0:ptr territory record; node+4:ptr next node; territory+0x154+32 x square:ptr building of square 0 to 35 (square record + 0x14); building+4:i8 type |
| Writes | territory_out+0:ptr the territory of the building found, or the last territory searched when none is found |
| Random | none |
| Calls | none |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun |
| Data | none |
| Tests | T3-0x417676-01 |

## What it does

Searches the territories of the circular list, from the given node round to it again, square by square, for a building of the given type, finished or not, and returns it with its territory written to territory_out. It is 0x417628 without the labor-left test.

## How it is used

The opening script runner 0x417800 uses it twice (0x4178f2, 0x4179bd), for operation 1, add workers to the colony's first building of type b1 (F33.16 .366860).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi   ; 0x417676-0x41767b
ptr territory_out = argument 3                               ; 0x41767c
ptr node = argument 2     # list: first node of a circular list of territory nodes (+0 territory record, +4 next node) ; 0x41767f
ptr first_node = node                                        ; 0x417682
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x4176af-0x4176b2
    u32[territory_out] = u32[node + 0]     # the territory being searched ; 0x417685-0x417687
    i32 square = 0                                           ; 0x417689
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4176a7-0x4176aa
        ptr building = u32[u32[territory_out] + square * 32 + 0x154]     # square record + 0x14 building pointer ; 0x41768b-0x417692
        if building != 0                                     ; 0x417699-0x41769b
            if sx8(i8[building + 4]) == argument 1     # building type, finished or not ; 0x41769d-0x4176a4
                return building     # jumps to the frame exit ; 0x4176a4
            end
        end
        square = square + 1                                  ; 0x4176a6
    end
    node = u32[node + 4]     # next node                     ; 0x4176ac
end
return 0     # none found; territory_out keeps the last territory searched ; 0x4176b4
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0xc            ; 0x4176b6-0x4176ba
```
