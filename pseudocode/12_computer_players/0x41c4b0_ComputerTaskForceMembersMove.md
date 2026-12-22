# 0x41c4b0 ComputerTaskForceMembersMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c4b0 |
| Name | ComputerTaskForceMembersMove |
| Range | 0x41c4b0-0x41c5b7 263 sha256:82ca043158c2616f33042fbeac8606d73bec7b2d71347ece9aa0ab4906fabed0 |
| System | 12 |
| File | 12_computer_players/0x41c4b0_ComputerTaskForceMembersMove.md |
| Status | written |
| Build order | 25 |
| Tracker | 640 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; task_force:ptr@[ebp+8] (task-force record); route_flag:i32@[ebp+0xc] (1 gives route flag 1, as an Attack task force passes; any other value gives 0); filter_mode:i32@[ebp+0x10] (0 every member; 1 only aircraft, Sea Transports and warships; 2 only the other classes; any other value no member) |
| Returns | none (eax is left as the last call or test left it) |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more a computer colony); task_force + 0x10 (ptr destination territory record, 0 none), + 0x44 + 4 x slot (ptr member unit, 16 slots, 0 empty); unit + 0x6 (i8 unit type), + 0x7 (i8 class: 3 aircraft, 4 Sea Transport, 5 warship), + 0x8 (i8 owner), + 0x40 (ptr came-from territory), + 0x48 (ptr the unit's ship, 0 when not carried) |
| Writes | none (UnitMoveTowardDestination 0x412293 moves the units; ComputerPlayerAircraftRefuelSiteRequest 0x41bccf sets War's wanted building or makes an Expand task force) |
| Random | none |
| Calls | 0x41e1c4 UnitCanMoveToTerritory; 0x412293 UnitMoveTowardDestination; 0x41bccf ComputerPlayerAircraftRefuelSiteRequest |
| Called by | 0x4166f5 SenatorBobSpyTaskForcesGather; 0x41684e ComputerTaskForceSpyAction; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41e079 ComputerTaskForceExpandAction; 0x41e103 ComputerTaskForceExploreAction; 0x41e307 ComputerTaskForceSoftenAction; 0x41e4e3 ComputerTaskForceReserveAndDefendAction; 0x41e6cf ComputerTaskForcePummelAction; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x4505c0 ComputerTaskForceStrike; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x41c4b0-01 |

## What it does

Orders each member of a task force with a destination one turn's step toward it (UnitMoveTowardDestination 0x412293, route flag 1 only when the second argument is 1), taking every member (mode 0), only aircraft, Sea Transports and warships (mode 1) or only the others (mode 2). A carried unit that is not a Sea Transport moves only when it can reach the destination itself (UnitCanMoveToTerritory 0x41e1c4), and a computer colony's aircraft whose move fails asks for a refuel site (ComputerPlayerAircraftRefuelSiteRequest 0x41bccf).

## How it is used

Most task-force steps call it with mode 0 and route flag 0; the Attack steps pass their route flag (1 for Attack, 0 for Ghosts), 0x41e307 passes route flag 1, and 0x41da1e moves first the ships and aircraft (mode 1) or the others (mode 2).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41c4b0-0x41c4b5
ptr task_force = argument 1     # task-force record              ; 0x41c4b6
if u32[task_force + 0x10] != 0     # a destination is set; with none nothing moves ; 0x41c4b9-0x41c4bd
    i32 slot = 0                                                 ; 0x41c4c3
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c5a7-0x41c5aa
        ptr unit = u32[task_force + 0x44 + slot * 4]     # member unit of the slot, 0 empty ; 0x41c4c5
        if unit != 0                                             ; 0x41c4c9-0x41c4cb
            # a unit carried by a ship (+0x48 set) that is not a Sea Transport (class 4), owned by a computer colony (player type 3 or more), moves only if it can reach the destination itself
            if u32[unit + 0x48] != 0 and sx8(i8[unit + 0x7]) != 4 and sx8(i8[0x4ed50d + sx8(i8[unit + 0x8]) * 0x25e]) >= 3 (signed)     # 0x12f x 2, lower 32 bits kept ; 0x41c4d1-0x41c4f5
                i32 can_move = 1 when UnitCanMoveToTerritory 0x41e1c4(unit, u32[task_force + 0x10]) != 0, else 0 ; 0x41c4f7-0x41c506, 0x41c508
            else
                can_move = 1                                     ; 0x41c508
            end
            i32 filter_mode = argument 3     # 0 every member; 1 only class 3 aircraft, 4 Sea Transport, 5 warship; 2 only the other classes; any other value no member ; 0x41c50d
            # the class byte is read again before each compare; mode 1 with another class falls through to the mode 2 test and fails it
            if filter_mode == 0 or (filter_mode == 1 and sx8(i8[unit + 0x7]) is 4, 5 or 3) or (filter_mode == 2 and sx8(i8[unit + 0x7]) is not 4, 5 or 3) ; 0x41c511-0x41c553
                if can_move != 0                                 ; 0x41c555-0x41c557
                    i32 route_flag = 1 when argument 2 == 1, else 0     # sete al; eax held 1, so its upper bits are 0 ; 0x41c559-0x41c560
                    i32 moved = UnitMoveTowardDestination 0x412293(unit, u32[task_force + 0x10], route_flag) ; 0x41c563-0x41c568
                    # a failed move of a computer colony's aircraft asks for a refuel site, whatever made the move fail
                    if moved == 0 and sx8(i8[unit + 0x7]) == 3 and sx8(i8[0x4ed50d + sx8(i8[unit + 0x8]) * 0x25e]) >= 3 (signed) ; 0x41c56d-0x41c58f
                        ComputerPlayerAircraftRefuelSiteRequest 0x41bccf(sx8(i8[unit + 0x8]), u32[unit + 0x40], u32[task_force + 0x10], sx8(i8[unit + 0x6]))     # owner, came-from territory, destination, unit type ; 0x41c591-0x41c5a1
                    end
                end
            end
        end
        slot = slot + 1                                          ; 0x41c5a6
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x41c5b0-0x41c5b4
```
