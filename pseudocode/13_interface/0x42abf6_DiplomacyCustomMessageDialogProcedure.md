# 0x42abf6 DiplomacyCustomMessageDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42abf6 |
| Name | DiplomacyCustomMessageDialogProcedure |
| Range | 0x42abf6-0x42ad8b 405 sha256:972b06c05f790f76ea1a5e8a9d80f565d23a7cc52cee7e3169d9fa0cd98b119d |
| System | 13 |
| File | 13_interface/0x42abf6_DiplomacyCustomMessageDialogProcedure.md |
| Status | written |
| Build order | 8 |
| Tracker | 953 |
| Rules | Diplomacy; Assets: Videos |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of dialog 10200 used as the custom message box); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (lParam: WM_INITDIALOG: pointer to the caller's 12-byte record, +0 clip file name (not read), +4 message text, +8 sender's race 0 to 6; WM_CTLCOLORSTATIC: the static control's window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and every WM_COMMAND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | record+0x4:ptr message text; record+0x8:u32 sender's race (0 to 6); 0x4a1770:ptr text 'Message from the %s'; 0x4a1068-0x4a1084:ptr race name texts, one per race; 0x4a1058:ptr text 'OK'; 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x465a61; 0x465a91; 0x465953; 0x46592f; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x465a55; 0x461e8c; 0x465aaf; 0x4659c5; 0x4412dd DialogDefaultButtonSet; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x4659a7 |
| Called by | ptr in 0x42ad8b; ptr in 0x42aefc; export @ChatDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10200; strings.json#tables.string_pointers; audio_video.json#tables.clip_picks; audio_video.json#tables.video_clips |
| Tests |  |

## What it does

Dialog procedure of the diplomacy custom message box (template 10200, exported as ChatDialog): at opening it plays a random situation 39 (Custom) clip of the sender's race in the advisor box (0x42a970, 0x454851), puts the message text in text 8, titles the box 'Message from the <race>', removes Continue (1) and Repeat (10), relabels button 2 'OK' and makes it the default, and places the box; ids 1 and 2 (OK, Esc, the close box) end it with the whole wParam; it also tiles the background and the label colors.

## How it is used

Passed to DialogBoxParamA (template 10200) by DiplomacyTextMessageShow 0x42aefc, for custom chat texts and computer diplomatic notices, and by VideoDiplomacyClipShow 0x42ad8b, for a diplomacy clip whose pop-up did not open (its text is then the clip's transcript); both callers ignore the result. Draw order: one draw of the first generator per opening, through 0x42a970 (its 0x42a9e8) at 0x42acbe, always made (variant -1, and situation 39 has clips for every race); 0x454851 draws nothing in this call; under 0x42aefc it comes after that caller's own 0x42a970 draw (0x42af42).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x118; push ebx; push esi; push edi ; 0x42abf6-0x42ac01
# locals: box (local_0x118 left, local_0x114 top, local_0x110 right, local_0x10c bottom: the advisor box rectangle); title (local_0x108, a 256-byte text buffer); picture_x (local_0x4); picture_y (local_0x8)
ptr dialog = argument 1     # window of dialog 10200 used as the diplomacy message box ; 0x42ac02
u32 message = argument 2                                         ; 0x42ac05
# the message is matched by subtractions: 0x14, then 0xfc more (0x110), 1 more (0x111), 0x27 more (0x138)
if message == 0x14, go to erase_background     # WM_ERASEBKGND   ; 0x42ac08-0x42ac0b
if message == 0x110, go to init_dialog     # WM_INITDIALOG       ; 0x42ac11-0x42ac16
if message == 0x111, go to command     # WM_COMMAND              ; 0x42ac18-0x42ac19
if message == 0x138, go to static_color     # WM_CTLCOLORSTATIC  ; 0x42ac1f-0x42ac22
go to not_handled                                                ; 0x42ac28

# WM_INITDIALOG: argument 4 points to the caller's 12-byte record: + 0 a clip file name (not read here), + 4 the message text, + 8 the sender's race
init_dialog: ptr record = argument 4                             ; 0x42ac2d
GetWindowRect 0x465a91(GetDlgItem 0x465a61(dialog, 0x63), address of box)     # control 99, the advisor box frame, in screen coordinates ; 0x42ac30-0x42ac40
MapWindowPoints 0x465953(0, dialog, address of box, 2)     # screen to the dialog's client coordinates ; 0x42ac45-0x42ac51
i32 box_width = box.right - box.left                             ; 0x42ac56-0x42ac5c
i32 box_height = box.bottom - box.top                            ; 0x42ac62-0x42ac68
i32 half = box_width - 148                                       ; 0x42ac6e
half = half / 2     # signed; sar, then the dropped bit added back to a negative result: rounds toward zero ; 0x42ac73-0x42ac77
i32 picture_x = half + box.left     # a 148-pixel picture centered across the box ; 0x42ac7a-0x42ac80
i32 picture_y = box.top + 4                                          ; 0x42ac83-0x42ac8c
MoveWindow 0x46592f(GetDlgItem 0x465a61(dialog, 5), picture_x, picture_y + 152, 148, box_height - 164, 1)     # text box 5 under the picture, repainted; 0x454851 below moves it again to the same place ; 0x42ac8f-0x42acb2
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(u32[record + 8] race, 39, -1)     # a random clip of situation 39 (Custom) of the sender's race: one draw of the first generator ; 0x42acb7-0x42acbe
AdvisorClipPlayInDialog 0x454851(dialog, u32[record + 8] race, clip)     # the clip's transcript into text box 5 and the clip played in the advisor box ; 0x42acc3-0x42acc8
SetDlgItemTextA 0x465a55(dialog, 8, u32[record + 4] message_text)     # text 8, the message ; 0x42accd-0x42acd3
i32 race = u32[record + 8]                                       ; 0x42acd8
call 0x461e8c(address of title, u32[0x4a1770] "Message from the %s", u32[0x4a1068 + race * 4] race_name)     # C runtime sprintf; cdecl, the caller removes the 3 arguments ; 0x42acdb-0x42acf4
SetWindowTextA 0x465aaf(dialog, address of title)     # the box's title ; 0x42acf7-0x42acff
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # removes Continue ; 0x42ad04-0x42ad0d
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # removes Repeat ; 0x42ad12-0x42ad1b
SetDlgItemTextA 0x465a55(dialog, 2, u32[0x4a1058] "OK")     # End Tutorial becomes OK ; 0x42ad20-0x42ad29
DialogDefaultButtonSet 0x4412dd(dialog, 2)                       ; 0x42ad2e-0x42ad31
DialogPlaceCenteredUpperThird 0x441339(dialog)     # centered across, a third of the way down the screen ; 0x42ad36-0x42ad37
return 1     # jumps to the frame exit                           ; 0x42ad3c-0x42ad41

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(dialog)         ; 0x42ad43-0x42ad44
return 1     # jumps to the frame exit                           ; 0x42ad49-0x42ad4e

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x42ad50-0x42ad5c
return brush     # jumps to the frame exit                       ; 0x42ad61

# WM_COMMAND: ids 1 and 2 end the dialog with the whole wParam
command: u16 control = trunc16(argument 3)     # the low 16 bits: the control id; the notification code is not looked at ; 0x42ad63
if trunc16(control - 1) < 2 (unsigned)     # ids 1 and 2 (2 is OK, also Esc and the close box); 0 and every other id do nothing ; 0x42ad67-0x42ad6e
{
    EndDialog 0x4659a7(dialog, argument 3)                       ; 0x42ad70-0x42ad74
}
return 1     # for every command; jumps to the frame exit        ; 0x42ad79-0x42ad7e
not_handled: return 0                                            ; 0x42ad80
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x42ad82-0x42ad88
```
