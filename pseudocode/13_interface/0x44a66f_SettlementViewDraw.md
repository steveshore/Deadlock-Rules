# 0x44a66f SettlementViewDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a66f |
| Name | SettlementViewDraw |
| Range | 0x44a66f-0x44ab03 1172 sha256:83bce1030134aae4db3d5c98802dfcd6f88d5be8918b93131620db5e237651ab |
| System | 13 |
| File | 13_interface/0x44a66f_SettlementViewDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1644 |
| Rules | W4; UI U5.2 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x480a70:ptr settlement picture buffer (0 draws nothing); 0x477edc:i32 screen-part rectangles, 5 records of 0x20 bytes: left edge of the view (part 0); 0x477ee0:i32 top edge of the view; 0x477ee4:i32 view width; 0x477ee8:i32 view height; 0x478024:i32 vertical scroll bar width (0 when there is none); 0x478028:i32 horizontal scroll bar height (0 when there is none); 0x577f74:i32 settlement picture width (row length); 0x480a78:i32 settlement view scroll offset across; 0x480a7c:i32 settlement view scroll offset down; 0x577f7c:ptr territory of the settlement view (0 draws only the picture); 0x478f44:u32 watched battle replay flag; 0x57e834:ptr replayed battle record; record+0xb:u8 (0 a battle on the open field: at sea, a border battle, or two invading colonies); record+0x10+2 x square:i16 road links of the square in the battle; 0x4bce88:ptr sprite_list_head (first sprite of the depth-sorted moving-sprite list); 0x480b54:i32 settlement drawing order (36 entries: square index at each place); 0x480a80:i32 place of each square in the settlement view's drawing order (36 entries); 0x4dd920:i32 local player; territory+0x66+player:i8 seen level per player (0 to 4); square record = territory + 0x140 + 32 x square: +0x0:i8 column; +0x1:i8 row; +0x2:i16 type value (top four bits: part of another square's building; low 12 bits the square type); +0x3:u8 high byte of the type value (bit 0x80: part of the building of square + 5); +0x4:i8 bonus; +0x10:i8 road links; +0x14:ptr building; +0x18:i8 battle copy building type; +0x1a:i8 seen copy building type; +0x1c:i8 seen copy of the road links; +0x1e:i16 seen copy of the type value; +0xa0+0x14:ptr building of square + 5; building+0x4:i8 type; 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4; 1 one square wide) |
| Writes | none (draws on the current surface; the drawing clip box through 0x439eda; the drawn-sprite list through 0x4219d9) |
| Random | none |
| Calls | 0x439eda ClipBoxSetInsideSurface; 0x43a60f ScreenPictureCopyInClipped; 0x4219d9 SpriteListDrawUpToDepth; 0x449b13 SettlementViewSquareToWindowPoint; 0x449e13 SettlementViewSquareRoadDraw; 0x44a1d3 SettlementViewSquareDecalOrTreesDraw; 0x44a33f SettlementViewSquareBonusIconDraw; 0x44a494 SettlementViewBuildingReplayDraw; 0x44a5fe SettlementViewBuildingSeenCopyDraw; 0x449f6e SettlementViewBuildingFrame; 0x44a0a7 SettlementViewBuildingDraw; 0x44a026 SettlementViewBuildingEnergyShortageIconDraw; 0x44a387 SettlementViewCaptionDraw |
| Called by | 0x425168 MapAreaRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x44ab03 SettlementViewAnimationTick; 0x44af56; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

Draws the settlement view (UI U5.2) on the current surface: the settlement picture from the scroll offset, clipped to the view less its scroll bars; then, when a territory is shown, a ground pass over the 36 squares in drawing order (road pieces, and the decals of squares that are not wooded) and a square pass (moving sprites up to depth 100 x place + 50, trees and bonus icon, sprites up to + 75, the building, sprites up to + 99, the energy shortage icon), then the caption and every sprite left; in the replay of a battle on the open field (battle record +0xb = 0: at sea, a border battle, or two invading colonies) only the sprites are drawn. Below seen level 4 the roads, square types and buildings come from the seen copies, and in a replay the roads and buildings from the battle record, but the shortage icon always comes from the live building record.

## How it is used

