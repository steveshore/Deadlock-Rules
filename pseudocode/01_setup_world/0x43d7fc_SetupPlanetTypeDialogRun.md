# 0x43d7fc SetupPlanetTypeDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d7fc |
| Name | SetupPlanetTypeDialogRun |
| Range | 0x43d7fc-0x43d8e4 232 sha256:af2e954ad49d5f657c9e2178e57919119219b9daeb1aba7115c1c734290b1204 |
| System | 1 |
| File | 01_setup_world/0x43d7fc_SetupPlanetTypeDialogRun.md |
| Status | written |
| Build order | 4 |
| Tracker | 1320 |
| Rules | F18.1 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: OK (1) with a preset 9 Planet Type again when the memory check answer is Yes, else 15 start the game without a connection or 12 the host session with one; OK with Custom (4) 10 World Creation; OK with a selection above 4 15 or 12 at once; Cancel (2) or any other result 8 Game Options |
| Reads | 0x47f3c4:u32 Planet Type selection (0 Small, 1 Medium, 2 Large, 3 Huge, 4 Custom; also read as u8 for the territory size); 0x47f3da:u8 Planet Type preset size table (4 values, low byte read: 20, 25, 35, 40); 0x47f3e2:u8 Planet Type preset terrain table (4 x 5 values, low byte read: Oceans, Plains, Forests, Marshes, Mountains percents); 0x47fb6a:u8 world width in cells (read back for the height); 0x47fab0:u32 connection kind (-1 no network); 0x4af718-0x4afac8:u8 menu palette (236 entries of 4 bytes, the copy source); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4afc18-0x4affc8:u8 live palette entries 10 to 245 (live palette 0x4afbf0; copy of the menu palette); 0x47fb6a:u8 world width in cells; 0x47fb6b:u8 world height in cells (= width); 0x47fb6d-0x47fb72:u8 terrain percents Oceans, Plains, Forests, Marshes, Mountains; 0x47fb72:u8 territory size (12 + 2 x selection); 0x47fb6c:u8 Terrain Color of the world (0 to 4) |
| Random | first generator x1 @0x43d89f |
| Calls | 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x465ab5; 0x440696 FirstGeneratorNext; 0x43c89c SetupLargeWorldMemoryCheck |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | setup.json#tables.planet_type_presets; palette.csv; dialogs.json |
| Tests |  |

## What it does

Setup state 9 (spec F29.3 .422966, F18.1): copies the menu palette into the live palette, repaints, and opens the Planet Type dialog (9700, procedure 0x43d678). On OK with a preset (Small to Huge) it sets width and height to the preset size, the five terrain percents, territory size 12 + 2 x selection and Terrain Color = first-generator draw mod 5, then runs the large-world memory check (0x43c89c) and starts the game (15), hosts it with a network connection (12), or stays on Planet Type when the player chose to go back; Custom goes to World Creation (10); Cancel and any other result return to Game Options (8).

## How it is used

Its one draw (first generator, 0x43d89f) is made on every OK with a preset, before the memory check; its callees draw nothing. Reached from Game Options (state 8, 0x43d526) and from World Creation's Cancel (state 10, 0x43d8e4).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d7fc-0x43d7fd
memcpy 0x45f2dc(0x4afc18 live palette from entry 10, 0x4af718 menu palette, 0x3b0 (944 bytes: 236 entries of 4 bytes))     # C runtime copy; the caller removes the 12 bytes of arguments ; 0x43d7ff-0x43d813
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # sets the live palette, then repaints the main window ; 0x43d816
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x25e4 (dialog 9700 Planet Type), u32[0x4dd8c4] main window, 0x43d678 (dialog procedure), 0) ; 0x43d81b-0x43d833
if result == 1     # OK; the code subtracts 1 and tests for 0        ; 0x43d838-0x43d839
{
    u32 selection = u32[0x47f3c4] planet_type_selection     # 0 Small, 1 Medium, 2 Large, 3 Huge, 4 Custom ; 0x43d847
    if selection < 4 (unsigned)     # a preset, Small to Huge; the test is selection - 4 ; 0x43d84c-0x43d84f
    {
        u8 size = u8[0x47f3da + u32[0x47f3c4] * 2]     # low byte of the preset's size 16-bit value: 20, 25, 35 or 40 ; 0x43d855-0x43d85a
        u8[0x47fb6a] world_width = size                          ; 0x43d861
        u8[0x47fb6b] world_height = u8[0x47fb6a]     # the world is square ; 0x43d866-0x43d86b
        i32 terrain = 0     # 0 Oceans, 1 Plains, 2 Forests, 3 Marshes, 4 Mountains ; 0x43d870
        while terrain < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43d88c-0x43d88f
        {
            u8[0x47fb6d + terrain] terrain_percent = u8[0x47f3e2 + u32[0x47f3c4] * 10 + terrain * 2]     # low byte of the preset's terrain 16-bit value ; 0x43d872-0x43d885
            terrain = terrain + 1                                ; 0x43d88b
        }
        u8[0x47fb72] territory_size = trunc8(u8[0x47f3c4] * 2 + 12)     # 12, 14, 16 or 18; the whole register is doubled and only the low byte is kept ; 0x43d891-0x43d89a
        u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x43d89f
        u8[0x47fb6c] terrain_color = draw mod 5     # unsigned division, the remainder is kept: 0 to 4 ; 0x43d8a4-0x43d8ad
        if SetupLargeWorldMemoryCheck 0x43c89c() == 0     # the player answered Yes: go back for a smaller world; the preset stays applied ; 0x43d8b3-0x43d8ba
        {
            return 9     # Planet Type again                     ; 0x43d8bc
            frame pop ebp; ret                                   ; 0x43d8c1-0x43d8c2
        }
    }
    else if selection == 4     # Custom                          ; 0x43d851
    {
        return 10     # World Creation (0x43d8e4)                ; 0x43d8c3
        frame pop ebp; ret                                       ; 0x43d8c8-0x43d8c9
    }
    else
    {
        go on to the next-state choice below     # a selection above 4: no preset, no draw and no memory check ; 0x43d853
    }
    i32 next_state = 15     # start the game                     ; 0x43d8ca
    if u32[0x47fab0] connection_kind != -1     # a network game: when it is -1 the jump goes to the shared exit and 15 is returned ; 0x43d8cf-0x43d8d6
    {
        next_state = next_state - 3     # 12, the host session (0x43d9b2) ; 0x43d8d8
        return 12                                                ; 0x43d8dc
        frame pop ebp; ret     # returns 12                      ; 0x43d8db-0x43d8dc
    }
}
else
{
    test result == 2, then go to the Cancel case either way     # Cancel and any other result go the same way ; 0x43d83b-0x43d842
    next_state = 8     # Game Options                            ; 0x43d8dd
}
return next_state                                                ; 0x43d8e3
frame pop ebp; ret     # returns next_state: 15 after OK without a connection, else 8 ; 0x43d8e2-0x43d8e3
```
