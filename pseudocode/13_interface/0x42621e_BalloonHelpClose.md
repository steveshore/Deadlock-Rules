# 0x42621e BalloonHelpClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42621e |
| Name | BalloonHelpClose |
| Range | 0x42621e-0x426256 56 sha256:e6b69a198dcee0014852dbef0e514df63d26bf0e4d6785fd3dbfeb48d41300f0 |
| System | 13 |
| File | 13_interface/0x42621e_BalloonHelpClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 850 |
| Rules | F37.10 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x478170:u32 balloon window (0 when none is open) |
| Writes | 0x478170:u32 balloon window (set to 0); 0x478174:u32 balloon rest counter (set to 0); 0x47816c:u32 balloon open flag (set to 0); 0x4bf6f0:i32 pointer x where the balloon opened (set to -1) |
| Random | none |
| Calls | 0x4659c5 |
| Called by | 0x4263d3 BalloonHelpTimerStep; 0x4411b8 WaitLoopMessagePump; 0x4444c2 PointerPictureRemoveAndBalloonHelpClose; 0x44d44d TutorialMessageShow; 0x45c8e5 LandingDialogMapClick |
| Data | none |
| Tests |  |

## What it does

When a balloon help window is open (0x478170 not 0), destroys it and clears the window, the rest counter 0x478174 and the balloon open flag 0x47816c, and sets the kept pointer x 0x4bf6f0 to -1; with no balloon open it does nothing.

## How it is used

Called by the balloon timer 0x4263d3 when balloon help is switched off, by the message pump 0x4411b8 on a mouse button or a pointer move, by the main window losing activation 0x4444c2, by Oolan's Advice box 0x44d44d before it opens, and by 0x45c8e5.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x42621e-0x42621f
if u32[0x478170] balloon_window != 0                            ; 0x426221-0x426228
    DestroyWindow 0x4659c5(u32[0x478170] balloon_window)        ; 0x42622a-0x426230
    u32[0x478170] balloon_window = 0                            ; 0x426235-0x426237
    u32[0x478174] balloon_rest_counter = 0                      ; 0x42623c-0x42623e
    u32[0x47816c] balloon_open = 0                              ; 0x426243-0x426245
    i32[0x4bf6f0] balloon_pointer_x = -1     # no pointer place kept, so the next pointer move is a move ; 0x42624a
end
frame pop ebp; ret                                              ; 0x426254-0x426255
```
