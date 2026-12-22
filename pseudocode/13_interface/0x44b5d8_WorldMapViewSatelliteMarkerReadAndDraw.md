# 0x44b5d8 WorldMapViewSatelliteMarkerReadAndDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b5d8 |
| Name | WorldMapViewSatelliteMarkerReadAndDraw |
| Range | 0x44b5d8-0x44b63f 103 sha256:41aa6e1e0dace489de5d71ee527d329f25517878d13d43a6b62bf9409b9cc1c4 |
| System | 13 |
| File | 13_interface/0x44b5d8_WorldMapViewSatelliteMarkerReadAndDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1658 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0xc; frame_record:ptr@[ebp+8] (sprite frame record); x:i32@[ebp+0xc] (left edge); bottom:i32@[ebp+0x10] (the row below the marker's last row) |
| Returns | none (eax holds 0x43a60f's result, not read) |
| Reads | 0x480c68 text 'SPRITELG.DAT'; frame_record + 4:i16 width; frame_record + 6:i16 height; frame_record + 0xc:i32 offset of the pixels in SPRITELG.DAT |
| Writes | the 1,024-byte pixel buffer at [ebp-0x400] (through 0x4406c7) |
| Random | none |
| Calls | 0x4406c7 FileBytesAtOffsetRead; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44b63f WorldMapViewSatelliteTerritoryMarkersDraw |
| Data | strings.json#tables.code_literals; sprite_groups.json#sprite_file |
| Tests |  |

## What it does

Reads a frame's pixels from SPRITELG.DAT and draws them with pixel 0 transparent, the left edge at x and the last row just above the given bottom. A marker that would reach above row 0 starts at row 0 and loses its lower rows.

## How it is used

The frames passed are the 13 x 11 race markers and the race icons (frame 20 of sprite groups 104 to 110).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffc00; push ebx; push esi; push edi     # 0x400 bytes of locals: the pixel buffer ; 0x44b5d8-0x44b5e3
ptr frame_record = argument 1                                ; 0x44b5e4
i32 file_offset = i32[frame_record + 0xc]     # where the frame's pixels start in SPRITELG.DAT ; 0x44b5e7
i32 rows = sx16(i16[frame_record + 6])     # the frame's height ; 0x44b5ea
i32 top = argument 3 - rows                                  ; 0x44b5ee-0x44b5f1
if top < 0 (signed)                                          ; 0x44b5f3-0x44b5f5
    rows = rows + top     # only the rows that fit, counted from the picture's top: its lower part is lost ; 0x44b5f7
    top = 0                                                  ; 0x44b5f9
end
i32 byte_count = sx16(i16[frame_record + 4]) * sx16(i16[frame_record + 6])     # width x full height; not checked against the 1,024 bytes of the buffer ; 0x44b5fb-0x44b603
FileBytesAtOffsetRead 0x4406c7(0x480c68 "SPRITELG.DAT", address of local_0x400, file_offset, byte_count)     # the result is not tested ; 0x44b606-0x44b614
i32 width = sx16(i16[frame_record + 4])                      ; 0x44b61b, 0x44b621
ScreenPictureCopyInClipped 0x43a60f(address of local_0x400, argument 2, top, width, rows, width, 0)     # mode 0: pixel 0 transparent ; 0x44b619-0x44b631
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x44b636-0x44b63c
```
