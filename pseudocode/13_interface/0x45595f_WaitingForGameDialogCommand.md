# 0x45595f WaitingForGameDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45595f |
| Name | WaitingForGameDialogCommand |
| Range | 0x45595f-0x4559b6 87 sha256:65c0ba8b04bba00a24a154f8c0f3ebff75562e584fede1c9aba58f40c0b9be03 |
| System | 13 |
| File | 13_interface/0x45595f_WaitingForGameDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1899 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Waiting for Game box); command:u32@[ebp+0xc] (the whole wParam, command id in the low 16 bits) |
| Returns | none (eax is left as the last call left it; the caller does not read it) |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x4a1338:ptr text "Slave Waiting Advice"; 0x4a133c:ptr text "Once you join a network game, you must wait for other players to log on. ..."; 0x481afc:address frame record 2 of sprite group 014, picture of the message box (address passed on) |
| Writes | none |
| Random | none |
| Calls | 0x465a97; 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x4559b6 WaitingForGameDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The command step of the Waiting for Game box: Cancel (2) posts a quit message to the program in a game launched from Mplayer and then calls EndDialog with the command; Advice (9) shows the "Slave Waiting Advice" message box. Other ids do nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45595f-0x455962
u32 command = argument 2     # the whole wParam; its low 16 bits are the command id ; 0x455963
if trunc16(command) == 2     # Cancel ("Quit Game" under Mplayer), also Esc and the close box ; 0x455966-0x45596c
    if u32[0x4b4cac] mplayer_mode != 0 ; 0x455976-0x45597d
        PostMessageA 0x465a97(0, 0x12, 0, 0)     # WM_QUIT to the program's own thread: the message pump then ends the program ; 0x45597f-0x455987
    end
    EndDialog 0x4659a7(argument 1 dialog, command)     # on this modeless box it only hides it; the wait for the game goes on ; 0x45598c-0x455995
else if trunc16(command) == 9     # Advice; any other id does nothing (the jump at 0x455974) ; 0x45596e-0x455974
    MessageBoxShow 0x45a5fc(u32[0x4a1338] "Slave Waiting Advice", u32[0x4a133c] "Once you join a network game, you must wait for other players to log on. ...", 4, 0, 0x481afc)     # 4: OK alone; 0: no help; 0x481afc: frame record 2 of sprite group 014 ; 0x455997-0x4559ac
end
frame pop ebx; pop ebp; ret 8 ; 0x4559b1-0x4559b3
```
