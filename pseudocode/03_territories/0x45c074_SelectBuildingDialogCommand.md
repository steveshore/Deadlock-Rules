# 0x45c074 SelectBuildingDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c074 |
| Name | SelectBuildingDialogCommand |
| Range | 0x45c074-0x45c28d 537 sha256:88e2f2e62071a26de09fff29ea3cf1022bcaa08c7fb2467b98160612afdfa004 |
| System | 3 |
| File | 03_territories/0x45c074_SelectBuildingDialogCommand.md |
| Status | written |
| Build order | 12 |
| Tracker | 1996 |
| Rules | Formulas 19 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Select Building dialog 12800); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the lower 16 bits, notification code in the upper 16 bits) |
| Returns | none |
| Reads | 0x57f3b8:u32 window of the Select Building list (control 6); 0x4af284:u32 row count of the Select Building list; 0x4af288:u32 Show All Buildings flag of the Select Building dialog; 0x57f32c:u32 building type of each Select Building list row (indexed by the selected row); 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x577f7c:ptr territory of the settlement view; territory+0x20:i8 owner; territory+0x21:i8 terrain; 0x4979a4:ptr building table name pointer (40-byte records, + 0, by the chosen type); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to pass the owner's record) |
| Writes | 0x4af288:u32 Show All Buildings flag of the Select Building dialog (switched between 0 and 1); 0x499c30:u32 tutorial step action done (1 when the Farm is picked at step 14 or the University at step 37); 0x499c38:u32 dialog open for the tutorial (set to 0 when the box closes; 1 is Select Building, set by 0x45c497) |
| Random | none |
| Calls | 0x465a73; 0x45bd3c SelectBuildingDialogDetailsShow; 0x4659e3; 0x45bfc7 SelectBuildingDialogListFill; 0x465929; 0x43b9d9 HelpDialogOpenAtEntry; 0x44d4b6 TutorialLastMessageShowAgain; 0x443828 BuildingTypeInTerritoryPaymentCheck; 0x4295cd PriceOfBuildingType; 0x4436ef NotEnoughStuffBoxShow; 0x4659a7 |
| Called by | 0x45c497 SelectBuildingDialogProcedure |
| Data | buildings.csv |
| Tests |  |

## What it does

Handles the buttons and list of the Select Building dialog 12800 (Formulas 19, .470621): a selection change fills the details (0x45bd3c); Show All Buildings switches the list filter and fills the list again; Advice opens the Buildings help topic; Build or a double-click closes the box with the selected type, or, when the colony cannot build it now, shows "Not enough Stuff!" with its price and closes the box with -1; Cancel closes the box with -1. In the tutorial only the Farm may be picked at step 14 and only the University at step 37 (either marks the step done), and Cancel is refused; a refusal shows the tutorial message again and leaves the box open.

## How it is used

Called by the dialog procedure 0x45c497 for WM_COMMAND; the type returned by EndDialog goes to 0x436018, which puts the building on the cursor.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38 (locals: price, 13 32-bit numbers at [ebp - 0x38], shortfall at [ebp - 4]); push ebx; push esi; push edi ; 0x45c074-0x45c07c
u32 command_word = u32[ebp + 0xc]     # second argument, the WM_COMMAND wParam: control id in the lower 16 bits, notification in the upper 16 ; 0x45c07d
ptr dialog = u32[ebp + 8]     # first argument: the window of the Select Building dialog 12800 ; 0x45c080
u32 control = zx16(trunc16(command_word))                       ; 0x45c083
if control > 0x10 (unsigned), go to done                        ; 0x45c086-0x45c089
# switch on control through the index table 0x45c09c (17 bytes) and the jump table 0x45c0ad (6 entries): 1 -> build, 2 -> cancel, 6 -> list, 9 -> advice, 16 -> show_all, every other id 0 to 16 -> done
u8 jump_index = u8[0x45c09c + control], then go to jump table 0x45c0ad[jump_index] ; 0x45c08f-0x45c095

# control 6, the building list
list: u16 notification = trunc16(command_word >> 16 (unsigned)) ; 0x45c0c5-0x45c0ca
if notification == 2, go to build     # LBN_DBLCLK: a double-click acts as Build ; 0x45c0cf-0x45c0d3
if trunc16(command_word >> 16 (unsigned)) != 1, go to done     # only LBN_SELCHANGE goes on ; 0x45c0d5-0x45c0e0
i32 row = SendMessageA 0x465a73(u32[0x57f3b8] select_building_list, 0x188, 0, 0)     # LB_GETCURSEL: the selected row, -1 with none ; 0x45c0e6-0x45c0f5
if row < u32[0x4af284] select_building_row_count (signed)       ; 0x45c0fa-0x45c102
    SelectBuildingDialogDetailsShow 0x45bd3c(dialog, row)     # fill the details of the selected type on the left side ; 0x45c108-0x45c10a
end
go to done                                                      ; 0x45c10f

