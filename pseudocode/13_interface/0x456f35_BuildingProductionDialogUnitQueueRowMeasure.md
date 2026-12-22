# 0x456f35 BuildingProductionDialogUnitQueueRowMeasure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456f35 |
| Name | BuildingProductionDialogUnitQueueRowMeasure |
| Range | 0x456f35-0x456f53 30 sha256:77afd6c4559c7efaa61fd1bd3ee2f00314f3164bb847cbb3f2ccb3fef75e6008 |
| System | 13 |
| File | 13_interface/0x456f35_BuildingProductionDialogUnitQueueRowMeasure.md |
| Status | written |
| Build order | 0 |
| Tracker | 1921 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; control:u32@[ebp+8] (control id, the whole wParam of WM_MEASUREITEM); measure_item:ptr@[ebp+0xc] (the measure-item record) |
| Returns | none (eax is left as the last step left it) |
| Reads | none |
| Writes | measure_item + 0xc (u32 item width, 32), + 0x10 (u32 item height, 32) |
| Random | none |
| Calls | none |
| Called by | 0x457aaa BuildingProductionDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

The WM_MEASUREITEM step of Building Production (12500 and 12600): for control 6, the Unit Queue list, it sets the item width and height to 32. Any other control is left alone.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x456f35-0x456f36
if argument 1 == 6     # control 6, the Unit Queue list; the whole wParam is compared ; 0x456f38-0x456f3c
    ptr measure_item = argument 2     # the measure-item record of WM_MEASUREITEM ; 0x456f3e
    u32[measure_item + 0xc] = 32     # item width ; 0x456f41
    u32[measure_item + 0x10] = 32     # item height ; 0x456f48
end
frame pop ebp; ret 8 ; 0x456f4f-0x456f50
```
