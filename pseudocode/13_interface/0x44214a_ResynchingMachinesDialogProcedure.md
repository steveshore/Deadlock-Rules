# 0x44214a ResynchingMachinesDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44214a |
| Name | ResynchingMachinesDialogProcedure |
| Range | 0x44214a-0x44235d 531 sha256:034bbdc74e4fe9c20849807993055dd9e7d7f7ba1d07fdf547700c8f393210d3 |
| System | 13 |
| File | 13_interface/0x44214a_ResynchingMachinesDialogProcedure.md |
| Status | written |
| Build order | 23 |
| Tracker | 1405 |
| Rules | UI U6.5 + F23.2; F37.4; T7 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Re-synching Machines box, template 10400, modeless); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id, passed whole to EndDialog; WM_TIMER: the timer id; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 0 for WM_INITDIALOG; 1 for WM_ERASEBKGND, WM_DRAWITEM, WM_DESTROY and every command except a Quit Game that keeps the box, which returns 0; the brush from 0x43b177 for WM_CTLCOLORSTATIC; for WM_TIMER under Mplayer with timer id 2 the result of 0x410d28 (1 when the count reached 0, else 0); 0 for every other message |
| Reads | 0x479338:u32 version limits routine (0x42fdf4 in the full version); 0x47fa78:ptr local player record; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a16b4:ptr text "Quit Game"; 0x4a16b8:ptr text "Re-synching Machines" (box title); 0x4a16bc:ptr text "All the computers are being synchronized. ..." (text 8); 0x4a16c0:ptr text "Synchronization may take a long time. ..." (Advice text); 0x4a1708:ptr text "Exit Game" (message box title); 0x4a170c:ptr text "Are you sure you want to exit Deadlock?"; 0x4b4cac:u32 MPLAYER mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x4dd920:u32 local player; 0x481afc:address frame record 2 of sprite group 014 (list 0x481adc), the box's picture (address passed on); 0x481b1c:address picture record, frame 4 of table 0x481adc, of the Exit Game box (address passed on); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | 0x4dd918:u32 quit flag (set to 1 on Quit Game); local player record+0x1:u8 player type (set to 0, none, on Quit Game) |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x465aaf; 0x465a55; 0x4412dd DialogDefaultButtonSet; 0x410e1a ResynchingMachinesDialogMplayerTimerStart; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x465ab5; 0x43846e SavedGameFileWrite; 0x45a5fc MessageBoxShow; 0x446dd6 NetworkSessionDropPlayer; 0x4659a7; 0x410e7f ResynchingMachinesDialogMplayerTimerStop; 0x410d28 ResynchingMachinesDialogMplayerTimerTick |
| Called by | ptr in 0x44236c; export @SyncTurnDialog$qpvuiuil |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Dialog procedure of the Re-synching Machines box (template 10400, modeless; exported as SyncTurnDialog; UI .102667): WM_INITDIALOG removes OK and Shut Down, renames Cancel Quit Game, sets the title and text 8, makes Advice the default button, starts the Mplayer hooks (0x410e1a) under Mplayer and places the box; WM_ERASEBKGND, WM_CTLCOLORSTATIC and WM_DRAWITEM paint it (picture 0x481afc). Quit Game asks first (in the full version outside Mplayer the Save Game prompt 10500, where Cancel or a failed save keeps the box and Yes saves; otherwise the Exit Game box, where 2 (No) keeps it), then the local player leaves the session (0x446dd6(local, 1)), the quit flag is set, the local player's type is set to 0 and EndDialog hides the box; Advice shows an Oolan's Advice box; under Mplayer every command and WM_DESTROY stop the timer (0x410e7f) and WM_TIMER 2 counts down (0x410d28).

## How it is used

Made by ResynchingMachinesDialogOpenAfterDelay 0x44236c (CreateDialogParamA at 0x4423a2) when a wait of NetworkSynchronizationWaitLoop 0x4423ce passes 750 milliseconds, and destroyed by ResynchingMachinesDialogClose 0x4423ae after the synchronization (0x4424e5, 0x44252a, 0x410565); its messages arrive through the wait's message pump 0x4411b8, and the quit flag set by Quit Game ends that wait. Draw order: it draws nothing itself; NetworkSessionDropPlayer 0x446dd6 sends its commands through 0x446945, which pumps and applies received commands (the only path below it that can draw) only for a computer player, never for the local player here; the save 0x43846e, the message boxes 0x45a5fc and the Mplayer hooks draw nothing; while the modal save prompt and message boxes run, the main window's timer step GameTimerStep 0x444445 may run as in 0x4423ce's waits, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check from turn 20).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44214a-0x44214e
ptr dialog = argument 1     # the Re-synching Machines box (template 10400, modeless, made by 0x44236c) ; 0x44214f
u32 message = argument 2                                         ; 0x442152
# the message is matched by compares and subtractions: 0x110, 2, 0x14, 0x2b, 0x111, 0x113, 0x138
if message > 0x110 (signed), go to above_init_dialog            ; 0x442155-0x44215a
if message == 0x110, go to init_dialog     # WM_INITDIALOG      ; 0x44215c
if message - 2 == 0, go to timer_stop     # 2 WM_DESTROY        ; 0x44215e-0x442161
if message - 2 - 0x12 == 0, go to erase_background     # 0x14 WM_ERASEBKGND ; 0x442167-0x44216a
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x442170-0x442173
go to not_handled                                                ; 0x442179
above_init_dialog: if message - 0x111 == 0, go to command     # WM_COMMAND ; 0x44217e-0x442183
if message - 0x111 - 2 == 0, go to timer     # 0x113 WM_TIMER  ; 0x442189-0x44218c
if message - 0x113 - 0x25 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x442192-0x442195
go to not_handled                                                ; 0x44219b

