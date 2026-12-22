# 0x45d8e4 GlobalProductionDialogBarDrag
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d8e4 |
| Name | GlobalProductionDialogBarDrag |
| Range | 0x45d8e4-0x45d8fc 24 sha256:5301dfe0802e39f96f3b0ba5105f81b47a71ca0f57e5068b25bfee6a07a7be25 |
| System | 13 |
| File | 13_interface/0x45d8e4_GlobalProductionDialogBarDrag.md |
| Status | written |
| Build order | 1 |
| Tracker | 2029 |
| Rules | UI U3.2; UI U6.3 |
| Arguments | stdcall ret 0xc; window:ptr@[ebp+8] (a bar control, 20 to 34 of Global Production 13700); key_state:u8@[ebp+0xc] (the mouse message's wParam, low byte); mouse_position:u32@[ebp+0x10] (its lParam) |
| Returns | none |
| Reads | none |
| Writes | none (0x45d855 sets the value) |
| Random | none |
| Calls | 0x45d855 GlobalProductionDialogBarClick |
| Called by | 0x45d8fc GlobalProductionDialogBarWindowProcedure |
| Data | dialogs.json#dialogs.13700 |
| Tests |  |

## What it does

Handles a mouse move over a bar of the Global Production dialog: while the left button is held it sets the bar's value from the pointer, like a click (0x45d855).

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45d8e4-0x45d8e5
if (u8 argument 2 & 1) != 0     # MK_LBUTTON: the left button is held ; 0x45d8e7-0x45d8eb
    GlobalProductionDialogBarClick 0x45d855(argument 1, argument 3)     # bar control, mouse position ; 0x45d8ed-0x45d8f3
end
frame pop ebp; ret 0xc ; 0x45d8f8-0x45d8f9
```
