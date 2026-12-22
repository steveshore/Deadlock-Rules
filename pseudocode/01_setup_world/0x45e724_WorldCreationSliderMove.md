# 0x45e724 WorldCreationSliderMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e724 |
| Name | WorldCreationSliderMove |
| Range | 0x45e724-0x45e926 514 sha256:0f03be0cfbff200d2884491fe509c92b8cc66aa020ad2c92780cb21f2f7362f7 |
| System | 1 |
| File | 01_setup_world/0x45e724_WorldCreationSliderMove.md |
| Status | written |
| Build order | 0 |
| Tracker | 2052 |
| Rules | F18.1 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the slider control); mouse_position:u32@[ebp+0xc] (the mouse message's lParam; only its low 16 bits, the x position in the control, are read, as u16) |
| Returns | none |
| Reads | 0x4af45c:i16 slider minimum (8 rows of 14 bytes, row = control id - 16); 0x4af45e:i16 slider maximum; 0x4af460:i16 slider value; 0x4af462:i16 slider value at button down; 0x4af466:u32 slider control window; 0x4af4c2:i16 Mountains value (row 7 +4) |
| Writes | 0x4af460:i16 slider value (the moved row, and the terrain rows it rescales); 0x4af4c2:i16 Mountains value (row 7 +4) |
| Random | none |
| Calls | 0x465935; 0x465989; 0x465929 |
| Called by | 0x45ea17 WorldCreationSliderMouseDrag; 0x45ea2f WorldCreationSliderMousePress |
| Data | setup.json#tables.world_creation_sliders |
| Tests |  |

## What it does

Sets one World Creation slider from the mouse position: value = x × span ÷ (client width - 1) + minimum (product low 32 bits, division rounds toward zero), limited to the row's minimum and maximum (Oceans spans 0 to 100 but stops at 75). For Width, Height and Territory Size only that value changes; for the five terrain rows (Oceans to Mountains, total 100) the moved row is limited to what the rows above leave, the rows below it (all other terrain rows when Mountains moves) are set from their values at button down in proportion to fill the rest (each rounded toward zero), and Mountains gets what the rounding leaves.

## How it is used

Called by the two mouse handlers that the slider class procedure 0x45ea7d runs: 0x45ea17 on a mouse move with the left button down and 0x45ea2f on a left button press (it first copies the terrain rows' values to their button-down field), so the proportions of a drag are those at the press.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx; push esi; push edi ; 0x45e724-0x45e72c
# Slider rows: 0x4af45c + 14 x row: +0 i16 minimum, +2 i16 maximum, +4 i16 value (0x4af460), +6 i16 value at button down (0x4af462), +0xa u32 control window (0x4af466)
# Rows: 0 Width, 1 Height, 2 Territory Size, 3 Oceans, 4 Plains, 5 Forests, 6 Marshes, 7 Mountains
u32 window = argument 1     # the slider control under the mouse ; 0x45e72d
i32 row = GetWindowLongA 0x465935(window, -12) - 16     # GWL_ID: control ids 16 to 23 are rows 0 to 7 ; 0x45e730-0x45e73a
if row == 3     # Oceans: the track stands for 0 to 100, though the row's maximum is 75 ; 0x45e73d-0x45e740
{
    i32 span = 100                                           ; 0x45e742-0x45e747
}
else
{
    span = sx16(i16[0x4af45e + row * 14]) - sx16(i16[0x4af45c + row * 14])     # maximum - minimum ; 0x45e749-0x45e767
}
GetClientRect 0x465989(window, address of rectangle)     # rectangle: 16 bytes at local_0x24 (left, top, right, bottom); right is local_0x1c ; 0x45e769-0x45e76e
# x position: low 16 bits of the mouse message's lParam (argument 2), zero-extended
i32 new_value = (zx16(u16 argument 2) * span) / (i32 local_0x1c - 1)     # product signed, lower 32 bits kept (the upper half is overwritten and the low half sign-extended by cdq); signed division rounds toward zero, quotient kept ; 0x45e773-0x45e780
new_value = new_value + sx16(i16[0x4af45c + row * 14])     # + minimum; local_0x4 ; 0x45e782-0x45e793
i32 minimum = sx16(i16[0x4af45c + row * 14])     # local_0x8 ; 0x45e796-0x45e7a5
if minimum > new_value (signed), new_value = minimum     # chosen through a pointer to one of the two locals ; 0x45e7a8-0x45e7ba
i32 maximum = sx16(i16[0x4af45e + row * 14])     # local_0xc ; 0x45e7bd-0x45e7cc
if maximum < new_value (signed), new_value = maximum     # chosen through a pointer to one of the two locals ; 0x45e7cf-0x45e7e1
if sx16(i16[0x4af460 + row * 14]) == new_value, return     # no change ; 0x45e7e4-0x45e7f6
if row < 3 (signed)     # Width, Height, Territory Size: no total to keep ; 0x45e7fc-0x45e7ff
{
    u16[0x4af460 + row * 14] = trunc16(new_value)            ; 0x45e900-0x45e90b
    InvalidateRect 0x465929(window, 0, 0)                    ; 0x45e913-0x45e918
}
else
{
    i32 remaining = 100     # local_0x10: what the current values leave for the rows from the moved one down ; 0x45e805
    i32 old_remaining = 100     # what the values at button down left for the rows below the moved one ; 0x45e80c
    if row == 7     # Mountains rescales every other terrain row ; 0x45e811-0x45e814
    {
        i32 first_rescaled = 3                               ; 0x45e816-0x45e81b
    }
    else
    {
        first_rescaled = row                                 ; 0x45e81d
    }
    i32 other = 3                                            ; 0x45e81f
    while other <= 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45e890-0x45e894
    {
        if first_rescaled > other (signed)     # a row above the moved one: kept ; 0x45e824-0x45e826
        {
            remaining = remaining - sx16(i16[0x4af460 + other * 14])     # its value ; 0x45e828-0x45e837
            old_remaining = old_remaining - sx16(i16[0x4af462 + other * 14])     # its value at button down ; 0x45e83a-0x45e84b
        }
        else if row == other     # the moved row ; 0x45e84d-0x45e84f
        {
            if remaining < new_value (signed), new_value = remaining     # chosen through a pointer to one of the two locals ; 0x45e851-0x45e863
            u16[0x4af460 + row * 14] = trunc16(new_value)    ; 0x45e866-0x45e871
            remaining = remaining - new_value                ; 0x45e879-0x45e87c
            old_remaining = old_remaining - sx16(i16[0x4af462 + other * 14])     # the moved row's value at button down ; 0x45e87f-0x45e88e
        }
        other = other + 1                                    ; 0x45e890
    }
    i32 left_over = remaining     # local_0x14 ; 0x45e896-0x45e899
    other = first_rescaled                                   ; 0x45e89c
    if other <= 7 (signed)                                   ; 0x45e89e-0x45e8a1
    {
        while other <= 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45e8ee-0x45e8f1
        {
            if row != other                                  ; 0x45e8a3-0x45e8a5
            {
                if old_remaining != 0                        ; 0x45e8a7-0x45e8a9
                {
                    i32 share = (sx16(i16[0x4af462 + other * 14]) * remaining) / old_remaining     # its value at button down, in proportion; product signed, lower 32 bits kept (cdq after imul); signed division rounds toward zero, quotient kept ; 0x45e8ab-0x45e8c0
                }
                else
                {
                    share = 0                                ; 0x45e8c2
                }
                u16[0x4af460 + other * 14] = trunc16(share)  ; 0x45e8c4-0x45e8cb
                left_over = left_over - share                ; 0x45e8d3
            }
            InvalidateRect 0x465929(u32[0x4af466 + other * 14], 0, 0)     # every row from first_rescaled down, the moved one too ; 0x45e8d6-0x45e8e8
            other = other + 1                                ; 0x45e8ed
        }
    }
    u16[0x4af4c2] = trunc16(u16[0x4af4c2] + trunc16(left_over))     # Mountains value (row 7 +4) takes what the rounding left, also when Mountains is the moved row ; 0x45e8f3-0x45e8fe
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45e91d-0x45e923
```