Called by the map-area redraw 0x425168 (in the battle view at once, in the settlement view after 0x44ac60 has made the colonist figure and road traffic sprites), by the window relayout 0x4253ce in both views, by the settlement view's animation tick 0x44ab03, by 0x44af56 (no caller found: surface 1, 0x44ac60, then this), by the battle replay's frame 0x452f95 and End Battle 0x453013 (after an animation step 0x421ac3(1), then the changed area 0x4bce78 is invalidated) and by OK of a building's orders box 0x457318 (after auto assignment, when its territory 0x57eb3c is the shown one, after 0x44ac60). Draws no random number, nor do its callees: the road traffic movers that draw (0x451eb0, 0x451d7e) are made by 0x44ac60 through 0x451f0a and stepped by 0x451fcb, not here; this routine only draws their sprites.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx; push esi; push edi ; 0x44a66f-0x44a677
if u32[0x480a70] == 0, return     # no settlement picture: nothing is drawn; jumps to the frame exit ; 0x44a678-0x44a67f
i32 view_left = i32[0x477edc]     # screen-part record 0: left edge of the view ; 0x44a685
i32 view_top = i32[0x477ee0]     # top edge of the view       ; 0x44a68b
i32 clip_width = i32[0x477ee4] - i32[0x478024]     # view width less the vertical scroll bar ; 0x44a691-0x44a697
i32 clip_height = i32[0x477ee8] - i32[0x478028]     # view height less the horizontal scroll bar ; 0x44a69d-0x44a6a8
ClipBoxSetInsideSurface 0x439eda(view_left, view_top, clip_width, clip_height) ; 0x44a6ab-0x44a6b1
# the settlement picture from the scroll offset (0x480a78 across, 0x480a7c down); the product is signed, lower 32 bits kept; mode 1 copies opaque
ScreenPictureCopyInClipped 0x43a60f(u32[0x480a70] + i32[0x480a7c] * i32[0x577f74] + i32[0x480a78], view_left, view_top, clip_width, clip_height, i32[0x577f74], 1) ; 0x44a6b6-0x44a6dc
if u32[0x577f7c] == 0, return     # no territory shown; jumps to the frame exit ; 0x44a6e1-0x44a6e8
if u32[0x478f44] != 0 and u8[u32[0x57e834] + 0xb] == 0     # a battle on the open field (record +0xb = 0: at sea, a border battle, or two invading colonies) is being replayed ; 0x44a6ee-0x44a700
    SpriteListDrawUpToDepth 0x4219d9(u32[0x4bce88], 0x7fff)     # every moving sprite, nothing else ; 0x44a702-0x44a70d
    return     # jumps to the frame exit                    ; 0x44a712
end
ptr next_sprite = u32[0x4bce88]     # first sprite not yet drawn, from the head of the depth-sorted list ; 0x44a717-0x44a71c
ptr territory = u32[0x577f7c]                                ; 0x44a71f

# Ground pass: road pieces and ground decals, places 0 to 35 of the drawing order
i32 place = 0                                                ; 0x44a725
while place < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44a843-0x44a846
    i32 square = i32[0x480b54 + place * 4]     # square index (row x 6 + column) at this place ; 0x44a727-0x44a72e
    ptr square_record = territory + 0x140 + (square << 5)     # 32-byte square records ; 0x44a731-0x44a739
    SettlementViewSquareToWindowPoint 0x449b13(sx8(i8[square_record + 0x0]), sx8(i8[square_record + 0x1]), address of ground_x, address of ground_y)     # column, row ; 0x44a73f-0x44a750
    if u32[0x478f44] != 0     # battle replay: road links from the battle record ; 0x44a755-0x44a75c
        if u16[u32[0x57e834] + 0x10 + square * 2] != 0     ; 0x44a75e-0x44a76c
            SettlementViewSquareRoadDraw 0x449e13(i32 ground_x, i32 ground_y, sx16(i16[u32[0x57e834] + 0x10 + square * 2]))     # then jumps past the else ; 0x44a76e-0x44a787
        end
    else
        if sx8(i8[territory + 0x66 + i32[0x4dd920]]) != 4     # the local player's seen level is below 4 ; 0x44a789-0x44a796
            if u8[square_record + 0x1c] != 0, SettlementViewSquareRoadDraw 0x449e13(ground_x, ground_y, sx8(i8[square_record + 0x1c]))     # seen copy of the road links; then jumps past the else ; 0x44a798-0x44a7ae
        else
            if u8[square_record + 0x10] != 0, SettlementViewSquareRoadDraw 0x449e13(ground_x, ground_y, sx8(i8[square_record + 0x10]))     # road links ; 0x44a7b0-0x44a7c1
        end
    end
    if sx8(i8[territory + 0x66 + i32[0x4dd920]]) == 4 and (sx16(i16[square_record + 0x2]) & 0xf000) == 0     # seen level 4, top four bits of the type 16-bit value clear ; 0x44a7c6-0x44a7dc
        i32 square_type = sx16(i16[square_record + 0x2]) & 0xfff ; 0x44a7de-0x44a7e2
        if square_type != 2 and square_type != 3     # not wooded: the trees come in the square pass ; 0x44a7e7-0x44a7ef
            SettlementViewSquareDecalOrTreesDraw 0x44a1d3(ground_x, ground_y, square_type, sx8(i8[square_record + 0x10]), place)     # then jumps to the next place ; 0x44a7f1-0x44a803
        end
    else
        # reached also at seen level 4 when the type 16-bit value has a top bit set; the level read again is then 4 and nothing is drawn
        if sx8(i8[territory + 0x66 + i32[0x4dd920]]) != 4 and (sx16(i16[square_record + 0x1e]) & 0xf000) == 0     # seen copy of the type 16-bit value ; 0x44a805-0x44a81b
            square_type = sx16(i16[square_record + 0x1e]) & 0xfff ; 0x44a81d-0x44a821
            if square_type != 2 and square_type != 3             ; 0x44a826-0x44a82e
                SettlementViewSquareDecalOrTreesDraw 0x44a1d3(ground_x, ground_y, square_type, sx8(i8[square_record + 0x1c]), place) ; 0x44a830-0x44a83d
            end
        end
    end
    place = place + 1                                        ; 0x44a842
