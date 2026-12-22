# 0x43ba6c SpriteSetSettlementPhaseLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ba6c |
| Name | SpriteSetSettlementPhaseLoad |
| Range | 0x43ba6c-0x43bb8c 288 sha256:8e6c17bec34a747c84bff662f4b3e0432e5df5d92db76973bd29a628629460a6 |
| System | 14 |
| File | 14_graphics/0x43ba6c_SpriteSetSettlementPhaseLoad.md |
| Status | written |
| Build order | 5 |
| Tracker | 1278;184 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none (eax as the last call left it; no caller reads it) |
| Reads | 0x47f194-0x47f1c8:u32 fixed group list of 13 (93 to 100, 16, 12, 101, 102, 103); 0x4979a8:i16 building table value + 4 picture group (40-byte rows from 0x4979a4, by building type); 0x47fb48:i32 player count; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4dcec8-0x4dd35c:u32 group wanted flags (293 values, one per sprite group 0 to 292; read back to build the list) |
| Writes | 0x4dcec8-0x4dd35c:u32 group wanted flags (all cleared, then 1 for each wanted group); 0x4dd35c-0x4dd7f0:u32 phase group list (cleared, then the wanted groups in rising order; passed to 0x44cf46) |
| Random | none |
| Calls | 0x45f34c; 0x44cf46 SpriteSetLoadFreeingOldSets; 0x430287 DebugLogMessageWrite |
| Called by | 0x4357dc CombatReportCommand; 0x43be42 ToolbarListAndSpriteSetLoadForView; 0x442dd1 MainRoutineAndTurnLoop |
| Data | buildings.csv; races.csv; sprite_groups.json#loading |
| Tests |  |

## What it does

Loads the Settlement Phase sprite set: it marks the 13 fixed groups of 0x47f194, the picture group of every building type 0 to 34 (for Housing, Apartment Complex, Luxury Housing, Art Complex and City Center, types 1, 2, 3, 22 and 33, that group plus the race of every player instead of the group itself), and groups 118 + race and 125 + race of every player, then lists the marked groups in rising order and loads them through SpriteSetLoadFreeingOldSets 0x44cf46. On failure it writes 'Could not load Settlement Phase sprites.' to DEBUG.TXT through 0x430287.

## How it is used

Called when the settlement view opens (0x43be42 with view 2), from the main routine 0x442dd1 (call at 0x443153), and by the Combat Report 0x4357dc after the replayed battles, right after the Control Phase set 0x43bb8c.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x43ba6c-0x43ba71
ptr wanted = 0x4dcec8     # group wanted flags: u32[293], one per sprite group 0 to 292 ; 0x43ba72
i32 count = 0                                                    ; 0x43ba77
call 0x45f34c(wanted, 0, 0x494)     # C runtime memset: every flag cleared ; 0x43ba79-0x43ba86
call 0x45f34c(0x4dd35c, 0, 0x494)     # C runtime memset: the phase group list u32[293] cleared ; 0x43ba89-0x43ba9a
i32 index = 0                                                    ; 0x43ba9d
while index < 13 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43ba9f
    i32 group = u32[0x47f194 + index * 4]     # fixed list: 93 to 100, 16, 12, 101, 102, 103 ; 0x43ba9f
    u32[wanted + group * 4] = 1                                  ; 0x43baa6
    index = index + 1                                            ; 0x43baad
end     # loop test                                              ; 0x43baae-0x43bab1
i32 type = 0     # building type                                 ; 0x43bab3
while type < 0x23 (signed)     # tested at the end of each pass; the first pass always runs; types 0 to 34 ; 0x43bab5
    if type == 1 or type == 2 or type == 3 or type == 0x21 or type == 0x16     # Housing, Apartment Complex, Luxury Housing, City Center, Art Complex ; 0x43bab5-0x43bacc
        i32 player = 0                                           ; 0x43bace
        while player < i32[0x47fb48] player_count (signed)       ; 0x43bad0, 0x43baf5-0x43bafb
            i32 race_group = sx16(i16[0x4979a8 + type * 40])     # building table 16-bit value + 4 picture group ; 0x43bad2-0x43bad5
            i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player record + 2 race ; 0x43badd-0x43bae3
            race_group = race_group + race                       ; 0x43baeb
            u32[wanted + race_group * 4] = 1                     ; 0x43baed
            player = player + 1     # after the loop, jumps past the else ; 0x43baf4
        end
    else                                                         ; 0x43bafd
        i32 building_group = sx16(i16[0x4979a8 + type * 40])     # building table 16-bit value + 4 picture group ; 0x43baff-0x43bb02
        u32[wanted + building_group * 4] = 1                     ; 0x43bb0a
    end
    type = type + 1                                              ; 0x43bb11
end     # loop test                                              ; 0x43bb12-0x43bb15
i32 player_number = 0                                            ; 0x43bb17
while player_number < i32[0x47fb48] player_count (signed)        ; 0x43bb19, 0x43bb4e-0x43bb54
    i32 player_race = sx8(i8[0x4ed50e + player_number * 0x25e])  ; 0x43bb1b-0x43bb21
    u32[wanted + 0x1d8 + player_race * 4] = 1     # group 118 + race ; 0x43bb29
    player_race = sx8(i8[0x4ed50e + player_number * 0x25e])      ; 0x43bb34-0x43bb3a
    u32[wanted + 0x1f4 + player_race * 4] = 1     # group 125 + race ; 0x43bb42
    player_number = player_number + 1                            ; 0x43bb4d
end
i32 group_number = 0                                             ; 0x43bb56
while group_number < 0x125 (signed)     # tested at the end of each pass; the first pass always runs; groups 0 to 292 ; 0x43bb58
    if u32[wanted + group_number * 4] != 0                       ; 0x43bb58-0x43bb5c
        u32[0x4dd35c + count * 4] = group_number     # phase group list, rising order ; 0x43bb5e
        count = count + 1                                        ; 0x43bb65
    end
    group_number = group_number + 1                              ; 0x43bb66
end     # loop test                                              ; 0x43bb67-0x43bb6c
u32 loaded = SpriteSetLoadFreeingOldSets 0x44cf46(0x4dd35c, count)     # stdcall ; 0x43bb6e-0x43bb74
if loaded == 0                                                   ; 0x43bb79-0x43bb7b
    DebugLogMessageWrite 0x430287(0x47f1e0 'Could not load Settlement Phase sprites.')     # a DEBUG.TXT line only ; 0x43bb7d-0x43bb82
end
frame pop edi; pop esi; pop ebx; pop ebp; ret     # eax as the last call left it; no caller reads it ; 0x43bb87-0x43bb8b
```
