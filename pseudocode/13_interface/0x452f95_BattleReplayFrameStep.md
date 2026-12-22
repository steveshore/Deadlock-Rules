# 0x452f95 BattleReplayFrameStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452f95 |
| Name | BattleReplayFrameStep |
| Range | 0x452f95-0x452ff6 97 sha256:2d24c3b18ff5926f020538ff6c767eb0cf47004e703cc79249c97d790491f37a |
| System | 13 |
| File | 13_interface/0x452f95_BattleReplayFrameStep.md |
| Status | written |
| Build order | 26 |
| Tracker | 1837 |
| Rules | UI U9.3 + F37.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x57e848:i32 replay frame counter (frames since the last battle tick; 0 from the replay start 0x452e86); 0x4a74e4:i32 frames per battle tick (2, never written; spec .538707); 0x4dd8cc:u32 map-area window handle (class XenoBackground); 0x4bce78:address changed area rectangle 0x4bce78-0x4bce88 (left, top, right, bottom; the address is passed to InvalidateRect) |
| Writes | 0x57e848:i32 replay frame counter (+ 1 every frame, 0 when a battle tick runs); the battle state through BattleTickMoveAndFirePhases 0x42fa99 and BattleEndCheckWithTickLimit 0x42f9eb; the sprites and the changed area through the sprite routines; screen surface 1 through SettlementViewDraw 0x44a66f |
| Random | none |
| Calls | 0x42f9eb BattleEndCheckWithTickLimit; 0x42192d SpriteChangedAreaClear; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x421a15 SpriteDrawnListCountClear; 0x42fa99 BattleTickMoveAndFirePhases; 0x421ac3 SpriteScriptsAndMovesStep; 0x44a66f SettlementViewDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x4257c9 MapAreaWindowTimerStep |
| Data | none |
| Tests |  |

## What it does

One frame of a Combat Report replay (UI U9.3, spec .65958): once the battle has ended (0x42f9eb) it does nothing; otherwise it empties the changed area, selects surface 1, counts the frame and, when the count reaches the frames per tick 0x4a74e4 (2), runs one battle tick (0x42fa99, its result not looked at) and restarts the count, so the first tick comes on the second frame and one every second frame after; then every sprite takes one animation step, the field is drawn with the settlement view's passes and only the changed rectangle of the map-area window is repainted, then the movie window. Its pair BattleReplayRunToEndButton 0x453013 runs every remaining tick at once without the frame counter and draws one frame.

## How it is used

Called only by the map-area window's timer step 0x4257c9 (at 0x4257f5, each 66-millisecond tick of that window's timer 1, after GameTimerStep 0x444445) while the view is the battle view (0x47fa9c = 2), Pause Battle is off (0x57e838 = 0), the view is not being switched (0x47802c = 0) and no movie window is open (MovieWindowIsOpen 0x454219 gives 0); then 0x43611a. Draw order: it draws nothing itself; on a frame with a battle tick, first the draws of BattleTickMoveAndFirePhases 0x42fa99 as its How it is used gives them (for each moving unit in acting order those of the move step 0x42e5ab, which reaches the battle seed through the target choice 0x42da92 and the first generator through replay-only effects; then for each firing unit in acting order those of BattleUnitFireStep 0x42eaec: target choice, its fire-delay battle-seed step, replay-only effects, BattleShotHitRoll 0x42e982, hit effects); then, on every drawn frame, the first-generator draws of SpriteScriptsAndMovesStep 0x421ac3 (one per random script entry, head to tail of the sprite list); BattleEndCheckWithTickLimit 0x42f9eb, SpriteChangedAreaClear 0x42192d, ScreenSurfaceSelectAsCurrent 0x439f66, SpriteDrawnListCountClear 0x421a15, SettlementViewDraw 0x44a66f and MovieWindowInvalidate 0x4543dc draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x452f95-0x452f96
if BattleEndCheckWithTickLimit 0x42f9eb() != 0     # the battle has ended: nothing is done and the last picture stays ; 0x452f98-0x452f9d
    return     # jumps to the frame exit                         ; 0x452f9f
end
SpriteChangedAreaClear 0x42192d()     # the changed area 0x4bce78 becomes empty ; 0x452fa1
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # draw on screen surface 1 ; 0x452fa6-0x452fa8
SpriteDrawnListCountClear 0x421a15()                             ; 0x452fad
u32[0x57e848] replay_frame_counter = u32[0x57e848] replay_frame_counter + 1 ; 0x452fb2
if i32[0x57e848] replay_frame_counter >= i32[0x4a74e4] frames_per_battle_tick (signed)     # 2, a constant: a tick every second frame ; 0x452fb8-0x452fc3
    BattleTickMoveAndFirePhases 0x42fa99()     # one battle tick; its result (0 when the battle is over) is not looked at ; 0x452fc5
    u32[0x57e848] replay_frame_counter = 0                       ; 0x452fca-0x452fcc
end
SpriteScriptsAndMovesStep 0x421ac3(1)     # one animation step for every sprite ; 0x452fd1-0x452fd3
SettlementViewDraw 0x44a66f()     # the field with the settlement view's passes, on surface 1 ; 0x452fd8
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, address 0x4bce78 changed_area, 0)     # repaint only the changed rectangle, without erasing ; 0x452fdd-0x452fea
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when one is open ; 0x452fef
frame pop ebp; ret                                               ; 0x452ff4-0x452ff5
```
