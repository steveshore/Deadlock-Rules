# 0x413ee2 ComputerPlayerUnitMissionsAssign
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413ee2 |
| Name | ComputerPlayerUnitMissionsAssign |
| Range | 0x413ee2-0x4140a9 455 sha256:4f8457578b2135bbcf8a50b2a8eee8d60d641d3623baf4a06ee7fa45e77cf643 |
| System | 12 |
| File | 12_computer_players/0x413ee2_ComputerPlayerUnitMissionsAssign.md |
| Status | written |
| Build order | 24 |
| Tracker | 502 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6 of the computer colony) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number: the first record); 0x571d9e:end of the unit records (the address is used as a number: the loop limit); 0x4b6880:task-force records minus one record (0x4b6904 - 0x84; record (unit + 0x36) - 1 of player p at 0x4b6880 + 0x420 x p + 0x84 x (unit + 0x36); the address is used as a number); 0x4b53c0:i8 patrol flag, one per player (0x4b53c0-0x4b53c7; 2 on message 14, 1 on messages 16, 19 and 21); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race; 0 for Cyth); 0x4dd8b0:i32 morale component 6 culture C, as MoraleForecastOfTerritory left it; unit + 0x6 (i8 unit type, 0 for an empty record), + 0x8 (i8 owner), + 0x25 (u8 mission), + 0x2c (u16 damage), + 0x36 (i16 task-force number + 1, 0 none), + 0x38 (ptr start-of-turn territory), + 0x3c (ptr current territory), + 0x44 (ptr destination territory); territory + 0x20 (i8 owner); task_force + 0x0 (u32 kind: 3 Attack, 9 Ghosts, 14 Suicide), + 0x18 (i32 state) |
| Writes | unit + 0x25:u8 mission (9 Patrol, 10 Repair, 7 Shaman Dance, 11 Uncloak or 1 Spy) of a unit of the colony with none; 0x4b53c0:u8 patrol flag of the player (0x4b53c0 + player) = 0 at the end |
| Random | first generator xN @0x413f52,0x41403e loop |
| Calls | 0x440696 FirstGeneratorNext; 0x43fd2c MoraleForecastOfTerritory; 0x455cde MissionAllowedForUnit; 0x4463e1 SendUnitOrdersAndName |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | races.csv |
| Tests | T3-0x413ee2-01 |

## What it does

Gives each unit of the colony that has no mission the first mission that applies (spec F33.16 Unit missions): Patrol in its own territory when the patrol flag is 2 and a 1 in 4 roll succeeds, or the flag is above 0 and the race's riot threshold is 0, morale forecast is above 90, or above 80 with a culture component above 0; else Repair when damaged and still in its start-of-turn territory; else in its own territory Shaman Dance, then Uncloak, if the mission check allows; else Spy, if allowed, in a foreign territory other than unit + 0x44 or in its own territory on a 1 in 2 roll, but not when its task force is an Attack, Ghosts or Suicide one with state above 0. Each unit that passed the first test has its orders sent (command 17), changed or not, and at the end the player's patrol flag is cleared.

## How it is used

