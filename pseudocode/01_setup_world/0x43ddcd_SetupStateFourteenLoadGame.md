# 0x43ddcd SetupStateFourteenLoadGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ddcd |
| Name | SetupStateFourteenLoadGame |
| Range | 0x43ddcd-0x43de0a 61 sha256:aa766d524bbf8375784c998c3b2170004b45ec996480053e07614d46c9140e93 |
| System | 1 |
| File | 01_setup_world/0x43ddcd_SetupStateFourteenLoadGame.md |
| Status | written |
| Build order | 25 |
| Tracker | 1325 |
| Rules | F29.2; F29.3; F23.2 |
| Arguments | cdecl; none |
| Returns | i32@eax the next setup state: 18 (start the game) when a game was loaded; else 2 (the start menu) |
| Reads | none |
| Writes | 0x47fb60-0x47fb74 the 20 bytes of world settings (world seeds 1 and 2, territory count, width, height, Terrain Color, terrain sliders, territory size, unused byte), each set to 0xff by memset 0x45f34c (the address is passed); 0x47fa7c:u32 loaded-game flag (set to 1 after a load) |
| Random | none |
| Calls | 0x45f34c; 0x4387fc LoadGameCommand; 0x43cfc9 SetupSettingsFileRead |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | save_layout.json#records.world_seeds; save_layout.json#settings_file; dialogs.json#opening.setup_flow |
| Tests |  |

## What it does

Setup state 14, Load Game from the start menu (F29.3): fills the 20 bytes of world settings 0x47fb60 with 0xff, then runs the load command 0x4387fc; a loaded game sets the loaded-game flag 0x47fa7c (F23.2) and goes to state 18 (start the game), otherwise DEADLOCK.PRF is read again (0x43cfc9, F29.2) and setup goes back to the start menu (state 2).

## How it is used

The 0xff fill makes the load routine 0x438579, which compares the world settings before and after reading the file (0x45f480), find them changed (unless the saved bytes are all 0xff), so a game loaded at setup rebuilds its world.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43ddcd-0x43ddce
call 0x45f34c(0x47fb60, 0xff, 0x14)     # C runtime fill (memset): all 20 bytes of the world settings 0x47fb60-0x47fb73 set to 0xff, so the load always sees a changed world ; 0x43ddd0-0x43dde1
i32 loaded = call 0x4387fc()     # load command: file dialog and load; not 0 when a game was loaded ; 0x43dde4
if loaded != 0                                                   ; 0x43dde9-0x43ddeb
    u32[0x47fa7c] = 1     # loaded-game flag                     ; 0x43dded
    return 18     # setup state 18: start the game               ; 0x43ddf7
    frame pop ebp; ret                                           ; 0x43ddfc-0x43ddfd
end
call 0x43cfc9()     # read DEADLOCK.PRF again (F29.2); its result is not used ; 0x43ddfe
return 2     # setup state 2: the start menu                     ; 0x43de03
frame pop ebp; ret                                               ; 0x43de08-0x43de09
```
