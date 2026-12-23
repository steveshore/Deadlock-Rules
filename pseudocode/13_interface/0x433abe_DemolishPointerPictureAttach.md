# 0x433abe DemolishPointerPictureAttach
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433abe |
| Name | DemolishPointerPictureAttach |
| Range | 0x433abe-0x433b44 134 sha256:c9d672c485a8dea36ec22573ed569649b3aac23bf0e77b1c285c1598efea4f30 |
| System | 13 |
| File | 13_interface/0x433abe_DemolishPointerPictureAttach.md |
| Status | written |
| Build order | 6 |
| Tracker | 1101 |
| Rules | Formulas 36 |
| Arguments | cdecl; none |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4dd8cc:u32 map picture window; 0x577f7c:ptr territory of the settlement view; 0x4dd920:i32 local player; territory + 0x66 + player (i8 seen level 0 to 4); 0x479530:ptr sprite group 016 entry +0, the demolish pointer picture's frame record (+0x4 i16 width, +0x6 i16 height, +0x8 ptr pixels); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1568:ptr text "Sorry.  You cannot demolish buildings in an opponent's territory.  Nice try, though."; 0x481b6c: picture record passed as the fifth argument of the message box 0x45a5fc, sprite group 014 frame 9 (not read here); the pointer's place (GetCursorPos) |
| Writes | none (the pointer picture record 0x4d1e20 is filled by 0x430a66) |
| Random | none |
| Calls | 0x465983; 0x465953; 0x430a66 PointerPictureAttach; 0x430962 PointerPictureRedrawInPlace; 0x45a5fc MessageBoxShow |
| Called by | 0x444b09 MainWindowCommand; ptr@0x4813d0 |
| Data | strings.json; sprite_groups.json#group_table; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Arms Demolish (spec .92704): when the local player's seen level of the settlement view's territory is 4 (the player's own), it puts the demolish picture (sprite group 016) on the pointer at the pointer's place in the map picture window, centered (anchor 0), with DemolishClickOnSettlementSquare 0x4339cd as the drop routine, and draws it at once (0x430962); otherwise it shows the "Oolan's Advice" box "Sorry. You cannot demolish buildings in an opponent's territory. Nice try, though." with OK only.

## How it is used

Run by the command switch 0x444b09 for command 807 (key D, no menu item) only in the settlement view (0x47fa9c = 1, 0x444fcc), and through the settlement toolbar's Demolish Building record (routine pointer 0x4813d0, record 16 of the list 0x4810a4), which the toolbar runs on the release of the left button (F37.6). The next press or release in the map area drops the picture and runs 0x4339cd with the point (F37.13).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8     # point: 8 bytes at [ebp - 8], x and then y ; 0x433abe-0x433ac1
GetCursorPos 0x465983(address of point)     # the pointer's place in screen coordinates ; 0x433ac4-0x433ac8
MapWindowPoints 0x465953(0, u32[0x4dd8cc] map_picture_window, address of point, 1)     # from the screen into the map picture window's client coordinates ; 0x433acd-0x433adb
ptr territory = u32[0x577f7c] territory_of_the_settlement_view ; 0x433ae0
i32 local_player = u32[0x4dd920] local_player                ; 0x433ae5
if sx8(i8[territory + 0x66 + local_player]) == 4     # the local player's seen level of the territory: 4 is the player's own territory ; 0x433aeb-0x433af3
    ptr frame = u32[0x479530] demolish_frame     # sprite group 016 entry +0: its frame record (the demolish pointer picture) ; 0x433af5
    PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_picture_window, u32[frame + 0x8] pixels, i32[address of point + 0], i32[address of point + 4], sx16(i16[frame + 0x4]) width, sx16(i16[frame + 0x6]) height, 0, 0x4339cd)     # anchor 0: centered on the point; the drop routine is DemolishClickOnSettlementSquare 0x4339cd ; 0x433afa-0x433b1a
    PointerPictureRedrawInPlace 0x430962()     # the picture shows at once ; 0x433b1f
    go to done                                               ; 0x433b24
end
MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1568] "Sorry.  You cannot demolish buildings in an opponent's territory.  Nice try, though.", 4, 0, 0x481b6c)     # buttons 4: OK only; picture record 0x481b6c ; 0x433b26-0x433b3b
done: frame pop ecx; pop ecx; pop ebp; ret     # cdecl, no arguments ; 0x433b40-0x433b43
```
