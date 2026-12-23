# 0x4166f5 SenatorBobSpyTaskForcesGather
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4166f5 |
| Name | SenatorBobSpyTaskForcesGather |
| Range | 0x4166f5-0x41684e 345 sha256:2df2b3623a855361e3a25f633a0359f0a6f806a63a0373b7188e25ca7856f4e7 |
| System | 12 |
| File | 12_computer_players/0x4166f5_SenatorBobSpyTaskForcesGather.md |
| Status | written |
| Build order | 26 |
| Tracker | 550 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, Senator Bob's) |
| Returns | i32@eax 1 when a Spy task force was found and the strength gathered reached its territory's strength; 0 otherwise (the caller 0x411652 does not read it) |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); task force + 0x0 (u32 kind, 6 Spy), + 0x44 (ptr member unit in slot 0, 0 none); unit + 0x3c (ptr current territory); territory + 0x20 (i8 owner, -1 none), + 0x21 (u8 terrain, 0 ocean), + 0x7e (u8 cell count, 0 when not in use), + 0x66 + player (i8 seen level), + 0x640 (i32 other players' defense and colonist strength), + 0x644 (i32 other players' ground and sea unit strength) |
| Writes | 0x4b6914:task-force records + 0x10 destination (ptr territory), set on every Spy task force of the player; local u32 at [ebp-4] (the wanted-units strength 0x41d20c gives, never read); through callees: the found task force's units moved (0x41c4b0) and their missions set to 0 (0x41cf76) |
| Random | none |
| Calls | 0x4166b4 SenatorBobSpyTaskForcesStrengthSum; 0x41c4b0 ComputerTaskForceMembersMove; 0x41d04e ComputerTaskForceMembersInDestinationCheck; 0x41d20c ComputerTaskForceStrength; 0x41cf76 ComputerTaskForceMembersMissionSet |
| Called by | 0x411652 SenatorBobTurn |
| Data | none |
| Tests |  |

## What it does

Finds the first of the player's Spy task forces (kind 6) whose slot-0 unit stands in another player's land territory in use, seen at level 2 or more, whose strength (+0x640 + +0x644) is below the summed strength of all its Spy task forces (0x4166b4). Every Spy task force gets that territory as its destination and, once per Spy task force, the found task force is moved and, when all its members are there, its strength is added; when the sum reaches the territory's strength, once per Spy task force the found task force's members get mission 0 (No Mission) if all are there, and it returns 1; otherwise 0.

## How it is used

Called by Senator Bob's turn 0x411652 only (at 0x41177a), after the labs shut-down 0x419d6a; the other personalities skip it (spec F33.16 .356622).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x4166f5-0x4166fd
i32 player = argument 1                                          ; 0x4166fe
i32 gathered_strength = 0                                        ; 0x416701-0x416703
i32 spy_strength_total = SenatorBobSpyTaskForcesStrengthSum 0x4166b4(player)     # X: all the player's Spy task forces ; 0x416706-0x41670c
i32 found_index = 0                                              ; 0x41670f
while found_index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41683a-0x41683d
    ptr found = 0x4b6904 + player * 0x420 + found_index * 0x84     # 0x4b6904 task-force records: record found_index of the player ; 0x416711-0x41671f
    if u32[found] != 6, go to next_found     # kind: not a Spy task force ; 0x416725-0x416728
    ptr leader = u32[found + 0x44]     # member unit in slot 0 ; 0x41672e
    if leader == 0, go to next_found                             ; 0x416731-0x416733
    ptr territory = u32[leader + 0x3c]     # the leader's current territory ; 0x416739
    i32 territory_strength = i32[territory + 0x644] + i32[territory + 0x640]     # other players' ground and sea unit strength + defense and colonist strength ; 0x41673c-0x416748
    if sx8(i8[territory + 0x20]) + 1 == 0, go to next_found     # owner -1: no owner ; 0x41674b-0x416750
    if sx8(i8[territory + 0x20]) == player, go to next_found     # the player's own territory ; 0x416756-0x41675c
    if u8[territory + 0x21] == 0, go to next_found     # terrain 0: ocean ; 0x416762-0x416766
    if u8[territory + 0x7e] == 0, go to next_found     # cell count 0: territory not in use ; 0x41676c-0x416770
    if sx8(i8[territory + 0x66 + player]) < 2 (signed), go to next_found     # seen by the player below level 2 ; 0x416776-0x41677e
    if territory_strength >= spy_strength_total (signed), go to next_found ; 0x416784-0x41678a
    # the first Spy task force that passes every test: every Spy task force is aimed at its territory
    i32 other_index = 0                                          ; 0x416790-0x416792
    while other_index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4167f0-0x4167f4
        if u32[0x4b6904 + player * 0x420 + other_index * 0x84] == 6     # task force other_index is a Spy task force ; 0x416795-0x4167b0
            u32[0x4b6914 + player * 0x420 + other_index * 0x84] = territory     # 0x4b6914 task-force records + 0x10 destination of task force other_index ; 0x4167b2-0x4167c9
            ComputerTaskForceMembersMove 0x41c4b0(found, 0, 0)     # the found task force, not task force other_index ; 0x4167cc-0x4167d1
            if ComputerTaskForceMembersInDestinationCheck 0x41d04e(found) != 0     # every member of the found task force is there ; 0x4167d6-0x4167de
                gathered_strength = gathered_strength + ComputerTaskForceStrength 0x41d20c(found, address of u32 wanted_strength_unused)     # local [ebp-4], written by the callee and never read; the sum wraps ; 0x4167e0-0x4167ea
            end
        end
        other_index = other_index + 1                            ; 0x4167ed
    end
    if gathered_strength < territory_strength (signed), go to none_found     # leaves the outer loop ; 0x4167f6-0x4167fc
    i32 mission_index = 0                                        ; 0x4167fe
    while mission_index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41682d-0x416830
        if u32[0x4b6904 + player * 0x420 + mission_index * 0x84] == 6     # task force mission_index is a Spy task force ; 0x416800-0x416818
            if ComputerTaskForceMembersInDestinationCheck 0x41d04e(found) != 0     # the found task force again ; 0x41681a-0x416822
                ComputerTaskForceMembersMissionSet 0x41cf76(found, 0)     # mission 0: No Mission ; 0x416824-0x416827
            end
        end
        mission_index = mission_index + 1                        ; 0x41682c
    end
    i32 result = 1                                               ; 0x416832
    go to finish                                                 ; 0x416837
    next_found: found_index = found_index + 1                    ; 0x416839
end
none_found: result = 0                                           ; 0x416843
finish: return result     # in eax ; 0x416845
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x416845-0x41684b
```
