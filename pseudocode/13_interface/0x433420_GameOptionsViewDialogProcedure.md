# 0x433420 GameOptionsViewDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433420 |
| Name | GameOptionsViewDialogProcedure |
| Range | 0x433420-0x4335d1 433 sha256:a2ffd3e2223f87c52cecc33920c85b5216df1bd6890d757981e48a88a364d554 |
| System | 13 |
| File | 13_interface/0x433420_GameOptionsViewDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1088 |
| Rules | F37.11; UI U6 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of dialog 18000 Game Options, the view); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id, the whole value is passed to EndDialog; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_ERASEBKGND and WM_DRAWITEM; the brush from 0x43b177 for WM_CTLCOLORSTATIC and from 0x43b1b7 for WM_CTLCOLORBTN; 0 for WM_INITDIALOG (no focus is set), WM_COMMAND and every other message |
| Reads | 0x47fb80:u32 Last Player timer on; 0x47fb84:i32 Last Player seconds; 0x47fb78:u32 Auto End timer on; 0x47fb7c:i32 Auto End seconds; 0x4a1600:ptr text "%d seconds."; 0x4a119c:ptr Off and On texts (2 pointers: 0 OFF, 1 ON; entry 0 also used alone for a timer that is off); 0x47fb50:u32 Random Events option (0 or 1); 0x47fb54:u32 Fast Production option (0 or 1); 0x47fb58:u32 computer skill level (0 Hog Tied to 5 Custom); 0x4a1148:ptr computer skill names (6 pointers, Hog Tied to Custom); 0x47fb88:u32 racial abilities option (0 to 9); 0x4a1410:ptr Racial Abilities names (10 pointers, Standard abilities to All use Uva Mosk); 0x57e870:i32 City Center victory target; 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b6c:address picture record drawn in owner-drawn control 7 (frame 9 of group 014, Oolan; the address is used as a number); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | none |
| Random | none |
| Calls | 0x461e8c; 0x4333d7 ComputerPlayersCount; 0x4333a0 HumanPlayersCount; 0x465a55; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x4659a7 |
| Called by | ptr in 0x4335d1; export @ViewSettingsDialog$qpvuiuil |
| Data | dialogs.json; strings.json; sprite_groups.json |
| Tests |  |

## What it does

The dialog procedure of dialog 18000 Game Options, the read-only view of Reports: View Game Options (F37.11): on WM_INITDIALOG it writes the City Center victory target, the Racial Abilities choice, the human and computer player counts, the computer skill name, Fast Production and Random Events (ON or OFF), and the Last Player and Auto End timers ("N seconds." or OFF) into text 8, one per line in the order of the labels, and places the dialog a third down the screen; it tiles the background and labels, draws the Oolan picture in control 7, and ends the dialog with the command id (whole wParam) for OK (1) or the close box and Esc (2).

## How it is used

Run only by GameOptionsViewDialogOpen 0x4335d1 (command 813) through DialogBoxParamA; the computer players are counted before the human players.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffdc0     # 0x240 bytes of locals: values_text (512 bytes at ebp - 0x200), last_player_text (32 bytes at ebp - 0x220), auto_end_text (32 bytes at ebp - 0x240) ; 0x433420-0x433423
u32 message = argument 2                                         ; 0x433429
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                 ; 0x43342c-0x433431
if message == 0x111, go to command     # WM_COMMAND              ; 0x433433
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x433439-0x43343c
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x433442-0x433445
if message - 0x14 - 0x17 - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x43344b-0x433450
go to not_handled                                                ; 0x433452
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x433457-0x43345c
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x433462-0x433465
go to not_handled                                                ; 0x43346b

# WM_INITDIALOG: write the game's settings into text 8, one value per line, then place the dialog
init_dialog: if u32[0x47fb80] last_player_timer_on != 0         ; 0x433470-0x433477
{
    call 0x461e8c(address of last_player_text, u32[0x4a1600] "%d seconds.", u32[0x47fb84] last_player_seconds)     # C runtime sprintf; the caller removes the 12 bytes ; 0x433479-0x433494
}
else
{
    call 0x461e8c(address of last_player_text, u32[0x4a119c] "OFF")     # C runtime sprintf with the text as its format; the caller removes the 8 bytes ; 0x433496-0x4334a8
}
if u32[0x47fb78] auto_end_timer_on != 0                          ; 0x4334ab-0x4334b2
{
    call 0x461e8c(address of auto_end_text, u32[0x4a1600] "%d seconds.", u32[0x47fb7c] auto_end_seconds)     # C runtime sprintf ; 0x4334b4-0x4334cf
}
else
{
    call 0x461e8c(address of auto_end_text, u32[0x4a119c] "OFF")     # C runtime sprintf ; 0x4334d1-0x4334e3
}
# the arguments of the last sprintf are pushed last to first, so the two counts are made in this order: computer players, then human players
i32 computer_players = ComputerPlayersCount 0x4333d7()     # colonies of type 3 and up ; 0x433518
i32 human_players = HumanPlayersCount 0x4333a0()     # colonies of type 1 and 2 ; 0x43351e
call 0x461e8c(address of values_text, 0x47a750 "%d\n\n%s\n%d\n%d\n%s\n\n%s\n%s\n%s\n%s\n", u32[0x57e870] city_center_victory_target, u32[0x4a1410 + u32[0x47fb88] racial_abilities_option * 4] racial_abilities_name, human_players, computer_players, u32[0x4a1148 + u32[0x47fb58] computer_skill_level * 4] computer_skill_name, u32[0x4a119c + u32[0x47fb54] fast_production_option * 4] off_on_text, u32[0x4a119c + u32[0x47fb50] random_events_option * 4] off_on_text, address of last_player_text, address of auto_end_text)     # C runtime sprintf; the caller removes the 44 bytes ; 0x4334e6-0x433511, 0x43351d, 0x433523-0x433547
SetDlgItemTextA 0x465a55(argument 1 dialog, 8 (text 8, the values), address of values_text) ; 0x43354a-0x433556
DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # centered across, a third down the screen ; 0x43355b-0x43355e
go to not_handled     # returns 0: no focus is set               ; 0x433563

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x433565-0x433568
return 1                                                         ; 0x43356d-0x433572

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x433574-0x433580
return brush                                                     ; 0x433585

# WM_CTLCOLORBTN: the brush of check and radio boxes (ids above 9; none in this dialog), else 0
button_color: i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x433587-0x43358d
return button_brush                                              ; 0x433592

# WM_DRAWITEM: draw the Oolan picture in owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT; the control id is not tested)
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b6c picture_record)     # argument 4 is read again for each field ; 0x433594-0x4335a5
return 1                                                         ; 0x4335aa-0x4335af

# WM_COMMAND: OK (1) or the close box and Esc (2) end the dialog
command: u16 control = u16 argument 3     # low 16 bits of wParam: the control id ; 0x4335b1
if trunc16(control - 1) < 2 (unsigned)     # control 1 or 2; the - 1 works on all 32 bits, the - 2 and its borrow on the low 16 ; 0x4335b5-0x4335bc
{
    EndDialog 0x4659a7(argument 1 dialog, argument 3)     # the whole 32-bit wParam (notification code 0 in the high 16 bits for a button), so 1 or 2 ; 0x4335be-0x4335c4
}
not_handled: return 0                                            ; 0x4335c9
frame mov esp, ebp; pop ebp; ret 0x10                            ; 0x4335cb-0x4335ce
```
