# 0x43d13b SetupQuickStartLimitsAndPresetApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d13b |
| Name | SetupQuickStartLimitsAndPresetApply |
| Range | 0x43d13b-0x43d264 297 sha256:720a3b9c8b5591e1f730c878c0214ff12bed6dfb19c5d955cf00113344f72097 |
| System | 1 |
| File | 01_setup_world/0x43d13b_SetupQuickStartLimitsAndPresetApply.md |
| Status | written |
| Build order | 0 |
| Tracker | 1309 |
| Rules | F18.1; F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as 0x42fdf4 in the full version, else 0; the caller does not read it) |
| Reads | 0x479338:u32 version limits routine (0x42fdf4 in the full version; called with keys 2, 1, 4 and 5); 0x47f3c4:i32 Planet Type selection (0 Small to 3 Huge); 0x47f3da:u8 Planet Type preset sizes (4 values, the low byte read: width and height in blocks); 0x47f3e2:u8 Planet Type preset terrain percents (4 x 5 values Oceans, Plains, Forests, Marshes, Mountains, the low byte read); 0x47fb6a:u8 world width in blocks (read back); 0x47fb48:i32 player count; 0x4af088:i32 victory choice index; 0x4af08c:u32 victory choices (5 x 32-bit: 2, 3, 5, 7, 10 City Centers); 0x47fb58:i32 computer skill level (0 Hog Tied to 4 Supercharged, 5 Custom); 0x4af074:u32 computer flags of each preset skill (5 x 32-bit) |
| Writes | 0x47f3c4:i32 Planet Type selection (capped); 0x47fb6a:u8 world width in blocks; 0x47fb6b:u8 world height in blocks; 0x47fb6d-0x47fb71:u8 terrain percents Oceans, Plains, Forests, Marshes, Mountains; 0x47fb72:u8 territory size; 0x47fb48:i32 player count (capped); 0x4af088:i32 victory choice index (capped); 0x47fb4c:u32 City Centers option of Game Options (the City Center victory target); 0x47fb58:i32 computer skill level (capped); 0x47fb5c:u32 computer flags; 0x47fb54:u32 Fast Production option (set to 0) |
| Random | none |
| Calls | indirect@0x43d154; indirect@0x43d1c4; indirect@0x43d1eb; indirect@0x43d223 |
| Called by | 0x43d264 SetupStateTwoStartMenu |
| Data | setup.json#tables.version_limits; setup.json#tables.planet_type_presets; setup.json#tables.victory_cities; setup.json#tables.skill_flags |
| Tests |  |

## What it does

Quick Start (spec F29.3, F18.1): in the full version (0x479338 = 0x42fdf4, which start-up always sets) it changes nothing. In the limited version it caps the Planet Type at key 2, the player count at key 1 + 1, the victory index at key 4 - 1 and the computer skill at key 5 - 1 (each the smaller of the setting and the limit, signed), applies the capped Planet Type's preset (width = height, the five terrain percents, territory size 12 + 2 x type, no Terrain Color), sets the City Center target from the victory index and the computer flags from the skill, and switches Fast Production off.

## How it is used

Called by the start menu 0x43d264 for its Quick Start button (result 14), which then returns setup state 15.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10                     ; 0x43d13b-0x43d13e
if u32[0x479338] version limits routine == 0x42fdf4     # the full version: nothing changes ; 0x43d141-0x43d146
    return     # eax still holds 0x42fdf4; jumps to the frame exit ; 0x43d14c
end
# Planet Type: capped at the version's last Planet Type (key 2)
i32 planet_type_limit = call through u32[0x479338](2)     # version limits routine, key 2; the limited one (0x42fd99, stdcall ret 4) gives 2 ; 0x43d152-0x43d15a
if i32[0x47f3c4] Planet Type selection < planet_type_limit (signed) ; 0x43d15d-0x43d165
    ptr smaller = 0x47f3c4     # address of the selection     ; 0x43d167-0x43d16c
