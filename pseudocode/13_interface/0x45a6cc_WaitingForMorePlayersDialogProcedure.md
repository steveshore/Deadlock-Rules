# 0x45a6cc WaitingForMorePlayersDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a6cc |
| Name | WaitingForMorePlayersDialogProcedure |
| Range | 0x45a6cc-0x45aa34 872 sha256:a0f3f77a304c5ce31a3a2b720d0b3269bf78a6c5b535a5df6bd8d89317869bc4 |
| System | 13 |
| File | 13_interface/0x45a6cc_WaitingForMorePlayersDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1968 |
| Rules | F29.3; UI U6.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Waiting for More Players box, template 10400); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_TIMER: the timer id, 1 or 2; WM_COMMAND: the command id in the low 16 bits, and the whole value is the EndDialog result for OK and Cancel); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x14 the control's window, + 0x18 its device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; under MPLAYER the result of 0x410e99 (1 or 0) for WM_TIMER of timer 2; 0 for everything else (the dialog manager's default handling) |
| Reads | 0x47fab0:u32 connection kind (0 LAN; not 0 a modem or serial link, and 2 under MPLAYER); 0x47fb48:i32 player count; 0x4b4cac:u32 MPLAYER mode; 0x4dd92c:i32 joined count (next free slot for a joining player); 0x4dd8e0:u32 background tile bitmap; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1350:ptr text "Waiting for More Players"; 0x4a1354:ptr text "Deadlock is waiting for %d players.\n\nOnly you have joined so far."; 0x4a1358:ptr text "Waiting for %d players.\n\nIncluding you, the game now has %d players."; 0x4a135c:ptr text of the Advice box (the game master controls how many players may join); 0x4a1360:ptr text "Waiting for Connect"; 0x4a1364:ptr text "Connected, Waiting for Players"; 0x4a1368:ptr text "Modem Error"; 0x4a136c:ptr text "Dialing"; 0x574944:ptr DLNET ComPeekConnect; 0x574930:ptr DLNET ComService; 0x5748fc:ptr DLNET NetBroadcastPending; 0x5748ec:ptr DLNET NetSendGameInfo; 0x574970:ptr DLNET NetGetNumPlayers; 0x481afc frame record 2 of sprite group 014 (list 0x481adc), the box's picture (address passed on); 0x481b0c frame record 3 of sprite group 014, the Advice box's picture (address passed on); draw-item record + 0x14 (u32 control window), + 0x18 (u32 device context) |
| Writes | 0x4dd92c:i32 joined count (set to 1 on opening); the 256-byte local text of text 8 (ebp-0x100) |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x465aaf; 0x461e8c; 0x465a55; 0x410fb2 WaitingForMorePlayersDialogMplayerTimerStart; 0x465a37; 0x4659a7; 0x441339 DialogPlaceCenteredUpperThird; 0x411033 WaitingForMorePlayersDialogMplayerTimerStop; 0x465941; 0x410e99 WaitingForMorePlayersDialogMplayerTimerTick; indirect@0x45a811; indirect@0x45a81a; indirect@0x45a820; indirect@0x45a834; indirect@0x45a83c; indirect@0x45a84b; indirect@0x45a85f; indirect@0x45a87d; indirect@0x45a8da; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; indirect@0x45a9cc; 0x465a97; 0x45a5fc MessageBoxShow |
| Called by | ptr in 0x43d9b2; export @MasterWaitDialog$qpvuiuil |
| Data | dialogs.json; strings.json |
| Tests |  |

## What it does

Dialog procedure of the game master's modal Waiting for More Players box (10400, UI U6.5 .168068): on opening it sets the joined count 0x4dd92c to 1, removes Shut Down, sets the title and text 8, starts the Mplayer hooks (0x410fb2) and a 500-millisecond timer 1, and centers the box. Each tick of timer 1 services the DLNET link, sends the game information again when no broadcast is pending (not under MPLAYER; on a modem or serial link only once connected), rewrites text 8 once more than one player has joined, and closes the box with 1 when the joined count reaches the player count (under MPLAYER: equals NetGetNumPlayers); OK closes with 1, Cancel with 2 (MPLAYER also posts WM_QUIT), Advice... opens a message box, and the DLNET status commands 20, 22 and 23 retitle it (23 also sends the game information).

