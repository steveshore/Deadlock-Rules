# 0x457318 BuildingProductionDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457318 |
| Name | BuildingProductionDialogCommand |
| Range | 0x457318-0x4578e6 1486 sha256:d9f5da20875b12e9616db306e46a5693e14d0f196fcd29c10fbe5e319ecea22e |
| System | 13 |
| File | 13_interface/0x457318_BuildingProductionDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1926 |
| Rules | B3; B8; F37.12 (.417751) + B5; B15 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window handle of Building Production 12500 or 12600); command:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits, which is ignored; passed whole to EndDialog by OK and Cancel) |
| Returns | none (eax holds what the last call or instruction left; the procedure 0x457aaa returns 1 for WM_COMMAND) |
| Reads | 0x57eb40:ptr building record of the Building Production screen (read again at each use); 0x57eb3c:ptr territory record of that building; 0x57e9d0:u32 running bit of the dialog (4 or 1 switched on, 0 shut down); 0x57e9f8-0x57eb0c:snapshot of the building record taken at opening (0x114 bytes, copied back by Cancel); 0x57e9fc:address base of the bar control window handles, 0x57e9fc + 4 x control id 73 to 77 = 0x57eb20 to 0x57eb30, window handles of bar controls 0 to 4 (the address is used as a number); 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x577f7c:ptr territory of the settlement view; 0x47fa78:ptr local player record; 0x4dd8bc:u32 program handle; 0x498540:ptr unit table + 0 name text (24-byte rows, by unit type); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a121c:ptr text "Distribute your production between the available tasks by clicking and dragging the blue bars..." (Advice); 0x4a1220:ptr text "Oolans Advice" (title of the full-queue box); 0x4a1224:ptr text "Only four units may be queued in a building at one time..."; 0x4a1228:ptr text "You may not queue units in a building which is either shut down or under construction."; 0x4a122c:ptr text "You must have a unit in the build queue selected before you can delete one."; 0x4a1230:ptr format text "Do you want to remove this %s from the build queue?"; 0x4a1234:ptr text "Remove Unit From Queue" (title); 0x4a1238:ptr text "You must select a unit before you may delete it."; 0x481b6c:address picture record of the Oolan's Advice boxes, passed as the message box's fifth argument (the address is used as a number); 0x481bac:address frame record 13 of sprite group 014, passed as the message box's fifth argument (the address is used as a number); building + 0x2 (u16 flags: 0x2 all materials in, 0x8 circular queue, 0x100 << bar lock bits), + 0x8 (i16 territory number), + 0x14 (u16 labor left), + 0x18 (i8 workers, read as the food share at tutorial step 34 when the building has no food bar), + 0x19 (5 x i8 bar shares), + 0x1d (i8 fifth bar share), + 0x23 (4 x i8 unit types of the queue places; + 0x26 the fourth place), + 0x28 (4 x u16 queue labor left), + 0x5c (4 x 11 x u32 materials gathered for the queue places) |
| Writes | 0x57ea1b:u8 snapshot + 0x23, unit types of queue places 0 to 3 (Cancel, from the building); 0x57ea20:u16 snapshot + 0x28, labor left of queue places 0 to 3 (Cancel); 0x57ea54:u32 snapshot + 0x5c, materials gathered for queue places 0 to 3 (4 x 11 x u32, Cancel); 0x57e9d0:u32 running bit of the dialog (Cancel: flags & 4 of the restored building; Shut Down: toggled between 0 and 1); 0x499c30:u32 tutorial step action done (1 at steps 20 and 34 on OK with the bar set, and at step 19 when Build Unit returns a type); 0x57eb44:i32 shares of bars 0 to 4 before the change (5 x i32, before the fifth bar is raised to 50); building + 0 to + 0x114 (the whole record from the snapshot, on Cancel); building + 0x2 (u16 flags: bit 0x4 from the running bit on OK and Cancel, bit 0x8 by Circular Queue, bits 0x100 << bar by the lock boxes); building + 0x10 (u16 launch ocean, by Set Port..); shares (local, 4 x i32 bar shares 0 to 3 for command 25); question_text (local, 256 bytes) |
| Random | none |
| Calls | 0x44d4b6 TutorialLastMessageShowAgain; 0x45f2dc; 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x445cb7 SendBuildingBarShares; 0x445d30 SendBuildingSettings; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x44ac60 SettlementViewSpritesCreate; 0x44a66f SettlementViewDraw; 0x4659a7; 0x45a5fc MessageBoxShow; 0x465ab5; 0x445b6b SendQueueUnit; 0x456f53 BuildingProductionDialogUnitQueueListFill; 0x44c27b ToolbarReadoutsRefresh; 0x425168 MapAreaRedraw; 0x45692e BarShareSetOnProductionScreen; 0x4659f5; 0x461e8c; 0x445c07 SendRemoveUnitFromQueue; 0x457093 BuildingProductionDialogBarRowsFill; 0x45719c BuildingProductionDialogLaborAndEnergyTextShow; 0x465929; 0x456fac BarShareForOutputStep; 0x465a61 |
| Called by | 0x457aaa BuildingProductionDialogProcedure |
| Data | strings.json#tables.string_pointers; dialogs.json#dialogs; dialogs.json#message_box; sprite_groups.json#group_014_frames; units.csv |
| Tests |  |

