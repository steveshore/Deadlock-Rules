# 0x44b58f WorldMapViewSatelliteTerritoryCellsFillByMode
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b58f |
| Name | WorldMapViewSatelliteTerritoryCellsFillByMode |
| Range | 0x44b58f-0x44b5d8 73 sha256:ee201fcf7bbb745e5d5ade13e00a1324dfa514783e1873908bf41605e862785a |
| System | 13 |
| File | 13_interface/0x44b58f_WorldMapViewSatelliteTerritoryCellsFillByMode.md |
| Status | written |
| Build order | 2 |
| Tracker | 1657 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x18; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (the map's left edge on the current surface); y:i32@[ebp+0x10] (the map's top edge); scale:i32@[ebp+0x14] (pixels per cell); value:i32@[ebp+0x18] (fill mode 0: the shade change; 1: the palette color); fill_mode:u32@[ebp+0x1c] (0 shade change, 1 plain fill) |
| Returns | none |
| Reads | territory + 0x7e:i8 cell count; territory + 0x80:ptr cell list (indexed); world cell + 0:i8 column; world cell + 1:i8 row |
| Writes | none |
| Random | none |
| Calls | 0x43a565 BoxFillByModeInClipBox |
| Called by | 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | none |
| Tests |  |

## What it does

Fills every cell of a territory on an overview map, a square of the given scale each, with 0x43a565 in the given fill mode and value.

## How it is used

Passed shade change -2 for a territory the local player sees below level 2, 3 for a picker's picked territory, -3 for one that cannot be picked, and a plain fill only in the debug highlight.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x44b58f-0x44b594
i32 scale = argument 4     # pixels per cell                 ; 0x44b595
ptr territory = argument 1                                   ; 0x44b598
i32 cell_index = 0                                           ; 0x44b59b
while cell_index < sx8(i8[territory + 0x7e]) (signed)     # the territory's cell count; tested before each pass; the jump at 0x44b59d enters the loop at this test ; 0x44b59d, 0x44b5c9-0x44b5cf
    ptr cell = ptr[territory + cell_index * 4 + 0x80]     # world cell record ; 0x44b59f
    i32 left = sx8(i8[cell]) * scale + argument 2            ; 0x44b5a6-0x44b5ac
    i32 top = sx8(i8[cell + 1]) * scale + argument 3         ; 0x44b5af-0x44b5b6
    BoxFillByModeInClipBox 0x43a565(left, top, scale, scale, argument 5, argument 6)     # value, then mode: 0 shade change, 1 plain fill ; 0x44b5b9-0x44b5c3
    cell_index = cell_index + 1                              ; 0x44b5c8
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x18           ; 0x44b5d1-0x44b5d5
```
