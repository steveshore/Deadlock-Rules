# 0x4423ce NetworkSynchronizationWaitLoop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4423ce |
| Name | NetworkSynchronizationWaitLoop |
| Range | 0x4423ce-0x4424e5 279 sha256:2e5b2730a9ea33e243b17a3f54db074bac56ac35f83c761bf2ea32d823835fdb |
| System | 13 |
| File | 13_interface/0x4423ce_NetworkSynchronizationWaitLoop.md |
| Status | written |
| Build order | 22 |
| Tracker | 1409 |
| Rules | UI U6.5 + T8; F23.2; F18.2 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left from the last call) |
| Reads | 0x47fab0:i32 connection kind (-1 no network game); 0x47fab8:u32 host player (its address is held in a register); 0x4dd920:u32 local player; 0x4dd92c:i32 next free slot for a joining player (the host waits for this less 1 answers); 0x4dd934:i32 network synchronization answers counted (its address is held in a register); 0x4dd918:u32 quit flag; 0x4ed500:u32 turn number; 0x47fa90:u32 busy bits; 0x574930:u32 network library ComService address; 0x47fe1b:text 'WaitSync' (the address is passed only) |
| Writes | 0x47fa90:u32 busy bits (bit value 1 set while waiting, then cleared); 0x4dd934:u32 network synchronization answers counted (0 after the wait; 0 on another machine before it answers) |
| Random | second generator x1 @0x44243a |
| Calls | indirect@0x4423fe; 0x4411b8 WaitLoopMessagePump; 0x44236c ResynchingMachinesDialogOpenAfterDelay; 0x44066c RandomShort; 0x446945 SendCommand; 0x446aaa NetworkSendQueueWaitUntilEmpty; indirect@0x4424ae |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4424e5 NetworkSynchronizationWait; 0x44252a NetworkSynchronizationSingleWait |
| Data | none |
| Tests |  |

## What it does

A network synchronization point (spec T8, F23.2; nothing outside a network game): the host waits, running ComService, the message pump and the delayed Re-synching Machines box, until the count of command 49 answers reaches next free slot - 1 or the quit flag is set or the connection closes; then it draws RandomShort 'WaitSync' and sends command 50 (call 0x446945, the network command send) with the turn number and the draw's low and high words (the upper 16 bits is always 0), which every other machine checks against its own draw. Any other machine sends command 49 (synchronization acknowledged) with its player and the turn number, and waits the same way until command 50 sets its count, or the quit flag or a closed connection ends the wait; when the host changes during the wait it answers the new host again, or, when it is itself the new host, goes on as the host.

## How it is used

NetworkSynchronizationWait 0x4424e5 calls it twice (0x4424ed, 0x44251c), at the turn start and before the resolve and in the landing stage; the network saved-game load 0x410565 at 0x4105b5 (after the claims, before the local race test) and at 0x410633 (before the unclaimed colonies go to the computer); 0x44252a at 0x442532, the synchronization of Select Your Race (0x45ba81, 0x45bcef). Each caller stamps the start time (0x44235d) before its first call only. Draw order: its own draw, RandomShort 'WaitSync' at 0x44243a (second generator), runs once per call on the host only (also on a machine that becomes host during the wait), after the wait however it ended, and never outside a network game; the other machines draw nothing here themselves: their matching draw is command 50's receiver 0x446667 ('NetSyncDone', second generator), applied while they wait, whose arrival ends the wait. During the waits (both loops and 0x446aaa) the message pump 0x4411b8 passes the main window's timer messages on, whose step GameTimerStep 0x444445 draws, in this order, through the movie tick and the music tick (first generator), through the received commands it applies (0x446b9e > 0x44717a) and through the copy check 0x42fe65 (one first-generator draw per tick from turn 20, spec .496108), as its file says. 0x446945 waits and pumps only for a computer player (type 3 or more), never here; 0x44236c and 0x446aaa draw nothing of their own.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x4423ce-0x4423d3
ptr sync_answers = 0x4dd934     # u32[0x4dd934] network synchronization answers counted (on the host, command 49 answers; elsewhere 1 once command 50 came) ; 0x4423d4
ptr host_player = 0x47fab8     # u32[0x47fab8] host player     ; 0x4423d9
if i32[0x47fab0] == -1     # 0x47fab0 connection kind: -1 no network game ; 0x4423de
    return     # jumps to the frame exit                         ; 0x4423e5
