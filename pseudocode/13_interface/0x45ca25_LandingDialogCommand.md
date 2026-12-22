# 0x45ca25 LandingDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ca25 |
| Name | LandingDialogCommand |
| Range | 0x45ca25-0x45ca9b 118 sha256:1cdba2fa03acaac127eae6fb8aca1ca8377d81ced9e0c7ca013ccd92ad64c9cf |
| System | 13 |
| File | 13_interface/0x45ca25_LandingDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 2009 |
| Rules | F37.7; F29.1 (.227875); UI U6.1 + T4 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Select Your Landing Site window, template 9875); wParam:u32@[ebp+0xc] (the WM_COMMAND wParam; only its low 16 bits, the control id, are read) |
| Returns | none (eax is what the last call left; the dialog procedure 0x45ca9b returns 1 itself) |
| Reads | 0x4af2cc:i32 help entry of the Colony Upkeep topic by terrain, 5 entries (11 Oceans, 7 Plains, 8 Forests, 10 Swamps, 9 Mountains; the same values as 0x478040); 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x4dd920:u32 local player; 0x4f243f:i8 territory terrain (territory record + 0x21, records of 0x6ce bytes from 0x4f241e; 0 ocean); 0x57f5e4:i32 landing picker |
| Writes | 0x4dd918:u32 quit flag (set to 1 by Cancel) |
| Random | none |
| Calls | 0x44681e SendLandingHomeTerritory; 0x4659a7; 0x43b9d9 HelpDialogOpenAtEntry |
| Called by | 0x45ca9b LandingDialogProcedure |
| Data | dialogs.json; strings.json#tables.help_tree |
| Tests |  |

## What it does

The commands of the Select Your Landing Site dialog (template 9875; spec F29.1, F37.7 .404628): OK, only when the picking colony 0x57f5e4 is the local player, sends the picked territory 0x4af4d4 as the local colony's landing (command 46 through 0x44681e, which also applies it on this machine); Cancel (Quit Game under Mplayer) sets the quit flag and ends the dialog with 1; Advice opens help topic 1 (Colony Upkeep) at the picked territory's terrain entry (table 0x4af2cc); any other id does nothing.

## How it is used

Called by the dialog procedure 0x45ca9b for WM_COMMAND (at 0x45cafe) with the whole wParam. Draw order: it draws nothing itself; SendLandingHomeTerritory 0x44681e sends through 0x446945, which pumps and applies received commands (the only path below it that can draw) only for a computer player, never for the local player here, and its own apply 0x45ccc4 draws nothing; the help dialog 0x43b9d9 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45ca25-0x45ca26
# argument 1: ptr dialog, the Select Your Landing Site window (template 9875)
u16 control = u16 argument 2     # the low 16 bits of wParam: the control id ; 0x45ca28
if trunc16(control - 1) == 0     # 1: OK                         ; 0x45ca2c-0x45ca2f
    if i32[0x57f5e4] landing_picker == i32[0x4dd920] local_player     # only on the machine whose colony is picking ; 0x45ca3e-0x45ca49
        SendLandingHomeTerritory 0x44681e(u32[0x4dd920] local_player, u32[0x4af4d4] picked_territory)     # command 46 to the other machines, then applied here (0x45ccc4); then to the exit ; 0x45ca4b-0x45ca5c
    end
else if trunc16(control - 1 - 1) == 0     # 2: Cancel (Quit Game under Mplayer, 0x4111c7) ; 0x45ca31-0x45ca34
    u32[0x4dd918] quit_flag = 1                                  ; 0x45ca5e
    EndDialog 0x4659a7(dialog, 1)     # the landing stage 0x45cd1c gets 1, the same result as a finished landing; then to the exit ; 0x45ca68-0x45ca72
else if trunc16(control - 2 - 7) == 0     # 9: Advice; any other id goes to the exit ; 0x45ca36-0x45ca3c
    i32 terrain = sx8(i8[0x4f243f + i32[0x4af4d4] * 0x6ce])     # territory record + 0x21 of the picked territory (records of 0x6ce bytes from 0x4f241e); signed product, lower 32 bits kept ; 0x45ca74-0x45ca7e
    HelpDialogOpenAtEntry 0x43b9d9(dialog, 1, i32[0x4af2cc + terrain * 4])     # topic 1 Colony Upkeep, the terrain's entry: 11 Oceans, 7 Plains, 8 Forests, 10 Swamps, 9 Mountains ; 0x45ca86-0x45ca92
end
frame pop ebp; ret 8                                             ; 0x45ca97-0x45ca98
```