end

# Square pass: sprites, trees, bonus icons, buildings and shortage icons, places 0 to 35 again
place = 0                                                    ; 0x44a84c
while place < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44aadb-0x44aade
    square = i32[0x480b54 + place * 4]                       ; 0x44a84e
    square_record = territory + 0x140 + (square << 5)        ; 0x44a855-0x44a85c
    i32 depth_base = i32[0x480a80 + square * 4] * 100     # the square's place x 100 (the place again); signed, lower 32 bits kept ; 0x44a862-0x44a86a
    SettlementViewSquareToWindowPoint 0x449b13(sx8(i8[square_record + 0x0]), sx8(i8[square_record + 0x1]), address of x, address of y) ; 0x44a86d-0x44a87e
    next_sprite = SpriteListDrawUpToDepth 0x4219d9(next_sprite, depth_base + 50) ; 0x44a883-0x44a892
    if sx8(i8[territory + 0x66 + i32[0x4dd920]]) == 4 and (sx16(i16[square_record + 0x2]) & 0xf000) == 0 ; 0x44a895-0x44a8ab
        square_type = sx16(i16[square_record + 0x2]) & 0xfff ; 0x44a8ad-0x44a8b1
        if square_type == 2 or square_type == 3     # lightly or densely wooded ; 0x44a8b6-0x44a8be
            SettlementViewSquareDecalOrTreesDraw 0x44a1d3(i32 x, i32 y, square_type, sx8(i8[square_record + 0x10]), place)     # trees ; 0x44a8c0-0x44a8cd
        end
        if u8[square_record + 0x4] != 0 and u32[0x478f44] == 0     # a bonus square, no battle replay ; 0x44a8d2-0x44a8df
            SettlementViewSquareBonusIconDraw 0x44a33f(x, y, sx8(i8[square_record + 0x4]))     # then jumps past the else ; 0x44a8e1-0x44a8f1
        end
    else
        # reached also at seen level 4 when the type 16-bit value has a top bit set; the level read again is then 4 and nothing is drawn
        if sx8(i8[territory + 0x66 + i32[0x4dd920]]) != 4 and (sx16(i16[square_record + 0x1e]) & 0xf000) == 0 ; 0x44a8f3-0x44a909
            square_type = sx16(i16[square_record + 0x1e]) & 0xfff ; 0x44a90b-0x44a90f
            if square_type == 2 or square_type == 3              ; 0x44a914-0x44a91c
                SettlementViewSquareDecalOrTreesDraw 0x44a1d3(x, y, square_type, sx8(i8[square_record + 0x1c]), place)     # trees ; 0x44a91e-0x44a92b
            end
            if u8[square_record + 0x4] != 0 and u32[0x478f44] == 0     # the square's own bonus byte, at every seen level ; 0x44a930-0x44a93d
                SettlementViewSquareBonusIconDraw 0x44a33f(x, y, sx8(i8[square_record + 0x4])) ; 0x44a93f-0x44a94a
            end
        end
    end
    next_sprite = SpriteListDrawUpToDepth 0x4219d9(next_sprite, depth_base + 75) ; 0x44a94f-0x44a95e
    # the building
    if u32[0x478f44] != 0     # battle replay: from the square's battle copy ; 0x44a961-0x44a968
        if u8[square_record + 0x18] != 0     # battle copy building type ; 0x44a96a-0x44a96e
            if sx8(i8[0x4979ad + sx8(i8[square_record + 0x18]) * 40]) == 1     # building table byte 9 size: one square wide ; 0x44a974-0x44a984
                SettlementViewBuildingReplayDraw 0x44a494(square_record, x, y)     # then jumps to the sprites below ; 0x44a986-0x44a992
            else
                SettlementViewBuildingReplayDraw 0x44a494(square_record, x - 100, y)     # then jumps to the sprites below ; 0x44a997-0x44a9a7
            end
        end
    else if sx8(i8[territory + 0x66 + i32[0x4dd920]]) != 4     # seen level below 4: from the seen copy ; 0x44a9ac-0x44a9b9
        if u8[square_record + 0x1a] != 0     # seen copy building type ; 0x44a9bb-0x44a9bf
            if sx8(i8[0x4979ad + sx8(i8[square_record + 0x1a]) * 40]) == 1 ; 0x44a9c5-0x44a9d5
                SettlementViewBuildingSeenCopyDraw 0x44a5fe(square_record, x, y)     # then jumps to the sprites below ; 0x44a9d7-0x44a9e3
            else
                SettlementViewBuildingSeenCopyDraw 0x44a5fe(square_record, x - 100, y)     # then jumps to the sprites below ; 0x44a9e8-0x44a9f8
            end
        end
    else
        if u32[square_record + 0x14] != 0     # seen level 4: the square's building ; 0x44a9fd-0x44aa01
            ptr building = u32[square_record + 0x14]                 ; 0x44aa03
            if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 1     # one square wide; a 2 x 2 building is not drawn at its own square ; 0x44aa06-0x44aa16
                SettlementViewBuildingDraw 0x44a0a7(x, y, SettlementViewBuildingFrame 0x449f6e(building), sx8(i8[building + 0x4]), building)     # then jumps to the sprites below ; 0x44aa18-0x44aa37
            end
        else if (u8[square_record + 0x3] & 0x80) != 0     # type 16-bit value bit 0x8000: part of the building of square + 5 ; 0x44aa39-0x44aa3d
            ptr partner_record = square_record + 0xa0     # the record of square + 5 ; 0x44aa3f-0x44aa45
            if u32[partner_record + 0x14] != 0               ; 0x44aa48-0x44aa4f
                SettlementViewBuildingDraw 0x44a0a7(x - 100, y, SettlementViewBuildingFrame 0x449f6e(u32[partner_record + 0x14]), sx8(i8[u32[partner_record + 0x14] + 0x4]), u32[partner_record + 0x14]) ; 0x44aa51-0x44aa78
            end
        end
    end
    next_sprite = SpriteListDrawUpToDepth 0x4219d9(next_sprite, depth_base + 99) ; 0x44aa7d-0x44aa8c
    # the energy shortage icon, from the live building record at every seen level and in a replay
    if u32[square_record + 0x14] != 0 and sx8(i8[0x4979ad + sx8(i8[u32[square_record + 0x14] + 0x4]) * 40]) == 1 ; 0x44aa8f-0x44aaa8
        SettlementViewBuildingEnergyShortageIconDraw 0x44a026(x, y, u32[square_record + 0x14])     # then jumps to the next place ; 0x44aaaa-0x44aab8
    else if (u8[square_record + 0x3] & 0x80) != 0 and u32[square_record + 0xa0 + 0x14] != 0     # the building of square + 5 ; 0x44aaba-0x44aaca
        SettlementViewBuildingEnergyShortageIconDraw 0x44a026(x, y, u32[square_record + 0xa0 + 0x14])     # at x, not x - 100 ; 0x44aacc-0x44aad5
    end
    place = place + 1                                        ; 0x44aada
end
SettlementViewCaptionDraw 0x44a387(u32[0x577f7c])            ; 0x44aae4-0x44aaea
SpriteListDrawUpToDepth 0x4219d9(next_sprite, 0x7fff)     # every sprite left, over the caption ; 0x44aaef-0x44aaf7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x44aafc-0x44ab02
```
