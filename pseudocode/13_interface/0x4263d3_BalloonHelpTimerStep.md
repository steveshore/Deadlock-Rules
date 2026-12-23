# 0x4263d3 BalloonHelpTimerStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4263d3 |
| Name | BalloonHelpTimerStep |
| Range | 0x4263d3-0x42645d 138 sha256:4c938c987c6793c67156b8322731b0f749a32f367b61dfc41f95e35caaf37e44 |
| System | 13 |
| File | 13_interface/0x4263d3_BalloonHelpTimerStep.md |
| Status | written |
| Build order | 5 |
| Tracker | 852 |
| Rules | F37.10 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47faec:u32 Balloon Help Enabled; 0x47817c:i32 kept pointer x of the previous tick (screen); 0x478180:i32 kept pointer y of the previous tick (screen); 0x478170:u32 balloon window (0 when none is open); 0x478174:i32 balloon rest counter (ticks) |
| Writes | 0x478174:i32 balloon rest counter (+1 on a still tick with no balloon open, -1 down to 0 on a tick with the pointer moved); 0x47817c:i32 kept pointer x (the pointer's position this tick, only while Balloon Help is on); 0x478180:i32 kept pointer y (as x) |
| Random | none |
| Calls | 0x465983; 0x426256 BalloonHelpOpen; 0x42621e BalloonHelpClose |
| Called by | 0x444445 GameTimerStep |
| Data | none |
| Tests |  |

## What it does

One tick of balloon help: with Balloon Help Enabled on it reads the pointer's screen position; if the pointer is where it was on the previous tick and no balloon is open it adds 1 to the rest counter and opens a balloon (0x426256) when the counter reaches 5; if the pointer moved it takes 1 off the counter, not below 0; then it keeps the position for the next tick. With Balloon Help off it closes an open balloon (0x42621e).

## How it is used

Called by the 66-millisecond game timer step 0x444445 at 0x444488, only when the active window is the main window 0x4dd8c4 (0x44447b-0x444486).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8     # point: 8 bytes at [ebp - 8], the pointer's x and then its y ; 0x4263d3-0x4263d6
if u32[0x47faec] != 0     # Balloon Help Enabled ; 0x4263d9-0x4263e0
    GetCursorPos 0x465983(address of point)     # the pointer's screen position ; 0x4263e2-0x4263e6
    if i32[address of point + 0] == i32[0x47817c] and i32[address of point + 4] == i32[0x478180]     # kept pointer x and y of the previous tick: the pointer has not moved ; 0x4263eb-0x4263ff
        if u32[0x478170] == 0     # balloon window: none is open; an open balloon leaves the counter as it is ; 0x426401-0x426408
            u32[0x478174] = u32[0x478174] + 1     # balloon rest counter ; 0x42640a
            if i32[0x478174] >= 5 (signed)     # rested 5 ticks ; 0x426410-0x426418
                BalloonHelpOpen 0x426256()     # clears the rest counter ; 0x42641a-0x42641f
            end
        end
    else
        # the pointer moved: the rest counter counts down by 1, not below 0
        if i32[0x478174] > 0 (signed)                          ; 0x426421-0x426428
            i32 count = i32[0x478174] - 1                      ; 0x42642a-0x426430
        else
            count = 0                                          ; 0x426432
        end
        u32[0x478174] = count                                  ; 0x426434
    end
    i32[0x47817c] = i32[address of point + 0]     # kept for the next tick     ; 0x426439-0x42643c
    i32[0x478180] = i32[address of point + 4]                                  ; 0x426441-0x426449
else
    # Balloon Help switched off: close an open balloon, and the kept pointer position is not updated
    if u32[0x478170] != 0     # balloon window             ; 0x42644b-0x426452
        BalloonHelpClose 0x42621e()                            ; 0x426454
    end
end
frame pop ecx; pop ecx; pop ebp; ret                           ; 0x426459-0x42645c
```