## What it does

Handles the commands of Building Production 12500 and 12600 (spec B3, B5, B8, B15): OK writes the running bit into flag 0x4, sends the shares of bars 0 to 3 (command 25) and the settings (command 26), runs the territory's automatic assignment, redraws the settlement view when it shows the building's territory and closes the box with the command 16-bit value; Cancel first copies the building's unit queue into the snapshot taken at opening and the snapshot back over the building, then does what OK does. Add Unit.. (refused for a building with labor left, without all materials or with Shut Down ticked) queues the type Build Unit 12700 returns (1 to 24; refused when the fourth place is taken) and raises a fifth bar below 50 to 50; Delete Unit removes the selected queue place after an OK/Cancel question; Circular Queue, the lock boxes 73 to 77 and Set Port.. (9875) write into the building at once, Shut Down 78 toggles only the running bit, minus 53 to 57 and plus 63 to 67 move a share by one output step, and Advice shows the bars help. In the tutorial OK goes on only at step 20 (a Colonizer in the first queue place and the fifth bar at 100) or step 34 (the food bar at 100), Add Unit.. only at step 19, and Cancel and Delete Unit never; a refusal shows the current tutorial message again.

## How it is used

Called only by the Building Production procedure 0x457aaa for WM_COMMAND (0x111, at 0x457b37), which then returns 1; the box is opened by 0x433f8f. Draw order: this routine draws nothing itself. On OK and Cancel, when the building's territory is the one the settlement view shows, SettlementViewSpritesCreate 0x44ac60 draws, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) draws once for each random script entry (0x421d17) in sprite-list order (all first generator); SettlementViewDraw 0x44a66f draws none. After Add Unit.. and Delete Unit, ToolbarReadoutsRefresh 0x44c27b draws none (its colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast, spec .344005), then MapAreaRedraw 0x425168 makes in the settlement view the same draws of 0x44ac60, in the isometric world view at most one first-generator draw of the music tick 0x44f5a3 (only when a track ends during the drawing), and none in the top-down world view. The senders 0x445cb7, 0x445d30, 0x445b6b and 0x445c07 and the assignment 0x4281d3 draw none (0x446945 waits and pumps only for a computer player). While this box or a box it opens (Build Unit 12700, Select Ship Launch Site 9875, the message boxes, the tutorial message) is open, the main window's timer keeps running the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffef0; push ebx; push esi     # 272 bytes of locals: shares (4 x i32 at [ebp - 0x10]) and question_text (256 bytes at [ebp - 0x110]) ; 0x457318-0x457322
// u32[0x57eb40] is the building record of the Building Production screen, read again from memory at each use
u32 command = argument 2     # WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits ; 0x457323
i32 control_id = zx16(trunc16(command))                      ; 0x457326
if control_id > 13 (signed), go to above_13                  ; 0x457329-0x45732c
if control_id == 13, go to circular_queue     # the same comparison ; 0x45732e
if control_id > 12 (unsigned), return     # never true here: control_id is 0 to 12 ; 0x457334-0x457337
switch control_id (table 0x457344): 1 -> ok; 2 -> cancel; 9 -> advice; 11 -> add_unit; 12 -> delete_unit; 0, 3 to 8 and 10 -> return ; 0x45733d
# table 0x457344, 52 bytes (jump)
above_13: if control_id >= 63 (signed), go to above_62       ; 0x457378-0x45737b
if control_id == 14, go to set_port     # control_id - 14 == 0 ; 0x45737d-0x457380
if control_id - 53 < 5 (unsigned), go to minus_button     # ids 53 to 57: (control_id - 14 - 39) - 5 borrows ; 0x457386-0x45738c
return     # jumps to the frame exit                         ; 0x457392
above_62: if control_id - 63 < 5 (unsigned), go to plus_button     # ids 63 to 67 ; 0x457397-0x45739d
if control_id - 73 < 5 (unsigned), go to lock_box     # ids 73 to 77: (control_id - 63 - 5 - 5) - 5 borrows ; 0x4573a3-0x4573a9
if control_id == 78, go to shut_down     # control_id - 78 == 0, the same subtraction ; 0x4573af
return     # jumps to the frame exit                         ; 0x4573b5

