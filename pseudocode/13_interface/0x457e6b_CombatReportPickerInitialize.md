# 0x457e6b CombatReportPickerInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457e6b |
| Name | CombatReportPickerInitialize |
| Range | 0x457e6b-0x457ec2 87 sha256:12ff211ac7f18d5124502c2ba5fad26bc1efacbd8cd89ef2b3b2b32c37b1f5a1 |
| System | 13 |
| File | 13_interface/0x457e6b_CombatReportPickerInitialize.md |
| Status | written |
| Build order | 8 |
| Tracker | 1931 |
| Rules | UI U7 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Combat Report picker, template 9875) |
| Returns | none (eax is left as 0x45ed91 leaves it; the caller does not read it) |
| Reads | 0x4a1444:ptr text "Combat Reports"; 0x4a1448:ptr text "View Combat"; 0x4a144c:ptr text "Please select which combat to view." |
| Writes | none (its callees set the territory flags and the picked territory) |
| Random | none |
| Calls | 0x465a55; 0x465aaf; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x457d00 CombatReportPickerWatchableBattleTerritoriesMark; 0x457e30 CombatReportPickerFirstBattleTerritorySelect; 0x4659a7; 0x45ed91 TerritoryPickerMapWindowMake |
| Called by | 0x457f11 CombatReportPickerDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Sets up the Combat Report picker (template 9875): renames OK to "View Combat", sets the title and text 8, clears the barred and picked marks of every territory, bars all but the territories with a battle to watch (0x457d00) and picks the first (0x457e30; with none it ends the dialog with -1). It then makes the map window (0x45ed91) in either case.

## How it is used

Run by the picker's procedure 0x457f11 on WM_INITDIALOG; the map click is 0x45efa5 CombatReportPickerMapClick, the commands 0x457ec2 CombatReportPickerCommand.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x457e6b-0x457e6e
u32 dialog = argument 1 ; 0x457e6f
SetDlgItemTextA 0x465a55(dialog, 1, u32[0x4a1448] "View Combat")     # the OK button ; 0x457e72-0x457e7b
SetWindowTextA 0x465aaf(dialog, u32[0x4a1444] "Combat Reports")     # title ; 0x457e80-0x457e87
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a144c] "Please select which combat to view.")     # text 8 ; 0x457e8c-0x457e95
FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # flag bits 0x4 (barred) and 0x2 (picked) ; 0x457e9a-0x457e9c
CombatReportPickerWatchableBattleTerritoriesMark 0x457d00()     # bars every territory but those with a battle the local player can watch ; 0x457ea1
if CombatReportPickerFirstBattleTerritorySelect 0x457e30() == 0     # none ; 0x457ea6-0x457ead
    EndDialog 0x4659a7(dialog, -1)     # the routine goes on: the dialog closes when its initialization returns ; 0x457eaf-0x457eb2
end
TerritoryPickerMapWindowMake 0x45ed91(dialog)     # the map window, also when no territory was found; it places the dialog too ; 0x457eb7-0x457eb8
frame pop ebx; pop ebp; ret 4 ; 0x457ebd-0x457ebf
```
