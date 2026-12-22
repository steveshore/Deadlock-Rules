# 0x447ae4 BuildUnitDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447ae4 |
| Name | BuildUnitDialogInitialize |
| Range | 0x447ae4-0x447aff 27 sha256:c2aa83ab375fa0ee17fa481a6447d68f1405a7639e3d9ded81bdf04d2fa8eeeb |
| System | 13 |
| File | 13_interface/0x447ae4_BuildUnitDialogInitialize.md |
| Status | written |
| Build order | 12 |
| Tracker | 1584 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Build Unit dialog window, 12700); building:ptr@[ebp+0xc] (the building record, WM_INITDIALOG's long parameter) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4479df BuildUnitDialogListFill; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x447db0 BuildUnitDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Starts the Build Unit dialog (12700) in its unit-queue use: fills the unit type list for the building (0x4479df) and places the dialog centered in the upper third of the screen (0x441339).

## How it is used

The building is 0x57eb40, the building of the Building Production screen, passed by DialogBoxParamA at 0x4575e0 (Add Unit.. in 12500); the procedure returns 1 after it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x447ae4-0x447ae7
u32 dialog = argument 1                                      ; 0x447ae8
BuildUnitDialogListFill 0x4479df(dialog, argument 2)     # argument 2 = the building whose unit queue is filled ; 0x447aeb-0x447aef
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x447af4-0x447af5
frame pop ebx; pop ebp; ret 8                                ; 0x447afa-0x447afc
```
