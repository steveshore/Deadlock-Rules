# 0x44cbdb SpriteSetLoadWithLastGroupsCut
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44cbdb |
| Name | SpriteSetLoadWithLastGroupsCut |
| Range | 0x44cbdb-0x44cda3 456 sha256:2d68380aab17d2eec0d9af45539585b8aa11e6f02bb9bbf55a392ea17dfcf54f |
| System | 14 |
| File | 14_graphics/0x44cbdb_SpriteSetLoadWithLastGroupsCut.md |
| Status | written |
| Build order | 3 |
| Tracker | 1697 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; groups:ptr@[ebp+8] (array of the set's group numbers, 32-bit each); count:i32@[ebp+0xc] (number of groups in the array); bytes:i32@[ebp+0x10] (pixel bytes of the groups not yet loaded, as 0x44cf46 summed them; lowered in place as groups are cut) |
| Returns | u32@eax 1 when the set, with its last groups cut to one picture, was read and put in the ring; 0 when no cut gives a block, SPRITELG.DAT cannot be opened or the ring is full (the read checks test the moved read place, never 0) |
| Reads | 0x577fa0-0x5780c8:u32 loaded sprite group bits (32-bit value group >> 2, bit group & 3); 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (UI U10.1); groups array |
| Writes | 0x577fa0-0x5780c8:u32 loaded sprite group bits (each read group's bit set; cleared again on failure by 0x44c8f0); loaded groups array (in the block after the pixels); memory block (through 0x44c971 and 0x44c9e3) |
| Random | none |
| Calls | 0x44c92f SpriteFrameListPixelCount; 0x41f1a0 MemoryAllocationTableAllocate; 0x46582d; 0x44c971 SpriteFrameListReadPixels; 0x44c9e3 SpriteFrameListReadSecondFrameAsFirst; 0x46590b; 0x44ca5e SpriteSetRingAdd; 0x44c8f0 SpriteGroupMarkUnloaded; 0x41f260 MemoryAllocationTableFree |
| Called by | 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | sprite_groups.json#sprite_file; sprite_groups.json#group_table; sprite_groups.json#loading |
| Tests |  |

## What it does

Cuts the groups not yet loaded to their first picture one at a time from the end of the list (never the first group), lowering the bytes by each cut group's frames from frame 1 on, until a 'P Sprite' block of the bytes plus 4 bytes per group can be had; then reads the whole groups (0x44c971) and the cut ones (0x44c9e3, frame 1's pixels given to frame 0) into it, sets their bits and puts the set in the ring (0x44ca5e), returning 1. On a failed open or a refused set it closes the handle, marks the groups read so far unloaded, frees the block and returns 0.

## How it is used

The last resort of SpriteSetLoadFreeingOldSets 0x44cf46, reached only when every set has been freed and the whole set still does not fit.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x44cbdb-0x44cbe3
ptr groups = argument 1     # array of 32-bit group numbers      ; 0x44cbe4
i32 cut_index = argument 2 count     # local_0x4; the groups from this index on are cut to one picture ; 0x44cbe7-0x44cbea
i32 array_bytes = argument 2 count << 2 (wraps)     # local_0x8; room for the loaded groups array ; 0x44cbed-0x44cbf3
ptr memory = 0     # local_0xc                                   ; 0x44cbf6-0x44cbf8
while memory == 0     # entered at this test (0x44cbfb jumps to it); memory is 0 on entry; bytes is argument 3, the bytes the set needs, lowered in place ; 0x44cbfb, 0x44cc53-0x44cc57
    cut_index = cut_index - 1; if cut_index == 0, leave the loop     # group 0 is never cut ; 0x44cc59-0x44cc5c
    u32 group = u32[groups + cut_index * 4]                      ; 0x44cbfd-0x44cc00
    u32 group_bit = 1 << (group & 3)                             ; 0x44cc03-0x44cc0d
    if u32[0x577fa0 + (group >> 2) * 4] loaded_sprite_group_bits & group_bit == 0     # not loaded yet; shift unsigned ; 0x44cc0f-0x44cc21
        bytes = bytes - SpriteFrameListPixelCount 0x44c92f(u32[0x479470 + u32[groups + cut_index * 4] * 12] sprite_group_table frame list + 0x10)     # the group's frames from frame 1 on; frame 0's room is kept ; 0x44cc23-0x44cc3c
        memory = MemoryAllocationTableAllocate 0x41f1a0(0x497785 "P Sprite", bytes + array_bytes)     # named memory block; 0 when it cannot be had ; 0x44cc3f-0x44cc50
    end
end
if memory == 0     # no cut made the set fit, or no group after the first was left to cut ; 0x44cc5e-0x44cc62
    return 0     # jumps to the frame exit                       ; 0x44cc64-0x44cc66
end
ptr loaded_groups = memory + bytes     # local_0x10; the array after the pixels ; 0x44cc6b-0x44cc71
i32 loaded_count = 0     # local_0x14                           ; 0x44cc74-0x44cc76
ptr read_place = memory     # local_0x18; where the next group's pixels go ; 0x44cc79-0x44cc7c
i32 index = 0                                                    ; 0x44cc7f
while index < argument 2 count (signed)     # tested before each pass ; 0x44cc81-0x44cc84, 0x44cd50-0x44cd53
    u32 group = u32[groups + index * 4]                          ; 0x44cc8a
    u32 group_bit = 1 << (group & 3)     # local_0x1c             ; 0x44cc8d-0x44cc99
    if u32[0x577fa0 + (group >> 2) * 4] loaded_sprite_group_bits & group_bit == 0     # not loaded yet; shift unsigned ; 0x44cc9c-0x44ccb1
        u32 file = CreateFileA 0x46582d(0x497778 "SPRITELG.DAT", 0x80000000 read access, 0 no sharing, 0 no security attributes, 3 open existing, 0x80 normal attributes, -1 template file)     # edi; opened again for every group ; 0x44ccb7-0x44ccd3
        if file == -1, go to failed     # not opened                ; 0x44ccd5-0x44ccd8
        if index < cut_index (signed)     # a whole group          ; 0x44ccde-0x44cce1
            read_place = read_place + SpriteFrameListReadPixels 0x44c971(file, u32[0x479470 + u32[groups + index * 4] * 12] sprite_group_table frame list, read_place) ; 0x44cce3-0x44ccf9
            if read_place == 0, go to failed     # the moved read place is tested, not the count read; then on to the close (0x44ccfe) ; 0x44ccfc-0x44ccfe
        else
            read_place = read_place + SpriteFrameListReadSecondFrameAsFirst 0x44c9e3(file, u32[0x479470 + u32[groups + index * 4] * 12] sprite_group_table frame list, read_place)     # a cut group: frame 1's pixels given to frame 0 ; 0x44cd00-0x44cd16
            if read_place == 0, go to failed     # the moved read place is tested, not the count read ; 0x44cd19
        end
        CloseHandle 0x46590b(file)                               ; 0x44cd1b-0x44cd1c
        u32[loaded_groups + loaded_count * 4] = u32[groups + index * 4] ; 0x44cd21-0x44cd2a
        loaded_count = loaded_count + 1                          ; 0x44cd2d
        u32[0x577fa0 + (u32[groups + index * 4] >> 2) * 4] = u32[0x577fa0 + (u32[groups + index * 4] >> 2) * 4] | (1 << (u32[groups + index * 4] & 3))     # the group marked loaded; local_0x20 holds the bit ; 0x44cd30-0x44cd48
    end
    index = index + 1                                            ; 0x44cd4f
end
if SpriteSetRingAdd 0x44ca5e(memory, loaded_groups, loaded_count) != 0 ; 0x44cd59-0x44cd69
    return 1     # jumps to the frame exit                       ; 0x44cd6b-0x44cd70
end
failed: CloseHandle 0x46590b(file)     # file is -1 after a failed open; after the ring refused the set it is the handle already closed at 0x44cd1c ; 0x44cd72-0x44cd73
index = 0                                                        ; 0x44cd78
while index < loaded_count (signed)     # tested before each pass ; 0x44cd7a-0x44cd7d, 0x44cd8b-0x44cd8e
    SpriteGroupMarkUnloaded 0x44c8f0(u32[loaded_groups + index * 4]) ; 0x44cd7f-0x44cd85
    index = index + 1                                            ; 0x44cd8a
end
MemoryAllocationTableFree 0x41f260(memory)     # frees the memory block ; 0x44cd90-0x44cd93
return 0                                                         ; 0x44cd98
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x44cd9a-0x44cda0
```