# Cancel (2, also Esc and the close box)
cancel: if u32[0x499c20] != 0     # tutorial runs: Cancel is refused at every step ; 0x4573ba-0x4573c1
    TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x4573c3
    return     # jumps to the frame exit                     ; 0x4573c8
end
// keep the unit queue as it is now: copy the building's queue fields into the snapshot before the snapshot is put back
i32 place = 0                                                ; 0x4573cd
while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x457418-0x45741b
    u8[0x57ea1b + place] = u8[u32[0x57eb40] + 0x23 + place]     # snapshot + 0x23: unit type of queue place 0 to 3 ; 0x4573cf-0x4573d9
    u16[0x57ea20 + place * 2] = u16[u32[0x57eb40] + 0x28 + place * 2]     # snapshot + 0x28: labor left of the queue place ; 0x4573df-0x4573ea
    i32 item = 0                                             ; 0x4573f2
    while item < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x457412-0x457415
        u32[0x57ea54 + place * 44 + item * 4] = u32[u32[0x57eb40] + 0x5c + place * 44 + item * 4]     # snapshot + 0x5c: materials gathered for the queue place; place * 11 signed, lower 32 bits kept, then * 4 ; 0x4573f4-0x45740e
        item = item + 1                                      ; 0x457411
    end
    place = place + 1                                        ; 0x457417
end
call 0x45f2dc(u32[0x57eb40], 0x57e9f8, 0x114)     # C runtime memory copy (destination, source, count): the 0x114-byte snapshot taken at opening back over the building record ; 0x45741d-0x457432
u32[0x57e9d0] = u16[u32[0x57eb40] + 0x2] & 4     # running bit of the dialog again from the restored flags: 4 switched on, 0 shut down ; 0x457435-0x457441
// Cancel then goes on as OK does

# OK (1)
ok: if u32[0x499c20] != 0     # tutorial runs                ; 0x457446-0x45744d
    u32 step = u32[0x499c34]     # current tutorial step     ; 0x457453
    if step == 20     # step - 20 == 0                       ; 0x457458-0x45745b
        if sx8(i8[u32[0x57eb40] + 0x23]) == 24 and sx8(i8[u32[0x57eb40] + 0x1d]) == 100     # the first queue place holds a Colonizer and the fifth bar (Build Units) is at 100 ; 0x457464-0x45747e
            u32[0x499c30] = 1     # tutorial step action done; then on to the shares below ; 0x457480-0x45748a
        else
            TutorialLastMessageShowAgain 0x44d4b6()          ; 0x45748c
            return     # jumps to the frame exit             ; 0x457491
        end
    else if step == 34     # step - 20 - 14 == 0             ; 0x45745d-0x457460
        i32 food_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(u32[0x57eb40], 0xc)     # the first bar of kind 0xc (food), or -1 ; 0x457496-0x45749e
        if sx8(i8[u32[0x57eb40] + 0x19 + food_bar]) == 100     # that bar's share; with no food bar (-1) this reads +0x18, the workers ; 0x4574a3-0x4574b1
            u32[0x499c30] = 1     # tutorial step action done; then on to the shares below ; 0x4574b3-0x4574bd
        else
            TutorialLastMessageShowAgain 0x44d4b6()          ; 0x4574bf
            return     # jumps to the frame exit             ; 0x4574c4
        end
    else
        TutorialLastMessageShowAgain 0x44d4b6()     # OK is refused at every other step ; 0x457462, 0x4574c9
        return     # jumps to the frame exit                 ; 0x4574ce
    end
