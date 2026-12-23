# 0x432438 WorldMapViewIsometricCellDiamondWithRoadsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432438 |
| Name | WorldMapViewIsometricCellDiamondWithRoadsDraw |
| Range | 0x432438-0x432622 490 sha256:30b691cc83d425a441274bffbc6c07dcc77aa270384849c11d547af37d922f69 |
| System | 13 |
| File | 13_interface/0x432438_WorldMapViewIsometricCellDiamondWithRoadsDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1076 |
| Rules | W4; UI U4.3 |
| Arguments | stdcall ret 0x18; x:i32@[ebp+8] (screen column of the diamond's left corner); y:i32@[ebp+0xc] (screen row of the diamond's left corner); color_row:ptr@[ebp+0x10] (color bytes of the cell's bottom pixel row in the world picture, buffer 0x4dd87c); height_row:ptr@[ebp+0x14] (height bytes of the same row, buffer 0x4dd880); links:i32@[ebp+0x18] (road links, world cell byte +6, not 0: piece column links & 3, piece row links >> 2 of the 4 x 4 sheet); style:i32@[ebp+0x1c] (road style from 0x432dbf RoadStyleOfLocalPlayer: 0 road, 1 Hoverway, 2 Transporters) |
| Returns | none |
| Reads | 0x47950c:ptr sprite group 013 (road pieces) frame list, 16-byte frame records; frame+4:i16 frame width; frame+8:ptr frame picture; road piece bytes of the frame picture; 0x4dd888:i32 world picture row length in bytes; color bytes at color_row and height bytes at height_row, one picture row up per diamond row |
| Writes | none directly (0x454d8d writes the drawing surface pixels and the column top table 0x575468) |
| Random | none |
| Calls | 0x454d8d ScreenHeightColumnDrawAboveColumnTop |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | sprite_groups.json#groups |
| Tests | T3-0x432438-01 |

## What it does

Draws one 32 x 32 world picture cell as a 64 x 32 height-column diamond at (x, y), as the plain diamond 0x432064 does but through the column draw 0x454d8d, with the cell's road piece laid over it: each pixel whose byte in the road piece (group 013 frame 2 x style + ((x x y x links) & 1), 32 x 32 piece chosen by the links) is not 0 takes that byte as its color, the others keep the picture's color, and every pixel rises by its height byte.

## How it is used

Called by the isometric pass 0x432dfc (at 0x43304f) for a cell with road links (+6 not 0) whose territory is neither selected nor marked (+0x1c bits 0 and 1 clear); a highlighted one goes to 0x4327ad.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x432438-0x432440
i32 links = argument 5     # road links of the cell (world cell byte +6): the piece of the 4 x 4 sheet ; 0x432441
ptr road_group = u32[0x47950c]     # sprite group 013 (road pieces): 16-byte frame records ; 0x432444
i32 piece_column_offset = (links & 3) << 5     # piece column x 32 pixels ; 0x432449-0x43244e
i32 piece_row_offset = (links >> 2) << 5     # signed shift; piece row x 32 pixel rows ; 0x432451-0x432456
i32 variant = (argument 1 * argument 2 * links) & 1     # x times y times links, signed, lower 32 bits kept: 1 only when all three are odd ; 0x432459-0x432465
i32 frame_index = variant + argument 6 * 2     # argument 6 is the road style: 0 road, 1 Hoverway, 2 Transporters ; 0x432468-0x43246d
ptr frame = road_group + (frame_index << 4) ; 0x43246f-0x432472
ptr road_row = u32[frame + 8] + piece_column_offset + sx16(i16[frame + 4]) * piece_row_offset     # frame pixels + piece offset (frame width x piece row, lower 32 bits kept) ; 0x432474-0x432480
road_row = road_row + 0xf80     # 31 x 128: the piece's bottom row, as if the sheet rows were 128 bytes long ; 0x432483
i32 row = 0     # pixel row of the cell, from its bottom row up ; 0x43248a-0x43248c
while row < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43260f-0x432613
    ptr height = argument 4     # height bytes of this picture row (0x4dd880 buffer) ; 0x43248f
    ptr color = argument 3     # color bytes of this picture row (0x4dd87c buffer) ; 0x432492
    ptr road = road_row ; 0x432495
    i32 column_x = argument 1 ; 0x432498-0x43249b
    i32 column_y = argument 2 ; 0x43249e-0x4324a1
    if (u8 row & 1) == 0     # even row: one single pixel first ; 0x4324a4-0x4324a8
        if u8[road] != 0 ; 0x4324aa-0x4324ad
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[road]))     # road pixel; the three steps on the next line are made while the arguments are pushed ; 0x4324af-0x4324cd
            height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x4324af-0x4324cd
        else
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[color]))     # picture pixel; the three steps on the next line are made while the arguments are pushed ; 0x4324cf-0x4324e8
            height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x4324cf-0x4324e8
        end
        road = road + 1; color = color + 1 ; 0x4324ed-0x4324ee
        i32 pair_count = 0x1e ; 0x4324ef-0x4324f6
    else
        pair_count = 0x20 ; 0x4324f8
    end
    pair_count = pair_count >> 1     # signed: 15 pairs on an even row, 16 on an odd row ; 0x4324ff
    i32 pair = 0 ; 0x432502-0x432504
    while pair < pair_count (signed) ; 0x432507-0x43250d
        # first pixel of the pair: same screen row as the one before
        if u8[road] != 0 ; 0x432513-0x432516
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[road]))     # the two steps on the next line are made while the arguments are pushed ; 0x432518-0x432532
            height = height + 1; column_x = column_x + 1     # column_y stays ; 0x432518-0x432532
        else
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[color]))     # the two steps on the next line are made while the arguments are pushed ; 0x432534-0x432549
            height = height + 1; column_x = column_x + 1     # column_y stays ; 0x432534-0x432549
        end
        road = road + 1; color = color + 1 ; 0x43254e-0x43254f
        # second pixel of the pair: then one screen row down
        if u8[road] != 0 ; 0x432550-0x432553
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[road]))     # the three steps on the next line are made while the arguments are pushed ; 0x432555-0x432573
            height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x432555-0x432573
        else
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[color]))     # the three steps on the next line are made while the arguments are pushed ; 0x432575-0x43258e
            height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x432575-0x43258e
        end
        road = road + 1; color = color + 1 ; 0x432593-0x432594
        pair = pair + 1     # tested again at the top ; 0x432595-0x43259e
    end
    if (u8 row & 1) == 0     # even row: one single pixel last ; 0x4325a4-0x4325a8
        if u8[road] != 0 ; 0x4325aa-0x4325ad
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[road]))     # the counters still go up by 1, unused ; 0x4325af-0x4325cd
        else
            ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), sx8(i8[color]))     # the counters still go up by 1, unused ; 0x4325cf-0x4325ed
        end
    else
        argument 2 = argument 2 - 1     # odd row: the next row starts one screen row higher ; 0x4325ef
    end
    argument 1 = argument 1 + 1     # each next row starts one screen column further right ; 0x4325f2
    argument 4 = argument 4 - u32[0x4dd888]     # height row one picture row up (world picture row length) ; 0x4325f5-0x4325fa
    argument 3 = argument 3 - u32[0x4dd888]     # color row one picture row up ; 0x4325fd-0x432602
    road_row = road_row - 0x80     # road piece one row up ; 0x432605
    row = row + 1 ; 0x43260c
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x18 ; 0x432619-0x43261f
```
