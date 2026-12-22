# 0x436018 BuildingChosenPointerPictureAttach
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436018 |
| Name | BuildingChosenPointerPictureAttach |
| Range | 0x436018-0x4360c6 174 sha256:5718792e250688a9df71f636d040842f9289ac13610965b7eff8544e5c6de355 |
| System | 13 |
| File | 13_interface/0x436018_BuildingChosenPointerPictureAttach.md |
| Status | written |
| Build order | 6 |
| Tracker | 1148 |
| Rules | F37.12 |
| Arguments | stdcall ret 4; building_type:i32@[ebp+8] (building type 1 to 33 chosen in Select Building, or -1 when nothing was chosen) |
| Returns | none (eax holds what 0x430a66 left; not set when the type is -1) |
| Reads | 0x4dd8cc:u32 map picture window; 0x4979a8:i16 building table value + 4 picture group (40-byte records from 0x4979a4, by building type); 0x4979ad:i8 building table byte 9 size (1 one square, 2 for 2 x 2); 0x47fa78:ptr local player record, + 2 (i8 race); 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (its first frame record: +0x4 i16 width, +0x6 i16 height, +0x8 ptr pixels); the pointer's place (GetCursorPos) |
| Writes | 0x4d1e74:i32 building type on the mouse pointer (read by 0x435e0a); the pointer picture record 0x4d1e20 through 0x430a66 |
| Random | none |
| Calls | 0x465983; 0x465953; 0x430a66 PointerPictureAttach |
| Called by | 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x4360c6 StartConstructionButtonCommand; 0x44d4c6 TutorialStepCheckAndAdvance |
| Data | buildings.csv; sprite_groups.json#group_table |
| Tests |  |

## What it does

Puts the chosen building on the pointer (F37.12, UI U3 .134768): unless the type is -1 it stores the type in 0x4d1e74 and attaches the first frame of the building's picture group (building table +4, plus the local player's race for Housing, Apartment Complex, Luxury Housing, Art Complex and City Center, whose groups come one per race) at the pointer's place in the map picture window, anchor 1 for a one-square building and 2 for any other size (building table +9), with BuildingSetDownClickOnSettlementSquare 0x435e0a as the drop routine. Nothing is drawn here: the picture first shows at the next pointer move or map redraw.

## How it is used

The Build button 0x4360c6 passes the result of Select Building (dialog 12800; -1 for Cancel or a failed dialog, 0x45c074); the tutorial step machine 0x44d4c6 passes the Farm (4) at step 14 (0x44d6b0) and the University (17) at the step after message 0x25 (0x44daa9); and 0x435e0a, after a click that placed nothing, puts the Farm back at step 15 and the University at step 38 (0x436001, 0x43600a).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx     # local point: x at [ebp - 8], y at [ebp - 4] ; 0x436018-0x43601e
i32 building_type = argument 1     # the building type chosen, or -1 for none ; 0x43601f
if building_type != -1     # -1: Select Building was canceled; nothing happens ; 0x436022-0x436025
    GetCursorPos 0x465983(address of point)     # the pointer's place in screen coordinates ; 0x43602b-0x43602f
    MapWindowPoints 0x465953(0, u32[0x4dd8cc] map_picture_window, address of point, 1)     # from the screen into the map picture window's client coordinates ; 0x436034-0x436042
    i32 group = sx16(i16[0x4979a8 + building_type * 40])     # building table +4: the building's picture group ; 0x436047-0x43604a
    if building_type == 1 or building_type == 2 or building_type == 3 or building_type == 22 or building_type == 33     # Housing, Apartment Complex, Luxury Housing, Art Complex, City Center: one picture group per race ; 0x436052-0x436069
        group = group + sx8(i8[u32[0x47fa78] + 0x2])     # the local player's race (player record +2) ; 0x43606b-0x436075
    end
    ptr frame = u32[0x479470 + group * 12]     # sprite group table entry +0: the group's first frame record ; 0x436077-0x43607a
    i32[0x4d1e74] building_type_on_the_pointer = building_type     # read by the set-down click 0x435e0a ; 0x436081
    u32 anchor = 1                                               ; 0x436087
    i32 size = sx8(i8[0x4979ad + building_type * 40])     # building table +9: 1 for a one-square building, 2 for 2 x 2 ; 0x43608c-0x43608f
    if size - 1 != 0, anchor = anchor + 1     # anchor 1 (bottom 25 pixels below the point) for size 1, anchor 2 (50 pixels) for any other size ; 0x436097-0x43609a
    PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_picture_window, u32[frame + 0x8] pixels, x of point, y of point, sx16(i16[frame + 0x4]) width, sx16(i16[frame + 0x6]) height, anchor, 0x435e0a)     # the drop routine is BuildingSetDownClickOnSettlementSquare 0x435e0a; nothing is drawn until the next pointer move or map redraw ; 0x43609b-0x4360ba
end
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 4                  ; 0x4360bf-0x4360c3
```
