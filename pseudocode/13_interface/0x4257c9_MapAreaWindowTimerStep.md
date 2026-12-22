# 0x4257c9 MapAreaWindowTimerStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4257c9 |
| Name | MapAreaWindowTimerStep |
| Range | 0x4257c9-0x425832 105 sha256:8edf6dca886b67d18e90b91aa7672c02ee9a343aab481192de3818321a097c9b |
| System | 13 |
| File | 13_interface/0x4257c9_MapAreaWindowTimerStep.md |
| Status | written |
| Build order | 27 |
| Tracker | 837 |
| Rules | UI U9.3; T2 (.149157) + F37.6; T2 |
| Arguments | cdecl; none (the WM_TIMER case passes nothing, so the timer number is not looked at) |
| Returns | none (eax is left as the last call left it; the window procedure 0x425ebc returns 0 itself) |
| Reads | 0x47802c:u32 view switch in progress (1 during the switch 0x435b18, then 0); 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle replay); 0x57e838:u32 battle paused flag (Pause Battle); 0x4bf68c:u32 orders phase (1 from 0x443287 to 0x443300 of each turn) |
| Writes | none (its callees write their own cells) |
| Random | none |
| Calls | 0x444445 GameTimerStep; 0x454219 MovieWindowIsOpen; 0x452f95 BattleReplayFrameStep; 0x43611a TurnCountdownTimerStep; 0x44f098 AmbienceSlotsRun; 0x430a58 PointerPictureIsHeld; 0x436220 CurrentViewAnimationTick; 0x425762 MapAreaEdgeScrollWhileDragging |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map-area window's WM_TIMER step (its timer 1, 66 milliseconds): runs the shared game step 0x444445, then stops while the view is being switched (0x47802c) or a pop-up or dialog movie window is open (0x454219); in the battle replay view (2) it runs one replay frame 0x452f95 unless Pause Battle is on, then the turn countdown 0x43611a, and stops there. In the other views it runs the ambience slots 0x44f098 in the settlement view (1), and then, only while the orders-phase flag 0x4bf68c is set, the turn countdown 0x43611a, the current view's animation tick 0x436220 (only when no picture rides on the pointer, 0x430a58) and edge scrolling 0x425762.

## How it is used

The WM_TIMER (0x113) case of the map-area window procedure 0x425ebc, in both its switches (busy bits 0x47fa90 clear, 0x425f70, or set, 0x426027), so it runs on every tick of the map-area window's timer 1 (started on WM_CREATE by 0x42568e) whatever the busy bits; with the main window's timer (0x445297, GameTimerStep 0x444445 alone) the game step runs about twice every 66 milliseconds during play. Draw order in one tick: first the draws of GameTimerStep 0x444445 as its How it is used gives them (VideoTick's, SoundTick's, those of the received commands applied through 0x446b9e in the order they arrived, then the copy check's first-generator draw from turn 20 on), also on a tick that then stops at the view-switch or movie test; then in the battle replay view, with Pause Battle off, those of BattleReplayFrameStep 0x452f95 (on a frame with a battle tick the draws of BattleTickMoveAndFirePhases 0x42fa99, then on every drawn frame the first-generator draws of the sprite scripts 0x421ac3); in the settlement view the first-generator draws of AmbienceSlotsRun 0x44f098 (slot 0 first: wait, hold, entry, pan and pitch draws as its cell gives); then, in the orders phase, those of CurrentViewAnimationTick 0x436220 (in the settlement view, on a tick with at least one step, the road traffic step 0x451fcb's and then the sprite scripts 0x421ac3's first-generator draws; none in the world view) and of MapAreaEdgeScrollWhileDragging 0x425762 (only with a picture on the pointer at a screen edge: each move's map redraw, in the isometric world view at most one music-tick draw per sound tick, in the settlement view the road traffic movers' and sprite scripts' draws); the turn countdown 0x43611a (SendEndTurn 0x4464b1 included), MovieWindowIsOpen 0x454219 and PointerPictureIsHeld 0x430a58 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4257c9-0x4257ca
GameTimerStep 0x444445()     # the shared game step, on every tick of this window's timer ; 0x4257cc
if u32[0x47802c] view_switch_in_progress != 0, return     # jumps to the frame exit at 0x425830 ; 0x4257d1-0x4257d8
if MovieWindowIsOpen 0x454219() != 0, return     # a pop-up or dialog movie window is open; jumps to the frame exit at 0x425830 ; 0x4257da-0x4257e1
if u32[0x47fa9c] view == 2     # the battle replay view          ; 0x4257e3-0x4257ea
    if u32[0x57e838] battle_paused == 0, BattleReplayFrameStep 0x452f95()     # Pause Battle off: one replay frame ; 0x4257ec-0x4257f5
    TurnCountdownTimerStep 0x43611a()     # also while Pause Battle is on, and whatever 0x4bf68c holds ; 0x4257fa
    frame pop ebp; ret     # the battle view ends here: no animation tick and no edge scrolling ; 0x4257ff-0x425800
end
if u32[0x47fa9c] view == 1, AmbienceSlotsRun 0x44f098()     # the settlement view: one pass of the ambience slots ; 0x425801-0x42580a
if u32[0x4bf68c] orders_phase != 0     # the world view (0) and the settlement view (1), only while the players give orders ; 0x42580f-0x425816
    TurnCountdownTimerStep 0x43611a()                            ; 0x425818
    if PointerPictureIsHeld 0x430a58() == 0, CurrentViewAnimationTick 0x436220()     # no animation tick while a picture rides on the pointer ; 0x42581d-0x425826
    MapAreaEdgeScrollWhileDragging 0x425762()                    ; 0x42582b
end
frame pop ebp; ret     # eax is left as the last call left it; the window procedure returns 0 itself ; 0x425830-0x425831
```
