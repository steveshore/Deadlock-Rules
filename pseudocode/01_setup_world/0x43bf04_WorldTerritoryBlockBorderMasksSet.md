# 0x43bf04 WorldTerritoryBlockBorderMasksSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43bf04 |
| Name | WorldTerritoryBlockBorderMasksSet |
| Range | 0x43bf04-0x43bf4a 70 sha256:ff6c891aed06e7a16a5e3ee14132487b428010edf120375498724953f5a28e6d |
| System | 1 |
| File | 01_setup_world/0x43bf04_WorldTerritoryBlockBorderMasksSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 1283 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory+0x1a:i16 territory number; territory+0x7e:i8 world cell count (read signed); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y |
| Writes | world cell+4:u8 border mask (low byte of 0x438960's result) |
| Random | none |
| Calls | 0x438960 WorldBlockBorderMask |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

For every world cell (block) in the territory's block list, in list order, stores in the cell's byte +4 the border mask that WorldBlockBorderMask 0x438960 gives for its column, row and the territory's number (+0x1a).

## How it is used

Called by the territory records step 0x43c170 (0x43c233) for each territory with blocks, after its block list is built (0x438b94) and before its neighbor set (0x439225) and inland spot (0x43c080), which reads the masks.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43bf04-0x43bf08
ptr territory = argument 1     # territory record                ; 0x43bf09
i32 cell_index = 0                                               ; 0x43bf0c
while cell_index < sx8(i8[territory + 0x7e]) (signed)     # world cell count; tested before each pass ; 0x43bf0e, 0x43bf3c-0x43bf42
{
    ptr cell = u32[territory + 0x80 + cell_index * 4]     # world cell of the territory's block list (read once per argument) ; 0x43bf15, 0x43bf21
    u32 mask = WorldBlockBorderMask 0x438960(sx8(i8[cell + 0]), sx8(i8[cell + 1]), sx16(i16[territory + 0x1a]))     # block column, block row, territory number ; 0x43bf10-0x43bf14, 0x43bf1c-0x43bf20, 0x43bf28-0x43bf2c
    u8[u32[territory + 0x80 + cell_index * 4] + 4] = trunc8(mask)     # world cell + 4 border mask ; 0x43bf31-0x43bf38
    cell_index = cell_index + 1                                  ; 0x43bf3b
}
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x43bf44-0x43bf47
```