end
if u32[host_player] != u32[0x4dd920], go to answer_host     # 0x4dd920 local player ; 0x4423eb-0x4423f3
#
# The host: wait for the answers of the others, then send the check number
host_wait: u32[0x47fa90] = u32[0x47fa90] | 1     # 0x47fa90 busy bits: bit value 1, waiting at a synchronization point ; 0x4423f5
while i32[0x47fab0] != -1 and (i32[0x4dd92c] - 1) > i32[sync_answers] (signed) and u32[0x4dd918] == 0     # 0x4dd92c next free slot for a joining player, so all the other humans; 0x4dd918 quit flag; tested before each pass; the first test is jumped to ; 0x4423fc, 0x44240e-0x442428
    ComService through u32[0x574930]()     # 0x574930 network library ComService ; 0x4423fe
    WaitLoopMessagePump 0x4411b8()                               ; 0x442404
    ResynchingMachinesDialogOpenAfterDelay 0x44236c()     # after 750 milliseconds of waiting ; 0x442409
end
u32[0x47fa90] = u32[0x47fa90] & 0xfffffffe     # clears bit value 1 ; 0x44242a
u32[sync_answers] = 0                                            ; 0x442431-0x442433
u32 check_number = RandomShort 0x44066c(0x47fe1b)     # 0x47fe1b label 'WaitSync' (not read); second generator, 0 to 32,767 ; 0x442435-0x44243a
u32 check_high = (check_number >> 16 (signed, rounds toward minus infinity)) & 0xffff     # always 0 ; 0x44243f-0x442444
u32 check_low = check_number & 0xffff                            ; 0x44244b
SendCommand 0x446945(u32[0x4dd920], 0x32, u32[0x4ed500], check_low, check_high)     # sends a network command to all (player, command, value 1, value 2, value 3 as 16-bit values at message + 0x10 to + 0x16), only in a network game (0x4dd928): command 50, the random-number check, with the turn number (0x4ed500) and the draw ; 0x44244a, 0x442450-0x44245f
NetworkSendQueueWaitUntilEmpty 0x446aaa()                        ; 0x442464
return     # jumps to the frame exit                             ; 0x442469
#
# Any other machine: answer the host, then wait for its command 50
answer_host: u32[sync_answers] = 0                               ; 0x44246b-0x44246d
u32 host_answered = u32[host_player]                             ; 0x44246f
SendCommand 0x446945(u32[0x4dd920], 0x31, u32[0x4dd920], u32[0x4ed500], 0)     # the network command send above: command 49, synchronization acknowledged, with the local player and the turn number ; 0x442471-0x442487
NetworkSendQueueWaitUntilEmpty 0x446aaa()                        ; 0x44248c
u32[0x47fa90] = u32[0x47fa90] | 1     # bit value 1, waiting at a synchronization point ; 0x442491
while i32[0x47fab0] != -1 and u32[sync_answers] == 0 and u32[0x4dd918] == 0     # command 50's receiver 0x446667 sets the count to 1; tested before each pass; the first test is jumped to ; 0x442498, 0x4424be-0x4424d3
    if host_answered != u32[host_player]     # the host has changed during the wait ; 0x44249a-0x44249c
        if u32[host_player] == u32[0x4dd920], go to host_wait     # this machine is the new host ; 0x44249e-0x4424a6
        go to answer_host     # answer the new host            ; 0x4424ac
    end
    ComService through u32[0x574930]()                           ; 0x4424ae
    WaitLoopMessagePump 0x4411b8()                               ; 0x4424b4
    ResynchingMachinesDialogOpenAfterDelay 0x44236c()            ; 0x4424b9
end
u32[0x47fa90] = u32[0x47fa90] & 0xfffffffe                       ; 0x4424d5
u32[sync_answers] = 0                                            ; 0x4424dc-0x4424de
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x4424e0-0x4424e4
```
