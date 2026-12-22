# 0x45d02e SendMessageDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d02e |
| Name | SendMessageDialogCommand |
| Range | 0x45d02e-0x45d1d0 418 sha256:ba52c22f7624d990846cd77a8fd4d29cb30ba16509ae0956cffb36132be5cb4b |
| System | 13 |
| File | 13_interface/0x45d02e_SendMessageDialogCommand.md |
| Status | written |
| Build order | 23 |
| Tracker | 2019 |
| Rules | F37.9 + F37.7 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window handle of the Send Message dialog 13600); command_word:u32@[ebp+0xc] (wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits, not tested) |
| Returns | none (eax holds what the last call left; the procedure 0x45d1d0 returns 1) |
| Reads | 0x47fa78:ptr local player record; 0x47fb74:u32 Send Message recipients mask (bit n = player n); 0x4af3a8:i32 Send Message type shown (0 to 3 Random Insult, Threat, Brag, Complaint; 4 Custom); 0x4dd920:u32 local player; 0x57f5b8:u32 recipient slot table read by control id 15 to 21, that is 0x57f5f4-0x57f610 (7 player numbers, one per box 15 to 21; slot 6, box 21 View Sent Messages, the local player); 0x4a1908: Send Message custom text buffer (its address is passed to 0x42b204); the edit control 8's text (GetDlgItemTextA) |
| Writes | 0x47fb74:u32 Send Message recipients mask (a box toggles its player's bit; Select All sets every bit but the local player's; Clear clears every bit but the local player's); local player record + 0x38 (u8 Send Message recipients, the low byte of the mask) and + 0x39 (u8 Send Message type, the low byte of 0x4af3a8), on Send; 0x4a1908-0x4a1958: Send Message custom text buffer (80 bytes; the edit's text, at most 79 characters and the ending zero, through GetDlgItemTextA, on Send with Custom) |
| Random | none |
| Calls | 0x465971; 0x42b204 DiplomacyMessageQueueAdd; 0x4659a7; 0x42aa11 VideoDiplomacyClipPickLeastPlayed; 0x43b9d9 HelpDialogOpenAtEntry; 0x45ce94 SendMessageDialogTypeRadioSet; 0x45cef6 SendMessageDialogRecipientBoxesFill |
| Called by | 0x45d1d0 SendMessageDialogProcedure |
| Data | dialogs.json#dialogs.13600; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Command code of the Send Message dialog (13600, procedure 0x45d1d0): Send (1) keeps the recipients mask and type in the local colony record (+0x38, +0x39), then queues the message (0x42b204) from the local player to the mask, a custom chat text (kind -2, only when the edit is not empty) for Custom, else situation 35 + type with the clip 0x42aa11 picks, and closes the dialog; Cancel (2) closes it; Advice (9) opens Diplomacy: Sending Messages; the radios 10 to 14 set the type, and any notification of the edit 8 sets Custom (0x45ce94); the boxes 15 to 21 toggle their player's bit of the mask (slot table 0x57f5f4), and Select All (23) and Clear (22) set or clear every bit but the local player's and tick the boxes again (0x45cef6).

## How it is used

Called by the procedure 0x45d1d0 for every WM_COMMAND, with the whole wParam; the switch reads only the control id. Draw order: Send with a Random type (0 to 3) makes one draw of the first generator, in the clip pick 0x42aa11 (0x42aa78), before the message is queued; Send with Custom draws nothing; Advice opens the help 0x43b9d9, which draws from the first generator in 0x42a970 (0x42a9e8) only for an entry whose clip number is 1353 (the root and the Help Button entry), not for Sending Messages (clip 1441); 0x45ce94, 0x45cef6 and 0x42b204 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45d02e-0x45d031
u32 command_word = argument 2     # wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits ; 0x45d032
u32 control = zx16(trunc16(command_word))     # the notification code is not tested: every notification of a control runs its case ; 0x45d035
if control > 0x17 (unsigned), go to done                     ; 0x45d038-0x45d03b
# the case number is the byte u8[0x45d04e + control], and the jump goes through the table 0x45d066 (the move at 0x45d041 replaces only the low byte of control, whose upper bytes are already 0)
switch on control: cases 0, 3 to 7 -> done; case 1 -> send; case 2 -> cancel; case 8 -> edit_text; case 9 -> advice; cases 10 to 14 -> message_type; cases 15 to 21 -> recipient_box; case 22 -> clear; case 23 -> select_all ; 0x45d041-0x45d047
# table 0x45d04e, 24 bytes (index)
# table 0x45d066, 36 bytes (jump)

