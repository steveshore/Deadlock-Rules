# 0x435a47 PersonalSettingsDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435a47 |
| Name | PersonalSettingsDialogOpen |
| Range | 0x435a47-0x435a69 34 sha256:a2f352977ffa709e2a3d500eceb44394918d87b313407963bcea6981b22669e2 |
| System | 13 |
| File | 13_interface/0x435a47_PersonalSettingsDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1136 |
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

Opens dialog 13100 Personal Settings as a modal box over the main window with procedure 0x45d73c (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 150, File: Personal Settings, Ctrl+O (F37.10).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x435a47-0x435a48
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 13100 Personal Settings template, u32[0x4dd8c4] main_window, 0x45d73c dialog procedure, 0)     # modal: returns when the dialog ends ; 0x435a4a-0x435a62
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x435a67-0x435a68
```
