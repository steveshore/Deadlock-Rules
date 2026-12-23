# 0x43b7cf HelpDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b7cf |
| Name | HelpDialogCommand |
| Range | 0x43b7cf-0x43b971 418 sha256:c58135c4e0a29d1dc82d829a348133d10b3e93fa629dfe4720f8942a7aa0b2a5 |
| System | 13 |
| File | 13_interface/0x43b7cf_HelpDialogCommand.md |
| Status | written |
| Build order | 9 |
| Tracker | 1275 |
| Rules | F37.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Deadlock Help dialog 10300); command:u32@[ebp+0xc] (the WM_COMMAND wParam: low 16 bits the control id, high 16 bits the notification code) |
| Returns | none (eax holds what the last call left; the procedure 0x43b971 returns 1 itself); Done ends the dialog with the whole wParam as its result |
| Reads | 0x4dcec4:ptr help entry shown (set by 0x43b4d7); 0x4dceb8:u32 help dialog list 6 window (set by 0x43b795); help entry + 0xe (ptr children, 28-byte records), + 0x12 (ptr parent, 0 for the root), + 0x16 (i16 number of children, read on the parent), + 0x18 (i16 place among the parent's children) |
| Writes | 0x4dcec0:u32 picture panel window (set to 0 by Done before the dialog ends) |
| Random | none |
| Calls | 0x43b4d7 HelpDialogEntryShow; 0x465a73; 0x43b40e HelpDialogPicturePanelDraw; 0x4659a7 |
| Called by | 0x43b971 HelpDialogProcedure |
| Data | dialogs.json; strings.json#tables.help_tree |
| Tests |  |

## What it does

Handles the commands of the Deadlock Help dialog 10300 (F37.3): Previous (20) and Next (21) show the parent's child before or after the shown entry, wrapping round; Detail (22), a double click in list 6 and id 1 when the entry has children show the child selected in list 6; Overview (23), and id 1 otherwise, show the parent with the entry's row selected; a selection change in list 6 redraws the picture panel for the selected row (0x43b40e); Done (2) clears the picture panel window and ends the dialog. Every other id, 0 to 23 through the switch 0x43b806 or above 23, does nothing.

## How it is used

Called only by the help dialog's procedure 0x43b971 for WM_COMMAND. Draw order: it draws nothing itself; each command that shows an entry (Previous, Next, Detail, a double click, Overview, id 1) calls 0x43b4d7 once, which makes one first-generator draw in 0x42a970 (0x42a9e8) only when the new entry's clip number is 1353 (the root, reached by Overview from a topic, and the Help Button entry); 0x43b40e draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x43b7cf-0x43b7d0
u32 command = argument 2     # WM_COMMAND wParam: low 16 bits the control id, high 16 bits the notification code ; 0x43b7d2
u32 control = zx16(trunc16(command))                             ; 0x43b7d5
if control > 0x17 (unsigned), go to done                         ; 0x43b7d8-0x43b7db
# the control id picks a case through the 24-byte index table 0x43b7ee and the 8-entry jump table 0x43b806 (both in the code)
switch on control: 1 -> enter_key; 2 -> done_button; 6 -> list_notice; 20 -> previous; 21 -> next; 22 -> detail; 23 -> overview; 0, 3 to 5 and 7 to 19 -> done ; 0x43b7e1-0x43b7e7
# table 0x43b7ee, 24 bytes (index)
# table 0x43b806, 32 bytes (jump)

# << Previous (20): the parent's child before the shown entry; from the first child, the parent's last child
previous: if i16[u32[0x4dcec4] + 0x18] > 0 (signed)     # 0x4dcec4 help entry shown; + 0x18 its place among its parent's children ; 0x43b826-0x43b830
    i32 place = sx16(i16[u32[0x4dcec4] + 0x18]) - 1     # then past the else branch ; 0x43b832-0x43b83c
else
    place = sx16(i16[u32[u32[0x4dcec4] + 0x12] + 0x16]) - 1     # + 0x12 parent; parent + 0x16 number of children: the last child ; 0x43b83e-0x43b84a
end
HelpDialogEntryShow 0x43b4d7(u32[u32[u32[0x4dcec4] + 0x12] + 0xe] + place * 0x1c, 0)     # parent + 0xe children, 28-byte records; signed product, lower 32 bits kept; row 0 ; 0x43b84b-0x43b85f
go to done                                                       ; 0x43b864

# Next >> (21): the parent's child after the shown entry; from the last child, the first
next: place = sx16(i16[u32[0x4dcec4] + 0x18])                    ; 0x43b869-0x43b86e
if place < sx16(i16[u32[u32[0x4dcec4] + 0x12] + 0x16]) - 1 (signed) ; 0x43b872-0x43b882
    place = sx16(i16[u32[0x4dcec4] + 0x18]) + 1     # read again; then past the else branch ; 0x43b884-0x43b88e
else
    place = 0                                                    ; 0x43b890
end
HelpDialogEntryShow 0x43b4d7(u32[u32[u32[0x4dcec4] + 0x12] + 0xe] + place * 0x1c, 0)     # row 0 ; 0x43b892-0x43b8a6
go to done                                                       ; 0x43b8ab

# list 6 (6): a double click acts as Detail; a selection change redraws the picture panel
list_notice: if trunc16(command >> 16) == 2, go to detail     # LBN_DBLCLK ; 0x43b8b0-0x43b8be
if trunc16(command >> 16) != 1, go to done     # LBN_SELCHANGE; any other notification does nothing ; 0x43b8c0-0x43b8cb
i32 selected_row = SendMessageA 0x465a73(u32[0x4dceb8], 0x188, 0, 0)     # 0x4dceb8 help dialog list 6 window; LB_GETCURSEL ; 0x43b8d1-0x43b8e0
HelpDialogPicturePanelDraw 0x43b40e(u32[0x4dcec4], selected_row) ; 0x43b8e5-0x43b8ec
go to done                                                       ; 0x43b8f1

# Detail... (22): the child selected in list 6, when the shown entry has children
detail: i32 row = SendMessageA 0x465a73(u32[0x4dceb8], 0x188, 0, 0)     # LB_GETCURSEL; -1 (no selection) is not tested ; 0x43b8f3-0x43b902
if u32[u32[0x4dcec4] + 0xe] == 0, go to done     # + 0xe children ; 0x43b907-0x43b911
HelpDialogEntryShow 0x43b4d7(u32[u32[0x4dcec4] + 0xe] + row * 0x1c, 0)     # signed product, lower 32 bits kept; row 0 ; 0x43b913-0x43b924
go to done                                                       ; 0x43b929

# Overview... (23): the parent, with the shown entry's row selected in its list
overview: if u32[u32[0x4dcec4] + 0x12] == 0, go to done     # + 0x12 parent (0 for the root) ; 0x43b92b-0x43b934
HelpDialogEntryShow 0x43b4d7(u32[u32[0x4dcec4] + 0x12], sx16(i16[u32[0x4dcec4] + 0x18]))     # row = the entry's place + 0x18 ; 0x43b936-0x43b948
go to done                                                       ; 0x43b94d

# id 1 (IDOK; the template has no control 1): Detail when the shown entry has children, else Overview
enter_key: if u32[u32[0x4dcec4] + 0xe] != 0, go to detail       ; 0x43b94f-0x43b958
go to overview                                                   ; 0x43b95a

# Done (2, also Esc and the close box): forget the picture panel window and close the dialog
done_button: u32[0x4dcec0] = 0     # 0x4dcec0 picture panel window ; 0x43b95c-0x43b95e
EndDialog 0x4659a7(argument 1 dialog, command)     # the dialog's result is the whole wParam (2 with notification 0 in its high half) ; 0x43b964-0x43b968
done: frame pop ebp; ret 8                                       ; 0x43b96d-0x43b96e
```
