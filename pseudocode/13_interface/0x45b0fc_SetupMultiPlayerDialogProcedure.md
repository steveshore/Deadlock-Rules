# 0x45b0fc SetupMultiPlayerDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b0fc |
| Name | SetupMultiPlayerDialogProcedure |
| Range | 0x45b0fc-0x45b3ce 722 sha256:baf4f6f834964b162e70f84911cac84778f4a5a2b29793db1c150c55c4b43338 |
| System | 13 |
| File | 13_interface/0x45b0fc_SetupMultiPlayerDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1975 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of Multi-Player Setup 8975; the main window when 0x43d43f calls it directly); message:i32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command word, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: the draw-item record, + 0x14 control window, + 0x18 device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_COMMAND and every other message |
| Reads | 0x47faac:u32 join chosen (0 Start New Game, 1 Join Game); 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x574960:ptr TenButton of the network library; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1a2c:ptr text "To start a new game, or join one, specify which type of connection ..." (the Advice text); 0x4a1a30:ptr text "Mplayer Launch Error"; 0x4a1a34:ptr text "Unable To Launch Deadlock On Mplayer! ..."; 0x4a1a38:ptr text "To play Deadlock over TEN, you must be using Windows 95."; 0x4a1a3c:ptr text "Bad or missing tengame.ini file. ..."; 0x4a1a40:ptr text "Bad ten.ini file. ..."; 0x4a1a44:ptr text "TEN installer not found in Deadlock directory. ..."; 0x4a1a48:ptr text "Play on TEN"; 0x4af184:text "MPCHECK.EXE"; 0x4af190:text "TEN\setup.exe"; 0x481b0c picture record, frame 3 of sprite group 014 (the address is used as a number); 0x481adc picture record, frame 0 of sprite group 014 (the address is used as a number); the platform id of the local Windows version record (GetVersionExA) |
| Writes | 0x47fa74:u32 Mplayer check program started (set to 1); 0x47faac:u32 join chosen (0 or 1); 0x47fab0:u32 connection kind (0 Network, 1 Modem / Serial Link; set to 0 at opening) |
| Random | none |
| Calls | 0x465887; 0x465a61; 0x4659ad; 0x441339 DialogPlaceCenteredUpperThird; 0x4659d7; 0x43b1e0 DialogBackgroundErase; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b177 DialogLabelBackgroundBrushChoose; 0x4659a7; 0x45a5fc MessageBoxShow; 0x45f34c; 0x4658db; indirect@0x45b365 |
| Called by | 0x43d43f SetupStateFourMultiPlayerSetup; ptr in 0x43d43f; export @MultiPlayerDialog$qpvuiuil |
| Data | dialogs.json#dialogs.8975; strings.json#tables.string_pointers; strings.json#tables.code_literals; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of Multi-Player Setup (8975): opening it disables the two internet buttons on Windows platforms 0 and 2, resets the connection to Network and shows the last Start or Join choice; the radio buttons store the choices at once, OK and Cancel close it, Advice shows a message box. Play on Mplayer starts MPCHECK.EXE and closes the dialog with 16, or shows an error box; Play on TEN calls the network library's TenButton and shows a box for its error codes -5 to -1.

## How it is used

Setup state 4 (0x43d43f) opens it as a dialog and, with PLAYONTEN, calls it directly with the command 15.

## Pseudocode

