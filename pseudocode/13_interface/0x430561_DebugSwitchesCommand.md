# 0x430561 DebugSwitchesCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430561 |
| Name | DebugSwitchesCommand |
| Range | 0x430561-0x4305b5 84 sha256:4a5a0300f0f410897c73a6f5dd6da84511a8178071fbef0231b8b1ba21342656 |
| System | 13 |
| File | 13_interface/0x430561_DebugSwitchesCommand.md |
| Status | written |
| Build order | 10 |
| Tracker | 1033 |
| Rules | F37.1; UI U3.2 |
| Arguments | stdcall ret 4; switch_number:u32@[ebp+8] (0 to 3 for commands 991 to 994; any other value does nothing) |
| Returns | none |
| Reads | 0x4d1d10:u32 debug flag of command 991; 0x4d1d14:u32 developer see-all switch; 0x4d1d18:u32 debug flag of command 993; 0x4d1d1c:u32 debug flag of command 994; 0x47a4d0: the text "Debug Message" (its address is passed) |
| Writes | 0x4d1d10:u32 debug flag of command 991; 0x4d1d14:u32 developer see-all switch; 0x4d1d18:u32 debug flag of command 993; 0x4d1d1c:u32 debug flag of command 994 |
| Random | none |
| Calls | 0x41d63c ComputerTaskForcesDebugDialogRun; 0x441d36 SeenLevelsOfAllTerritoriesRefresh; 0x425168 MapAreaRedraw; 0x414edb MinisterStatsDebugDialogRun |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

The developer debug commands 991 to 994: 0 opens AI Task Forces (dialog 9050, 0x41d63c) and then flips 0x4d1d10; 1 flips the see-all switch 0x4d1d14 (others' units with the covert mark, research and battle replays shown, no elimination of the local colony), refreshes every territory's seen level (0x441d36) and redraws the map; 2 opens Minister Stats (dialog 5000, 0x414edb) with the title "Debug Message" and then flips 0x4d1d18; 3 flips 0x4d1d1c. The flags 0x4d1d10, 0x4d1d18 and 0x4d1d1c are read only by the menu-state routine for check marks, so they change nothing else.

## How it is used

Called only by the menu command switch 0x444b09 with 0 to 3 for commands 991 to 994, on its normal path (0x444f80-0x444fa4) and on its busy path (0x445156-0x445171); no menu item, key or code sends these commands, so it never runs in play (spec .393524, UI .41605).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430561-0x430562
u32 switch_number = argument 1     # 0 to 3 for commands 991 to 994 ; 0x430564
if switch_number == 0     # command 991; sub 1 borrows             ; 0x430567-0x43056a
    ComputerTaskForcesDebugDialogRun 0x41d63c()     # dialog 9050 AI Task Forces, modal ; 0x430576
    u32[0x4d1d10] = u32[0x4d1d10] ^ 1     # debug flag of command 991: read only for its menu check mark (0x4445e3) ; 0x43057b
else if switch_number == 1     # command 992                      ; 0x43056c
    u32[0x4d1d14] = u32[0x4d1d14] ^ 1     # developer see-all switch ; 0x430584
    SeenLevelsOfAllTerritoriesRefresh 0x441d36()                 ; 0x43058b
    MapAreaRedraw 0x425168()                                     ; 0x430590
else if switch_number == 2     # command 993                      ; 0x43056e-0x43056f
    MinisterStatsDebugDialogRun 0x414edb(0x47a4d0)     # dialog 5000 Minister Stats, start value the text "Debug Message" ; 0x430597-0x43059c
    u32[0x4d1d18] = u32[0x4d1d18] ^ 1     # debug flag of command 993: read only for its menu check mark (0x44461f) ; 0x4305a1
else if switch_number == 3     # command 994                      ; 0x430571-0x430572
    u32[0x4d1d1c] = u32[0x4d1d1c] ^ 1     # debug flag of command 994: read only for its menu check mark (0x44463d) ; 0x4305aa
end
# any other value does nothing; each branch jumps to the frame exit ; 0x430574, 0x430582, 0x430595, 0x4305a8
frame pop ebp; ret 4                                             ; 0x4305b1-0x4305b2
```
