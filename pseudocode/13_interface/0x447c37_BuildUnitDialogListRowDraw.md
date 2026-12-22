# 0x447c37 BuildUnitDialogListRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447c37 |
| Name | BuildUnitDialogListRowDraw |
| Range | 0x447c37-0x447c5e 39 sha256:0a03b83a19f49e3b0b3f4cebdbe96fbc0a6daed063c79a73f9eea848c47af530 |
| System | 13 |
| File | 13_interface/0x447c37_BuildUnitDialogListRowDraw.md |
| Status | written |
| Build order | 7 |
| Tracker | 1586 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; control:u16@[ebp+8] (WM_DRAWITEM's word parameter, lower 16 bits: the control id); draw_item:ptr@[ebp+0xc] (the draw-item record) |
| Returns | none |
| Reads | 0x498540:ptr unit table, 24 bytes a unit type: + 0 name pointer (indexed); draw_item + 0x2c:u32 item data, the unit type |
| Writes | none |
| Random | none |
| Calls | 0x456c74 UnitTypeListRowDraw |
| Called by | 0x447db0 BuildUnitDialogProcedure |
| Data | units.csv; dialogs.json |
| Tests |  |

## What it does

Draws one row of the Build Unit list (control 6 of dialog 12700): the 32 x 32 icon of the row's unit type with the unit type's name beside it (0x456c74). Other controls are ignored.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x447c37-0x447c38
ptr draw_item = argument 2     # the draw-item record of WM_DRAWITEM ; 0x447c3a
if u16 argument 1 == 6     # control 6, the unit type list   ; 0x447c3d-0x447c42
    u32 unit_type = u32[draw_item + 0x2c]     # the row's item data ; 0x447c44
    UnitTypeListRowDraw 0x456c74(draw_item, unit_type, ptr[0x498540 + unit_type * 24])     # unit table + 0: the pointer to the unit type's name ; 0x447c47-0x447c55
end
frame pop ebp; ret 8                                         ; 0x447c5a-0x447c5b
```
