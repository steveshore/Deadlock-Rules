# 0x458d43 StatisticsDialogListRowMeasure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458d43 |
| Name | StatisticsDialogListRowMeasure |
| Range | 0x458d43-0x458d61 30 sha256:3a625c160c972cad6ad8597fdd29ad80939a5154272ac0e79790776cc1a1be31 |
| System | 13 |
| File | 13_interface/0x458d43_StatisticsDialogListRowMeasure.md |
| Status | written |
| Build order | 0 |
| Tracker | 1942 |
| Rules | UI U7 |
| Arguments | stdcall ret 8; control:u32@[ebp+8] (the wParam of WM_MEASUREITEM: the control id); measure_item:ptr@[ebp+0xc] (Windows measure-item record) |
| Returns | none |
| Reads | none |
| Writes | measure-item record + 0xc u32 item width, + 0x10 u32 item height (40 each, only for control 6) |
| Random | none |
| Calls | none |
| Called by | 0x458d61 StatisticsDialogProcedure |
| Data | dialogs.json#dialogs.13400 |
| Tests |  |

## What it does

The WM_MEASUREITEM step of Statistics (13400): for control 6, the list, it sets the item width and height to 40; for any other control it does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x458d43-0x458d44
if argument 1 == 6     # control 6, the list; the whole 32-bit wParam is compared ; 0x458d46-0x458d4a
    ptr measure_item = argument 2     # Windows measure-item record ; 0x458d4c
    u32[measure_item + 0xc] item_width = 40                      ; 0x458d4f
    u32[measure_item + 0x10] item_height = 40     # the row height in pixels ; 0x458d56
end
frame pop ebp; ret 8                                             ; 0x458d5d-0x458d5e
```
