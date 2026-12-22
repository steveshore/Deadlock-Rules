# 0x43362a BudgetAllocationDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43362a |
| Name | BudgetAllocationDialogOpen |
| Range | 0x43362a-0x43364c 34 sha256:d76989aca0dc8890a007e8600e89d23d37259ab4d551863f50a4b9d6eff01c90 |
| System | 13 |
| File | 13_interface/0x43362a_BudgetAllocationDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1091 |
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

Opens dialog 14200 Budget Allocation as a modal box over the main window with procedure 0x45b705 (DialogBoxParamA, initialization parameter 0) and returns when it closes. Command 352, which no menu item, key or toolbar button sends, so the dialog never opens in play (UI U3).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x43362a-0x43362b
# DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 14200 Budget Allocation template, u32[0x4dd8c4] main_window, 0x45b705 dialog procedure, 0)     # modal: returns when the dialog ends ; 0x43362d-0x433645
frame pop ebp; ret     # eax keeps the dialog's end value, which no caller uses ; 0x43364a-0x43364b
```