## How it is used

Run with DialogBoxParamA at 0x43dcc3 by SetupStateTwelveHostNetworkGame 0x43d9b2 (address taken at 0x43dcad), after NetMasterGame opens the session and the Initializing Network box is destroyed; the result 1 starts the game after sending the setup (SendGameSetup 0x4466d8), 2 quits (MPLAYER or TEN) or returns to Multi-Player Setup. Under MPLAYER timer 2 is handed to WaitingForMorePlayersDialogMplayerTimerTick 0x410e99 and closing stops it (0x411033). Exported as @MasterWaitDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx       ; 0x45a6cc-0x45a6d5
ptr dialog = argument 1     # the Waiting for More Players box (template 10400) ; 0x45a6d6
u32 message = argument 2     # Windows message number         ; 0x45a6d9
# local_0x100 is the 256-byte text buffer for text 8
if message > 0x110 (signed)                                  ; 0x45a6dc-0x45a6e1
    if message == 0x111, go to command     # WM_COMMAND (message - 0x111) ; 0x45a705-0x45a70a
    if message == 0x113, go to timer     # WM_TIMER (message - 0x111 - 2) ; 0x45a710-0x45a713
    if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x113 - 0x25) ; 0x45a719-0x45a71c
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x45a927-0x45a938
    end
    return 0     # any other message above 0x110; jumps to the shared exit ; 0x45a722
else if message == 0x110     # WM_INITDIALOG                 ; 0x45a6e3
    u32[0x4dd92c] = 1     # 0x4dd92c joined count (next free slot for a joining player): only the game master so far ; 0x45a727
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0xa))     # removes Shut Down (id 10) ; 0x45a731-0x45a73a
    if u32[0x47fab0] != 0     # 0x47fab0 connection kind: not LAN (a modem or serial link, and 2 under MPLAYER, set at 0x410b3b) ; 0x45a73f-0x45a746
        SetWindowTextA 0x465aaf(dialog, u32[0x4a1360])     # title "Waiting for Connect"; then jumps past the else ; 0x45a748-0x45a754
    else
        SetWindowTextA 0x465aaf(dialog, u32[0x4a1350])     # title "Waiting for More Players" ; 0x45a756-0x45a75d
    end
    call 0x461e8c(address of local_0x100, u32[0x4a1354], u32[0x47fb48])     # C runtime sprintf: "Deadlock is waiting for %d players.\n\nOnly you have joined so far." with 0x47fb48 player count; cdecl, caller removes 12 bytes ; 0x45a762-0x45a77a
    SetDlgItemTextA 0x465a55(dialog, 8, address of local_0x100)     # text 8 ; 0x45a77d-0x45a787
    if u32[0x4b4cac] != 0     # 0x4b4cac MPLAYER mode        ; 0x45a78c-0x45a793
        WaitingForMorePlayersDialogMplayerTimerStart 0x410fb2(dialog)     # Mplayer: timer 2, Quit Game, its own first text 8 ; 0x45a795-0x45a796
    end
    if SetTimer 0x465a37(dialog, 1, 0x1f4, 0) == 0     # timer 1, every 500 milliseconds ; 0x45a79b-0x45a7ac
        EndDialog 0x4659a7(dialog, 2)     # the box closes with 2 (Cancel); the steps below still run ; 0x45a7ae-0x45a7b1
    end
    DialogPlaceCenteredUpperThird 0x441339(dialog)           ; 0x45a7b6-0x45a7b7
    return 1     # jumps to the frame exit                   ; 0x45a7bc-0x45a7c1
