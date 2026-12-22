# 0x4411b8 WaitLoopMessagePump
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4411b8 |
| Name | WaitLoopMessagePump |
| Range | 0x4411b8-0x4412dd 293 sha256:b70de954cf80e765daa4f70486ec4a3488b718d2d7c0347c7c9db0d23d11898f |
| System | 13 |
| File | 13_interface/0x4411b8_WaitLoopMessagePump.md |
| Status | written |
| Build order | 2 |
| Tracker | 1388 |
| Rules | UI U3.2; UI U3 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the message was a quit message, else 0 |
| Reads | 0x47fa8c:u32 wait-for-key flag; 0x47816c:u32 balloon open flag; 0x4bf6f0:i32 pointer x where the balloon opened; 0x4bf6f4:i32 pointer y where the balloon opened; 0x4dd908:u32 waiting box handle (dialog 10400, modeless; 0 when none is open); 0x47fc8c:ptr Ctl3dColorChange address (0x4409d5 when CTL3D32.DLL is not loaded); 0x4dd8c4:u32 main window; 0x4dd8c0:u32 key table handle |
| Writes | 0x4dd91c:u32 exit flag (1 on a quit message); 0x4dd918:u32 quit flag (1 on a quit message); 0x47fa8c:u32 wait-for-key flag (0 when the movie or still is closed) |
| Random | none |
| Calls | 0x465aa3; 0x45417a MovieAndAdvisorClipWindowsClose; 0x42621e BalloonHelpClose; 0x465983; 0x465a9d; indirect@0x4412a3; 0x465a3d; 0x465a6d; 0x4659bf |
| Called by | 0x4357dc CombatReportCommand; 0x4362ca AllPlayersOrdersGive; 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x43ca91 StillPictureShowUntilTimeOrKey; 0x43cc73 WaitingForGameDialogShowUntilGameStarts; 0x4423ce NetworkSynchronizationWaitLoop; 0x446945 SendCommand; 0x4469f6 SendCommandWithText; 0x446aaa NetworkSendQueueWaitUntilEmpty; 0x446dd6 NetworkSessionDropPlayer; 0x454402 MoviePopUpClipPlayAndWait; 0x45bc7c RaceChoiceApply |
| Data | menus_keys.json#message_pump |
| Tests |  |

## What it does

Handles at most one waiting Windows message for the game's waiting loops. A quit message sets the exit and quit flags; a key or left-button press closes a movie or still that allows it, and a button or a pointer move closes an open balloon; the message then goes to the open waiting box, key table 400 or its window.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx ; 0x4411b8-0x4411be
u32 quit_seen = 0 ; 0x4411bf
# message_record is the 28-byte MSG local at [ebp - 0x24]: + 0 window, + 4 message number, then the parameters, the time and the pointer place
if PeekMessageA 0x465aa3(address of message_record, 0, 0, 0, 1) != 0     # any window, any message; 1 = take it off the queue; with no message waiting the routine returns 0 ; 0x4411c1-0x4411d4
    if u32[message_record + 4] == 0x12     # WM_QUIT ; 0x4411da-0x4411de
        u32[0x4dd91c] exit_flag = 1 ; 0x4411e0
        u32[0x4dd918] quit_flag = 1 ; 0x4411ea
        quit_seen = 1     # the message then goes through the steps below like any other ; 0x4411f4-0x4411f9
    else if u32[0x47fa8c] wait_for_key_flag != 0     # a movie or still that a key or click may close is showing ; 0x4411fb-0x441202
        if u32[message_record + 4] == 0x100 or u32[message_record + 4] == 0x201     # WM_KEYDOWN, WM_LBUTTONDOWN ; 0x441204-0x441214
            MovieAndAdvisorClipWindowsClose 0x45417a() ; 0x441216
            u32[0x47fa8c] wait_for_key_flag = 0     # the message is not used up: it goes on below ; 0x44121b-0x44121d
        end
    end
    if u32[0x47816c] balloon_open_flag != 0 ; 0x441222-0x441229
        if u32[message_record + 4] is 0x201, 0x202, 0x204 or 0x205     # left button down, left button up, right button down, right button up; tested in this order ; 0x44122b-0x44124d
            BalloonHelpClose 0x42621e() ; 0x44124f
        end
        if u32[message_record + 4] == 0x200     # WM_MOUSEMOVE ; 0x441254-0x44125b
            GetCursorPos 0x465983(address of pointer_place)     # the 8-byte local at [ebp - 8]: + 0 x, + 4 y ; 0x44125d-0x441261
            if i32[pointer_place + 0] != i32[0x4bf6f0] balloon_pointer_x or i32[pointer_place + 4] != i32[0x4bf6f4] balloon_pointer_y     # moved from where the balloon opened ; 0x441266-0x44127a
                BalloonHelpClose 0x42621e() ; 0x44127c
            end
        end
    end
    if u32[0x4dd908] modeless_box != 0 ; 0x441281-0x441288
        if IsDialogMessageA 0x465a9d(u32[0x4dd908], address of message_record) != 0, return quit_seen     # the box took the message: jumps to 0x4412d6 ; 0x44128a-0x44129b
    end
    if u32[message_record + 4] == 0x15     # WM_SYSCOLORCHANGE ; 0x44129d-0x4412a1
        call through u32[0x47fc8c]()     # Ctl3dColorChange, or LibraryStubReturnOne 0x4409d5 when CTL3D32.DLL is not loaded; the message is not dispatched ; 0x4412a3-0x4412a9
    else if TranslateAcceleratorA 0x465a3d(u32[0x4dd8c4] main_window, u32[0x4dd8c0] key_table, address of message_record) == 0     # not a key of table 400; such a key is sent to the main window as its command and goes no further ; 0x4412ab-0x4412c2
        TranslateMessage 0x465a6d(address of message_record) ; 0x4412c4-0x4412c8
        DispatchMessageA 0x4659bf(address of message_record) ; 0x4412cd-0x4412d1
    end
end
return quit_seen ; 0x4412d6
frame pop ebx; mov esp, ebp; pop ebp; ret ; 0x4412d8-0x4412dc
```
