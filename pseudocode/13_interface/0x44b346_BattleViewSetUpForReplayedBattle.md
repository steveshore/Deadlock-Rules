# 0x44b346 BattleViewSetUpForReplayedBattle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b346 |
| Name | BattleViewSetUpForReplayedBattle |
| Range | 0x44b346-0x44b431 235 sha256:fbeeadebd5c7c91e6a363bd03f7019f52586144bf07ab0cc9b042edf7befb0b7 |
| System | 13 |
| File | 13_interface/0x44b346_BattleViewSetUpForReplayedBattle.md |
| Status | written |
| Build order | 8 |
| Tracker | 1655 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x10; argument 1:u32@[ebp+8] (the View Stats Bar setting 0x47faf0 the caller passes; not read); cell_column:i32@[ebp+0xc] (world cell column of the battle territory's settlement cell, one more for a battle off the settlement field, record +0xb = 0); cell_row:i32@[ebp+0x10] (its world cell row); battle_territory:ptr@[ebp+0x14] (the replayed battle record's territory, record +0x2) |
| Returns | none |
| Reads | 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x480a70:ptr settlement picture buffer |
| Writes | 0x577f7c:ptr territory of the settlement view (the battle territory); 0x480a68:i32 world cell column of the view (-1, then at once argument 2 through 0x44b01c); 0x477ee4:i32 view width (600); 0x477ee8:i32 view height (400); 0x477edc:i32 screen-part rectangles, 5 records of 0x20 bytes: left edge of the view (part 0); 0x477ee0:i32 top edge of the view; 0x480a78:i32 settlement view scroll offset across (0); 0x480a7c:i32 settlement view scroll offset down (0); through callees: the picture size, row starts, grid origin and world cell (0x44b01c), the picture (0x44aed7), the toolbar and sprite set (0x43be42), the moving-sprite list (0x4216fb, 0x452d33, 0x421ac3) |
| Random | none |
| Calls | 0x465947; 0x465a67; 0x43be42 ToolbarListAndSpriteSetLoadForView; 0x44b01c SettlementViewPictureSizeAndGridOriginSet; 0x44aed7 SettlementPictureMake; 0x4216fb SpriteListFreeAllAndSlotsReset; 0x452d33 BattleViewUnitSpritesCreate; 0x421ac3 SpriteScriptsAndMovesStep; 0x439f66 ScreenSurfaceSelectAsCurrent |
| Called by | 0x424d2f MapAreaLayoutForCurrentView |
| Data | none |
| Tests |  |

## What it does

Sets up the battle view of a replayed battle (view 2, UI U9.2 .82431-.83838): makes the battle territory the shown territory 0x577f7c, under the wait cursor loads the battle toolbar list and Combat Phase sprite set (0x43be42(3)), asks 0x44b01c for a 600 x 400 picture at the given world cell, sets the view to 600 x 400 centered in the window less 24 each way (rounded toward zero, + 12) with scroll offset 0, makes the ground picture (0x44aed7), then under the arrow cursor empties the moving-sprite list (0x4216fb), gives each battle unit its sprite (0x452d33), runs one animation step (0x421ac3(1)) and selects surfaces 0 then 1. Unlike the settlement view set-up 0x44b0d5 it sets no scroll bars or scroll steps, no colonist sprites, no toolbar buttons by seen level and no ambience.

## How it is used

Called only by the map-area layout 0x424d2f (at 0x424e68) on a relayout 0x4253ce while the view 0x47fa9c is 2 (a battle replay, started by BattleReplayStart 0x452e86), with the territory of the replayed battle record 0x57e834 (+0x2) and that territory's settlement cell (cell list +0x80, entry +0x74), the column one further right when the record's settlement field flag +0xb is 0; the layout then stops the settlement ambience slots (0x44f3c6). Draw order (first generator 0x440696, all through callees; this routine has no draw site): 0x43be42, 0x4216fb and 0x452d33 draw nothing; first the picture 0x44aed7 (none at No Detail; at Settlement Detail 1 to 4 the 192 noise-table draws of 0x448f63, the music draws SoundTick 0x44e7fa may make through 0x44f5a3 every fourth row pass, at Medium and High one draw per row of 0x4496e9 with its SoundTick calls, at High the SoundTick draws of 0x4497d7); then one draw per random script entry of the battle sprites in 0x421ac3(1) (0x421d17), in list order.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x44b346-0x44b34b
# argument 1 (the stats bar setting the caller passes) is not read
ptr battle_territory = argument 4     # the battle record's territory (record + 0x2) ; 0x44b34c
u32[0x577f7c] territory_of_the_settlement_view = battle_territory ; 0x44b34f
SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f02))     # IDC_WAIT, the hourglass ; 0x44b355-0x44b362
ToolbarListAndSpriteSetLoadForView 0x43be42(3)     # the battle toolbar list and the Combat Phase sprite set ; 0x44b367-0x44b369
i32 area_width = i32[0x4d2d74] current_surface_width - 24 ; 0x44b36e-0x44b374
i32 area_height = i32[0x4d2d78] current_surface_height - 24 ; 0x44b377-0x44b37d
u32[0x480a68] world_cell_column_of_the_view = -1     # overwritten at once by 0x44b01c (0x44b08b) ; 0x44b380
SettlementViewPictureSizeAndGridOriginSet 0x44b01c(cell_column, cell_row, 600, 400)     # cell_column = argument 2, cell_row = argument 3 ; 0x44b38a-0x44b39a
u32[0x477ee4] view_width = 600 ; 0x44b39f
u32[0x477ee8] view_height = 400 ; 0x44b3a9
u32[0x477edc] view_left_edge = (area_width - 600) / 2 + 12     # sar by 1, then adc adds back the bit shifted out when the result is negative: signed, rounds toward zero ; 0x44b3b3-0x44b3c3
u32[0x477ee0] view_top_edge = (area_height - 400) / 2 + 12     # the same, rounds toward zero ; 0x44b3c9-0x44b3d9
u32[0x480a78] scroll_offset_across = 0 ; 0x44b3df-0x44b3e1
u32[0x480a7c] scroll_offset_down = 0 ; 0x44b3e6-0x44b3e8
SettlementPictureMake 0x44aed7(battle_territory, u32[0x480a70] settlement_picture_buffer) ; 0x44b3ed-0x44b3f4
SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f00))     # IDC_ARROW ; 0x44b3f9-0x44b406
SpriteListFreeAllAndSlotsReset 0x4216fb() ; 0x44b40b
BattleViewUnitSpritesCreate 0x452d33() ; 0x44b410
SpriteScriptsAndMovesStep 0x421ac3(1) ; 0x44b415-0x44b417
ScreenSurfaceSelectAsCurrent 0x439f66(0) ; 0x44b41c-0x44b41e
ScreenSurfaceSelectAsCurrent 0x439f66(1) ; 0x44b423-0x44b425
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10 ; 0x44b42a-0x44b42e
```
