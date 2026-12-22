# 0x44c564 ToolbarPointerMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c564 |
| Name | ToolbarPointerMove |
| Range | 0x44c564-0x44c61f 187 sha256:efbd22fc73f9a4d9e4557f21da86ee9027b284177ce608d548e6d1d610eb5ab2 |
| System | 13 |
| File | 13_interface/0x44c564_ToolbarPointerMove.md |
| Status | written |
| Build order | 5 |
| Tracker | 1681 |
| Rules | F37.6 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the toolbar window handle, not read); point:u32@[ebp+0xc] (the WM_MOUSEMOVE lParam: x in the lower 16 bits, y in the upper 16 bits, toolbar client coordinates, both read unsigned) |
| Returns | none |
| Reads | 0x4816d4:ptr current toolbar list (48-byte records); 0x4816d8:i32 pressed button id; toolbar record +0x6 (i16 button id, 0xffff a gap), +0x8 (u16 kind: 0 ends the list, 1 gap, 2 readout, 3 button), +0xc (u16 flags: 0x8000 toggle, 0x4000 disabled, 1 pressed), +0x10 (i16 left), +0x12 (i16 top), +0x14 (i16 width), +0x16 (i16 height) |
| Writes | toolbar record +0xc (u16 flags: set to 1 on an item under the pointer with the pressed id, to 0 on a non-toggle item not under the pointer) |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar's pointer-move step: an enabled, non-gap item under the pointer whose id equals the pressed button id 0x4816d8 is shown pressed (flags 1), and every other enabled non-toggle item (a gap, or not under the pointer) that is flagged is shown released (flags 0); the toolbar is drawn again only when a flag changed. It does not look at which mouse buttons are held.

## How it is used

The toolbar window procedure 0x44c61f sends it WM_MOUSEMOVE (0x200) while no busy bit 0x47fa90 is set; between ToolbarPointerLeftButtonDown 0x44c375 and ToolbarPointerLeftButtonUp 0x44c48b it shows the held button pressed only while the pointer is over it (UI U2.3).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44c564-0x44c569
u32 point = argument 2     # lParam of WM_MOUSEMOVE; wParam (which buttons are held) is not passed ; 0x44c56a
i32 x = zx16(trunc16(point))     # lower 16 bits: x in toolbar client coordinates ; 0x44c56d
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits: y; the shift is unsigned ; 0x44c570-0x44c57a
u32 redraw_needed = 0                                            ; 0x44c57d
ptr record = u32[0x4816d4] current_toolbar_list     # 48-byte records ; 0x44c57f
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c584 enters at this test; kind 0 ends the list ; 0x44c584, 0x44c600-0x44c609
    if (sx16(i16[record + 0xc]) & 0x4000) == 0     # flag 0x4000: disabled items are left as they are ; 0x44c586-0x44c58d
        if u16[record + 0x6] != 0xffff and x >= sx16(i16[record + 0x10]) and y >= sx16(i16[record + 0x12]) and x < sx16(i16[record + 0x10]) + sx16(i16[record + 0x14]) and y < sx16(i16[record + 0x12]) + sx16(i16[record + 0x16])     # not a gap and under the pointer (all signed: left and top edges inside, right and bottom edges outside) ; 0x44c58f-0x44c5c0
            if sx16(i16[record + 0x6]) == u32[0x4816d8] pressed_button_id and u16[record + 0xc] != 1     # same id as the button pressed ; 0x44c5c2-0x44c5d3
                u16[record + 0xc] = 1     # shown pressed again ; 0x44c5d5
                redraw_needed = 1                                ; 0x44c5db-0x44c5e0
            end
        else
            if (sx16(i16[record + 0xc]) & 0xc000) == 0 and u16[record + 0xc] != 0     # a gap or not under the pointer: not a toggle, still pressed ; 0x44c5e2-0x44c5f0
                u16[record + 0xc] = 0     # shown released ; 0x44c5f2
                redraw_needed = 1                                ; 0x44c5f8
            end
        end
    end
    record = record + 0x30                                       ; 0x44c5fd
end
if redraw_needed != 0                                            ; 0x44c60f-0x44c611
    ToolbarLayoutAndDraw 0x44bf9e()                              ; 0x44c613
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x44c618-0x44c61c
```
