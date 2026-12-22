# 0x430c82 UnitIconSelectedFrameDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430c82 |
| Name | UnitIconSelectedFrameDraw |
| Range | 0x430c82-0x430cc3 65 sha256:72d87a16b1bdd64e00d90302374077f641dfc5bc901c47a6d93883dca2259cbd |
| System | 13 |
| File | 13_interface/0x430c82_UnitIconSelectedFrameDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1048 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (cell point less 16); y:i32@[ebp+0xc] (cell point less 32); frame:i32@[ebp+0x10] (frame number; the only caller passes 0) |
| Returns | none |
| Reads | 0x479548:ptr frame list of sprite group 18, selection frames; frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | none |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x430cff WorldMapViewUnitIconAtStackPlaceDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws a frame of sprite group 18, the selected unit's frame, with pixel 0 transparent at (x + 16, y + 32) plus the frame's hot spot.

## How it is used

Its only caller passes frame 0 and the cell point less (16, 32), so the frame sits at the cell point plus its hot spot.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430c82-0x430c83
ptr frame_record = ptr[0x479548] + (argument 3 << 4)     # sprite group 18 (the selected unit's frame), frame number argument 3; 16-byte frame records ; 0x430c85-0x430c8b
ScreenPictureCopyInClipped 0x43a60f(ptr[frame_record + 8], sx16(i16[frame_record + 0]) + argument 1 + 16, sx16(i16[frame_record + 2]) + argument 2 + 32, sx16(i16[frame_record + 4]), sx16(i16[frame_record + 6]), sx16(i16[frame_record + 4]), 0)     # x + 16 and y + 32 plus the hot spot; width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x430c91-0x430cba
frame pop ebp; ret 0xc                                           ; 0x430cbf-0x430cc0
```
