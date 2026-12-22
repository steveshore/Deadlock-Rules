# 0x44c9e3 SpriteFrameListReadSecondFrameAsFirst
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c9e3 |
| Name | SpriteFrameListReadSecondFrameAsFirst |
| Range | 0x44c9e3-0x44ca5e 123 sha256:096d7b78df5b8e4ab3a2a633748d0468553381f26ef1daf6e977e39190801bb8 |
| System | 14 |
| File | 14_graphics/0x44c9e3_SpriteFrameListReadSecondFrameAsFirst.md |
| Status | written |
| Build order | 0 |
| Tracker | 1694 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; file:u32@[ebp+8] (open handle of SPRITELG.DAT); frame_record:ptr@[ebp+0xc] (first frame record of the group's frame list); destination:ptr@[ebp+0x10] (memory for the pixels) |
| Returns | i32@eax the second record's width x height (the bytes read), or 0 when the list is empty or a seek or read falls short |
| Reads | frame record +4 (i16 width; u16 tested), +6 (i16 height), +0xc (u32 file offset of the pixels); SPRITELG.DAT bytes |
| Writes | frame record +8 (u32 loaded picture pointer: the first record's set to destination, the others' to 0); destination memory (the second frame's 8-bit pixels) |
| Random | none |
| Calls | 0x4658f3; 0x465827 |
| Called by | 0x44cbdb SpriteSetLoadWithLastGroupsCut |
| Data | sprite_groups.json#groups; sprite_groups.json#sprite_file |
| Tests |  |

## What it does

Loads a cut-down group of one picture: unless the first record's width is 0, it seeks to the SECOND record's file offset, reads the second record's width x height bytes into memory, gives them to the FIRST record's picture pointer and sets the picture pointers of the records from the second on to 0, up to the first record of width 0. Returns the bytes read.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x44c9e3-0x44c9e9
ptr frame_record = argument 2     # first frame record of the group's list ; 0x44c9ea
if u16[frame_record + 0x4] == 0     # the list has no frame      ; 0x44c9ed-0x44c9f2
    return 0                                                     ; 0x44c9f4-0x44c9f6
end
ptr first_record = frame_record                                  ; 0x44c9f8
frame_record = frame_record + 0x10     # the SECOND record (the closing record when the group has one frame) ; 0x44c9fa
i32 frame_bytes = sx16(i16[frame_record + 0x4]) * sx16(i16[frame_record + 0x6])     # the second record's width x height; signed, lower 32 bits kept ; 0x44c9fd-0x44ca05
u32 position = SetFilePointer 0x4658f3(argument 1 file handle, u32[frame_record + 0xc] the second record's file offset, 0 no high part, 0 from the file start) ; 0x44ca08-0x44ca12
if position != u32[frame_record + 0xc]                           ; 0x44ca17-0x44ca1a
    return 0                                                     ; 0x44ca39-0x44ca3b
end
ReadFile 0x465827(argument 1 file handle, argument 3 destination, frame_bytes, address of bytes_read (local_0x4), 0 no overlapped)     # its result is not tested ; 0x44ca1c-0x44ca29
if u32 bytes_read != frame_bytes                                 ; 0x44ca2e-0x44ca33
    return 0                                                     ; 0x44ca35-0x44ca37
end
u32[first_record + 0x8] = argument 3     # the FIRST record's picture is the second frame's pixels ; 0x44ca3d-0x44ca40
while u16[frame_record + 0x4] != 0     # from the second record on, up to the first record of width 0; tested before each pass ; 0x44ca43, 0x44ca4d-0x44ca52
    u32[frame_record + 0x8] = 0     # not loaded                 ; 0x44ca45-0x44ca47
    frame_record = frame_record + 0x10                           ; 0x44ca4a
end
return frame_bytes     # the second record's size                ; 0x44ca54
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc       ; 0x44ca56-0x44ca5b
```
