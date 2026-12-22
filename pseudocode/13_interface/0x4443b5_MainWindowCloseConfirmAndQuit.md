# 0x4443b5 MainWindowCloseConfirmAndQuit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4443b5 |
| Name | MainWindowCloseConfirmAndQuit |
| Range | 0x4443b5-0x444445 144 sha256:1c66c34ab3d42e6908672718e656ab5537204122c84fb6a6659a6903b8629d83 |
| System | 13 |
| File | 13_interface/0x4443b5_MainWindowCloseConfirmAndQuit.md |
| Status | written |
| Build order | 4 |
| Tracker | 1463 |
| Rules | F37.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed500:i32 turn number; 0x4b4cac:u32 launched from Mplayer flag; 0x479338:ptr version limits routine (0x42fdf4 in the full version); 0x4a19f8:ptr text "Exit Game"; 0x4a19fc:ptr text "Are you sure you want to exit Deadlock?"; 0x481b1c:message box picture record (frame 4 of table 0x481adc); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4dd918:u32 quit flag (set to 1 when the window closes) |
| Random | none |
| Calls | 0x465ab5; 0x43846e SavedGameFileWrite; 0x45a5fc MessageBoxShow; 0x4659c5 |
| Called by | 0x445199 MainWindowProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json#main_window |
| Tests |  |

## What it does

The main window's WM_CLOSE: once the game has started (turn above 0), in the full version when the game was not launched from Mplayer it asks whether to save first: the Save Game prompt (dialog 10500, procedure 0x45a4ed: Yes 1, No 7, Cancel 2), where Cancel keeps the game and Yes saves through SavedGameFileWrite 0x43846e(0, 1), asking for the file, a canceled file choice or a failed save keeping the game; otherwise it asks "Exit Game" / "Are you sure you want to exit Deadlock?" with Yes and No (MessageBoxShow 0x45a5fc), where No keeps the game. Then, and at once before the game has started, it sets the quit flag 0x4dd918 and destroys the main window.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4443b5-0x4443b8
if i32[0x4ed500] turn number > 0 (signed)     # before the game has started the window closes without asking ; 0x4443b9-0x4443c0
    if u32[0x4b4cac] launched from Mplayer == 0 and u32[0x479338] version limits routine == 0x42fdf4 (the full version)     # not "single-player": a network game not launched from Mplayer takes this branch too ; 0x4443c2-0x4443d6
        # Ask whether to save first: the Save Game prompt (dialog 10500, procedure 0x45a4ed: Yes 1, No 7, Cancel 2)
        i32 choice = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2904 (dialog 10500), u32[0x4dd8c4] main window, 0x45a4ed, 0) ; 0x4443d8-0x4443f5
        if choice == 2, return     # Cancel: keep the game ; 0x4443f7-0x4443fa
        if choice - 1 == 0     # Yes; No, or any other result, goes on to quit without saving ; 0x4443fc-0x4443fd
            if SavedGameFileWrite 0x43846e(0, 1) == 0, return     # Yes: save, asking for the file; a canceled file choice or a failed save keeps the game ; 0x4443ff-0x44440a
        end
        go to quit                                           ; 0x44440c
    end
    i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a19f8] "Exit Game", u32[0x4a19fc] "Are you sure you want to exit Deadlock?", 0x18 (Yes and No), 0 (no help entry), 0x481b1c (picture frame 4)) ; 0x44440e-0x444423
    if answer == 2, return     # No: keep the game ; 0x444428-0x44442b
end
quit: u32[0x4dd918] quit flag = 1                            ; 0x44442d
DestroyWindow 0x4659c5(u32[0x4dd8c4] main window)            ; 0x444437-0x44443d
frame pop ebx; pop ebp; ret                                  ; 0x444442-0x444444
```
