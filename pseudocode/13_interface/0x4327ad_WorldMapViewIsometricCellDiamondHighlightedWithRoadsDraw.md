# 0x4327ad WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4327ad |
| Name | WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw |
| Range | 0x4327ad-0x4329c5 536 sha256:3c1f230da67d128ee0254fe6fd501aba2af30057d49a020e44ad4f7894ef94da |
| System | 13 |
| File | 13_interface/0x4327ad_WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1078 |
| Rules | W4; UI U4.3 |
| Arguments | stdcall ret 0x1c; x:i32@[ebp+8] (screen column of the diamond's left corner); y:i32@[ebp+0xc] (screen row of the diamond's left corner); color_row:ptr@[ebp+0x10] (color bytes of the cell's bottom pixel row in the world picture, buffer 0x4dd87c); height_row:ptr@[ebp+0x14] (height bytes of the same row, buffer 0x4dd880); shades_added:i32@[ebp+0x18] (shades added to each picture pixel, at most shade 7; the caller passes 2); links:i32@[ebp+0x1c] (road links, world cell byte +6, not 0: piece column links & 3, piece row links >> 2 of the 4 x 4 sheet); style:i32@[ebp+0x20] (road style from 0x432dbf RoadStyleOfLocalPlayer: 0 road, 1 Hoverway, 2 Transporters) |
| Returns | none |
| Reads | 0x47950c:ptr sprite group 013 (road pieces) frame list, 16-byte frame records; frame+4:i16 frame width; frame+8:ptr frame picture; road piece bytes of the frame picture; 0x4dd888:i32 world picture row length in bytes; color bytes at color_row and height bytes at height_row, one picture row up per diamond row |
| Writes | none directly (0x454d8d writes the drawing surface pixels and the column top table 0x575468) |
| Random | none |
| Calls | 0x454d8d ScreenHeightColumnDrawAboveColumnTop |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | sprite_groups.json#groups |
| Tests | T3-0x4327ad-01 |

## What it does

Draws one 32 x 32 world picture cell as a 64 x 32 height-column diamond at (x, y) for a selected or marked territory with roads: a pixel whose road piece byte (group 013 frame 2 x style + ((x + y + links) & 1)) is not 0 is drawn in that color as it is, any other takes the picture's color lightened by shades_added (ramp kept, shade at most 7), each rising by its height byte through 0x454d8d. The first pixel of each even row is lightened even when it comes from the road piece.

## How it is used

Called by the isometric pass 0x432dfc (at 0x433009, with 2) for a cell with road links (+6 not 0) whose territory is selected or marked (+0x1c bits 0 or 1).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x4327ad-0x4327b5
i32 links = argument 6     # road links of the cell (world cell byte +6): the piece of the 4 x 4 sheet ; 0x4327b6
ptr road_group = u32[0x47950c]     # sprite group 013 (road pieces): 16-byte frame records ; 0x4327b9
i32 piece_column_offset = (links & 3) << 5     # piece column x 32 pixels ; 0x4327be-0x4327c3
i32 piece_row_offset = (links >> 2) << 5     # signed shift; piece row x 32 pixel rows ; 0x4327c6-0x4327cb
i32 variant = (links + argument 1 + argument 2) & 1     # links plus x plus y: odd or even (the plain road routine 0x432438 multiplies instead) ; 0x4327ce-0x4327d6
i32 frame_index = variant + argument 7 * 2     # argument 7 is the road style: 0 road, 1 Hoverway, 2 Transporters ; 0x4327d9-0x4327de
ptr frame = road_group + (frame_index << 4) ; 0x4327e0-0x4327e3
ptr road_row = u32[frame + 8] + piece_column_offset + sx16(i16[frame + 4]) * piece_row_offset     # frame pixels + piece offset (frame width x piece row, lower 32 bits kept) ; 0x4327e5-0x4327f1
road_row = road_row + 0xf80     # 31 x 128: the piece's bottom row, as if the sheet rows were 128 bytes long ; 0x4327f4
i32 row = 0     # pixel row of the cell, from its bottom row up ; 0x4327fb-0x4327fd
while row < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4329b2-0x4329b6
    ptr height = argument 4     # height bytes of this picture row (0x4dd880 buffer) ; 0x432800
    ptr color = argument 3     # color bytes of this picture row (0x4dd87c buffer) ; 0x432803
    ptr road = road_row ; 0x432806
    i32 column_x = argument 1 ; 0x432809-0x43280c
    i32 column_y = argument 2 ; 0x43280f-0x432812
    if (u8 row & 1) == 0     # even row: one single pixel first ; 0x432815-0x432819
        if u8[road] != 0 ; 0x43281b-0x43281e
            u8 source = u8[road] ; 0x432820-0x432822
        else
            source = u8[color] ; 0x432824
        end
        i32 pixel = sx8(source)     # this first pixel is lightened even when it comes from the road piece ; 0x432826
        i32 ramp = pixel & 0xf8 ; 0x432829-0x43282b
        i32 shade = (pixel & 7) + argument 5     # argument 5: shades to add (2 from the caller); the 7 is kept in [ebp-0x1c], the sum in [ebp-0x20] ; 0x432831-0x43283e
        if shade >= 7 (signed), shade = 7     # picked through the address of the smaller local ; 0x432841-0x43284e
        pixel = ramp | shade ; 0x432851-0x432853
        road = road + 1; color = color + 1 ; 0x432855-0x432856
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the three steps on the next line are made while the arguments are pushed ; 0x432857-0x43286d
        height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x432857-0x43286d
        i32 pair_count = 0x1e ; 0x432872-0x432879
    else
        pair_count = 0x20 ; 0x43287b
    end
    pair_count = pair_count >> 1     # signed: 15 pairs on an even row, 16 on an odd row ; 0x432882
    i32 pair = 0 ; 0x432885-0x432887
    while pair < pair_count (signed) ; 0x43288a-0x432890
        # first pixel of the pair: same screen row as the one before
        if u8[road] != 0 ; 0x432896-0x432899
            pixel = sx8(i8[road])     # road pixel, drawn as it is ; 0x43289b-0x43289e
        else
            pixel = zx8(u8[color]) & 0xf8     # the bits above the byte are cleared by the mask ; 0x4328a0-0x4328a2
            shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x24], the sum in [ebp-0x28] ; 0x4328a7-0x4328b6
            if shade >= 7 (signed), shade = 7 ; 0x4328b9-0x4328c6
            pixel = pixel | shade     # picture pixel lightened, at most shade 7 ; 0x4328c9
        end
        road = road + 1; color = color + 1 ; 0x4328cb-0x4328cc
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the two steps on the next line are made while the arguments are pushed ; 0x4328cd-0x4328df
        height = height + 1; column_x = column_x + 1     # column_y stays ; 0x4328cd-0x4328df
        # second pixel of the pair: then one screen row down
        if u8[road] != 0 ; 0x4328e4-0x4328e7
            pixel = sx8(i8[road])     # road pixel, drawn as it is ; 0x4328e9-0x4328ec
        else
            pixel = zx8(u8[color]) & 0xf8 ; 0x4328ee-0x4328f0
            shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x2c], the sum in [ebp-0x30] ; 0x4328f5-0x432904
            if shade >= 7 (signed), shade = 7 ; 0x432907-0x432914
            pixel = pixel | shade ; 0x432917
        end
        road = road + 1; color = color + 1 ; 0x432919-0x43291a
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the three steps on the next line are made while the arguments are pushed ; 0x43291b-0x432931
        height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x43291b-0x432931
        pair = pair + 1     # tested again at the top ; 0x432936-0x43293f
    end
    if (u8 row & 1) == 0     # even row: one single pixel last ; 0x432945-0x432949
        if u8[road] != 0 ; 0x43294b-0x43294e
            pixel = sx8(i8[road])     # road pixel, drawn as it is ; 0x432950-0x432953
        else
            pixel = zx8(u8[color]) & 0xf8 ; 0x432955-0x432957
            shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x34], the sum in [ebp-0x38] ; 0x43295c-0x43296b
            if shade >= 7 (signed), shade = 7 ; 0x43296e-0x43297b
            pixel = pixel | shade ; 0x43297e
        end
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # no counter moves after the last pixel ; 0x432980-0x432990
    else
        argument 2 = argument 2 - 1     # odd row: the next row starts one screen row higher ; 0x432992
    end
    argument 1 = argument 1 + 1     # each next row starts one screen column further right ; 0x432995
    argument 4 = argument 4 - u32[0x4dd888]     # height row one picture row up (world picture row length) ; 0x432998-0x43299d
    argument 3 = argument 3 - u32[0x4dd888]     # color row one picture row up ; 0x4329a0-0x4329a5
    road_row = road_row - 0x80     # road piece one row up ; 0x4329a8
    row = row + 1 ; 0x4329af
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x1c ; 0x4329bc-0x4329c2
```
