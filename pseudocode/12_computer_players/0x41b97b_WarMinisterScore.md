# 0x41b97b WarMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b97b |
| Name | WarMinisterScore |
| Range | 0x41b97b-0x41ba63 232 sha256:8c7d95f5170c7dc05f7a71691efafab7ff9f992d55500f18a9f0d579ddb02d79 |
| System | 12 |
| File | 12_computer_players/0x41b97b_WarMinisterScore.md |
| Status | written |
| Build order | 6 |
| Tracker | 629 |
| Rules | F33.10; F33.15 + F33.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the War minister's slot, player record + 0x5a + 0x56 x slot; + 0x0 i8 its position) |
| Returns | none |
| Reads | 0x4b5f9c:ptr War's current minister slot (read back after the wish); slot + 0x0 (i8 position), + 0x3c (i16 upkeep request), + 0x44 (i16 wanted building type); 0x4ed50c:player records of 0x25e bytes, slots 0 to 6 (the address is used as a number); 0x4b6904:task-force records, 0x420 bytes per player (the address is used as a number); 0x4b6048:War's building counts by continent and family, 0x7bc bytes (the address is passed to 0x4138e1); 0x4b4d60:first entry of the colony's territory list ring (the address is passed to 0x412653 and 0x4126fe) |
| Writes | 0x4b5f98:ptr War's current player record; 0x4b5f9c:ptr War's current minister slot; 0x4b51f0:u16 worker leftover flags, one per minister slot (this slot's set to 0); 0x4b68e8:ptr task-force cursor by player (set to the player's first task-force record); slot + 0x26 to + 0x3d (12 u16 requested amounts, cleared), + 0x3c (u16 upkeep request), + 0x40 (u16 upkeep at the start), + 0x44 (u16 wanted building type) |
| Random | none |
| Calls | 0x4138e1 ComputerPlayerMinisterBuildingCountsByContinentAndFamily; 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x41cfcb ComputerTaskForceFillAll; 0x41b6aa WarMinisterColonizerExpandTaskForcesForm; 0x41b78c WarMinisterUnitNeedsByContinent; 0x41abde WarMinisterUnitsOnOrderByContinent; 0x41b376 WarMinisterWantedBuildingChoose; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest; 0x41ac65 WarMinisterUnitRequestsFromBuildings; 0x41b864 WarMinisterQueuedUnitsMissingMaterialsRequest |
| Called by | ptr@0x470b9c |
| Data | none |
| Tests |  |

## What it does

War's score step (spec F33.6, F33.10): sets War's current player record and slot, clears the slot's worker leftover flag, puts the player's task-force cursor on its first record, counts War's buildings (0x4138e1 into 0x4b6048), clears the twelve requested amounts and sets the upkeep request and its start copy to the buildings' upkeep (0x412653). Then it fills all task forces (0x41cfcb), forms colonizer Expand task forces (0x41b6aa), works out unit needs and units on order (0x41b78c, 0x41abde), chooses the wanted building (0x41b376, kept at slot + 0x44 and, when not 0, its cost added by 0x4125bb), adds the largest upkeep rise (0x4126fe) when the upkeep request is still at its start, and adds the unit requests (0x41ac65, 0x41b864).

## How it is used

Called through the minister step table (pointer at 0x470b9c, War's score step) in the score phase. Draw order: first the first-generator draws of 0x41b6aa (one per colonizer task force given a random purpose), then the one first-generator draw of 0x41b376 (0x41b625); 0x41cfcb, 0x41cec4 and the other callees draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x41b97b-0x41b980
ptr slot = argument 2     # the War minister's slot (+ 0x0 i8 its position) ; 0x41b981
i32 player = argument 1     # kept in register ebx to the end; WarMinisterUnitRequestsFromBuildings 0x41ac65 reads that register in its Missile Base case ; 0x41b984
u32[0x4b5f98] = 0x4ed50c + player * 0x25e     # War's current player record (read by War's unit orders); product signed, lower 32 bits kept ; 0x41b987-0x41b993
u32[0x4b5f9c] = slot     # War's current minister slot       ; 0x41b998
u16[0x4b51f0 + sx8(i8[slot]) * 2] = 0     # worker leftover flag of this minister slot cleared ; 0x41b99e-0x41b9a1
u32[0x4b68e8 + player * 4] = 0x4b6904 + player * 0x420     # the player's task-force cursor back to its first task-force record; product signed, lower 32 bits kept ; 0x41b9ab-0x41b9b7
ComputerPlayerMinisterBuildingCountsByContinentAndFamily 0x4138e1(player, 1, 0x4b6048)     # counts of War's buildings (minister 1) by continent and family into 0x4b6048 ; 0x41b9be-0x41b9c6
call 0x45f34c(slot + 0x26, 0, 0x18)     # C runtime memset, cdecl: the 12 requested amounts (16-bit) cleared ; 0x41b9cb-0x41b9d8
i32 upkeep = ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60)     # 0x4b4d60: first entry of the colony's territory list ring ; 0x41b9db-0x41b9e2
u16[slot + 0x3c] = trunc16(upkeep)     # upkeep request      ; 0x41b9e7
u16[slot + 0x40] = trunc16(upkeep)                           ; 0x41b9eb
i32 upkeep_before = sx16(trunc16(upkeep))                    ; 0x41b9ef
ComputerTaskForceFillAll 0x41cfcb(player)     # fills every task force of the player ; 0x41b9f2-0x41b9f3
WarMinisterColonizerExpandTaskForcesForm 0x41b6aa(player)     # Expand task forces for groups with unassigned colonizers; draws from the first generator ; 0x41b9f8-0x41b9f9
WarMinisterUnitNeedsByContinent 0x41b78c(player)             ; 0x41b9fe-0x41b9ff
WarMinisterUnitsOnOrderByContinent 0x41abde(player)          ; 0x41ba04-0x41ba05
i32 wish = WarMinisterWantedBuildingChoose 0x41b376(player, slot)     # War's wanted building type, 0 for none ; 0x41ba0a-0x41ba0c
u16[u32[0x4b5f9c] + 0x44] = trunc16(wish)     # the slot read back from 0x4b5f9c: + 0x44 wanted building type ; 0x41ba11-0x41ba17
if trunc16(wish) != 0                                        ; 0x41ba1b-0x41ba1e
    ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(player, u32[0x4b5f9c], sx16(i16[u32[0x4b5f9c] + 0x44]))     # its cost and upkeep added to the requests ; 0x41ba20-0x41ba31
end
if upkeep_before == sx16(i16[slot + 0x3c])     # the upkeep request did not change ; 0x41ba36-0x41ba3c
    i32 rise = ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe(player, slot, 0x4b4d60) ; 0x41ba3e-0x41ba45
    u16[slot + 0x3c] = trunc16(u16[slot + 0x3c] + rise)     # 16-bit, wraps ; 0x41ba4a
end
WarMinisterUnitRequestsFromBuildings 0x41ac65(player, slot)  ; 0x41ba4e-0x41ba50
WarMinisterQueuedUnitsMissingMaterialsRequest 0x41b864(player, slot) ; 0x41ba55-0x41ba57
frame pop edi; pop esi; pop ebx; pop ebp; ret 8              ; 0x41ba5c-0x41ba60
```
