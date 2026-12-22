# 0x449f6e SettlementViewBuildingFrame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449f6e |
| Name | SettlementViewBuildingFrame |
| Range | 0x449f6e-0x44a026 184 sha256:7cb436786b8c23d27c918c6411cb7e9f24bae2aeb3070266d408b09a13403740 |
| System | 14 |
| File | 14_graphics/0x449f6e_SettlementViewBuildingFrame.md |
| Status | written |
| Build order | 3 |
| Tracker | 1636 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record, or a record built on the stack by 0x44a5fe: + 0x2 u8 flags, + 0x4 i8 type, + 0x6 i8 picture variant, + 0x14 u16 labor left) |
| Returns | ptr@eax the frame record to draw (16 bytes: + 0 i16 hot spot x, + 2 i16 hot spot y, + 4 width, + 6 height, + 8 ptr pixels) |
| Reads | 0x480b10:u32 Show Flat Buildings option (0 off); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); 0x4979a8:i16 building table value + 4 picture group (40-byte records from 0x4979a4); 0x479470:ptr sprite group table, 12-byte entries, + 0 the group's frame list (UI U10.1); building + 0x2 (u8 flags: bit 0x4 switched on, bit 0x2 materials in), + 0x4 (i8 type), + 0x6 (i8 picture variant), + 0x14 (u16 labor left); the chosen frame record + 0x4 (u16 width), + 0x6 (u16 height), + 0x8 (u32 pixels) |
| Writes | none |
| Random | none |
| Calls | 0x449ed5 ConstructionSitePictureGroup |
| Called by | 0x44a5fe SettlementViewBuildingSeenCopyDraw; 0x44a66f SettlementViewDraw |
| Data | buildings.csv; sprite_groups.json#groups; sprite_groups.json#group_table |
| Tests |  |

## What it does

Picks the frame record of a building's picture in the settlement view (UI U5.3 .209191): with Show Flat Buildings on, group 2 frame 1 (0x489f4c) for a 2 x 2 building, else frame 0 (0x489f3c); for a construction site (labor left not 0) the group from ConstructionSitePictureGroup 0x449ed5, frame 1 when switched on and materials in; otherwise group building table 16-bit value + 4 + the building's picture variant, frame 1 when switched on. In the last two cases a frame with no pixels, or with width and height both 0, is replaced once by the record 16 bytes before it.

## How it is used

0x44a66f passes its result as the frame of 0x44a0a7 for a building at seen level 4, and 0x44a5fe for a record it fills from the seen copy; 0x449ed5 needs 0x577f7c to hold the viewed territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x449f6e-0x449f71
ptr building = argument 1                                        ; 0x449f72
if u32[0x480b10] show_flat_buildings != 0                        ; 0x449f75-0x449f7c
    if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 2     # building table byte 9 size: two squares wide ; 0x449f7e-0x449f90
        ptr frame = 0x489f4c     # group 2 Placement diamonds, frame 1 ; 0x449f92-0x449f97
    else
        frame = 0x489f3c     # group 2 Placement diamonds, frame 0 ; 0x449f9c-0x449fa1
    end
else if u16[building + 0x14] != 0     # labor left: a construction site ; 0x449fa3-0x449fa8
    i32 group = ConstructionSitePictureGroup 0x449ed5(building)  ; 0x449faa-0x449fab
    frame = u32[0x479470 + group * 12]     # sprite group table: frame list, frame 0 ; 0x449fb0-0x449fb3
    if (u8[building + 0x2] & 4) != 0 and (u8[building + 0x2] & 2) != 0     # switched on and materials in ; 0x449fba-0x449fc4
        frame = frame + 0x10     # frame 1                       ; 0x449fc6
    end
    if u32[frame + 0x8] == 0 or (u16[frame + 0x4] == 0 and u16[frame + 0x6] == 0)     # no pixels, or width and height 0 ; 0x449fc9-0x449fdb
        frame = frame - 0x10     # the frame before it (16 bytes before the list when frame 0) ; 0x449fdd-0x449fe0
    end
else
    i32 group = sx16(i16[0x4979a8 + sx8(i8[building + 0x4]) * 40]) + sx8(i8[building + 0x6])     # building table 16-bit value +4 picture group + building + 6 picture variant ; 0x449fe2-0x449ff5
    frame = u32[0x479470 + group * 12]     # sprite group table: frame list, frame 0 ; 0x449ff7-0x449ffa
    if (u8[building + 0x2] & 4) != 0, frame = frame + 0x10     # switched on: frame 1 ; 0x44a001-0x44a007
    if u32[frame + 0x8] == 0 or (u16[frame + 0x4] == 0 and u16[frame + 0x6] == 0)     # no pixels, or width and height 0 ; 0x44a00a-0x44a01c
        frame = frame - 0x10     # the frame before it (16 bytes before the list when frame 0) ; 0x44a01e
    end
end
return frame                                                     ; 0x44a023
frame pop ebx; pop ebp; ret 4     # returns frame in eax         ; 0x44a021-0x44a023
```
