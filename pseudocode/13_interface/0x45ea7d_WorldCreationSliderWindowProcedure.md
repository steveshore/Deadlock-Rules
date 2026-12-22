# 0x45ea7d WorldCreationSliderWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ea7d |
| Name | WorldCreationSliderWindowProcedure |
| Range | 0x45ea7d-0x45ead6 89 sha256:2a4317eda853f92cc51667e24502c68c18a7a39ad8d6f792695ab957124069f0 |
| System | 13 |
| File | 13_interface/0x45ea7d_WorldCreationSliderWindowProcedure.md |
| Status | written |
| Build order | 4 |
| Tracker | 2056 |
| Rules | UI U6.1; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (a slider control, 16 to 23 of World Creation 9750); message:u32@[ebp+0xc]; key_state:u32@[ebp+0x10] (wParam); mouse_position:u32@[ebp+0x14] (lParam) |
| Returns | i32@eax 0 after WM_PAINT; 1 after WM_MOUSEMOVE and WM_LBUTTONDOWN; else the result of DefWindowProcA |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x45ea2f WorldCreationSliderMousePress; 0x45ea17 WorldCreationSliderMouseDrag; 0x45e926 WorldCreationSliderPaint; 0x4659cb |
| Called by | ptr in 0x45ead6; export @SliderBarProc$qpvuiuil |
| Data | dialogs.json#dialogs.9750 |
| Tests |  |

## What it does

Window procedure of the World Creation sliders: it paints the slider, sets it on a left-button press and on a move with the button held, and leaves every other message to Windows.

## How it is used

The initialization 0x45ead6 gives it to controls 16 to 23 in place of their own procedure.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x45ea7d-0x45ea81
u32 mouse_position = argument 4     # lParam ; 0x45ea82
u32 key_state = argument 3     # wParam ; 0x45ea85
u32 message = argument 2 ; 0x45ea88
ptr window = argument 1     # a slider control, 16 to 23 of World Creation 9750 ; 0x45ea8b
# the message is tested by subtracting 0xf, 0x1f1 and 1 in turn from a copy
if message == 0xf     # WM_PAINT ; 0x45ea8e-0x45ea93
    WorldCreationSliderPaint 0x45e926(window) ; 0x45eabd-0x45eabe
    return 0     # jumps to the frame exit ; 0x45eac3-0x45eac5
else if message == 0x200     # WM_MOUSEMOVE ; 0x45ea95-0x45ea9b
    WorldCreationSliderMouseDrag 0x45ea17(window, key_state, mouse_position) ; 0x45eaae-0x45eab1
    return 1     # jumps to the frame exit ; 0x45eab6-0x45eabb
else if message == 0x201     # WM_LBUTTONDOWN ; 0x45ea9d-0x45ea9e
    WorldCreationSliderMousePress 0x45ea2f(window, mouse_position) ; 0x45eaa0-0x45eaa2
    return 1     # jumps to the frame exit ; 0x45eaa7-0x45eaac
else
    return DefWindowProcA 0x4659cb(window, message, key_state, mouse_position)     # every other message; never the control's own first procedure ; 0x45eac7-0x45eacb
end
frame pop esi; pop ebx; pop ebp; ret 0x10 ; 0x45ead0-0x45ead3
```