else if message == 2     # WM_DESTROY (message - 2)          ; 0x45a6e5-0x45a6e8
    if u32[0x4b4cac] != 0     # MPLAYER mode                 ; 0x45a7c6-0x45a7cd
        WaitingForMorePlayersDialogMplayerTimerStop 0x411033(dialog)     # stops timer 2 ; 0x45a7cf-0x45a7d0
    end
    KillTimer 0x465941(dialog, 1)                            ; 0x45a7d5-0x45a7d8
    return 0     # jumps to the shared exit                  ; 0x45a7dd
else if message == 0x14     # WM_ERASEBKGND (message - 2 - 0x12) ; 0x45a6ee-0x45a6f1
    DialogBackgroundErase 0x43b1e0(dialog)                   ; 0x45a917-0x45a918
    return 1     # jumps to the frame exit                   ; 0x45a91d-0x45a922
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any owner-drawn control, no control id test ; 0x45a6f7-0x45a6fa
    # argument 4 is the draw-item record: + 0x14 the control's window, + 0x18 its device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481afc)     # frame record 2 of sprite group 014 (list 0x481adc) ; 0x45a93d-0x45a94e
    return 1     # jumps to the frame exit                   ; 0x45a953-0x45a958
end
return 0     # any other message; jumps to the shared exit   ; 0x45a700

timer: if u32[0x4b4cac] != 0 and argument 3 == 2     # MPLAYER mode and timer 2 (the whole wParam) ; 0x45a7e2-0x45a7ef
    return WaitingForMorePlayersDialogMplayerTimerTick 0x410e99(dialog, 1)     # returns its result (1 when the count ran out, else 0); jumps to the frame exit ; 0x45a7f1-0x45a7f9
end
# timer 1 (or any other timer id): poll the network
if u32[0x4b4cac] == 0 and u32[0x47fab0] != 0     # not MPLAYER, and a modem or serial link ; 0x45a7fe-0x45a80e
    if call through u32[0x574944](dialog) == 1     # 0x574944 DLNET ComPeekConnect: 1 once the link is connected; any other value skips both the service and the send ; 0x45a810-0x45a818
        call through u32[0x574930]()     # 0x574930 DLNET ComService: services the link ; 0x45a81a
        if call through u32[0x5748fc]() == 0     # 0x5748fc DLNET NetBroadcastPending: no broadcast waiting ; 0x45a820-0x45a828
            call through u32[0x5748ec](0, u32[0x47fb48], 1)     # 0x5748ec DLNET NetSendGameInfo: sends the game information again, with the player count; then jumps to the joined test ; 0x45a82a-0x45a83a
        end
    end
else
    call through u32[0x574930]()     # ComService: services the link (LAN, or any link under MPLAYER) ; 0x45a83c
    if u32[0x4b4cac] == 0     # not MPLAYER                  ; 0x45a842-0x45a849
        if call through u32[0x5748fc]() == 0     # NetBroadcastPending: no broadcast waiting ; 0x45a84b-0x45a853
            call through u32[0x5748ec](0, u32[0x47fb48], 1)     # NetSendGameInfo: sends the game information again ; 0x45a855-0x45a85f
        end
    end
end
if u32[0x4dd92c] > 1 (signed)     # more than the game master has joined ; 0x45a865-0x45a86c
    if u32[0x4b4cac] != 0     # MPLAYER mode                 ; 0x45a86e-0x45a875
        u32 joined_count = u32[0x4dd92c]     # sprintf's last argument, read before NetGetNumPlayers is called ; 0x45a877
        i32 still_to_join = call through u32[0x574970]() - u32[0x4dd92c]     # 0x574970 NetGetNumPlayers, less the joined count read again after the call ; 0x45a87d-0x45a883
        call 0x461e8c(address of local_0x100, u32[0x4a1358], still_to_join, joined_count)     # sprintf: "Waiting for %d players.\n\nIncluding you, the game now has %d players."; caller removes 16 bytes; then jumps past the else ; 0x45a889-0x45a89f
    else
        call 0x461e8c(address of local_0x100, u32[0x4a1358], u32[0x47fb48], u32[0x4dd92c])     # sprintf, the same text with the player count (not the number still to join) and the joined count ; 0x45a8a1-0x45a8bf
    end
    SetDlgItemTextA 0x465a55(dialog, 8, address of local_0x100)     # text 8, set again on every tick ; 0x45a8c2-0x45a8cc
