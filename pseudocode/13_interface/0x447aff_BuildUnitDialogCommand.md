# 0x447aff BuildUnitDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447aff |
| Name | BuildUnitDialogCommand |
| Range | 0x447aff-0x447c37 312 sha256:16c7274eef15ba2168cfeb4d09303f603491a22a8f42bb1c491d142d6549843a |
| System | 13 |
| File | 13_interface/0x447aff_BuildUnitDialogCommand.md |
| Status | written |
| Build order | 12 |
| Tracker | 1585 |
| Rules | UI U6.3; F37.12 + B8 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Build Unit dialog window 12700 in its unit-queue use); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the lower 16 bits, notification code in the upper 16 bits) |
| Returns | none (eax holds what the last call left; the procedure 0x447db0 returns 1) |
| Reads | 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1900:ptr text '%d Labor' (passed as the Advice text, one slot before the help text 0x4a1904); 0x480890:u32 build_unit_show_all, the Show All Units flag; 0x57499c:ptr build_unit_building, the building record of the Build Unit dialog (set by 0x4479df); 0x481b6c:picture record of the Oolan's Advice boxes, passed as the fifth argument of the message box 0x45a5fc (the address is used as a number) |
| Writes | 0x480890:u32 build_unit_show_all, the Show All Units flag (switched between 0 and 1) |
| Random | none |
| Calls | 0x4659f5; 0x4477f8 BuildUnitDialogDetailsShow; 0x44d4b6 TutorialLastMessageShowAgain; 0x4659a7; 0x45a5fc MessageBoxShow; 0x4479df BuildUnitDialogListFill |
| Called by | 0x447db0 BuildUnitDialogProcedure |
| Data | strings.json#tables.string_pointers; sprite_groups.json#group_014_frames; dialogs.json#dialogs; units.csv |
| Tests |  |

## What it does

Handles the buttons and list of Build Unit 12700: any list notification but a double-click fills the details side for the selected row's unit type (-1 with none, 0x4477f8); OK or a double-click closes the box with the selected unit type (-1 with none), with no payment check; Cancel closes it with -1; Advice shows an Oolan's Advice box whose text is '%d Labor' (the pointer slot one before the help text); Show All Units switches the flag 0x480890 and fills the list again for the same building. While the tutorial runs, a pick is refused at every step but 19 and at step 19 every type but the Colonizer (24), and Cancel is refused at every step; a refusal shows the current tutorial message again and leaves the box open.

## How it is used

Called by the dialog procedure 0x447db0 for WM_COMMAND; the type returned by EndDialog goes to Add Unit.. in 12500 (0x4575e5), which queues only a type from 1 to 24 and, in the tutorial, marks the step's action done (0x499c30 = 1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x447aff-0x447b03
u32 command_word = argument 2     # WM_COMMAND wParam: control id in the lower 16 bits, notification code in the upper 16 bits ; 0x447b04
ptr dialog = argument 1     # the Build Unit dialog window 12700 ; 0x447b07
u32 control = zx16(trunc16(command_word)) ; 0x447b0a
if control > 0x10 (unsigned), go to done ; 0x447b0d-0x447b10
# switch on control through the index table 0x447b23 (17 bytes) and the jump table 0x447b34 (6 entries): 1 -> ok, 2 -> cancel, 6 -> list, 9 -> advice, 16 -> show_all, every other id 0 to 16 -> done
u8 jump_index = u8[0x447b23 + control], then go to jump table 0x447b34[jump_index] ; 0x447b16-0x447b1c

# control 6, the unit type list
list: u16 notification = trunc16(command_word >> 16 (unsigned)) ; 0x447b4c-0x447b4f
if notification == 2, go to ok     # LBN_DBLCLK: a double-click acts as OK ; 0x447b53-0x447b57
i32 shown_type = -1 ; 0x447b59
i32 row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x188, 0, 0)     # LB_GETCURSEL: the selected row, -1 with none ; 0x447b5c-0x447b68
if row >= 0 (signed) ; 0x447b6d-0x447b6f
    shown_type = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x199, row, 0)     # LB_GETITEMDATA: the row's unit type ; 0x447b71-0x447b81
end
BuildUnitDialogDetailsShow 0x4477f8(dialog, shown_type)     # every list notification but a double-click refills the details side ; 0x447b83-0x447b85
go to done ; 0x447b8a

# control 1, OK (also a double-click in the list)
ok: i32 unit_type = -1 ; 0x447b8f
row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x188, 0, 0)     # LB_GETCURSEL: the selected row, -1 with none ; 0x447b92-0x447b9e
if row >= 0 (signed) ; 0x447ba3-0x447ba5
    unit_type = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x199, row, 0)     # LB_GETITEMDATA: the row's unit type ; 0x447ba7-0x447bb7
end
if u32[0x499c20] tutorial_runs != 0 ; 0x447bb9-0x447bc0
    if u32[0x499c34] current_tutorial_step != 0x13     # step 19 is the only step where a pick is allowed ; 0x447bc2-0x447bca
        TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current tutorial message is shown again; the box stays open ; 0x447bd8
        go to done ; 0x447bdd
    end
    if unit_type != 0x18     # at step 19 only the Colonizer (unit type 24) may be picked ; 0x447bcc-0x447bcf
        TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current tutorial message is shown again; the box stays open ; 0x447bd1
        go to done ; 0x447bd6
    end
end
EndDialog 0x4659a7(dialog, unit_type)     # the picked unit type, -1 with no row selected; no payment check here (the queue makes it, B8) ; 0x447bdf-0x447be1
go to done ; 0x447be6

# control 2, Cancel
cancel: if u32[0x499c20] tutorial_runs != 0 ; 0x447be8-0x447bef
    TutorialLastMessageShowAgain 0x44d4b6()     # refused at every tutorial step: the current message is shown again; the box stays open ; 0x447bf1
    go to done ; 0x447bf6
end
EndDialog 0x4659a7(dialog, -1)     # closed with nothing picked ; 0x447bf8-0x447bfb
go to done ; 0x447c00

# control 9, Advice
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1900] "%d Labor", 4, 0, 0x481b6c)     # title, text, buttons 4, advice 0, picture record of the Oolan's Advice boxes; the text slot is one before the help text slot 0x4a1904, so the box shows "%d Labor" ; 0x447c02-0x447c17
go to done ; 0x447c1c

# control 16, Show All Units
show_all: u32[0x480890] build_unit_show_all = u32[0x480890] xor 1 ; 0x447c1e
BuildUnitDialogListFill 0x4479df(dialog, u32[0x57499c] build_unit_building)     # list again with the new filter for the same building; the fill also sets the check box ; 0x447c25-0x447c2c
done: frame pop esi; pop ebx; pop ebp; ret 8 ; 0x447c31-0x447c34
```
