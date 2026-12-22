# 0x44d018 SetupTutorialFixedGameApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d018 |
| Name | SetupTutorialFixedGameApply |
| Range | 0x44d018-0x44d0f5 221 sha256:5a5aaadcfd833af52a3356420f4fd418f45f92f7d865a7be881ea6521949b9be |
| System | 1 |
| File | 01_setup_world/0x44d018_SetupTutorialFixedGameApply.md |
| Status | written |
| Build order | 6 |
| Tracker | 1705 |
| Rules | F29.2; F37.12; F37.2 |
| Arguments | stdcall ret 4; tutorial:u32@[ebp+8] (stored as the tutorial flag; 1 from the start menu's Tutorial button) |
| Returns | none |
| Reads | 0x4dd8d0:u32 game menu (menu 100); 0x4dd8c4:u32 main window; 0x499c0c-0x499c20:tutorial world block (20 bytes: world seeds 0x12345678, territory count 0, 25 x 25, Terrain Color 0, Oceans 10, Plains 35, Forests 25, Marshes 10, Mountains 20, territory size 12); 0x499bcc-0x499c0c:tutorial message switches (16 x 32-bit, the default values) |
| Writes | 0x47fb60-0x47fb74:world block (world seeds, territory count, width, height, Terrain Color, five terrain sliders, territory size), copied from 0x499c0c; 0x47fafc-0x47fb3c:16 message switches, copied from 0x499bcc; 0x499c20:u32 tutorial runs (argument); 0x499c34:u32 current tutorial step (0); 0x47fa9c:u32 view (0 world view); 0x47faf0:u32 View Stats Bar (0); 0x47fb5c:u32 computer flags (8); 0x47fb4c:u32 City Centers to win (5); 0x47fb48:u32 player count (2); 0x47fb50:u32 Random Events option (1); 0x47fb58:u32 computer skill level (0 Hog Tied); 0x47fb78:u32 Auto End timer on (0); 0x47fb80:u32 Last Player timer on (0); 0x47fb88:u32 racial abilities option (0 Standard); 0x47facc:u32 Video Playback on (1); 0x499c3c:u16 times shown of each tutorial step-table record (52 records of 10 bytes, all set to 0) |
| Random | none |
| Calls | 0x4659b3; 0x4659b9; 0x45f2dc; 0x44c7df ToolbarAllListsButtonsEnable |
| Called by | 0x43d264 SetupStateTwoStartMenu |
| Data | setup.json#tables.tutorial_setup; menus_keys.json; strings.json |
| Tests |  |

## What it does

Sets up the tutorial's fixed game (F29.2, F37.12): grays the top menus at positions 1 to 5 and redraws the menu bar, copies the tutorial world (0x499c0c, 20 bytes) and message switches (0x499bcc, 64 bytes), sets the tutorial flag from its argument, step 0, world view, stats bar off, computer flags 8, 5 City Centers, 2 players, Random Events on, skill 0, both timers off, racial abilities option 0 and video playback on, clears the times-shown 16-bit value of the 52 step-table records, and last enables every toolbar button (0x44c7df).

## How it is used

Called with 1 by the start menu state 0x43d264 for the Tutorial button (0x43d2f7), which then returns setup state 15; game setup 0x441680 later replaces the computer flags with the Hog Tied preset 0x28.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44d018-0x44d01b
# gray the top menus at positions 1 to 5 of the game's menu
i32 position = 1                                                 ; 0x44d01c
while position <= 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44d033-0x44d036
{
    EnableMenuItem 0x4659b3(u32[0x4dd8d0] game_menu, position, 0x401 MF_BYPOSITION | MF_GRAYED) ; 0x44d021-0x44d02d
    position = position + 1                                      ; 0x44d032
}
DrawMenuBar 0x4659b9(u32[0x4dd8c4] main_window)                  ; 0x44d038-0x44d03e
call 0x45f2dc(0x47fb60, 0x499c0c, 0x14)     # C runtime memcpy: the world block (seeds, territory count, size, Terrain Color, sliders, territory size) from the tutorial world ; 0x44d043-0x44d054
call 0x45f2dc(0x47fafc, 0x499bcc, 0x40)     # C runtime memcpy: the 16 message switches from the tutorial's (the default values) ; 0x44d057-0x44d068
u32[0x499c20] tutorial_runs = argument 1     # 1 from the start menu ; 0x44d06b-0x44d06e
u32[0x499c34] current_tutorial_step = 0                          ; 0x44d073-0x44d075
u32[0x47fa9c] view = 0     # world view                         ; 0x44d07a-0x44d07c
u32[0x47faf0] view_stats_bar = 0                                 ; 0x44d081-0x44d083
u32[0x47fb5c] computer_flags = 8                                 ; 0x44d088
u32[0x47fb4c] city_centers_to_win = 5                            ; 0x44d092
u32[0x47fb48] player_count = 2                                   ; 0x44d09c
u32[0x47fb50] random_events_option = 1                           ; 0x44d0a6
u32[0x47fb58] computer_skill_level = 0     # Hog Tied           ; 0x44d0b0-0x44d0b2
u32[0x47fb78] auto_end_timer_on = 0                              ; 0x44d0b7-0x44d0b9
u32[0x47fb80] last_player_timer_on = 0                           ; 0x44d0be-0x44d0c0
u32[0x47fb88] racial_abilities_option = 0     # Standard abilities ; 0x44d0c5-0x44d0c7
u32[0x47facc] video_playback_on = 1                              ; 0x44d0cc
# times shown of every tutorial step-table record = 0
i32 record = 0                                                   ; 0x44d0d6
while record < 52 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44d0e6-0x44d0e9
{
    u16[0x499c3c + record * 10] times_shown = 0     # 10-byte records ; 0x44d0d8-0x44d0db
    record = record + 1                                          ; 0x44d0e5
}
ToolbarAllListsButtonsEnable 0x44c7df()     # clears the disabled flag of every button of the three toolbar lists ; 0x44d0eb
frame pop ebx; pop ebp; ret 4                                    ; 0x44d0f0-0x44d0f2
```
