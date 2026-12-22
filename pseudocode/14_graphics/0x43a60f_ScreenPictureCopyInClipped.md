# 0x43a60f ScreenPictureCopyInClipped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a60f |
| Name | ScreenPictureCopyInClipped |
| Range | 0x43a60f-0x43a6fe 239 sha256:28f3d5c88c86cb97e79cb3d21948ada1a5db7bdd100043a4e35a1d242651861f |
| System | 14 |
| File | 14_graphics/0x43a60f_ScreenPictureCopyInClipped.md |
| Status | written |
| Build order | 2 |
| Tracker | 1253 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x1c; source:ptr@[ebp+8] (picture pixels, one palette index per byte; 0 logs 'Null Pointer in ClipBlit!'); x:i32@[ebp+0xc] (left column on the current surface); y:i32@[ebp+0x10] (top row on the current surface); width:i32@[ebp+0x14] (picture columns to copy); height:i32@[ebp+0x18] (picture rows to copy); source_row_length:i32@[ebp+0x1c] (bytes from one picture row to the next); mode:u32@[ebp+0x20] (0 pixel 0 transparent, 1 opaque, any other copies nothing) |
| Returns | i32@eax 1 when the rectangle cut to the drawing clip box is not empty (whatever the mode), 0 when it is empty or source is 0 |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside); the source picture bytes (through 0x454a95 or 0x454b7f) |
| Writes | the current surface pixels in the clipped rectangle (through 0x454a95 or 0x454b7f) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x454a95 ScreenPictureCopyInSkippingZero; 0x454b7f ScreenPictureCopyInOpaque |
| Called by | 0x421569 SpritePlaceAndDraw; 0x42426d StatsBarIconReadAndDrawCentered; 0x4245b5 StatsBarMoraleDraw; 0x4247b3 StatsBarProductionDraw; 0x430728 PointerPictureBackgroundRestore; 0x430860 PointerPictureDraw; 0x430bd4 UnitIconWithRankBadgeDraw; 0x430c82 UnitIconSelectedFrameDraw; 0x43134d SettlementViewWaitingUnitIconsDraw; 0x43159b WorldMapViewTopDownCellRoadsDraw; 0x43161d WorldMapViewTopDownSettlementMarkerDraw; 0x4318af WorldMapViewBuildingIconsDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x431c82 WorldMapViewTopDownDraw; 0x432b3a WorldMapViewIsometricSettlementMarkerDraw; 0x43a8e2 ScreenPictureCopyToDeviceContext; 0x43b0c1 BoxFillWithTiledPicture; 0x43b39b PaintingDrawCenteredFromFile; 0x43c940 StillPictureWindowMake; 0x449e13 SettlementViewSquareRoadDraw; 0x44a026 SettlementViewBuildingEnergyShortageIconDraw; 0x44a0a7 SettlementViewBuildingDraw; 0x44a1d3 SettlementViewSquareDecalOrTreesDraw; 0x44a33f SettlementViewSquareBonusIconDraw; 0x44a66f SettlementViewDraw; 0x44b5d8 WorldMapViewSatelliteMarkerReadAndDraw; 0x44bb65 WorldMapViewSatellitePanelDraw; 0x44be48 ToolbarCountdownDigitsDraw; 0x44bf9e ToolbarLayoutAndDraw; 0x44d167 MessagePictureWindowMake; 0x4546ad AdvisorClipStillPictureShow |
| Data | none |
| Tests |  |

## What it does

Copies a width x height picture onto the current surface at (x, y), cut to the drawing clip box 0x4dce9c-0x4dcea8: rows above the top and columns left of the left edge are skipped in the source too, and the width and height are cut at the right and bottom edges. Mode 0 copies with pixel 0 transparent (0x454a95), mode 1 opaque (0x454b7f), any other mode copies nothing; a source of 0 writes 'Null Pointer in ClipBlit!' to the debug log (0x430287) and returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43a60f-0x43a614
i32 height = argument 5                                          ; 0x43a615
i32 width = argument 4                                           ; 0x43a618
i32 y = argument 3                                               ; 0x43a61b
i32 x = argument 2                                               ; 0x43a61e
ptr source = argument 1                                          ; 0x43a621
if source == 0                                                   ; 0x43a624-0x43a626
    DebugLogMessageWrite 0x430287(0x47d959)     # writes 'Null Pointer in ClipBlit!' to the debug log ; 0x43a628-0x43a62d
    return 0     # jumps to the frame exit                       ; 0x43a632-0x43a634
end
if y < i32[0x4dcea0] clip_top (signed)                           ; 0x43a639-0x43a63f
    source = source + (i32[0x4dcea0] - y) * argument 6     # skip the cut-off rows: source_row_length bytes each; signed, lower 32 bits kept ; 0x43a641-0x43a64d
    height = height - (i32[0x4dcea0] - y)                        ; 0x43a64f-0x43a657
    y = i32[0x4dcea0]                                            ; 0x43a659
end
if x < i32[0x4dce9c] clip_left (signed)                          ; 0x43a65f-0x43a665
    source = source + (i32[0x4dce9c] - x)     # skip the cut-off columns ; 0x43a667-0x43a66f
    width = width - (i32[0x4dce9c] - x)                          ; 0x43a671-0x43a679
    x = i32[0x4dce9c]                                            ; 0x43a67b
end
if x >= i32[0x4dcea4] clip_right (signed), return 0     # starts right of the box ; 0x43a680-0x43a686
if y >= i32[0x4dcea8] clip_bottom (signed), return 0     # starts below the box ; 0x43a688-0x43a68e
if width <= 0 (signed), return 0                                 ; 0x43a690-0x43a692
if height <= 0 (signed), return 0                                ; 0x43a694-0x43a696
if width + x > i32[0x4dcea4] (signed), width = i32[0x4dcea4] - x     # cut at the right edge (exclusive) ; 0x43a698-0x43a6a9
if height + y > i32[0x4dcea8] (signed), height = i32[0x4dcea8] - y     # cut at the bottom edge (exclusive) ; 0x43a6ab-0x43a6bc
if width < 0 (signed), return 0     # cannot happen after the tests above ; 0x43a6be-0x43a6c0
if height < 0 (signed), return 0     # cannot happen after the tests above ; 0x43a6c2-0x43a6c4
u32 mode = argument 7                                            ; 0x43a6c6
if mode == 0     # sub 1 borrows                                 ; 0x43a6c9-0x43a6cc
    ScreenPictureCopyInSkippingZero 0x454a95(source, x, y, width, height, argument 6)     # pixel 0 transparent ; 0x43a6d2-0x43a6df
else
    if mode == 1     # any other mode (2 or more, or negative) copies nothing ; 0x43a6ce-0x43a6d0
        ScreenPictureCopyInOpaque 0x454b7f(source, x, y, width, height, argument 6) ; 0x43a6e1-0x43a6e9
    end
end
return 1     # jumps to the frame exit                           ; 0x43a6ee-0x43a6f3
i32 result = 0     # the shared 'return 0' of the clip tests 0x43a680-0x43a6c4 lands here ; 0x43a6f5
return result                                                    ; 0x43a6fb
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x1c     # 28 bytes of arguments ; 0x43a6f7-0x43a6fb
```
