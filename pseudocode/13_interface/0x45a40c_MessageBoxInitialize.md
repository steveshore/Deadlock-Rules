# 0x45a40c MessageBoxInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a40c |
| Name | MessageBoxInitialize |
| Range | 0x45a40c-0x45a458 76 sha256:3f861c4917930dfa993cf6bdcfab82c18492373c390c4c0bbf9aa0d06b1029a3 |
| System | 13 |
| File | 13_interface/0x45a40c_MessageBoxInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1962 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the message box); box_record:ptr@[ebp+0xc] (the 20-byte record of 0x45a5fc: + 0 title, + 4 text, + 8 help, + 0xc buttons, + 0x10 picture) |
| Returns | none (eax holds what the last call left) |
| Reads | message box record + 0 ptr title, + 4 ptr text, + 0xc i32 buttons |
| Writes | the window's user data (window long -21): the address of the message box record |
| Random | none |
| Calls | 0x465a31; 0x465aaf; 0x465a55; 0x45a30b MessageBoxButtonLabelsSet; 0x465a61; 0x4659c5; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45a575 MessageBoxDialogProcedure |
| Data | dialogs.json#message_box |
| Tests |  |

## What it does

Initializes a game message box: keeps the address of its record in the window's user data, sets the title and the text of control 8, labels the buttons, removes the Shut Down check box (control 10) and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45a40c-0x45a410
ptr box_record = argument 2     # + 0 title, + 4 text, + 8 help, + 0xc buttons, + 0x10 picture ; 0x45a411, 0x45a417
ptr dialog = argument 1                                          ; 0x45a414
SetWindowLongA 0x465a31(dialog, -21, box_record)     # keeps the record's address in the window's user data ; 0x45a419-0x45a41d
SetWindowTextA 0x465aaf(dialog, u32[box_record])                 ; 0x45a422-0x45a425
SetDlgItemTextA 0x465a55(dialog, 8, u32[box_record + 0x4])     # control 8, the text ; 0x45a42a-0x45a430
MessageBoxButtonLabelsSet 0x45a30b(dialog, u32[box_record + 0xc]) ; 0x45a435-0x45a439
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # control 10, the Shut Down check box of the template ; 0x45a43e-0x45a447
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x45a44c-0x45a44d
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x45a452-0x45a455
```
