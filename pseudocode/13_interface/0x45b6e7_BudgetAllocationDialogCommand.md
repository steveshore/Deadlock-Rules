# 0x45b6e7 BudgetAllocationDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b6e7 |
| Name | BudgetAllocationDialogCommand |
| Range | 0x45b6e7-0x45b705 30 sha256:5d7e313f0799f73a183c65a13b302d410aeea5a681653100918f118a146a5bec |
| System | 13 |
| File | 13_interface/0x45b6e7_BudgetAllocationDialogCommand.md |
| Status | written |
| Build order | 0 |
| Tracker | 1981 |
| Rules | F37.9 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Budget Allocation dialog window); command:u32@[ebp+0xc] (the WM_COMMAND wParam: control id in the lower 16 bits, notification code in the upper 16) |
| Returns | none (eax holds the command 16-bit value or what EndDialog returned) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4659a7 |
| Called by | 0x45b705 BudgetAllocationDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Command handler of the Budget Allocation dialog (14200): when the lower 16 bits of the command are 1 (OK) or 2 (Cancel) it closes the dialog with EndDialog, the whole command 16-bit value as the result; every other control does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x45b6e7-0x45b6e8
u32 command = argument 2     # the WM_COMMAND wParam: control id in the lower 16 bits ; 0x45b6ea
if trunc16(command - 1) < 2 (unsigned)     # the lower 16 bits are 1 (OK) or 2 (Cancel) ; 0x45b6ed-0x45b6f6
    EndDialog 0x4659a7(argument 1, command)     # dialog, result the whole command 16-bit value ; 0x45b6f8-0x45b6fc
end
frame pop ebp; ret 8                                         ; 0x45b701-0x45b702
```
