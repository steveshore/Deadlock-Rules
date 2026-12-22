# 0x415e2a ComputerPlayerBuildUpBuildingCountsByType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415e2a |
| Name | ComputerPlayerBuildUpBuildingCountsByType |
| Range | 0x415e2a-0x415ec8 158 sha256:ae1f013513cad6d17e0edca22993f4e6bf5b446f7c3a3eaa3fcd8811f9c1644f |
| System | 12 |
| File | 12_computer_players/0x415e2a_ComputerPlayerBuildUpBuildingCountsByType.md |
| Status | written |
| Build order | 0 |
| Tracker | 538 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x521e3e-0x56545e building records, 1000 of 0x114 bytes (0x521e3e the first, 0x56545e the end of the walk; the addresses are used as numbers): building+0x4:i8 type (0 unused); building+0x8:i16 territory number; building+0x14:u16 labor left (0 finished); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x4979a4 building table, 40-byte records by type (the address is used as a number); 0x4979ab:u8 building table byte 7 family (0x4979a4 + 40 x type) |
| Writes | 0x4b54a0-0x4b552c:u32 finished building counts, 35, one per building type (cleared, fill 0x45f34c, then counted); 0x4b5590-0x4b561c:u32 under-construction building counts, 35, one per building type (cleared, then counted) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | buildings.csv |
| Tests | T3-0x415e2a-01 |

## What it does

Counts the player's buildings (every building record in use whose territory the player owns) by type, finished (no labor left) into 0x4b54a0 and under construction into 0x4b5590; each building counts for its own type and for every lower-numbered type directly below it of the same family (building table byte 7), so an upgrade also counts as its base type.

## How it is used

Called at the start of the build-up script runner 0x4163b4, after the unit counts 0x415ec8 and before the task-force counts 0x4162f0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x415e2a-0x415e2f
i32 player = argument 1                                          ; 0x415e30
ptr building_table = 0x4979a4     # 40-byte records by building type ; 0x415e33
call 0x45f34c(0x4b54a0, 0, 0x8c)     # memset: the 35 finished counts (one per building type) set to 0 ; 0x415e38-0x415e49
call 0x45f34c(0x4b5590, 0, 0x8c)     # memset: the 35 under-construction counts set to 0 ; 0x415e4c-0x415e5d
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x415e60
while building < 0x56545e (unsigned)     # the code jumps to the test first ; 0x415e65, 0x415eba-0x415ebf
    if u8[building + 4] != 0     # a building type: the record is in use ; 0x415e67-0x415e6b
        i32 owner = sx8(i8[0x4f243e + sx16(i16[building + 8]) * 0x6ce])     # owner of the building's territory (imul by 0x367, then x 2) ; 0x415e6d-0x415e77
        if player == owner                                       ; 0x415e7f-0x415e81
            i32 type = sx8(i8[building + 4])                     ; 0x415e83
            while u8[building_table + type * 40 + 7] == u8[building_table + sx8(i8[building + 4]) * 40 + 7]     # same family as the building's own type; the code jumps to the test first ; 0x415e87, 0x415ea1-0x415eb3
                if u16[building + 0x14] != 0     # labor left: under construction ; 0x415e89-0x415e8e
                    u32[0x4b5590 + type * 4] = u32[0x4b5590 + type * 4] + 1 ; 0x415e90-0x415e97
                else
                    u32[0x4b54a0 + type * 4] = u32[0x4b54a0 + type * 4] + 1     # finished ; 0x415e99
                end
                type = type - 1     # the type just below, counted while its family is the same ; 0x415ea0
            end
        end
    end
    building = building + 0x114                                  ; 0x415eb5
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x415ec1-0x415ec5
```
