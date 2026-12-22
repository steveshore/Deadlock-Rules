# 0x44b434 WorldMapViewSatelliteTerritoryBordersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b434 |
| Name | WorldMapViewSatelliteTerritoryBordersDraw |
| Range | 0x44b434-0x44b58f 347 sha256:03ea6981ba868b31d780dcaddac3579cb7e97227ae36f83c390f5aa579edc9f2 |
| System | 13 |
| File | 13_interface/0x44b434_WorldMapViewSatelliteTerritoryBordersDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1656 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (the map's left edge on the current surface); y:i32@[ebp+0x10] (the map's top edge); scale:i32@[ebp+0x14] (pixels per cell); color:i32@[ebp+0x18] (palette color, or -1 for the Change Borders setting) |
| Returns | none |
| Reads | 0x47faf8:u32 Change Borders setting (0 none, 1 by terrain, 2 black); 0x480c50:i32 color by terrain (indexed); territory + 0x21:i8 terrain; territory + 0x7e:i8 cell count; territory + 0x80:ptr cell list (indexed); world cell + 0:i8 column; world cell + 1:i8 row; world cell + 4:i8 border mask |
| Writes | none |
| Random | none |
| Calls | 0x43a4f8 BoxLineVerticalDrawOrDarkenInClipBox; 0x43a48b BoxLineHorizontalDrawOrDarkenInClipBox |
| Called by | 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | formula_tables.json#tables.terrain_color |
| Tests |  |

## What it does

Draws a territory's borders on an overview map, cell by cell: edges as lines and corners as single pixels, as the cell's border mask says. Color -1 takes the Change Borders setting: 0 draws nothing, 2 black, 1 the terrain's color.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x44b434-0x44b43c
i32 scale = argument 4     # pixels per cell                 ; 0x44b43d
i32 terrain = sx8(i8[argument 1 + 0x21])     # 0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains ; 0x44b440-0x44b447
if u32[0x47faf8] borders_setting == 0 and argument 5 == -1   ; 0x44b44a-0x44b457
    return     # borders switched off and no color given: nothing is drawn; jumps to the frame exit ; 0x44b457
end
i32 cell_index = 0                                           ; 0x44b45d-0x44b45f
while cell_index < sx8(i8[argument 1 + 0x7e]) (signed)     # the territory's cell count; tested before each pass; the jump at 0x44b462 enters the loop at this test ; 0x44b462, 0x44b576-0x44b580
    ptr cell = ptr[argument 1 + cell_index * 4 + 0x80]     # world cell record ; 0x44b467-0x44b46d
    i32 color                                                ; 0x44b474
    if argument 5 != -1                                      ; 0x44b474-0x44b478
        color = argument 5                                   ; 0x44b47a-0x44b47d
    else if u32[0x47faf8] borders_setting == 2               ; 0x44b47f-0x44b486
        color = 0     # black                                ; 0x44b488-0x44b48a
    else if terrain == 0     # ocean                         ; 0x44b48c-0x44b490
        color = 0x40                                         ; 0x44b492-0x44b497
    else
        color = i32[0x480c50 + terrain * 4]     # terrain_color: plains 0x18, forest 0x38, swamp 0x48, mountains 0x20 ; 0x44b499-0x44b49c
    end
    i32 border_mask = sx8(i8[cell + 4])     # only its lower 8 bits are tested below ; 0x44b4a3
    if border_mask != 0                                      ; 0x44b4a7-0x44b4a9
        i32 left = sx8(i8[cell]) * scale + argument 2        ; 0x44b4af-0x44b4b8
        i32 top = sx8(i8[cell + 1]) * scale + argument 3     ; 0x44b4bb-0x44b4c4
        # every line: x, y, length, color
        if (border_mask & 2) != 0     # left edge            ; 0x44b4c7-0x44b4ca
            BoxLineVerticalDrawOrDarkenInClipBox 0x43a4f8(left, top, scale, color) ; 0x44b4cc-0x44b4d4
        end
        if (border_mask & 8) != 0     # right edge           ; 0x44b4d9-0x44b4dc
            BoxLineVerticalDrawOrDarkenInClipBox 0x43a4f8(left + scale - 1, top, scale, color) ; 0x44b4de-0x44b4ea
        end
        if (border_mask & 1) != 0     # top edge             ; 0x44b4ef-0x44b4f2
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left, top, scale, color) ; 0x44b4f4-0x44b4fc
        end
        if (border_mask & 4) != 0     # bottom edge          ; 0x44b501-0x44b504
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left, top + scale - 1, scale, color) ; 0x44b506-0x44b512
        end
        if (border_mask & 0x10) != 0     # top-left corner, one pixel ; 0x44b517-0x44b51a
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left, top, 1, color) ; 0x44b51c-0x44b525
        end
        if (border_mask & 0x20) != 0     # top-right corner  ; 0x44b52a-0x44b52d
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left + scale - 1, top, 1, color) ; 0x44b52f-0x44b53c
        end
        if (border_mask & 0x40) != 0     # bottom-left corner ; 0x44b541-0x44b544
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left, top + scale - 1, 1, color) ; 0x44b546-0x44b553
        end
        if (border_mask & 0x80) != 0     # bottom-right corner ; 0x44b558-0x44b55b
            BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(left + scale - 1, top + scale - 1, 1, color) ; 0x44b55d-0x44b56e
        end
    end
    cell_index = cell_index + 1                              ; 0x44b573
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x44b586-0x44b58c
```
