# 0x41f1a0 MemoryAllocationTableAllocate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f1a0 |
| Name | MemoryAllocationTableAllocate |
| Range | 0x41f1a0-0x41f260 192 sha256:33be88b34e0ecbf8b084cca677d3e163dd5632a554c1802943d994d80db1672b |
| System | 0 |
| File | 00_program/0x41f1a0_MemoryAllocationTableAllocate.md |
| Status | written |
| Build order | 2 |
| Tracker | 696 |
| Rules |  |
| Arguments | stdcall ret 8; name:ptr@[ebp+8] (short name of the block, for the failure line); size:u32@[ebp+0xc] (bytes) |
| Returns | ptr@eax the block; 0 when GlobalAlloc failed |
| Reads | 0x4b8906:ptr allocation table entry + 0x12 block pointer (64 entries of 26 bytes from 0x4b88f4); 0x4b8f74:i32 number of recorded allocations; 0x4771c0:text 'Memory Allocation of %s buffer of %ld bytes failed!' (address passed only); 0x4771f4:text 'Too many Allocations to record!' (address passed only) |
| Writes | 0x4b88f4:u16 allocation table entry + 0x0 in use (64 entries of 26 bytes, 0x4b88f4-0x4b8f74); 0x4b88f6:text entry + 0x2 name, 16 bytes; 0x4b8906:ptr entry + 0x12 block pointer; 0x4b890a:u32 entry + 0x16 size; 0x4b8f74:i32 number of recorded allocations (+ 1); the block, filled with 0; [ebp-0x80] the failure line, 128 bytes |
| Random | none |
| Calls | 0x465905; 0x45f4c4; 0x45f34c; 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x42b204 DiplomacyMessageQueueAdd; 0x43c940 StillPictureWindowMake; 0x43f115 WorldPictureMake; 0x44af6c SettlementPictureBufferAllocate; 0x44bbe8 OverviewMapFitToWorldAndPictureMake; 0x44cbdb SpriteSetLoadWithLastGroupsCut; 0x44ce6c SpriteSetGlobalLoad; 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Allocates a fixed memory block (GlobalAlloc), records it in the first free entry of the 64-entry allocation table 0x4b88f4, fills it with 0 and returns it; when the allocation fails it writes a line to DEBUG.TXT and returns 0. When all 64 entries are taken it writes 'Too many Allocations to record!' and returns a block that is neither recorded nor filled with 0.

## How it is used

Used for long-lived buffers (the world, still and settlement pictures, sprite sets, diplomacy message texts), so that 0x41f2dd can free them all when a game closes and at program exit.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi; push edi     # text: 128 bytes at [ebp - 0x80] ; 0x41f1a0-0x41f1a8
u32 size = argument 2                                        ; 0x41f1a9
i32 entry_index = 0                                          ; 0x41f1ac
# the allocation table 0x4b88f4: 64 entries of 26 bytes, entry + 0x0 in use (u16), + 0x2 name (16 bytes), + 0x12 block pointer, + 0x16 size
while entry_index < 64 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f238-0x41f23b
    if u32[0x4b8906 + entry_index * 26] == 0     # entry + 0x12, the block pointer: 0 marks a free entry ; 0x41f1ae-0x41f1b9
        ptr block = GlobalAlloc 0x465905(0, size)     # flag 0: a fixed block, not cleared ; 0x41f1bb-0x41f1c3
        if block != 0                                        ; 0x41f1c5-0x41f1c7
            call 0x45f4c4(0x4b88f6 + entry_index * 26, argument 1, 15)     # C runtime strncpy: the name, at most 15 characters, the rest filled with 0; the 16th byte is still 0 from the cleared entry; cdecl ; 0x41f1c9-0x41f1dd
            u32[0x4b8906 + entry_index * 26] = block         ; 0x41f1e0-0x41f1e3
            u32[0x4b890a + entry_index * 26] = size          ; 0x41f1ea-0x41f1ed
            u16[0x4b88f4 + entry_index * 26] = 1     # in use ; 0x41f1f4-0x41f1f7
            call 0x45f34c(block, 0, size)     # C runtime memset: the whole block to 0; cdecl ; 0x41f201-0x41f20a
            i32[0x4b8f74] allocation_count = i32[0x4b8f74] + 1     # then jumps to the return ; 0x41f20d-0x41f213
        else
            call 0x461e8c(address of text, 0x4771c0 "Memory Allocation of %s buffer of %ld bytes failed!", argument 1, size)     # C runtime sprintf; cdecl ; 0x41f215-0x41f227
            DebugLogMessageWrite 0x430287(address of text)     # DEBUG.TXT only, no box ; 0x41f22a-0x41f22e
        end
        return block     # 0 when the allocation failed; jumps to the frame exit ; 0x41f233-0x41f235
    end
    entry_index = entry_index + 1                            ; 0x41f237
end
# all 64 entries are taken: the block is neither recorded, counted nor cleared
DebugLogMessageWrite 0x430287(0x4771f4 "Too many Allocations to record!") ; 0x41f241-0x41f246
return GlobalAlloc 0x465905(0, size)                         ; 0x41f24b-0x41f255
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x41f257-0x41f25d
```
