# 0x45dff8 SetupStartMenuDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dff8 |
| Name | SetupStartMenuDialogCommand |
| Range | 0x45dff8-0x45e01e 38 sha256:8de2d9cc92195eb4e7a1525735c9eb4dcc262f29699aeca1b7c4a22da6a60ed9 |
| System | 13 |
| File | 13_interface/0x45dff8_SetupStartMenuDialogCommand.md |
| Status | written |
| Build order | 0 |
| Tracker | 2043 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the start menu 8900); command_word:u32@[ebp+0xc] (control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4659a7 |
| Called by | 0x45e01e SetupStartMenuDialogProcedure |
| Data | dialogs.json#dialogs.8900 |
| Tests |  |

## What it does

Handles the commands of the start menu: Exit Game (2) and the menu buttons 11 to 15 end it with their own id; every other command is ignored.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45dff8-0x45dff9
u32 command_word = argument 2     # WM_COMMAND word: control id in the low 16 bits, notification code in the high 16 bits ; 0x45dffb
if trunc16(command_word) == 2 or trunc16(command_word - 11) < 5 (unsigned)     # control id 2 Exit Game, 11 the hidden Multi-Player button, 12 Load Game, 13 New Game, 14 Quick Start, 15 Tutorial ; 0x45dffe-0x45e00f
    EndDialog 0x4659a7(argument 1, command_word)     # ends with the whole word: the control id for a click ; 0x45e011-0x45e015
end
frame pop ebp; ret 8 ; 0x45e01a-0x45e01b
```
