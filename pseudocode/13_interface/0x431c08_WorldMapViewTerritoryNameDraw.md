# 0x431c08 WorldMapViewTerritoryNameDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431c08 |
| Name | WorldMapViewTerritoryNameDraw |
| Range | 0x431c08-0x431c82 122 sha256:ac274082f4ce8dce13d7824e841f6c7d7d4530d1618fcafebd4e98d9266df7c2 |
| System | 13 |
| File | 13_interface/0x431c08_WorldMapViewTerritoryNameDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1068 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record; its name text starts at + 0) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x47fa98:u32 stockpile display switch (0 units mode); 0x47faf4:u32 isometric world view switch (0 top-down); territory + 0 (name text, ended by a 0 byte), + 0x75 (i8 name cell: index in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row) |
| Writes | none directly (0x44fb7e writes the drawing surface pixels; the point is in two locals) |
| Random | none |
| Calls | 0x43144f WorldMapViewTopDownCellToPoint; 0x4323ef WorldMapViewIsometricCellToPoint; 0x44fb7e TextDrawCenteredInBox |
| Called by | 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests |  |

## What it does

In units mode (0x47fa98 = 0) draws the territory's name in palette entry 255, centered in a 128 x 32 box whose top-left is the point of the cell one row below the name cell (cell list entry + 0x75): that cell's top-left corner in the top-down view (0x43144f), its isometric cell point in the isometric view (0x4323ef, U4.3). In stockpiles mode it draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx     # 8 bytes of locals: point_x at [ebp-4], point_y at [ebp-8] ; 0x431c08-0x431c0e
ptr territory = argument 1     # territory record; its name text starts at + 0 ; 0x431c0f
if u32[0x47fa98] stockpile_display_switch == 0     # units mode only; in stockpiles mode nothing is drawn ; 0x431c12-0x431c19
    i32 cell_column = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 0])     # name cell: cell list entry + 0x75, its column ; 0x431c1b-0x431c26
    i32 cell_row = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 1])     # the same entry read again, its row ; 0x431c29-0x431c34
    if u32[0x47faf4] isometric_world_view_switch == 0     # top-down view ; 0x431c38-0x431c3f
        WorldMapViewTopDownCellToPoint 0x43144f(cell_column, cell_row + 1, address of point_x, address of point_y)     # the cell one row below the name cell: its top-left corner ; 0x431c41-0x431c51
    else
        WorldMapViewIsometricCellToPoint 0x4323ef(cell_column, cell_row + 1, address of point_x, address of point_y)     # isometric view: the cell point of the cell one row below the name cell (U4.3) ; 0x431c53-0x431c5e
    end
    TextDrawCenteredInBox 0x44fb7e(point_x, point_y, 0x80, 0x20, territory, 0xff)     # the name centered in a 128 x 32 box from that point, palette entry 255 ; 0x431c63-0x431c76
end
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 4                    ; 0x431c7b-0x431c7f
```
