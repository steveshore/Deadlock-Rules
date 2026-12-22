# 0x41cec4 ComputerTaskForceCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cec4 |
| Name | ComputerTaskForceCreate |
| Range | 0x41cec4-0x41cf43 127 sha256:dd7de3da189757334a4f77cd838ef68bc1570834a462b3d1bb4486a1fa718d58 |
| System | 12 |
| File | 12_computer_players/0x41cec4_ComputerTaskForceCreate.md |
| Status | written |
| Build order | 4 |
| Tracker | 647 |
| Rules | F33.8; F33.10 |
| Arguments | stdcall ret 0x18; player:i32@[ebp+8] (player number); region:i32@[ebp+0xc] (lower 16 bits stored at task force + 0xc, the region number of a territory, -1 for none); enemy:i32@[ebp+0x10] (lower 16 bits stored at + 0x8, enemy player, -1 for none); destination:ptr@[ebp+0x14] (territory record stored at + 0x10, 0 for none); kind:i32@[ebp+0x18] (task-force kind 1 to 14); weight:i32@[ebp+0x1c] (lower 16 bits stored at + 0xe) |
| Returns | ptr@eax the new task-force record, or 0 when every slot of the player holds a higher weight |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number) |
| Writes | the claimed task-force record, all 0x84 bytes cleared (0x45f34c), then + 0 (u32 kind), + 0x8 (i16 enemy), + 0xa (i16 owner), + 0xc (i16 region), + 0xe (i16 weight), + 0x10 (ptr destination) |
| Random | none |
| Calls | 0x41bf98 ComputerTaskForceSlotOfLowestWeightClaim; 0x45f34c; 0x41c2f8 ComputerTaskForceFill |
| Called by | 0x411957 WilliamTheCoolTurn; 0x411ab0 PsychoPsusieWarStep; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x417800 ComputerPlayerOpeningScriptRun; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41b6aa WarMinisterColonizerExpandTaskForcesForm; 0x41ba63 WarMinisterOrders; 0x41bc04 ComputerTaskForceExpandForPurposeRequest; 0x41bccf ComputerPlayerAircraftRefuelSiteRequest; 0x41c2f8 ComputerTaskForceFill; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x41ddd2; 0x4500ff ComputerTaskForceSoftenForTerritoryRequest; 0x450b7e ComputerTaskForceAttackSplitIntoSuicide |
| Data | none |
| Tests | T3-0x41cec4-01 |

## What it does

Makes a task force of a kind for a player: claims the slot of lowest weight not above the given weight (0x41bf98, which ends the task force there first), clears the record and stores kind, enemy, owner, region, weight and destination, then fills it (0x41c2f8) unless it is Colonize Cont. (4) or Transport Units (5).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x41cec4-0x41cec9
i32 kind = argument 5                                        ; 0x41ceca
i32 player = argument 1                                      ; 0x41cecd
i32 slot = ComputerTaskForceSlotOfLowestWeightClaim 0x41bf98(player, argument 6 weight)     # ends the task force in that slot first ; 0x41ced0-0x41ced4
if slot == -1     # every slot holds a higher weight ; 0x41ced9-0x41cedc
    return 0                                                 ; 0x41cf3a
end
ptr task_force = 0x4b6904 + player * 0x420 + slot * 0x84     # computer task-force record; products signed, lower 32 bits kept ; 0x41cede-0x41ceec
call 0x45f34c(task_force, 0, 0x84)     # memset: clear the whole record; cdecl ; 0x41cef2-0x41ceff
u16[task_force + 0x8] enemy = trunc16(argument 3)            ; 0x41cf02-0x41cf06
u32[task_force + 0x0] kind = kind                            ; 0x41cf0a
u16[task_force + 0xc] region = trunc16(argument 2)           ; 0x41cf0c-0x41cf10
u32[task_force + 0x10] destination = argument 4              ; 0x41cf14-0x41cf17
u16[task_force + 0xe] weight = trunc16(argument 6)           ; 0x41cf1a-0x41cf1e
u16[task_force + 0xa] owner = trunc16(player)                ; 0x41cf22
if kind != 5 and kind != 4     # Transport Units and Colonize Cont. are not filled here ; 0x41cf26-0x41cf2e
    ComputerTaskForceFill 0x41c2f8(task_force)     # ComputerTaskForceFill    ; 0x41cf30-0x41cf31
end
return task_force                                            ; 0x41cf36-0x41cf38
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x18           ; 0x41cf3c-0x41cf40
```