end
if u32[0x4b4cac] != 0     # MPLAYER mode                     ; 0x45a8d1-0x45a8d8
    if call through u32[0x574970]() == u32[0x4dd92c]     # NetGetNumPlayers equals the joined count ; 0x45a8da-0x45a8e6
        EndDialog 0x4659a7(dialog, 1)     # closes with 1: start the game ; 0x45a8ec-0x45a8ef
    end
    return 0     # jumps to the shared exit                  ; 0x45a8f4
end
if u32[0x4dd92c] >= u32[0x47fb48] (signed)     # as many joined as the player count ; 0x45a8f9-0x45a904
    EndDialog 0x4659a7(dialog, 1)     # closes with 1: start the game ; 0x45a90a-0x45a90d
end
return 0     # jumps to the shared exit                      ; 0x45a912

command: u32 command_id = zx16(u16 argument 3)     # the command id, the low 16 bits of the wParam ; 0x45a95d
if command_id > 0x17 (unsigned), return 0     # jumps to the shared exit ; 0x45a961-0x45a964
switch on command_id     # byte index table 0x45a977 (24 entries) into jump table 0x45a98f (7 targets); ids 0, 3 to 8, 10 to 19 and 21 go to the shared exit (return 0) ; 0x45a96a-0x45a970
# table 0x45a977, 24 bytes (index)
# table 0x45a98f, 28 bytes (jump)
case 1: EndDialog 0x4659a7(dialog, argument 3)     # OK: the whole wParam is the result (1 for a button click, whose notification code in the upper 16 bits is 0) ; 0x45a9ab-0x45a9af
    return 0     # jumps to the shared exit                  ; 0x45a9b4
case 23: SetWindowTextA 0x465aaf(dialog, u32[0x4a1364])     # DLNET status: title "Connected, Waiting for Players" ; 0x45a9b6-0x45a9bd
    call through u32[0x5748ec](0, u32[0x47fb48], 1)     # NetSendGameInfo: sends the game information, with the player count ; 0x45a9c2-0x45a9cc
    return 0     # jumps to the shared exit                  ; 0x45a9d2
case 22: SetWindowTextA 0x465aaf(dialog, u32[0x4a1368])     # DLNET status: title "Modem Error" ; 0x45a9d4-0x45a9db
    return 0     # jumps to the shared exit                  ; 0x45a9e0
case 20: SetWindowTextA 0x465aaf(dialog, u32[0x4a136c])     # DLNET status: title "Dialing" ; 0x45a9e2-0x45a9e9
    return 0     # jumps to the shared exit                  ; 0x45a9ee
case 2: if u32[0x4b4cac] != 0     # Cancel (Quit Game under MPLAYER); MPLAYER mode ; 0x45a9f0-0x45a9f7
        PostMessageA 0x465a97(0, 0x12, 0, 0)     # WM_QUIT to the thread's own queue (window 0) ; 0x45a9f9-0x45aa01
    end
    EndDialog 0x4659a7(dialog, argument 3)     # the whole wParam is the result (2 for a button click) ; 0x45aa06-0x45aa0a
    return 0     # jumps to the shared exit                  ; 0x45aa0f
case 9: MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a135c], 4, 0, 0x481b0c)     # Advice...: title "Oolan's Advice", the game master text, buttons 4 (OK), no help, picture frame record 3 of group 014; runs on into the shared exit ; 0x45aa11-0x45aa26
end
return 0     # shared exit                                   ; 0x45aa2b
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10               ; 0x45aa2d-0x45aa31
```
