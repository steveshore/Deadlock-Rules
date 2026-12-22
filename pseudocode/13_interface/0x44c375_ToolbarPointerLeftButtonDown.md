# 0x44c375 ToolbarPointerLeftButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c375 |
| Name | ToolbarPointerLeftButtonDown |
| Range | 0x44c375-0x44c40b 150 sha256:072da0f0924df83a89d18191dd3d59bcf2078aa29b540f765d7c4c30141f7c6f |
| System | 13 |
| File | 13_interface/0x44c375_ToolbarPointerLeftButtonDown.md |
| Status | written |
| Build order | 5 |
| Tracker | 1678 |
| Rules | F37.6 |
| Arguments | stdcall ret 0xc; window:u32@[ebp+8] (the toolbar window handle, not read); message:u32@[ebp+0xc] (0x201 WM_LBUTTONDOWN, not read); point:u32@[ebp+0x10] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, toolbar client coordinates, both read unsigned) |
| Returns | none (eax is left as ToolbarLayoutAndDraw 0x44bf9e left it) |
| Reads | 0x4816d4:ptr current toolbar list (48-byte records); toolbar record +0x6 (i16 button id, 0xffff a gap), +0x8 (u16 kind: 0 ends the list, 1 gap, 2 readout, 3 button), +0xc (u16 flags: 0x8000 toggle, 0x4000 disabled, 1 pressed), +0x10 (i16 left), +0x12 (i16 top), +0x14 (i16 width), +0x16 (i16 height), +0x2c (ptr the button's routine) |
| Writes | 0x4816d8:i32 pressed button id (the id of the last non-toggle item under the point); toolbar record +0xc (u16 flags: bit 1 flipped on a toggle button, the whole value set to 1 on any other item) |
| Random | none |
| Calls | indirect@0x44c3dd; 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar's left-button-down step: every enabled, non-gap item of the current list whose rectangle holds the point (left and top edges inside, right and bottom edges outside) is pressed: a toggle button flips its pressed bit and runs its routine at once, any other item gets flags 1 and its id becomes the pressed button id 0x4816d8. The walk goes on after a hit, and the toolbar is always laid out and drawn again.

## How it is used

The toolbar window procedure 0x44c61f sends it WM_LBUTTONDOWN (0x201) while no busy bit 0x47fa90 is set; with ToolbarPointerLeftButtonUp 0x44c48b and ToolbarPointerMove 0x44c564 it makes the press-and-release behavior of F37.6. The routines run through record +0x2c (indirect call; Toggle Units/Stockpiles 0x435a36, Pause Battle 0x45306a): 0x435a36 draws only what its map redraw 0x425168 draws (0x435a40), and 0x45306a draws nothing; this routine itself draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44c375-0x44c37a
u32 point = argument 3     # lParam of WM_LBUTTONDOWN            ; 0x44c37b
i32 x = zx16(trunc16(point))     # lower 16 bits: x in toolbar client coordinates ; 0x44c37e
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits: y; the shift is unsigned ; 0x44c381-0x44c38b
ptr record = u32[0x4816d4] current_toolbar_list     # 48-byte records ; 0x44c38e
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c394 enters at this test; kind 0 ends the list ; 0x44c394, 0x44c3f4-0x44c3fd
    if (sx16(i16[record + 0xc]) & 0x4000) == 0     # flag 0x4000: disabled ; 0x44c396-0x44c39d
        if u16[record + 0x6] != 0xffff     # button id -1 is a gap ; 0x44c39f-0x44c3a4
            if x >= sx16(i16[record + 0x10]) and y >= sx16(i16[record + 0x12]) and x < sx16(i16[record + 0x10]) + sx16(i16[record + 0x14]) and y < sx16(i16[record + 0x12]) + sx16(i16[record + 0x16])     # all signed: left and top edges inside, right and bottom edges outside ; 0x44c3a6-0x44c3d0
                if (u8[record + 0xd] & 0x80) != 0     # flag 0x8000: a toggle button ; 0x44c3d2-0x44c3d6
                    u16[record + 0xc] = u16[record + 0xc] ^ 1     # pressed bit flipped ; 0x44c3d8
                    call through u32[record + 0x2c]()     # the button's routine, no arguments: a toggle acts when pressed ; 0x44c3dd-0x44c3e0
                else
                    u16[record + 0xc] = 1     # the whole flags 16-bit value becomes 1: pressed ; 0x44c3e2
                    u32[0x4816d8] pressed_button_id = sx16(i16[record + 0x6])     # a later item under the point overwrites it ; 0x44c3e8-0x44c3ec
                end
            end
        end
    end
    record = record + 0x30     # the walk goes on after a hit: every item under the point is handled ; 0x44c3f1
end
ToolbarLayoutAndDraw 0x44bf9e()     # always, hit or not          ; 0x44c3ff
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x44c404-0x44c408
```
