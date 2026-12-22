# 0x44c8f0 SpriteGroupMarkUnloaded
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c8f0 |
| Name | SpriteGroupMarkUnloaded |
| Range | 0x44c8f0-0x44c92f 63 sha256:1b3ae2a76760a7e5f984c4fdb1755499a8812d22b1939340f93b5990c254ed21 |
| System | 14 |
| File | 14_graphics/0x44c8f0_SpriteGroupMarkUnloaded.md |
| Status | written |
| Build order | 0 |
| Tracker | 1690 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; group:u32@[ebp+8] (sprite group number, 0 to 292) |
| Returns | none |
| Reads | 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (UI U10.1); 0x577fa0-0x5780c8:u32 loaded sprite group bits (32-bit value group >> 2, bit group & 3); frame record +4 (u16 width) |
| Writes | 0x577fa0-0x5780c8:u32 loaded sprite group bits (the group's bit cleared); frame record +8 (u32 loaded picture pointer, set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x44cad7 SpriteSetReadIntoBlock; 0x44cbdb SpriteSetLoadWithLastGroupsCut; 0x44cdb9 SpriteSetFreeOldest |
| Data | sprite_groups.json#group_table; sprite_groups.json#groups |
| Tests |  |

## What it does

Marks a sprite group as not loaded: clears its bit (bit group & 3 of the 32-bit value group >> 2 at 0x577fa0) and sets the loaded picture pointer (+8) of each of its frame records to 0, up to the first record of width 0. It frees no memory.

## How it is used

Called when a loaded sprite set is freed (0x44cdb9, for each group of the oldest ring entry) and when a phase load fails part way (0x44cad7, 0x44cbdb, for the groups already read), before the block is freed.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c8f0-0x44c8f1
u32 group = argument 1     # sprite group number                 ; 0x44c8f3
u32 bit_number = group & 3                                       ; 0x44c8f6-0x44c8f8
u32 keep_mask = bitwise not (1 << bit_number)                    ; 0x44c8fb-0x44c902
u32 word_index = group >> 2 (unsigned)                           ; 0x44c904-0x44c906
u32[0x577fa0 + word_index * 4] loaded_group_bits = u32[0x577fa0 + word_index * 4] & keep_mask     # the group's loaded bit cleared ; 0x44c909
ptr frame_record = u32[0x479470 + group * 12]     # group table entry + 0: the group's frame list ; 0x44c910-0x44c913
while u16[frame_record + 0x4] != 0     # width; the list ends at the first record of width 0 (height not tested); tested before each pass ; 0x44c91a, 0x44c924-0x44c929
    u32[frame_record + 0x8] = 0     # loaded picture pointer cleared ; 0x44c91c-0x44c91e
    frame_record = frame_record + 0x10                           ; 0x44c921
end
frame pop ebp; ret 4                                             ; 0x44c92b-0x44c92c
```
