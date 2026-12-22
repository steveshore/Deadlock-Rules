# 0x435959 StatisticsDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435959 |
| Name | StatisticsDialogOpen |
| Range | 0x435959-0x43597b 34 sha256:9015bab5b79736a7854c592c4c2e8ca053a1414eb2783f34c3a0cf8a9fd91135 |
| System | 13 |
| File | 13_interface/0x435959_StatisticsDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1131 |
| Rules | F37.1 |
| Arguments | cdecl, no arguments |
| Returns | none (eax keeps DialogBoxParamA's result, the dialog's end value, which no caller uses) |
| Reads | 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480da0; ptr@0x4811c0 |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens dialog 13400 Statistics as a modal box over the main window with procedure 0x458d61 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 802, Reports: Empire Stats Report, F3.

## How it is used

Called by the command switch 0x444b09 (command 802) and through the stats report toolbar button records of the world and settlement toolbar lists (routine cells 0x480da0 and 0x4811c0, F37.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x435959-0x43595a
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 13400 Statistics template, u32[0x4dd8c4] main_window, 0x458d61 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x43595c-0x435974
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x435979-0x43597a
```
