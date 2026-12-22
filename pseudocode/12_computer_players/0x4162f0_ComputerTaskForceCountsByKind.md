# 0x4162f0 ComputerTaskForceCountsByKind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4162f0 |
| Name | ComputerTaskForceCountsByKind |
| Range | 0x4162f0-0x41634e 94 sha256:78a5fbfd620d755d4399396cb7f1f590ef5373ecb7f2611ec7de81d82e899df5 |
| System | 12 |
| File | 12_computer_players/0x4162f0_ComputerTaskForceCountsByKind.md |
| Status | written |
| Build order | 0 |
| Tracker | 546 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i: record + 0 (u32 kind, 0 None to 14 Suicide) |
| Writes | 0x4b5680-0x4b56bc:u32 task-force counts, 15, one per kind 0 to 14 (cleared, fill 0x45f34c, then counted) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | none |
| Tests | T3-0x4162f0-01 |

## What it does

Counts the kinds of the player's 8 task-force records into 0x4b5680 (empty records count as kind 0, None); a Ghosts task force (kind 9) also counts as Attack (kind 3).

## How it is used

Called by the build-up script runner 0x4163b4 after the unit and building counts.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4162f0-0x4162f5
i32 player = argument 1                                          ; 0x4162f6
ptr task_forces = 0x4b6904     # 8 records of 0x84 bytes per player, 0x420 bytes per player ; 0x4162f9
ptr counts = 0x4b5680                                            ; 0x4162fe
call 0x45f34c(counts, 0, 0x3c)     # memset: the 15 counts (one per task-force kind 0 to 14) set to 0 ; 0x416303-0x41630d
i32 index = 0                                                    ; 0x416310
while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416342-0x416345
    if u32[task_forces + player * 0x420 + index * 0x84] == 9     # kind Ghosts (index x 33 x 4; player x 0x84 x 8, imul lower 32 bits kept) ; 0x416312-0x416326
        u32[counts + 0xc] = u32[counts + 0xc] + 1     # Ghosts also counted as Attack (kind 3) ; 0x416328
    end
    u32 kind = u32[task_forces + player * 0x420 + index * 0x84]     # the task force's kind, + 0 ; 0x41632b-0x41633b
    u32[counts + kind * 4] = u32[counts + kind * 4] + 1          ; 0x41633e
    index = index + 1                                            ; 0x416341
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x416347-0x41634b
```
