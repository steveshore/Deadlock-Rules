# 0x438c49 WorldBlockGridClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438c49 |
| Name | WorldBlockGridClear |
| Range | 0x438c49-0x438ca2 89 sha256:156238d27cfccf36994e792ebec5bb1124f002f4e6a36226b80cb964972617ca |
| System | 1 |
| File | 01_setup_world/0x438c49_WorldBlockGridClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1215 |
| Rules |  + F18.2 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left holding 40) |
| Reads | none |
| Writes | 0x4ee59e:world cell records, 40 x 40, 10 bytes each, block (x, y) at + 400 x y + 10 x x: + 0 (u8 column), + 1 (u8 row), + 2 (u16 territory number, 0xffff = free), + 4 (u8 border mask, 0) |
| Random | none |
| Calls | none |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests |  |

## What it does

Sets every block of the full 40 x 40 grid free (spec F18.2 .445891): its column and row into cell + 0 and + 1, territory number -1 at + 2 and border mask 0 at + 4.

## How it is used

Called once per world build attempt by 0x439737, after the territory count is set and before the seeds are placed (0x438ca2).

## Pseudocode

```
frame push ebx; push esi                                         ; 0x438c49-0x438c4a
ptr cells = 0x4ee59e     # world cell records, 40 x 40, 10 bytes each, row by row ; 0x438c4b
i32 y = 0                                                        ; 0x438c50
while y < 40 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438c9a-0x438c9d
{
    i32 x = 0                                                    ; 0x438c52
    while x < 40 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438c94-0x438c97
    {
        # each field's address cells + y x 400 + x x 10 + offset is worked out again before its store; the push ebx; pop ebx pairs have no effect
        u8[cells + y * 400 + x * 10] = trunc8(x)     # cell + 0: column ; 0x438c54-0x438c62
        u8[cells + y * 400 + x * 10 + 1] = trunc8(y)     # cell + 1: row ; 0x438c64-0x438c73
        u16[cells + y * 400 + x * 10 + 2] = 0xffff     # cell + 2: territory number -1, the block is free ; 0x438c75-0x438c7f
        u8[cells + y * 400 + x * 10 + 4] = 0     # cell + 4: border mask ; 0x438c85-0x438c8f
        x = x + 1                                                ; 0x438c93
    }
    y = y + 1                                                    ; 0x438c99
}
frame pop esi; pop ebx; ret                                      ; 0x438c9f-0x438ca1
```
