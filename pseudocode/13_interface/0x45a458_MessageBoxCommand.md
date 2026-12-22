# 0x45a458 MessageBoxCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a458 |
| Name | MessageBoxCommand |
| Range | 0x45a458-0x45a4c8 112 sha256:542e1ebce83e66a3a4289415542f568cdf49a20a260d562f51999328e791d0a9 |
| System | 13 |
| File | 13_interface/0x45a458_MessageBoxCommand.md |
| Status | written |
| Build order | 6 |
| Tracker | 1963 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the message box); word_parameter:u16@[ebp+0xc] (the control id, low 16 bits of the wParam) |
| Returns | none (eax holds what the last call left) |
| Reads | message box record + 8 i32 help place (topic in the low 16 bits, entry in the high 16 bits, 0 for none) |
| Writes | none |
| Random | none |
| Calls | 0x45a298 MessageBoxButtonResult; 0x465935; 0x43b9d9 HelpDialogOpenAtEntry; 0x4659a7 |
| Called by | 0x45a575 MessageBoxDialogProcedure |
| Data | dialogs.json#message_box |
| Tests |  |

## What it does

Handles the commands of a game message box: buttons 1, 2 and 9 close the box with their result (0x45a298). The result 9 (Advice) instead keeps it open and opens the help at the place in the box's record, or does nothing when that is 0; other ids are ignored.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45a458-0x45a45b
ptr dialog = argument 1                                          ; 0x45a45c
u16 command = u16 argument 2     # low 16 bits of the wParam: the control id ; 0x45a45f
if command == 1                                                  ; 0x45a463-0x45a466
    i32 result = MessageBoxButtonResult 0x45a298(dialog, 2)      ; 0x45a475-0x45a47d
else if command == 2     # also Esc and the close box            ; 0x45a468-0x45a46b
    i32 result = MessageBoxButtonResult 0x45a298(dialog, 1)      ; 0x45a47f-0x45a487
else if command == 9     # command - 2 - 7                       ; 0x45a46d-0x45a471
    i32 result = MessageBoxButtonResult 0x45a298(dialog, 0)      ; 0x45a489-0x45a48c
else
    return     # any other id does nothing                       ; 0x45a473
end
if result == 9     # Advice: the box stays open                  ; 0x45a491-0x45a494
    ptr box_record = GetWindowLongA 0x465935(dialog, -21)     # the record of MessageBoxShow 0x45a5fc ; 0x45a496-0x45a499
    if i32[box_record + 0x8] help_place != 0                     ; 0x45a49e-0x45a4a2
        HelpDialogOpenAtEntry 0x43b9d9(dialog, i32[box_record + 0x8] & 0xffff, i32[box_record + 0x8] >> 16 (signed, rounds toward minus infinity))     # topic in the low 16 bits, entry in the high 16 ; 0x45a4a4-0x45a4ba
    end
else
    EndDialog 0x4659a7(dialog, result)                           ; 0x45a4bc-0x45a4be
end
frame pop ebx; pop ebp; ret 8                                    ; 0x45a4c3-0x45a4c5
```
