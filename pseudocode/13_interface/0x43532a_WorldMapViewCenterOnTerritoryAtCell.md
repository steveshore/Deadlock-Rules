# 0x43532a WorldMapViewCenterOnTerritoryAtCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43532a |
| Name | WorldMapViewCenterOnTerritoryAtCell |
| Range | 0x43532a-0x43540d 227 sha256:b9c77be379d00618bc22e1217e21d6d9fac582b35d5a48b845d701966688b964 |
| System | 13 |
| File | 13_interface/0x43532a_WorldMapViewCenterOnTerritoryAtCell.md |
| Status | written |
| Build order | 13 |
| Tracker | 1123 |
| Rules | F37.13; UI U4.1 + F37.1 |
| Arguments | stdcall ret 8; column:i32@[ebp+8] (world cell column, x); row:i32@[ebp+0xc] (world cell row, y) |
| Returns | none (eax as 0x425a48 left it; no caller reads it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, cell (x, y) at + 400 x y + 10 x x); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory + 0x80:ptr cell list entry 0, the territory's first world cell (its bytes + 0 column and + 1 row, read as i8); 0x47faf4:u32 isometric world view switch (0 top-down, not 0 isometric); 0x4bf67c:u32 visible columns of the top-down view; 0x4bf680:u32 visible rows of the top-down view; 0x4d1e68:u32 isometric view shown width in pixels (whole 32-pixel cells); 0x4d1e6c:u32 isometric view shown height in pixels (whole 32-pixel cells) |
| Writes | none directly; through 0x435171 the top-down origin 0x478018, 0x47801c, or through 0x435205 the isometric origin 0x47a70c, 0x47a710; through 0x435117 the selected territory 0x478014 and the territory flags + 0x1c |
| Random | none |
| Calls | 0x435171 WorldMapViewTopDownOriginSet; 0x435205 WorldMapViewIsometricOriginSet; 0x435117 SelectedTerritorySet; 0x425a48 MapAreaScrollBarsFollowOrigin |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown; 0x434f00 ZoomInOrOutCommand; 0x43540d CurrentTerritoryCenterCommand; 0x435b3f NextOwnTerritorySelectCommand; 0x435bea PreviousOwnTerritorySelectCommand; 0x44279a MainWindowGameScreenSetUpAtPlayStart |
| Data | none |
| Tests | T3-0x43532a-01 |

## What it does

In the world view only (returns at once when 0x47fa9c is not 0), takes the territory of world cell (column, row) and sets the view origin so a cell sits in the middle: in the top-down view the territory's first listed cell (cell list + 0x80, entry 0) less half the visible columns and rows (0x435171, which holds it inside the world), in the isometric view the passed cell itself, x = column - row - (shown width / 2) / 32 and y = (column + row) / 2 - (shown height / 2) / 32 (0x435205, which holds it in its limits); every halving and the division by 32 round toward zero (sar with the sign fix; the values are not negative in play). Then it makes that territory the selected one with a redraw in any case (0x435117(territory, 1)) and sets the scroll bar thumbs from the new origin (0x425a48).

## How it is used

