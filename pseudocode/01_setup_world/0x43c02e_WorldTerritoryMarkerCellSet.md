# 0x43c02e WorldTerritoryMarkerCellSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c02e |
| Name | WorldTerritoryMarkerCellSet |
| Range | 0x43c02e-0x43c080 82 sha256:3ee0206cc3a29e2058f28b3bf563b44988354193036e6dd72ac159a31eb3e98c |
| System | 1 |
| File | 01_setup_world/0x43c02e_WorldTerritoryMarkerCellSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 1287 |
| Rules | W4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax 1 when the territory is flagged unused (+0x1c bit 0x100) or its marker cell is found; 0 when the block at column + 1, row + 2 from the inland spot is not in its cell list |
| Reads | territory+0x1d:u8 bit 0 the unused flag (+0x1c bit 0x100); territory+0x75:i8 inland spot (index in the cell list); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y; territory+0x74:i8 marker cell (read back) |
| Writes | territory+0x74:i8 marker cell (index in the cell list, -1 when not found) |
| Random | none |
| Calls | 0x43bfed WorldTerritoryCellIndexFind |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

Unless the territory is flagged unused, sets its marker cell (+0x74) to the index in its cell list of the block one column right and two rows down from its inland spot (+0x75), that is the block below the interior block that 0x43c080 found; gives 0 when the territory does not hold that block.

## How it is used

Called by the territory records step 0x43c170 (0x43c24d) right after 0x43c080 succeeds; 0 fails the map. The marker cell is the end point of the world map's display roads (W4, 0x448b32).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43c02e-0x43c033
ptr territory = argument 1     # territory record                ; 0x43c034
if (u8[territory + 0x1d] & 1) != 0     # unused flag, territory + 0x1c bit 0x100 ; 0x43c037-0x43c03b
{
    return 1     # jumps to set_one                              ; 0x43c074
}
i32 column = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 0]) + 1     # inland spot's block column + 1 ; 0x43c03d-0x43c04b
i32 row = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 1]) + 2     # inland spot's block row + 2 ; 0x43c04c-0x43c05b
u8[territory + 0x74] = trunc8(WorldTerritoryCellIndexFind 0x43bfed(territory, column, row))     # marker cell index, -1 when the territory does not hold that block ; 0x43c05e-0x43c066
if sx8(i8[territory + 0x74]) + 1 != 0     # marker found     ; 0x43c069-0x43c06e
{
    return 1     # set_one                                       ; 0x43c074
}
return 0     # jumps to the frame exit                           ; 0x43c070-0x43c072
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x43c079-0x43c07d
```
