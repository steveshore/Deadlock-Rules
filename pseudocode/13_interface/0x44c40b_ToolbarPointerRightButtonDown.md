# 0x44c40b ToolbarPointerRightButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c40b |
| Name | ToolbarPointerRightButtonDown |
| Range | 0x44c40b-0x44c48b 128 sha256:95ca33810d9b0caf614d3d4420877f65e690e54bd639108d487c209613709ec0 |
| System | 13 |
| File | 13_interface/0x44c40b_ToolbarPointerRightButtonDown.md |
| Status | written |
| Build order | 6 |
| Tracker | 1679 |
| Rules | F37.6; F37.7 |
| Arguments | stdcall ret 0xc; window:u32@[ebp+8] (the toolbar window handle, not read); message:u32@[ebp+0xc] (0x204 WM_RBUTTONDOWN, not read); point:u32@[ebp+0x10] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, toolbar client coordinates, both read unsigned) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4816d4:ptr current toolbar list (48-byte records); toolbar record +0x0 (i8 help entry in the Interface topic, -1 none), +0x6 (i16 button id, 0xffff a gap), +0x8 (u16 kind: 0 ends the list), +0x10 (i16 left), +0x12 (i16 top), +0x14 (i16 width), +0x16 (i16 height); 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x43b9d9 HelpDialogOpenAtEntry |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar's right-button-down step (F37.6, F37.7): every item of the current list that is not a gap and has a help entry, and whose rectangle holds the point (left and top edges inside, right and bottom edges outside, signed), opens the help dialog at topic 0 (Interface) at that entry, owned by the main window. Disabled buttons are not skipped, and the walk goes on after a hit, so an item on a shared pixel column opens both entries one after the other.

## How it is used

The toolbar window procedure 0x44c61f sends it WM_RBUTTONDOWN (0x204, at 0x44c69f) while the busy flag 0x47fa90 is 0; it pairs with ToolbarPointerLeftButtonDown 0x44c375, ToolbarPointerLeftButtonUp 0x44c48b and ToolbarPointerMove 0x44c564.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44c40b-0x44c410
u32 point = argument 3     # lParam of WM_RBUTTONDOWN            ; 0x44c411
i32 x = zx16(trunc16(point))     # lower 16 bits: x in toolbar client coordinates ; 0x44c414
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits: y; the shift is unsigned ; 0x44c417-0x44c421
ptr record = u32[0x4816d4] current_toolbar_list     # 48-byte records ; 0x44c424
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c42a enters at this test; kind 0 ends the list ; 0x44c42a, 0x44c479-0x44c482
    if u16[record + 0x6] != 0xffff     # button id -1 is a gap   ; 0x44c42c-0x44c431
        if sx8(i8[record + 0x0]) + 1 != 0     # help entry -1: none (the battle buttons) ; 0x44c433-0x44c437
            if x >= sx16(i16[record + 0x10]) and y >= sx16(i16[record + 0x12]) and x < sx16(i16[record + 0x10]) + sx16(i16[record + 0x14]) and y < sx16(i16[record + 0x12]) + sx16(i16[record + 0x16])     # all signed: left and top edges inside, right and bottom edges outside ; 0x44c439-0x44c463
                HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 0, sx8(i8[record + 0x0]))     # topic 0 Interface, at the item's help entry; the flags 16-bit value is not tested, so a disabled button opens its help too; the modal dialog returns before the walk goes on ; 0x44c465-0x44c471
            end
        end
    end
    record = record + 0x30     # the walk goes on after a hit: every item under the point opens its help, one after the other ; 0x44c476
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x44c484-0x44c488
```
