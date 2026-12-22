# 0x41d0f1 ComputerTaskForceOfKindFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d0f1 |
| Name | ComputerTaskForceOfKindFind |
| Range | 0x41d0f1-0x41d13c 75 sha256:5dc2d08164f814d9aea512b654e71180f7302d86e7ff995c27b8166a1c45def6 |
| System | 12 |
| File | 12_computer_players/0x41d0f1_ComputerTaskForceOfKindFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 655 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); kind:u32@[ebp+0xc] (task-force kind 0 None to 14 Suicide) |
| Returns | ptr@eax the player's first task-force record (index 0 to 7) of that kind; 0 when there is none |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i: record + 0 (u32 kind) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x411849 WilliamTheCoolColonizersQueue; 0x411957 WilliamTheCoolTurn; 0x411ab0 PsychoPsusieWarStep; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41ddd2; 0x41e307 ComputerTaskForceSoftenAction; 0x41e4e3 ComputerTaskForceReserveAndDefendAction |
| Data | none |
| Tests | T3-0x41d0f1-01 |

## What it does

Gives the player's first task-force record, in index order 0 to 7, whose kind equals the kind passed, or 0 when none has it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41d0f1-0x41d0f6
u32 kind = argument 2                                            ; 0x41d0f7
i32 player = argument 1                                          ; 0x41d0fa
ptr task_forces = 0x4b6904     # 8 records of 0x84 bytes per player, 0x420 bytes per player ; 0x41d0fd
i32 index = 0                                                    ; 0x41d102
while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d12e-0x41d131
    i32 index_words = (index << 5) + index     # index x 33 (wraps); x 4 below gives index x 0x84 ; 0x41d104-0x41d109
    ptr player_records = task_forces + player * 0x84 * 8     # player x 0x420 (imul lower 32 bits kept) ; 0x41d10b-0x41d111
    if kind == u32[player_records + index_words * 4]     # record + 0 kind ; 0x41d114-0x41d117
        return task_forces + player * 0x420 + index * 0x84     # the record (imul lower 32 bits kept); jumps to the frame exit ; 0x41d119-0x41d12b
    end
    index = index + 1                                            ; 0x41d12d
end
return 0     # no task force of that kind                        ; 0x41d133
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41d135-0x41d139
```
