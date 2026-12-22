# 0x44c92f SpriteFrameListPixelCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c92f |
| Name | SpriteFrameListPixelCount |
| Range | 0x44c92f-0x44c958 41 sha256:da24998399f690af5d0da72f7c7aecc501e619cc270f5f28a4dc3f6eb49e7e8c |
| System | 14 |
| File | 14_graphics/0x44c92f_SpriteFrameListPixelCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1691 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; frame_record:ptr@[ebp+8] (first frame record of a frame list, 16-byte records) |
| Returns | i32@eax the sum of width x height of the records up to the first record of width 0 (0 for an empty list) |
| Reads | frame record +4 (i16 width), +6 (i16 height) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44c958 SpriteGroupPixelCount; 0x44cbdb SpriteSetLoadWithLastGroupsCut |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Gives the number of pixel bytes of a run of frame records: the sum of width x height (signed 16-bit values, products and sum 32-bit) of each record, stopping at the first record whose width is 0 (the height is not tested).

## How it is used

0x44c958 passes a group's whole frame list (the bytes a group needs); the low-memory loader 0x44cbdb passes the list from its second record, the bytes saved by cutting the group to its first frame.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44c92f-0x44c932
ptr frame_record = argument 1     # first frame record of the list to sum ; 0x44c933
i32 total_pixels = 0                                             ; 0x44c936
while u16[frame_record + 0x4] != 0     # width; the list ends at the first record of width 0 (height not tested); tested before each pass ; 0x44c938, 0x44c94a-0x44c94f
    i32 frame_pixels = sx16(i16[frame_record + 0x4]) * sx16(i16[frame_record + 0x6])     # width x height; signed, lower 32 bits kept ; 0x44c93a-0x44c942
    total_pixels = total_pixels + frame_pixels                   ; 0x44c945
    frame_record = frame_record + 0x10                           ; 0x44c947
end
return total_pixels                                              ; 0x44c951
frame pop ebx; pop ebp; ret 4                                    ; 0x44c953-0x44c955
```
