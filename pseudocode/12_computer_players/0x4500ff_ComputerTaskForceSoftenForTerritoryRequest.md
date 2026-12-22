# 0x4500ff ComputerTaskForceSoftenForTerritoryRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4500ff |
| Name | ComputerTaskForceSoftenForTerritoryRequest |
| Range | 0x4500ff-0x4501a1 162 sha256:0ce377f962d70da90b4375e3f08cf33dd8d1ea9f8fba2fd0711a84f76f70e91a |
| System | 12 |
| File | 12_computer_players/0x4500ff_ComputerTaskForceSoftenForTerritoryRequest.md |
| Status | written |
| Build order | 5 |
| Tracker | 1778 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6); enemy:i32@[ebp+0xc] (enemy player number for a new task force; -1 from Expand); territory:ptr@[ebp+0x10] (target territory record) |
| Returns | ptr@eax the player's Soften or Pummel task force whose destination is the territory, when its + 0x1c is set; else 0 (also after a new Soften task force was made) |
| Reads | 0x4b6904:u32 task-force records, + 0 kind (0x84 bytes each, 8 per player, 0x420 bytes per player); 0x4b6914:ptr task-force records + 0x10 destination; task_force + 0x1c (u32 has struck for Soften, has a target for Pummel) |
| Writes | none (the new task force is written by 0x41cec4) |
| Random | none |
| Calls | 0x41cec4 ComputerTaskForceCreate |
| Called by | 0x41e079 ComputerTaskForceExpandAction; 0x450a29 ComputerTaskForceAttackFallbackDestinationSet; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x4500ff-01 |

## What it does

Looks through the player's 8 task forces for the first Soften (kind 7) or Pummel (kind 12) one whose destination is the territory. With none it makes a Soften task force for the territory (0x41cec4: region 0, the enemy given, kind 7, weight 90) and returns 0; with one it returns that task force when its + 0x1c is set, else 0.

## How it is used

Expand 0x41e079 (enemy -1, for a target whose + 0x648 is above 0), the no-target step 0x450a29 and Attack and Ghosts 0x450d1b (0x450de2, 0x450eab, for a target with defenses) ignore the result; only 0x450e52 uses it: it ends the task force returned and strikes (0x4505c0), else moves.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4500ff-0x450104
ptr territory = argument 3     # the target territory record     ; 0x450105
i32 player = argument 1                                          ; 0x450108
ptr found = 0                                                    ; 0x45010b
i32 slot = 0                                                     ; 0x45010d
# task force record = 0x4b6904 + player x 0x420 + slot x 0x84 (8 per player); +0 kind, +0x10 destination
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45010f
    i32 index = slot * 33     # slot << 5 + slot, in 32-bit numbers ; 0x45010f-0x450114
    ptr player_task_forces = 0x4b6904 + player * 0x420     # player x 0x84 x 8, signed, lower 32 bits kept ; 0x450116-0x45011c
    if u32[player_task_forces + index * 4] == 7 or u32[player_task_forces + index * 4] == 12     # kind 7 Soften or 12 Pummel; the second test works out index and base again ; 0x450123-0x450141
        index = slot * 33                                        ; 0x450143-0x450148
        ptr player_destinations = 0x4b6914 + player * 0x420     # task force + 0x10 destination ; 0x45014a-0x450150
        if territory == u32[player_destinations + index * 4]     ; 0x450157-0x45015a
            found = 0x4b6904 + player * 0x420 + slot * 0x84     # both products signed, lower 32 bits kept ; 0x45015c-0x45016a
            go to done     # leaves the loop at the first match ; 0x450170
        end
    end
    slot = slot + 1                                              ; 0x450172
end     # loop test: slot < 8 (signed)                           ; 0x450173-0x450176
done: if found == 0     # no Soften or Pummel task force has this destination ; 0x450178-0x45017a
    ComputerTaskForceCreate 0x41cec4(player, 0, argument 2, territory, 7, 90)     # creates a Soften task force: region 0, the enemy, the territory as destination, kind 7, weight 90; its result is dropped ; 0x45017c-0x450187
    return 0     # jumps to the shared exit                      ; 0x45018c, 0x450198
end
if u32[found + 0x1c] == 0, return 0     # the one found has not struck (Soften) or not found a target (Pummel) ; 0x45018e-0x450192, 0x450198
return found                                                     ; 0x450194-0x450196
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x45019a-0x45019e
```
