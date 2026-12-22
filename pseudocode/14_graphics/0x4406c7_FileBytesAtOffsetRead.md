# 0x4406c7 FileBytesAtOffsetRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4406c7 |
| Name | FileBytesAtOffsetRead |
| Range | 0x4406c7-0x440730 105 sha256:76f1c4893a7e0b297f50dfb6175d6130ba25423d478320100121a6ee3354b5f9 |
| System | 14 |
| File | 14_graphics/0x4406c7_FileBytesAtOffsetRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1375 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; file_name:ptr@[ebp+8] (zero-ended name; every caller passes a 'SPRITELG.DAT' string); buffer:ptr@[ebp+0xc]; file_offset:i32@[ebp+0x10] (bytes from the start of the file; every caller passes a frame record's + 0xc); byte_count:u32@[ebp+0x14] (every caller passes the frame's width x height) |
| Returns | i32@eax 1 when the seek reached file_offset and byte_count bytes were read (or byte_count is 0xffffffff, whatever was read); 0 when an argument is 0, the file does not open or the seek or read falls short |
| Reads | none (the file) |
| Writes | buffer+0-buffer+byte_count:u8 the bytes read |
| Random | none |
| Calls | 0x46584b; 0x4658c3; 0x4658b7; 0x4658c9 |
| Called by | 0x42426d StatsBarIconReadAndDrawCentered; 0x43a978 PanelPictureListItemDrawOnDeviceContext; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b39b PaintingDrawCenteredFromFile; 0x43c940 StillPictureWindowMake; 0x44b5d8 WorldMapViewSatelliteMarkerReadAndDraw; 0x44d167 MessagePictureWindowMake; 0x4546ad AdvisorClipStillPictureShow |
| Data | none |
| Tests |  |

## What it does

Opens the named file for reading (_lopen mode 0), seeks to file_offset from its start, reads byte_count bytes into the buffer and closes it; returns 1 on a full read, else 0. Nothing is done and 0 is returned when the name, the buffer or the count is 0.

## How it is used

All 8 callers read one sprite frame's pixels from SPRITELG.DAT into a buffer each time they draw it (UI mghqw6rscwp.271192).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4406c7-0x4406cd
u32 byte_count = argument 4                                     ; 0x4406ce
ptr file_name = argument 1                                      ; 0x4406d1
i32 result = 0                                                  ; 0x4406d4
if byte_count == 0, return 0                                    ; 0x4406d6-0x4406d8
if argument 2 == 0, return 0     # buffer (argument 2) not given ; 0x4406da-0x4406de
if file_name == 0, return 0                                     ; 0x4406e0-0x4406e2
i32 file = _lopen 0x46584b(file_name, 0)     # read only; kept in the local [ebp - 4] ; 0x4406e4-0x4406ec
if file == -1, return 0     # not opened                        ; 0x4406ef-0x4406f0
if _llseek 0x4658c3(file, argument 3, 0) == argument 3     # file_offset (argument 3), from the start of the file ; 0x4406f2-0x440702
{
    i32 bytes_read = _lread 0x4658b7(file, argument 2, byte_count)     # into the buffer (argument 2) ; 0x440704-0x44070b
    if byte_count == bytes_read or byte_count == -1     # the second test is of the count asked, not of the count read ; 0x440710-0x440717
    {
        result = 1                                              ; 0x440719
    }
}
_lclose 0x4658c9(file)                                          ; 0x44071e-0x440721
return result                                                   ; 0x440726
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x10     ; 0x440728-0x44072d
```
