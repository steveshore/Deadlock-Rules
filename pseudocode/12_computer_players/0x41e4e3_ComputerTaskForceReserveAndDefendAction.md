# 0x41e4e3 ComputerTaskForceReserveAndDefendAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e4e3 |
| Name | ComputerTaskForceReserveAndDefendAction |
| Range | 0x41e4e3-0x41e69e 443 sha256:178691c026426e2269992b3a57bc09d6ad053354cea9f87ee33144302f042e4a |
| System | 12 |
| File | 12_computer_players/0x41e4e3_ComputerTaskForceReserveAndDefendAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 687 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (task-force record of kind 10 Reserve or 11 Defend, 0x84 bytes, in 0x4b6904) |
| Returns | none (eax is left as the last call or test left it) |
| Reads | task_force + 0xa (i16 owner), + 0x44 + 4 x slot (ptr member unit, 16 slots); unit + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0x38 (ptr territory it stood in at the start of the turn); 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540, indexed by unit type); 0x498551:i8 unit table byte 17 move type (indexed by unit type); helped task force + 0x10 (ptr destination), + 0x18 (u32 committed, 1 once it has struck); 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each (the address is used as a number for the end of the walk); 0x4f2aec territory record 1, the first one walked; territory + 0x1c (u32 flag bits, 0x1000 << owner set by the reach search), + 0x20 (i8 owner, -1 none), + 0x30 (u16 population), + 0x60e (i32 own defense and colonist strength), + 0x61a (i32 own ground and sea unit strength that can reach it), + 0x650 (i32 other players' unit strength that can reach it) |
| Writes | task_force + 0x10 (ptr destination territory, 0 none) |
| Random | first generator xN @0x41e5d2,0x41e5fb,0x41e638 loop |
| Calls | 0x422f48 ReachableTerritoriesSearch; 0x41d0f1 ComputerTaskForceOfKindFind; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x440696 FirstGeneratorNext; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | units.csv |
| Tests | T3-0x41e4e3-01 |

## What it does

The phase 2 action of a Reserve or Defend task force (spec F33.15 .330492): with a member, it takes the destination of the player's first Suicide task force, else first Attack, else first Ghosts, when that one has struck (+0x18 = 1) and every non-ship member can reach it directly; otherwise, among the territories its first member can reach (its type's move points and move type), it picks the highest score, own territory 50 to 99 plus 50 to 124 more when own strength (+0x60e + +0x61a) is below other players' reaching strength (+0x650), an unowned territory 50 to 99 when the territory the first member stood in at the start of the turn (+0x38) is a populated own territory, the first of equals; then it sets that destination (0 when none) and moves its members with route flag 0.

## How it is used

