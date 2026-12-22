# 0x41d1d3 ComputerTaskForceOfKindCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d1d3 |
| Name | ComputerTaskForceOfKindCount |
| Range | 0x41d1d3-0x41d20c 57 sha256:72cdfd3be5c969ed58692de334632f6d4ac443c3909cb9d6d710e6ddae23f947 |
| System | 12 |
| File | 12_computer_players/0x41d1d3_ComputerTaskForceOfKindCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 657 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); kind:u32@[ebp+0xc] (task-force kind 0 None to 14 Suicide) |
| Returns | i32@eax the number of the player's 8 task-force records of that kind, 0 to 8 |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i: record + 0 (u32 kind) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41c2f8 ComputerTaskForceFill |
| Data | none |
| Tests |  |

## What it does

Counts the player's task-force records (8) whose kind equals the kind passed.

## How it is used

Called by the task-force fill 0x41c2f8 with kind 5 (Transport Units): a new Transport Units task force is made only while the player has fewer than 2.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41d1d3-0x41d1d8
u32 kind = argument 2                                            ; 0x41d1d9
i32 player = argument 1                                          ; 0x41d1dc
i32 count = 0                                                    ; 0x41d1df
i32 index = 0                                                    ; 0x41d1e1
while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d1fe-0x41d201
    i32 index_words = (index << 5) + index     # index x 33 (wraps); x 4 below gives index x 0x84 ; 0x41d1e3-0x41d1e8
    ptr player_records = 0x4b6904 + player * 0x84 * 8     # task-force records, player x 0x420 (imul lower 32 bits kept) ; 0x41d1ea-0x41d1f0
    if kind == u32[player_records + index_words * 4]     # record + 0 kind ; 0x41d1f7-0x41d1fa
        count = count + 1                                        ; 0x41d1fc
    end
    index = index + 1                                            ; 0x41d1fd
end
return count                                                     ; 0x41d203
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41d205-0x41d209
```
