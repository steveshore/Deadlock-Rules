# 0x438b94 WorldTerritoryBlockListAndBorderMasksBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438b94 |
| Name | WorldTerritoryBlockListAndBorderMasksBuild |
| Range | 0x438b94-0x438c49 181 sha256:3a728866934096341a26cc164e7c057e819b13a172a0fb8e55d353f82fe1b1e4 |
| System | 1 |
| File | 01_setup_world/0x438b94_WorldTerritoryBlockListAndBorderMasksBuild.md |
| Status | written |
| Build order | 1 |
| Tracker | 1214 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:i32@[ebp+8] (territory number) |
| Returns | none (eax is left holding the block count) |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4ee59e:world cell records (the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number) |
| Writes | territory + 0x80 (ptr block list, one world cell pointer per block, 4 bytes each, no limit), + 0x7e (u8 block count, lower 8 bits kept); world cell + 0 (u8 column), + 1 (u8 row), + 4 (u8 border mask) of each listed block |
| Random | none |
| Calls | 0x438960 WorldBlockBorderMask |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

Builds a territory's block list and border masks (spec F18.2 .448687): goes over the map row by row and, for each block whose territory 16-bit value is the territory number, appends a pointer to its world cell to the record's list at + 0x80, writes the block's column and row into cell + 0 and + 1 and its border mask (0x438960) into cell + 4; then stores the count at + 0x7e. It is 0x438b0f with the border mask added.

## How it is used

Called by the territory records step 0x43c170 (0x43c227) for each territory number in turn, after the name (0x44e07e); the caller then tests + 0x7e: 0 flags the territory unused, otherwise it goes on with 0x43bf04.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x438b94-0x438b9a
i32 count = 0     # blocks found so far                         ; 0x438b9b
ptr record = 0x4f241e + argument 1 * 0x6ce     # territory record of territory number argument 1; signed product, lower 32 bits kept; kept at [ebp - 4] ; 0x438b9d-0x438baa
i32 y = 0                                                        ; 0x438bad
while y < sx8(i8[0x47fb6b]) (signed)     # world height in cells; tested at the top (the first test is reached by a jump) ; 0x438baf, 0x438c2a-0x438c33
{
    i32 x = 0                                                    ; 0x438bb1
    while x < sx8(i8[0x47fb6a]) (signed)     # world width in cells; tested at the top (the first test is reached by a jump) ; 0x438bb3, 0x438c1e-0x438c27
    {
        if sx16(i16[0x4ee5a0 + y * 400 + x * 10]) == argument 1     # the block's territory 16-bit value ; 0x438bb5-0x438bc9
        {
            ptr cell = 0x4ee59e + y * 400 + x * 10     # world cell record of block (x, y) ; 0x438bcb-0x438bda
            u32[record + 0x80 + count * 4] = cell     # block list entry ; 0x438be0-0x438be3
            u8[u32[record + 0x80 + count * 4]] = trunc8(x)     # cell + 0: column ; 0x438bea-0x438bf4
            u8[u32[record + 0x80 + count * 4] + 1] = trunc8(y)     # cell + 1: row ; 0x438bf6-0x438c02
            u32 mask = WorldBlockBorderMask 0x438960(x, y, argument 1)     # border mask 0 to 0xff ; 0x438c05-0x438c0a
            u8[u32[record + 0x80 + count * 4] + 4] = trunc8(mask)     # cell + 4: border mask ; 0x438c0f-0x438c19
            count = count + 1                                    ; 0x438c1c
        }
        x = x + 1                                                ; 0x438c1d
    }
    y = y + 1                                                    ; 0x438c29
}
u8[record + 0x7e] = trunc8(count)     # block count, lower 8 bits kept; eax is left holding count ; 0x438c39-0x438c3e
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4         ; 0x438c41-0x438c46
```