Called only in phase 2 of the acting step (0x41ef29 cases 10 and 11). Draw order (the routine's own draws only; ComputerTaskForceMembersMove 0x41c4b0 comes after them all): for each reached territory in map order, an own territory draws one number (mod 50) and a second (mod 75) when short of strength, an unowned one beside a populated own start draws one (mod 50); nothing is drawn when it joins a struck task force or has no member.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x41e4e3-0x41e4eb
ptr task_force = argument 1     # task-force record, 0x84 bytes  ; 0x41e4ec
ptr destination = 0                                          ; 0x41e4ef-0x41e4f1
i32 best_score = 0                                           ; 0x41e4f4-0x41e4f6
i32 slot = 0                                                 ; 0x41e4f9
while slot < 16 (signed)     # looks for the first slot holding a unit; with none the routine does nothing ; 0x41e68c-0x41e68f
{
ptr first_member = u32[task_force + 0x44 + slot * 4]     # member unit pointer ; 0x41e4fb-0x41e4ff
if first_member != 0                                         ; 0x41e502-0x41e504
{
i32 member_type = sx8(i8[first_member + 0x6])     # unit type ; 0x41e50a-0x41e50d
u32 reach_flag = 0x1000 << trunc8(u16[task_force + 0xa])     # the owner's reach flag bit (wraps) ; 0x41e511-0x41e51a
# ReachableTerritoriesSearch(start, budget, path mode, player, flag): the arguments are pushed last to first
ReachableTerritoriesSearch 0x422f48(u32[first_member + 0x38] start territory, sx8(i8[0x498550 + member_type * 24]) unit table byte 16 move points, sx8(i8[0x498551 + member_type * 24]) unit table byte 17 move type, sx8(i8[first_member + 0x8]) unit owner, reach_flag) ; 0x41e51c-0x41e543
ptr helped = ComputerTaskForceOfKindFind 0x41d0f1(sx16(i16[task_force + 0xa]), 14)     # first Suicide task force ; 0x41e548-0x41e554
if helped == 0                                               ; 0x41e556-0x41e558
{
helped = ComputerTaskForceOfKindFind 0x41d0f1(sx16(i16[task_force + 0xa]), 3)     # first Attack task force ; 0x41e55a-0x41e566
if helped == 0                                               ; 0x41e568-0x41e56a
{
helped = ComputerTaskForceOfKindFind 0x41d0f1(sx16(i16[task_force + 0xa]), 9)     # first Ghosts task force ; 0x41e56c-0x41e578
}
}
if helped != 0 and u32[helped + 0x18] == 1     # only the first kind found is tested: has it struck (committed)? ; 0x41e57a-0x41e582
{
destination = u32[helped + 0x10]     # its destination territory ; 0x41e584-0x41e587
u32[task_force + 0x10] = destination                         ; 0x41e58a
if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) == 0 ; 0x41e58d-0x41e595
{
destination = 0                                              ; 0x41e597-0x41e599
}
}
if destination == 0     # not joining: score the territories the first member can reach ; 0x41e59c-0x41e5a0
{
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x41e5a6-0x41e5ab
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; product signed, lower 32 bits kept ; 0x41e65e-0x41e673
{
i32 score = 0                                                ; 0x41e5b0
reach_flag = 0x1000 << trunc8(u16[task_force + 0xa])         ; 0x41e5b2-0x41e5bb
if (reach_flag & u32[territory + 0x1c]) != 0     # reached by the search ; 0x41e5bd-0x41e5c0
{
if sx8(i8[territory + 0x20]) == sx16(i16[task_force + 0xa])     # own territory; this branch ends with the jump at 0x41e610 ; 0x41e5c6-0x41e5d0, 0x41e610
{
u32 random = FirstGeneratorNext 0x440696()                   ; 0x41e5d2
score = score + (random mod 50, unsigned) + 50     # 50 to 99 ; 0x41e5d7-0x41e5e5
if u32[territory + 0x61a] + u32[territory + 0x60e] < u32[territory + 0x650] (signed)     # own reaching ground and sea strength + own defense strength below other players' strength reaching it ; 0x41e5e7-0x41e5f9
{
random = FirstGeneratorNext 0x440696()                       ; 0x41e5fb
score = score + (random mod 75, unsigned) + 50     # 50 to 124 more ; 0x41e600-0x41e60e
}
}
else
{
ptr member_territory = u32[first_member + 0x38]     # the territory the first member stood in at the start of the turn (+0x38, not its current territory + 0x3c) ; 0x41e612-0x41e615
if sx8(i8[member_territory + 0x20]) == sx16(i16[task_force + 0xa]) and u16[member_territory + 0x30] != 0 and sx8(i8[territory + 0x20]) + 1 == 0     # first member in a populated own territory; this one unowned (owner -1) ; 0x41e618-0x41e636
{
random = FirstGeneratorNext 0x440696()                       ; 0x41e638
score = score + (random mod 50, unsigned) + 50     # 50 to 99 ; 0x41e63d-0x41e64b
}
}
}
if score > best_score (signed)     # ties keep the first ; 0x41e64d-0x41e650
{
best_score = score                                           ; 0x41e652
destination = territory                                      ; 0x41e655
}
territory = territory + 0x6ce                                ; 0x41e658
}
}
u32[task_force + 0x10] = destination     # 0 when none was found ; 0x41e679-0x41e67c
ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0, every member ; 0x41e67f-0x41e684
go to done                                                   ; 0x41e689
}
slot = slot + 1                                              ; 0x41e68b
}
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x41e695-0x41e69b
```
