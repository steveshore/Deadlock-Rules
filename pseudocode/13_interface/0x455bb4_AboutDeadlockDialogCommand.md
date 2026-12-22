# 0x455bb4 AboutDeadlockDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455bb4 |
| Name | AboutDeadlockDialogCommand |
| Range | 0x455bb4-0x455bcb 23 sha256:203be1170c26e61854438092c4fde09d547e6ca47cfb6a933a3afdd305e77d0c |
| System | 13 |
| File | 13_interface/0x455bb4_AboutDeadlockDialogCommand.md |
| Status | written |
| Build order | 0 |
| Tracker | 1904 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (About Deadlock, template 10000); command:u32@[ebp+0xc] (the whole wParam) |
| Returns | none (eax is left as the last step left it; the caller does not read it) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4659a7 |
| Called by | 0x455bcb AboutDeadlockDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

The command step of About Deadlock (10000): OK (1, the whole wParam compared, so the notification code must be 0) ends the dialog with 1. Every other command, Esc and the close box included, does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455bb4-0x455bb5
if argument 2 == 1     # OK: the whole wParam is compared, so the notification code in its high 16 bits must be 0 (a button click) ; 0x455bb7-0x455bbb
    EndDialog 0x4659a7(argument 1 dialog, 1) ; 0x455bbd-0x455bc2
end
frame pop ebp; ret 8 ; 0x455bc7-0x455bc8
```
