# 0x416eb1 ComputerPlayerMinisterWorkerCountsClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416eb1 |
| Name | ComputerPlayerMinisterWorkerCountsClear |
| Range | 0x416eb1-0x416edc 43 sha256:b13c6679a7c56261da55c067038f16fa469cf853a58ff7593f37b1810cb49504 |
| System | 12 |
| File | 12_computer_players/0x416eb1_ComputerPlayerMinisterWorkerCountsClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 557 |
| Rules | F33.6 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | none |
| Writes | 0x4ed566+0x42:u16 workers given to each minister (minister slot + 0x42; slots at player record 0x4ed50c + 0x25e x player + 0x5a + 0x56 x slot, slots 0 to 5) |
| Random | none |
| Calls | none |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate |
| Data | none |
| Tests | T3-0x416eb1-01 |

## What it does

Sets the workers-given count (+0x42) of all six minister slots of the player to 0, before the turn's worker share-out fills them again (F33.7).

## How it is used

Called by the budget allocator 0x412aa2 (F33.6) right after the grants and requests are summed (0x412555).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x416eb1-0x416eb4
i32 player = argument 1                                      ; 0x416eb5
i32 slot = 0                                                 ; 0x416eb8
while slot < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416ed2-0x416ed5
    ptr slot_record = player * 0x25e + slot * 0x56 + 0x4ed566     # player record 0x4ed50c + 0x5a: minister slot ; 0x416eba-0x416ec5
    u16[slot_record + 0x42] = 0     # workers given to the minister ; 0x416ecb
    slot = slot + 1                                          ; 0x416ed1
end
frame pop ebx; pop ebp; ret 4                                ; 0x416ed7-0x416ed9
```
