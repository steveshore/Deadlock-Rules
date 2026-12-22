# 0x45b6d8 BudgetAllocationDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b6d8 |
| Name | BudgetAllocationDialogInitialize |
| Range | 0x45b6d8-0x45b6e7 15 sha256:2b76215a0e1fba6905985bbe841ffd5315c859d0b10f856b8cadcd9853f30051 |
| System | 13 |
| File | 13_interface/0x45b6d8_BudgetAllocationDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1980 |
| Rules |  |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Budget Allocation dialog 14200) |
| Returns | none (eax is left holding the placing routine's result) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45b705 BudgetAllocationDialogProcedure |
| Data | dialogs.json#dialogs.14200 |
| Tests |  |

## What it does

Initializes the Budget Allocation dialog (14200): it only places it, centered across and in the upper third of the screen; nothing in the panels is filled.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45b6d8-0x45b6d9
DialogPlaceCenteredUpperThird 0x441339(argument 1)     # the Budget Allocation dialog (14200); nothing else is set up ; 0x45b6db-0x45b6de
frame pop ebp; ret 4 ; 0x45b6e3-0x45b6e4
```
