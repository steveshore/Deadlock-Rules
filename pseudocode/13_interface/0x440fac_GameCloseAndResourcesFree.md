# 0x440fac GameCloseAndResourcesFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440fac |
| Name | GameCloseAndResourcesFree |
| Range | 0x440fac-0x441073 199 sha256:2b905a4b5f2de3b2c4e8e2c7fb175a059b47279a170efb085b0a2ff4bd86eda5 |
| System | 13 |
| File | 13_interface/0x440fac_GameCloseAndResourcesFree.md |
| Status | written |
| Build order | 22 |
| Tracker | 1386;219 |
| Rules | UI U1.5; UI U3.2 |
| Arguments | stdcall ret 4; network_leave:u32@[ebp+8] (not 0: the local player leaves the network session first and the network is shut down at the end; 1 after a game and at program exit, 0 when a loaded game replaces the world) |
| Returns | none (eax is left from the last call) |
| Reads | 0x4dd920:u32 local player; 0x4dd8c4:u32 main window; 0x4dd910:ptr the packed world picture block (world picture height map block, from the allocation table); 0x480a70:ptr settlement picture buffer 'Back Buf' (from the allocation table); 0x4dd90c:ptr satellite map picture 'Mini Ter' (from the allocation table, made by 0x44bbe8); 0x5748e4:u32 network library NetShutdown address |
| Writes | 0x47faa0:u32 game running (0); 0x4dd910:ptr the packed world picture block (0); 0x480a70:ptr settlement picture buffer (0); 0x4dd90c:ptr satellite map picture 'Mini Ter' (0) |
| Random | none |
| Calls | 0x410963 NetworkSaveTransferClose; 0x446dd6 NetworkSessionDropPlayer; 0x44f592 MusicModeSetStopped; 0x44f3c6 AmbienceSlotsStop; 0x45417a MovieAndAdvisorClipWindowsClose; 0x44d0f5 TutorialEnd; 0x442622 MainWindowChildWindowsDestroy; 0x44ce34 SpriteSetGlobalAndPhaseSetsFree; 0x41f2dd MemoryAllocationTableFreeAll; 0x465a07; 0x41f260 MemoryAllocationTableFree; 0x446aaa NetworkSendQueueWaitUntilEmpty; 0x446c3f NetworkCapsuleQueueClear; indirect@0x441068 |
| Called by | 0x438579 SavedGameFileRead; 0x441073 ProgramExitCleanUpAndQuit; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Closes the game (UI U1.5): clears game running, closes the network save transfer (0x410963), with the argument not 0 takes the local player out of the network session (0x446dd6(local, 1)), stops the music and the ambience, closes the movie and advisor windows, ends the tutorial, destroys the toolbar and map-area windows, frees the sprite sets and the whole allocation table (0x41f2dd), takes the menu bar off the main window (SetMenu 0), clears the three picture pointers 0x4dd910, 0x480a70 and 0x4dd90c (their 0x41f260 calls find no table entry left and free nothing), waits for the send queue to empty, and with the argument not 0 clears the received-command ring (0x446c3f) and calls NetShutdown. The argument alone decides the leave and the shutdown: they run for every game with argument 1, single-player games too.

## How it is used

The main routine 0x442dd1 calls it with 1 at 0x443423 (call 69, after the game, once DEADLOCK.PRF is written by 0x43d049); the program exit 0x441073 with 1 at 0x441088 (after the end-of-demo pitch 0x440f71 when it runs, before the palette and GDI clean-up); SavedGameFileRead 0x438579 with 0 at 0x438720 when the loaded world settings differ from those in memory, before the sprite sets and fonts are loaded again (0x43be88) and the world picture is made again. Draw order: it draws nothing itself and its callees have no draws of their own; while 0x446dd6 and 0x446aaa wait they run the message pump 0x4411b8, during which the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x440fac-0x440faf
u32 network_leave = argument 1     # 1 after a game and at program exit, 0 when a loaded game replaces the world ; 0x440fb0
u32[0x47faa0] = 0     # game running ; 0x440fb3-0x440fb5
NetworkSaveTransferClose 0x410963()                              ; 0x440fba
if network_leave != 0                                            ; 0x440fbf-0x440fc1
    NetworkSessionDropPlayer 0x446dd6(u32[0x4dd920], 1)     # 0x4dd920 local player; sends command 13 first in a network game; outside one it only sets the cursor ; 0x440fc3-0x440fcb
end
MusicModeSetStopped 0x44f592()                                   ; 0x440fd0
AmbienceSlotsStop 0x44f3c6()                                     ; 0x440fd5
MovieAndAdvisorClipWindowsClose 0x45417a()                       ; 0x440fda
TutorialEnd 0x44d0f5()                                           ; 0x440fdf
MainWindowChildWindowsDestroy 0x442622()     # the toolbar and the map area ; 0x440fe4
SpriteSetGlobalAndPhaseSetsFree 0x44ce34()                       ; 0x440fe9
MemoryAllocationTableFreeAll 0x41f2dd()     # frees every block of the allocation table, the three picture blocks below included ; 0x440fee
if u32[0x4dd8c4] != 0     # 0x4dd8c4 main window ; 0x440ff3-0x440ffa
    SetMenu 0x465a07(u32[0x4dd8c4], 0)     # takes the menu bar off ; 0x440ffc-0x441004
end
if u32[0x4dd910] != 0     # 0x4dd910 the packed world picture block ; 0x441009-0x441010
    MemoryAllocationTableFree 0x41f260(u32[0x4dd910])     # memory block free by its pointer; the table entry is gone already, so nothing is freed and it returns 0 ; 0x441012-0x441018
    u32[0x4dd910] = 0                                            ; 0x44101d-0x44101f
end
if u32[0x480a70] != 0     # 0x480a70 settlement picture buffer 'Back Buf' ; 0x441024-0x44102b
    MemoryAllocationTableFree 0x41f260(u32[0x480a70])     # nothing left to free, as above ; 0x44102d-0x441033
    u32[0x480a70] = 0                                            ; 0x441038-0x44103a
end
if u32[0x4dd90c] != 0     # 0x4dd90c satellite map picture 'Mini Ter' ; 0x44103f-0x441046
    MemoryAllocationTableFree 0x41f260(u32[0x4dd90c])     # nothing left to free, as above ; 0x441048-0x44104e
    u32[0x4dd90c] = 0                                            ; 0x441053-0x441055
end
NetworkSendQueueWaitUntilEmpty 0x446aaa()                        ; 0x44105a
if network_leave != 0                                            ; 0x44105f-0x441061
    NetworkCapsuleQueueClear 0x446c3f()                          ; 0x441063
    NetShutdown through u32[0x5748e4]()     # 0x5748e4 network library NetShutdown; in every game, single player too ; 0x441068
end
frame pop ebx; pop ebp; ret 4                                    ; 0x44106e-0x441070
```
