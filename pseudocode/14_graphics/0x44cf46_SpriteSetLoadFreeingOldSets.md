# 0x44cf46 SpriteSetLoadFreeingOldSets
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44cf46 |
| Name | SpriteSetLoadFreeingOldSets |
| Range | 0x44cf46-0x44cff9 179 sha256:58b2b4d5a39c94ce0b76d9731df01977da641f3f243360e2d413cb1e1444945d |
| System | 14 |
| File | 14_graphics/0x44cf46_SpriteSetLoadFreeingOldSets.md |
| Status | written |
| Build order | 4 |
| Tracker | 1703 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; groups:ptr@[ebp+8] (array of the phase's group numbers, 32-bit each); count:i32@[ebp+0xc] (number of groups in the array) |
| Returns | u32@eax 1 when every group is loaded already or the set was read whole; otherwise the result of 0x44cbdb: 1 when the set was read with its last groups cut to one picture, 0 when it could not be loaded |
| Reads | 0x577fa0-0x5780c8:u32 loaded sprite group bits (32-bit value group >> 2, bit group & 3); groups array |
| Writes | none (through its callees: the loaded bits, the ring and its indexes, the memory blocks) |
| Random | none |
| Calls | 0x44c958 SpriteGroupPixelCount; 0x41f1a0 MemoryAllocationTableAllocate; 0x44cad7 SpriteSetReadIntoBlock; 0x41f260 MemoryAllocationTableFree; 0x44cdb9 SpriteSetFreeOldest; 0x44cbdb SpriteSetLoadWithLastGroupsCut |
| Called by | 0x43ba6c SpriteSetSettlementPhaseLoad; 0x43bb8c SpriteSetControlPhaseLoad; 0x43bc64 SpriteSetCombatPhaseLoad; 0x44cff9 |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

Sums the pixel bytes of the list's groups not yet loaded (0x44c958) and returns 1 when there are none; otherwise allocates a 'Phase Sprite' block of those bytes plus 4 bytes per group and reads the set into it (0x44cad7), returning 1. When the block cannot be had or the read fails, it frees the block, frees the oldest set (0x44cdb9) and starts again from the count; when no set is left, it returns what 0x44cbdb gives (the set with its last groups cut to one picture).

## How it is used

Each view loads its phase list through it when it opens (the settlement view 0x43ba6c, Control Phase 0x43bb8c, Combat Phase 0x43bc64, all with the list at 0x4dd35c); on 0 they show 'Could not load Settlement Phase sprites.', 'Could not load Control Phase sprites.' or 'Could not load Combat Phase sprites.'. 0x44cff9 frees every set first (0x44ce22) and then calls it; nothing calls 0x44cff9.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x44cf46-0x44cf4b
ptr groups = argument 1     # array of 32-bit group numbers      ; 0x44cf4c
start: i32 bytes = 0     # local_0x4; pixel bytes of the groups not yet loaded ; 0x44cf4f-0x44cf51
i32 index = 0                                                    ; 0x44cf54
while index < argument 2 count (signed)     # tested before each pass ; 0x44cf56-0x44cf59, 0x44cf8a-0x44cf8d
    u32 group = u32[groups + index * 4]                          ; 0x44cf5b
    u32 group_bit = 1 << (group & 3)                             ; 0x44cf5e-0x44cf68
    if u32[0x577fa0 + (group >> 2) * 4] loaded_sprite_group_bits & group_bit == 0     # not loaded yet; shift unsigned ; 0x44cf6a-0x44cf7c
        bytes = bytes + SpriteGroupPixelCount 0x44c958(u32[groups + index * 4]) ; 0x44cf7e-0x44cf86
    end
    index = index + 1                                            ; 0x44cf89
end
if bytes == 0     # every group is loaded already                ; 0x44cf8f-0x44cf93
    return 1     # jumps to the frame exit                       ; 0x44cf95-0x44cf9a
end
ptr memory = MemoryAllocationTableAllocate 0x41f1a0(0x497797 "Phase Sprite", (argument 2 count << 2) + bytes)     # ebx; named memory block, pixels then the loaded groups array; 0 when it cannot be had ; 0x44cf9c-0x44cfb0
if memory != 0                                                   ; 0x44cfb2-0x44cfb4
    if SpriteSetReadIntoBlock 0x44cad7(memory, memory + bytes, groups, argument 2 count) != 0 ; 0x44cfb6-0x44cfc8
        return 1     # jumps to the frame exit                   ; 0x44cfca-0x44cfcf
    end
    MemoryAllocationTableFree 0x41f260(memory)     # frees the memory block ; 0x44cfd1-0x44cfd2
end
if SpriteSetFreeOldest 0x44cdb9(1) != 0, go to start     # a set was freed: count again and try again ; 0x44cfd7-0x44cfe0
return SpriteSetLoadWithLastGroupsCut 0x44cbdb(groups, argument 2 count, bytes)     # the ring is empty ; 0x44cfe6-0x44cfed
frame pop esi; pop ebx; pop ecx; pop ebp; ret 8                  ; 0x44cff2-0x44cff6
```