```
# argument 1 is the dialog window of Multi-Player Setup (8975); arguments 3 and 4 depend on the message
frame push ebp; mov ebp, esp; add esp, -0xe8; push ebx ; 0x45b0fc-0x45b105
i32 message = argument 2     # Windows message number ; 0x45b106
if message == 0x111     # WM_COMMAND ; 0x45b109-0x45b110
    u32 control = zx16(u16 argument 3)     # control id, the low 16 bits; the notification code is not tested ; 0x45b22d
    if control <= 16 (unsigned) ; 0x45b231-0x45b234
        u8 case_number = u8[0x45b247 + control]     # byte table in the code: the case of each control id 0 to 16 ; 0x45b23a
        # the jump through table 0x45b258: control 1 -> 0x45b278; 2 -> 0x45b288; 9 -> 0x45b298; 11, 12 -> 0x45b2c8; 13, 14 -> 0x45b2b7; 15 -> 0x45b35e; 16 -> 0x45b2d9; 0, 3 to 8, 10 -> 0x45b3c5, nothing
        # table 0x45b247, 17 bytes (index)
        # table 0x45b258, 32 bytes (jump)
        if control == 1     # OK ; 0x45b240
            EndDialog 0x4659a7(argument 1, argument 3)     # ends with the whole WM_COMMAND word: 1 for a click ; 0x45b278-0x45b283
        else if control == 2     # Cancel ; 0x45b240
            EndDialog 0x4659a7(argument 1, argument 3)     # ends with the whole WM_COMMAND word: 2 for a click, Esc or the close box ; 0x45b288-0x45b293
        else if control == 9     # Advice... ; 0x45b240
            MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1a2c] "To start a new game, or join one, specify which type of connection ...", 4, 0, 0x481b0c)     # title, text, buttons value 4 (template 10402), no help, picture: frame 3 of sprite group 014 ; 0x45b298-0x45b2b2
        else if control == 13 or control == 14     # Network (LAN), Modem / Serial Link ; 0x45b240
            u32[0x47fab0] = zx16(u16 argument 3) - 13     # 0x47fab0 connection kind: 0 Network, 1 Modem / Serial Link ; 0x45b2b7-0x45b2c3
        else if control == 11 or control == 12     # Start New Game, Join Game ; 0x45b240
            u32[0x47faac] = zx16(u16 argument 3) - 11     # 0x47faac join chosen: 0 Start New Game, 1 Join Game ; 0x45b2c8-0x45b2d4
        else if control == 16     # Play on Mplayer ; 0x45b240
            # startup is a 0x44-byte STARTUPINFO record at [ebp - 0xe8]; process is a 16-byte PROCESS_INFORMATION record at [ebp - 0xa4]
            call 0x45f34c(address of startup, 0, 0x44)     # C runtime memset (cdecl): the whole record to 0 ; 0x45b2d9-0x45b2e9
            u32[startup + 0x0] = 0x44     # the record's size ; 0x45b2ec
            u16[startup + 0x30] = 5     # show-window value SW_SHOW; the flags at + 0x2c stay 0, which tells Windows not to use it ; 0x45b2f6
            u32 started = CreateProcessA 0x4658db(0x4af184 "MPCHECK.EXE", 0, 0, 0, 0, 0, 0, 0, address of startup, address of process)     # the process handles it returns are never closed ; 0x45b2ff-0x45b320
            if started != 0 ; 0x45b325-0x45b327
                u32[0x47fa74] = 1     # 0x47fa74 Mplayer check program started ; 0x45b329
                EndDialog 0x4659a7(argument 1, 16)     # setup then quits ; 0x45b333-0x45b33d
            else
                MessageBoxShow 0x45a5fc(u32[0x4a1a30] "Mplayer Launch Error", u32[0x4a1a34] "Unable To Launch Deadlock On Mplayer! ...", 4, 0, 0x481adc)     # picture: frame 0 of sprite group 014 ; 0x45b342-0x45b35c
            end
        else if control == 15     # Play on TEN; the dialog stays open ; 0x45b240
            ptr error_text = 0 ; 0x45b35e
            i32 result = indirect call through u32[0x574960](0x4af190 "TEN\setup.exe")     # TenButton of the network library DLNET.DLL; it removes its argument itself (stdcall) ; 0x45b360-0x45b365
            # the code adds 5 to the result and jumps through table 0x45b37a; a result outside -5 to -1 shows no box
            if result + 5 <= 4 (unsigned) ; 0x45b36b-0x45b371
                # table 0x45b37a, 20 bytes (jump)
                if result == -1 ; 0x45b373
                    error_text = u32[0x4a1a38]     # "To play Deadlock over TEN, you must be using Windows 95." ; 0x45b38e-0x45b394
                else if result == -2 or result == -4 ; 0x45b373
                    error_text = u32[0x4a1a3c]     # "Bad or missing tengame.ini file. ..." ; 0x45b396-0x45b39c
                else if result == -3 ; 0x45b373
                    error_text = u32[0x4a1a40]     # "Bad ten.ini file. ..." ; 0x45b39e-0x45b3a4
                else if result == -5 ; 0x45b373
                    error_text = u32[0x4a1a44]     # "TEN installer not found in Deadlock directory. ..." ; 0x45b3a6
                end
            end
            if error_text != 0 ; 0x45b3ac-0x45b3ae
                MessageBoxShow 0x45a5fc(u32[0x4a1a48] "Play on TEN", error_text, 4, 0, 0x481adc)     # picture: frame 0 of sprite group 014 ; 0x45b3b0-0x45b3c0
            end
        end
    end
    # then returns 0 below
else if message > 0x111 (signed) ; 0x45b10e
    if message == 0x135     # WM_CTLCOLORBTN ; 0x45b134-0x45b139
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3, argument 4)     # device context, control window; jumps to the frame exit ; 0x45b207-0x45b212
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x135 - 3); any other message returns 0 below ; 0x45b13f-0x45b148
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control window, 0x4dd8e0 background tile bitmap; jumps to the frame exit ; 0x45b217-0x45b228
    end
else if message == 0x14     # WM_ERASEBKGND ; 0x45b116-0x45b119
    DialogBackgroundErase 0x43b1e0(argument 1) ; 0x45b1d5-0x45b1d8
    return 1     # jumps to the frame exit ; 0x45b1dd-0x45b1e2
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); the control id is not tested, control 7 is the only owner-drawn one ; 0x45b11f-0x45b122
    # argument 4 is the draw-item record: + 0x14 control window, + 0x18 device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481b0c)     # picture: frame 3 of sprite group 014 ; 0x45b1e7-0x45b1f8
    return 1     # jumps to the frame exit ; 0x45b1fd-0x45b202
else if message == 0x110     # WM_INITDIALOG (message - 0x2b - 0xe5); any other message returns 0 below ; 0x45b128-0x45b12f
    # version is a 0x94-byte OSVERSIONINFO record at [ebp - 0x94]; its + 0x10 (ebp - 0x84) is the platform id
    u32[version + 0x0] = 0x94     # the record's size ; 0x45b14d
    GetVersionExA 0x465887(address of version)     # the result is not tested ; 0x45b157-0x45b15e
    if u32[version + 0x10] == 0 or u32[version + 0x10] == 2     # platform 0 Win32s, 2 Windows NT family ; 0x45b163-0x45b173
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(argument 1, 15), 0)     # disables Play on TEN ; 0x45b175-0x45b182
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(argument 1, 16), 0)     # disables Play on Mplayer ; 0x45b187-0x45b194
    end
    u32[0x47fab0] = 0     # connection kind: Network ; 0x45b199-0x45b19b
    DialogPlaceCenteredUpperThird 0x441339(argument 1) ; 0x45b1a0-0x45b1a3
    CheckRadioButton 0x4659d7(argument 1, 11, 12, u32[0x47faac] + 11)     # Master Options shows the last choice ; 0x45b1a8-0x45b1b8
    CheckRadioButton 0x4659d7(argument 1, 13, 14, 13)     # Network (LAN) ; 0x45b1bd-0x45b1c6
    return 1     # jumps to the frame exit ; 0x45b1cb-0x45b1d0
end
return 0 ; 0x45b3c5
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x45b3c7-0x45b3cb
```
