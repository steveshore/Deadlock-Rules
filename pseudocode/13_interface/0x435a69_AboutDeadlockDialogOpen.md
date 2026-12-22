# 0x435a69 AboutDeadlockDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435a69 |
| Name | AboutDeadlockDialogOpen |
| Range | 0x435a69-0x435a8b 34 sha256:0e91c2a88b0c7a289224a5dffca8825dbbd32f0a208be742f0caaa9149ea3b1c |
| System | 13 |
| File | 13_interface/0x435a69_AboutDeadlockDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1137 |
| Rules | F37.1 |
| Arguments | cdecl, no arguments |
| Returns | none (eax keeps DialogBoxParamA's result, the dialog's end value, which no caller uses) |
| Reads | 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x444b09 MainWindowCommand |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens dialog 10000 About Deadlock as a modal box over the main window with procedure 0x455bcb (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 140, Help: About Deadlock.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x435a69-0x435a6a
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 10000 About Deadlock template, u32[0x4dd8c4] main_window, 0x455bcb dialog procedure, 0)     # modal: returns when the dialog ends ; 0x435a6c-0x435a84
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x435a89-0x435a8a
```
