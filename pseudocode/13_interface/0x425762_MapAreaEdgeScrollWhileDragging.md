# 0x425762 MapAreaEdgeScrollWhileDragging
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425762 |
| Name | MapAreaEdgeScrollWhileDragging |
| Range | 0x425762-0x4257c9 103 sha256:c8dd9015bdafa03cdbb4bb48a44a1103b9a4591c22a05fce0c40fee685ea9879 |
| System | 13 |
| File | 13_interface/0x425762_MapAreaEdgeScrollWhileDragging.md |
| Status | written |
| Build order | 11 |
| Tracker | 836 |
| Rules | UI U4.1 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x4dd8ec:i32 screen width (pixels, compared signed); 0x4dd8f0:i32 screen height (pixels, compared signed); locals point x:i32@[ebp-8], point y:i32@[ebp-4] (screen pixels from GetCursorPos) |
| Writes | none (0x43544b's origin routines write the origin) |
| Random | none |
| Calls | 0x430a58 PointerPictureIsHeld; 0x465983; 0x43544b MapAreaScrollBySteps; 0x4256e1 MapAreaScrollBarThumbsSet |
| Called by | 0x4257c9 MapAreaWindowTimerStep |
| Data | none |
| Tests |  |

## What it does

While a picture rides on the pointer (0x430a58), reads the pointer's screen position (GetCursorPos) and moves the map one step toward each screen edge it touches (0x43544b: x <= 0 left, x >= screen width - 1 right, y <= 0 up, y >= screen height - 1 down; in a corner two steps, across first); then, picture or not, sets both scroll bar thumbs from the origin (0x4256e1).

## How it is used

Its only caller 0x4257c9 is the map-area window's WM_TIMER handler (timer 1, 66 milliseconds, started on WM_CREATE by 0x42568e; window procedure 0x425ebc): each tick runs the shared game timer step 0x444445, then, unless the view is being switched (0x47802c) or the movie window is open (0x454219), the battle view's playback and countdown (and nothing more), or in the settlement view the ambience slots 0x44f098; then, only while the orders phase flag 0x4bf68c is set, the turn countdown 0x43611a, the animation tick 0x436220 when no picture is on the pointer, and last this routine. Draw order: no draw of its own; each of its up to four steps runs, in the order left, right, up, down, 0x43544b redraws the map (0x425168) after every move: in the isometric world view 0x432dfc's sound tick 0x44e7fa can make first-generator draws in the music tick 0x44f5a3 (0x44f62f, 0x44f662, 0x44f66f, 0x44f6a8; at most one per sound tick, only when a track ends during the drawing); in the settlement view 0x44ac60 draws for each road traffic mover it adds (speed 0x451ee5, then first way 0x451dea) and then 0x421ac3(1) once per random script entry (0x421d17); the top-down world view draws nothing; 0x4256e1 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8     # room for the pointer position: x at [ebp - 8], y at [ebp - 4] ; 0x425762-0x425765
if PointerPictureIsHeld 0x430a58() != 0     # a picture rides on the pointer (a drag) ; 0x425768-0x42576f
    GetCursorPos 0x465983(address of point)     # i32 point.x = [ebp - 8], i32 point.y = [ebp - 4], screen pixels; the result is not tested ; 0x425771-0x425775
    if i32 point.x <= 0 (signed)     # at the left edge of the screen ; 0x42577a-0x42577e
        MapAreaScrollBySteps 0x43544b(0 left, 1 step) ; 0x425780-0x425784
    end
    if u32[0x4dd8ec] screen width - 1 <= point.x (signed)     # at the right edge ; 0x425789-0x425792
        MapAreaScrollBySteps 0x43544b(1 right, 1 step) ; 0x425794-0x425798
    end
    if i32 point.y <= 0 (signed)     # at the top edge ; 0x42579d-0x4257a1
        MapAreaScrollBySteps 0x43544b(2 up, 1 step) ; 0x4257a3-0x4257a7
    end
    if u32[0x4dd8f0] screen height - 1 <= point.y (signed)     # at the bottom edge ; 0x4257ac-0x4257b5
        MapAreaScrollBySteps 0x43544b(3 down, 1 step) ; 0x4257b7-0x4257bb
    end
end
MapAreaScrollBarThumbsSet 0x4256e1()     # on every call, a picture on the pointer or not ; 0x4257c0
frame pop ecx; pop ecx; pop ebp; ret     # no arguments, nothing returned ; 0x4257c5-0x4257c8
```
