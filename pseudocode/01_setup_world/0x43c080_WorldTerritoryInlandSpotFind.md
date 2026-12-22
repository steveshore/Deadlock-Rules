# 0x43c080 WorldTerritoryInlandSpotFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c080 |
| Name | WorldTerritoryInlandSpotFind |
| Range | 0x43c080-0x43c170 240 sha256:11331ac02edf7ce30c15a2f4fc7570c53d2c668f0f8846eef8c82cda33ab80a7 |
| System | 1 |
| File | 01_setup_world/0x43c080_WorldTerritoryInlandSpotFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 1288 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax 1 when an inland spot is found (or the territory has no blocks, or +0x75 already held one); 0 when none is found, or when the right block or the up-left block of a candidate is missing from the cell list |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4ee5a8:ptr world cell of block (x + 1, y) (0x4ee59e + 10, indexed by 400 x y + 10 x x): its +2 i16 territory number and +4 u8 border mask; territory+0x1c:u32 flags; territory+0x7e:i8 world cell count (read signed, and as u8 at the end); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y, +4:i8 border mask; territory+0x75:i8 inland spot (read back; the caller sets it to -1 first) |
| Writes | territory+0x1c:u32 bit 0x100 unused flag (set on entry, cleared when a spot is found); territory+0x75:u8 inland spot (index in the cell list of the block up and left of the found block) |
| Random | none |
| Calls | 0x43bfed WorldTerritoryCellIndexFind |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

Finds the first block in the territory's cell list that lies at column 1 to width - 3 and row 1 to height - 1, has border mask 0 (all eight neighbors in the same territory) and whose right-hand block has the same territory 16-bit value and border mask 0; stores the list index of the block up and left of it as the inland spot (+0x75) and clears the unused flag it set on entry. Gives 0 when no block qualifies (the spot stays -1).

## How it is used

Called by the territory records step 0x43c170 (0x43c23f) for each territory with blocks; 0 fails the map and the build starts again with a new world seed 1 (F18.2 .448687).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x43c080-0x43c086
ptr territory = argument 1     # territory record                ; 0x43c087
u32[territory + 0x1c] = u32[territory + 0x1c] | 0x100     # unused flag set until a spot is found ; 0x43c08a
i32 cell_index = 0                                               ; 0x43c091
while cell_index < sx8(i8[territory + 0x7e]) (signed)     # world cell count; tested before each pass ; 0x43c093, 0x43c146-0x43c14c
{
    ptr cell = u32[territory + 0x80 + cell_index * 4]     # world cell of the territory's block list ; 0x43c098
    i32 x = sx8(i8[cell + 0])     # block column                 ; 0x43c09f
    i32 y = sx8(i8[cell + 1])     # block row                    ; 0x43c0a2
    i32 border_mask = sx8(i8[cell + 4])                          ; 0x43c0a6
    if x >= 1 (signed) and x < sx8(i8[0x47fb6a]) - 2 (signed) and y >= 1 (signed) and y < sx8(i8[0x47fb6b]) (signed) and border_mask == 0     # 0x47fb6a world width, 0x47fb6b world height in cells; all eight neighbors in the same territory ; 0x43c0aa-0x43c0d7
    {
        ptr right_cell = 0x4ee5a8 + y * 0x190 + x * 10     # world cell of block (x + 1, y): 0x4ee59e + 10 ; 0x43c0d9-0x43c0ee
        u16 territory_word = u16[0x4ee5a0 + y * 0x190 + x * 10]     # world cell + 2 territory number of block (x, y) ; 0x43c0f1-0x43c0fe
        if territory_word == u16[right_cell + 2] and u8[right_cell + 4] == 0     # the right block is in the same territory and has all eight neighbors in it ; 0x43c102-0x43c112
        {
            if WorldTerritoryCellIndexFind 0x43bfed(territory, x + 1, y) == -1     # the right block is not in the list ; 0x43c114-0x43c120
            {
                return 0     # jumps to the frame exit           ; 0x43c141-0x43c143
            }
            i32 spot_index = WorldTerritoryCellIndexFind 0x43bfed(territory, x - 1, y - 1)     # the block up and left ; 0x43c122-0x43c127
            if spot_index == -1                                  ; 0x43c12c-0x43c12f
            {
                return 0     # jumps to the frame exit           ; 0x43c13d-0x43c13f
            }
            u8[territory + 0x75] = trunc8(spot_index)     # inland spot ; 0x43c131
            u32[territory + 0x1c] = u32[territory + 0x1c] & 0xfffffeff     # clear the unused flag ; 0x43c134
            go to check     # leaves the loop                    ; 0x43c13b
        }
    }
    cell_index = cell_index + 1                                  ; 0x43c145
}
check: if u8[territory + 0x7e] == 0, return 1     # no blocks: jumps to set_one ; 0x43c152-0x43c156, 0x43c163
if sx8(i8[territory + 0x75]) + 1 != 0, return 1     # a spot is set: jumps to set_one ; 0x43c158-0x43c15d
return 0     # no spot (the caller set +0x75 to -1)              ; 0x43c15f-0x43c161
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4         ; 0x43c168-0x43c16d
```
