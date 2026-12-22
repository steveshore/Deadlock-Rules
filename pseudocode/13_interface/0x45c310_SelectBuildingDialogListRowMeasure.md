# 0x45c310 SelectBuildingDialogListRowMeasure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c310 |
| Name | SelectBuildingDialogListRowMeasure |
| Range | 0x45c310-0x45c32e 30 sha256:882b5e0192ca6fe12f546d726bfbcfe8079a6049959516344faa8c3471ab1ab3 |
| System | 13 |
| File | 13_interface/0x45c310_SelectBuildingDialogListRowMeasure.md |
| Status | written |
| Build order | 0 |
| Tracker | 1998 |
| Rules |  |
| Arguments | stdcall ret 8; control:u32@[ebp+8] (the control id); measure_item:ptr@[ebp+0xc] (the measure-item record) |
| Returns | none |
| Reads | none |
| Writes | measure_item + 0xc (u32 item width, 100); measure_item + 0x10 (u32 item height, 60) |
| Random | none |
| Calls | none |
| Called by | 0x45c497 SelectBuildingDialogProcedure |
| Data | dialogs.json#dialogs.12800 |
| Tests |  |

## What it does

Answers WM_MEASUREITEM of the Select Building dialog: for control 6, the building list, it sets the row size to 100 x 60 pixels; other controls are left as they are.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45c310-0x45c311
if argument 1 == 6     # control 6, the building list ; 0x45c313-0x45c317
    ptr measure_item = argument 2     # the measure-item record ; 0x45c319
    u32[measure_item + 0xc] = 100     # row width in pixels ; 0x45c31c
    u32[measure_item + 0x10] = 60     # row height in pixels ; 0x45c323
end
frame pop ebp; ret 8 ; 0x45c32a-0x45c32b
```
