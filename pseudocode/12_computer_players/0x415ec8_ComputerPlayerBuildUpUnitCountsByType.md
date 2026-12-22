# 0x415ec8 ComputerPlayerBuildUpUnitCountsByType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415ec8 |
| Name | ComputerPlayerBuildUpUnitCountsByType |
| Range | 0x415ec8-0x415fa4 220 sha256:740230774e8de6e7d9b62b352ed0400ac919e366c6d1bc764fbb391a59b2824a |
| System | 12 |
| File | 12_computer_players/0x415ec8_ComputerPlayerBuildUpUnitCountsByType.md |
| Status | written |
| Build order | 0 |
| Tracker | 539 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x56545e-0x571d9e unit records, 560 of 0x5c bytes (0x56545e the first, 0x571d9e the end of the walk; the addresses are used as numbers): unit+0x6:i8 unit type (0 unused); unit+0x8:i8 owner (player number); 0x521e3e-0x56545e building records, 1000 of 0x114 bytes (0x521e3e the first, 0x56545e the end of the walk; the addresses are used as numbers): building+0x4:i8 type (0 unused); building+0x8:i16 territory number; building+0x23:i8 unit queue places 0 to 3 (unit type, 0 empty); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x49854b:u8 unit table byte 11 class (24-byte records from 0x498540, by unit type) |
| Writes | 0x4b552c-0x4b5590:u32 owned unit counts, 25, one per unit type (cleared, fill 0x45f34c, then counted); 0x4b561c-0x4b5680:u32 queued unit counts, 25, one per unit type (cleared, then counted) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | units.csv |
| Tests | T3-0x415ec8-01 |

## What it does

Counts the player's units (unit records in use with owner + 8 = player) by type into 0x4b552c, then the units queued in the four queue places of the buildings in the player's territories into 0x4b561c; each unit counts for its own type and for every lower-numbered type directly below it of the same class (unit table byte 11).

## How it is used

Called first by the build-up script runner 0x4163b4, before the building counts 0x415e2a.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x415ec8-0x415ecd
ptr owned_counts = 0x4b552c                                      ; 0x415ece
call 0x45f34c(owned_counts, 0, 0x64)     # memset: the 25 owned-unit counts (one per unit type) set to 0 ; 0x415ed3-0x415edd
call 0x45f34c(0x4b561c, 0, 0x64)     # memset: the 25 queued-unit counts set to 0 ; 0x415ee0-0x415eee
ptr unit = 0x56545e     # unit records, 0x5c bytes each          ; 0x415ef1
while unit < 0x571d9e (unsigned)     # the code jumps to the test first ; 0x415ef6, 0x415f2e-0x415f33
    if u8[unit + 6] != 0     # a unit type: the record is in use ; 0x415ef8-0x415efc
        if sx8(i8[unit + 8]) == argument 1     # the unit's owner is the player ; 0x415efe-0x415f05
            i32 type = sx8(i8[unit + 6])                         ; 0x415f07
            while u8[0x49854b + type * 24] == u8[0x49854b + sx8(i8[unit + 6]) * 24]     # same class as the unit's own type; the code jumps to the test first ; 0x415f0b, 0x415f11-0x415f29
                u32[owned_counts + type * 4] = u32[owned_counts + type * 4] + 1 ; 0x415f0d
                type = type - 1     # the type just below, counted while its class is the same ; 0x415f10
            end
        end
    end
    unit = unit + 0x5c                                           ; 0x415f2b
end
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x415f35
while building < 0x56545e (unsigned)     # the code jumps to the test first ; 0x415f3a, 0x415f95-0x415f9b
    if u8[building + 4] != 0     # a building type: the record is in use ; 0x415f3c-0x415f40
        i32 owner = sx8(i8[0x4f243e + sx16(i16[building + 8]) * 0x6ce])     # owner of the building's territory (imul by 0x367, then x 2) ; 0x415f42-0x415f4c
        if owner == argument 1                                   ; 0x415f54-0x415f57
            i32 place = 0                                        ; 0x415f59
            while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415f8a-0x415f8d
                if u8[building + 0x23 + place] != 0     # a unit type queued in this place ; 0x415f5b-0x415f60
                    i32 queued_type = sx8(i8[building + 0x23 + place]) ; 0x415f62
                    i32 counted_type = queued_type               ; 0x415f67
                    while u8[0x49854b + counted_type * 24] == u8[0x49854b + queued_type * 24]     # same class; the code jumps to the test first ; 0x415f69, 0x415f73-0x415f87
                        u32[0x4b561c + counted_type * 4] = u32[0x4b561c + counted_type * 4] + 1 ; 0x415f6b
                        counted_type = counted_type - 1          ; 0x415f72
                    end
                end
                place = place + 1                                ; 0x415f89
            end
        end
    end
    building = building + 0x114                                  ; 0x415f8f
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x415f9d-0x415fa1
```
