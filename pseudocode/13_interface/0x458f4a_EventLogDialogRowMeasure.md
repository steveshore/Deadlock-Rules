# 0x458f4a EventLogDialogRowMeasure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458f4a |
| Name | EventLogDialogRowMeasure |
| Range | 0x458f4a-0x458f68 30 sha256:77afd6c4559c7efaa61fd1bd3ee2f00314f3164bb847cbb3f2ccb3fef75e6008 |
| System | 13 |
| File | 13_interface/0x458f4a_EventLogDialogRowMeasure.md |
| Status | written |
| Build order | 0 |
| Tracker | 1947 |
| Rules | UI U7.1 |
| Arguments | stdcall ret 8; control:u32@[ebp+8] (the wParam of WM_MEASUREITEM: the control id); measure_item:ptr@[ebp+0xc] (Windows measure-item record) |
| Returns | none |
| Reads | none |
| Writes | measure-item record + 0xc u32 item width, + 0x10 u32 item height (32 each, only for control 6) |
| Random | none |
| Calls | none |
| Called by | 0x458f68 EventLogDialogProcedure |
| Data | dialogs.json#dialogs.10100 |
| Tests |  |

## What it does

The WM_MEASUREITEM step of the Event Log (10100): for control 6, the list, it sets the item width and height to 32; for any other control it does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x458f4a-0x458f4b
if argument 1 == 6     # control 6, the list; the whole 32-bit wParam is compared ; 0x458f4d-0x458f51
    ptr measure_item = argument 2     # Windows measure-item record ; 0x458f53
    u32[measure_item + 0xc] item_width = 32                      ; 0x458f56
    u32[measure_item + 0x10] item_height = 32     # the row height in pixels ; 0x458f5d
end
frame pop ebp; ret 8                                             ; 0x458f64-0x458f65
```