end
i32 bar = 0                                                  ; 0x4574d3
while bar < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4574e5-0x4574e8
    i32 shares[bar] = sx8(i8[u32[0x57eb40] + 0x19 + bar])     # shares of bars 0 to 3 (the fifth bar gets the rest, B3) ; 0x4574d5-0x4574e0
    bar = bar + 1                                            ; 0x4574e4
end
if u32[0x57e9d0] != 0     # running bit of the dialog        ; 0x4574ea-0x4574f1
    u16[u32[0x57eb40] + 0x2] = u16[u32[0x57eb40] + 0x2] | 4     # flag 0x4 switched on ; 0x4574f3-0x4574fd
else
    u16[u32[0x57eb40] + 0x2] = u16[u32[0x57eb40] + 0x2] & 0xfffb     # switched off (shut down) ; 0x4574ff-0x457504
end
SendBuildingBarShares 0x445cb7(u32[0x57eb3c], u32[0x57eb40], address of shares)     # command 25; 0x57eb3c territory record of that building ; 0x457509-0x457519
SendBuildingSettings 0x445d30(u32[0x57eb3c], u32[0x57eb40])     # command 26: flags 16-bit value and launch ocean ; 0x45751e-0x45752a
TerritoryWorkersAssignAutomatically 0x4281d3(u32[0x57eb3c])     # B13 ; 0x45752f-0x457535
if u32[0x57eb3c] == u32[0x577f7c]     # the building's territory is the one the settlement view shows ; 0x45753a-0x457545
    SettlementViewSpritesCreate 0x44ac60()                   ; 0x457547
    SettlementViewDraw 0x44a66f()                            ; 0x45754c
end
EndDialog 0x4659a7(dialog = argument 1, command)     # the box's result is the whole command 16-bit value (1 for OK, 2 for Cancel); the opener does not read it ; 0x457551-0x457555
return     # jumps to the frame exit                         ; 0x45755a

# Advice (9)
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a121c] "Distribute your production between the available tasks by clicking and dragging the blue bars. ...", 4 (buttons: OK), 0 (help), 0x481b6c (picture record of the Oolan's Advice boxes)) ; 0x45755f-0x457574
return     # jumps to the frame exit                         ; 0x457579

# Add Unit.. (11)
add_unit: if u32[0x499c20] != 0 and u32[0x499c34] != 19     # tutorial runs and the step is not 19 (step - 19 != 0) ; 0x45757e-0x45758f
    TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x457591
    return     # jumps to the frame exit                     ; 0x457596
end
if u16[u32[0x57eb40] + 0x14] != 0 or (u8[u32[0x57eb40] + 0x2] & 2) == 0 or u32[0x57e9d0] == 0, go to not_allowed     # labor left (under construction), not all materials in, or Shut Down ticked in the box (not yet saved) ; 0x45759b-0x4575c1
i32 unit_type = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 12700 (0x319c), dialog, 0x447db0, u32[0x57eb40])     # Build Unit (BuildUnitDialogProcedure 0x447db0): the unit type picked, -1 for none or Cancel ; 0x4575c7-0x4575e0
if unit_type < 1 (signed) or unit_type >= 25 (signed), return     # only types 1 to 24 go on ; 0x4575e5-0x4575f1
if u32[0x499c20] != 0     # tutorial runs (step 19 here)     ; 0x4575f7-0x4575fe
    u32[0x499c30] = 1     # tutorial step action done        ; 0x457600