# Send (control 1, the default button, so also Enter): keep the choices in the local colony record, queue the message, close
send: ptr local_record = u32[0x47fa78] local_player_record   ; 0x45d08a
u8[local_record + 0x38] = trunc8(u32[0x47fb74] recipients_mask)     # Send Message recipients: only the low byte of the mask is kept ; 0x45d08f-0x45d095
u8[u32[0x47fa78] + 0x39] = trunc8(u32[0x4af3a8] message_type)     # Send Message type ; 0x45d098-0x45d0a3
if u32[0x4af3a8] == 4     # Custom (you type it) ; 0x45d0a6-0x45d0ad
{
    i32 length = GetDlgItemTextA 0x465971(argument 1 dialog, 8, 0x4a1908, 0x4f)     # the edit's text into the 80-byte buffer 0x4a1908 (at most 79 characters and the ending zero); initialization 0x45cfc0 fills the edit from this buffer, so the next opening shows this text ; 0x45d0af-0x45d0bb
    if length != 0     # an empty edit sends nothing      ; 0x45d0c0-0x45d0c2
    {
        DiplomacyMessageQueueAdd 0x42b204(u32[0x4dd920] local_player, u32[0x47fb74] recipients_mask, -2 custom chat text, 0x4a1908 the text, 0, 0, 0) ; 0x45d0c4-0x45d0dd
    }
    EndDialog 0x4659a7(argument 1 dialog, command_word)     # the dialog's end value is the whole command 16-bit value; then to done ; 0x45d0e2-0x45d0eb
}
else
{
    # the last three arguments of the queue call (0, 0, 0) are pushed first, before the clip pick
    i32 clip = VideoDiplomacyClipPickLeastPlayed 0x42aa11(u32[0x4dd920] local_player, u32[0x4af3a8] + 0x23)     # situation 35 + type: 35 Insult, 36 Threaten, 37 Brag, 38 Complain; one first-generator draw ; 0x45d0f6-0x45d105
    DiplomacyMessageQueueAdd 0x42b204(u32[0x4dd920] local_player, u32[0x47fb74] recipients_mask, u32[0x4af3a8] + 0x23 situation, clip, 0, 0, 0) ; 0x45d0f0-0x45d0f4, 0x45d10a-0x45d120
    EndDialog 0x4659a7(argument 1 dialog, command_word)     ; 0x45d125-0x45d129
}
go to done                                                   ; 0x45d12e

# Cancel (control 2, also Esc): close without keeping the choices in the colony record
cancel: EndDialog 0x4659a7(argument 1 dialog, command_word)  ; 0x45d133-0x45d137
go to done                                                   ; 0x45d13c

# Advice (control 9): the help at the Diplomacy topic (7), entry 2, Sending Messages
advice: HelpDialogOpenAtEntry 0x43b9d9(argument 1 dialog, 7, 2) ; 0x45d141-0x45d148
go to done                                                   ; 0x45d14d

# the type radios Random Insult, Threat, Brag, Complaint and Custom (controls 10 to 14): type 0 to 4
message_type: SendMessageDialogTypeRadioSet 0x45ce94(argument 1 dialog, zx16(trunc16(command_word)) - 10) ; 0x45d14f-0x45d159
go to done                                                   ; 0x45d15e

# the custom text edit (control 8): any notification (it gets the focus, its text changes, it loses the focus) ticks Custom
edit_text: SendMessageDialogTypeRadioSet 0x45ce94(argument 1 dialog, 4) ; 0x45d160-0x45d165
go to done                                                   ; 0x45d16a

# a recipient box (controls 15 to 20, the opponents, and 21, View Sent Messages): toggle its player's bit
recipient_box: u32 box_player = u32[0x57f5b8 + zx16(trunc16(command_word)) * 4]     # recipient slot table 0x57f5f4 + (control - 15) x 4 ; 0x45d16c-0x45d16f
u32[0x47fb74] = u32[0x47fb74] ^ (1 << (box_player & 31))     # the shift uses the low 5 bits of the count ; 0x45d176-0x45d17d
go to done                                                   ; 0x45d183

# Select All (control 23): set every bit but the local player's, which stays as it is
select_all: u32[0x47fb74] = u32[0x47fb74] | not (1 << (u32[0x4dd920] & 31))     # all 32 bits, those of players not in the game included ; 0x45d185-0x45d194
SendMessageDialogRecipientBoxesFill 0x45cef6(argument 1 dialog, u32[0x47fb74])     # tick the boxes again by the mask ; 0x45d19a-0x45d1a3
go to done                                                   ; 0x45d1a8

# Clear (control 22): clear every bit but the local player's, which stays as it is
clear: u32[0x47fb74] = u32[0x47fb74] & (1 << (u32[0x4dd920] & 31)) ; 0x45d1aa-0x45d1b7
SendMessageDialogRecipientBoxesFill 0x45cef6(argument 1 dialog, u32[0x47fb74]) ; 0x45d1bd-0x45d1c6

done: frame pop ebx; pop ebp; ret 8                          ; 0x45d1cb-0x45d1cd
```
