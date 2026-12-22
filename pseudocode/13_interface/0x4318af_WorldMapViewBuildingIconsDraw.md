# 0x4318af WorldMapViewBuildingIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4318af |
| Name | WorldMapViewBuildingIconsDraw |
| Range | 0x4318af-0x431a70 449 sha256:567a2b30ecb833c013d925b6031aed4c181c7711f9caf6a8437cd0523898249d |
| System | 13 |
| File | 13_interface/0x4318af_WorldMapViewBuildingIconsDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1066 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x47fa98:u32 stockpile display switch (0 units mode); 0x4dd920:u32 local player; 0x47faf4:u32 isometric world view switch (0 top-down); 0x477ed4:address of screen-part record 0, the map view, and through it 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (+ 0xc); 0x477ee4:i32 view width with its scroll bar (+ 0x10); 0x477ee8:i32 view height with its scroll bar (+ 0x14); 0x479554:ptr frame list of sprite group 19, status icons; territory + 0x20 (i8 owner, -1 none), + 0x35 (i8 energy in percent), + 0x66 + player (i8 seen level 0 to 4), + 0x74 (i8 index of the settlement cell in the cell list); territory + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row); frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | none |
| Random | none |
| Calls | 0x43144f WorldMapViewTopDownCellToPoint; 0x4323ef WorldMapViewIsometricCellToPoint; 0x428d9a FinishedBuildingOfFamilyFind; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

In units mode, for a territory the local player sees at level 2 or more, draws its status icons in a 2 x 2 block beside the settlement cell: a finished Shipyard or Hydroport, Airport or Military Airbase, Fuel Depot, and for an owned territory energy below 100%. Nothing is drawn when the block's anchor point lies outside the view.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi    ; 0x4318af-0x4318b6
ptr territory = argument 1                                       ; 0x4318b7
ptr view_record = 0x477ed4     # screen-part record 0, the map view: + 8 left, + 0xc top, + 0x10 width, + 0x14 height ; 0x4318ba
if u32[0x47fa98] stockpile_display != 0, return     # units mode only ; 0x4318bf-0x4318c6
if sx8(i8[territory + u32[0x4dd920] local_player + 0x66]) < 2 (signed), return     # the local player's seen level 0 to 4 ; 0x4318cc-0x4318d9
i32 cell_column = sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80]]) - 1     # cell list entry + 0x74 (the settlement cell); cell + 0 column; the cell left of it ; 0x4318df-0x4318ed
i32 cell_row = sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80] + 1])     # the entry read again; cell + 1 row ; 0x4318ee-0x4318f9
# i32 point_x = local [ebp-4], i32 point_y = local [ebp-8]: the icons' anchor
if u32[0x47faf4] isometric_view == 0     # top-down              ; 0x4318fd-0x431904
    WorldMapViewTopDownCellToPoint 0x43144f(cell_column, cell_row, address of point_x, address of point_y)     # the cell's top left corner ; 0x431906-0x431910
    point_y = point_y + 16                                       ; 0x431915-0x431919
else
    WorldMapViewIsometricCellToPoint 0x4323ef(cell_column, cell_row, address of point_x, address of point_y) ; 0x43191b-0x431925
    point_y = point_y - 16                                       ; 0x43192a
    point_x = point_x - 4                                        ; 0x43192e
end
if point_x < i32[view_record + 8] (signed), return     # left <= x < left + width, else nothing is drawn ; 0x431932-0x431938
if i32[view_record + 8] + i32[view_record + 0x10] <= point_x (signed), return ; 0x43193e-0x431947
if point_y < i32[view_record + 0xc] (signed), return     # top <= y < top + height ; 0x43194d-0x431953
if i32[view_record + 0xc] + i32[view_record + 0x14] <= point_y (signed), return ; 0x431959-0x431962
# 0x479554: frame list of sprite group 19, status icons; each copy is at the point plus the frame's hot spot (+ 0, + 2), its width (+ 4) and height (+ 6), row length = width, mode 0 (pixel 0 transparent)
if FinishedBuildingOfFamilyFind 0x428d9a(territory, 7, 0) != -1     # family 7: a finished Shipyard or Hydroport ; 0x431968-0x431973
    ptr port_icon = ptr[0x479554]     # frame 0                  ; 0x431975
    ScreenPictureCopyInClipped 0x43a60f(ptr[port_icon + 8], sx16(i16[port_icon + 0]) + point_x, sx16(i16[port_icon + 2]) + point_y, sx16(i16[port_icon + 4]), sx16(i16[port_icon + 6]), sx16(i16[port_icon + 4]), 0) ; 0x43197a-0x43199d
end
if FinishedBuildingOfFamilyFind 0x428d9a(territory, 8, 0) != -1     # family 8: a finished Airport or Military Airbase ; 0x4319a2-0x4319ad
    ptr air_icon = ptr[0x479554] + 0x10     # frame 1            ; 0x4319af-0x4319b4
    ScreenPictureCopyInClipped 0x43a60f(ptr[air_icon + 8], sx16(i16[air_icon + 0]) + point_x + 16, sx16(i16[air_icon + 2]) + point_y, sx16(i16[air_icon + 4]), sx16(i16[air_icon + 6]), sx16(i16[air_icon + 4]), 0)     # 16 pixels right ; 0x4319b7-0x4319dd
end
if FinishedBuildingOfFamilyFind 0x428d9a(territory, 12, 0) != -1     # family 12: a finished Fuel Depot ; 0x4319e2-0x4319ed
    ptr fuel_icon = ptr[0x479554] + 0x20     # frame 2           ; 0x4319ef-0x4319f4
    ScreenPictureCopyInClipped 0x43a60f(ptr[fuel_icon + 8], sx16(i16[fuel_icon + 0]) + point_x, sx16(i16[fuel_icon + 2]) + point_y + 16, sx16(i16[fuel_icon + 4]), sx16(i16[fuel_icon + 6]), sx16(i16[fuel_icon + 4]), 0)     # 16 pixels down ; 0x4319f7-0x431a1d
end
if sx8(i8[territory + 0x20]) == -1, return     # nobody owns the territory ; 0x431a22-0x431a27
if sx8(i8[territory + 0x35]) >= 100 (signed), return     # energy in percent ; 0x431a29-0x431a30
ptr energy_icon = ptr[0x479554] + 0x30     # frame 3, energy below 100% ; 0x431a32-0x431a37
ScreenPictureCopyInClipped 0x43a60f(ptr[energy_icon + 8], sx16(i16[energy_icon + 0]) + point_x + 16, sx16(i16[energy_icon + 2]) + point_y + 16, sx16(i16[energy_icon + 4]), sx16(i16[energy_icon + 6]), sx16(i16[energy_icon + 4]), 0)     # 16 pixels right and 16 down ; 0x431a3a-0x431a63
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x431a68-0x431a6d
```