end
if u8[u32[0x57eb40] + 0x26] != 0     # the fourth queue place is taken ; 0x45760a-0x457614
    MessageBoxShow 0x45a5fc(u32[0x4a1220] "Oolans Advice", u32[0x4a1224] "Only four units may be queued in a building at one time. ...", 4 (buttons: OK), 0 (help), 0x481b6c (picture record of the Oolan's Advice boxes)) ; 0x457616-0x45762b
    return     # jumps to the frame exit                     ; 0x457630
end
SendQueueUnit 0x445b6b(u32[0x57eb3c], u32[0x47fa78], u32[0x57eb40], unit_type)     # command 23, local player record; the result (-1 or a failed payment) is not tested ; 0x457635-0x457648
BuildingProductionDialogUnitQueueListFill 0x456f53(dialog)   ; 0x45764d-0x457650
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])               ; 0x457655-0x45765b
MapAreaRedraw 0x425168()                                     ; 0x457660
if sx8(i8[u32[0x57eb40] + 0x1d]) < 50 (signed)     # the fifth bar's share ; 0x457665-0x457671
    i32 saved_bar = 0                                              ; 0x457677
    while saved_bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45768c-0x45768f
        i32[0x57eb44 + saved_bar * 4] = sx8(i8[u32[0x57eb40] + 0x19 + saved_bar])     # shares of bars 0 to 4 before the change ; 0x457679-0x457684
        saved_bar = saved_bar + 1                                        ; 0x45768b
    end
    BarShareSetOnProductionScreen 0x45692e(dialog, 4, 50)     # raise the fifth bar to 50 (B8) ; 0x457691-0x457698
end
return     # jumps to the frame exit                         ; 0x45769d
not_allowed: MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1228] "You may not queue units in a building which is either shut down or under construction.", 4 (buttons: OK), 0 (help), 0x481bac (frame record 13 of sprite group 014)) ; 0x4576a2-0x4576b7
return     # jumps to the frame exit                         ; 0x4576bc

# Delete Unit (12)
delete_unit: if u32[0x499c20] != 0     # tutorial runs: Delete Unit is refused at every step ; 0x4576c1-0x4576c8
    TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x4576ca
    return     # jumps to the frame exit                     ; 0x4576cf
end
i32 row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x188 (LB_GETCURSEL), 0, 0)     # selected line of the Unit Queue list 6 ; 0x4576d4-0x4576e2
if row == -1     # no line selected                          ; 0x4576e7-0x4576ea
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a122c] "You must have a unit in the build queue selected before you can delete one.", 4 (buttons: OK), 0 (help), 0x481bac (frame record 13 of sprite group 014)) ; 0x4576ec-0x457701
    return     # jumps to the frame exit                     ; 0x457706
end
i32 queue_place = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x199 (LB_GETITEMDATA), row, 0)     # the line's item data: queue place 0 to 3 ; 0x45770b-0x45771d
i32 removed_unit_type = sx8(i8[u32[0x57eb40] + 0x23 + queue_place])             ; 0x45771f-0x457724
if u32[0x499c20] != 0     # tutorial runs: never true here, as it was tested above ; 0x457729-0x457730
    TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x457732
    return     # jumps to the frame exit                     ; 0x457737
end
if removed_unit_type != 0                                            ; 0x45773c-0x45773e
    call 0x461e8c(address of question_text, u32[0x4a1230] "Do you want to remove this %s from the build queue?", u32[0x498540 + removed_unit_type * 24])     # C runtime sprintf with the unit table's name text (24-byte rows; removed_unit_type * 3 * 8) ; 0x457740-0x45775c
    i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a1234] "Remove Unit From Queue", address of question_text, 6 (buttons: OK and Cancel), 0 (help), 0x481bac (frame record 13 of sprite group 014)) ; 0x45775f-0x457775
    if answer == 1     # OK (answer - 1 == 0)                ; 0x45777a-0x45777b
        SendRemoveUnitFromQueue 0x445c07(u32[0x57eb3c], u32[0x47fa78], u32[0x57eb40], queue_place)     # command 24 ; 0x457781-0x457794
        BuildingProductionDialogUnitQueueListFill 0x456f53(dialog) ; 0x457799-0x45779c
        ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])       ; 0x4577a1-0x4577a7
        MapAreaRedraw 0x425168()                             ; 0x4577ac
    end
    return     # jumps to the frame exit                     ; 0x4577b1
