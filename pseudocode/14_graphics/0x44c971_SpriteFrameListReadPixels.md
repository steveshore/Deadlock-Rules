# 0x44c971 SpriteFrameListReadPixels
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c971 |
| Name | SpriteFrameListReadPixels |
| Range | 0x44c971-0x44c9e3 114 sha256:8ae7ebd47b86c0f233b405bc0dface529ceea36346984a5a6a4c2371de214f57 |
| System | 14 |
| File | 14_graphics/0x44c971_SpriteFrameListReadPixels.md |
| Status | written |
| Build order | 0 |
| Tracker | 1693 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; file:u32@[ebp+8] (open handle of SPRITELG.DAT); frame_record:ptr@[ebp+0xc] (first frame record of the group's frame list); destination:ptr@[ebp+0x10] (memory for the pixels) |
| Returns | i32@eax the bytes read (the sum of width x height of the frames), or 0 when a seek does not reach the record's offset or a read gives fewer bytes |
| Reads | frame record +4 (i16 width), +6 (i16 height), +0xc (u32 file offset of the pixels); SPRITELG.DAT bytes |
| Writes | frame record +8 (u32 loaded picture pointer); destination memory (the frames' 8-bit pixels, one after another) |
| Random | none |
| Calls | 0x4658f3; 0x465827 |
| Called by | 0x44cad7 SpriteSetReadIntoBlock; 0x44cbdb SpriteSetLoadWithLastGroupsCut; 0x44ce6c SpriteSetGlobalLoad |
| Data | sprite_groups.json#groups; sprite_groups.json#sprite_file |
| Tests |  |

## What it does

Reads every frame of a frame list from SPRITELG.DAT into memory, one after another: for each record up to the first of width 0 it seeks to the record's +0xc from the file start, reads width x height bytes and sets the record's picture pointer (+8) to them. Returns the total bytes, or 0 at the first seek or read that falls short (the records already read keep their pointers).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x44c971-0x44c979
ptr destination = argument 3     # memory the pixels go into     ; 0x44c97a
ptr frame_record = argument 2     # first frame record of the group's list ; 0x44c97d
i32 total_bytes = 0     # local_0x4                              ; 0x44c980-0x44c982
while u16[frame_record + 0x4] != 0     # width; the list ends at the first record of width 0 (height not tested); tested before each pass ; 0x44c985, 0x44c9d0-0x44c9d5
    i32 frame_bytes = sx16(i16[frame_record + 0x4]) * sx16(i16[frame_record + 0x6])     # width x height; signed, lower 32 bits kept ; 0x44c987-0x44c98f
    u32 position = SetFilePointer 0x4658f3(argument 1 file handle, u32[frame_record + 0xc] file offset of the pixels, 0 no high part, 0 from the file start) ; 0x44c992-0x44c99c
    if position != u32[frame_record + 0xc]                       ; 0x44c9a1-0x44c9a4
        return 0                                                 ; 0x44c9c1-0x44c9c3
    end
    ReadFile 0x465827(argument 1 file handle, destination, frame_bytes, address of bytes_read (local_0x8), 0 no overlapped)     # its result is not tested ; 0x44c9a6-0x44c9b1
    if u32 bytes_read != frame_bytes                             ; 0x44c9b6-0x44c9bb
        return 0                                                 ; 0x44c9bd-0x44c9bf
    end
    u32[frame_record + 0x8] = destination     # the frame's loaded picture ; 0x44c9c5
    destination = destination + frame_bytes                      ; 0x44c9c8
    total_bytes = total_bytes + frame_bytes                      ; 0x44c9ca
    frame_record = frame_record + 0x10                           ; 0x44c9cd
end
return total_bytes                                               ; 0x44c9d7
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x44c9da-0x44c9e0
```
