# 0x448c4e WorldMapRoadLinksClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448c4e |
| Name | WorldMapRoadLinksClear |
| Range | 0x448c4e-0x448c8b 61 sha256:361672e0e8ccfc3db3516a6eb29547af2636696d0d797ba1f56db5eca46459e4 |
| System | 3 |
| File | 03_territories/0x448c4e_WorldMapRoadLinksClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1613 |
| Rules | W4 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each; the address is used as a number for the loop end); 0x4f2aec:territory record 1, the loop start (the address is used as a number); territory+0x7e:i8 world cell count; territory+0x80:ptr world cells of the territory (4 bytes each) |
| Writes | world cell+6:u8 road links (set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x448c8b WorldMapRoadsRebuild |
| Data | none |
| Tests |  |

## What it does

Clears the world-map road links (world cell byte +6) of every world cell listed by territories 1 to the territory count.

## Pseudocode

```
ptr territory = 0x4f2aec     # territory record 1 (records 0x4f241e + 0x6ce x number) ; 0x448c4e
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # jumps to this test first; through the record of the last territory (territory count); product signed, lower 32 bits kept ; 0x448c53, 0x448c73-0x448c88
{
    i32 cell_number = 0                                          ; 0x448c55
    while cell_number < sx8(i8[territory + 0x7e]) (signed)     # jumps to this test first; world cell count ; 0x448c57, 0x448c65-0x448c6b
    {
        ptr cell = u32[territory + 0x80 + cell_number * 4]     # world cell of the territory ; 0x448c59
        u8[cell + 6] = 0     # road links of the world cell      ; 0x448c60
        cell_number = cell_number + 1                            ; 0x448c64
    }
    territory = territory + 0x6ce                                ; 0x448c6d
}
frame ret     # cdecl, no arguments                              ; 0x448c8a
```
