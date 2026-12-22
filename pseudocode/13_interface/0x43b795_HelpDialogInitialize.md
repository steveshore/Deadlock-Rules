# 0x43b795 HelpDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b795 |
| Name | HelpDialogInitialize |
| Range | 0x43b795-0x43b7cf 58 sha256:17b9fbe336d32982490ceb169a9f63f42202a6ce616b011c0f545dc4d64d989c |
| System | 13 |
| File | 13_interface/0x43b795_HelpDialogInitialize.md |
| Status | written |
| Build order | 9 |
| Tracker | 1274 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Deadlock Help dialog 10300); entry:ptr@[ebp+0xc] (the help entry to show first, 28-byte record: the WM_INITDIALOG long parameter, which 0x43b9d9 HelpDialogOpenAtEntry passes to DialogBoxParamA: the root 0x47f124, a topic entry of 0x47efd4 or one of a topic's children) |
| Returns | none (eax holds what 0x441339 left; the procedure 0x43b971 returns 1 itself) |
| Reads | none |
| Writes | 0x4dcebc:u32 help dialog window (the dialog); 0x4dceb8:u32 help dialog list 6 window (GetDlgItem of control 6); 0x4dcec0:u32 picture panel window (148 x 148, made by 0x43b6f0; 0 when it cannot be made) |
| Random | none |
| Calls | 0x465a61; 0x43b6f0 PicturePanelWindowMake; 0x43b4d7 HelpDialogEntryShow; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x43b971 HelpDialogProcedure |
| Data | dialogs.json; strings.json#tables.help_tree |
| Tests |  |

## What it does

Sets up the Deadlock Help dialog 10300 on WM_INITDIALOG (F37.3, UI U6.2 .140365): keeps the dialog window and its list 6, makes the picture panel window in frame 43 (0x43b6f0), shows the entry passed at row 0 (0x43b4d7) and places the dialog centered in the upper third of the screen (0x441339).

## How it is used

Called only by the help dialog's procedure 0x43b971 for WM_INITDIALOG, with the entry that HelpDialogOpenAtEntry 0x43b9d9 passed. Draw order: it draws nothing itself; the one possible draw is the first generator's in 0x42a970 (0x42a9e8), reached through 0x43b4d7 only when the entry's clip number is 1353 (the root and the Help Button entry); 0x43b6f0, 0x43b40e, 0x454851 and 0x441339 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43b795-0x43b798
ptr dialog = argument 1     # the Deadlock Help dialog 10300     ; 0x43b799
u32[0x4dcebc] = dialog     # 0x4dcebc help dialog window        ; 0x43b79c
u32[0x4dceb8] = GetDlgItem 0x465a61(dialog, 6)     # 0x4dceb8 help dialog list 6 window ; 0x43b7a2-0x43b7aa
u32[0x4dcec0] = PicturePanelWindowMake 0x43b6f0(dialog)     # 0x4dcec0 picture panel window, 148 x 148, in frame 43 (0 when it cannot be made) ; 0x43b7af-0x43b7b5
HelpDialogEntryShow 0x43b4d7(argument 2 entry, 0)     # the entry passed to DialogBoxParamA by 0x43b9d9; row 0 ; 0x43b7ba-0x43b7bf
DialogPlaceCenteredUpperThird 0x441339(dialog)                 ; 0x43b7c4-0x43b7c5
frame pop ebx; pop ebp; ret 8                                  ; 0x43b7ca-0x43b7cc
```
