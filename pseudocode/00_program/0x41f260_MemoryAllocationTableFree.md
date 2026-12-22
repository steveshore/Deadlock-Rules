# 0x41f260 MemoryAllocationTableFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f260 |
| Name | MemoryAllocationTableFree |
| Range | 0x41f260-0x41f2dd 125 sha256:c95118fd82aece007a663851ea3e786b9786872e2e592ca1c763e8c5a1506548 |
| System | 0 |
| File | 00_program/0x41f260_MemoryAllocationTableFree.md |
| Status | written |
| Build order | 2 |
| Tracker | 697 |
| Rules |  |
| Arguments | stdcall ret 4; block:ptr@[ebp+8] (a pointer 0x41f1a0 returned) |
| Returns | i32@eax 1 when the pointer is in the table; 0 when it is 0 or in no entry |
| Reads | 0x4b88f4:u16 allocation table entry + 0x0 in use (64 entries of 26 bytes, 0x4b88f4-0x4b8f74); 0x4b8906:ptr entry + 0x12 block pointer; 0x4b8f74:i32 number of recorded allocations; 0x477214:text 'Number of allocations and de-allocations doesn't match!' (address passed only) |
| Writes | 0x4b88f4-0x4b8f74:u8 allocation table (the 26 bytes of the block's entry set to 0); 0x4b8f74:i32 number of recorded allocations (- 1) |
| Random | none |
| Calls | 0x465809; 0x45f34c; 0x430287 DebugLogMessageWrite |
| Called by | 0x41f2dd MemoryAllocationTableFreeAll; 0x42b384 DiplomacyMessageQueueShowNext; 0x43c940 StillPictureWindowMake; 0x43f039 WorldPictureHeightsPackToBytes; 0x43f115 WorldPictureMake; 0x440fac GameCloseAndResourcesFree; 0x44cbdb SpriteSetLoadWithLastGroupsCut; 0x44cdb9 SpriteSetFreeOldest; 0x44ce34 SpriteSetGlobalAndPhaseSetsFree; 0x44ce6c SpriteSetGlobalLoad; 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Frees a block of 0x41f1a0: finds its entry in the allocation table 0x4b88f4, frees the block, clears the entry, takes 1 from the count 0x4b8f74 (a count below 0 only writes a line to DEBUG.TXT) and returns 1. It frees nothing and returns 0 when the pointer is 0 or in no entry; an entry not marked in use gives 1 with nothing freed.

## How it is used

Callers free their buffer through it and then clear their own pointer; 0x41f2dd MemoryAllocationTableFreeAll calls it for every entry that holds a pointer.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x41f260-0x41f264
ptr block = argument 1                                       ; 0x41f265
ptr table = 0x4b88f4     # the allocation table, 64 entries of 26 bytes: + 0x0 in use (u16), + 0x12 block pointer ; 0x41f268
i32 entry_index = 0                                          ; 0x41f26d
while block != 0 and entry_index < 64 (signed)     # tested before each pass; the jump at 0x41f26f enters the loop at this test ; 0x41f26f, 0x41f2cc-0x41f2d3
    if block == u32[table + entry_index * 26 + 0x12]         ; 0x41f271-0x41f278
        if u16[table + entry_index * 26] != 0     # in use   ; 0x41f27a-0x41f282
            GlobalFree 0x465809(u32[table + entry_index * 26 + 0x12]) ; 0x41f284-0x41f28b
            call 0x45f34c(table + entry_index * 26, 0, 26)     # C runtime memset: the whole entry to 0; cdecl ; 0x41f290-0x41f29f
            i32[0x4b8f74] allocation_count = i32[0x4b8f74] - 1 ; 0x41f2a2
            u16[table + entry_index * 26] = 0     # already 0 ; 0x41f2a8-0x41f2ab
            if i32[0x4b8f74] < 0 (signed)                    ; 0x41f2b1-0x41f2b8
                DebugLogMessageWrite 0x430287(0x477214 "Number of allocations and de-allocations doesn't match!") ; 0x41f2ba-0x41f2bf
            end
        end
        return 1     # also when the entry was not in use; jumps to the frame exit ; 0x41f2c4-0x41f2c9
    end
    entry_index = entry_index + 1                            ; 0x41f2cb
end
return 0     # pointer 0, or in no entry: nothing freed      ; 0x41f2d5
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x41f2d7-0x41f2da
```
