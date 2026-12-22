# 0x427c82 SkirineenMercenaryDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427c82 |
| Name | SkirineenMercenaryDialogInitialize |
| Range | 0x427c82-0x427d05 131 sha256:67d7fda25588604f5dce9b08748980a479a39f0c419362e9336a82b28e1f4fea |
| System | 13 |
| File | 13_interface/0x427c82_SkirineenMercenaryDialogInitialize.md |
| Status | written |
| Build order | 7 |
| Tracker | 893 |
| Rules | F14.1 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (the Skirineen mercenary dialog, template 12700) |
| Returns | none (eax is left as 0x426687 left it; the procedure 0x427f24 returns 1) |
| Reads | 0x4a13e4:ptr the text 'Skirineen Units for Sale'; 0x4a13e8:ptr the text 'No Units Are Available'; 0x4a13ec:ptr the text 'Please accept our many regrets, but we have no units to sell you at this time.  Call us later.'; 0x47fa78:ptr local player record; player + 0xc (i32 treasury); 0x4bf910:u32 open mercenary offer count (set by 0x427a62); 0x481bac frame record 13 of sprite group 014 (the address is passed: the message box's picture) |
| Writes | 0x4bf864:u32 copy of the local player's treasury (no instruction reads it) |
| Random | none |
| Calls | 0x465aaf; 0x427a62 SkirineenMercenaryOfferListBuild; 0x45a5fc MessageBoxShow; 0x4659a7; 0x465a61; 0x4659c5; 0x441339 DialogPlaceCenteredUpperThird; 0x427bbb SkirineenMercenaryDialogListFill; 0x427b12 SkirineenMercenaryDialogOfferShow; 0x426687 SkirineenDialogTreasuryTextSet |
| Called by | 0x427f24 SkirineenMercenaryDialogProcedure |
| Data | strings.json#tables.string_pointers; sprite_groups.json#group_014_frames; dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

Initialization of the Skirineen mercenary dialog (Purchase Arms, template 12700; F14.1): titles it 'Skirineen Units for Sale' and builds the local colony's open offers (0x427a62); with none it shows the 'No Units Are Available' box and ends the dialog with 0. Then, in both cases (EndDialog only marks the dialog to close), it destroys the check box Show All Units (16), places the dialog (0x441339), copies the treasury to 0x4bf864, fills list 6 (0x427bbb), shows the offer of row 0 (0x427b12) and writes the treasury text (0x426687).

## How it is used

Called only at WM_INITDIALOG of the procedure 0x427f24, the dialog opened by Purchase Arms (0x45dc70 SkirineenMercenaryDialogOpen, lParam 13).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x427c82-0x427c85
u32 dialog = argument 1     # the mercenary dialog (template 12700) ; 0x427c86
SetWindowTextA 0x465aaf(dialog, u32[0x4a13e4] "Skirineen Units for Sale")     # the dialog's title ; 0x427c89-0x427c90
SkirineenMercenaryOfferListBuild 0x427a62(u32[0x47fa78])     # 0x47fa78 local player record; fills the open offer list and its count 0x4bf910 ; 0x427c95-0x427c9b
if u32[0x4bf910] == 0     # 0x4bf910 open mercenary offer count ; 0x427ca0-0x427ca7
    MessageBoxShow 0x45a5fc(u32[0x4a13e8] "No Units Are Available", u32[0x4a13ec] "Please accept our many regrets, but we have no units to sell you at this time.  Call us later.", 4, 0, 0x481bac)     # 0x481bac frame record 13 of sprite group 014 ; 0x427ca9-0x427cbe
    EndDialog 0x4659a7(dialog, 0)     # only marks the dialog to close: the steps below still run ; 0x427cc3-0x427cc6
end
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0x10))     # removes the check box Show All Units (16) ; 0x427ccb-0x427cd4
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x427cd9-0x427cda
u32[0x4bf864] = u32[u32[0x47fa78] + 0xc]     # 0x4bf864 a copy of the local player's treasury (player + 0xc); nothing reads it ; 0x427cdf-0x427ce7
SkirineenMercenaryDialogListFill 0x427bbb(dialog)            ; 0x427cec-0x427ced
SkirineenMercenaryDialogOfferShow 0x427b12(dialog, 0)     # the offer of row 0 ; 0x427cf2-0x427cf5
SkirineenDialogTreasuryTextSet 0x426687(dialog)     # control 34, which template 12700 lacks ; 0x427cfa-0x427cfb
frame pop ebx; pop ebp; ret 4                                ; 0x427d00-0x427d02
```