Six callers: the map-area press 0x425a5b passes the world cell under a press on the Satellite Map (0x44b740) when in the world view and not in the tutorial; the mouse move 0x425b38 repeats that press while the left button is held, so dragging over the Satellite Map keeps recentering; Center on Territory (C, command 409) 0x43540d passes the selected territory's (0x478014) first cell; Next and Previous Territory (N, P; 0x435b3f, 0x435bea) pass the first cell of the next or previous territory the local player owns; Zoom In and Out 0x434f00, in the tutorial when the zoom is refused, passes the first cell of the home territory (local player record 0x47fa78 + 6) after showing the current message again; the start of play 0x44279a (new game 0x4430f3, loaded game 0x43877d) passes the first cell of the local player's home territory (player + 6), or when that is 0 or -1 the first cell of the first territory with cells that the local player owns. All but 0x434f00 and 0x44279a test the world view before calling, so the routine's own view test matters only for those two (in the settlement view the refused tutorial zoom changes nothing here). Since only the satellite press passes a cell that need not be the territory's first cell, the two views differ only there: top-down centers on the territory's first cell, isometric on the pressed cell. Draw order: no draw of its own; 0x435117 always redraws here, and in the isometric world view MapAreaRedraw 0x425168 can make first-generator draws in the music tick 0x44f5a3 (at most one, only when a track ends during the drawing), as 0x425168 says; the top-down view draws nothing, and 0x435171, 0x435205 and 0x425a48 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43532a-0x43532e
i32 row = argument 2     # world cell row (y)                    ; 0x43532f
i32 column = argument 1     # world cell column (x)              ; 0x435332
if u32[0x47fa9c] != 0     # view: not the world view (1 settlement, 2 battle) ; 0x435335-0x43533c
    return     # jumps to the frame exit; nothing is changed     ; 0x43533c
end
i32 territory_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2 territory number (cells from 0x4ee59e, 10 bytes each, 400 bytes a row); not checked ; 0x435342-0x43534f
ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record (signed product, lower 32 bits kept) ; 0x435353-0x435359
if u32[0x47faf4] == 0     # isometric world view switch: 0 = top-down view ; 0x43535f-0x435366
    # top-down: the territory's first listed cell (cell list + 0x80, entry 0; bytes + 0 column and + 1 row of that world cell), not the passed cell
    i32 first_column = sx8(i8[u32[territory + 0x80]])            ; 0x435368-0x43536e
    i32 half_columns = i32[0x4bf67c] / 2     # visible columns of the top-down view; sar 1 with the sign fix, so rounds toward zero ; 0x435371-0x43537b
    i32 origin_column = first_column - half_columns              ; 0x43537e
    i32 first_row = sx8(i8[u32[territory + 0x80] + 1])           ; 0x435380-0x435386
    i32 half_rows = i32[0x4bf680] / 2     # visible rows of the top-down view; sar 1 with the sign fix, so rounds toward zero ; 0x43538a-0x435394
    i32 origin_row = first_row - half_rows                       ; 0x435397
    WorldMapViewTopDownOriginSet 0x435171(origin_column, origin_row)     # held between 0 and world size less the visible cells; then jumps past the isometric branch ; 0x435399-0x4353a0
else
    # isometric: from the passed cell itself, not the territory's first cell
    i32 origin_x = column - row                                  ; 0x4353a2-0x4353a4
    i32 half_width = i32[0x4d1e68] / 2     # isometric view shown width in pixels; sar 1 with the sign fix, so rounds toward zero ; 0x4353a6-0x4353b0
    half_width = half_width / 32     # add 31 when negative, then sar 5: rounds toward zero ; 0x4353b3-0x4353ba
    origin_x = origin_x - half_width                             ; 0x4353bd
    i32 origin_y = (row + column) / 2     # sar 1 with the sign fix, so rounds toward zero ; 0x4353bf-0x4353c6
    i32 half_height = i32[0x4d1e6c] / 2     # isometric view shown height in pixels; sar 1 with the sign fix, so rounds toward zero ; 0x4353c9-0x4353d3
    half_height = half_height / 32     # add 31 when negative, then sar 5: rounds toward zero ; 0x4353d6-0x4353dd
    origin_y = origin_y - half_height                            ; 0x4353e0
    WorldMapViewIsometricOriginSet 0x435205(origin_x, origin_y)     # held in the limits 0x4d1e48-0x4d1e54 ; 0x4353e2-0x4353e4
end
territory_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # the same cell read again ; 0x4353eb-0x4353f8
SelectedTerritorySet 0x435117(territory_number, 1)     # 1: redraw the map area and the Satellite Map even when it was already selected ; 0x4353e9, 0x4353fc-0x4353fd
MapAreaScrollBarsFollowOrigin 0x425a48()     # the scroll bar thumbs show the new origin ; 0x435402
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x435407-0x43540a
```
