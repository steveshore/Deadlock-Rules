# 0x43be42 ToolbarListAndSpriteSetLoadForView
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43be42 |
| Name | ToolbarListAndSpriteSetLoadForView |
| Range | 0x43be42-0x43be88 70 sha256:a428268ad73e3f4b56c7d937daf0a173077adacb360818e3976bcf18c9be5f73 |
| System | 13 |
| File | 13_interface/0x43be42_ToolbarListAndSpriteSetLoadForView.md |
| Status | written |
| Build order | 7 |
| Tracker | 1281 |
| Rules | F37.6 |
| Arguments | stdcall ret 4; view_plus_one:u32@[ebp+8] (1 world view, 2 settlement view, 3 battle view: the view number 0x47fa9c plus 1; any other value does nothing) |
| Returns | none (eax as the last callee left it; no caller reads it) |
| Reads | 0x480c84:toolbar list of the world view (the address is passed only; 48-byte records); 0x4810a4:toolbar list of the settlement view (the address is passed only); 0x4814f4:toolbar list of the battle view (the address is passed only) |
| Writes | none (through 0x44c180: 0x4816d4 current toolbar list and the records' icon pictures; through the loaders: the sprite set ring and loaded pictures) |
| Random | none |
| Calls | 0x44c180 ToolbarListPick; 0x43bb8c SpriteSetControlPhaseLoad; 0x43ba6c SpriteSetSettlementPhaseLoad; 0x43bc64 SpriteSetCombatPhaseLoad |
| Called by | 0x424d2f MapAreaLayoutForCurrentView; 0x44267d WorldOrSettlementViewToolbarAndSpriteSetLoad; 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x44b346 BattleViewSetUpForReplayedBattle |
| Data | sprite_groups.json |
| Tests |  |

## What it does

Sets up the toolbar and the sprites of a view (spec F37.6 .399531): for 1 it makes the world toolbar list current (ToolbarListPick 0x44c180(0x480c84)) and loads the Control Phase sprite set (0x43bb8c); for 2 the settlement list (0x4810a4) and the Settlement Phase set (0x43ba6c); for 3 the battle list (0x4814f4) and the Combat Phase set (0x43bc64); the toolbar is picked (laid out and drawn, or in the tutorial every button disabled) before the sprite set is loaded.

## How it is used

Called by the map-area layout 0x424d2f for the world view (view 0, at 0x424e76, then the top-down 0x431e61 or isometric 0x43317b picture size), so on every relayout 0x4253ce (map-area size 0x4256d7, zoom 0x435b18 and the other 12 call sites); by 0x44267d, which passes 2 when the view 0x47fa9c is the settlement view and else 1 (main routine call 49 at 0x443276, at every turn start, and the play-start view and menu set-up 0x44279a at 0x4427e0, reached for a new game at 0x4430f3 and from the saved-game reader at 0x43877d, when the map-area and toolbar windows exist); by the settlement view setup 0x44b0d5 with 2 (at 0x44b150, under the wait cursor); and by the battle field setup 0x44b346 with 3 (at 0x44b369, for a replayed battle, view 2).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43be42-0x43be43
u32 view_plus_one = argument 1     # 1 world, 2 settlement, 3 battle (the view number 0x47fa9c plus 1) ; 0x43be45
if view_plus_one == 1     # world view                       ; 0x43be48-0x43be49
{
    ToolbarListPick 0x44c180(0x480c84)     # world toolbar list ; 0x43be53-0x43be58
    SpriteSetControlPhaseLoad 0x43bb8c()     # world map (Control Phase) sprite set ; 0x43be5d
}
else if view_plus_one == 2     # settlement view             ; 0x43be4b-0x43be4c
{
    ToolbarListPick 0x44c180(0x4810a4)     # settlement toolbar list ; 0x43be64-0x43be69
    SpriteSetSettlementPhaseLoad 0x43ba6c()     # Settlement Phase sprite set ; 0x43be6e
}
else if view_plus_one == 3     # battle view (a replayed battle) ; 0x43be4e-0x43be4f
{
    ToolbarListPick 0x44c180(0x4814f4)     # battle toolbar list ; 0x43be75-0x43be7a
    SpriteSetCombatPhaseLoad 0x43bc64()     # Combat Phase sprite set ; 0x43be7f
}
# any other value does nothing; each branch jumps to the frame exit ; 0x43be51, 0x43be62, 0x43be73
frame pop ebp; ret 4                                         ; 0x43be84-0x43be85
```
