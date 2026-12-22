# 0x457ec2 CombatReportPickerCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457ec2 |
| Name | CombatReportPickerCommand |
| Range | 0x457ec2-0x457f11 79 sha256:bbea3623cb48b775689ab1c14a810b5d7faf588bc43aa1f7612191c7fadc8bcf |
| System | 13 |
| File | 13_interface/0x457ec2_CombatReportPickerCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1932 |
| Rules | UI U7 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the territory picker, template 9875); word_parameter:u16@[ebp+0xc] (the control id, low 16 bits of the wParam) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1450:ptr text "Territories that have battles in them are highlighted. ..."; 0x481b3c:frame record 6 of sprite group 014, the message box picture (the address is passed only) |
| Writes | none |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x457f11 CombatReportPickerDialogProcedure |
| Data | dialogs.json#dialogs.9875; dialogs.json#message_box; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Handles the commands of the Combat Report territory picker (9875 retitled): OK ends the dialog with 1, Cancel with -1, and Advice shows the "Oolan's Advice" message box about highlighted battle territories; other ids do nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x457ec2-0x457ec3
u16 command = u16 argument 2     # low 16 bits of the wParam: the control id; the tests below subtract in 16 bits ; 0x457ec5
if command == 1     # OK, shown as View Combat                   ; 0x457ec9-0x457ecc
    EndDialog 0x4659a7(argument 1, 1)     # the box returns 1    ; 0x457edb-0x457ee5
else if command == 2     # Cancel, also Esc and the close box    ; 0x457ece-0x457ed1
    EndDialog 0x4659a7(argument 1, -1)     # the box returns -1  ; 0x457ee7-0x457ef1
else if command == 9     # Advice (command - 2 - 7)              ; 0x457ed3-0x457ed7
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1450] "Territories that have battles in them are highlighted. ...", 4 (OK button only), 0 (no help), 0x481b3c (frame record 6 of sprite group 014, 64 x 64)) ; 0x457ef3-0x457f08
end
# any other id does nothing                                      ; 0x457ed9
frame pop ebp; ret 8                                             ; 0x457f0d-0x457f0e
```
