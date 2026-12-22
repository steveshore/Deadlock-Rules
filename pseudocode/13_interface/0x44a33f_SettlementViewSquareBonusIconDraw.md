# 0x44a33f SettlementViewSquareBonusIconDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a33f |
| Name | SettlementViewSquareBonusIconDraw |
| Range | 0x44a33f-0x44a387 72 sha256:1a8ad8947cc152f21023e8aacd2b68d901aadef3705af889180f0ccd7cfb8f98 |
| System | 13 |
| File | 13_interface/0x44a33f_SettlementViewSquareBonusIconDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1640 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 0xc; point_x:i32@[ebp+8] (x of the square's point); point_y:i32@[ebp+0xc] (y of the square's point); bonus:i32@[ebp+0x10] (resource code of the square's bonus, 1 to 10) |
| Returns | none (eax holds 0x43a60f's result, not read) |
| Reads | 0x480be4:i32 icon frame by resource code (indexed); 0x48276c:address frame records of sprite group 8, resource icons, 16 bytes each: + 0 and + 2 i16 hot spot, + 4 and + 6 i16 width and height, + 8 ptr loaded picture |
| Writes | none |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44a66f SettlementViewDraw |
| Data | formula_tables.json#tables.settlement_bonus_icon_frame; sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the resource icon of a bonus square, 50 pixels right and 40 down of the square's point plus the frame's hot spot offsets, with pixel 0 transparent.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44a33f-0x44a340
i32 frame_number = i32[0x480be4 + argument 3 * 4]     # settlement_bonus_icon_frame: the frame by resource code ; 0x44a342-0x44a345
ptr frame_record = 0x48276c + frame_number * 16     # sprite group 008, resource icons ; 0x44a34c-0x44a34f
i32 width = sx16(i16[frame_record + 4])                      ; 0x44a357, 0x44a361
i32 height = sx16(i16[frame_record + 6])                     ; 0x44a35c
i32 top = sx16(i16[frame_record + 2]) + argument 2 + 40     # the frame's hot spot y ; 0x44a366-0x44a36d
i32 left = sx16(i16[frame_record]) + argument 1 + 50     # the frame's hot spot x ; 0x44a371-0x44a377
ScreenPictureCopyInClipped 0x43a60f(ptr[frame_record + 8], left, top, width, height, width, 0)     # the loaded picture; mode 0: pixel 0 transparent ; 0x44a355-0x44a37e
frame pop ebp; ret 0xc                                       ; 0x44a383-0x44a384
```
