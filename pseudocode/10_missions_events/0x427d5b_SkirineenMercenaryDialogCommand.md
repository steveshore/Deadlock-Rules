# 0x427d5b SkirineenMercenaryDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427d5b |
| Name | SkirineenMercenaryDialogCommand |
| Range | 0x427d5b-0x427f24 457 sha256:270dcde0c31cfbc94e4ad22781fce8d645790f3c3ee5aa12964fa9b9cca1133b |
| System | 10 |
| File | 10_missions_events/0x427d5b_SkirineenMercenaryDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 895 |
| Rules | F14.1 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the mercenary dialog 12700); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the lower 16 bits, notification in the upper 16) |
| Returns | none (eax is left as the last call left it; the dialog procedure 0x427f24 returns 1) |
| Reads | 0x4bf890:u32 open mercenary offer list (8-byte entries, room for 16): + 0 offer number; 0x47826c:u32 mercenary table + 4 unit type (36-byte records from 0x478268); 0x47fa78:ptr local player record; local player record + 0xc (i32 treasury); 0x4bf760:i32 price of the mercenary being bought; 0x4a13f0:ptr text 'Not Enough Credits'; 0x4a13f4:ptr text 'Unfortunately, you cannot afford our price for that unit. ...'; 0x4a13f8:ptr text 'Nowhere To Place Unit'; 0x4a13fc:ptr text 'That territory already has enough military units! ...'; 0x4a1408:ptr text 'Unit Purchase Cancelled'; 0x4a140c:ptr text 'Sale Cancelled.'; 0x481bec:message box picture record; 0x481b2c:message box picture record; 0x4dd8bc:u32 program handle |
| Writes | 0x4bf75c:u32 unit type of the mercenary being bought (read by the landing marks 0x427018); 0x4bf760:i32 price of the mercenary being bought (read only here); 0x57f63c:u32 Skirineen deal made flag (set to 1; cleared by 0x45dec3; no instruction reads it) |
| Random | none |
| Calls | 0x4659f5; 0x427b12 SkirineenMercenaryDialogOfferShow; 0x4659a7; 0x427a34 SkirineenMercenaryPrice; 0x45a5fc MessageBoxShow; 0x465ab5; 0x44628f SendSkirineenMercenaryPurchase; 0x427ad1 SkirineenMercenaryOfferRemove; 0x44c27b ToolbarReadoutsRefresh; 0x43b9d9 HelpDialogOpenAtEntry |
| Called by | 0x427f24 SkirineenMercenaryDialogProcedure |
| Data | strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Handles the controls of the Skirineen mercenary dialog 12700 (spec F14.1): a selection change in the offer list (6) shows the offer (0x427b12); Buy (1) or a double-click takes the selected offer, refuses with 'Not Enough Credits' when the local treasury is below the price (signed), else opens the landing dialog 9875 (0x427297): -1 shows 'Nowhere To Place Unit', -2 'Unit Purchase Cancelled', a territory sends and applies the purchase (0x44628f), removes the offer from the list (0x427ad1), refreshes the status panel and marks a deal made; Cancel (2) closes the dialog with -1; Advice (9) opens help topic 9, entry 3.

## How it is used

Called by the dialog procedure 0x427f24 for WM_COMMAND. Its own draws: none; the landing dialog it opens draws on the first generator in its initialization 0x427181 (1 in 5 for a Skirineen clip) and the purchase it sends reaches more callees; this covers the routine's own draws only.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (local: end result at [ebp - 4]); push ebx; push esi; push edi ; 0x427d5b-0x427d61
u32 command_word = argument 2     # the WM_COMMAND wParam: control id in the lower 16 bits, notification in the upper 16 ; 0x427d62
ptr dialog = argument 1     # the window of the mercenary dialog 12700 ; 0x427d65
u32 control = zx16(trunc16(command_word))                        ; 0x427d68
if control > 0x10 (unsigned), go to done                         ; 0x427d6b-0x427d6e
# switch on control through the index table 0x427d81 (17 bytes) and the jump table 0x427d92 (6 entries): 1 -> buy, 2 -> cancel, 6 -> list, 9 -> advice, every other id 0 to 16 -> done
u8 jump_index = u8[0x427d81 + control], then go to jump table 0x427d92[jump_index] ; 0x427d74-0x427d7a

