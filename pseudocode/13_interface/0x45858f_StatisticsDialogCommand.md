# 0x45858f StatisticsDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45858f |
| Name | StatisticsDialogCommand |
| Range | 0x45858f-0x45866a 219 sha256:6c19bce6b43d5302b0d1e97d345bd32dacb9fbc696c68a812ad955113058ce8c |
| System | 13 |
| File | 13_interface/0x45858f_StatisticsDialogCommand.md |
| Status | written |
| Build order | 22 |
| Tracker | 1939 |
| Rules | F37.9 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Statistics dialog window); word_parameter:u32@[ebp+0xc] (wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none (eax holds the last call's result; the procedure 0x458d61 returns 1 whatever it holds) |
| Reads | 0x4af04c:u32 Statistics race filter (bit per race, boxes 10 to 16); 0x4af050:u32 Statistics view options (bit 0x1 View Territories, 0x2 View Buildings, 0x4 View Units, 0x10 View Research); 0x4a14a4:ptr text 'Colony Statistics Advice' (message box title); 0x4a14a8:ptr text 'Use this dialog box to look over your colony and anything you know about other colonies.' plus the double-click note (message box text); 0x481b6c:address picture record of the Oolan's Advice boxes, frame 9 of sprite group 014 (passed as the fifth argument of the message box 0x45a5fc; the address is used as a number) |
| Writes | 0x4af04c:u32 Statistics race filter (bit of box id - 10 turned over); 0x4af050:u32 Statistics view options (bit of box id - 18 turned over) |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow; 0x4584b5 StatisticsDialogListEntryOpen; 0x457fdd StatisticsDialogRaceBoxesTick; 0x45803b StatisticsDialogListFill; 0x457f9c StatisticsDialogKindBoxesTick |
| Called by | 0x458d61 StatisticsDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The Statistics dialog's (13400) WM_COMMAND handler, by control id through the index table 0x4585ae and the jump table 0x4585c5: OK (1) and Esc or the close box (2) end the dialog with the id; Advice (9) shows the Colony Statistics Advice box (OK only); a double-click (notification 2, LBN_DBLCLK) on the list (6) opens the entry (0x4584b5); a race box 10 to 16 turns over bit id - 10 of the race filter 0x4af04c and a view box 18, 19, 20 or 22 bit id - 18 of the view options 0x4af050, then the boxes are ticked again from the mask (0x457fdd or 0x457f9c) and the list filled again (0x45803b); every other id (0, 3 to 5, 7, 8, 17, 21, above 22) does nothing.

## How it is used

Called only by the Statistics dialog procedure 0x458d61 for WM_COMMAND (at 0x458df2). The boxes act on any notification code (no BN_CLICKED test), and the masks are kept between openings in a program run. Draw order: it draws nothing itself, and neither do 0x457fdd, 0x457f9c, 0x45803b and the message box; the list entry open 0x4584b5 gives its own draw order; while the Advice box is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45858f-0x458590
u32 word_parameter = argument 2     # wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits ; 0x458592
u32 control = zx16(trunc16(word_parameter))                      ; 0x458595
if control > 0x16 (unsigned), go to done     # ids above 22: nothing ; 0x458598-0x45859b
u8 case_index = u8[0x4585ae + control]     # index table 0x4585ae; the upper bits of the register stay 0 ; 0x4585a1
switch case_index (table 0x4585c5): case 0 -> done; case 1 -> view_box; case 2 -> race_box; case 3 -> advice; case 4 -> list; case 5 -> close     # by control id: 0, 3, 4, 5, 7, 8, 17, 21 done; 1, 2 close; 6 list; 9 advice; 10 to 16 race_box; 18, 19, 20, 22 view_box ; 0x4585a7
# table 0x4585ae, 23 bytes (index)
# table 0x4585c5, 24 bytes (jump)
close: EndDialog 0x4659a7(argument 1 dialog, zx16(trunc16(word_parameter)))     # OK (1) ends with 1; Esc and the close box (2) end with 2 ; 0x4585dd-0x4585e4
go to done                                                       ; 0x4585e9
advice: MessageBoxShow 0x45a5fc(u32[0x4a14a4] title "Colony Statistics Advice", u32[0x4a14a8] text "Use this dialog box to look over your colony and anything you know about other colonies.\n\nYou can also double click on buildings or units to directly give them orders.", 4 (OK), 0 (no advice), 0x481b6c picture record, frame 9 of sprite group 014)     # Advice (id 9) ; 0x4585eb-0x458600
go to done                                                       ; 0x458605
list: u16 notification = trunc16(word_parameter >> 16 (unsigned)) & 0xffff ; 0x458607-0x45860a
if notification == 2     # LBN_DBLCLK: a double-click on the list (control 6); every other notification does nothing ; 0x45860e-0x458612
    StatisticsDialogListEntryOpen 0x4584b5(argument 1 dialog) ; 0x458614-0x458617
end
go to done                                                       ; 0x45861c
race_box: u32 race_bit = 1 << (zx16(trunc16(word_parameter)) - 10)     # boxes 10 to 16, bits 0 to 6, one per race; any notification code ; 0x45861e-0x458629
u32[0x4af04c] = u32[0x4af04c] ^ race_bit     # Statistics race filter: the race's bit turned over ; 0x45862b
StatisticsDialogRaceBoxesTick 0x457fdd(argument 1 dialog)      ; 0x458631-0x458634
StatisticsDialogListFill 0x45803b(argument 1 dialog)           ; 0x458639-0x45863c
go to done                                                       ; 0x458641
view_box: u32 view_bit = 1 << (zx16(trunc16(word_parameter)) - 18)     # boxes 18, 19, 20, 22: bits 0x1 View Territories, 0x2 View Buildings, 0x4 View Units, 0x10 View Research; any notification code ; 0x458643-0x45864e
u32[0x4af050] = u32[0x4af050] ^ view_bit     # Statistics view options: the box's bit turned over ; 0x458650
StatisticsDialogKindBoxesTick 0x457f9c(argument 1 dialog)      ; 0x458656-0x458659
StatisticsDialogListFill 0x45803b(argument 1 dialog)           ; 0x45865e-0x458661
done: frame pop ebp; ret 8     # the caller returns 1 for WM_COMMAND whatever happened ; 0x458666-0x458667
```
