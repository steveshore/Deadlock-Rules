# 0x42426d StatsBarIconReadAndDrawCentered
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42426d |
| Name | StatsBarIconReadAndDrawCentered |
| Range | 0x42426d-0x4242c8 91 sha256:0c623c919d2a914d3d11d5e04b9b40e8d1a635c2ecaf3c41dff2964f1a7b97c1 |
| System | 13 |
| File | 13_interface/0x42426d_StatsBarIconReadAndDrawCentered.md |
| Status | written |
| Build order | 3 |
| Tracker | 809 |
| Rules |  |
| Arguments | stdcall ret 0x18; left:i32@[ebp+8] (box left); top:i32@[ebp+0xc] (box top); box_width:i32@[ebp+0x10]; box_height:i32@[ebp+0x14]; frame_record:ptr@[ebp+0x18] (sprite frame record); pixels:ptr@[ebp+0x1c] (the caller's buffer, width x height bytes of the frame) |
| Returns | none (eax holds the result of 0x43a60f) |
| Reads | frame record +0x4:i16 width, +0x6:i16 height, +0xc:i32 file offset of the pixels in SPRITELG.DAT |
| Writes | the caller's buffer (argument 6): width x height bytes, the picture (through 0x4406c7); the pixels of the current surface |
| Random | none |
| Calls | 0x4406c7 FileBytesAtOffsetRead; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw |
| Data | sprite_groups.json#groups; sprite_groups.json#sprite_file |
| Tests |  |

## What it does

Reads one frame of SPRITELG.DAT into the caller's buffer (0x4406c7) and copies it onto the current surface centered in the given box, with pixel 0 transparent (0x43a60f); each half of the free space is rounded toward zero.

## How it is used

Draws the icon of the stats bar's Research part (0x4242c8, record 0x4836ac) and Morale part (0x4245b5, record 0x48369c) in a box 24 pixels wide at the part's left edge, each time read from the file again.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x42426d-0x424272
ptr pixels = argument 6     # the caller's buffer            ; 0x424273
ptr frame_record = argument 5                                ; 0x424276
i32 width = sx16(i16[frame_record + 0x4])                    ; 0x424279
i32 height = sx16(i16[frame_record + 0x6])                   ; 0x42427d
i32 file_offset = i32[frame_record + 0xc]                    ; 0x424281
FileBytesAtOffsetRead 0x4406c7(0x478147 "SPRITELG.DAT", pixels, file_offset, width * height)     # the product signed, lower 32 bits kept; the result is not read, so after a failed read the buffer is drawn as it is ; 0x424284-0x424291
i32 top = argument 2 + (argument 4 - height) / 2     # box top, box height; signed, rounds toward zero ; 0x42429b-0x4242a7
i32 left = argument 1 + (argument 3 - width) / 2     # box left, box width; signed, rounds toward zero ; 0x4242ab-0x4242b7
ScreenPictureCopyInClipped 0x43a60f(pixels, left, top, width, height, width, 0)     # mode 0: pixel 0 transparent ; 0x424296-0x42429a, 0x4242aa, 0x4242ba-0x4242bc
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x18           ; 0x4242c1-0x4242c5
```
