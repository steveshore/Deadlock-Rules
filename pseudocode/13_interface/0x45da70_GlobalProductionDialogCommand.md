# 0x45da70 GlobalProductionDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45da70 |
| Name | GlobalProductionDialogCommand |
| Range | 0x45da70-0x45da8e 30 sha256:1ac99a79afa5bd5ad11bfc8da99dd7b0d7cf97db3143ec9a4e17e84b89e26953 |
| System | 13 |
| File | 13_interface/0x45da70_GlobalProductionDialogCommand.md |
| Status | written |
| Build order | 0 |
| Tracker | 2032 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Global Production dialog 13700); command_word:u32@[ebp+0xc] (control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none (the procedure 0x45db21 returns 1) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4659a7 |
| Called by | 0x45db21 GlobalProductionDialogProcedure |
| Data | dialogs.json#dialogs.13700 |
| Tests |  |

## What it does

Handles the commands of the Global Production dialog: OK (1) and Cancel (2) end it with their own id; every other command is ignored.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45da70-0x45da71
u32 command_word = argument 2     # WM_COMMAND word: control id in the low 16 bits, notification code in the high 16 bits ; 0x45da73
if trunc16(command_word - 1) < 2 (unsigned)     # control id 1 OK or 2 Cancel ; 0x45da76-0x45da7f
    EndDialog 0x4659a7(argument 1, command_word)     # ends with the whole word: 1 or 2 for a click ; 0x45da81-0x45da85
end
frame pop ebp; ret 8 ; 0x45da8a-0x45da8b
```
