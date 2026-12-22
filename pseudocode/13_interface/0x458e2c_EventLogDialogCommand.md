# 0x458e2c EventLogDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458e2c |
| Name | EventLogDialogCommand |
| Range | 0x458e2c-0x458e5e 50 sha256:8bb8aae99ca264c5619cdb94e1b3136fb2cfc25441f19a4dc87ca89e3a9b34a1 |
| System | 13 |
| File | 13_interface/0x458e2c_EventLogDialogCommand.md |
| Status | written |
| Build order | 6 |
| Tracker | 1944 |
| Rules | F37.7; UI U7.1 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] (the Event Log dialog's window); command:u32@[ebp+0xc] (wParam of WM_COMMAND: control id in the lower 16 bits, notification code in the upper 16 bits); control:u32@[ebp+0x10] (lParam, not read) |
| Returns | none (eax holds what the last call left, or wParam when no control matched) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4659a7; 0x43b9d9 HelpDialogOpenAtEntry |
| Called by | 0x458f68 EventLogDialogProcedure |
| Data | none |
| Tests |  |

## What it does

The Event Log dialog's command step (UI U7.1): OK (1) or Cancel (2) ends the dialog with the whole wParam as its result, Advice (9) opens the help at topic 8 (Events) owned by the dialog, and any other control, list 6 included, does nothing. Only the lower 16 bits of wParam is tested.

## How it is used

Called by the Event Log dialog procedure 0x458f68 for WM_COMMAND (0x111, at 0x458fce), which then returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp     # code.asm decodes these two from 0x458e2b and shows 0x458e2e as "in al,dx"; the bytes are 55 8b ec ; 0x458e2c-0x458e2d
u32 command = argument 2     # wParam of WM_COMMAND: control id in the lower 16 bits, notification code in the upper 16 bits ; 0x458e2f
u32 id_less_one = command                                    ; 0x458e32
id_less_one = id_less_one - 1                                ; 0x458e34
if trunc16(id_less_one) < 2 (unsigned)     # sub dx, 2 borrows: the lower 16 bits of wParam is 1 (OK) or 2 (Cancel); the upper 16 bits is not looked at ; 0x458e35-0x458e39
    EndDialog 0x4659a7(argument 1, command)     # the dialog closes with the whole wParam as its result ; 0x458e43-0x458e47
    go to done                                               ; 0x458e4c
end
if trunc16(id_less_one) - 2 - 6 != 0, go to done     # the lower 16 bits of wParam is not 9 (Advice): any other control, list 6 and its notifications included, does nothing ; 0x458e3b-0x458e41
HelpDialogOpenAtEntry 0x43b9d9(argument 1, 8, -1)     # Advice: owned by the Event Log dialog; topic 8 Events, the topic itself ; 0x458e4e-0x458e55
done: frame pop ebp; ret 0xc                                 ; 0x458e5a-0x458e5b
```
