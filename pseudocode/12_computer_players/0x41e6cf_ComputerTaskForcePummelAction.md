# 0x41e6cf ComputerTaskForcePummelAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e6cf |
| Name | ComputerTaskForcePummelAction |
| Range | 0x41e6cf-0x41e8ff 560 sha256:da88f959e93a435966e5719735f01e4744d70e7caaa68ee274991658bba4989e |
| System | 12 |
| File | 12_computer_players/0x41e6cf_ComputerTaskForcePummelAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 689 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (task-force record of kind 12 Pummel, 0x84 bytes, in 0x4b6904) |
| Returns | none (eax is left as the last call or test left it) |
| Reads | task_force + 0xa (i16 owner), + 0x18 (u32 turns waited), + 0x44 + 4 x slot (ptr member unit, 16 slots); unit + 0x38 (ptr territory it stands in); 0x4986d0:i8 unit table byte 16 move points of unit type 16 Scatterpack Warhead (24-byte records from 0x498540); 0x498e8c:i16 Neutrionic Fuel known-by bits (technology 17); 0x4b4d60 colony's territory list ring, first entry (the address is passed as a number); 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each (the address is used as a number for the end of the walk); 0x4f2aec territory record 1, the first one walked; territory + 0x1c (u32 flag bits, 0x1000 << owner set by the reach search), + 0x20 (i8 owner, -1 none), + 0x30 (u16 population, read signed for the division), + 0x66 + player (i8 seen level), + 0x7e (i8 world cell count), + 0x5da + 2 x family (i16 building count of families 0 to 14), + 0x5f6 (i16 defenses the player sees, family 14); 0x47fb5c:u8 computer flags (bit 0x40 computers allied against humans); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, indexed by the owner; 3 or more a computer colony); 0x4b5330 enemy masks, one 32-bit mask per player (indexed by the player); 0x57e854-0x57e870:u32 finished City Center count per colony slot (7, indexed by the owner) |
| Writes | task_force + 0x10 (ptr destination territory), + 0x18 (u32 turns waited: + 1, then 0 when a target is found), + 0x1c (u32 1 target chosen, 0 none) |
| Random | first generator x1 @0x41e707; first generator xN @0x41e7fc loop |
| Calls | 0x440696 FirstGeneratorNext; 0x41e69e ComputerPlayerMissileBaseTerritoriesCount; 0x422f48 ReachableTerritoriesSearch; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | units.csv |
| Tests | T3-0x41e6cf-01 |

## What it does

The phase 0 action of a Pummel task force (spec F33.15 .329598): with n members it looks for a target when n is at least 4 + (random number & 3), or n is 4 or more and it has waited 5 turns or more (+0x18) or the colony has exactly one territory with a missile building; candidates are the other players' owned, used territories within the Scatterpack Warhead's air range (3, + 1 with Neutrionic Fuel) of its last member (only until the first reach test, which rewrites the marks this is read from), seen at level 1 or more, human-owned only under computer flag 0x40, scored (random 1 to 10) x n - population / 100 (only when populated) + 50 at war + 10 per finished City Center of the owner + 50 per City Center building + 15 per building of the other families but defenses - 5 x defenses squared. The highest score of 0 or more whose destination every non-ship member can reach directly wins (ties: the later); +0x18 rises by 1, then with a target it moves there with route flag 0, +0x18 = 0 and +0x1c = 1, else +0x1c = 0.

## How it is used

