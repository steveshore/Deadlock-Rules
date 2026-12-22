# 0x455cde MissionAllowedForUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455cde |
| Name | MissionAllowedForUnit |
| Range | 0x455cde-0x455e35 343 sha256:2b5b45ed48782af9aa46864445437f6b161fabe8822ae795adf7e6b88898b1c5 |
| System | 10 |
| File | 10_missions_events/0x455cde_MissionAllowedForUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 1908 |
| Rules | Missions; F27.2 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (world unit record); mission:i32@[ebp+0xc] (mission number, list 0x4aec58: 0 none, 1 Spy, 2 Subvert, 3 Poison Land, 4 Steal Technology, 5 Steal Resources, 6 Mechanical Sabotage, 7 Shaman Dance, 8 Build Settlement, 9 Patrol, 10 Repair, 11 Uncloak, 12 Suppress Population, 13 and up Transfer); race:i32@[ebp+0x10] (race number 0 to 6 for the race abilities; the computer-player callers pass the owner's race) |
| Returns | i32@eax 1 when the unit may take the mission, else 0 |
| Reads | unit+0x6:i8 unit type; unit+0x7:i8 class; unit+0x8:u8 owner (player number); unit+0xa:u8 move points left; unit+0x2c:u16 damage; 0x498550:u8 unit table byte 16 move points (24-byte records from 0x498540); 0x4b883e:u16 race table row 41 Subvert ability; 0x4b88bc:u16 race table row 50 Poison Land ability; 0x4b88ca:u16 race table row 51 Shaman Dance ability; 0x4b88d8:u16 race table row 52 Mechanical Sabotage ability; 0x4b88e6:u16 race table row 53 Steal Resources ability (working table 0x4b8600 + 14 x row, 16-bit value per race); 0x49910c:i16 Uncloaking known-by bits (technology 33) |
| Writes | none |
| Random | none |
| Calls | 0x455cc5 SpyMissionAllowedForUnit |
| Called by | 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41684e ComputerTaskForceSpyAction; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x4560ad MissionAllowedForUnitGroup; 0x45615a UnitOrdersDialogControlsFill |
| Data | races.csv; units.csv; technologies.csv |
| Tests | T3-0x455cde-01 |

## What it does

Says whether a unit may take a mission (spec Missions .172442): warheads (class 9) only mission 0; Spy through SpyMissionAllowedForUnit 0x455cc5; Subvert, Poison Land, Mechanical Sabotage and Steal Resources need a Scout and the race's ability row; Steal Technology a Scout; Shaman Dance a Command Corps and race row 51; Build Settlement a Colonizer; Repair a damaged unit with all its move points; Suppress Population all its move points; Uncloak a Command Corps whose owner knows Uncloaking; every other mission (0, Patrol, Transfer) is allowed.

## How it is used

Spy and Uncloak are judged by the unit's owner (unit +8), the race abilities by the race argument.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x455cde-0x455ce4
i32 race = argument 3                                            ; 0x455ce5
i32 mission = argument 2                                         ; 0x455ce8
ptr unit = argument 1                                            ; 0x455ceb
u8 full_moves = u8[0x498550 + sx8(i8[unit + 6]) * 24]     # unit table byte 16 move points of the unit's type (unit + 6) ; 0x455cee-0x455cf5
i32 moved = (full_moves != u8[unit + 0xa]) ? 1 : 0     # unit + 0xa move points left; setne, and 1 clears the rest of eax ; 0x455cfc-0x455d02
i32 local_moved = moved     # [ebp-4]                            ; 0x455d05
if sx8(i8[unit + 7]) == 9     # class 9 warhead                  ; 0x455d08-0x455d0f
    if mission != 0, return 0     # jumps to the frame exit      ; 0x455d11-0x455d17
end
if mission == 1     # Spy                                        ; 0x455d1c-0x455d1f
    if SpyMissionAllowedForUnit 0x455cc5(unit) == 0, return 0     # uses the unit's owner, not race ; 0x455d21-0x455d29
end
if mission == 3     # Poison Land                                ; 0x455d2f-0x455d32
    if sx8(i8[unit + 6]) != 23, return 0     # not a Scout       ; 0x455d34-0x455d3b
    if u16[0x4b88bc + race * 2] == 0, return 0     # race table row 50 Poison Land ; 0x455d41-0x455d4a
end
if mission == 2     # Subvert                                    ; 0x455d50-0x455d53
    if sx8(i8[unit + 6]) != 23, return 0     # not a Scout       ; 0x455d55-0x455d5c
    if u16[0x4b883e + race * 2] == 0, return 0     # race table row 41 Subvert ; 0x455d62-0x455d6b
end
if mission == 6     # Mechanical Sabotage                        ; 0x455d71-0x455d74
    if sx8(i8[unit + 6]) != 23, return 0     # not a Scout       ; 0x455d76-0x455d7d
    if u16[0x4b88d8 + race * 2] == 0, return 0     # race table row 52 Mechanical Sabotage ; 0x455d83-0x455d8c
end
if mission == 5     # Steal Resources                            ; 0x455d92-0x455d95
    if sx8(i8[unit + 6]) != 23, return 0     # not a Scout       ; 0x455d97-0x455d9e
    if u16[0x4b88e6 + race * 2] == 0, return 0     # race table row 53 Steal Resources ; 0x455da4-0x455dad
end
if mission == 7     # Shaman Dance                               ; 0x455daf-0x455db2
    if sx8(i8[unit + 6]) != 15, return 0     # not Command Corps ; 0x455db4-0x455dbb
    if u16[0x4b88ca + race * 2] == 0, return 0     # race table row 51 Shaman Dance ; 0x455dbd-0x455dc6
end
if mission == 10     # Repair                                    ; 0x455dc8-0x455dcb
    if u16[unit + 0x2c] == 0, return 0     # no damage           ; 0x455dcd-0x455dd2
    if local_moved != 0, return 0                                ; 0x455dd4-0x455dd8
end
if mission == 4     # Steal Technology                           ; 0x455dda-0x455ddd
    if sx8(i8[unit + 6]) != 23, return 0     # not a Scout       ; 0x455ddf-0x455de6
end
if mission == 8     # Build Settlement                           ; 0x455de8-0x455deb
    if sx8(i8[unit + 6]) != 24, return 0     # not a Colonizer   ; 0x455ded-0x455df4
end
if mission == 12     # Suppress Population                       ; 0x455df6-0x455df9
    if local_moved != 0, return 0                                ; 0x455dfb-0x455dff
end
if mission != 11, return 1     # every other mission (0, 9 Patrol, 13 and up Transfer) ; 0x455e01-0x455e04
if sx8(i8[unit + 6]) != 15, return 0     # Uncloak: not Command Corps ; 0x455e06-0x455e0d
u32 known = (1 << (u8[unit + 8] & 31)) & sx16(i16[0x49910c])     # owner (unit + 8) and Uncloaking known-by bits (technology 33) ; 0x455e0f-0x455e19
if known != 0, return 1                                          ; 0x455e20-0x455e22
# the two exits the returns above jump to
return 0                                                         ; 0x455e24-0x455e26
return 1                                                         ; 0x455e28
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc     # returns eax ; 0x455e2d-0x455e32
```