Called once per turn by all five personalities after the colonists to small territories step (0x414949). Draw order (the callees draw nothing): units in record order; for each unit of the colony with no mission in its own territory, one draw at 0x413f52 when the patrol flag is 2, then, if it got none of Patrol, Repair, Shaman Dance or Uncloak, one draw at 0x41403e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x413ee2-0x413ee8
i32 player = argument 1                                          ; 0x413ee9
ptr task_force = 0     # kept from one unit to the next: a unit with no task force is checked against the previous one's ; 0x413eec
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes         ; 0x413eee
while unit < 0x571d9e (unsigned)     # the end of the unit records; the test sits at the foot of the loop ; 0x413ef3, 0x41408e-0x414094
    if u16[unit + 0x36] != 0     # the unit is in a task force (task-force number + 1) ; 0x413ef8-0x413efd
        task_force = 0x4b6880 + sx8(i8[unit + 0x8]) * 0x420 + sx16(i16[unit + 0x36]) * 0x84     # record (number + 1) - 1 of the owner's 8 records at 0x4b6904; products signed, lower 32 bits kept ; 0x413eff-0x413f15
    end
    if u8[unit + 0x6] != 0 and sx8(i8[unit + 0x8]) == player and u8[unit + 0x25] == 0     # a unit type (record in use), of this colony, with no mission ; 0x413f1b-0x413f35
        if sx8(i8[u32[unit + 0x3c] + 0x20]) == player     # the territory it stands in is one of its own ; 0x413f3b-0x413f44
            if sx8(i8[0x4b53c0 + player]) == 2     # patrol flag ; 0x413f46-0x413f50
                u32 draw = FirstGeneratorNext 0x440696()           ; 0x413f52
                if (draw & 3) == 0, go to patrol     # a 1 in 4 roll ; 0x413f57-0x413f59
            end
            if i8[0x4b53c0 + player] > 0 (signed)                  ; 0x413f5b-0x413f62
                if u16[0x4b8726 + sx8(i8[0x4ed50e + player * 0x25e]) * 2] == 0, go to patrol     # race table row 21 riot threshold 0 (Cyth) ; 0x413f64-0x413f7b
                i32 morale = MoraleForecastOfTerritory 0x43fd2c(u32[unit + 0x3c])     # also fills the morale components 0x4dd898-0x4dd8bc ; 0x413f7d-0x413f85
                if morale > 90 (signed), go to patrol              ; 0x413f88-0x413f8b
                if morale > 80 (signed) and i32[0x4dd8b0] > 0 (signed)     # culture component C ; 0x413f8d-0x413f9a
                    patrol: u8[unit + 0x25] = 9     # Patrol, without the mission check ; 0x413f9c
                    go to send                                     ; 0x413fa0
                end
            end
        end
        if u16[unit + 0x2c] != 0 and u32[unit + 0x3c] == u32[unit + 0x38]     # damaged and still in its start-of-turn territory ; 0x413fa5-0x413fb2
            u8[unit + 0x25] = 10     # Repair, without the mission check ; 0x413fb4
            go to send                                             ; 0x413fb8
        end
        if u8[u32[unit + 0x3c] + 0x20] == u8[unit + 0x8] and MissionAllowedForUnit 0x455cde(unit, 7, sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e])) != 0     # own territory; Shaman Dance allowed with the owner's race ; 0x413fbd-0x413fe5
            u8[unit + 0x25] = 7     # Shaman Dance                  ; 0x413fe7
            go to send                                             ; 0x413feb
        end
        if u8[u32[unit + 0x3c] + 0x20] == u8[unit + 0x8] and MissionAllowedForUnit 0x455cde(unit, 11, sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e])) != 0     # own territory; Uncloak allowed ; 0x413ff0-0x414018
            u8[unit + 0x25] = 11     # Uncloak                      ; 0x41401a
            go to send                                             ; 0x41401e
        end
        if u8[u32[unit + 0x3c] + 0x20] == u8[unit + 0x8] or u32[unit + 0x3c] == u32[unit + 0x44]     # own territory, or the foreign territory held in unit + 0x44 ; 0x414020-0x414031
            if u8[u32[unit + 0x3c] + 0x20] != u8[unit + 0x8], go to send     # the foreign territory in + 0x44: no Spy ; 0x414033-0x41403c
            u32 draw = FirstGeneratorNext 0x440696()               ; 0x41403e
            if (draw & 1) != 0, go to send     # own territory: Spy only on a 1 in 2 roll ; 0x414043-0x414045
        end
        if MissionAllowedForUnit 0x455cde(unit, 1, sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e])) != 0     # Spy allowed with the owner's race ; 0x414047-0x414064
            if task_force == 0 or (u32[task_force + 0x0] != 9 and u32[task_force + 0x0] != 3 and u32[task_force + 0x0] != 14) or i32[task_force + 0x18] <= 0 (signed)     # not a Ghosts, Attack or Suicide task force whose state is above 0 ; 0x414066-0x41407d
                u8[unit + 0x25] = 1     # Spy                       ; 0x41407f
            end
        end
        send: SendUnitOrdersAndName 0x4463e1(unit, 0)     # for every unit that passed the first test, changed or not ; 0x414083-0x414086
    end
    unit = unit + 0x5c                                             ; 0x41408b
end
u8[0x4b53c0 + player] = 0     # the patrol flag is cleared         ; 0x41409a
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4           ; 0x4140a1-0x4140a6
```
