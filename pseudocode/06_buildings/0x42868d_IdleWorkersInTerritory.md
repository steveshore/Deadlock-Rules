# 0x42868d IdleWorkersInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42868d |
| Name | IdleWorkersInTerritory |
| Range | 0x42868d-0x4286cd 64 sha256:c04eb1b4fdb2b5ed1c6cfb2dbc0f5d53e96152d10df1da194027afe029f177db |
| System | 6 |
| File | 06_buildings/0x42868d_IdleWorkersInTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 908 |
| Rules | B13 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the idle colonists: the sum of the workers of every finished housing of the territory |
| Reads | territory + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 5 (i8 family), + 0x14 (u16 labor left), + 0x18 (i8 workers) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x417493; 0x42879b IdleColonistsPutToWork |
| Data | none |
| Tests | T3-0x42868d-01 |

## What it does

Counts the territory's idle colonists (spec B13): the sum of the workers (+ 0x18) of every housing (family 13) with no labor left over its 36 squares. The materials flag is not looked at.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x42868d-0x428691
ptr territory = argument 1                                       ; 0x428692
i32 idle = 0                                                     ; 0x428695
i32 square = 0                                                   ; 0x428697
while square < 36 (signed)     # tested after each square; 0 passes it ; 0x4286c0-0x4286c3
    ptr building = u32[territory + 0x154 + square * 32]     # building of the square, 0 when empty ; 0x428699-0x42869e
    if building != 0 and sx8(i8[building + 5]) == 13 and u16[building + 0x14] == 0     # finished housing ; 0x4286a5-0x4286b7
        idle = idle + sx8(i8[building + 0x18])     # colonists at home ; 0x4286b9-0x4286bd
    end
    square = square + 1                                          ; 0x4286bf
end
return idle                                                      ; 0x4286c5
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x4286c7-0x4286ca
```
