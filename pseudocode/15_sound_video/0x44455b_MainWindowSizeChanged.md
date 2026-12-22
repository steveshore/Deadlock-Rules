# 0x44455b MainWindowSizeChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44455b |
| Name | MainWindowSizeChanged |
| Range | 0x44455b-0x444592 55 sha256:c05c6055ea22b2248abaeacc22035574ab71208b683765029ccd7d871bc4758e |
| System | 15 |
| File | 15_sound_video/0x44455b_MainWindowSizeChanged.md |
| Status | written |
| Build order | 3 |
| Tracker | 1471 |
| Rules | UI U11 |
| Arguments | stdcall ret 0xc; window:ptr@[ebp+8] (not read); size_type:u32@[ebp+0xc] (WM_SIZE wParam; 1 SIZE_MINIMIZED); size:u32@[ebp+0x10] (WM_SIZE lParam: width in the low 16 bits, height in the high 16 bits) |
| Returns | none |
| Reads | none |
| Writes | 0x48005c:u32 main window minimized (1 when size_type is 1, else 0); 0x4dd900:u32 main window client width; 0x4dd904:u32 main window client height |
| Random | none |
| Calls | 0x4444a4 MainWindowPaletteRealizeAndRedraw |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles WM_SIZE of the main window: sets the minimized flag 0x48005c to 1 when the size type is 1 (minimized), else 0, keeps the new client width and height (low and high 16 bits of lParam, unsigned) in 0x4dd900 and 0x4dd904, and redoes the palette and redraws (0x4444a4).

## How it is used

The WM_SIZE (5) case of the main window procedure 0x445199 (at 0x445283), which then returns 0; UI .101182, UI-GAP-01.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44455b-0x44455c
u32 size_word = argument 3     # lParam: width in the low 16 bits, height in the high 16 bits ; 0x44455e
u32 minimized = (argument 2 == 1) ? 1 : 0     # wParam 1: SIZE_MINIMIZED ; 0x444561-0x444568
u32[0x48005c] = minimized     # 0x48005c main window minimized ; 0x44456b
u32[0x4dd900] = zx16(trunc16(size_word))     # 0x4dd900 client area width ; 0x444571-0x444574
u32[0x4dd904] = zx16(trunc16(size_word >> 16))     # 0x4dd904 client area height ; 0x44457a-0x444584
MainWindowPaletteRealizeAndRedraw()     # 0x4444a4               ; 0x444589
frame pop ebp; ret 0xc                                           ; 0x44458e-0x44458f
```
