# 0x45bfc7 SelectBuildingDialogListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bfc7 |
| Name | SelectBuildingDialogListFill |
| Range | 0x45bfc7-0x45c074 173 sha256:d425bbc0bcffb34749e41dc33e497c33f2c88fb947b7eb64c67c83fff052f60d |
| System | 3 |
| File | 03_territories/0x45bfc7_SelectBuildingDialogListFill.md |
| Status | written |
| Build order | 11 |
| Tracker | 1995 |
| Rules | Formulas 19 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Select Building dialog 12800) |
| Returns | none |
| Reads | 0x4af288:u32 Show All Buildings flag of the Select Building dialog (0 when the game starts, kept between openings); 0x4af284:u32 row count of the Select Building list; 0x577f7c:ptr territory of the settlement view; 0x4af296:text "A", the text given to each row (the rows are drawn by the program, 0x45c28d) |
| Writes | 0x57f3b8:u32 window of the Select Building list (control 6); 0x4af284:u32 row count of the Select Building list; 0x57f32c:u32 building type of each Select Building list row (32-bit numbers, indexed by row, up to 33 rows) |
| Random | none |
| Calls | 0x465a61; 0x465a73; 0x4659e3; 0x443828 BuildingTypeInTerritoryPaymentCheck; 0x45bd3c SelectBuildingDialogDetailsShow |
| Called by | 0x45c074 SelectBuildingDialogCommand; 0x45c497 SelectBuildingDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Fills the building list (control 6) of the Select Building dialog 12800 with building types 1 to 33: every type when Show All Buildings is ticked, otherwise only the types the settlement view territory's owner can build now (0x443828 returns 0), keeping each row's type in 0x57f32c; then sets the check box to the flag, selects row 0 and fills the details of row 0 (0x45bd3c).

## How it is used

Runs when the dialog opens (0x45c497, WM_INITDIALOG) and again each time Show All Buildings is toggled (0x45c074).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x45bfc7-0x45bfcb
ptr dialog = u32[ebp + 8]     # first argument: the window of the Select Building dialog 12800 ; 0x45bfcc
ptr list = GetDlgItem 0x465a61(dialog, 6)     # the building list, control 6 ; 0x45bfcf-0x45bfd2
u32[0x57f3b8] select_building_list = list                       ; 0x45bfd7
SendMessageA 0x465a73(u32[0x57f3b8] select_building_list, 0x184, 0, 0)     # LB_RESETCONTENT: empty the list ; 0x45bfdc-0x45bfeb
u32[0x4af284] select_building_row_count = 0                     ; 0x45bff0-0x45bff2
CheckDlgButton 0x4659e3(dialog, 0x10, u32[0x4af288] select_building_show_all)     # tick Show All Buildings, control 16, as the flag stands ; 0x45bff7-0x45c000
i32 building_type = 1                                           ; 0x45c005
while building_type < 0x22 (signed)     # types 1 to 33; tested at the end of each pass; the first pass always runs ; 0x45c04d-0x45c050
    # a type is listed when Show All Buildings is on, or when the colony can build it now (shortfall 0)
    if u32[0x4af288] select_building_show_all != 0 or BuildingTypeInTerritoryPaymentCheck 0x443828(building_type, u32[0x577f7c] settlement_view_territory) == 0     # 0 when the territory's owner can pay for the type now (technology known, credits enough) ; 0x45c00a-0x45c021
        SendMessageA 0x465a73(u32[0x57f3b8] select_building_list, 0x180, 0, 0x4af296)     # LB_ADDSTRING: one row; 0x4af296 is the one-letter text "A" (the rows are drawn by the owner, 0x45c28d) ; 0x45c023-0x45c035
        u32[0x57f32c + 4 x u32[0x4af284] select_building_row_count] select_building_row_types = building_type     # the type shown in this row ; 0x45c03a-0x45c03f
        u32[0x4af284] select_building_row_count = u32[0x4af284] + 1 ; 0x45c046
    end
    building_type = building_type + 1                           ; 0x45c04c
end
SendMessageA 0x465a73(u32[0x57f3b8] select_building_list, 0x186, 0, 0)     # LB_SETCURSEL: select row 0 (none when the list is empty) ; 0x45c052-0x45c061
SelectBuildingDialogDetailsShow 0x45bd3c(dialog, 0)     # fill the details of row 0 on the left side ; 0x45c066-0x45c069
frame pop esi; pop ebx; pop ebp; ret 4                          ; 0x45c06e-0x45c071
```
