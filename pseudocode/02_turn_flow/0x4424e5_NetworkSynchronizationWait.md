# 0x4424e5 NetworkSynchronizationWait
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4424e5 |
| Name | NetworkSynchronizationWait |
| Range | 0x4424e5-0x44252a 69 sha256:d1e591145fa10c0ddc11227e80f3cdce5c945e96457a7cab472ca7b15c72f8be |
| System | 2 |
| File | 02_turn_flow/0x4424e5_NetworkSynchronizationWait.md |
| Status | written |
| Build order | 23 |
| Tracker | 1410;192;208 |
| Rules | T1; T2; F23.2 |
| Arguments | stdcall ret 4; turn:u32@[ebp+8] (never read) |
| Returns | none |
| Reads | 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds |
| Writes | 0x4ed50c+0x8:u8 turn done, player records of 0x25e bytes, slots 0 to 6 |
| Random | none |
| Calls | 0x44235d NetworkSynchronizationStartTimeRecord; 0x4423ce NetworkSynchronizationWaitLoop; 0x4360f7 TurnCountdownStart; 0x4423ae ResynchingMachinesDialogClose |
| Called by | 0x441680 NewGamePlayersAndWorldSetup; 0x442dd1 MainRoutineAndTurnLoop; 0x45cd1c LandingStageRun |
| Data | none |
| Tests |  |

## What it does

A network synchronization point at the start of a turn and again before the resolve (spec F23.2 .197021, T1, T2; UI U6.5). In order:

1. It stamps the synchronization start time (0x44235d: u32 0x5720e8 = timeGetTime).
2. It runs the network exchange 0x4423ce. That routine waits for the other machines; a machine that waits more than 750 milliseconds shows the Re-synching Machines box.
3. It clears every player's "turn done" byte (player record + 8) for slots 0 to 6.
4. When the Auto End timer is on (u32 0x47fb78), it starts the turn countdown with the Auto End seconds (0x4360f7 with u32 0x47fb7c).
5. It runs the network exchange 0x4423ce again.
6. It closes the Re-synching Machines box if one is open (0x4423ae).

The routine takes one argument (the turn number, as the turn loop passes it) and removes it (`ret 4`), but it never reads it.

## How it is used

The turn loop calls it twice a turn: at step "0.3" (0x4431d3), before the start-of-turn messages are shown and orders are given, and at step "14" (0x443346), before the order lists are made again and the resolve starts. The landing stage of a new game (0x45cd1c) also calls it, with 0.

## Pseudocode

```
frame push ebp; mov ebp, esp      # the argument [ebp + 8] is never read ; 0x4424e5-0x4424e6
NetworkSynchronizationStartTimeRecord 0x44235d()                   # synchronization start time: u32[0x5720e8] = timeGetTime 0x465b81() ; 0x4424e8
NetworkSynchronizationWaitLoop 0x4423ce()                   # network exchange; waits for the other machines ; 0x4424ed
i32 slot = 0                                                    ; 0x4424f2
loop: u8[0x4ed514 + slot * 0x25e] turn_done = 0   # player record + 8 ; 0x4424f4-0x4424fa
slot = slot + 1                                                 ; 0x442502
if slot < 7 (signed), go to loop                                ; 0x442503-0x442506
if u32[0x47fb78] auto_end_timer_on != 0                         ; 0x442508-0x44250f
    call 0x4360f7(u32[0x47fb7c] auto_end_seconds)   # start the turn countdown ; 0x442511-0x442517
end
NetworkSynchronizationWaitLoop 0x4423ce()                   # network exchange again ; 0x44251c
ResynchingMachinesDialogClose 0x4423ae()                   # close the Re-synching Machines box if it is open ; 0x442521
frame pop ebp; ret 4 (removes the unread argument)              ; 0x442526-0x442527
```
