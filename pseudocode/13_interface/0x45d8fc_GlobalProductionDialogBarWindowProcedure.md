# 0x45d8fc GlobalProductionDialogBarWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d8fc |
| Name | GlobalProductionDialogBarWindowProcedure |
| Range | 0x45d8fc-0x45d955 89 sha256:8258d2d1b768aa86a9fe8c2fc613d3b2a077c06b92d58f3b69039a09b9b908fe |
| System | 13 |
| File | 13_interface/0x45d8fc_GlobalProductionDialogBarWindowProcedure.md |
| Status | written |
| Build order | 4 |
| Tracker | 2030 |
| Rules | F37.9; UI U3 |
| Arguments | stdcall ret 0x10; window:u32@[ebp+8] (a bar control, 20 to 34 of Global Production 13700); message:u32@[ebp+0xc]; key_state:u32@[ebp+0x10] (wParam); mouse_position:u32@[ebp+0x14] (lParam) |
| Returns | i32@eax 0 after WM_PAINT; 1 after WM_MOUSEMOVE and WM_LBUTTONDOWN; else the result of DefWindowProcA |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x45d855 GlobalProductionDialogBarClick; 0x45d8e4 GlobalProductionDialogBarDrag; 0x45d7d8 GlobalProductionDialogBarPaint; 0x4659cb |
| Called by | ptr in 0x45d955; export @GlobBarProc$qpvuiuil |
| Data | none |
| Tests |  |

## What it does

Window procedure of the Global Production bars (dialog 13700, spec F37.9, UI U3): WM_PAINT (0xf) goes to the paint routine 0x45d7d8 and returns 0, WM_MOUSEMOVE (0x200) to 0x45d8e4 and WM_LBUTTONDOWN (0x201) to 0x45d855, both returning 1; every other message goes to DefWindowProcA, never to the button's own procedure.

## How it is used

Put on bar controls 20 to 34 by the dialog's initialization 0x45d955 with SetWindowLongA (index -4) and exported as @GlobBarProc; the dialog never opens in play (command 351 is never sent, UI .29026). Its twin is the World Creation slider procedure 0x45ea7d.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x45d8fc-0x45d900
u32 mouse_position = argument 4     # lParam                  ; 0x45d901
u32 key_state = argument 3     # wParam                        ; 0x45d904
u32 message = argument 2                                     ; 0x45d907
u32 window = argument 1     # a bar control, 20 to 34 of Global Production 13700 ; 0x45d90a
# the message is tested by subtracting 0xf, 0x1f1 and 1 in turn from a copy
if message == 0xf     # WM_PAINT                                ; 0x45d90d-0x45d912
    GlobalProductionDialogBarPaint 0x45d7d8(window)          ; 0x45d93c-0x45d93d
    return 0                                                 ; 0x45d942-0x45d944
else if message == 0x200     # WM_MOUSEMOVE                     ; 0x45d914-0x45d91a
    GlobalProductionDialogBarDrag 0x45d8e4(window, key_state, mouse_position) ; 0x45d92d-0x45d930
    return 1                                                 ; 0x45d935-0x45d93a
else if message == 0x201     # WM_LBUTTONDOWN                   ; 0x45d91c-0x45d91d
    GlobalProductionDialogBarClick 0x45d855(window, mouse_position) ; 0x45d91f-0x45d921
    return 1                                                 ; 0x45d926-0x45d92b
else
    return DefWindowProcA 0x4659cb(window, message, key_state, mouse_position)     # every other message; never the button's own procedure ; 0x45d946-0x45d94a
end
frame pop esi; pop ebx; pop ebp; ret 0x10                    ; 0x45d94f-0x45d952
```
