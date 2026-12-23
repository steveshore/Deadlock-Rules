# 0x44ce6c SpriteSetGlobalLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ce6c |
| Name | SpriteSetGlobalLoad |
| Range | 0x44ce6c-0x44cf46 218 sha256:1bb8eb1d0e773a6e90eb0590aeb315214a99a21453ff428d1c1ddd98c7dff98c |
| System | 14 |
| File | 14_graphics/0x44ce6c_SpriteSetGlobalLoad.md |
| Status | written |
| Build order | 6 |
| Tracker | 1702 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; groups:ptr@[ebp+8] (list of 32-bit sprite group numbers; the one caller passes 0x47f140); count:i32@[ebp+0xc] (number of groups; the caller passes 21) |
| Returns | i32@eax 1 when every group was read, 0 when the block could not be allocated or SPRITELG.DAT did not open |
| Reads | 0x479470:ptr sprite group table, 12-byte entries by group, +0 frame list; 0x577fa0:u32 loaded group bits (value group >> 2, read to set a bit) |
| Writes | 0x49776c:ptr global sprite set block 'G Sprite' (0 on failure); 0x577fa0:u32 loaded group bits (bit group & 3 of value group >> 2 set for each group read); frame records +8 picture pointers through SpriteFrameListReadPixels 0x44c971 |
| Random | none |
| Calls | 0x44ce34 SpriteSetGlobalAndPhaseSetsFree; 0x44c958 SpriteGroupPixelCount; 0x41f1a0 MemoryAllocationTableAllocate; 0x46582d; 0x44c971 SpriteFrameListReadPixels; 0x46590b; 0x41f260 MemoryAllocationTableFree |
| Called by | 0x43be88 SpriteSetGlobalAndFontsLoad |
| Data | sprite_groups.json#loading; sprite_groups.json#group_table; sprite_groups.json#sprite_file |
| Tests |  |

## What it does

Frees every sprite set (0x44ce34), sums the pixel bytes of the listed groups, allocates one zero-filled tracked block 'G Sprite' of that size (0x49776c), and reads each group's frames from SPRITELG.DAT one after the other into it, opening and closing the file once per group and setting the group's loaded bit without testing it first. A failed read is not noticed; when the file does not open the block is handed to the free and 0 is returned.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44ce6c-0x44ce71
SpriteSetGlobalAndPhaseSetsFree 0x44ce34()                       ; 0x44ce72
u32 total_bytes = 0                                              ; 0x44ce77
i32 index = 0                                                    ; 0x44ce79
while index < i32 argument 2 (signed)     # argument 2 is the group count; tested before the first pass ; 0x44ce7b-0x44ce7e, 0x44ce8e-0x44ce91
    ptr groups = argument 1     # the group list                                      ; 0x44ce80
    u32 group_bytes = SpriteGroupPixelCount 0x44c958(u32[groups + index * 4]) ; 0x44ce83-0x44ce86
    total_bytes = total_bytes + group_bytes                      ; 0x44ce8b
    index = index + 1                                            ; 0x44ce8d
end
ptr place = MemoryAllocationTableAllocate 0x41f1a0(0x49778e, total_bytes)     # tracked allocation named 'G Sprite', zero-filled; 0 when it fails ; 0x44ce93-0x44ce9e
if place == 0                                                    ; 0x44cea0-0x44cea2
    i32 result = 0                                               ; 0x44cea4
    go to finish                                                 ; 0x44cea6
end
u32[0x49776c] = place     # 0x49776c global sprite set block     ; 0x44ceab
index = 0                                                        ; 0x44ceb1
while index < i32 argument 2 (signed)     # tested before the first pass ; 0x44ceb3-0x44ceb6, 0x44cf19-0x44cf1c
    u32 file = CreateFileA 0x46582d(0x497778, 0x80000000, 0, 0, 3, 0x80, -1)     # 'SPRITELG.DAT', read, no sharing, open existing, normal; opened again for every group ; 0x44ceb8-0x44ced4
    if file == -1, go to failed                                  ; 0x44ced6-0x44ced9
    u32 group = u32[argument 1 + index * 4]                      ; 0x44cedc-0x44cedf
    u32 bytes_read = SpriteFrameListReadPixels 0x44c971(file, u32[0x479470 + group * 12], place)     # 0x479470 sprite group table, +0 frame list; each frame record's +8 set to its pixels ; 0x44cedb, 0x44cee2-0x44ceed
    place = place + bytes_read     # moves the read place on      ; 0x44cef2
    if place == 0, go to failed     # tests the moved place, not bytes_read: a failed read (0) is not noticed ; 0x44cef4
    CloseHandle 0x46590b(file)                                   ; 0x44cef6-0x44cef7
    group = u32[argument 1 + index * 4]                          ; 0x44cefc-0x44ceff
    u32 shift = group & 3                                        ; 0x44cf02-0x44cf04
    u32 bit = 1 << shift                                         ; 0x44cf07-0x44cf0c
    u32 word = group >> 2 (unsigned, rounds down)                ; 0x44cf0e
    u32[0x577fa0 + word * 4] = u32[0x577fa0 + word * 4] | bit     # 0x577fa0 loaded bits: the group is marked loaded ; 0x44cf11
    index = index + 1                                            ; 0x44cf18
end
result = 1                                                       ; 0x44cf1e
go to finish                                                     ; 0x44cf23
failed: if file != -1                                            ; 0x44cf25-0x44cf28
    CloseHandle 0x46590b(file)                                   ; 0x44cf2a-0x44cf2b
end
MemoryAllocationTableFree 0x41f260(place)     # frees the moved read place: the block itself only when the first group failed ; 0x44cf30-0x44cf31
u32 zero = 0                                                     ; 0x44cf36
u32[0x49776c] = zero                                             ; 0x44cf38
result = 0                                                       ; 0x44cf3d
finish: return result     # in eax ; 0x44cf3f
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x44cf3f-0x44cf43
```
