# 0x43597b SendMessageDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43597b |
| Name | SendMessageDialogOpen |
| Range | 0x43597b-0x43599d 34 sha256:2f5b0b30f1b5838553459f0d883d656292258c24dd01e8e18769a86faeac0a0a |
| System | 13 |
| File | 13_interface/0x43597b_SendMessageDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1132 |
| Rules | F37.1 |
| Arguments | cdecl, no arguments |
| Returns | none (eax keeps DialogBoxParamA's result, the dialog's end value, which no caller uses) |
| Reads | 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480e60; ptr@0x481280 |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens dialog 13600 Send Message as a modal box over the main window with procedure 0x45d1d0 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 804, Diplomacy: Send Message, F6.

## How it is used

Called by the command switch 0x444b09 (command 804) and through the Send Message toolbar button records of the world and settlement toolbar lists (routine cells 0x480e60 and 0x481280, F37.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x43597b-0x43597c
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 13600 Send Message template, u32[0x4dd8c4] main_window, 0x45d1d0 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x43597e-0x435996
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x43599b-0x43599c
```
