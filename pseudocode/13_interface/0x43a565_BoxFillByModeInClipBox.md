# 0x43a565 BoxFillByModeInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a565 |
| Name | BoxFillByModeInClipBox |
| Range | 0x43a565-0x43a60f 170 sha256:069ec79017b3882e278988ef7b0832dccebfad7acb76128e087b0d2a76fbe5a3 |
| System | 13 |
| File | 13_interface/0x43a565_BoxFillByModeInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1252 |
| Rules | UI U4.2 |
| Arguments | stdcall ret 0x18; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14]; value:i32@[ebp+0x18] (mode 0: the shade change; mode 1: the palette index; not used by mode 2); mode:u32@[ebp+0x1c] (0 shade shift, 1 plain fill, 2 tint) |
| Returns | i32@eax 1 when the box is not clipped away (also for a mode other than 0 to 2, which draws nothing), 0 when nothing of it lies inside the drawing clip box |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (one past the last column); 0x4dcea8:i32 drawing clip box bottom (one past the last row) |
| Writes | none (the current surface's pixels, through the fill routines) |
| Random | none |
| Calls | 0x4549ee BoxFillShadeShift; 0x454944 BoxFillWithColor; 0x454a4a BoxFillTintByShade |
| Called by | 0x421070 OffScreenPictureWindowSurfaceMake; 0x424174 PlayerTurnBoxesDraw; 0x4242c8 StatsBarResearchDraw; 0x4247b3 StatsBarProductionDraw; 0x427324 SkirineenTechnologyDialogPicturePanelDraw; 0x43029d; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x43b40e HelpDialogPicturePanelDraw; 0x44b58f WorldMapViewSatelliteTerritoryCellsFillByMode; 0x44d167 MessagePictureWindowMake; 0x45aa34 ResearchDialogPicturePanelDraw |
| Data | none |
| Tests |  |

## What it does

Cuts the box to the drawing clip box (top and left raised to the clip, then nothing when it starts at or past the drawing clip box right or bottom or has no width or height, then width and height cut to the drawing clip box right and bottom; signed compares) and fills what is left by mode (UI .120624): 0 shifts each pixel's shade by value (0x4549ee), 1 fills with palette index value (0x454944), 2 tints by shade (0x454a4a).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x43a565-0x43a56a
i32 height = argument 4                                        ; 0x43a56b
i32 width = argument 3                                         ; 0x43a56e
i32 y = argument 2                                             ; 0x43a571
i32 x = argument 1                                             ; 0x43a574
ptr clip = 0x4dce9c     # drawing clip box: +0 left, +4 top, +8 right, +0xc bottom (right and bottom one past the last pixel) ; 0x43a577
if y < i32[clip + 4] (signed)     # above the drawing clip box top: cut the rows above it off ; 0x43a57c-0x43a57f
    height = height - (i32[clip + 4] - y)                      ; 0x43a581-0x43a586
    y = i32[clip + 4]                                          ; 0x43a588
end
if x < i32[clip + 0] (signed)     # left of the drawing clip box left: cut the columns before it off ; 0x43a58b-0x43a58d
    width = width - (i32[clip + 0] - x)                        ; 0x43a58f-0x43a593
    x = i32[clip + 0]                                          ; 0x43a595
end
if x >= i32[clip + 8] (signed), return 0     # starts at or right of the drawing clip box right ; 0x43a597-0x43a59a
if y >= i32[clip + 0xc] (signed), return 0     # starts at or below the drawing clip box bottom ; 0x43a59c-0x43a59f
if width <= 0 (signed), return 0                               ; 0x43a5a1-0x43a5a3
if height <= 0 (signed), return 0                              ; 0x43a5a5-0x43a5a7
if width + x > i32[clip + 8] (signed)     # the sum wraps ; 0x43a5a9-0x43a5af
    width = i32[clip + 8] - x                                  ; 0x43a5b1-0x43a5b4
end
if height + y > i32[clip + 0xc] (signed)     # the sum wraps ; 0x43a5b6-0x43a5bc
    height = i32[clip + 0xc] - y                               ; 0x43a5be-0x43a5c1
end
if width < 0 (signed), return 0     # cannot happen after the tests above unless a sum wrapped ; 0x43a5c3-0x43a5c5
if height < 0 (signed), return 0     # likewise ; 0x43a5c7-0x43a5c9
u32 mode = argument 6                                          ; 0x43a5cb
if mode == 0     # sub 1 borrows ; 0x43a5ce-0x43a5d1
    BoxFillShadeShift 0x4549ee(x, y, width, height, argument 5)     # argument 5: the shade change; then jumps past the other fills ; 0x43a5da-0x43a5e6
else if mode == 1                                              ; 0x43a5d3
    BoxFillWithColor 0x454944(x, y, width, height, argument 5)     # argument 5: the palette index; then jumps past the other fills ; 0x43a5e8-0x43a5f4
else if mode == 2     # dec; any other mode jumps past the fills and draws nothing (0x43a5d8) ; 0x43a5d5-0x43a5d8
    BoxFillTintByShade 0x454a4a(x, y, width, height)           ; 0x43a5f6-0x43a5fa
end
return 1     # the box was not clipped away, whatever the mode ; 0x43a5ff-0x43a604
# every "return 0" above jumps here
return 0                                                       ; 0x43a606
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x18            ; 0x43a608-0x43a60c
```
