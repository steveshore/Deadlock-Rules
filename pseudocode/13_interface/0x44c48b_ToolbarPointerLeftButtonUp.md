# 0x44c48b ToolbarPointerLeftButtonUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c48b |
| Name | ToolbarPointerLeftButtonUp |
| Range | 0x44c48b-0x44c564 217 sha256:c395305e3c5511cd43e002211f0d0ad25c6b16f0002c2a76bae776b808f93046 |
| System | 13 |
| File | 13_interface/0x44c48b_ToolbarPointerLeftButtonUp.md |
| Status | written |
| Build order | 5 |
| Tracker | 1680 |
| Rules | F37.6 |
| Arguments | stdcall ret 0xc; window:u32@[ebp+8] (the toolbar window handle, not read); message:u32@[ebp+0xc] (0x202 WM_LBUTTONUP, not read); point:u32@[ebp+0x10] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, toolbar client coordinates, both read unsigned) |
| Returns | none |
| Reads | 0x4816d4:ptr current toolbar list (48-byte records); 0x4816d8:i32 pressed button id; toolbar record +0x6 (i16 button id, 0xffff a gap), +0x8 (u16 kind: 0 ends the list, 1 gap, 2 readout, 3 button), +0xc (u16 flags: 0x8000 toggle, 0x4000 disabled, 1 pressed), +0x10 (i16 left), +0x12 (i16 top), +0x14 (i16 width), +0x16 (i16 height), +0x2c (ptr the button's routine, 0 none) |
| Writes | 0x4816d8:i32 pressed button id (set to -1 at the end); toolbar record +0xc (u16 flags: set to 0 on every enabled non-toggle item that is not 0) |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw; indirect@0x44c515 |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar's left-button-up step: each enabled, non-gap item of the current list under the point whose id equals the pressed button id 0x4816d8, whose flags are exactly 1 and which has a routine is shown released, the toolbar is drawn, and its routine runs; then every enabled non-toggle item still flagged is set to 0. At the end the pressed id becomes -1 and, when an item was reset by that last step, the toolbar is drawn again.

## How it is used

The toolbar window procedure 0x44c61f sends it WM_LBUTTONUP (0x202) while no busy bit 0x47fa90 is set; it is the release step of the set ToolbarPointerLeftButtonDown 0x44c375, ToolbarPointerMove 0x44c564. The button routines it runs through record +0x2c (the reports, End Turn, Zoom, battle buttons and others of U2.2; an indirect call whose target is the pointer in the pressed button's record, so it depends on play) draw what their own files say; this routine itself draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x44c48b-0x44c491
u32 point = argument 3     # lParam of WM_LBUTTONUP              ; 0x44c492
i32 x = zx16(trunc16(point))     # lower 16 bits: x in toolbar client coordinates ; 0x44c495
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits: y; the shift is unsigned ; 0x44c498-0x44c4a2
u32 redraw_needed = 0                                            ; 0x44c4a5-0x44c4a7
ptr record = u32[0x4816d4] current_toolbar_list     # 48-byte records ; 0x44c4aa
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c4b0 enters at this test; kind 0 ends the list ; 0x44c4b0, 0x44c538-0x44c541
    if (sx16(i16[record + 0xc]) & 0x4000) == 0     # flag 0x4000: disabled items are left as they are ; 0x44c4b5-0x44c4bc
        if u16[record + 0x6] != 0xffff     # button id -1 is a gap ; 0x44c4be-0x44c4c3
            if x >= sx16(i16[record + 0x10]) and y >= sx16(i16[record + 0x12]) and x < sx16(i16[record + 0x10]) + sx16(i16[record + 0x14]) and y < sx16(i16[record + 0x12]) + sx16(i16[record + 0x16])     # all signed: left and top edges inside, right and bottom edges outside ; 0x44c4c5-0x44c4ef
                if sx16(i16[record + 0x6]) == u32[0x4816d8] pressed_button_id and u16[record + 0xc] == 1 and u32[record + 0x2c] != 0     # same id as the button pressed, shown pressed, has a routine ; 0x44c4f1-0x44c508
                    u16[record + 0xc] = 0     # shown released ; 0x44c50a
                    ToolbarLayoutAndDraw 0x44bf9e()     # drawn released before the routine runs ; 0x44c510
                    call through u32[record + 0x2c]()     # the button's routine, no arguments ; 0x44c515
                end
            end
        end
        if (sx16(i16[record + 0xc]) & 0xc000) == 0 and u16[record + 0xc] != 0     # not a toggle, not disabled, still pressed ; 0x44c518-0x44c526
            u16[record + 0xc] = 0     # shown released ; 0x44c528
            redraw_needed = 1                                    ; 0x44c52e
        end
    end
    record = record + 0x30     # the walk goes on after a button acts ; 0x44c535
end
u32[0x4816d8] pressed_button_id = 0xffffffff     # -1: no button pressed ; 0x44c547
if redraw_needed != 0                                            ; 0x44c551-0x44c555
    ToolbarLayoutAndDraw 0x44bf9e()                              ; 0x44c557
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc       ; 0x44c55c-0x44c561
```
