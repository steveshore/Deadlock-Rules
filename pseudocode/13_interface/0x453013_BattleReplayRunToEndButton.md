# 0x453013 BattleReplayRunToEndButton
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453013 |
| Name | BattleReplayRunToEndButton |
| Range | 0x453013-0x45306a 87 sha256:502a978ef9acd59445038bac2e7100643cc4482a585deb17da66d66f8a23a91d |
| System | 13 |
| File | 13_interface/0x453013_BattleReplayRunToEndButton.md |
| Status | written |
| Build order | 26 |
| Tracker | 1839 |
| Rules | F37.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd8cc:u32 map-area window handle (class XenoBackground); 0x4bce78:address changed area rectangle 0x4bce78-0x4bce88 (left, top, right, bottom; the address is passed to InvalidateRect) |
| Writes | none (the battle state through BattleTickMoveAndFirePhases 0x42fa99 and BattleEndCheckWithTickLimit 0x42f9eb; the Juggernaut loop slots through 0x4529e9; the sprites and the changed area through the sprite routines; screen surface 1 through SettlementViewDraw 0x44a66f) |
| Random | none |
| Calls | 0x42f9eb BattleEndCheckWithTickLimit; 0x42192d SpriteChangedAreaClear; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x421a15 SpriteDrawnListCountClear; 0x42fa99 BattleTickMoveAndFirePhases; 0x4529e9 SoundEffectJuggernautLoopStopAll; 0x421ac3 SpriteScriptsAndMovesStep; 0x44a66f SettlementViewDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | ptr@0x481580 |
| Data | none |
| Tests |  |

## What it does

The End Battle button of the battle toolbar (spec .402156, UI .85639): when the battle has not yet ended it empties the changed area, selects surface 1, runs battle ticks (0x42fa99) with nothing drawn until BattleEndCheckWithTickLimit 0x42f9eb says the battle is over, stops both Juggernaut engine loops (0x4529e9), then draws one frame as the replay frame does (one animation step, the field, the changed rectangle repainted, the movie window). Unlike its pair BattleReplayFrameStep 0x452f95 it neither reads nor resets the frame counter 0x57e848 and does not look at Pause Battle.

## How it is used

The routine of record 2 of the battle toolbar's button list 0x4814f4 (pointer at 0x481580; End Battle, frame 20, button id 0), run by the toolbar 0x44c61f on the release of the left button over a pressed button with that id, so after Replay Battle 0x452ff6, the left one, when both were pressed on their shared pixel column (spec .399531). Draw order: it draws nothing itself; first, for each remaining tick in turn, the draws of BattleTickMoveAndFirePhases 0x42fa99 as its How it is used gives them (for each moving unit in acting order those of the move step 0x42e5ab, battle seed through the target choice 0x42da92 and first generator through replay-only effects; then for each firing unit in acting order those of BattleUnitFireStep 0x42eaec: target choice, its fire-delay battle-seed step, replay-only effects, BattleShotHitRoll 0x42e982, hit effects); then the first-generator draws of the one animation step SpriteScriptsAndMovesStep 0x421ac3 (one per random script entry, head to tail of the sprite list); BattleEndCheckWithTickLimit 0x42f9eb, SoundEffectJuggernautLoopStopAll 0x4529e9, SpriteChangedAreaClear 0x42192d, ScreenSurfaceSelectAsCurrent 0x439f66, SpriteDrawnListCountClear 0x421a15, SettlementViewDraw 0x44a66f and MovieWindowInvalidate 0x4543dc draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x453013-0x453014
if BattleEndCheckWithTickLimit 0x42f9eb() != 0     # the battle has already ended: the button does nothing ; 0x453016-0x45301b
    return     # jumps to the frame exit                         ; 0x45301d
end
SpriteChangedAreaClear 0x42192d()     # the changed area 0x4bce78 becomes empty ; 0x45301f
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # draw on screen surface 1 ; 0x453024-0x453026
SpriteDrawnListCountClear 0x421a15()                             ; 0x45302b
# the frame counter 0x57e848 is neither read nor reset here
while BattleEndCheckWithTickLimit 0x42f9eb() == 0     # tested before each pass: the jump at 0x453030 enters at the test ; 0x453030, 0x453037-0x45303e
    BattleTickMoveAndFirePhases 0x42fa99()     # one battle tick, nothing drawn; its result is not looked at ; 0x453032
end
SoundEffectJuggernautLoopStopAll 0x4529e9()     # stops both Juggernaut engine loops ; 0x453040
SpriteScriptsAndMovesStep 0x421ac3(1)     # one animation step for every sprite ; 0x453045-0x453047
SettlementViewDraw 0x44a66f()     # the field at the end of the battle, on surface 1 ; 0x45304c
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, address 0x4bce78 changed_area, 0)     # repaint only the changed rectangle, without erasing ; 0x453051-0x45305e
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when one is open ; 0x453063
frame pop ebp; ret                                               ; 0x453068-0x453069
```
