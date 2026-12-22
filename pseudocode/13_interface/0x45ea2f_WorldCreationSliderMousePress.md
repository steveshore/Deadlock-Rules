# 0x45ea2f WorldCreationSliderMousePress
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ea2f |
| Name | WorldCreationSliderMousePress |
| Range | 0x45ea2f-0x45ea7d 78 sha256:f66470ef81408f0d0d8fc71ad407bc7e09a7c921f733939377eaa20c9ebe8c68 |
| System | 13 |
| File | 13_interface/0x45ea2f_WorldCreationSliderMousePress.md |
| Status | written |
| Build order | 1 |
| Tracker | 2055 |
| Rules | UI U6.1; F18.1 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the slider control pressed); mouse_position:u32@[ebp+0xc] (the WM_LBUTTONDOWN lParam, passed on; its low 16 bits are the x position in the control) |
| Returns | none |
| Reads | 0x4af460:u16 slider value (rows 3 to 7 of the 14-byte rows from 0x4af45c, row = control id - 16) |
| Writes | 0x4af462:u16 slider value at button down (rows 3 to 7) |
| Random | none |
| Calls | 0x465935; 0x45e724 WorldCreationSliderMove |
| Called by | 0x45ea7d WorldCreationSliderWindowProcedure |
| Data | setup.json#tables.world_creation_sliders |
| Tests |  |

## What it does

Handles a left-button press on a World Creation slider: when the slider is one of the five terrain rows (control id 19 to 23), it first copies the current value of all five terrain rows into their value-at-button-down field, so a drag rescales the other rows from the proportions at the press; then it sets the pressed slider from the mouse position through WorldCreationSliderMove 0x45e724.

## How it is used

Called by the slider window procedure 0x45ea7d for WM_LBUTTONDOWN (0x201, at 0x45eaa2); its pair 0x45ea17 handles WM_MOUSEMOVE with the left button held.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45ea2f-0x45ea32
# Slider rows: 0x4af45c + 14 x row (+4 value 0x4af460, +6 value at button down 0x4af462); rows 3 to 7 are the terrain sliders Oceans, Plains, Forests, Marshes, Mountains
u32 window = argument 1     # the slider control pressed      ; 0x45ea33
i32 row = GetWindowLongA 0x465935(window, -12) - 16     # GWL_ID: control ids 16 to 23 are rows 0 to 7 ; 0x45ea36-0x45ea3e
if row >= 3 (signed)     # a terrain slider ; 0x45ea41-0x45ea44
{
    i32 terrain_row = 3                                      ; 0x45ea46
    while terrain_row <= 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45ea6a-0x45ea6d
    {
        u16[0x4af462 + terrain_row * 14] = u16[0x4af460 + terrain_row * 14]     # value at button down = value, all five terrain rows ; 0x45ea4b-0x45ea61
        terrain_row = terrain_row + 1                        ; 0x45ea69
    }
}
WorldCreationSliderMove 0x45e724(window, argument 2)     # argument 2: the mouse message's lParam (x position in its low 16 bits) ; 0x45ea6f-0x45ea73
frame pop ebx; pop ebp; ret 8                                ; 0x45ea78-0x45ea7a
```
