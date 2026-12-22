# 0x45d51a PersonalSettingsDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d51a |
| Name | PersonalSettingsDialogCommand |
| Range | 0x45d51a-0x45d71a 512 sha256:c5265d483597cfa1d0b56a7213804ea695b9ee9c1ad93946cc2c200141b6cce2 |
| System | 13 |
| File | 13_interface/0x45d51a_PersonalSettingsDialogCommand.md |
| Status | written |
| Build order | 10 |
| Tracker | 2024 |
| Rules | F37.10 |
| Arguments | stdcall ret 8; dialog_window:u32@[ebp+8] (the Personal Settings dialog); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits, not looked at) |
| Returns | none |
| Reads | 0x47fa9c:u32 view (1 the settlement view); 0x47fad8:u32 Settlement Detail (compared with the working copy); 0x47faf0:u32 View Stats Bar setting (passed to 0x44b0d5); 0x577f7c:ptr territory of the settlement view (0 none); territory + 0x74 (i8 index of the marker cell in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); marker cell + 0 (i8 world cell column), + 1 (i8 world cell row); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a18cc:ptr text "This dialog allows you to adjust your sound and display preferences. ..." (Advice text); 0x4a18d0:ptr text "Sprite Options" (message box title); 0x4a18d4:ptr text "Changes to this setting will not take effect until you re-start the game."; 0x57f610-0x57f638:u32 working copy of the settings (10 numbers: +0 Settlement Detail, +4 Video Playback On, +8 Background Music On, +0xc Sound Effects On, +0x10 Video Subtitles On, +0x14 Balloon Help Enabled, +0x18 Use Enlarged Talking Heads, +0x1c control 18 setting, +0x20 Force Small Sprites, +0x24 Use Large Cinematics); 0x481b6c:address picture record of the Oolan's Advice boxes, passed as the fifth argument of the message box 0x45a5fc (the address is used as a number) |
| Writes | 0x57f610-0x57f638:u32 working copy of the settings (a check box click flips its number with xor 1; a detail radio button 24 to 28 sets +0 to 0 to 4); on OK: 0x47fad8:u32 Settlement Detail; 0x47fad4:u32 Sound Effects On; 0x47fad0:u32 Background Music On; 0x47facc:u32 Video Playback On; 0x47fae4:u32 setting of control 18 (no such control in the template); 0x47fae8:u32 Video Subtitles On; 0x47faec:u32 Balloon Help Enabled; 0x47fadc:u32 Use Enlarged Talking Heads; 0x47fac8:u32 Force Small Sprites; 0x47fae0:u32 Use Large Cinematics; 0x4a75cc:u32 movie repeat count (0, on a click of Video Playback On) |
| Random | none |
| Calls | 0x4659a7; 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x425168 MapAreaRedraw; 0x45a5fc MessageBoxShow |
| Called by | 0x45d73c PersonalSettingsDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Answers the Personal Settings dialog's commands (F37.10): OK (1) copies the working copy 0x57f610-0x57f638 back into the ten settings and closes the dialog, then, when the Settlement Detail changed while the settlement view is shown, makes the settlement view again at its marker cell (0x44b0d5) and redraws the map area; Cancel (2) closes the dialog and drops the working copy; Advice (9) shows the advice box; the check boxes 11 to 19 flip their working number (Video Playback On also clears the movie repeat count; Force Small Sprites also shows the restart notice); the radio buttons 24 to 28 set the working Settlement Detail to 0 to 4. The dialog's result is the whole wParam (1 for OK, 2 for Cancel from a button click).

## How it is used

Called only by the dialog procedure 0x45d73c for WM_COMMAND (0x45d7b1), with the dialog window and the wParam; the dialog is opened by PersonalSettingsDialogOpen 0x435a47 (File: Personal Settings, command 150, Ctrl+O), which ignores the result. Nothing here saves DEADLOCK.PRF.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45d51a-0x45d51d
u32 command_word = argument 2     # WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits ; 0x45d51e
u32 detail_changed_in_settlement_view = 0                          ; 0x45d521
u32 control_id = zx16(trunc16(command_word))     # the notification code is not looked at ; 0x45d523
if control_id > 28 (unsigned), go to done                          ; 0x45d526-0x45d529
# byte index table 0x45d53c (29 entries) into jump table 0x45d559 (14 targets); ids 0, 3 to 8, 10 and 20 to 23 go to done
switch on control_id     # cases from d.sh func ; 0x45d52f-0x45d535
case 1: if u32[0x47fa9c] == 1     # OK; 0x47fa9c view: 1 the settlement view ; 0x45d591-0x45d598
    {
        if u32[0x57f610] != u32[0x47fad8]     # working Settlement Detail differs from Settlement Detail ; 0x45d59a-0x45d5a6
        {
            detail_changed_in_settlement_view = 1                  ; 0x45d5a8
        }
    }
    # copy the working copy back into the settings
    u32[0x47fad8] = u32[0x57f610]     # Settlement Detail ; 0x45d5ad-0x45d5b3
    u32[0x47fad4] = u32[0x57f61c]     # Sound Effects On ; 0x45d5b9-0x45d5bf
    u32[0x47fad0] = u32[0x57f618]     # Background Music On ; 0x45d5c5-0x45d5cb
    u32[0x47facc] = u32[0x57f614]     # Video Playback On ; 0x45d5d1-0x45d5d7
    u32[0x47fae4] = u32[0x57f62c]     # the setting of control 18 (no such control) ; 0x45d5dd-0x45d5e3
    u32[0x47fae8] = u32[0x57f620]     # Video Subtitles On ; 0x45d5e9-0x45d5ef
    u32[0x47faec] = u32[0x57f624]     # Balloon Help Enabled ; 0x45d5f5-0x45d5fb
    u32[0x47fadc] = u32[0x57f628]     # Use Enlarged Talking Heads ; 0x45d601-0x45d607
    u32[0x47fac8] = u32[0x57f630]     # Force Small Sprites ; 0x45d60d-0x45d613
    u32[0x47fae0] = u32[0x57f634]     # Use Large Cinematics ; 0x45d619-0x45d61f
    go to close_box     # OK runs on into the steps of case 2      ; 0x45d61f-0x45d625
