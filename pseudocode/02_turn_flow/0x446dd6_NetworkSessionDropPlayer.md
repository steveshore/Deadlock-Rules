# 0x446dd6 NetworkSessionDropPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446dd6 |
| Name | NetworkSessionDropPlayer |
| Range | 0x446dd6-0x447134 862 sha256:1bdfb42688c58ff1a8058a4552bfd3dff303028da4b92a86e7cd4660497520b5 |
| System | 2 |
| File | 02_turn_flow/0x446dd6_NetworkSessionDropPlayer.md |
| Status | written |
| Build order | 22 |
| Tracker | 1577 |
| Rules | T8 |
| Arguments | stdcall ret 8; leaving_player:u32@[ebp+8] (player number 0 to 6 of the human who leaves or is dropped); send_leave_command:u32@[ebp+0xc] (not 0: when the leaver is the local player, command 13 is sent first; the callers pass 1 for the local player and 0 for another player) |
| Returns | none |
| Reads | 0x5748d4:u32 player drop in progress (re-entry guard); 0x47fa90:u32 busy bits; 0x47fab0:u32 connection kind (-1 none); 0x4ed50d:u8 player records + 1 player type (indexed by player x 0x25e; 0 none, 1-2 human, 3 computer, -1 unclaimed); 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x48012c:u32 host-change command 51 received; 0x480130:u32 host-change command 3 received; 0x4dd92c:u32 next free slot for a joining player, also the count of command 52 answers on a new host; 0x4dd918:u32 quit flag; 0x4a1a20:u32 pointer to the text Network Error (message box title); 0x4a1a24:u32 pointer to the text: the slaves are not responding; 0x4a1a28:u32 pointer to the text: the master is not responding; 0x481b0c message box picture record (address passed only); 0x5748e4:u32 address of NetShutdown; 0x574924:u32 address of NetNewMasterSetup; 0x574968:u32 address of ForceDisconnect; 0x574928:u32 address of NetSwitchMasters |
| Writes | 0x5748d4:u32 player drop in progress (1, then 0); 0x47fa90:u32 busy bits (bit value 2 set, then cleared); 0x4ed50d:u8 player records + 1 player type of the leaver (0); 0x48012c:u32 host-change command 51 received (0); 0x480130:u32 host-change command 3 received (0); 0x480120:u32 received command being handled (0, before each call of 0x446b9e); 0x47fab8:u32 host player (the new host, or the local player); 0x4dd92c:u32 next free slot for a joining player (1 on a new host; less 1 on the host when a non-host human drops); 0x4dd934:u32 network synchronization answers counted (0, on a new host); 0x47fab0:u32 connection kind (-1); 0x4dd928:u32 network game flag (0) |
| Random | none |
| Calls | 0x465947; 0x465a67; 0x4333a0 HumanPlayersCount; 0x44552e SendColonyLeavesGame; 0x446aaa NetworkSendQueueWaitUntilEmpty; 0x446d37 NewGameMasterFind; 0x4411b8 WaitLoopMessagePump; 0x446b9e NetworkCapsuleQueueApplyNext; indirect@0x446ed5; indirect@0x446ef9; 0x446d05 SendNewGameMasterAnnouncement; indirect@0x446f0b; 0x465b81; 0x45a5fc MessageBoxShow; 0x446d6c NetworkPlayEndForLastHuman; 0x446cdc SendNewGameMasterReady; 0x441d70 EndTurnOfAllComputerColonies; indirect@0x447060; 0x446945 SendCommand; 0x430287 DebugLogMessageWrite; indirect@0x4470f9 |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4387fc LoadGameCommand; 0x440fac GameCloseAndResourcesFree; 0x441d98 ColonyLeavesGameApply; 0x44214a ResynchingMachinesDialogProcedure; 0x45318c ColonyEliminationRemoveEverything |
| Data | none |
| Tests |  |

## What it does

Takes a human or unclaimed player (type 1, 2 or -1) out of the network session: its player type becomes 0, and when it was the host and more than two humans were counted before the drop, the first remaining human slot (0x446d37) becomes host through commands 51, 52 and 3, with a 10-second Yes/No question to any computer kept waiting for the other side (Yes makes the local player host and ends the network game through 0x446d6c and returns at once). When the leaver is the local player its connection is closed (connection kind -1, network game flag 0, NetShutdown), after command 13 when the second argument is not 0.

## How it is used

