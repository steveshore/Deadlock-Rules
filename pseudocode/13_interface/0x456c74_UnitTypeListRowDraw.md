# 0x456c74 UnitTypeListRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456c74 |
| Name | UnitTypeListRowDraw |
| Range | 0x456c74-0x456cae 58 sha256:f669083e604e87e36dabb80336e03d8533704be26ba3e230adb8fac7bcb89441 |
| System | 13 |
| File | 13_interface/0x456c74_UnitTypeListRowDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1919 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0xc; draw_item:ptr@[ebp+8] (the draw-item record of an owner-drawn list row); unit_type:i32@[ebp+0xc] (unit table record number; only 1 to 24 draw); text:ptr@[ebp+0x10] (the text beside the icon) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fa78:ptr local player record (+ 0 i8 player number); draw_item + 0x10 (u32 item state) |
| Writes | none (it draws on the device context of the draw-item record) |
| Random | none |
| Calls | 0x430b24 UnitIconFrameRecord; 0x43a978 PanelPictureListItemDrawOnDeviceContext |
| Called by | 0x427d05 SkirineenMercenaryDialogListRowDraw; 0x447c37 BuildUnitDialogListRowDraw; 0x456cae BuildingProductionDialogDrawItem |
| Data | units.csv |
| Tests |  |

## What it does

Draws one owner-drawn unit list row: for a unit type from 1 to 24, the local colony's 32 x 32 icon of that type (0x430b24) and the given text beside it (0x43a978). Any other type draws nothing.

## How it is used

Purchase Arms (0x427d05) passes the mercenary row's list text, Build Unit's list (0x447c37) the unit type's name, and Building Production's Unit Queue (0x456cae) the unit's name with a second line giving the missing materials or the turns left.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x456c74-0x456c77
i32 unit_type = argument 2 ; 0x456c78
ptr draw_item = argument 1     # the draw-item record of the owner-drawn list ; 0x456c7b
if unit_type > 0 and unit_type < 25 (signed)     # the unit table's types 1 to 24 ; 0x456c7e-0x456c85
    ptr icon = UnitIconFrameRecord 0x430b24(sx8(i8[u32[0x47fa78] + 0]), unit_type)     # 0x47fa78 local player record, + 0 player number: the icon in the local colony's race ; 0x456c87-0x456c91
    PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, u32[draw_item + 0x10] item_state, icon, argument 3 text, 32, 32, 1)     # picture box 32 x 32; the last argument is the text format, 1: centered (DT_CENTER) ; 0x456c96-0x456ca4
end
frame pop ebx; pop ebp; ret 0xc ; 0x456ca9-0x456cab
```
