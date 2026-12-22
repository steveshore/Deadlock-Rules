# 0x433e99 SettlementViewPointerLeftButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433e99 |
| Name | SettlementViewPointerLeftButtonDown |
| Range | 0x433e99-0x433f8f 246 sha256:f502abc699da2bf19642620f9f068b9ed02afeb1681a0de78626998b9d8a1f84 |
| System | 13 |
| File | 13_interface/0x433e99_SettlementViewPointerLeftButtonDown.md |
| Status | written |
| Build order | 6 |
| Tracker | 1104 |
| Rules | F37.13 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (window x of the press, map-area window coordinates; the pointer picture's x); y:i32@[ebp+0xc] (window y); inside_x:i32@[ebp+0x10] (x less the map part's left edge, from 0x424ff8); inside_y:i32@[ebp+0x14] (y less the map part's top edge); keys:u8@[ebp+0x18] (the press's wParam, low byte: value 4, MK_SHIFT) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x577f7c:ptr territory of the settlement view; 0x4dd920:u32 local player; 0x499c20:u32 tutorial runs; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x479878:ptr frame list of sprite group 86 + race, colonist figures (12-byte group entries, indexed by 12 x race; its first frame record is used); 0x4dd8cc:u32 map-area window handle (class XenoBackground); territory + 0x66 + player (i8 seen level); building + 0x8 (i16 territory number), + 0x18 (u8 workers); building's territory + 0x20 (i8 owner); frame record + 4 (i16 width), + 6 (i16 height), + 8 (ptr pixels) |
| Writes | 0x4d1e78:ptr building the workers were picked up from; the pointer picture record 0x4d1e20-0x4d1e48 through 0x430a66 |
| Random | none |
| Calls | 0x449ba1 SettlementViewPartPointToSquare; 0x433d96 SettlementViewSquareInformationBoxShow; 0x43392c SettlementSquareBuildingFind; 0x430a66 PointerPictureAttach |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

The settlement view's left-press step (F37.13, UI U5.5): when the local player sees the territory at level 3 or more and the point is on one of the 6 x 6 squares, a press with Shift (not in the tutorial) opens the square information box (0x433d96); otherwise, in the local colony's own territory (seen level 4), a press on a building with workers keeps that building in 0x4d1e78 and puts a colonist figure of the territory owner's race on the pointer (anchor 0, centered on the point) with ColonistDropOnSettlementSquare 0x433b44 as its drop routine. It moves no worker itself, and the figure first shows at the next pointer move or map redraw.

## How it is used

Called by the map-area left press 0x425a5b (WM_LBUTTONDOWN through 0x425ebc) when nothing is on the pointer, the point is in the map part (0x424ff8 part 0) and the view is the settlement view (0x47fa9c = 1); the release 0x425e9b or the next press then drops the colonist through 0x430a38 onto the square under the pointer (B12). It draws no random number and calls none that does.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x433e99-0x433ea1
i32 seen_level = sx8(i8[u32[0x577f7c] territory_of_the_settlement_view + u32[0x4dd920] local_player + 0x66])     # territory + 0x66 + player: the local player's seen level ; 0x433ea2-0x433ead
if seen_level < 3 (signed), go to done                           ; 0x433eb2-0x433eb5
SettlementViewPartPointToSquare 0x449ba1(argument 3, argument 4, address of column, address of row)     # argument 3, 4: the point inside the map part; i32 column (local_0x4), row (local_0x8) ; 0x433ebb-0x433ec9
if column < 0 (signed), go to done                               ; 0x433ece-0x433ed2
if column >= 6 (signed), go to done                              ; 0x433ed8-0x433edc
if row < 0 (signed), go to done                                  ; 0x433ee2-0x433ee6
if row >= 6 (signed), go to done                                 ; 0x433eec-0x433ef0
i32 square = row * 6 + column     # 0 to 35                         ; 0x433ef6-0x433efe
if u32[0x499c20] tutorial_runs == 0 and (u8 argument 5 & 4) != 0     # argument 5: the press's wParam; value 4, MK_SHIFT ; 0x433f01-0x433f0e
    SettlementViewSquareInformationBoxShow 0x433d96(square)     # Shift + press: the square information box ; 0x433f10-0x433f11
    go to done                                                   ; 0x433f16
end
if seen_level != 4, go to done     # only in the local colony's own territory ; 0x433f18-0x433f1b
ptr building = SettlementSquareBuildingFind 0x43392c(square)     # building record, or 0 ; 0x433f1d-0x433f23
if building == 0, go to done                                     ; 0x433f25-0x433f27
ptr building_territory = 0x4f241e territory_records + sx16(i16[building + 0x8]) * 0x6ce     # building + 0x8: territory number; product signed, lower 32 bits kept ; 0x433f29-0x433f33
if u8[building + 0x18] == 0, go to done     # building + 0x18: workers; none to pick up ; 0x433f39-0x433f3d
u32[0x4d1e78] building_the_workers_were_picked_up_from = building ; 0x433f3f
i32 race = sx8(i8[0x4ed50e + sx8(i8[building_territory + 0x20]) * 0x25e])     # race of the territory's owner (player records + 2; index x 0x12f, then x 2) ; 0x433f45-0x433f4f
ptr frame = u32[0x479878 + race * 12]     # frame list of sprite group 86 + race (colonist figures): its first frame record ; 0x433f57-0x433f5a
PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_area_window, u32[frame + 0x8], argument 1, argument 2, sx16(i16[frame + 0x4]), sx16(i16[frame + 0x6]), 0, 0x433b44)     # pixels, the window point (x, y), width, height, anchor 0 centered, drop routine ColonistDropOnSettlementSquare 0x433b44; the result is not read ; 0x433f61-0x433f81
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x14 ; 0x433f86-0x433f8c
```