# control 16, Show All Buildings
show_all: u32[0x4af288] select_building_show_all = u32[0x4af288] xor 1 ; 0x45c114
CheckDlgButton 0x4659e3(dialog, 0x10, u32[0x4af288] select_building_show_all) ; 0x45c11b-0x45c124
SelectBuildingDialogListFill 0x45bfc7(dialog)     # list again with the new filter ; 0x45c129-0x45c12a
InvalidateRect 0x465929(dialog, 0, 0)     # redraw the whole dialog, background not erased ; 0x45c12f-0x45c134
go to done                                                      ; 0x45c139

# control 9, Advice
advice: HelpDialogOpenAtEntry 0x43b9d9(dialog, 4, -1)     # the help with the Buildings topic ; 0x45c13e-0x45c143
go to done                                                      ; 0x45c148

# control 1, Build (also a double-click in the list)
build: i32 row = SendMessageA 0x465a73(u32[0x57f3b8] select_building_list, 0x188, 0, 0)     # LB_GETCURSEL: the selected row, -1 with none ; 0x45c14d-0x45c15c
i32 building_type = u32[0x57f32c + 4 x row] select_building_row_types     # read before the row is checked: row -1 reads 0x57f328 ; 0x45c161-0x45c163
if u32[0x499c20] tutorial_runs != 0                             ; 0x45c16a-0x45c171
    u32 step = u32[0x499c34] current_tutorial_step              ; 0x45c173
    if step == 0xe     # step 14: only the Farm may be picked ; 0x45c178-0x45c17b
        if building_type != 4                                   ; 0x45c184-0x45c187
            TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current tutorial message is shown again; the box stays open ; 0x45c195
            go to done                                          ; 0x45c19a
        end
        u32[0x499c30] tutorial_step_action_done = 1             ; 0x45c189
        go to pick                                              ; 0x45c193
    end
    if step == 0x25     # step 37 (0xe + 0x17): only the University may be picked ; 0x45c17d-0x45c180
        if building_type != 0x11                                ; 0x45c19f-0x45c1a2
            TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current tutorial message is shown again; the box stays open ; 0x45c1b0
            go to done                                          ; 0x45c1b5
        end
        u32[0x499c30] tutorial_step_action_done = 1             ; 0x45c1a4
        go to pick                                              ; 0x45c1ae
    end
    go to pick     # any other step: no check                   ; 0x45c182
end
pick: if u32[0x4af284] select_building_row_count == 0, go to nothing_chosen ; 0x45c1ba-0x45c1c1
if row >= u32[0x4af284] select_building_row_count (signed), go to nothing_chosen ; 0x45c1c7-0x45c1cd
u32 shortfall = BuildingTypeInTerritoryPaymentCheck 0x443828(building_type, u32[0x577f7c] settlement_view_territory)     # 0 when the colony can pay for the type now; else failure bits (0x1000 technology not known, 1 credits short) ; 0x45c1d3-0x45c1da
u32[ebp - 4] = shortfall                                        ; 0x45c1df
if shortfall != 0                                               ; 0x45c1e2-0x45c1e4
    ptr territory = u32[0x577f7c] settlement_view_territory    ; 0x45c1e6-0x45c1ea, 0x45c1fb
    PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) owner x 0x25e, u32[0x57f32c + 4 x row] select_building_row_types, sx8(i8[territory + 0x21]) terrain, address of price [ebp - 0x38])     # the owner's player record (imul, lower 32 bits kept) ; 0x45c1ef-0x45c1f4, 0x45c200-0x45c211
    NotEnoughStuffBoxShow 0x4436ef(u32[0x4979a4 + 40 x u32[0x57f32c + 4 x row]] building_name, shortfall, address of price [ebp - 0x38])     # "Not enough Stuff!" with what is missing ; 0x45c216-0x45c22e
    u32[0x499c38] tutorial_open_dialog = 0                      ; 0x45c233-0x45c235
    EndDialog 0x4659a7(dialog, -1)     # closed with nothing chosen ; 0x45c23a-0x45c23d
    go to done                                                  ; 0x45c242
end
u32[0x499c38] tutorial_open_dialog = 0                          ; 0x45c244-0x45c246
EndDialog 0x4659a7(dialog, building_type)     # the chosen type goes to the caller (0x436018 puts it on the cursor) ; 0x45c24b-0x45c24d
go to done                                                      ; 0x45c252
nothing_chosen: u32[0x499c38] tutorial_open_dialog = 0          ; 0x45c254-0x45c256
EndDialog 0x4659a7(dialog, -1)                                  ; 0x45c25b-0x45c25e
go to done                                                      ; 0x45c263

# control 2, Cancel
cancel: if u32[0x499c20] tutorial_runs != 0                     ; 0x45c265-0x45c26c
    TutorialLastMessageShowAgain 0x44d4b6()     # refused in the tutorial: the current message is shown again; the box stays open ; 0x45c26e
    go to done                                                  ; 0x45c273
end
u32[0x499c38] tutorial_open_dialog = 0                          ; 0x45c275-0x45c277
EndDialog 0x4659a7(dialog, -1)                                  ; 0x45c27c-0x45c27f
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45c284-0x45c28a
```