# WM_INITDIALOG: remove OK and Shut Down, set the texts, make Advice the default button, place the box
init_dialog: DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # OK ; 0x4421a0-0x4421a9
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # the Shut Down check box ; 0x4421ae-0x4421b7
SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), u32[0x4a16b4] text_quit_game)     # Cancel reads "Quit Game" ; 0x4421bc-0x4421cb
SetWindowTextA 0x465aaf(dialog, u32[0x4a16b8] text_resynching_machines)     # title "Re-synching Machines" ; 0x4421d0-0x4421d7
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a16bc] text_all_computers_synchronized)     # text 8: "All the computers are being synchronized. ..." ; 0x4421dc-0x4421e5
DialogDefaultButtonSet 0x4412dd(dialog, 9)     # Advice        ; 0x4421ea-0x4421ed
if u32[0x4b4cac] mplayer_mode != 0                               ; 0x4421f2-0x4421f9
    ResynchingMachinesDialogMplayerTimerStart 0x410e1a(dialog)     # no system menu, 1-second timer 2, Quit Game disabled while it runs ; 0x4421fb-0x4421fc
end
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x442201-0x442202
return 0     # the focus is not set by the system             ; 0x442207-0x442209

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(dialog)         ; 0x44220e-0x44220f
return 1                                                         ; 0x442214-0x442219

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x44221e-0x44222f

# WM_DRAWITEM: draw the picture of owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT)
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481afc picture_record)     # frame record 2 of sprite group 014; argument 4 is read again for each field ; 0x442234-0x442245
return 1                                                         ; 0x44224a-0x44224f

# WM_COMMAND: the control id is the low 16 bits of argument 3 (wParam)
command: u16 control = u16 argument 3                            ; 0x442254
if trunc16(control - 2) == 0, go to quit_game     # 2: Cancel, renamed Quit Game ; 0x442258-0x44225c
if trunc16(control - 2 - 7) == 0, go to advice     # 9: Advice ; 0x44225e-0x442262
go to timer_stop     # any other command                        ; 0x442268

# Quit Game: ask first, then leave the network game
quit_game: if u32[0x4b4cac] mplayer_mode != 0, go to exit_game_question ; 0x44226d-0x442274
if u32[0x479338] version_limits_routine != 0x42fdf4, go to exit_game_question     # 0x42fdf4: the full version's routine ; 0x442276-0x442281
i32 answer = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x2904, u32[0x4dd8c4] main_window, 0x45a4ed SaveGamePromptDialogProcedure, 0)     # Save Game prompt 10500, modal: Yes 1, No 7, Cancel 2 ; 0x442283-0x4422a0
if answer == 2, go to keep_box     # Cancel                      ; 0x4422a2-0x4422a5
if answer - 1 != 0, go to leave_game     # No, or any other result (-1 when the prompt cannot be made): leave without saving ; 0x4422a7-0x4422a8
if SavedGameFileWrite 0x43846e(0, 1) != 0, go to leave_game     # Yes: save (the name is asked; a failure asks to try again) ; 0x4422aa-0x4422b5
keep_box: return 0     # the box stays open and the wait goes on ; 0x4422b7-0x4422b9
exit_game_question: i32 reply = MessageBoxShow 0x45a5fc(u32[0x4a1708] text_exit_game, u32[0x4a170c] text_are_you_sure_exit, 0x18, 0, 0x481b1c picture_record)     # title "Exit Game", text "Are you sure you want to exit Deadlock?", two buttons, no help ; 0x4422be-0x4422d3
if reply != 2, go to leave_game                                  ; 0x4422d8-0x4422db
return 0     # 2 (No): the box stays open                       ; 0x4422dd-0x4422df
leave_game: NetworkSessionDropPlayer 0x446dd6(u32[0x4dd920] local_player, 1)     # the local player leaves the session, command 13 sent first ; 0x4422e1-0x4422e9
u32[0x4dd918] quit_flag = 1     # also ends the wait of 0x4423ce ; 0x4422ee
ptr local_player_record = u32[0x47fa78]                          ; 0x4422f8
u8[local_player_record + 1] player_type = 0     # none (0x446dd6 has already set it) ; 0x4422fd
EndDialog 0x4659a7(dialog, argument 3)     # the whole wParam; on this modeless box it only hides it, 0x4423ae destroys it ; 0x442301-0x442305
go to timer_stop                                                 ; 0x44230a

# Advice
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054] text_oolans_advice, u32[0x4a16c0] text_synchronization_may_take_long, 4, 0, 0x481afc picture_record)     # one button, no help ; 0x44230c-0x442321

# every command and WM_DESTROY: stop the Mplayer timer
timer_stop: if u32[0x4b4cac] mplayer_mode != 0                   ; 0x442326-0x44232d
    ResynchingMachinesDialogMplayerTimerStop 0x410e7f(dialog)     # kills timer 2; its handle 0x4700fc is left set ; 0x44232f-0x442330
end
return 1                                                         ; 0x442335-0x44233a

# WM_TIMER: under Mplayer, timer 2 counts down
timer: if u32[0x4b4cac] mplayer_mode == 0, go to not_handled     ; 0x44233c-0x442343
if argument 3 != 2, go to not_handled     # argument 3: the timer id ; 0x442345-0x442349
return ResynchingMachinesDialogMplayerTimerTick 0x410d28(dialog, 1)     # 1 when the count reached 0, else 0 ; 0x44234b-0x442353
not_handled: return 0                                            ; 0x442355
frame pop esi; pop ebx; pop ebp; ret 0x10                        ; 0x442357-0x44235a
```
