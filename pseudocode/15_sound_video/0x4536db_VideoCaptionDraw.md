# 0x4536db VideoCaptionDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4536db |
| Name | VideoCaptionDraw |
| Range | 0x4536db-0x45374c 113 sha256:e0bbef991324df48f803df2fdf0fe95c5b37d8973b69ac5a5de3038d67074bb7 |
| System | 15 |
| File | 15_sound_video/0x4536db_VideoCaptionDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1847 |
| Rules | UI U11 |
| Arguments | stdcall ret 8; caption:ptr@[ebp+8] (the caption text, video window long 4; 0: none); surface:u32@[ebp+0xc] (the video window's drawing surface number; 0: none) |
| Returns | none |
| Reads | 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4a7604:i32 movie scale; 0x4dd8fc:u32 screen font slot |
| Writes | none |
| Random | none |
| Calls | 0x44fa8b FontSelect; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x44f902 TextHeightInPixels; 0x44f947 TextHorizontalCenteringOffset; 0x44faf7 TextDraw |
| Called by | 0x4537db VideoFrameDraw |
| Data | none |
| Tests |  |

## What it does

When the caption and the surface are both given, draws the caption on the surface in bitmap font 0 and color 0xff: x = (surface width / scale - text width) / 2, y = (surface height - 12) / scale - text height (lines x (line height + 1)); the divisions are signed and round toward zero, the halving rounds toward minus infinity. Then selects surface 1 and the screen font 0x4dd8fc again.

## How it is used

Called by the movie frame routine 0x4537db (at 0x453867) when Subtitles (0x47fae8) is on and the window has a caption (window long 4); UI .101182.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4536db-0x4536df
u32 surface = argument 2     # the video window's drawing surface number ; 0x4536e0
ptr caption = argument 1     # the caption text (window long 4)   ; 0x4536e3
if caption != 0 and surface != 0                                 ; 0x4536e6-0x4536ec
    FontSelect 0x44fa8b(0)     # selects font slot 0 (bitmap font 0) ; 0x4536ee-0x4536f0
    ScreenSurfaceSelectAsCurrent 0x439f66(surface)     # selects the surface: its width 0x4d2d74 and height 0x4d2d78 ; 0x4536f5-0x4536f6
    i32 text_height = TextHeightInPixels 0x44f902(caption)     # lines x (line height + 1) ; 0x4536fb-0x453702
    i32 y = (i32[0x4d2d78] - 12) / i32[0x4a7604] - text_height     # 0x4d2d78 surface height, 0x4a7604 movie scale; signed, rounds toward zero ; 0x453707-0x453718
    i32 x = TextHorizontalCenteringOffset 0x44f947(i32[0x4d2d74] / i32[0x4a7604], caption)     # centered: (surface width / scale, signed, rounds toward zero - text width) / 2, rounds toward minus infinity ; 0x45371a-0x453729
    TextDraw 0x44faf7(x, y, caption, 0xff)     # draws the text in color 0xff ; 0x4536fb, 0x45371a, 0x45372e-0x45372f
    ScreenSurfaceSelectAsCurrent 0x439f66(1)     # selects surface 1 again ; 0x453734-0x453736
    FontSelect 0x44fa8b(u32[0x4dd8fc])     # 0x4dd8fc screen font slot: selected again ; 0x45373b-0x453741
end
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x453746-0x453749
```
