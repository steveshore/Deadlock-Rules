# 0x43366e GlobalProductionDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43366e |
| Name | GlobalProductionDialogOpen |
| Range | 0x43366e-0x433690 34 sha256:31bdb5358b145d7ae2fd4d1d446271b82b61efa582586d5ac7ab029e819aecac |
| System | 13 |
| File | 13_interface/0x43366e_GlobalProductionDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1093 |
| Rules | F37.1; UI U3.2 |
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

Opens dialog 13700 Global Production as a modal box over the main window with procedure 0x45db21 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 351, which no menu item, key or toolbar button sends, so the dialog never opens in play (UI U3).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x43366e-0x43366f
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 13700 Global Production template, u32[0x4dd8c4] main_window, 0x45db21 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x433671-0x433689
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x43368e-0x43368f
```
