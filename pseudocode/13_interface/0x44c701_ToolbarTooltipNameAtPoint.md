# 0x44c701 ToolbarTooltipNameAtPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c701 |
| Name | ToolbarTooltipNameAtPoint |
| Range | 0x44c701-0x44c7a0 159 sha256:64c7dbc824fd21957bfefb75f22b605bc3e2bb985667ff15e31b5a38c2f55276 |
| System | 13 |
| File | 13_interface/0x44c701_ToolbarTooltipNameAtPoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 1683 |
| Rules | F37.10 |
| Arguments | stdcall ret 4; screen_point:ptr@[ebp+8] (a point in screen coordinates: i32 x at + 0, i32 y at + 4) |
| Returns | ptr@eax the tooltip name (toolbar record + 2) of the first record under the point whose button id is not -1; 0 when there is none or no toolbar window |
| Reads | 0x4dd8c8:u32 toolbar window handle (class XenoSpeedBar); 0x4816d4:ptr current toolbar list (48-byte records); 0x4816e0:i32 zero point x and 0x4816e4:i32 zero point y (both 0; copied into the point and overwritten at once); toolbar record + 0x2 (ptr tooltip name), + 0x6 (u16 button id, 0xffff a gap), + 0x8 (u16 kind, 0 ends the list), + 0x10 (i16 left), + 0x12 (i16 top), + 0x14 (i16 width), + 0x16 (i16 height); screen_point + 0 (i32 x), + 4 (i32 y) |
| Writes | none |
| Random | none |
| Calls | 0x465953 |
| Called by | 0x4261de BalloonHelpTextAtPoint |
| Data | strings.json#tables.name_tables |
| Tests |  |

## What it does

Gives the tooltip name of the toolbar item under a screen point, for balloon help: the point is turned into toolbar client coordinates (MapWindowPoints from the screen to the toolbar window 0x4dd8c8) and the current toolbar list is walked until kind 0; the first record whose button id is not -1 and whose rectangle holds the point (left and top edges inside, right and bottom edges outside) gives its name (+ 0x2). It returns 0 when no record matches or the toolbar window does not exist.

## How it is used

The first of the three balloon text sources tried by 0x4261de (then the screen parts 0x42545f, then 0x45cda6).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8                    ; 0x44c701-0x44c704
ptr screen_point = argument 1     # a point in screen coordinates: x (i32 at + 0), y (i32 at + 4) ; 0x44c707
if u32[0x4dd8c8] == 0, return 0     # no toolbar window; jumps to 0x44c798 ; 0x44c70a-0x44c711
i32 point_x = i32[0x4816e0]     # point_x at [ebp-8] and point_y at [ebp-4] are one 8-byte point; the zero point's x; overwritten two lines below ; 0x44c717-0x44c71d
i32 point_y = i32[0x4816e4]     # the zero point's y; overwritten two lines below ; 0x44c720-0x44c726
point_x = i32[screen_point + 0]                              ; 0x44c729-0x44c72b
point_y = i32[screen_point + 4]                              ; 0x44c72e-0x44c731
MapWindowPoints 0x465953(0, u32[0x4dd8c8], address of point_x, 1)     # screen to toolbar client coordinates ; 0x44c734-0x44c742
ptr record = u32[0x4816d4]     # the current toolbar list, 48-byte records ; 0x44c747
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c74c enters at this test; kind 0 ends the list ; 0x44c74c, 0x44c78d-0x44c796
    if u16[record + 0x6] != 0xffff     # button id -1 is a gap ; 0x44c74e-0x44c753
        if sx16(i16[record + 0x10]) <= point_x (signed)     # left edge ; 0x44c755-0x44c75c
            if sx16(i16[record + 0x12]) <= point_y (signed)     # top edge ; 0x44c75e-0x44c765
                if sx16(i16[record + 0x10]) + sx16(i16[record + 0x14]) > point_x (signed)     # left + width ; 0x44c767-0x44c774
                    if sx16(i16[record + 0x12]) + sx16(i16[record + 0x16]) > point_y (signed)     # top + height ; 0x44c776-0x44c783
                        return u32[record + 0x2]     # the record's tooltip name ; 0x44c785-0x44c788
                    end
                end
            end
        end
    end
    record = record + 0x30                                   ; 0x44c78a
end
return 0                                                     ; 0x44c798
frame pop ecx; pop ecx; pop ebp; ret 4                       ; 0x44c79a-0x44c79d
```
