# 0x43a1b8 BoxOutlineDrawInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a1b8 |
| Name | BoxOutlineDrawInClipBox |
| Range | 0x43a1b8-0x43a36f 439 sha256:007987555e3877000cef8c2fccb4c3b0c26ec30d54c97a24586d08536b7e6d75 |
| System | 13 |
| File | 13_interface/0x43a1b8_BoxOutlineDrawInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1245 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x18; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14] (changed in place); color_or_flag:u32@[ebp+0x18] (mode 0: palette index; mode 1: not used; mode 2: 0 raised, any other value sunken); mode:u32@[ebp+0x1c] (0 color, 1 invert, 2 bevel) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routines) |
| Random | none |
| Calls | 0x454e8d BoxLineVerticalDraw; 0x454bdc BoxLineHorizontalDraw; 0x454e5a BoxLineVerticalInvert; 0x454e2c BoxLineHorizontalInvert |
| Called by | 0x424174 PlayerTurnBoxesDraw; 0x4242c8 StatsBarResearchDraw; 0x427324 SkirineenTechnologyDialogPicturePanelDraw; 0x439fda PanelFrameDrawInClipBox; 0x43b40e HelpDialogPicturePanelDraw; 0x44b794 WorldMapViewSatellitePictureDraw; 0x44bf9e ToolbarLayoutAndDraw; 0x4537db VideoFrameDraw; 0x4546ad AdvisorClipStillPictureShow; 0x45aa34 ResearchDialogPicturePanelDraw; 0x45ed10 TerritoryPickerMapDraw |
| Data | none |
| Tests |  |

## What it does

Draws the one-pixel outline of a box cut to the drawing clip box, leaving out each edge whose side was cut. Mode 0 draws it in a palette color, mode 1 inverts its pixels, mode 2 draws a bevel (flag 0 raised: top and left palette index 255, bottom and right 0; any other flag sunken, the reverse); any other mode draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi     # five locals: right_cut [ebp-4], top_cut [ebp-8], bottom_cut [ebp-0xc], top_left_color [ebp-0x10], bottom_right_color [ebp-0x14] ; 0x43a1b8-0x43a1c0
i32 width = argument 3                                       ; 0x43a1c1
i32 y = argument 2                                           ; 0x43a1c4
i32 x = argument 1                                           ; 0x43a1c7
# argument 4 is height (changed in place below), argument 5 color_or_flag, argument 6 mode
ptr clip_box = 0x4dce9c     # 0x4dce9c drawing clip box: + 0 left, + 4 top, + 8 right, + 0xc bottom (right and bottom are the first column and row outside) ; 0x43a1ca
u32 left_cut = 0                                             ; 0x43a1cf
u32 right_cut = 0                                            ; 0x43a1d1-0x43a1d3
u32 top_cut = 0                                              ; 0x43a1d6-0x43a1d8
u32 bottom_cut = 0                                           ; 0x43a1db-0x43a1dd
if x < i32[clip_box + 0] (signed)     # the box starts left of the clip box ; 0x43a1e0-0x43a1e2
    left_cut = 1                                             ; 0x43a1e4
    width = width - (i32[clip_box + 0] - x)                  ; 0x43a1e9-0x43a1ed
    x = i32[clip_box + 0]                                    ; 0x43a1ef
end
if y < i32[clip_box + 4] (signed)     # the box starts above the clip box ; 0x43a1f1-0x43a1f4
    top_cut = 1                                              ; 0x43a1f6
    height = height - (i32[clip_box + 4] - y)     # written back to argument 4 ; 0x43a1fd-0x43a202
    y = i32[clip_box + 4]                                    ; 0x43a205
end
if width + x > i32[clip_box + 8] (signed)     # the box ends right of the clip box ; 0x43a208-0x43a20e
    right_cut = 1                                            ; 0x43a210
    width = i32[clip_box + 8] - x                            ; 0x43a217-0x43a21a
end
if height + y > i32[clip_box + 0xc] (signed)     # the box ends below the clip box ; 0x43a21c-0x43a224
    bottom_cut = 1                                           ; 0x43a226
    height = i32[clip_box + 0xc] - y     # written back to argument 4 ; 0x43a22d-0x43a232
end
if height > 0 (signed) and width > 0 (signed)     # else nothing of the box is left: return ; 0x43a235-0x43a241
    if mode == 0     # the four edges in palette color color_or_flag ; 0x43a247-0x43a24d
        if left_cut == 0, BoxLineVerticalDraw 0x454e8d(x, y, height, color_or_flag)     # left edge ; 0x43a25d-0x43a269
        if right_cut == 0, BoxLineVerticalDraw 0x454e8d(x + width - 1, y, height, color_or_flag)     # right edge ; 0x43a26e-0x43a280
        if top_cut == 0, BoxLineHorizontalDraw 0x454bdc(x, y, width, color_or_flag)     # top edge ; 0x43a285-0x43a291
        if bottom_cut == 0, BoxLineHorizontalDraw 0x454bdc(x, y + height - 1, width, color_or_flag)     # bottom edge; then to the frame exit ; 0x43a296-0x43a2af
    else if mode == 1     # the edge pixels inverted (exclusive or with 0xff); a corner pixel of two drawn edges is inverted twice, so it stays as it was ; 0x43a24f
        if left_cut == 0, BoxLineVerticalInvert 0x454e5a(x, y, height)     # left edge ; 0x43a2b4-0x43a2bd
        if right_cut == 0, BoxLineVerticalInvert 0x454e5a(x + width - 1, y, height)     # right edge ; 0x43a2c2-0x43a2d1
        if top_cut == 0, BoxLineHorizontalInvert 0x454e2c(x, y, width)     # top edge ; 0x43a2d6-0x43a2df
        if bottom_cut == 0, BoxLineHorizontalInvert 0x454e2c(x, y + height - 1, width)     # bottom edge; then to the frame exit ; 0x43a2e4-0x43a2f6
    else if mode == 2     # a bevel; any other mode draws nothing (the jump at 0x43a258) ; 0x43a251-0x43a258
        if color_or_flag != 0     # sunken                   ; 0x43a2f8-0x43a2fc
            u32 top_left_color = 0     # palette index 0     ; 0x43a2fe-0x43a300
            u32 bottom_right_color = 0xff     # palette index 255; then past the else branch ; 0x43a303-0x43a30a
        else
            # raised
            top_left_color = 0xff                            ; 0x43a30c
            bottom_right_color = 0                           ; 0x43a313-0x43a315
        end
        # drawn in this order, so the bottom-left corner pixel ends in bottom_right_color and the top-right one in top_left_color
        if left_cut == 0, BoxLineVerticalDraw 0x454e8d(x, y, height, top_left_color)     # left edge ; 0x43a318-0x43a324
        if right_cut == 0, BoxLineVerticalDraw 0x454e8d(x + width - 1, y, height, bottom_right_color)     # right edge ; 0x43a329-0x43a33b
        if top_cut == 0, BoxLineHorizontalDraw 0x454bdc(x, y, width, top_left_color)     # top edge ; 0x43a340-0x43a34c
        if bottom_cut == 0, BoxLineHorizontalDraw 0x454bdc(x, y + height - 1, width, bottom_right_color)     # bottom edge ; 0x43a351-0x43a361
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x18 ; 0x43a366-0x43a36c
```
