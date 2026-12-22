# 0x44ca5e SpriteSetRingAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ca5e |
| Name | SpriteSetRingAdd |
| Range | 0x44ca5e-0x44cad7 121 sha256:327e7be618d40915049f8ae5acffc13de32e171a72a1cf96c43d37fef3f10d23 |
| System | 14 |
| File | 14_graphics/0x44ca5e_SpriteSetRingAdd.md |
| Status | written |
| Build order | 0 |
| Tracker | 1695 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; memory:ptr@[ebp+8] (the set's memory block); groups:ptr@[ebp+0xc] (array of the set's group numbers, 32-bit each); count:u32@[ebp+0x10] (number of groups in the array) |
| Returns | u32@eax 1 when the set was put in the ring, 0 when the ring is full |
| Reads | 0x497774:u32 sprite set ring next index to write (0 to 2,047); 0x497770:u32 sprite set ring oldest index (0 to 2,047) |
| Writes | 0x497774:u32 sprite set ring next index to write; 0x5780c8-0x57e0c8:u32 sprite set ring, 2,048 entries of 12 bytes (+0 memory block, +4 group array, +8 group count) |
| Random | none |
| Calls | none |
| Called by | 0x44cad7 SpriteSetReadIntoBlock; 0x44cbdb SpriteSetLoadWithLastGroupsCut |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

Puts a loaded sprite set (memory block, group array, count) into the ring 0x5780c8 at the next index to write, then moves that index on by 1, wrapping at 2,048. When the moved index would equal the oldest index 0x497770 the ring is full: the index is stepped back and nothing is written.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44ca5e-0x44ca61
u32 write_index = u32[0x497774] sprite_set_ring_next_write     # 0 to 0x7ff ; 0x44ca62
u32[0x497774] = u32[0x497774] + 1                                ; 0x44ca67
ptr ring_entry = 0x5780c8 + write_index * 12     # sprite set ring entry: +0 memory block, +4 group array, +8 group count ; 0x44ca6d-0x44ca75
u32[0x497774] = u32[0x497774] % 0x800     # signed division, remainder kept (takes the sign of the dividend) ; 0x44ca7b-0x44ca88
if u32[0x497774] == u32[0x497770] sprite_set_ring_oldest     # the ring would be full ; 0x44ca8e-0x44ca99
    u32[0x497774] = (u32[0x497774] + 0x7ff) remainder by 0x800, signed (and 0x800007ff, a negative result made -0x800 to -1)     # the write index stepped back by one ; 0x44ca9b-0x44cab3
    return 0                                                     ; 0x44cab8-0x44caba
end
u32[ring_entry + 0x0] = argument 1     # memory block            ; 0x44cabc-0x44cabf
u32[ring_entry + 0x4] = argument 2     # group array             ; 0x44cac1-0x44cac4
u32[ring_entry + 0x8] = argument 3     # group count             ; 0x44cac7-0x44caca
return 1                                                         ; 0x44cacd
frame pop ebx; pop ebp; ret 0xc                                  ; 0x44cad2-0x44cad4
```
