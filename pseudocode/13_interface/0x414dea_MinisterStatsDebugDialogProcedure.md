# 0x414dea MinisterStatsDebugDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414dea |
| Name | MinisterStatsDebugDialogProcedure |
| Range | 0x414dea-0x414edb 241 sha256:b46116daee3654267a8976c672ef77d76a08720dd4d9f5b2211af3936a86ad77 |
| System | 13 |
| File | 13_interface/0x414dea_MinisterStatsDebugDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 519 |
| Rules |  |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of dialog 5000 Minister Stats); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the control id, low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the title text; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and every WM_COMMAND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x470ce4:i32 player shown in the computer debug dialogs; 0x4dd8e0:u32 background tile bitmap |
| Writes | 0x4ed567:i8 player records + 0x5a minister slots + 0x1 weight (0x4ed50c + 0x25e x player + 0x56 x slot, slots 0 to 5); 0x470c14:u32 debug value per player (one 32-bit value each); [ebp-4] GetDlgItemInt's success flag (not read) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465aaf; 0x414af8 MinisterStatsDebugDialogFill; 0x441339 DialogPlaceCenteredUpperThird; 0x465977; 0x4659a7; 0x414d99 MinisterStatsDebugDialogNextComputerPlayerShow |
| Called by | ptr in 0x414edb; export @DebugMinisterDialog$qpvuiuil |
| Data | dialogs.json#dialogs.5000 |
| Tests |  |

## What it does

Dialog procedure of 5000 Minister Stats (debug): on opening it sets the title, fills the dialog for player 0x470ce4 and places it; OK writes the six minister weights (edits 50 to 55, as bytes) and the debug value (edit 56) back for that player and closes with 1; Next AI (21) moves to the next computer player. Every other command, Cancel included, does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi     # one local: number_read, GetDlgItemInt's success flag at [ebp - 4] ; 0x414dea-0x414def
ptr dialog = argument 1                                      ; 0x414df0
u32 message = argument 2     # Windows message number        ; 0x414df3
if message == 0x14     # WM_ERASEBKGND                       ; 0x414df6-0x414df9
    DialogBackgroundErase 0x43b1e0(dialog)                   ; 0x414e0f-0x414e10
    return 1     # jumps to the frame exit                   ; 0x414e15-0x414e1a
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc) ; 0x414dfb-0x414e00
    SetWindowTextA 0x465aaf(dialog, argument 4)     # the title: the opening argument, "Debug Message" ; 0x414e35-0x414e39
    MinisterStatsDebugDialogFill 0x414af8(dialog)            ; 0x414e3e-0x414e3f
    DialogPlaceCenteredUpperThird 0x441339(dialog)           ; 0x414e44-0x414e45
    return 1     # jumps to the frame exit                   ; 0x414e4a-0x414e4f
else if message == 0x111     # WM_COMMAND (one more)         ; 0x414e02-0x414e03
    u16 control = u16 argument 3     # the control id, low 16 bits of the wParam ; 0x414e54
    if control == 1     # OK                                 ; 0x414e58-0x414e5b
        i32 minister = 0     # 0 Defense, 1 War, 2 Gov., 3 Commerce, 4 Tech., 5 Labor ; 0x414e6e
        while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x414e98-0x414e9b
            u32 weight = GetDlgItemInt 0x465977(dialog, minister + 50, address of number_read, 0)     # edits 50 to 55 read as unsigned numbers; 0 when the text is no number ; 0x414e70-0x414e7b
            i8[0x4ed567 + i32[0x470ce4] shown_player * 0x25e + minister * 0x56] = trunc8(weight)     # player record + 0x5a + 0x56 x minister + 1: the minister slot's weight; signed products, lower 32 bits kept; the player cell is read again on each pass ; 0x414e80-0x414e94
            minister = minister + 1                          ; 0x414e97
        end
        u32 debug_value = GetDlgItemInt 0x465977(dialog, 56, address of number_read, 0)     # edit 56 ; 0x414e9d-0x414ea6
        u32[0x470c14 + i32[0x470ce4] * 4] = debug_value     # debug value per player, read only by this dialog ; 0x414eab-0x414eb1
        EndDialog 0x4659a7(dialog, zx16(u16 argument 3))     # closes the box with 1; then jumps to return 1 below ; 0x414eb8-0x414ec3
    else if control == 21     # Next AI (control - 1 - 0x14) ; 0x414e5d-0x414e61
        MinisterStatsDebugDialogNextComputerPlayerShow 0x414d99(dialog) ; 0x414ec5-0x414ec6
    else
        # the code still tests for the edits 50 to 56 (control - 21 - 29 < 7, unsigned), but both outcomes go to the same place: nothing is done
        nothing is done                                      ; 0x414e63-0x414e6c
    end
    return 1     # for every command; jumps to the frame exit ; 0x414ecb-0x414ed0
else if message == 0x138     # WM_CTLCOLORSTATIC (0x27 more) ; 0x414e05-0x414e08
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control window; returns the brush; jumps to the frame exit ; 0x414e1f-0x414e30
end
return 0     # any other message                             ; 0x414e0a, 0x414ed2
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0x10           ; 0x414ed4-0x414ed8
```
