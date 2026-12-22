# 0x421a1d SpriteFrameSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421a1d |
| Name | SpriteFrameSet |
| Range | 0x421a1d-0x421ac3 166 sha256:c33a1da3022363f32380ef01dc81ff99a9bbf5a58dd475ee2f890b4d012158ab |
| System | 14 |
| File | 14_graphics/0x421a1d_SpriteFrameSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 751 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; sprite:ptr@[ebp+8] (moving-sprite record); frame:i32@[ebp+0xc] (frame number, the script entry with bit 15 clear, or the stepped frame of opcodes 4 and 5, sign-extended) |
| Returns | none |
| Reads | sprite +0x6:i32 x x 256, +0xa:i32 y x 256, +0xe:i16 left, +0x10:i16 top, +0x12:i16 width, +0x14:i16 height, +0x1a:ptr frame list, +0x20:u16 frame delay; frame record (16 bytes) +0:i16 hot spot x, +2:i16 hot spot y, +4:i16 width, +6:i16 height, +8:ptr picture |
| Writes | sprite +0x16:ptr current frame record, +0x1e:u16 wait (the frame delay); the changed area 0x4bce78 through SpriteChangedAreaAddRectangle 0x4218de |
| Random | none |
| Calls | 0x4218de SpriteChangedAreaAddRectangle |
| Called by | 0x421ac3 SpriteScriptsAndMovesStep |
| Data | sprite_groups.json#group_table; sprite_groups.json#animation |
| Tests | T3-0x421a1d-01 |

## What it does

Shows frame number n of a sprite's frame list: adds the sprite's old rectangle (+0xe to +0x14) to the changed area, sets its wait to its frame delay (+0x20), makes record n (list + 16 n) the current frame unless that record has no loaded picture or is 0 x 0 (then the list's first record), and adds the new frame's rectangle at (x / 256 + hot spot x, y / 256 + hot spot y, width, height) to the changed area. The sprite's own rectangle 16-bit values are left for the draw 0x421569 to set.

## How it is used

Called by the animation script interpreter 0x421ac3 for a frame entry (0x421b35) and for the frame stepping opcodes 4 (0x421c47) and 5 (0x421cba).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x421a1d-0x421a21
i32 frame_number = argument 2                                ; 0x421a22
ptr sprite = argument 1                                      ; 0x421a25
SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14]))     # the sprite's old rectangle: left, top, width, height ; 0x421a28-0x421a3c
u16[sprite + 0x1e] = u16[sprite + 0x20]     # wait = the frame delay ; 0x421a41-0x421a45
ptr frame_list = u32[sprite + 0x1a]     # 16-byte frame records ; 0x421a49-0x421a4e
if u32[frame_list + frame_number * 16 + 0x8] == 0 or (u16[frame_list + frame_number * 16 + 0x4] == 0 and u16[frame_list + frame_number * 16 + 0x6] == 0)     # the frame's picture is not loaded (+8), or it is 0 x 0 (width +4, height +6); the frame number is not checked against the list's length ; 0x421a51-0x421a76
    u32[sprite + 0x16] = u32[sprite + 0x1a]     # the list's first record instead; jumps to 0x421a89 ; 0x421a78-0x421a7e
else
    u32[sprite + 0x16] = frame_list + frame_number * 16     # the current frame record ; 0x421a80-0x421a86
end
ptr frame = u32[sprite + 0x16]                               ; 0x421a89
i32 height = sx16(i16[frame + 0x6])                          ; 0x421a8c-0x421a90
i32 width = sx16(i16[frame + 0x4])                           ; 0x421a91-0x421a98
i32 top = (i32[sprite + 0xa] >> 8) + sx16(i16[frame + 0x2])     # y in pixels (shift right, rounds toward minus infinity) plus the frame's hot spot y ; 0x421a99-0x421aa8
i32 left = (i32[sprite + 0x6] >> 8) + sx16(i16[frame + 0x0])     # x in pixels (shift right, rounds toward minus infinity) plus the frame's hot spot x ; 0x421aa9-0x421ab7
SpriteChangedAreaAddRectangle 0x4218de(left, top, width, height)     # the new frame's rectangle; the sprite's rectangle 16-bit values +0xe to +0x14 are not changed here ; 0x421ab8
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x421abd-0x421ac0
```
