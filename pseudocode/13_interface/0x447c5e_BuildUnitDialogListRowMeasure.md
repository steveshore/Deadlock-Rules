# 0x447c5e BuildUnitDialogListRowMeasure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447c5e |
| Name | BuildUnitDialogListRowMeasure |
| Range | 0x447c5e-0x447c7c 30 sha256:77afd6c4559c7efaa61fd1bd3ee2f00314f3164bb847cbb3f2ccb3fef75e6008 |
| System | 13 |
| File | 13_interface/0x447c5e_BuildUnitDialogListRowMeasure.md |
| Status | written |
| Build order | 0 |
| Tracker | 1587 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; control:u32@[ebp+8] (WM_MEASUREITEM's word parameter: the control id); measure_item:ptr@[ebp+0xc] (the measure-item record) |
| Returns | none |
| Reads | none |
| Writes | measure_item + 0xc:u32 row width (32); measure_item + 0x10:u32 row height (32) |
| Random | none |
| Calls | none |
| Called by | 0x427f24 SkirineenMercenaryDialogProcedure; 0x447db0 BuildUnitDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Sets the rows of the unit type list (control 6 of dialog 12700) to 32 by 32 pixels; other controls are left as they are.

## How it is used

Serves both uses of the Build Unit dialog: the unit queue (0x447db0) and the black market's Purchase Arms (0x427f24).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x447c5e-0x447c5f
if argument 1 == 6     # control 6, the unit type list (all 32 bits compared) ; 0x447c61-0x447c65
    ptr measure_item = argument 2     # the measure-item record of WM_MEASUREITEM ; 0x447c67
    u32[measure_item + 0xc] = 32     # row width in pixels   ; 0x447c6a
    u32[measure_item + 0x10] = 32     # row height in pixels ; 0x447c71
end
frame pop ebp; ret 8                                         ; 0x447c78-0x447c79
```
