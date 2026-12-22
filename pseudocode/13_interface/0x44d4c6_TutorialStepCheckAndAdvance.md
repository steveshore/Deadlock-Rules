# 0x44d4c6 TutorialStepCheckAndAdvance
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d4c6 |
| Name | TutorialStepCheckAndAdvance |
| Range | 0x44d4c6-0x44dc76 1968 sha256:789d342a96c6d7eed4f412ac71631aa475b00596b7b2bd7adf7ea22d0bd02ec3 |
| System | 13 |
| File | 13_interface/0x44d4c6_TutorialStepCheckAndAdvance.md |
| Status | written |
| Build order | 7 |
| Tracker | 1711 |
| Rules | F37.12 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x499c20:u32 tutorial runs; 0x499c28:u32 tutorial message box open; 0x499c24:i32 tutorial ticks since the last message; 0x499c2c:u32 last tutorial message record; 0x499c34:u32 current tutorial step; 0x499c3c-0x499e44:u16 times shown of each tutorial step-table record (52 records of 10 bytes, +0 of the current step's record); 0x4ed500:i32 turn number (cases for turns 0 to 3 only); 0x47fa9c:u32 view (0 world, 1 settlement); 0x499c38:u32 dialog open for the tutorial (1 Select Building, 2 Building Production, 4 Unit Orders, 5 research dialog); 0x499c30:u32 tutorial step action done |
| Writes | 0x499c24:i32 tutorial ticks since the last message (+1 on every call that gets past the two flag tests); 0x499c34:u32 current tutorial step (the next step: 11, 13, 14, 15, 17, 19, 20, 21, 23, 24, 26, 27, 28, 30, 31, 32, 33, 34, 36, 37, 38, 39, 43, 44, 48, 49; also 24 before the messages of step 25); 0x499c30:u32 tutorial step action done (0 after most steps; not cleared by steps 8, 15, 23, 30, 40, 43 and 48) |
| Random | none |
| Calls | 0x44d44d TutorialMessageShow; 0x454219 MovieWindowIsOpen; 0x44c7a0 ToolbarButtonsEnableOnlyByIdentifier; 0x436018 BuildingChosenPointerPictureAttach; 0x44d0f5 TutorialEnd |
| Called by | 0x444445 GameTimerStep |
| Data | none |
| Tests |  |

## What it does

The tutorial's step machine (F37.12): in the tutorial with no Oolan's Advice box open it counts a tick and, after 300 ticks with no new box, shows the last message again; otherwise, unless the current step's own record was already shown, it checks the current step's condition for this turn (turns 0 to 3 only), shows the step's step-table records through TutorialMessageShow 0x44d44d, leaves one toolbar button enabled (0x44c7a0), and sets the next step, stopping at once when a message returns 0 because End Tutorial was pressed. Step 14 puts the Farm and step 37 the University on the pointer (0x436018), and step 49 ends the tutorial (0x44d0f5) after records 49 to 51.

## How it is used

Called with no condition by the game step 0x444445 (0x444476), which runs on the main window's 66-millisecond timer (WM_TIMER, 0x445297) and on the map-area window's 66-millisecond timer (0x4257c9 at 0x4257cc), after the video tick, the sound tick and the network service, and skips everything while it is already running (guard 0x5728c0); the step machine also runs while a modal dialog is open, which is how steps 13, 18, 26, 33, 36 and 48 see their dialog's mark. It makes no draw of its own; the Oolan's Advice box it opens through 0x44d44d plays the step table's clip directly (0x44d2cf passes the clip record to 0x454851, no pick draw), and the advisor box's idle clip picks while the box is open draw on timer ticks, not in this routine's calls (spec .276379).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44d4c6-0x44d4c7
if u32[0x499c20] tutorial_runs == 0, go to done                  ; 0x44d4c9-0x44d4d0
if u32[0x499c28] tutorial_message_box_open != 0, go to done      ; 0x44d4d6-0x44d4dd
u32[0x499c24] ticks_since_last_message = u32[0x499c24] + 1       ; 0x44d4e3
if i32[0x499c24] ticks_since_last_message >= 300 (signed)     # 300 timer ticks since the last box closed ; 0x44d4e9-0x44d4f3
{
    TutorialMessageShow 0x44d44d(u32[0x499c2c] last_tutorial_message_record)     # the last message again; no step is checked on this tick ; 0x44d4f5-0x44d4fb
    frame pop ebp; ret                                           ; 0x44d500-0x44d501
}
u32 current_step = u32[0x499c34] current_tutorial_step           ; 0x44d502
if u16[0x499c3c + (current_step + current_step * 4) * 2] times_shown != 0, go to done     # the current step's own record (10 bytes each) was already shown: wait ; 0x44d507-0x44d513
i32 turn = i32[0x4ed500] turn_number                             ; 0x44d519
# turn - 1 is computed once (0x44d51e), tested by its borrow and zero flags, then counted down
if turn == 0     # turn - 1 borrows (unsigned below) only for turn 0 ; 0x44d51e-0x44d521
{
    u32 step = u32[0x499c34] current_tutorial_step               ; 0x44d535
    # steps 5 to 7 are set by game setup (0x44179b, 0x4417af, 0x4417c7); this routine shows their record and does not move the step
    if step == 5                                                 ; 0x44d53a-0x44d53d
        TutorialMessageShow 0x44d44d(5)     # record 5: string 5001 choose a race ; 0x44d54a-0x44d54c
        frame pop ebp; ret                                       ; 0x44d551-0x44d552
    end
    if step == 6                                                 ; 0x44d53f-0x44d540
        TutorialMessageShow 0x44d44d(6)     # record 6: string 5002 the planet ; 0x44d553-0x44d555
        frame pop ebp; ret                                       ; 0x44d55a-0x44d55b
    end
    if step == 7                                                 ; 0x44d542-0x44d543
        TutorialMessageShow 0x44d44d(7)     # record 7: string 5003 terrain types ; 0x44d55c-0x44d55e
        frame pop ebp; ret                                       ; 0x44d563-0x44d564
    end
    go to done     # any other step on turn 0                    ; 0x44d545
}
if turn == 1                                                     ; 0x44d523
{
    u32 step = u32[0x499c34] current_tutorial_step               ; 0x44d565
    if step - 8 > 15 (unsigned), go to done     # steps 8 to 23 only; step - 8 wraps below 8 ; 0x44d56a-0x44d570
    switch on step through jump table 0x44d57d, indexed by step - 8     # cases from d.sh func ; 0x44d576
    # table 0x44d57d, 64 bytes (jump)
    # steps 9, 10, 12, 16, 17 and 22 go to done; step 17 is moved to 18 by the City Center double-click (0x434116)
        case 8: if MovieWindowIsOpen 0x454219() != 0, go to done     # waits while a movie plays ; 0x44d5bd-0x44d5c4
            if TutorialMessageShow 0x44d44d(8) == 0, go to done     # record 8: string 5004 how to win; 0 when the tutorial was ended in the box ; 0x44d5ca-0x44d5d3
            if TutorialMessageShow 0x44d44d(9) == 0, go to done     # record 9: string 5005 toolbar, satellite view, morale ; 0x44d5d9-0x44d5e2
            if TutorialMessageShow 0x44d44d(10) == 0, go to done     # record 10: string 5006 zoom in ; 0x44d5e8-0x44d5f1
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(11)     # Zoom In to Settlement left enabled ; 0x44d5f7-0x44d5f9
            u32[0x499c34] current_tutorial_step = 11     # the action-done flag is left as it is ; 0x44d5fe
            frame pop ebp; ret                                   ; 0x44d608-0x44d609
        case 11: if u32[0x47fa9c] view != 1, go to done     # waits for the settlement view ; 0x44d60a-0x44d611
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44d617-0x44d61c
            if TutorialMessageShow 0x44d44d(11) == 0, go to done     # record 11: string 5007 settlement view ; 0x44d621-0x44d62a
            if TutorialMessageShow 0x44d44d(12) == 0, go to done     # record 12: string 5008 Start Construction ; 0x44d630-0x44d639
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(12)     # Start Construction left enabled ; 0x44d63f-0x44d641
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d646-0x44d648
            u32[0x499c34] current_tutorial_step = 13             ; 0x44d64d
            frame pop ebp; ret                                   ; 0x44d657-0x44d658
        case 13: if u32[0x499c38] dialog_open_for_the_tutorial != 1, go to done     # waits for Select Building open ; 0x44d659-0x44d660
            if TutorialMessageShow 0x44d44d(13) == 0, go to done     # record 13: string 5009 pick the Farm ; 0x44d666-0x44d66f
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d675-0x44d677
            u32[0x499c34] current_tutorial_step = 14             ; 0x44d67c
            frame pop ebp; ret                                   ; 0x44d686-0x44d687
        case 14: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for the Farm chosen ; 0x44d688-0x44d68f
            if TutorialMessageShow 0x44d44d(14) == 0, go to done     # record 14: string 5010 place the Farm ; 0x44d695-0x44d69e
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44d6a4-0x44d6a9
            BuildingChosenPointerPictureAttach 0x436018(4)     # the Farm on the pointer ; 0x44d6ae-0x44d6b0
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d6b5-0x44d6b7
            u32[0x499c34] current_tutorial_step = 15             ; 0x44d6bc
            frame pop ebp; ret                                   ; 0x44d6c6-0x44d6c7
        case 15: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for a building placed ; 0x44d6c8-0x44d6cf
            if TutorialMessageShow 0x44d44d(15) == 0, go to done     # record 15: string 5011 City Centers ; 0x44d6d5-0x44d6de
            if TutorialMessageShow 0x44d44d(16) == 0, go to done     # record 16: string 5012 Colonizers ; 0x44d6e4-0x44d6ed
            if TutorialMessageShow 0x44d44d(17) == 0, go to done     # record 17: string 5013 double-click the City Center ; 0x44d6f3-0x44d6fc
            u32[0x499c34] current_tutorial_step = 17     # the action-done flag is left as it is ; 0x44d702
            frame pop ebp; ret                                   ; 0x44d70c-0x44d70d
        case 18: if u32[0x499c38] dialog_open_for_the_tutorial != 2, go to done     # waits for the building's orders box (Building Production) open ; 0x44d70e-0x44d715
            if TutorialMessageShow 0x44d44d(18) == 0, go to done     # record 18: string 5014 Add Unit ; 0x44d71b-0x44d724
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d72a-0x44d72c
            u32[0x499c34] current_tutorial_step = 19             ; 0x44d731
            frame pop ebp; ret                                   ; 0x44d73b-0x44d73c
        case 19: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for a unit picked ; 0x44d73d-0x44d744
            if TutorialMessageShow 0x44d44d(19) == 0, go to done     # record 19: string 5015 Build Units bar to 100% ; 0x44d74a-0x44d753
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d759-0x44d75b
            u32[0x499c34] current_tutorial_step = 20             ; 0x44d760
            frame pop ebp; ret                                   ; 0x44d76a-0x44d76b
        case 20: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for OK with the Colonizer queued at 100 ; 0x44d76c-0x44d773
            if TutorialMessageShow 0x44d44d(20) == 0, go to done     # record 20: string 5016 drag colonists to the Farm ; 0x44d779-0x44d782
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d788-0x44d78a
            u32[0x499c34] current_tutorial_step = 21             ; 0x44d78f
            frame pop ebp; ret                                   ; 0x44d799-0x44d79a
        case 21: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for colonists dragged onto the Farm ; 0x44d79b-0x44d7a2
            if TutorialMessageShow 0x44d44d(21) == 0, go to done     # record 21: clip only ; 0x44d7a8-0x44d7b1
            if TutorialMessageShow 0x44d44d(22) == 0, go to done     # record 22: string 5017 Zoom Out ; 0x44d7b7-0x44d7c0
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(22)     # Zoom Out to World View left enabled ; 0x44d7c6-0x44d7c8
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d7cd-0x44d7cf
            u32[0x499c34] current_tutorial_step = 23             ; 0x44d7d4
            frame pop ebp; ret                                   ; 0x44d7de-0x44d7df
        case 23: if u32[0x47fa9c] view != 0, go to done     # waits for the world view ; 0x44d7e0-0x44d7e7
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(23)     # End Turn left enabled, before the message ; 0x44d7ed-0x44d7ef
            if TutorialMessageShow 0x44d44d(23) == 0, go to done     # record 23: string 5018 End Turn ; 0x44d7f4-0x44d7fd
            u32[0x499c34] current_tutorial_step = 24     # no case handles 24; turn 2 sets 25 ; 0x44d803
            frame pop ebp; ret                                   ; 0x44d80d-0x44d80e
    end
}
if turn == 2     # turn - 1 counted down once more ; 0x44d525-0x44d526
{
    u32 step = u32[0x499c34] current_tutorial_step               ; 0x44d80f
    if step - 25 > 13 (unsigned), go to done     # steps 25 to 38 only ; 0x44d814-0x44d81a
    switch on step through jump table 0x44d827, indexed by step - 25     # cases from d.sh func ; 0x44d820
    # table 0x44d827, 56 bytes (jump)
    # steps 29 and 35 go to done
        case 25: if MovieWindowIsOpen 0x454219() != 0, go to done     # waits while a movie plays ; 0x44d85f-0x44d866
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44d86c-0x44d871
            u32[0x499c34] current_tutorial_step = 24     # set before the messages ; 0x44d876
            if TutorialMessageShow 0x44d44d(24) == 0, go to done     # record 24: string 5019 the advisor ; 0x44d880-0x44d889
            if TutorialMessageShow 0x44d44d(25) == 0, go to done     # record 25: string 5020 unit orders ; 0x44d88f-0x44d898
            u32[0x499c34] current_tutorial_step = 26             ; 0x44d89e
            frame pop ebp; ret                                   ; 0x44d8a8-0x44d8a9
        case 26: if u32[0x499c38] dialog_open_for_the_tutorial != 4, go to done     # waits for the Unit Orders box opened ; 0x44d8aa-0x44d8b1
            if TutorialMessageShow 0x44d44d(26) == 0, go to done     # record 26: string 5021 choose Build Settlement ; 0x44d8b7-0x44d8c0
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d8c6-0x44d8c8
            u32[0x499c34] current_tutorial_step = 27             ; 0x44d8cd
            frame pop ebp; ret                                   ; 0x44d8d7-0x44d8d8
        case 27: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for Build Settlement chosen ; 0x44d8d9-0x44d8e0
            if TutorialMessageShow 0x44d44d(27) == 0, go to done     # record 27: string 5022 drag the Colonizer ; 0x44d8e6-0x44d8ef
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d8f5-0x44d8f7
            u32[0x499c34] current_tutorial_step = 28             ; 0x44d8fc
            frame pop ebp; ret                                   ; 0x44d906-0x44d907
        case 28: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for a unit dropped on a territory the colony does not own ; 0x44d908-0x44d90f
            if TutorialMessageShow 0x44d44d(28) == 0, go to done     # record 28: clip only ; 0x44d915-0x44d91e
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(11)     # Zoom In to Settlement left enabled, between the two messages ; 0x44d924-0x44d926
            if TutorialMessageShow 0x44d44d(29) == 0, go to done     # record 29: string 5023 zoom in ; 0x44d92b-0x44d934
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d93a-0x44d93c
            u32[0x499c34] current_tutorial_step = 30             ; 0x44d941
            frame pop ebp; ret                                   ; 0x44d94b-0x44d94c
        case 30: if u32[0x47fa9c] view != 1, go to done     # waits for the settlement view ; 0x44d94d-0x44d954
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(30)     # View Territory Morale left enabled, before the message ; 0x44d95a-0x44d95c
            if TutorialMessageShow 0x44d44d(30) == 0, go to done     # record 30: string 5024 press Morale ; 0x44d961-0x44d96a
            u32[0x499c34] current_tutorial_step = 31     # the action-done flag is left as it is ; 0x44d970
            frame pop ebp; ret                                   ; 0x44d97a-0x44d97b
        case 31: if u32[0x499c30] tutorial_step_action_done != 0     # Morale opened; when not, on to step 32's test ; 0x44d97c-0x44d983
            {
                ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44d985-0x44d98a
                if TutorialMessageShow 0x44d44d(31) == 0, go to done     # record 31: string 5025 what changes morale ; 0x44d98f-0x44d998
                u32[0x499c30] tutorial_step_action_done = 0      ; 0x44d99e-0x44d9a0
                u32[0x499c34] current_tutorial_step = 32         ; 0x44d9a5
            }
            # no return: step 31 runs on into step 32's test, which then always fails (the flag was just cleared, or was never set)
        case 32: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for Morale closed ; 0x44d9af-0x44d9b6
            if TutorialMessageShow 0x44d44d(32) == 0, go to done     # record 32: string 5026 double-click the Farm ; 0x44d9bc-0x44d9c5
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d9cb-0x44d9cd
            u32[0x499c34] current_tutorial_step = 33             ; 0x44d9d2
            frame pop ebp; ret                                   ; 0x44d9dc-0x44d9dd
        case 33: if u32[0x499c38] dialog_open_for_the_tutorial != 2, go to done     # waits for the Farm's orders box (Building Production) open ; 0x44d9de-0x44d9e5
            if TutorialMessageShow 0x44d44d(33) == 0, go to done     # record 33: string 5027 food bar to 100% ; 0x44d9eb-0x44d9f4
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44d9fa-0x44d9fc
            u32[0x499c34] current_tutorial_step = 34             ; 0x44da01
            frame pop ebp; ret                                   ; 0x44da0b-0x44da0c
        case 34: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for OK with the food bar at 100 ; 0x44da0d-0x44da14
            if TutorialMessageShow 0x44d44d(34) == 0, go to done     # record 34: string 5028 the stockpile ; 0x44da1a-0x44da23
            if TutorialMessageShow 0x44d44d(35) == 0, go to done     # record 35: string 5029 Start Construction ; 0x44da29-0x44da32
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(12)     # Start Construction left enabled ; 0x44da38-0x44da3a
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44da3f-0x44da41
            u32[0x499c34] current_tutorial_step = 36             ; 0x44da46
            frame pop ebp; ret                                   ; 0x44da50-0x44da51
        case 36: if u32[0x499c38] dialog_open_for_the_tutorial != 1, go to done     # waits for Select Building open ; 0x44da52-0x44da59
            if TutorialMessageShow 0x44d44d(36) == 0, go to done     # record 36: string 5030 pick the University ; 0x44da5f-0x44da68
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44da6e-0x44da70
            u32[0x499c34] current_tutorial_step = 37             ; 0x44da75
            frame pop ebp; ret                                   ; 0x44da7f-0x44da80
        case 37: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for the University chosen ; 0x44da81-0x44da88
            if TutorialMessageShow 0x44d44d(37) == 0, go to done     # record 37: string 5031 place it ; 0x44da8e-0x44da97
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44da9d-0x44daa2
            BuildingChosenPointerPictureAttach 0x436018(17)     # the University on the pointer ; 0x44daa7-0x44daa9
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44daae-0x44dab0
            u32[0x499c34] current_tutorial_step = 38             ; 0x44dab5
            frame pop ebp; ret                                   ; 0x44dabf-0x44dac0
        case 38: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for a building placed ; 0x44dac1-0x44dac8
            if TutorialMessageShow 0x44d44d(38) == 0, go to done     # record 38: clip only ; 0x44dace-0x44dad7
            if TutorialMessageShow 0x44d44d(39) == 0, go to done     # record 39: string 5032 End Turn ; 0x44dadd-0x44dae6
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(23)     # End Turn left enabled ; 0x44daec-0x44daee
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44daf3-0x44daf5
            u32[0x499c34] current_tutorial_step = 39     # no case handles 39; turn 3 sets 40 ; 0x44dafa
            frame pop ebp; ret                                   ; 0x44db04-0x44db05
    end
}
if turn == 3     # turn - 1 counted down twice more ; 0x44d52c-0x44d52d
{
    u32 step = u32[0x499c34] current_tutorial_step               ; 0x44db06
    if step - 40 > 9 (unsigned), go to done     # steps 40 to 49 only ; 0x44db0b-0x44db11
    switch on step through jump table 0x44db1e, indexed by step - 40     # cases from d.sh func ; 0x44db17
    # table 0x44db1e, 40 bytes (jump)
    # steps 41, 42, 45, 46 and 47 go to done
        case 40: ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no movie test: runs on the first tick of turn 3 with no box open ; 0x44db46-0x44db4b
            if TutorialMessageShow 0x44d44d(40) == 0, go to done     # record 40: string 5033 messages to rivals ; 0x44db50-0x44db59
            if TutorialMessageShow 0x44d44d(41) == 0, go to done     # record 41: string 5034 the new territory ; 0x44db5f-0x44db68
            if TutorialMessageShow 0x44d44d(42) == 0, go to done     # record 42: string 5017 Zoom Out ; 0x44db6e-0x44db77
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(22)     # Zoom Out to World View left enabled ; 0x44db7d-0x44db7f
            u32[0x499c34] current_tutorial_step = 43     # the action-done flag is left as it is ; 0x44db84
            frame pop ebp; ret                                   ; 0x44db8e-0x44db8f
        case 43: if u32[0x47fa9c] view != 0, go to done     # waits for the world view ; 0x44db90-0x44db97
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44db9d-0x44dba2
            if TutorialMessageShow 0x44d44d(43) == 0, go to done     # record 43: string 5035 drag a colonist into the new territory ; 0x44dba7-0x44dbb0
            u32[0x499c34] current_tutorial_step = 44     # the action-done flag is left as it is ; 0x44dbb6
            frame pop ebp; ret                                   ; 0x44dbc0-0x44dbc1
        case 44: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for colonists moved between territories ; 0x44dbc2-0x44dbc9
            if TutorialMessageShow 0x44d44d(44) == 0, go to done     # record 44: clip only ; 0x44dbcf-0x44dbd8
            if TutorialMessageShow 0x44d44d(45) == 0, go to done     # record 45: string 5036 moving resources ; 0x44dbde-0x44dbe7
            if TutorialMessageShow 0x44d44d(47) == 0, go to done     # record 47: string 5038 Research; record 46 is skipped ; 0x44dbed-0x44dbf6
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(47)     # Research Report left enabled ; 0x44dbf8-0x44dbfa
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44dbff-0x44dc01
            u32[0x499c34] current_tutorial_step = 48             ; 0x44dc06
            frame pop ebp; ret                                   ; 0x44dc10-0x44dc11
        case 48: if u32[0x499c38] dialog_open_for_the_tutorial != 5, go to done     # waits for the research dialog open ; 0x44dc12-0x44dc19
            if TutorialMessageShow 0x44d44d(48) == 0, go to done     # record 48: string 5039 choose a technology ; 0x44dc1b-0x44dc24
            ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no button enabled ; 0x44dc26-0x44dc2b
            u32[0x499c34] current_tutorial_step = 49     # the action-done flag is left as it is ; 0x44dc30
            frame pop ebp; ret                                   ; 0x44dc3a-0x44dc3b
        case 49: if u32[0x499c30] tutorial_step_action_done == 0, go to done     # waits for a technology chosen ; 0x44dc3c-0x44dc43
            if TutorialMessageShow 0x44d44d(49) == 0, go to done     # record 49: string 5040 build a factory ; 0x44dc45-0x44dc4e
            if TutorialMessageShow 0x44d44d(50) == 0, go to done     # record 50: string 5041 goodbye ; 0x44dc50-0x44dc59
            if TutorialMessageShow 0x44d44d(51) == 0, go to done     # record 51: clip only ; 0x44dc5b-0x44dc64
            u32[0x499c30] tutorial_step_action_done = 0          ; 0x44dc66-0x44dc68
            TutorialEnd 0x44d0f5()     # the tutorial ends; the game goes on as a normal game ; 0x44dc6d
            frame pop ebp; ret                                   ; 0x44dc72-0x44dc73
    end
}
frame pop ebp; ret     # turn 4 and later: no step runs          ; 0x44d533-0x44d534
done: frame pop ebp; ret                                         ; 0x44dc74-0x44dc75
```
