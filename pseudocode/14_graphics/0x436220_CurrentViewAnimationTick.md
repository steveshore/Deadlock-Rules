# 0x436220 CurrentViewAnimationTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436220 |
| Name | CurrentViewAnimationTick |
| Range | 0x436220-0x4362ca 170 sha256:9b3e69726fca1c05475e32c4c1d082dfad776652e001e77f7deb0e0cc05594cd |
| System | 14 |
| File | 14_graphics/0x436220_CurrentViewAnimationTick.md |
| Status | written |
| Build order | 8 |
| Tracker | 1154 |
| Rules | UI U5.2 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47a71c:u32 animation switch (1 in the data, never written); 0x47a74c:u32 time of the last counted tick (timeGetTime milliseconds; 0 at start); 0x47fa9c:u32 view (0 world); 0x47faf4:u32 isometric world view switch (0 top-down) |
| Writes | 0x47a74c:u32 time of the last counted tick (set to now on a tick with 1 to 8 steps, on the first tick and when the clock did not move forward) |
| Random | none |
| Calls | 0x465b81; 0x431e5a WorldMapViewTopDownAnimationTick; 0x433174 WorldMapViewIsometricAnimationTick; 0x44ab03 SettlementViewAnimationTick |
| Called by | 0x4257c9 MapAreaWindowTimerStep |
| Data | none |
| Tests |  |

## What it does

Counts the 66 milliseconds steps of wall time since the last counted tick (signed division rounded toward zero, at most 8) and, when there is at least one, stores the time and passes the count to the current view's animation tick: the settlement view redraw 0x44ab03 when the view is not the world, else the empty top-down (0x431e5a) or isometric (0x433174) world handler. The time past the whole steps is dropped, and under 66 milliseconds nothing happens and the stored time is kept.

## How it is used

Called by the map-area timer tick 0x4257c9 (66-millisecond timer). Draw order: this routine draws nothing itself; through 0x44ab03 the first generator is drawn by the settlement road traffic step 0x451fcb (0x451d7e at 0x451dea) and then by the sprite scripts 0x421ac3 (0x421d17, in a loop), plus any sound file variant draws (0x44e95a) of sounds those start; the world handlers draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx             ; 0x436220-0x436224
if u32[0x47a71c] != 0     # animation switch: 1 in the data and never written ; 0x436225-0x43622c
    u32 now = timeGetTime 0x465b81()                         ; 0x436232-0x436237
    if u32[0x47a74c] != 0 and now > u32[0x47a74c] (signed)     # 0x47a74c the time of the last tick that counted steps ; 0x436239-0x436248
        i16 steps = trunc16((now - u32[0x47a74c]) / 0x42)     # 66 milliseconds steps; signed division, rounds toward zero, the quotient kept ; 0x43624a-0x43625a
        i16 step_limit = 8                                   ; 0x43625e
        if steps >= step_limit (signed), steps = step_limit     # at most 8 steps; the smaller is picked through its address ; 0x436264-0x436279
        if steps != 0     # under 66 milliseconds: nothing, and the last tick time is kept, so the time adds up ; 0x43627d-0x436282
            u32[0x47a74c] = now     # the time past the whole steps (and past 8 steps) is dropped ; 0x436284
            if u32[0x47fa9c] != 0     # 0x47fa9c view: not the world view (1 settlement, 2 battle) ; 0x43628a-0x436291
                SettlementViewAnimationTick 0x44ab03(sx16(steps))     # redraws the settlement view: runs the sprite scripts one step (0x421ac3 with 1; the step count is not used) and invalidates the view; then jumps to the frame exit ; 0x4362b4-0x4362be
            else if u32[0x47faf4] == 0     # 0x47faf4 isometric world view switch: 0 the top-down view ; 0x436293-0x43629a
                WorldMapViewTopDownAnimationTick 0x431e5a(sx16(steps))     # does nothing; then jumps to the frame exit ; 0x43629c-0x4362a6
            else
                WorldMapViewIsometricAnimationTick 0x433174(sx16(steps))     # does nothing; then jumps to the frame exit ; 0x4362a8-0x4362b2
            end
        end
    else
        u32[0x47a74c] = now     # first tick, or the clock did not move forward (or wrapped): start counting from now ; 0x4362c0
    end
end
frame pop ebx; pop ecx; pop ebp; ret                         ; 0x4362c6-0x4362c9
```
