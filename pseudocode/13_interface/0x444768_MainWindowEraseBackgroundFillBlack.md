# 0x444768 MainWindowEraseBackgroundFillBlack
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444768 |
| Name | MainWindowEraseBackgroundFillBlack |
| Range | 0x444768-0x4447b3 75 sha256:7ee06dc3cef6b44630dcd258d9508f9b9ca7fbcbcd29f48ff88c7ef13d4ee2e4 |
| System | 13 |
| File | 13_interface/0x444768_MainWindowEraseBackgroundFillBlack.md |
| Status | written |
| Build order | 0 |
| Tracker | 1473 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the main window); device_context:u32@[ebp+0xc] (to paint on) |
| Returns | none (eax holds SelectObject's result, not read) |
| Reads | the window rectangle at [ebp-0x10]: right at [ebp-8], bottom at [ebp-4] |
| Writes | the window rectangle at [ebp-0x10] (through GetWindowRect) |
| Random | none |
| Calls | 0x465a91; 0x465b3f; 0x465b0f; 0x465b27 |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's erase background message: fills the device context with the stock black brush from (0, 0), with the window's right and bottom screen edges as width and height, then puts the old brush back.

## How it is used

The window procedure returns 1 after it.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi     # 0x10 bytes of locals: the window rectangle left, top, right, bottom ; 0x444768-0x44476f
u32 device_context = argument 2                              ; 0x444770
GetWindowRect 0x465a91(argument 1, address of local_0x10)     # the window rectangle in screen coordinates ; 0x444773-0x44477a
u32 black_brush = GetStockObject 0x465b3f(4)     # 4 = the stock black brush ; 0x44477f-0x444781
u32 old_brush = SelectObject 0x465b0f(device_context, black_brush) ; 0x444786-0x44478d
PatBlt 0x465b27(device_context, 0, 0, i32 local_0x8, i32 local_0x4, 0xf00021)     # width = the window's right edge on the screen, height = its bottom edge (not its width and height); 0xf00021 = copy the brush pattern ; 0x44478f-0x44479f
SelectObject 0x465b0f(device_context, old_brush)             ; 0x4447a4-0x4447a6
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8         ; 0x4447ab-0x4447b0
```
