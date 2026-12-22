# 0x433690 SelectedUnitDisbandCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433690 |
| Name | SelectedUnitDisbandCommand |
| Range | 0x433690-0x4336e7 87 sha256:66664e2b7426221a392be0f5fd791cab610af40079f51bb5fa8b892f44d1a25b |
| System | 13 |
| File | 13_interface/0x433690_SelectedUnitDisbandCommand.md |
| Status | written |
| Build order | 23 |
| Tracker | 1094 |
| Rules | F37.1; UI U6; F37.12 (.417751) + U6 |
| Arguments | cdecl; none |
| Returns | none (eax holds the last call's result; the command switch 0x444b09 does not read it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4d1e70:ptr selected unit; 0x4a1558:ptr text "Disband Unit" (message box title); 0x4a155c:ptr text "Are you really sure you want to disband this unit?"; 0x481bac:frame record 13 of sprite group 014, the message box picture (the address is passed only) |
| Writes | 0x4d1e70:ptr selected unit, set to 0 after the disband; through 0x44575c > 0x4227a4 the unit, the units it carries and, for a Colonizer, its territory (U6); through 0x4350f5 territory + 0x1c flags, bit value 2 cleared in every territory record |
| Random | none |
| Calls | 0x45a5fc MessageBoxShow; 0x44575c SendUnitDisband; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x425168 MapAreaRedraw; 0x4252f4 StatsBarMoraleRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json |
| Tests |  |

## What it does

Disband Unit (Del, spec F37.1 .393524, U6): in the world view with a unit selected (0x4d1e70) it asks "Are you really sure you want to disband this unit?" (Cancel and OK); on OK it disbands the unit through SendUnitDisband 0x44575c (command 20, no refund), clears the selection and the reach marks (flag value 2), and redraws the map and the stats bar's morale part. In the settlement and battle views, or with no unit selected, it does nothing.

## How it is used

Command 411 (Del, no menu item) of the command switch 0x444b09 (case at 0x44502b). Draw order: no draw of its own; while the Disband Unit box is open its message loop lets the main window's timer run the copy check 0x42fe65 (one first-generator draw per tick from turn 20, spec .496108); after OK, SendUnitDisband 0x44575c draws nothing (its send 0x446945 waits and applies received commands only for a computer player, 0x446989, and 0x430287 has no draw), FlagBitsOfAllTerritoriesClear and StatsBarMoraleRedraw draw nothing, and MapAreaRedraw 0x425168, in the world view where this routine runs, reaches a first-generator draw only in the isometric drawing's music tick 0x44f5a3 (at most one, only when a track ends during the drawing); the top-down view draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x433690-0x433691
if u32[0x47fa9c] view == 0 and u32[0x4d1e70] selected_unit != 0     # world view only, with a unit selected; otherwise nothing is done ; 0x433693-0x4336a3
    i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a1558] "Disband Unit", u32[0x4a155c] "Are you really sure you want to disband this unit?", 6 (Cancel and OK, template 10401), 0 (no help), 0x481bac (frame record 13 of sprite group 014))     # 1 for OK, 2 for Cancel, Esc or the close box ; 0x4336a5-0x4336ba
    if answer == 1     # dec eax, then jne                       ; 0x4336bf-0x4336c0
        SendUnitDisband 0x44575c(u32[0x4d1e70] selected_unit)     # command 20 (sent only in a network game), then the unit is disbanded on this machine, no refund ; 0x4336c2-0x4336c8
        u32[0x4d1e70] selected_unit = 0                          ; 0x4336cd-0x4336cf
        FlagBitsOfAllTerritoriesClear 0x4350f5(2)     # clears the reach marks (flag value 2) that the unit's selection set ; 0x4336d4-0x4336d6
        MapAreaRedraw 0x425168()                                 ; 0x4336db
        StatsBarMoraleRedraw 0x4252f4()     # a disbanded Colonizer adds colonists to its territory ; 0x4336e0
    end
end
frame pop ebp; ret     # eax is no result: the command switch does not read it ; 0x4336e5-0x4336e6
```
