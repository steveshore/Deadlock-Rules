# 0x4335d1 GameOptionsViewDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4335d1 |
| Name | GameOptionsViewDialogOpen |
| Range | 0x4335d1-0x4335f3 34 sha256:09799e774f9a1500f0d50de53d7ec8d98d5a4fbabad515d88e8ceec46c2347b3 |
| System | 13 |
| File | 13_interface/0x4335d1_GameOptionsViewDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1089 |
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

Opens dialog 18000 Game Options as a modal box over the main window with procedure 0x433420 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 813, Reports: View Game Options (F37.11).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x4335d1-0x4335d2
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 18000 Game Options (view) template, u32[0x4dd8c4] main_window, 0x433420 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x4335d4-0x4335ec
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x4335f1-0x4335f2
```
