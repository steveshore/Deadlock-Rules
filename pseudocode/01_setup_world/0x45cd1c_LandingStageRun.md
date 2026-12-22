# 0x45cd1c LandingStageRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cd1c |
| Name | LandingStageRun |
| Range | 0x45cd1c-0x45cda6 138 sha256:6bb98477f24a9b1e00649070038e09373939d524f47c562d6db4136668004da2 |
| System | 1 |
| File | 01_setup_world/0x45cd1c_LandingStageRun.md |
| Status | written |
| Build order | 24 |
| Tracker | 2013 |
| Rules | F29.1 (.228350) |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd918:u32 quit flag; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x47fb48:i32 player count |
| Writes | 0x4af2ac:u32 landing stage running (1 while the landing dialog is open, then 0); 0x4f241e+0x20:i8 territory owner, territory records of 0x6ce bytes (0x4f243e + 0x6ce x territory); 0x4ed50c+0x6:i16 home (landing) territory number, player records of 0x25e bytes (0x4ed512 + 0x25e x player) |
| Random | none |
| Calls | 0x4424e5 NetworkSynchronizationWait; 0x465ab5; 0x45cb34 LandingBestScoringTerritory |
| Called by | 0x441680 NewGamePlayersAndWorldSetup |
| Data | none |
| Tests |  |

## What it does

The landing stage of a new game (spec F29.1 .228350): after a network synchronization point (0x4424e5), unless the program is closing, it sets the landing-stage flag and runs the Select Your Landing Site dialog (9875, procedure 0x45ca9b). When the dialog returns 0 (its timer could not start) every colony in slot order 0 to the player count - 1 gets the computer pick (0x45cb34 with the neighbor rule, again without it for that colony on -1) as owner and home territory. Then it clears the flag.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45cd1c-0x45cd1f
NetworkSynchronizationWait 0x4424e5(0)                                   ; 0x45cd20-0x45cd22
if u32[0x4dd918] quit_flag == 0                                  ; 0x45cd27-0x45cd2e
{
    u32[0x4af2ac] landing_stage_running = 1                      ; 0x45cd30
    i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x2693, u32[0x4dd8c4] main_window, 0x45ca9b, 0)     # Select Your Landing Site 9875, procedure 0x45ca9b; 0 only when its timer could not start ; 0x45cd3a-0x45cd52
    if result == 0                                               ; 0x45cd57-0x45cd59
    {
        i32 player = 0                                           ; 0x45cd5b
        while player < i32[0x47fb48] player_count (signed)     # the jump goes to this test first ; 0x45cd5d, 0x45cd94-0x45cd9a
        {
            i32 territory = LandingBestScoringTerritory 0x45cb34(player, 1, 0)     # with the neighbor rule ; 0x45cd5f-0x45cd64
            if territory == -1                                   ; 0x45cd69-0x45cd6c
            {
                territory = LandingBestScoringTerritory 0x45cb34(player, 1, 1)     # without it, for this colony only; its result is not tested ; 0x45cd6e-0x45cd73
            }
            u8[0x4f243e + territory * 0x6ce] = trunc8(player)     # territory record + 0x20: owner; signed product, lower 32 bits kept ; 0x45cd78-0x45cd7e
            u16[0x4ed512 + player * 0x25e] = trunc16(territory)     # player record + 6: home territory; signed product, lower 32 bits kept ; 0x45cd85-0x45cd8b
            player = player + 1                                  ; 0x45cd93
        }
    }
    u32[0x4af2ac] = 0                                            ; 0x45cd9c-0x45cd9e
}
frame pop ebx; pop ebp; ret                                      ; 0x45cda3-0x45cda5
```
