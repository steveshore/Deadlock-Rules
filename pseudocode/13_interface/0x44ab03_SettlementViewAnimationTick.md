# 0x44ab03 SettlementViewAnimationTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ab03 |
| Name | SettlementViewAnimationTick |
| Range | 0x44ab03-0x44ab43 64 sha256:9bb44c67237bf705e463c224b60d38632e2d5e66d0d2a9bb395dd45b928c3292 |
| System | 13 |
| File | 13_interface/0x44ab03_SettlementViewAnimationTick.md |
| Status | written |
| Build order | 7 |
| Tracker | 1645 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 4; steps:i32@[ebp+8] (animation steps counted by 0x436220, 1 to 8; never read) |
| Returns | none |
| Reads | 0x4dd8cc:u32 background window; 0x4bce78:address changed area left (the address of the changed area rectangle 0x4bce78-0x4bce88, passed to InvalidateRect) |
| Writes | none (through the callees: the changed area 0x4bce78 cleared and grown, surface 1 made current, the drawn-sprite count, the road traffic movers, the sprites' scripts and places, the view drawn on surface 1) |
| Random | none |
| Calls | 0x42192d SpriteChangedAreaClear; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x421a15 SpriteDrawnListCountClear; 0x451fcb SettlementRoadTrafficMoversStep; 0x421ac3 SpriteScriptsAndMovesStep; 0x44a66f SettlementViewDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x436220 CurrentViewAnimationTick |
| Data | none |
| Tests |  |

## What it does

Runs one animation step of the settlement view (UI U5.2): empties the changed area, makes surface 1 current, clears the drawn-sprite list, steps the road traffic movers once (0x451fcb) and every sprite once (0x421ac3(1)), redraws the whole view on surface 1 (0x44a66f), then has Windows repaint only the changed area rectangle of the background window (InvalidateRect, no erase) and the movie window (0x4543dc).

## How it is used

Called by 0x436220 CurrentViewAnimationTick in the settlement view on a tick with at least one counted step, once whatever the count. Draw order: no draw of its own; first 0x451fcb, one first-generator draw through 0x451d7e (0x451dea) for each mover that reaches sub-cell 0, 0 in this step, in mover order 0 up; then 0x421ac3(1), one draw (0x421d17) for each random 16-bit value the sprites' scripts reach, in list order; 0x42192d, 0x439f66, 0x421a15, 0x44a66f and 0x4543dc draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44ab03-0x44ab04
# argument 1, the steps counted by the caller, is never read
SpriteChangedAreaClear 0x42192d()                            ; 0x44ab06
ScreenSurfaceSelectAsCurrent 0x439f66(1)                     ; 0x44ab0b-0x44ab0d
SpriteDrawnListCountClear 0x421a15()                         ; 0x44ab12
SettlementRoadTrafficMoversStep 0x451fcb()                   ; 0x44ab17
SpriteScriptsAndMovesStep 0x421ac3(1)                        ; 0x44ab1c-0x44ab1e
SettlementViewDraw 0x44a66f()                                ; 0x44ab23
InvalidateRect 0x465929(u32[0x4dd8cc], 0x4bce78, 0)     # background window; the changed area rectangle (0x4bce78-0x4bce88); do not erase ; 0x44ab28-0x44ab35
MovieWindowInvalidate 0x4543dc()                             ; 0x44ab3a
frame pop ebp; ret 4                                         ; 0x44ab3f-0x44ab40
```
