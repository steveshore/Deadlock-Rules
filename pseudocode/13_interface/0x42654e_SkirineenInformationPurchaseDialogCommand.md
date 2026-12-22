# 0x42654e SkirineenInformationPurchaseDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42654e |
| Name | SkirineenInformationPurchaseDialogCommand |
| Range | 0x42654e-0x426593 69 sha256:112acc9840491846407cdf2bafac05c4d404cab137dfd60d325779fc4e94623a |
| System | 13 |
| File | 13_interface/0x42654e_SkirineenInformationPurchaseDialogCommand.md |
| Status | written |
| Build order | 6 |
| Tracker | 857 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the picker dialog, template 9875); command:u16@[ebp+0xc] (command id, the low 16 bits of the word parameter of WM_COMMAND) |
| Returns | none |
| Reads | 0x4af4d4:i32 picked territory of the territory-picker dialogs |
| Writes | none |
| Random | none |
| Calls | 0x4659a7; 0x43b9d9 HelpDialogOpenAtEntry |
| Called by | 0x426593 SkirineenInformationPurchaseDialogProcedure |
| Data | dialogs.json; strings.json#tables.help_tree |
| Tests |  |

## What it does

The command step of the Skirineen Spy Report Selection dialog: OK (1) ends the dialog with the picked territory 0x4af4d4, Cancel (2) ends it with -2, and Advice (9) opens help topic 9, entry 2 (0x43b9d9); any other command is ignored.

## How it is used

The WM_COMMAND step of the dialog procedure 0x426593; the dialog is opened by 0x45dcb2.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x42654e-0x42654f
u16 command = u16 argument 2     # command id, the low 16 bits of the word parameter ; 0x426551
if command == 1     # OK                                     ; 0x426555-0x426558
    EndDialog 0x4659a7(argument 1, i32[0x4af4d4] picked_territory) ; 0x426567-0x426575
else if command == 2     # Cancel (command - 1 - 1)          ; 0x42655a-0x42655d
    EndDialog 0x4659a7(argument 1, -2)                       ; 0x426577-0x426581
else if command == 9     # Advice (command - 1 - 1 - 7); any other command does nothing ; 0x42655f-0x426565
    HelpDialogOpenAtEntry 0x43b9d9(argument 1, 9, 2)     # help topic 9, entry 2 ; 0x426583-0x42658a
end
frame pop ebp; ret 8                                         ; 0x42658f-0x426590
```
