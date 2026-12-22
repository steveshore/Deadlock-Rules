# 0x417628 ComputerPlayerFinishedBuildingOfTypeFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417628 |
| Name | ComputerPlayerFinishedBuildingOfTypeFind |
| Range | 0x417628-0x417676 78 sha256:04104d98afe50bee9c26fd026d8ea78bc69eed5b62828a90e75de7c6ab339952 |
| System | 12 |
| File | 12_computer_players/0x417628_ComputerPlayerFinishedBuildingOfTypeFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 565 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; type:i32@[ebp+8] (building type); list:ptr@[ebp+0xc] (first node of a circular territory list; the caller passes the colony list 0x4b4d60); territory_out:ptr@[ebp+0x10] (32-bit place that receives the territory searched) |
| Returns | ptr@eax the first finished building of the type, in list order and square order 0 to 35; 0 when there is none |
| Reads | node+0:ptr territory record; node+4:ptr next node; territory+0x154+32 x square:ptr building of square 0 to 35 (square record + 0x14); building+4:i8 type; building+0x14:u16 labor left (0 = finished) |
| Writes | territory_out+0:ptr the territory of the building found, or the last territory searched when none is found |
| Random | none |
| Calls | none |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun |
| Data | none |
| Tests | T3-0x417628-01 |

## What it does

Searches the territories of the circular list, from the given node round to it again, square by square, for a building of the given type whose labor left (+0x14) is 0, and returns it with its territory written to territory_out.

## How it is used

The opening script runner 0x417800 uses it for operation 3, queue a unit at the colony's first finished building of type b1 (F33.16 .366860).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi   ; 0x417628-0x41762d
ptr territory_out = argument 3                               ; 0x41762e
ptr node = argument 2     # list: first node of a circular list of territory nodes (+0 territory record, +4 next node) ; 0x417631
ptr first_node = node                                        ; 0x417634
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x417668-0x41766b
    u32[territory_out] = u32[node + 0]     # the territory being searched ; 0x417637-0x417639
    i32 square = 0                                           ; 0x41763b
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417660-0x417663
        ptr building = u32[u32[territory_out] + square * 32 + 0x154]     # square record + 0x14 building pointer ; 0x41763d-0x417644
        if building != 0                                     ; 0x41764b-0x41764d
            if sx8(i8[building + 4]) == argument 1     # building type ; 0x41764f-0x417656
                if u16[building + 0x14] == 0     # labor left 0: finished ; 0x417658-0x41765d
                    return building     # jumps to the frame exit ; 0x41765d
                end
            end
        end
        square = square + 1                                  ; 0x41765f
    end
    node = u32[node + 4]     # next node                     ; 0x417665
end
return 0     # none found; territory_out keeps the last territory searched ; 0x41766d
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0xc            ; 0x41766f-0x417673
```