else
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1238] "You must select a unit before you may delete it.", 4 (buttons: OK), 0 (help), 0x481bac (frame record 13 of sprite group 014)) ; 0x4577b6-0x4577cb
    return     # jumps to the frame exit                     ; 0x4577d0
end

# Circular Queue (13)
circular_queue: u16[u32[0x57eb40] + 0x2] = u16[u32[0x57eb40] + 0x2] ^ 8     # flag 0x8 circular queue, written into the building at once ; 0x4577d5-0x4577da
return     # jumps to the frame exit                         ; 0x4577df

# Shut Down (78)
shut_down: u32[0x57e9d0] = 1 if u32[0x57e9d0] == 0 else 0     # running bit of the dialog toggled: compare with 1, unsigned borrow, negated ; 0x4577e4-0x4577f0
BuildingProductionDialogBarRowsFill 0x457093(dialog)         ; 0x4577f5-0x4577f8
BuildingProductionDialogLaborAndEnergyTextShow 0x45719c(u32[0x57eb40], dialog)     # text 10 ; 0x4577fd-0x457806
return     # jumps to the frame exit                         ; 0x45780b

# Set Port.. (14)
set_port: i32 ocean = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 9875 (0x2693), dialog, 0x455879, sx16(i16[u32[0x57eb40] + 0x8]))     # Select Ship Launch Site (SelectShipLaunchSiteDialogProcedure 0x455879) with the building's territory number ; 0x457810-0x45782d
if ocean != -1     # -1 for Cancel                           ; 0x457832-0x457837
    u16[u32[0x57eb40] + 0x10] = trunc16(ocean)     # launch ocean, written into the building at once ; 0x45783d-0x457842
end
return     # jumps to the frame exit                         ; 0x457846

# lock boxes 73 to 77
lock_box: i32 lock_bar = control_id - 73     # bar 0 to 4    ; 0x45784b-0x45784e
u16 lock_bit = trunc16(0x100 << lock_bar)     # 16-bit shift ; 0x457851-0x457855
u16[u32[0x57eb40] + 0x2] = u16[u32[0x57eb40] + 0x2] ^ lock_bit     # the bar's lock bit, written into the building at once ; 0x457858-0x45785e
InvalidateRect 0x465929(u32[0x57e9fc + control_id * 4], 0, 0)     # 0x57e9fc + 4 x (73 to 77) is 0x57eb20 to 0x57eb30: the window handle of bar control 0 to 4 ; 0x457862-0x457870
return     # jumps to the frame exit                         ; 0x457875

# minus buttons 53 to 57
minus_button: i32 minus_bar = control_id - 53     # bar 0 to 4 ; 0x457877-0x45787d
if sx8(i8[u32[0x57eb40] + 0x19 + minus_bar]) <= 0 (signed), return     # minus works above 0 only ; 0x45787f-0x45788b
i32 minus_share = BarShareForOutputStep 0x456fac(minus_bar, -1) ; 0x45788d-0x457890
u32 minus_bar_control = GetDlgItem 0x465a61(dialog, minus_bar + 0x26)     # bar control 38 to 42; minus_share and minus_bar are pushed before it as the later arguments below ; 0x457895-0x45789e
BarShareSetOnProductionScreen 0x45692e(minus_bar_control, minus_bar, minus_share) ; 0x4578a3-0x4578a4
return     # jumps to the frame exit                         ; 0x4578a9

# plus buttons 63 to 67
plus_button: i32 plus_bar = control_id - 63     # bar 0 to 4 ; 0x4578ab-0x4578b1
if sx8(i8[u32[0x57eb40] + 0x19 + plus_bar]) >= 100 (signed), return     # plus works below 100 only ; 0x4578b3-0x4578c0
i32 plus_share = BarShareForOutputStep 0x456fac(plus_bar, 1)  ; 0x4578c2-0x4578c5
u32 plus_bar_control = GetDlgItem 0x465a61(dialog, plus_bar + 0x26)     # bar control 38 to 42; plus_share and plus_bar are pushed before it as the later arguments below ; 0x4578ca-0x4578d3
BarShareSetOnProductionScreen 0x45692e(plus_bar_control, plus_bar, plus_share) ; 0x4578d8-0x4578d9
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8         ; 0x4578de-0x4578e3
```