# control 6, the offer list
list: u16 notification = trunc16(command_word >> 16 (unsigned)) ; 0x427daa-0x427dad
if notification == 2, go to buy     # LBN_DBLCLK: a double-click acts as Buy ; 0x427db1-0x427db5
i32 row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x188, 0, 0)     # LB_GETCURSEL of the list: the selected row, -1 with none ; 0x427db7-0x427dc3
SkirineenMercenaryDialogOfferShow 0x427b12(dialog, row)     # show the selected offer's unit type and price ; 0x427dc8-0x427dca
go to done                                                       ; 0x427dcf

# control 1, Buy (also a double-click in the list)
buy: i32 end_result = -1                                         ; 0x427dd4
i32 row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x188, 0, 0)     # LB_GETCURSEL: the selected row, -1 with none ; 0x427ddb-0x427dec
if row < 0 (signed)                                              ; 0x427dee-0x427df0
    EndDialog 0x4659a7(dialog, 0)     # nothing selected: the dialog closes ; 0x427df2-0x427df5
    go to done                                                   ; 0x427dfa
end
u32[0x4bf75c] = u32[0x47826c + u32[0x4bf890 + row * 8] * 36]     # unit type of the mercenary being bought (mercenary table + 4 of the entry's offer), read by the landing marks 0x427018 ; 0x427dff-0x427e10
u32[0x4bf760] = SkirineenMercenaryPrice 0x427a34(u32[0x47fa78], u32[0x4bf890 + row * 8])     # local player record; open mercenary offer list + 0 offer number ; 0x427e15-0x427e27
if i32[u32[0x47fa78] + 0xc] < i32[0x4bf760] (signed)     # the local player's treasury is below the price ; 0x427e2c-0x427e3a
    MessageBoxShow 0x45a5fc(u32[0x4a13f0], u32[0x4a13f4], 4, 0, 0x481bec)     # message box "Not Enough Credits", OK button, no advice, picture 0x481bec ; 0x427e3c-0x427e51
    EndDialog 0x4659a7(dialog, 0)                                ; 0x427e56-0x427e59
    go to done                                                   ; 0x427e5e
end
i32 territory_number = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x2693, dialog, 0x427297, 0)     # landing dialog 9875 over this dialog: the chosen territory, -1 none allowed, -2 canceled ; 0x427e63-0x427e7b
if territory_number == -1                                        ; 0x427e7d-0x427e80
    MessageBoxShow 0x45a5fc(u32[0x4a13f8], u32[0x4a13fc], 4, 0, 0x481b2c)     # message box "Nowhere To Place Unit": "That territory already has enough military units! ..." ; 0x427e82-0x427e97
    EndDialog 0x4659a7(dialog, 0)                                ; 0x427e9c-0x427e9f
    go to done                                                   ; 0x427ea4
end
if territory_number == -2                                        ; 0x427ea6-0x427ea9
    MessageBoxShow 0x45a5fc(u32[0x4a1408], u32[0x4a140c], 4, 0, 0x481b2c)     # message box "Unit Purchase Cancelled": "Sale Cancelled." ; 0x427eab-0x427ec0
    EndDialog 0x4659a7(dialog, 0)                                ; 0x427ec5-0x427ec8
    go to done                                                   ; 0x427ecd
end
SendSkirineenMercenaryPurchase 0x44628f(u32[0x47fa78], u32[0x4bf890 + row * 8], territory_number)     # sends command 42 and buys on this machine (0x427fc0) ; 0x427ecf-0x427edd
SkirineenMercenaryOfferRemove 0x427ad1(row)                      ; 0x427ee2-0x427ee3
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # refresh the status panel for the local player ; 0x427ee8-0x427eee
u32[0x57f63c] = 1     # a Skirineen deal was made (cleared by 0x45dec3; no instruction reads it) ; 0x427ef3
EndDialog 0x4659a7(dialog, end_result)     # end_result is still -1 ; 0x427efd-0x427f01
go to done                                                       ; 0x427f06

# control 2, Cancel
cancel: EndDialog 0x4659a7(dialog, -1)                           ; 0x427f08-0x427f0b
go to done                                                       ; 0x427f10

# control 9, Advice
advice: HelpDialogOpenAtEntry 0x43b9d9(dialog, 9, 3)     # the help: topic 9, entry 3 ; 0x427f12-0x427f17

done: frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # returns nothing; eax is left as the last call left it ; 0x427f1c-0x427f21
```
