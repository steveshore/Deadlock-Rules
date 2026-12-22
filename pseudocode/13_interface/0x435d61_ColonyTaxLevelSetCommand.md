# 0x435d61 ColonyTaxLevelSetCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435d61 |
| Name | ColonyTaxLevelSetCommand |
| Range | 0x435d61-0x435da0 63 sha256:0a7b9ac169ab1c4c7dc54a9527acc92dae512dca7d48476ee179a8b4aa4d68b7 |
| System | 13 |
| File | 13_interface/0x435d61_ColonyTaxLevelSetCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1145 |
| Rules | F37.1; F37.2; F37.12 (.417751) + P10 |
| Arguments | stdcall ret 4; command:u32@[ebp+8] (command number 513 to 518, Alt+1 to Alt+6) |
| Returns | none (eax holds CheckMenuItem's result; the command switch 0x444b09 does not read it) |
| Reads | 0x47fa78:ptr local player record (+ 0xb i8 colony tax level); 0x4dd920:u32 local player number; 0x4dd8d0:u32 game menu handle |
| Writes | none directly; through SendColonyTaxLevel 0x445e95 > ColonyTaxLevelApply 0x435d3e the player record + 0xb colony tax level (0x4ed517 indexed by player) |
| Random | none |
| Calls | 0x445e95 SendColonyTaxLevel; 0x4659dd |
| Called by | 0x444b09 MainWindowCommand |
| Data | menus_keys.json |
| Tests |  |

## What it does

Alt+1 to Alt+6 (commands 513 to 518, spec F37.1 .393524): sets the local colony's tax level to command - 513 (0 to 5) through SendColonyTaxLevel 0x445e95 (command 33) when it differs from the current level (local player record + 0xb), then puts a check mark on menu item 513 to 518, which the menu does not hold, so nothing shows (F37.2).

## How it is used

Commands 513 to 518 of the command switch 0x444b09 (case at 0x445035, for command - 513 below 6), which passes the command number; the routine has no test of the view, so it acts in the battle view too. Draw order: no draw of its own; SendColonyTaxLevel 0x445e95 > 0x446945 (it waits and pumps only for a computer player, never for the local player) and ColonyTaxLevelApply 0x435d3e > ToolbarReadoutsRefresh 0x44c27b, whose stats bar redraws reach 0x42a312 only as a forecast, which draws nothing (spec .344005).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x435d61-0x435d64
u32 command = argument 1     # command 513 to 518 (Alt+1 to Alt+6) ; 0x435d65
i32 level = command + 0xfffffdff     # command - 513: tax level 0 to 5 ; 0x435d68
if level != sx8(i8[u32[0x47fa78] + 0xb])     # local player record + 0xb colony tax level ; 0x435d6e-0x435d79
    SendColonyTaxLevel 0x445e95(u32[0x4dd920] local_player, level)     # command 33 (sent only in a network game), then set on this machine ; 0x435d7b-0x435d82
end
CheckMenuItem 0x4659dd(u32[0x4dd8d0] game_menu, level + 0x201, 8)     # 8 = MF_CHECKED on item 513 to 518, which the menu does not hold, so nothing shows; no other item is unchecked ; 0x435d87-0x435d96
frame pop ebx; pop ebp; ret 4                                    ; 0x435d9b-0x435d9d
```