Called only in phase 0 of the acting step (0x41ef29 case 12). Draw order (the routine's own draws only; ComputerPlayerMissileBaseTerritoriesCount 0x41e69e and ReachableTerritoriesSearch 0x422f48 come between the first draw and the loop, ComputerTaskForceMembersMove 0x41c4b0 after it, and none of them lists a draw of its own): one draw every time it acts, even with no member, then one draw (mod 10) for each populated candidate in map order.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x41e6cf-0x41e6d7
ptr task_force = argument 1     # task-force record, 0x84 bytes  ; 0x41e6d8
i32 player = sx16(i16[task_force + 0xa])     # the task force's owner ; 0x41e6db-0x41e6df
i32 last_slot = 0                                            ; 0x41e6e2
ptr target = 0                                               ; 0x41e6e4-0x41e6e6
i32 best_score = 0                                           ; 0x41e6e9-0x41e6eb
i32 member_count = 0                                         ; 0x41e6ee-0x41e6f0
i32 slot = 0                                                 ; 0x41e6f3
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e702-0x41e705
{
if u32[task_force + 0x44 + slot * 4] != 0     # member unit pointer ; 0x41e6f5-0x41e6fa
{
last_slot = slot                                             ; 0x41e6fc
member_count = member_count + 1                              ; 0x41e6fe
}
slot = slot + 1                                              ; 0x41e701
}
u32 random = FirstGeneratorNext 0x440696()     # drawn every time, even with no member ; 0x41e707
u32 wanted_count = (random & 3) + 4     # 4 to 7 ; 0x41e70c-0x41e70f
if wanted_count <= member_count (unsigned) or (member_count >= 4 (signed) and (u32[task_force + 0x18] >= 5 (signed) or ComputerPlayerMissileBaseTerritoriesCount 0x41e69e(sx16(i16[task_force + 0xa]), 0x4b4d60 colony's territory list ring, first entry) == 1))     # enough members, or 4 or more that waited 5 turns or whose colony has exactly one missile-building territory ; 0x41e712-0x41e73d
{
i32 air_range = sx8(i8[0x4986d0])     # unit table byte 16 move points of unit type 16, Scatterpack Warhead ; 0x41e743
if ((1 << trunc8(player)) & sx16(i16[0x498e8c])) != 0     # the player knows Neutrionic Fuel (wraps) ; 0x41e74a-0x41e75d
{
air_range = air_range + 1                                    ; 0x41e75f
}
u32 reach_flag = 0x1000 << trunc8(u16[task_force + 0xa])     # the owner's reach flag bit (wraps) ; 0x41e760-0x41e769
# ReachableTerritoriesSearch(start, budget, path mode, player, flag): the arguments are pushed last to first
ReachableTerritoriesSearch 0x422f48(u32[u32[task_force + 0x44 + last_slot * 4] + 0x38] the last member's territory, air_range, 3 air, sx16(i16[task_force + 0xa]), reach_flag) ; 0x41e76b-0x41e77b
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x41e780-0x41e785
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; product signed, lower 32 bits kept ; 0x41e8af-0x41e8c4
{
if i8[territory + 0x7e] != 0     # world cell count: the territory is in use ; 0x41e78a-0x41e78e
and sx8(i8[territory + 0x66 + player]) - 1 >= 0 (signed)     # seen by the player at level 1 or more ; 0x41e794-0x41e79d
and ((0x1000 << trunc8(u16[task_force + 0xa])) & u32[territory + 0x1c]) != 0     # reached by the search ; 0x41e7a3-0x41e7b1
and (i32 owner = sx8(i8[territory + 0x20])) + 1 != 0     # owned (owner not -1) ; 0x41e7b7-0x41e7bc
and owner != player     # by another player ; 0x41e7c2-0x41e7c9
and ((u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + owner * 0x25e]) < 3 (signed))     # computer flags bit 0x40 (allied against humans): only a human owner (player record + 1 type below 3) ; 0x41e7cf-0x41e7ed
{
i32 score = 0                                                ; 0x41e7f3
if u16[territory + 0x30] != 0     # populated ; 0x41e7f5-0x41e7fa
{
random = FirstGeneratorNext 0x440696()                       ; 0x41e7fc
score = ((random mod 10, unsigned) + 1) * member_count     # signed, lower 32 bits kept ; 0x41e801-0x41e80d
score = score - sx16(i16[territory + 0x30]) / 100     # population; signed, rounds toward zero, quotient kept ; 0x41e811-0x41e81d
}
if ((1 << trunc8(owner)) & u32[0x4b5330 + player * 4]) != 0     # at war with the owner (enemy mask of the player) ; 0x41e81f-0x41e833
{
score = score + 50                                           ; 0x41e835
}
score = score + u32[0x57e854 + owner * 4] * 10     # the owner's finished City Center count ; 0x41e838-0x41e848
i32 family = 0                                               ; 0x41e84a
while family < 15 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e877-0x41e87a
{
if family == 9     # City Center ; 0x41e84c-0x41e84f
{
score = score + sx16(i16[territory + 0x5da + family * 2]) * 50     # building count of the family ; 0x41e851-0x41e85e
}
else
{
if family != 14     # defenses (forts) are left out here ; 0x41e860-0x41e863
{
score = score + sx16(i16[territory + 0x5da + family * 2]) * 15 ; 0x41e865-0x41e874
}
}
family = family + 1                                          ; 0x41e876
}
score = score - sx16(i16[territory + 0x5f6]) * sx16(i16[territory + 0x5f6]) * 5     # defenses the player sees, squared; lower 32 bits kept ; 0x41e87c-0x41e88f
if score >= best_score (signed)     # ties: the later territory ; 0x41e891-0x41e894
{
u32[task_force + 0x10] = territory     # written before the test and left there when it fails ; 0x41e896
if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 ; 0x41e899-0x41e8a1
{
best_score = score                                           ; 0x41e8a3
target = territory                                           ; 0x41e8a6
}
}
}
territory = territory + 0x6ce                                ; 0x41e8a9
}
}
u32[task_force + 0x18] = u32[task_force + 0x18] + 1     # turns waited ; 0x41e8ca
if target != 0                                               ; 0x41e8cd-0x41e8d1
{
u32[task_force + 0x10] = target                              ; 0x41e8d3-0x41e8d6
ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0, every member ; 0x41e8d9-0x41e8de
u32[task_force + 0x18] = 0                                   ; 0x41e8e3-0x41e8e5
u32[task_force + 0x1c] = 1     # target chosen ; 0x41e8e8-0x41e8ef
}
else
{
u32[task_force + 0x1c] = 0                                   ; 0x41e8f1-0x41e8f3
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x41e8f6-0x41e8fc
```
