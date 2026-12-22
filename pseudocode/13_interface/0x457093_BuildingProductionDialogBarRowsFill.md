# 0x457093 BuildingProductionDialogBarRowsFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457093 |
| Name | BuildingProductionDialogBarRowsFill |
| Range | 0x457093-0x45719c 265 sha256:a4f5253b0cde04ad996c5afda863094d695e4e271e179e87bb5a7d847d58029c |
| System | 13 |
| File | 13_interface/0x457093_BuildingProductionDialogBarRowsFill.md |
| Status | written |
| Build order | 3 |
| Tracker | 1924 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Building Production, 12500 or 12600) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fa78:ptr local player record; 0x57eb3c:ptr territory record of that building; 0x57eb38:i32 square of that building; 0x57eb0c:i32 outputs of bars 0 to 4 (address passed to 0x429d62); 0x57eb40:ptr building record of the Building Production screen; building + 2 (u16 flags), + 0x1e (5 x i8 bar codes, 0 = no bar); 0x4a11a4:ptr bar names by bar code (18 text pointers); 0x57eb20:u32 window handles of the bar controls 0 to 4 |
| Writes | 0x57eb0c:i32 outputs of bars 0 to 4 (5 x i32, through 0x429d62); 0x57eb20:u32 window handles of the bar controls 0 to 4 (0 for a row without a bar); 0x57e9d4:u32 former window procedures of the bar controls 0 to 4 (5 x u32, never read); building + 2 (u16 flags, lock bit 0x100 << row cleared for a row without a bar) |
| Random | none |
| Calls | 0x429d62 BarOutputsOfBuilding; 0x465a55; 0x465a61; 0x465935; 0x465a31; 0x456810 BuildingProductionDialogBarReadoutSet; 0x4659c5 |
| Called by | 0x457318 BuildingProductionDialogCommand; 0x4578e6 BuildingProductionDialogInitialize |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json#window_procedures |
| Tests |  |

## What it does

Sets up the five bar rows of Building Production: works out every bar's output at the current shares (0x429d62) and sets label 33 + row to the name of the building's bar code. A row with a code gets the bar procedure 0x456b03 on control 38 + row and its readout (0x456810); a row with code 0 loses its bar, readout, minus, plus and lock controls and its lock bit.

## How it is used

Called at opening (0x457a4c in the initialization 0x4578e6) and after Shut Down (id 78) is toggled (0x4577f8 in the command routine 0x457318); share changes recompute the outputs and readouts in 0x45692e instead.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x457093-0x457098
u32 dialog = argument 1 ; 0x457099
BarOutputsOfBuilding 0x429d62(u32[0x47fa78] local_player_record, u32[0x57eb3c] territory, i32[0x57eb38] square, 0x57eb0c, 0)     # fills the outputs of bars 0 to 4 at 0x57eb0c (five i32) at the current shares; 0: actual, not potential, output ; 0x45709c-0x4570b5
i32 row = 0 ; 0x4570ba
while row < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45718c-0x45718f
    i32 bar_code = sx8(i8[u32[0x57eb40] building + row + 0x1e])     # 0 = no bar in this row ; 0x4570bc-0x4570c1
    SetDlgItemTextA 0x465a55(dialog, row + 0x21, u32[0x4a11a4 + bar_code * 4])     # label 33 + row: the bar's name, one space for code 0 ; 0x4570c6-0x4570d2
    if bar_code != 0 ; 0x4570d7-0x4570d9
        u32[0x57eb20 + row * 4] = GetDlgItem 0x465a61(dialog, row + 0x26)     # window handle of bar control 38 + row ; 0x4570db-0x4570e5
        u32[0x57e9d4 + row * 4] = GetWindowLongA 0x465935(u32[0x57eb20 + row * 4], -4)     # window long -4: the control's window procedure until now; stored but never read ; 0x4570ec-0x4570fa
        SetWindowLongA 0x465a31(u32[0x57eb20 + row * 4], -4, 0x456b03)     # its new window procedure: BuildingProductionDialogBarWindowProcedure 0x456b03 ; 0x457101-0x45710f
        BuildingProductionDialogBarReadoutSet 0x456810(row) ; 0x457114-0x45711a
    else
        u32[0x57eb20 + row * 4] = 0     # no bar control ; 0x45711c-0x45711e
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, row + 0x26))     # bar 38 + row ; 0x457125-0x457130
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, row + 0x30))     # readout 48 + row ; 0x457135-0x457140
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, row + 0x35))     # minus button 53 + row ; 0x457145-0x457150
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, row + 0x3f))     # plus button 63 + row ; 0x457155-0x457160
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, row + 0x49))     # lock box 73 + row ; 0x457165-0x457170
        u16[u32[0x57eb40] building + 2] = u16[u32[0x57eb40] building + 2] & not trunc16(0x100 << row)     # clears the row's lock bit in the building's flags (not: every bit inverted) ; 0x457175-0x457187
    end
    row = row + 1 ; 0x45718b
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4 ; 0x457195-0x457199
```
