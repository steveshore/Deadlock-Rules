# 0x428168 AllWorkersHomeApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428168 |
| Name | AllWorkersHomeApply |
| Range | 0x428168-0x4281d3 107 sha256:014a4f8105e923ace8653e88fa3713af24e1c583378717eb5b27ea90f855fed7 |
| System | 6 |
| File | 06_buildings/0x428168_AllWorkersHomeApply.md |
| Status | written |
| Build order | 1 |
| Tracker | 899 |
| Rules | B14 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 5 (i8 family) |
| Writes | building + 0x18 (u8 workers) |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x4459c0 ReceiveAllWorkersHome; 0x4459e0 SendAllWorkersHome |
| Data | none |
| Tests |  |

## What it does

Command 27, all workers home (spec B14): over the 36 squares in grid order, every building that is not housing gets 0 workers, and each housing gets the smaller of the happy colonist icons still left (0x440114) and its room (0x4280c8), which is then taken from what is left. Housing gets its count set, not added to, so its old workers do not count.

## How it is used

Run by the command 27 receiver 0x4459c0 and, locally, by its sender 0x4459e0 after the command is sent.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x428168-0x428170
ptr territory = argument 1                                       ; 0x428171
// happy is the local [ebp - 4] (happy colonist icons, then what is left of them); unhappy is [ebp - 8], not used afterwards
HappyAndUnhappyColonistIcons 0x440114(territory, address of i32 happy, address of i32 unhappy) ; 0x428174-0x42817d
i32 square = 0                                                   ; 0x428182
while square < 36 (signed)     # tested after each square; 0 passes it ; 0x4281c5-0x4281c8
    ptr building = u32[territory + 0x154 + square * 32]     # building of the square, 0 when empty ; 0x428184-0x428189
    if building != 0                                             ; 0x428190-0x428192
        if sx8(i8[building + 5]) == 13     # housing             ; 0x428194-0x42819b
            i32 limit = WorkerLimitOfBuilding 0x4280c8(building)     # its room in icons ; 0x42819d-0x4281a3
            i32 taken = limit if happy >= limit (signed), else happy     # the smaller of the two ; 0x4281a6-0x4281b6
            happy = happy - taken                                ; 0x4281b8
            u8[building + 0x18] = trunc8(taken)     # workers (colonists at home) ; 0x4281bb-0x4281be
        else
            u8[building + 0x18] = 0     # every other building loses its workers ; 0x4281c0
        end
    end
    square = square + 1                                          ; 0x4281c4
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4281ca-0x4281d0
```
