# 0x438b0f WorldTerritoryBlockListBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438b0f |
| Name | WorldTerritoryBlockListBuild |
| Range | 0x438b0f-0x438b94 133 sha256:005e1dbbba2c1780075134b920b9e9dc9098e768c553b767cc5158e63b5ce2da |
| System | 1 |
| File | 01_setup_world/0x438b0f_WorldTerritoryBlockListBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 1213 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:i32@[ebp+8] (territory number) |
| Returns | none (eax is left holding the map height) |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4ee59e:world cell records (the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number) |
| Writes | territory + 0x80 (ptr block list, one world cell pointer per block, 4 bytes each, no limit), + 0x7e (u8 block count, lower 8 bits kept); world cell + 0 (u8 column), + 1 (u8 row) of each listed block |
| Random | none |
| Calls | none |
| Called by | 0x439469 WorldTerrainAndOceansRoll |
| Data | none |
| Tests | T3-0x438b0f-01 |

## What it does

Builds a territory's block list (spec F18.2 .447618): goes over the map row by row and, for each block whose territory 16-bit value is the territory number, appends a pointer to its world cell to the record's list at + 0x80 and writes the block's column and row into the cell again; then stores the count at + 0x7e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x438b0f-0x438b14
i32 count = 0     # blocks found so far ; 0x438b15
ptr record = 0x4f241e + argument 1 * 0x6ce     # territory record of territory number argument 1; signed product, lower 32 bits kept ; 0x438b17-0x438b1e
i32 y = 0                                                        ; 0x438b24
while y < sx8(i8[0x47fb6b]) (signed)     # world height in cells; tested at the top ; 0x438b26, 0x438b7f-0x438b88
{
    i32 x = 0                                                    ; 0x438b28
    while x < sx8(i8[0x47fb6a]) (signed)     # world width in cells; tested at the top ; 0x438b2a, 0x438b73-0x438b7c
    {
        if sx16(i16[0x4ee5a0 + y * 400 + x * 10]) == argument 1     # the block's territory 16-bit value ; 0x438b2c-0x438b40
        {
            ptr cell = 0x4ee59e + y * 400 + x * 10     # world cell record of block (x, y) ; 0x438b42-0x438b51
            u32[record + 0x80 + count * 4] = cell     # block list entry ; 0x438b57
            u8[u32[record + 0x80 + count * 4]] = trunc8(x)     # cell + 0: column ; 0x438b5e-0x438b65
            u8[u32[record + 0x80 + count * 4] + 1] = trunc8(y)     # cell + 1: row ; 0x438b67-0x438b6e
            count = count + 1                                    ; 0x438b71
        }
        x = x + 1                                                ; 0x438b72
    }
    y = y + 1                                                    ; 0x438b7e
}
u8[record + 0x7e] = trunc8(count)     # block count, lower 8 bits kept ; 0x438b8a
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x438b8d-0x438b91
```
