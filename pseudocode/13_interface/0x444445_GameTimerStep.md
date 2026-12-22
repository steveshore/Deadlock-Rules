# 0x444445 GameTimerStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444445 |
| Name | GameTimerStep |
| Range | 0x444445-0x4444a4 95 sha256:778ea2c27605176be757b5050b97a807de7db1e2283f4fd76fc63db200af9605 |
| System | 13 |
| File | 13_interface/0x444445_GameTimerStep.md |
| Status | written |
| Build order | 23 |
| Tracker | 1464 |
| Rules | F37.6 + F37.12; Formulas 30 |
| Arguments | cdecl; none |
| Returns | none (eax is 0 after a full pass, from clearing the running flag; after the early exit it holds what VideoTick left; neither caller reads it) |
| Reads | 0x5728c0:u32 game timer step running flag (also cleared by 0x410565 at 0x4105ab); 0x4a009c:i32 the value before the sound channel records 0x4a00a0 (-1 in the data; no instruction writes it); 0x574930:ptr network library ComService (stored at 0x4476d9); 0x4dd8c4:u32 main window |
| Writes | 0x5728c0:u32 game timer step running flag (1 during the pass, 0 after it) |
| Random | none |
| Calls | 0x454266 VideoTick; 0x44e7fa SoundTick; indirect@0x444470; 0x44d4c6 TutorialStepCheckAndAdvance; 0x46598f; 0x4263d3 BalloonHelpTimerStep; 0x446b9e NetworkCapsuleQueueApplyNext; 0x42fe65 CopyProtectionCheck |
| Called by | 0x4257c9 MapAreaWindowTimerStep; 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

One tick of the game's 66-millisecond timer (F37.6): it advances the playing movie (VideoTick); then, unless the step is already running (0x5728c0), it runs the sound tick (its test of 0x4a009c always passes), the network library's ComService, the tutorial step machine, the balloon help step (only while the main window is the active window), applies every received command waiting in the capsule ring (0x446b9e until it returns 0) and runs the copy check (0x42fe65).

## How it is used

Called by the main window procedure 0x445199 for WM_TIMER (0x113, at 0x445297; timer 1, set by 0x444374) and by the map-area window's timer step 0x4257c9 at 0x4257cc (both WM_TIMER paths of its procedure 0x425ebc, 0x425f70 and 0x426027), so during play it runs on both 66-millisecond timers; a call that comes in while a pass is running (a modal box's message loop opened from inside the pass) runs only VideoTick. Draw order: VideoTick's draws (through 0x453aab and 0x4539a6, AdvisorClipPickIdleName 0x42aaa3 draws from the first generator when an advisor box movie reaches its last frame with no repeat left), then SoundTick's (through the music tick 0x44f5a3, at most one first-generator draw), then those of the received commands applied through 0x446b9e > the command receiver ReceivedCommandApply 0x44717a (its file names the draws of each command; among them ReceiveSynchronizationRandomNumberCheck 0x446667's second-generator draw at 0x4466a6), in the order they arrived, then the copy check's one first-generator draw (0x42fe75) from turn 20 on; ComService is library code, and TutorialStepCheckAndAdvance 0x44d4c6 and BalloonHelpTimerStep 0x4263d3 draw nothing in this call.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x444445-0x444446
VideoTick 0x454266()     # runs before the guard test, so also in a call made while the step is already running ; 0x444448
if u32[0x5728c0] != 0, go to done     # 0x5728c0 step running: a call from inside the step (a nested message loop) does nothing more ; 0x44444d-0x444454
u32[0x5728c0] = 1                                                ; 0x444456
if i32[0x4a009c] == -1     # the 16-bit value before the sound channel records 0x4a00a0: -1 in the data and written by no instruction, so always true ; 0x444460-0x444467
    SoundTick 0x44e7fa(0)                                        ; 0x444469-0x44446b
end
call through u32[0x574930]()     # network library ComService (its address stored at 0x4476d9) ; 0x444470
TutorialStepCheckAndAdvance 0x44d4c6()                           ; 0x444476
if GetActiveWindow 0x46598f() == u32[0x4dd8c4]     # 0x4dd8c4 main window: balloon help only while the main window is the active window ; 0x44447b-0x444486
    BalloonHelpTimerStep 0x4263d3()                              ; 0x444488
end
while NetworkCapsuleQueueApplyNext 0x446b9e() != 0     # tested at the end of each pass; the first pass always runs: apply every received command waiting in the ring ; 0x44448d-0x444494
end
CopyProtectionCheck 0x42fe65()                                   ; 0x444496
u32[0x5728c0] = 0     # through eax, so eax is 0 on return ; 0x44449b-0x44449d
done: frame pop ebp; ret                                         ; 0x4444a2-0x4444a3
```
