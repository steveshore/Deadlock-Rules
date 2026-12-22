# 0x43364c SetTaxRatesDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43364c |
| Name | SetTaxRatesDialogOpen |
| Range | 0x43364c-0x43366e 34 sha256:6f08db1c3939a0b43025c24148b11c5b6e4e2d519e49efc32d6cf03a1d55ea6a |
| System | 13 |
| File | 13_interface/0x43364c_SetTaxRatesDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1092 |
| Rules | F37.1 |
| Arguments | cdecl, no arguments |
| Returns | none (eax keeps DialogBoxParamA's result, the dialog's end value, which no caller uses) |
| Reads | 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480ef0; ptr@0x481310 |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens dialog 11000 Set Tax Rates as a modal box over the main window with procedure 0x45e681 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 510, Taxes: Set Tax Rates, Alt+T.

## How it is used

Called by the command switch 0x444b09 (command 510) and through the Set Tax Rates toolbar button records of the world and settlement toolbar lists (routine cells 0x480ef0 and 0x481310, F37.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x43364c-0x43364d
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 11000 Set Tax Rates template, u32[0x4dd8c4] main_window, 0x45e681 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x43364f-0x433667
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x43366c-0x43366d
```
