# 0x459d68 SetupJoinNetworkGameDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459d68 |
| Name | SetupJoinNetworkGameDialogProcedure |
| Range | 0x459d68-0x45a298 1328 sha256:168408f9932eeff06b3845e1c58a42718571cd0d614d7d62b6e3028e79744358 |
| System | 13 |
| File | 13_interface/0x459d68_SetupJoinNetworkGameDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1959 |
| Rules | UI U6.5; F29.3 (.423684) |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (window handle of the Join a Network Game dialog 9200); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control or command id, high 16 bits the notification code; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG and WM_ERASEBKGND; the brush from 0x43b177 for WM_CTLCOLORSTATIC and from 0x43b1b7 for WM_CTLCOLORBTN; 0 for WM_TIMER, WM_COMMAND and every other message |
| Reads | 0x47fab0:u32 connection kind (0 network, else modem or serial link); 0x47f3c8:u32 chosen network game number (slot 0 to 19, -1 none); 0x47fb44:u32 settings file version (0x131); 0x57ebe0-0x57f248:game list, 20 records of 0x52 bytes (+0 u8 slot, +0x12 name ending in 0, +0x32 u16 listed marker 0xffff when the slot is not listed, +0x36 u16 version); 0x57ebf0:address game list + 0x10 (record + 0x12 is the name); 0x57ec12:u16 game list + 0x32 listed marker (indexed by slot x 0x52); 0x57ec16:u16 game list + 0x36 version (indexed by slot x 0x52); 0x57f248-0x57f298:u32 last time each slot was heard, timeGetTime milliseconds, 0 never (20 entries); 0x57f298:u32 window handle of list box 11; 0x5748dc:u32 DLNET NetTest; 0x5748e0:u32 DLNET NetInitialize; 0x5748e4:u32 DLNET NetShutdown; 0x5748f0:u32 DLNET NetProbeInit; 0x5748f4:u32 DLNET NetGetGameInfo; 0x574944:u32 DLNET ComPeekConnect; 0x4a12b0:u32 text Netbios Error; 0x4a12b4:u32 text of the Netbios failure; 0x4a12bc:u32 text Multi-Player Connections; 0x4a12c0:u32 text of the Join advice; 0x4a12c4:u32 text Serial Error; 0x4a12c8:u32 text Couldn't initialize connection.; 0x4a12cc:u32 text Connection Error; 0x4a12d0:u32 text Ringing; 0x4a12d4:u32 text Connected; 0x4a12d8:u32 text Modem Error; 0x4a12dc:u32 text Dialing; 0x4a12e0:u32 text Waiting for Call; 0x4a12e4:u32 text Version Control Error; 0x4a12e8:u32 text of the version refusal; 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b0c:address message box picture record (address passed only); announced+0:u8 slot; announced+0x12:name of the announced game (the record NetGetGameInfo returns, 0x52 bytes) |
| Writes | 0x57ebe0-0x57f248:game list (cleared on opening; a record copied in from NetGetGameInfo when its slot is not listed or its name differs; cleared when the slot is not heard for over 7 seconds); 0x57ec12:u16 listed marker set to 0xffff (opening and when a slot is dropped); 0x57f248-0x57f298:u32 last-heard times (cleared on opening; set when a slot is heard; 0 when dropped); 0x57f298:u32 window handle of list box 11 (on opening); 0x47f3c8:u32 chosen network game number (-1 on opening and when no row is selected; the selected row's slot on LBN_SELCHANGE or LBN_DBLCLK) |
| Random | none |
| Calls | 0x45f34c; indirect@0x459df1; indirect@0x459dfd; 0x45a5fc MessageBoxShow; indirect@0x459e2f; 0x4659a7; indirect@0x459e99; indirect@0x459edd; 0x465a37; 0x465a61; 0x465a73; 0x441339 DialogPlaceCenteredUpperThird; indirect@0x459f55; indirect@0x459f5b; 0x465b81; 0x45f2dc; 0x430287 DebugLogMessageWrite; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465aaf; 0x43c89c SetupLargeWorldMemoryCheck |
| Called by | ptr in 0x43d93d; export @JoinNetDialog$qpvuiuil |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Dialog procedure of Join a Network Game (9200, F29.3, UI U6.5): on opening clears the 20-slot game list, tests and starts the DLNET connection for the chosen kind (a box and EndDialog 2 on failure), calls NetProbeInit, sets no game chosen, starts a 50-millisecond timer and empties list box 11; each tick (modem: ComPeekConnect first) takes at most one announced game from NetGetGameInfo, adds it to the list when its slot is not listed or its name differs, and drops every slot not heard for over 7,000 milliseconds. Selecting a row sets the chosen game 0x47f3c8; Join (1) with a game chosen runs the memory check 0x43c89c and refuses a game whose version & 0xfff0 differs from 0x47fb44 & 0xfff0, else ends with 1; Cancel ends with 2, Advice shows a box, commands 20 to 24 set the title to a modem status, and it tiles the background and gives the label and button brushes.

## How it is used

Passed to DialogBoxParamA by SetupJoinNetworkGameDialogRun 0x43d93d (setup state 11); the commands 20 to 24 come from the network library's modem code, not from controls of the template.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for local_0x4); push ebx; push esi; push edi ; 0x459d68-0x459d6e
ptr window = argument 1     # the Join a Network Game dialog (9200) ; 0x459d6f
u32 message = argument 2                                         ; 0x459d72
# the message is matched by compares and subtractions: 0x113, 0x14, 0x110, 0x111, 0x135, 0x138
if message > 0x113 (signed), go to above_timer                   ; 0x459d75-0x459d7a
if message == 0x113, go to timer     # WM_TIMER                  ; 0x459d7c
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x459d82-0x459d85
if message - 0x14 - 0xfc == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x459d8b-0x459d90
if message - 0x14 - 0xfc - 1 == 0, go to command     # 0x111 WM_COMMAND ; 0x459d92-0x459d93
go to not_handled                                                ; 0x459d99
above_timer: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x459d9e-0x459da3
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x459da9-0x459dac
go to not_handled                                                ; 0x459db2

# WM_INITDIALOG: clear the game list, start the connection, then the timer and the list box
init_dialog: call 0x45f34c(0x57ebe0, 0, 0x668)     # memset: the game list 0x57ebe0, 20 records of 0x52 bytes ; 0x459db7-0x459dc8
call 0x45f34c(0x57f248, 0, 0x50)     # memset: the 20 last-heard times 0x57f248 ; 0x459dcb-0x459dd9
u32 connection_mode = 1     # network (LAN)                      ; 0x459de5
if u32[0x47fab0] != 0, connection_mode = 2     # 0x47fab0 connection kind: not 0 is modem or serial link ; 0x459ddc-0x459de3, 0x459dea-0x459dec
u32 links = call through u32[0x5748dc] NetTest()     # DLNET: the link kinds that are present ; 0x459df1
if (links & connection_mode) == 0, go to link_missing            ; 0x459df7-0x459df9
if call through u32[0x5748e0] NetInitialize(window, connection_mode) != 0, go to probe     # DLNET; stdcall ; 0x459dfb-0x459e05
# NetInitialize failed
if connection_mode - 1 == 0, go to initialize_failed_network     ; 0x459e0b-0x459e0c
if connection_mode - 1 - 1 == 0, go to initialize_failed_serial  ; 0x459e0e-0x459e0f
go to initialize_failed_other     # never taken: the mode is 1 or 2 ; 0x459e11
initialize_failed_network: MessageBoxShow 0x45a5fc(u32[0x4a12b0] title "Netbios Error", u32[0x4a12b4] text "Could not initialize connection. ... do you have Netbios enabled?", 4, 0, 0x481b0c picture record) ; 0x459e13-0x459e28
go to initialize_failed_close                                    ; 0x459e2d
initialize_failed_serial: call through u32[0x5748e4] NetShutdown() ; 0x459e2f
MessageBoxShow 0x45a5fc(u32[0x4a12c4] title "Serial Error", u32[0x4a12c8] text "Couldn't initialize connection.", 4, 0, 0x481b0c picture record) ; 0x459e35-0x459e4a
go to initialize_failed_close                                    ; 0x459e4f
initialize_failed_other: MessageBoxShow 0x45a5fc(u32[0x4a12cc] title "Connection Error", u32[0x4a12c8] text "Couldn't initialize connection.", 4, 0, 0x481b0c picture record) ; 0x459e51-0x459e66
initialize_failed_close: EndDialog 0x4659a7(window, 2)     # the dialog closes only when this procedure returns; the steps from probe on still run ; 0x459e6b-0x459e6e
go to probe                                                      ; 0x459e73
# the link is not there: the same boxes, without NetInitialize
link_missing: if connection_mode - 1 == 0, go to link_missing_network ; 0x459e75-0x459e76
if connection_mode - 1 - 1 == 0, go to link_missing_serial       ; 0x459e78-0x459e79
go to link_missing_other     # never taken                       ; 0x459e7b
link_missing_network: MessageBoxShow 0x45a5fc(u32[0x4a12b0] title "Netbios Error", u32[0x4a12b4] text "Could not initialize connection. ...", 4, 0, 0x481b0c picture record) ; 0x459e7d-0x459e92
go to link_missing_close                                         ; 0x459e97
link_missing_serial: call through u32[0x5748e4] NetShutdown()     # also here, where NetInitialize was not called ; 0x459e99
MessageBoxShow 0x45a5fc(u32[0x4a12c4] title "Serial Error", u32[0x4a12c8] text "Couldn't initialize connection.", 4, 0, 0x481b0c picture record) ; 0x459e9f-0x459eb4
go to link_missing_close                                         ; 0x459eb9
link_missing_other: MessageBoxShow 0x45a5fc(u32[0x4a12cc] title "Connection Error", u32[0x4a12c8] text "Couldn't initialize connection.", 4, 0, 0x481b0c picture record) ; 0x459ebb-0x459ed0
link_missing_close: EndDialog 0x4659a7(window, 2)                ; 0x459ed5-0x459ed8
probe: call through u32[0x5748f0] NetProbeInit()     # DLNET; reached also after a failure above ; 0x459edd
i32 slot = 0                                                     ; 0x459ee3
while slot < 20 (signed)     # tested at the end of each pass; the first pass always runs ; 0x459ee5
    u16[0x57ec12 + slot * 0x52] = 0xffff     # game record + 0x32: slot not listed; the multiply keeps the low 32 bits ; 0x459ee5-0x459ee8
    slot = slot + 1                                              ; 0x459ef2
end     # loop test: slot < 20 (signed)                          ; 0x459ef3-0x459ef6
u32[0x47f3c8] = -1     # chosen network game number: none        ; 0x459ef8
if SetTimer 0x465a37(window, 1 timer id, 50 milliseconds, 0) == 0 ; 0x459f02-0x459f10
    EndDialog 0x4659a7(window, 2)                                ; 0x459f12-0x459f15
u32[0x57f298] = GetDlgItem 0x465a61(window, 11)     # the Current Games list box ; 0x459f1a-0x459f22
SendMessageA 0x465a73(u32[0x57f298], 0x184 LB_RESETCONTENT, 0, 0) ; 0x459f27-0x459f36
DialogPlaceCenteredUpperThird 0x441339(window)                   ; 0x459f3b-0x459f3c
return 1                                                         ; 0x459f41-0x459f46

# WM_TIMER (every 50 milliseconds, any timer id): take one announced game, then drop the games not heard for over 7 seconds
timer: if u32[0x47fab0] != 0     # modem or serial link          ; 0x459f4b-0x459f52
    call through u32[0x574944] ComPeekConnect(window)            ; 0x459f54-0x459f55
ptr announced = call through u32[0x5748f4] NetGetGameInfo()     # a game record of 0x52 bytes, or 0 ; 0x459f5b-0x459f61
if announced == 0, go to drop_silent_games                       ; 0x459f63-0x459f65
if u8[announced + 0] >= 20 (unsigned), go to bad_number     # byte 0: the game slot ; 0x459f6b-0x459f6e
slot = zx8(u8[announced + 0])                                    ; 0x459f74
u32[0x57f248 + slot * 4] = timeGetTime 0x465b81()     # last heard, in milliseconds ; 0x459f77-0x459f7c
ptr listed_record_tail = 0x57ebf0 + slot * 0x52     # game record + 0x10 ; 0x459f83-0x459f86
if u16[0x57ec12 + slot * 0x52] == 0xffff, go to add_game     # game record + 0x32: slot not listed ; 0x459f8c-0x459f99
# the slot is listed: compare its name (record + 0x12) with the announced name (+ 0x12), two bytes a pass
ptr listed_name = listed_record_tail + 2                         ; 0x459f9b
ptr announced_name = announced + 0x12                            ; 0x459f9e
compare: u8 character = u8[listed_name]                          ; 0x459fa1
if character != u8[announced_name], go to add_game           ; 0x459fa3-0x459fa5
if character == 0, go to drop_silent_games     # same name: already listed ; 0x459fa7-0x459fa9
character = u8[listed_name + 1]                                  ; 0x459fab
if character != u8[announced_name + 1], go to add_game       ; 0x459fae-0x459fb1
listed_name = listed_name + 2                                    ; 0x459fb3
announced_name = announced_name + 2                              ; 0x459fb6
if character != 0, go to compare                                 ; 0x459fb9-0x459fbb
# here the names are equal (the last byte was the ending 0): the flags of that test make the next jump
go to drop_silent_games                                          ; 0x459fbd
# a jump from the compare to add_game skips the line above; the code jumps to the je at 0x459fbd with the flags of a difference, so it falls through to add_game
add_game: call 0x45f2dc(0x57ebe0 + slot * 0x52, announced, 0x52)     # memcpy: the announced record into the slot ; 0x459fbf-0x459fd1
listed_record_tail = listed_record_tail + 2     # now the name, record + 0x12 ; 0x459fd4
u32 row = SendMessageA 0x465a73(u32[0x57f298], 0x180 LB_ADDSTRING, 0, listed_record_tail)     # a new row; an old row of the same slot stays ; 0x459fd7-0x459fe5
SendMessageA 0x465a73(u32[0x57f298], 0x19a LB_SETITEMDATA, row, slot)     # item data = the game slot ; 0x459fea-0x459ff7
go to drop_silent_games                                          ; 0x459ffc
bad_number: DebugLogMessageWrite 0x430287(0x4af0e8)     # DEBUG.TXT line "Bad Game Num" ; 0x459ffe-0x45a003
drop_silent_games: u32 now = timeGetTime 0x465b81()     # kept in local_0x4 ; 0x45a008-0x45a00d
u32 removed = 0                                                  ; 0x45a010
slot = 0                                                         ; 0x45a012
while slot < 20 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45a014
    if u32[0x57f248 + slot * 4] != 0 and now - u32[0x57f248 + slot * 4] > 7000 (signed)     # heard once, not for over 7 seconds ; 0x45a014-0x45a031
    {
        u32[0x57f248 + slot * 4] = 0                             ; 0x45a033-0x45a035
        call 0x45f34c(0x57ebe0 + slot * 0x52, 0, 0x52)     # memset: clear the game record ; 0x45a03c-0x45a04f
        u16[0x57ec12 + slot * 0x52] = 0xffff     # slot not listed ; 0x45a052-0x45a055
        i32 row_index = 0                                        ; 0x45a05f
        while row_index < 20 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45a061
            if SendMessageA 0x465a73(u32[0x57f298], 0x199 LB_GETITEMDATA, row_index, 0) == slot ; 0x45a061-0x45a076
            {
                SendMessageA 0x465a73(u32[0x57f298], 0x182 LB_DELETESTRING, row_index, 0)     # the first row of this slot only ; 0x45a078-0x45a086
                removed = 1                                      ; 0x45a08b
                break                                            ; 0x45a090
            }
            row_index = row_index + 1                            ; 0x45a092
        end     # loop test: row_index < 20 (signed)             ; 0x45a093-0x45a096
        if removed == 0     # never cleared: once set it stays 1 for the later slots of this tick ; 0x45a098-0x45a09a
            DebugLogMessageWrite 0x430287(0x4af0f5)     # DEBUG.TXT line "Didn't find game to remove from list." ; 0x45a09c-0x45a0a1
    }
    slot = slot + 1                                              ; 0x45a0a6
end     # loop test: slot < 20 (signed)                          ; 0x45a0a7-0x45a0aa
go to not_handled     # returns 0                                ; 0x45a0b0

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(window)         ; 0x45a0b5-0x45a0b6
return 1                                                         ; 0x45a0bb-0x45a0c0

# WM_CTLCOLORBTN: the brush for a button
button_color: return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45a0c5-0x45a0d0

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45a0d5-0x45a0e6

# WM_COMMAND: the control id is the low 16 bits of argument 3
command: u32 control = zx16(u16 argument 3)                      ; 0x45a0eb
if control > 24 (unsigned), go to not_handled                    ; 0x45a0ef-0x45a0f2
# switch through the byte table 0x45a105 and the jump table 0x45a11e
switch control: 0, 3 to 8, 10, 12 to 19 -> not_handled; 1 -> join; 2 -> cancel; 9 -> advice; 11 -> list_notice; 20 -> dialing; 21 -> waiting_for_call; 22 -> modem_error; 23 -> connected; 24 -> ringing ; 0x45a0f8-0x45a0fe
# table 0x45a105, 25 bytes (index)
# table 0x45a11e, 40 bytes (jump)

# list box 11: a notification code (high 16 bits of argument 3) of 1 LBN_SELCHANGE or 2 LBN_DBLCLK only selects
list_notice: if trunc16(argument 3 >> 16) == 1, go to list_selection     # the shift is unsigned ; 0x45a146-0x45a154
if trunc16(argument 3 >> 16) != 2, go to not_handled             ; 0x45a156-0x45a164
list_selection: i32 selected_row = SendMessageA 0x465a73(u32[0x57f298], 0x188 LB_GETCURSEL, 0, 0) ; 0x45a16a-0x45a17e
if selected_row == -1                                            ; 0x45a180-0x45a183
{
    u32[0x47f3c8] = -1     # no game chosen                      ; 0x45a185
    go to not_handled                                            ; 0x45a18f
}
u32[0x47f3c8] = SendMessageA 0x465a73(u32[0x57f298], 0x199 LB_GETITEMDATA, selected_row, 0)     # the chosen game's slot ; 0x45a194-0x45a1a7
go to not_handled                                                ; 0x45a1ac

# commands 20 to 24 (modem status, not controls of the template): set the dialog's title
ringing: SetWindowTextA 0x465aaf(window, u32[0x4a12d0] "Ringing") ; 0x45a1b1-0x45a1b8
go to not_handled                                                ; 0x45a1bd
connected: SetWindowTextA 0x465aaf(window, u32[0x4a12d4] "Connected") ; 0x45a1c2-0x45a1c9
go to not_handled                                                ; 0x45a1ce
modem_error: SetWindowTextA 0x465aaf(window, u32[0x4a12d8] "Modem Error") ; 0x45a1d3-0x45a1da
go to not_handled                                                ; 0x45a1df
dialing: SetWindowTextA 0x465aaf(window, u32[0x4a12dc] "Dialing") ; 0x45a1e4-0x45a1eb
go to not_handled                                                ; 0x45a1f0
waiting_for_call: SetWindowTextA 0x465aaf(window, u32[0x4a12e0] "Waiting for Call") ; 0x45a1f5-0x45a1fc
go to not_handled                                                ; 0x45a201

# Join (1)
join: if u32[0x47f3c8] == -1, go to not_handled     # no game chosen: nothing ; 0x45a206-0x45a20d
if SetupLargeWorldMemoryCheck 0x43c89c() == 0, return 0     # the player went back: the dialog stays ; 0x45a20f-0x45a21a
u32 game_version = zx16(u16[0x57ec16 + u32[0x47f3c8] * 0x52]) & 0xfff0     # game record + 0x36: its version; the multiply keeps the low 32 bits ; 0x45a21c-0x45a22b
u32 own_version = u32[0x47fb44] & 0xfff0     # settings file version 0x131: 0x130 ; 0x45a230-0x45a236
if game_version != own_version                                   ; 0x45a23c-0x45a23e
{
    MessageBoxShow 0x45a5fc(u32[0x4a12e4] title "Version Control Error", u32[0x4a12e8] text "The game you have attempted to join is a different version of Deadlock. ...", 4, 0, 0x481b0c picture record) ; 0x45a240-0x45a255
    return 0     # the dialog stays                              ; 0x45a25a-0x45a25c
}
EndDialog 0x4659a7(window, argument 3)     # the whole 32 bits: 1 when the button is clicked ; 0x45a25e-0x45a262
go to not_handled                                                ; 0x45a267

# Cancel (2)
cancel: EndDialog 0x4659a7(window, argument 3)     # the whole 32 bits: 2 when the button is clicked ; 0x45a269-0x45a26d
go to not_handled                                                ; 0x45a272

# Advice (9)
advice: MessageBoxShow 0x45a5fc(u32[0x4a12bc] title "Multi-Player Connections", u32[0x4a12c0] text "This dialog box shows you all the games you can join. ...", 4, 0, 0x481b0c picture record) ; 0x45a274-0x45a289

not_handled: return 0                                            ; 0x45a28e
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x10      ; 0x45a290-0x45a295
```