The callers at 0x410605, 0x43882b, 0x440fcb and 0x4422e9 pass the local player and 1 (quitting, leaving, race not found); 0x441e9a and 0x453251 pass another human player and 0 (a player dropped by command 13, a colony eliminated, spec .628731). A second call while one runs (guard 0x5748d4) only sets the arrow cursor.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x446dd6-0x446ddb
u32 leaving_player = argument 1     # player number 0 to 6 ; 0x446ddc
if u32[0x5748d4] player_drop_in_progress == 0     # else a drop is already being handled: only the arrow cursor is set ; 0x446ddf-0x446de6
{
    u32[0x5748d4] = 1 ; 0x446dec
    u32[0x47fa90] busy_bits = u32[0x47fa90] | 2     # bit value 2: a player drop is being handled ; 0x446df6
    ptr wait_cursor = LoadCursorA 0x465947(0, 0x7f02)     # 0x7f02 the hourglass cursor ; 0x446dfd-0x446e04
    SetCursor 0x465a67(wait_cursor) ; 0x446e09-0x446e0a
    if u32[0x47fab0] connection_kind != -1 and u8[0x4ed50d + leaving_player * 0x25e] player_type != 0 and sx8(i8[0x4ed50d + leaving_player * 0x25e]) < 3 (signed)     # a network game, and the player is a human (type 1, 2) or unclaimed (-1); index signed, lower 32 bits kept ; 0x446e0f-0x446e41
    {
        i32 human_count = HumanPlayersCount 0x4333a0()     # counted before the leaver's type is cleared; the leaver and unclaimed slots count ; 0x446e47-0x446e4c
        if leaving_player == u32[0x4dd920] local_player and argument 2 send_leave_command != 0 ; 0x446e4e-0x446e5a
        {
            SendColonyLeavesGame 0x44552e(u32[0x4dd920])     # sends command 13 for the local player (T7) ; 0x446e5c-0x446e62
            NetworkSendQueueWaitUntilEmpty 0x446aaa() ; 0x446e67
        }
        u8[0x4ed50d + leaving_player * 0x25e] = 0     # player type 0: none ; 0x446e6c-0x446e72
        if leaving_player == u32[0x47fab8] host_player and human_count > 2 (signed)     # the host left and at least two humans remain ; 0x446e7a-0x446e89
        {
            u32 new_host = NewGameMasterFind 0x446d37() ; 0x446e8f-0x446e94
            if leaving_player == u32[0x4dd920]     # the local player is the host that leaves ; 0x446e96-0x446e9e
            {
                while u32[0x48012c] new_game_master_announcement_received == 0 and u32[0x47fab0] != -1     # tested at the top; waits for command 51 from the new host, with no time limit ; 0x446eb1-0x446ec1
                {
                    WaitLoopMessagePump 0x4411b8()     # handles the waiting Windows messages ; 0x446ea0
                    u32[0x480120] received_command_being_handled = 0 ; 0x446ea5-0x446ea7
                    NetworkCapsuleQueueApplyNext 0x446b9e()     # handles one received network command ; 0x446eac
                }
                u32[0x48012c] = 0 ; 0x446ec3-0x446ec5
                NetworkSendQueueWaitUntilEmpty 0x446aaa() ; 0x446eca
                u32[0x47fab8] = new_host ; 0x446ecf
                call through u32[0x5748e4] NetShutdown()     # then on to the end part below ; 0x446ed5-0x446edb
            }
            else
            {
                if new_host == u32[0x4dd920]     # the local player is the new host ; 0x446ee0-0x446ee6
                {
                    i32 answers_needed = human_count - 1 ; 0x446eec
                    u32[0x4dd92c] joining_slot_or_answer_count = 1     # here the count of command 52 answers, the new host counting as 1 ; 0x446eef
                    call through u32[0x574924] NetNewMasterSetup() ; 0x446ef9
                    SendNewGameMasterAnnouncement 0x446d05()     # sends command 51, the new host's announcement ; 0x446eff
                    NetworkSendQueueWaitUntilEmpty 0x446aaa() ; 0x446f04
                    call through u32[0x574968] ForceDisconnect(0) ; 0x446f09-0x446f0b
                    u32[0x47fab8] = u32[0x4dd920] ; 0x446f11-0x446f16
                    u32[0x4dd934] network_sync_answers = 0 ; 0x446f1b-0x446f1d
                    u32 wait_start = timeGetTime 0x465b81() ; 0x446f22-0x446f29
                    while answers_needed > i32[0x4dd92c] (signed) and u32[0x4dd918] quit_flag == 0 and u32[0x47fab0] != -1     # tested at the top ; 0x446f98-0x446fb0
                    {
                        if timeGetTime 0x465b81() - wait_start > 10000 (unsigned)     # more than 10 seconds ; 0x446f2b-0x446f37
                        {
                            if MessageBoxShow 0x45a5fc(u32[0x4a1a20] network_error_title_text, u32[0x4a1a24] slaves_not_responding_text, 0x18, 0, 0x481b0c) == 1     # Yes/No question; 1 = Yes ; 0x446f39-0x446f54
                            {
                                NetworkPlayEndForLastHuman 0x446d6c() ; 0x446f56
                                u32[0x5748d4] = 0 ; 0x446f5b-0x446f5d
                                u32[0x47fa90] = u32[0x47fa90] & 0xfffffffd     # clears bit value 2 ; 0x446f62
                                ptr arrow_cursor = LoadCursorA 0x465947(0, 0x7f00)     # 0x7f00 the arrow cursor ; 0x446f69-0x446f70
                                SetCursor 0x465a67(arrow_cursor) ; 0x446f75-0x446f76
                                return     # through the frame lines at the end ; 0x446f7b
                            }
                            wait_start = timeGetTime 0x465b81()     # No: wait another 10 seconds ; 0x446f80-0x446f85
                        }
                        WaitLoopMessagePump 0x4411b8() ; 0x446f87
                        u32[0x480120] = 0 ; 0x446f8c-0x446f8e
                        NetworkCapsuleQueueApplyNext 0x446b9e() ; 0x446f93
                    }
                    SendNewGameMasterReady 0x446cdc()     # sends command 3: the new host is ready ; 0x446fb6
                    NetworkSendQueueWaitUntilEmpty 0x446aaa() ; 0x446fbb
                    EndTurnOfAllComputerColonies 0x441d70()     # ends every computer colony's turn; then on to the end part below ; 0x446fc0-0x446fc5
                }
                else
                {
                    u32 wait_start = timeGetTime 0x465b81() ; 0x446fca-0x446fd1
                    while u32[0x48012c] == 0 and u32[0x47fab0] != -1 and u32[0x4dd918] == 0     # tested at the top; waits for command 51 ; 0x447040-0x447059
                    {
                        if timeGetTime 0x465b81() - wait_start > 10000 (unsigned) ; 0x446fd3-0x446fdf
                        {
                            if MessageBoxShow 0x45a5fc(u32[0x4a1a20], u32[0x4a1a28] master_not_responding_text, 0x18, 0, 0x481b0c) == 1 ; 0x446fe1-0x446ffc
                            {
                                NetworkPlayEndForLastHuman 0x446d6c() ; 0x446ffe
                                u32[0x5748d4] = 0 ; 0x447003-0x447005
                                u32[0x47fa90] = u32[0x47fa90] & 0xfffffffd ; 0x44700a
                                ptr arrow_cursor = LoadCursorA 0x465947(0, 0x7f00) ; 0x447011-0x447018
                                SetCursor 0x465a67(arrow_cursor) ; 0x44701d-0x44701e
                                return ; 0x447023
                            }
                            wait_start = timeGetTime 0x465b81() ; 0x447028-0x44702d
                        }
                        WaitLoopMessagePump 0x4411b8() ; 0x44702f
                        u32[0x480120] = 0 ; 0x447034-0x447036
                        NetworkCapsuleQueueApplyNext 0x446b9e() ; 0x44703b
                    }
                    if call through u32[0x574928] NetSwitchMasters(new_host) != 0 ; 0x44705f-0x447068
                    {
                        u32[0x47fab8] = new_host ; 0x44706a
                        SendCommand 0x446945(u32[0x4dd920], 0x34, 0, 0, 0)     # sends command 52, the answer ; 0x447070-0x44707e
                        NetworkSendQueueWaitUntilEmpty 0x446aaa() ; 0x447083-0x447088
                        while u32[0x480130] new_game_master_ready_received == 0     # tested at the top; waits for command 3 with no time limit and no other way out; then on to the end part below ; 0x44709b-0x4470a4
                        {
                            WaitLoopMessagePump 0x4411b8() ; 0x44708a
                            u32[0x480120] = 0 ; 0x44708f-0x447091
                            NetworkCapsuleQueueApplyNext 0x446b9e() ; 0x447096
                        }
                    }
                    else
                    {
                        u32[0x47fab8] = u32[0x4dd920]     # cannot reach the new host: the local player becomes host ; 0x4470a6-0x4470ab
                        u32[0x47fab0] = -1     # no network connection ; 0x4470b0
                        u32[0x4dd928] network_game = 0 ; 0x4470ba-0x4470bc
                        DebugLogMessageWrite 0x430287(0x4805f9)     # writes "Unable to connect to the new game master." to DEBUG.TXT; then on to the end part below ; 0x4470c1-0x4470cb
                    }
                }
            }
        }
        else
        {
            if u32[0x4dd920] == u32[0x47fab8]     # the local player is the host ; 0x4470cd-0x4470d8
            {
                u32[0x4dd92c] = u32[0x4dd92c] - 1     # here the next free slot for a joining player ; 0x4470da
            }
        }
        if leaving_player == u32[0x4dd920] ; 0x4470e0-0x4470e6
        {
            u32[0x47fab0] = -1 ; 0x4470e8
            u32[0x4dd928] = 0 ; 0x4470f2-0x4470f4
            call through u32[0x5748e4] NetShutdown() ; 0x4470f9
        }
        u32[0x48012c] = 0 ; 0x4470ff-0x447101
        u32[0x480130] = 0 ; 0x447106-0x447108
    }
    u32[0x47fa90] = u32[0x47fa90] & 0xfffffffd     # clears bit value 2 ; 0x44710d
    u32[0x5748d4] = 0 ; 0x447114-0x447116
}
ptr arrow_cursor = LoadCursorA 0x465947(0, 0x7f00) ; 0x44711b-0x447122
SetCursor 0x465a67(arrow_cursor) ; 0x447127-0x447128
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x44712d-0x447131
```
