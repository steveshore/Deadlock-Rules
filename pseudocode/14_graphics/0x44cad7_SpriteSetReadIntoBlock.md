# 0x44cad7 SpriteSetReadIntoBlock
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44cad7 |
| Name | SpriteSetReadIntoBlock |
| Range | 0x44cad7-0x44cbdb 260 sha256:aa0852935713b1ab038b8b6c432f13fc03a4c10dd779d3f0624c459481538106 |
| System | 14 |
| File | 14_graphics/0x44cad7_SpriteSetReadIntoBlock.md |
| Status | written |
| Build order | 1 |
| Tracker | 1696 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; memory:ptr@[ebp+8] (the set's memory block; the pixels are read in from its start); loaded_groups:ptr@[ebp+0xc] (array the read groups' numbers are written to, 32-bit each; the caller puts it after the pixels); groups:ptr@[ebp+0x10] (array of the set's group numbers, 32-bit each); count:i32@[ebp+0x14] (number of groups in the array) |
| Returns | u32@eax 1 when the groups were read and the set put in the ring; 0 when SPRITELG.DAT cannot be opened, a read leaves the read place at 0 or the ring is full |
| Reads | 0x577fa0-0x5780c8:u32 loaded sprite group bits (32-bit value group >> 2, bit group & 3); 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (UI U10.1); groups array |
| Writes | 0x577fa0-0x5780c8:u32 loaded sprite group bits (each read group's bit set; cleared again on failure by 0x44c8f0); loaded_groups array; memory block (through 0x44c971) |
| Random | none |
| Calls | 0x46582d; 0x44c971 SpriteFrameListReadPixels; 0x46590b; 0x44ca5e SpriteSetRingAdd; 0x44c8f0 SpriteGroupMarkUnloaded |
| Called by | 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | sprite_groups.json#sprite_file; sprite_groups.json#group_table; sprite_groups.json#loading |
| Tests |  |

## What it does

Opens SPRITELG.DAT and reads every group of the list whose loaded bit is clear into the block, one after another (0x44c971), recording each in the loaded groups array and setting its bit; then closes the file and puts the set (block, loaded groups, their count) in the sprite set ring (0x44ca5e) and returns 1. When the ring is full, or the moved read place is 0, the file is closed, the groups read so far are marked unloaded (0x44c8f0) and 0 is returned.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x44cad7-0x44cadf
ptr groups = argument 3     # array of 32-bit group numbers      ; 0x44cae0
u32 file = CreateFileA 0x46582d(0x497778 "SPRITELG.DAT", 0x80000000 read access, 0 no sharing, 0 no security attributes, 3 open existing, 0x80 normal attributes, -1 template file)     # local_0x4 ; 0x44cae3-0x44caff
if file == -1     # not opened                                   ; 0x44cb02-0x44cb06
    return 0                                                     ; 0x44cb08-0x44cb0a
end
i32 loaded_count = 0     # groups read into the block so far     ; 0x44cb0f
ptr read_place = argument 1 memory     # local_0x8; where the next group's pixels go ; 0x44cb11-0x44cb14
i32 index = 0                                                    ; 0x44cb17
while index < argument 4 count (signed)     # tested before each pass ; 0x44cb19-0x44cb1c, 0x44cb8e-0x44cb91
    u32 group = u32[groups + index * 4]                          ; 0x44cb1e
    u32 group_bit = 1 << (group & 3)     # local_0xc              ; 0x44cb21-0x44cb2d
    if u32[0x577fa0 + (group >> 2) * 4] loaded_sprite_group_bits & group_bit == 0     # not loaded yet; shift unsigned ; 0x44cb30-0x44cb45
        i32 bytes_read = SpriteFrameListReadPixels 0x44c971(file, u32[0x479470 + group * 12] sprite_group_table frame list, read_place) ; 0x44cb47-0x44cb5a
        read_place = read_place + bytes_read                     ; 0x44cb5f
        if read_place == 0, go to failed     # the moved read place is tested, not bytes_read ; 0x44cb62
        u32[argument 2 + loaded_count * 4] = u32[groups + index * 4]     # the loaded groups array ; 0x44cb64-0x44cb6a
        loaded_count = loaded_count + 1                          ; 0x44cb6d
        u32[0x577fa0 + (u32[groups + index * 4] >> 2) * 4] = u32[0x577fa0 + (u32[groups + index * 4] >> 2) * 4] | (1 << (u32[groups + index * 4] & 3))     # the group marked loaded; local_0x10 holds the bit ; 0x44cb6e-0x44cb86
    end
    index = index + 1                                            ; 0x44cb8d
end
CloseHandle 0x46590b(file)                                       ; 0x44cb93-0x44cb96
if SpriteSetRingAdd 0x44ca5e(argument 1 memory, argument 2 loaded groups, loaded_count) != 0 ; 0x44cb9b-0x44cba9
    return 1                                                     ; 0x44cbab-0x44cbb0
end
failed: CloseHandle 0x46590b(file)     # reached also after the ring refused the set, so the handle is closed a second time ; 0x44cbb2-0x44cbb5
index = 0                                                        ; 0x44cbba
while loaded_count > index (signed)     # tested before each pass ; 0x44cbbc-0x44cbbe, 0x44cbcc-0x44cbce
    SpriteGroupMarkUnloaded 0x44c8f0(u32[argument 2 + index * 4]) ; 0x44cbc0-0x44cbc6
    index = index + 1                                            ; 0x44cbcb
end
return 0                                                         ; 0x44cbd0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x44cbd2-0x44cbd8
```
