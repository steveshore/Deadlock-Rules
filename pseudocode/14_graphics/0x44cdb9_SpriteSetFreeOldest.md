# 0x44cdb9 SpriteSetFreeOldest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44cdb9 |
| Name | SpriteSetFreeOldest |
| Range | 0x44cdb9-0x44ce22 105 sha256:459a78f1526442b3e5d932e65752fb51c96c8e720c4dcb704f20c38d33ee2ddd |
| System | 14 |
| File | 14_graphics/0x44cdb9_SpriteSetFreeOldest.md |
| Status | written |
| Build order | 3 |
| Tracker | 1699 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; unused:u32@[ebp+8] (not read; every caller passes 1) |
| Returns | u32@eax 1 when the oldest set was freed; 0 when the ring is empty |
| Reads | 0x497770:u32 sprite set ring oldest index (0 to 2,047); 0x497774:u32 sprite set ring next index to write (0 to 2,047); 0x5780c8-0x57e0c8:u32 sprite set ring, 2,048 entries of 12 bytes (+0 memory block, +4 group array, +8 group count); the entry's group array |
| Writes | 0x497770:u32 sprite set ring oldest index (stepped by one, back to 0 after 2,047); through 0x44c8f0 the set's groups' loaded bits and frame record pictures |
| Random | none |
| Calls | 0x44c8f0 SpriteGroupMarkUnloaded; 0x41f260 MemoryAllocationTableFree |
| Called by | 0x44ce22 SpriteSetFreeAll; 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

When the sprite set ring is not empty, takes its oldest entry, steps the oldest index on (remainder by 2,048), marks every group of the set unloaded (0x44c8f0) and frees the set's memory block, returning 1; returns 0 when the ring is empty. The ring entry itself is left as it is.

## How it is used

SpriteSetLoadFreeingOldSets 0x44cf46 calls it to make room and tries again while it returns 1; SpriteSetFreeAll 0x44ce22 calls it until it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44cdb9-0x44cdbd
# argument 1 is not read (every caller passes 1)
if u32[0x497770] sprite_set_ring_oldest_index == u32[0x497774] sprite_set_ring_next_index     # the ring is empty ; 0x44cdbe-0x44cdc9
    return 0     # jumps to the frame exit                       ; 0x44cdcb-0x44cdcd
end
i32 oldest = u32[0x497770]                                       ; 0x44cdcf
u32[0x497770] = u32[0x497770] + 1                                ; 0x44cdd4
ptr entry = 0x5780c8 sprite_set_ring + oldest * 12               ; 0x44cdda-0x44cde2
u32[0x497770] = i32(u32[0x497770]) remainder 0x800 (signed division, the remainder kept)     # back to 0 after 2,047 ; 0x44cde8-0x44cdf5
i32 index = 0     # then to the loop test (0x44cdfd)            ; 0x44cdfb-0x44cdfd
while index < i32[entry + 8] group count (signed)     # tested before each pass ; 0x44ce0b-0x44ce0e
    SpriteGroupMarkUnloaded 0x44c8f0(u32[u32[entry + 4] group array + index * 4]) ; 0x44cdff-0x44ce05
    index = index + 1                                            ; 0x44ce0a
end
MemoryAllocationTableFree 0x41f260(u32[entry] memory block)     # frees the memory block; the ring entry itself is left as it is ; 0x44ce10-0x44ce12
return 1                                                         ; 0x44ce17
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x44ce1c-0x44ce1f
```
