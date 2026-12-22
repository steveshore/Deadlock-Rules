# 0x416c2c ComputerPlayerFreeWorkersCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416c2c |
| Name | ComputerPlayerFreeWorkersCount |
| Range | 0x416c2c-0x416c7c 80 sha256:f52e630fdb16774d5dc59db60084d6c7bce84268c8186708e81c681f7889478f |
| System | 12 |
| File | 12_computer_players/0x416c2c_ComputerPlayerFreeWorkersCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 555 |
| Rules | F33.7 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, not read); list:ptr@[ebp+0xc] (first node of the colony's circular territory list; the callers pass 0x4b4d60 or the list they were given) |
| Returns | i32@eax the workers in all housing buildings of the listed territories, 0 or more |
| Reads | node+0:ptr territory record; node+4:ptr next node; territory+0x154+32 x square:ptr building of square 0 to 35 (square record + 0x14); building+5:i8 family; building+0x18:i8 workers |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x416c7c ComputerPlayerPowerPlantsStaff; 0x416fcd LaborMinisterFreeWorkersShareOut |
| Data | buildings.csv |
| Tests | T3-0x416c2c-01 |

## What it does

Adds up the workers (+0x18) of every housing building (family 13) on the 36 squares of every territory in the circular list, starting at the given node and stopping when the list comes back to it. These are the colony's free workers that Labor's share-out and the worker requests give out (F33.7).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x416c2c-0x416c33
ptr node = argument 2     # list: first node of a circular list of territory nodes (+0 territory record, +4 next node) ; 0x416c34
ptr first_node = node                                        ; 0x416c37
i32 free_workers = 0                                         ; 0x416c3a-0x416c3c
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x416c6c-0x416c6f
    ptr territory = u32[node + 0]                            ; 0x416c3f
    i32 square = 0                                           ; 0x416c41
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416c64-0x416c67
        ptr building = u32[territory + square * 32 + 0x154]     # square record + 0x14 building pointer ; 0x416c43-0x416c48
        if building != 0                                     ; 0x416c4f-0x416c51
            if sx8(i8[building + 5]) == 13     # family 13, housing ; 0x416c53-0x416c5a
                free_workers = free_workers + sx8(i8[building + 0x18])     # workers ; 0x416c5c-0x416c60
            end
        end
        square = square + 1                                  ; 0x416c63
    end
    node = u32[node + 4]     # next node                     ; 0x416c69
end
return free_workers                                          ; 0x416c71
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8     ; 0x416c74-0x416c79
```