else
    smaller = address of planet_type_limit                       ; 0x43d16e
end
i32[0x47f3c4] = i32[smaller]     # the smaller of the two, signed ; 0x43d171-0x43d173
i32 planet_type = i32[0x47f3c4]                                  ; 0x43d178
u8[0x47fb6a] world width in blocks = u8[0x47f3da + planet_type * 2]     # low byte of the preset size 16-bit value ; 0x43d17d-0x43d184
u8[0x47fb6b] world height in blocks = u8[0x47fb6a]     # height = width ; 0x43d189-0x43d18e
i32 terrain = 0                                                  ; 0x43d193
while terrain < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43d1af-0x43d1b2
    u8[0x47fb6d + terrain] terrain percent = u8[0x47f3e2 + i32[0x47f3c4] * 10 + terrain * 2]     # Oceans, Plains, Forests, Marshes, Mountains: low byte of the preset 16-bit value ; 0x43d195-0x43d1a8
    terrain = terrain + 1                                        ; 0x43d1ae
end
u8[0x47fb72] territory size = trunc8(u8[0x47f3c4] * 2 + 12)     # from the low byte of the selection; 12, 14, 16, 18 ; 0x43d1b4-0x43d1bd
# Number of players: capped at key 1 + 1
i32 player_limit = call through u32[0x479338](1) + 1     # version limits routine, key 1; the limited one gives 2, so 3 players ; 0x43d1c2-0x43d1cb
if i32[0x47fb48] player count < player_limit (signed)           ; 0x43d1ce-0x43d1d6
    smaller = 0x47fb48                                           ; 0x43d1d8-0x43d1dd
else
    smaller = address of player_limit                            ; 0x43d1df
end
i32[0x47fb48] = i32[smaller]     # the smaller of the two, signed ; 0x43d1e2-0x43d1e4
# Victory Condition: the choice index capped at key 4 - 1, then the City Center target taken from the index
i32 victory_limit = call through u32[0x479338](4) - 1     # version limits routine, key 4; the limited one gives 2, so index 1 (3 Cities) ; 0x43d1e9-0x43d1f2
if i32[0x4af088] victory choice index < victory_limit (signed)  ; 0x43d1f5-0x43d1fd
    smaller = 0x4af088                                           ; 0x43d1ff-0x43d204
else
    smaller = address of victory_limit                           ; 0x43d206
end
i32[0x4af088] = i32[smaller]     # the smaller of the two, signed ; 0x43d209-0x43d20b
u32[0x47fb4c] City Centers option = u32[0x4af08c + i32[0x4af088] * 4]     # victory choices 2, 3, 5, 7, 10 ; 0x43d210-0x43d21c
# Computer Skill Level: capped at key 5 - 1, then the computer flags taken from the skill
i32 skill_limit = call through u32[0x479338](5) - 1     # version limits routine, key 5; the limited one gives 4, so skill 3 (Boosted) ; 0x43d221-0x43d22a
if i32[0x47fb58] computer skill level < skill_limit (signed)    ; 0x43d22d-0x43d235
    smaller = 0x47fb58                                           ; 0x43d237-0x43d23c
else
    smaller = address of skill_limit                             ; 0x43d23e
end
i32[0x47fb58] = i32[smaller]     # the smaller of the two, signed ; 0x43d241-0x43d243
u32[0x47fb5c] computer flags = u32[0x4af074 + i32[0x47fb58] * 4]     # flags of the skill: Hog Tied 0x28, Hindered 0x8, Fair Fight 0, Boosted 0x380, Supercharged 0xfc0 ; 0x43d248-0x43d254
u32[0x47fb54] Fast Production option = 0     # eax = 0 is also left as the value returned ; 0x43d259-0x43d25b
frame mov esp, ebp; pop ebp; ret                                 ; 0x43d260-0x43d263
```