case 2: nothing     # Cancel: the jump table goes straight to the next line ; 0x45d535
    close_box: EndDialog 0x4659a7(argument 1, command_word)     # Cancel, and the end of OK; argument 1 the dialog window; the whole wParam is the result ; 0x45d625-0x45d629
    if detail_changed_in_settlement_view != 0 and u32[0x577f7c] != 0     # 0x577f7c territory of the settlement view ; 0x45d62e-0x45d63d
    {
        ptr territory = u32[0x577f7c]                              ; 0x45d643
        ptr marker_cell = u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4]     # cell list +0x80, entry +0x74 (the settlement's marker cell); read twice ; 0x45d648-0x45d64c, 0x45d658-0x45d65c
        i32 cell_row = sx8(i8[marker_cell + 1])                    ; 0x45d653-0x45d657
        i32 cell_column = sx8(i8[marker_cell])                     ; 0x45d663-0x45d666
        SettlementViewSetUpAtWorldCell 0x44b0d5(u32[0x47faf0], cell_column, cell_row)     # 0x47faf0 View Stats Bar setting; makes the settlement picture again at the new detail ; 0x45d667-0x45d66d
        MapAreaRedraw 0x425168()                                   ; 0x45d672
    }
    go to done                                                     ; 0x45d677
case 9: MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a18cc], 4, 0, 0x481b6c)     # Advice: title "Oolan's Advice", text "This dialog allows you to adjust your sound and display preferences. ...", buttons 4 (box 10402), help 0, picture record 0x481b6c ; 0x45d67c-0x45d691
    go to done                                                     ; 0x45d696
case 24, 25, 26, 27, 28: u32[0x57f610] = zx16(trunc16(command_word)) - 24     # Settlement Detail radio buttons No Detail, Really Low, Low, Medium, High: working detail 0 to 4 ; 0x45d698-0x45d69e
    go to done                                                     ; 0x45d6a3
case 11: u32[0x57f61c] = u32[0x57f61c] xor 1     # Sound Effects On ; 0x45d6a5
    go to done                                                     ; 0x45d6ac
case 12: u32[0x57f618] = u32[0x57f618] xor 1     # Background Music On ; 0x45d6ae
    go to done                                                     ; 0x45d6b5
case 13: u32[0x57f614] = u32[0x57f614] xor 1     # Video Playback On ; 0x45d6b7
    u32[0x4a75cc] = 0     # movie repeat count, cleared at the click (Cancel does not undo it) ; 0x45d6be-0x45d6c0
    go to done                                                     ; 0x45d6c5
case 14: u32[0x57f620] = u32[0x57f620] xor 1     # Video Subtitles On ; 0x45d6c7
    go to done                                                     ; 0x45d6ce
case 15: u32[0x57f624] = u32[0x57f624] xor 1     # Balloon Help Enabled ; 0x45d6d0
    go to done                                                     ; 0x45d6d7
case 16: u32[0x57f628] = u32[0x57f628] xor 1     # Use Enlarged Talking Heads on Hi-Res displays ; 0x45d6d9
    go to done                                                     ; 0x45d6e0
case 18: u32[0x57f62c] = u32[0x57f62c] xor 1     # control 18, which the template does not have ; 0x45d6e2
    go to done                                                     ; 0x45d6e9
case 17: u32[0x57f634] = u32[0x57f634] xor 1     # Use Large Cinematics ; 0x45d6eb
    go to done                                                     ; 0x45d6f2
case 19: u32[0x57f630] = u32[0x57f630] xor 1     # Force Small Sprites ; 0x45d6f4
    MessageBoxShow 0x45a5fc(u32[0x4a18d0], u32[0x4a18d4], 4, 0, 0x481b6c)     # title "Sprite Options", text "Changes to this setting will not take effect until you re-start the game.", on every click ; 0x45d6fb-0x45d710
end
done: frame pop ebx; pop ebp; ret 8                                ; 0x45d715-0x45d717
```
