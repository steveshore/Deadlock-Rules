# 0x45d855 GlobalProductionDialogBarClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d855 |
| Name | GlobalProductionDialogBarClick |
| Range | 0x45d855-0x45d8e4 143 sha256:b6f06b330ff6a510d2eba8dbaf4d75bca460a4d13459b3d50460f251d9509649 |
| System | 13 |
| File | 13_interface/0x45d855_GlobalProductionDialogBarClick.md |
| Status | written |
| Build order | 0 |
| Tracker | 2028 |
| Rules | F37.9 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (a bar control, 20 to 34 of dialog 13700); mouse_position:u32@[ebp+0xc] (the mouse message's lParam; only its low 16 bits, the x position in the control, are read, as u16) |
| Returns | none |
| Reads | the control's user data (GetWindowLongA index -21: the bar value 0 to 100, -1 for a gray bar) and client width (GetClientRect) |
| Writes | the control's user data (SetWindowLongA index -21: the new bar value 0 to 100) |
| Random | none |
| Calls | 0x465935; 0x465989; 0x465a31; 0x465929 |
| Called by | 0x45d8e4 GlobalProductionDialogBarDrag; 0x45d8fc GlobalProductionDialogBarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Moves a Global Production bar to the mouse: value = x x 100 / (client width - 1) (signed, rounding toward zero), limited to 0 to 100, stored in the control's user data and repainted when it changed. A gray bar (user data -1) ignores the mouse.

## How it is used

Called by the bar procedure 0x45d8fc on a left button press and through 0x45d8e4 on a mouse move with the left button held; the value stays in the control and nothing reads it back (spec F37.9).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi ; 0x45d855-0x45d85c
u32 window = argument 1     # the bar control under the mouse ; 0x45d85d
i32 old_value = GetWindowLongA 0x465935(window, -21)     # GWL_USERDATA: the bar's value, -1 for a gray bar ; 0x45d860-0x45d868
if old_value != -1     # a gray bar ignores the mouse ; 0x45d86a-0x45d86d
{
    GetClientRect 0x465989(window, address of rectangle)     # rectangle: 16 bytes at local_0x1c (left, top, right, bottom); right is local_0x14 ; 0x45d86f-0x45d874
    # x position: low 16 bits of the mouse message's lParam (argument 2), zero-extended
    i32 value = (zx16(u16 argument 2) * 100) / (i32 local_0x14 - 1)     # product signed, lower 32 bits kept; signed division rounds toward zero, quotient kept; local_0x4 ; 0x45d879-0x45d889
    i32 hundred = 100     # local_0x8 ; 0x45d88c
    if hundred < value (signed), value = hundred     # chosen through a pointer to one of the two locals ; 0x45d893-0x45d8a5
    i32 zero = 0     # local_0xc ; 0x45d8a8-0x45d8aa
    if zero > value (signed), value = zero     # chosen through a pointer to one of the two locals; never taken, as x is 0 or more ; 0x45d8ad-0x45d8bf
    if old_value != value                                        ; 0x45d8c2-0x45d8c5
    {
        SetWindowLongA 0x465a31(window, -21, value)     # GWL_USERDATA: the new value, kept only in the control ; 0x45d8c7-0x45d8cd
        InvalidateRect 0x465929(window, 0, 0)     # repaint the bar ; 0x45d8d2-0x45d8d7
    }
}
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8              ; 0x45d8dc-0x45d8e1
```
